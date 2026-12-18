"""Parser: struk (teks OCR), BCA (PDF/CSV), ShopeePay (PDF/CSV/XLSX).
Semua parser mengembalikan list[dict]: date, type, amount, category, description, source.
Hasil SELALU ditampilkan dulu di UI untuk dicek sebelum disimpan."""
import io
import re
from datetime import date, datetime

import pandas as pd

MONTHS_ID = {
    "JAN": 1, "JANUARI": 1, "FEB": 2, "FEBRUARI": 2, "MAR": 3, "MARET": 3, "APR": 4, "APRIL": 4,
    "MEI": 5, "MAY": 5, "JUN": 6, "JUNI": 6, "JUL": 7, "JULI": 7, "AGU": 8, "AGS": 8, "AGT": 8,
    "AUG": 8, "AGUSTUS": 8, "SEP": 9, "SEPT": 9, "SEPTEMBER": 9, "OKT": 10, "OCT": 10,
    "OKTOBER": 10, "NOV": 11, "NOP": 11, "NOVEMBER": 11, "DES": 12, "DEC": 12, "DESEMBER": 12,
}

CATEGORY_KEYWORDS = {
    "Makanan & Minuman": ["indomaret", "alfamart", "alfamidi", "resto", "restaurant", "cafe", "kopi",
                          "coffee", "bakery", "bakmi", "ayam", "nasi", "warung", "mcd", "kfc", "burger",
                          "pizza", "starbucks", "gofood", "grabfood", "shopeefood", "makan", "minum",
                          "sushi", "mie", "bakso", "foodmart", "superindo", "hypermart"],
    "Transport": ["gojek", "grab", "gocar", "goride", "bluebird", "pertamina", "shell", "spbu", "bbm",
                  "parkir", "tol", "krl", "mrt", "transjakarta", "kai", "e-toll", "etoll", "toll"],
    "Tagihan": ["pln", "listrik", "pdam", "telkom", "indihome", "pulsa", "telkomsel", "xl", "axis",
                "bpjs", "token", "internet", "wifi", "pajak", "pbb", "asuransi", "cicilan"],
    "Kesehatan": ["apotek", "kimia farma", "guardian", "klinik", "rumah sakit", "dokter", "k24", "century"],
    "Hiburan": ["netflix", "spotify", "cinema", "xxi", "cgv", "youtube", "steam", "game", "disney"],
    "Pendidikan": ["sekolah", "kursus", "udemy", "buku", "gramedia", "spp", "kuliah"],
    "Belanja": ["shopee", "tokopedia", "lazada", "blibli", "tiktok", "mall", "ikea", "uniqlo", "miniso",
                "ace hardware", "informa", "toko"],
    "Admin Bank": ["biaya adm", "biaya admin", "pajak bunga", "adm "],
}
INCOME_HINTS = ["cashback", "refund", "top up", "topup", "top-up", "pengembalian", "bunga", "gaji",
                "salary", "kr otomatis", "setoran", "terima", "masuk", "incoming", "reward", "komisi"]


def _has(t, kw):
    """Kata pendek (<=5 huruf) harus berdiri sendiri: 'bunga' jangan cocok di 'tabungan'."""
    if len(kw) <= 5 and kw.isalpha():
        return re.search(rf"(?<![a-z]){re.escape(kw)}(?![a-z])", t) is not None
    return kw in t


def guess_category(text, type_="keluar"):
    t = (text or "").lower()
    if type_ == "masuk":
        if _has(t, "gaji") or _has(t, "salary"):
            return "Gaji"
        if any(_has(t, k) for k in ("cashback", "refund", "pengembalian", "reward", "returan", "retur")):
            return "Cashback/Refund"
        if "top up" in t or "topup" in t or "top-up" in t:
            return "Top Up"
        if _has(t, "bunga"):
            return "Bunga"
        return "Transfer Masuk"
    for cat, kws in CATEGORY_KEYWORDS.items():
        if any(_has(t, k) for k in kws):
            return cat
    if any(k in t for k in ["trsf", "transfer", "tarikan", "tarik tunai"]):
        return "Transfer Keluar"
    return "Lainnya"


# ----------------------------------------------------------------- angka
def parse_amount(s):
    """'Rp 1.234.567' | '1,234,567.00' | '12.500,50' | '25000' -> int rupiah. None jika gagal."""
    if s is None:
        return None
    if isinstance(s, (int, float)) and not isinstance(s, bool):
        return None if s != s else int(round(s))
    s = re.sub(r"[^\d.,]", "", str(s))
    if not s or not re.search(r"\d", s):
        return None
    has_dot, has_com = "." in s, "," in s
    if has_dot and has_com:
        dec = "." if s.rfind(".") > s.rfind(",") else ","
        thou = "," if dec == "." else "."
        s = s.replace(thou, "").replace(dec, ".")
    elif has_dot or has_com:
        sep = "." if has_dot else ","
        parts = s.split(sep)
        if len(parts) > 2 or (len(parts[-1]) == 3 and len(parts[0]) <= 3):
            s = s.replace(sep, "")  # pemisah ribuan
        else:
            s = s.replace(sep, ".")  # desimal
    try:
        return int(round(float(s)))
    except ValueError:
        return None


# ----------------------------------------------------------------- tanggal
# OCR sering menempelkan jam ke tanggal ("12/11/202610:21"), jadi akhir tanggal boleh langsung diikuti jam.
_DATE_END = r"(?:\b|(?=\d{1,2}[:.]\d{2}))"
_DATE_PATTERNS = [
    (re.compile(r"\b(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})" + _DATE_END), "ymd"),
    (re.compile(r"\b(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})" + _DATE_END), "dmy"),
    (re.compile(r"\b(\d{1,2})[-/.](\d{1,2})[-/.](\d{2})\b"), "dmy2"),
    (re.compile(r"\b(\d{1,2})[\s-]([A-Za-z]{3,9})[\s,-]*(\d{4})\b"), "dMy"),
]


def find_date(text):
    for rx, kind in _DATE_PATTERNS:
        for m in rx.finditer(text):
            try:
                a, b, c = m.groups()
                if kind == "ymd":
                    d = date(int(a), int(b), int(c))
                elif kind == "dmy":
                    d = date(int(c), int(b), int(a))
                elif kind == "dmy2":
                    d = date(2000 + int(c), int(b), int(a))
                else:
                    mo = MONTHS_ID.get(b.upper())
                    if not mo:
                        continue
                    d = date(int(c), mo, int(a))
                if 2000 <= d.year <= 2100:
                    return d
            except ValueError:
                continue
    return None


# ----------------------------------------------------------------- struk
TOTAL_KEYS = re.compile(r"(grand\s*total|total\s*bayar|total\s*belanja|total\s*tagihan|jumlah\s*bayar|"
                        r"total\s*harga|total|jumlah|tagihan|amount\s*due|netto)", re.I)
SKIP_TOTAL = re.compile(r"(sub\s*total|subtotal|kembali|change|tunai|cash|diskon|discount|ppn|tax|"
                        r"item|qty|hemat|poin|point)", re.I)
AMOUNT_RX = re.compile(r"(?:rp\.?\s*)?\d[\d.,]*\d|\d", re.I)


def _line_amounts(line):
    out = []
    for m in re.finditer(r"(?:rp\.?\s*)?(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d{1,2})?|\d{3,})", line, re.I):
        v = parse_amount(m.group(1))
        if v:
            out.append(v)
    return out


def parse_receipt(lines):
    """lines: list[str] hasil OCR (satu elemen = satu baris visual)."""
    lines = [l.strip() for l in lines if l and l.strip()]
    total = None
    # 1) baris dengan kata kunci total (bukan subtotal/kembali/tunai)
    cands = []
    for i, l in enumerate(lines):
        if TOTAL_KEYS.search(l) and not SKIP_TOTAL.search(re.sub(TOTAL_KEYS, "", l, count=1)):
            a = _line_amounts(l)
            if not a and i + 1 < len(lines):  # angka di baris berikutnya
                a = _line_amounts(lines[i + 1])
            if a:
                strong = bool(re.search(r"grand|bayar|belanja|tagihan", l, re.I))
                cands.append((strong, a[-1]))
    if cands:
        strong = [v for s, v in cands if s]
        total = strong[-1] if strong else cands[-1][1]
    # 2) fallback: angka terbesar di struk
    if total is None:
        allv = [v for l in lines for v in _line_amounts(l) if v < 100_000_000]
        total = max(allv) if allv else None

    d = find_date(" ".join(lines))
    merchant = ""
    for l in lines[:6]:
        if re.search(r"[A-Za-z]{3,}", l) and not find_date(l) and len(l) < 40:
            merchant = l.title()
            break
    cat = guess_category(" ".join(lines[:15]))
    return {"date": d or date.today(), "amount": total or 0, "merchant": merchant, "category": cat,
            "found_date": d is not None, "found_total": total is not None}


# ----------------------------------------------------------------- BCA
def _bca_year_month(text):
    m = re.search(r"PERIODE\s*:?\s*([A-Za-z]+)\s+(\d{4})", text, re.I)
    if m and m.group(1).upper() in MONTHS_ID:
        return int(m.group(2)), MONTHS_ID[m.group(1).upper()]
    m = re.search(r"(\d{2})/(\d{2})/(\d{4})\s*[-–]\s*(\d{2})/(\d{2})/(\d{4})", text)  # KlikBCA: dd/mm/yyyy - dd/mm/yyyy
    if m:
        return int(m.group(6)), int(m.group(5))
    return None, None


_BCA_LINE = re.compile(
    r"^(\d{2}/\d{2})\s+(.*?)\s*([\d,]+\.\d{2})\s*(DB|CR)?(?:\s+([\d,]+\.\d{2}))?\s*$")
_BCA_START = re.compile(r"^(\d{2}/\d{2})\s+\S")
_BCA_SKIP = re.compile(r"(SALDO AWAL|SALDO AKHIR|MUTASI (CR|DB)|Bersambung|HALAMAN|REKENING|"
                       r"CATATAN|NO\.\s*REKENING|PERIODE|MATA UANG|TANGGAL\s+KETERANGAN)", re.I)


def parse_bca_text(text, year=None, month=None):
    """Teks e-statement/rekening koran BCA -> transaksi. Tahun diambil dari header PERIODE."""
    y, mo = _bca_year_month(text)
    year = year or y or date.today().year
    rows, cur = [], None

    def flush():
        nonlocal cur
        if cur:
            rows.append(cur)
        cur = None

    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        if not line:
            continue
        if re.match(r"^SALDO AWAL", line, re.I):
            flush(); continue
        m = _BCA_LINE.match(line) if _BCA_START.match(line) else None
        if m and not re.search(r"SALDO AWAL", line, re.I):
            flush()
            dd, mm = m.group(1).split("/")
            desc = m.group(2).strip()
            amt = parse_amount(m.group(3))
            dc = m.group(4)
            # tanpa DB/CR: tebak dari kata kunci
            if dc:
                typ = "keluar" if dc == "DB" else "masuk"
            else:
                typ = "masuk" if re.search(r"\bCR\b|KR OTOMATIS|BUNGA|SETORAN", desc, re.I) else "keluar"
            try:
                d = date(year, int(mm), int(dd))
            except ValueError:
                continue
            cur = {"date": d, "type": typ, "amount": amt, "description": desc, "source": "bca"}
        elif _BCA_START.match(line):  # tanggal + deskripsi tanpa nominal (nominal di baris lain)
            flush()
            cur = None
        elif cur and not _BCA_SKIP.search(line):
            if re.fullmatch(r"[\d,.\sDBCR]+", line):  # baris angka saldo/mutasi sisa
                continue
            cur["description"] = (cur["description"] + " " + line).strip()
    flush()
    for r in rows:
        r["description"] = r["description"][:200]
        r["category"] = guess_category(r["description"], r["type"])
    return rows


def pdf_to_text(data: bytes, password=None):
    import pdfplumber
    out = []
    with pdfplumber.open(io.BytesIO(data), password=password or None) as pdf:
        for p in pdf.pages:
            out.append(p.extract_text(layout=False) or "")
    return "\n".join(out)


def parse_bca(data: bytes, filename: str, password=None):
    name = filename.lower()
    if name.endswith(".pdf"):
        return parse_bca_text(pdf_to_text(data, password))
    df = read_table(data, name)
    return df_to_rows(df, "bca")


# ----------------------------------------------------------------- ShopeePay
_SP_AMT = re.compile(r"([+\-–−]?)\s*Rp\.?\s*([\d.,]+)", re.I)


def parse_shopeepay_text(text):
    """Heuristik: tiap blok transaksi punya tanggal + nominal (+/-Rp). Deskripsi = teks sisanya."""
    rows, desc_buf, cur_date = [], [], None
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        if not line:
            continue
        d = find_date(line)
        m = _SP_AMT.search(line)
        rest = line
        if d:
            cur_date = d
            for rx, _ in _DATE_PATTERNS:
                rest = rx.sub("", rest)
            rest = re.sub(r"\b\d{1,2}:\d{2}(:\d{2})?\b", "", rest).strip(" -,")
        if m:
            amt = parse_amount(m.group(2))
            rest = _SP_AMT.sub("", rest).strip(" -,")
            if rest:
                desc_buf.append(rest)
            if amt and cur_date:
                desc = " ".join(desc_buf).strip()
                sign = m.group(1)
                if sign in ("-", "–", "−"):
                    typ = "keluar"
                elif sign == "+":
                    typ = "masuk"
                else:
                    typ = "masuk" if any(k in desc.lower() for k in INCOME_HINTS) else "keluar"
                rows.append({"date": cur_date, "type": typ, "amount": amt, "description": desc[:200],
                             "source": "shopeepay", "category": guess_category(desc, typ)})
            desc_buf = []
        elif rest and not re.fullmatch(r"(saldo|balance|riwayat|transaksi|tanggal|keterangan|jumlah)\W*", rest, re.I):
            desc_buf.append(rest)
            desc_buf = desc_buf[-3:]
    return rows


def parse_shopeepay(data: bytes, filename: str, password=None):
    name = filename.lower()
    if name.endswith(".pdf"):
        return parse_shopeepay_text(pdf_to_text(data, password))
    return df_to_rows(read_table(data, name), "shopeepay")


# ----------------------------------------------------------------- CSV/XLSX generik
def read_table(data: bytes, name: str) -> pd.DataFrame:
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(data))
    for enc in ("utf-8-sig", "latin-1"):
        try:
            return pd.read_csv(io.BytesIO(data), sep=None, engine="python", encoding=enc)
        except Exception:
            continue
    raise ValueError("CSV tidak terbaca")


def df_to_rows(df: pd.DataFrame, source: str):
    cols = {c: str(c).strip().lower() for c in df.columns}

    def pick(*keys):
        for c, lc in cols.items():
            if any(k in lc for k in keys):
                return c
        return None

    c_date = pick("tanggal", "date", "waktu", "time")
    c_desc = pick("keterangan", "deskripsi", "description", "detail", "transaksi", "merchant", "remark")
    c_deb = pick("debit", "debet", "keluar")
    c_cre = pick("kredit", "credit", "masuk")
    c_amt = pick("jumlah", "nominal", "amount", "mutasi")
    c_typ = pick("tipe", "type", "dc")
    if not c_date or not (c_amt or c_deb or c_cre):
        raise ValueError("Kolom tanggal/nominal tidak ditemukan di file")
    rows = []
    for _, r in df.iterrows():
        d = find_date(str(r[c_date])) or (pd.to_datetime(r[c_date], errors="coerce", dayfirst=True))
        if d is None or pd.isna(d):
            continue
        d = d.date() if hasattr(d, "date") and not isinstance(d, date) else d
        desc = str(r[c_desc]) if c_desc and pd.notna(r[c_desc]) else ""
        typ, amt = None, None
        if c_deb or c_cre:
            deb = parse_amount(r[c_deb]) if c_deb and pd.notna(r[c_deb]) else 0
            cre = parse_amount(r[c_cre]) if c_cre and pd.notna(r[c_cre]) else 0
            if deb:
                typ, amt = "keluar", deb
            elif cre:
                typ, amt = "masuk", cre
        elif c_amt and pd.notna(r[c_amt]):
            raw = str(r[c_amt])
            amt = parse_amount(raw)
            tv = str(r[c_typ]).upper() if c_typ and pd.notna(r[c_typ]) else raw.upper()
            if raw.strip().startswith("-") or "DB" in tv or "KELUAR" in tv:
                typ = "keluar"
            elif raw.strip().startswith("+") or "CR" in tv or "MASUK" in tv:
                typ = "masuk"
            else:
                typ = "masuk" if any(k in desc.lower() for k in INCOME_HINTS) else "keluar"
        if amt and typ:
            rows.append({"date": d, "type": typ, "amount": amt, "description": desc[:200],
                         "source": source, "category": guess_category(desc, typ)})
    return rows
