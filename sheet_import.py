"""Importer untuk Google Sheet 'Keuangan Pribadi' (satu tab per bulan, Masuk kiri / Keluar kanan).

Input : file .xlsx (Google Sheets > File > Download > .xlsx)
Output: (rows, report, flagged)
  rows    list[dict] siap disimpan (db.add_many)
  report  list[dict] per tab: hasil import vs total yang tertulis di sheet
  flagged list[str]  baris yang tanggalnya ditebak -> cek manual
"""
import csv
import io
import re
from datetime import date, datetime

from db import TRANSFER_CAT
from parsers import guess_category, parse_amount

MONTH_TABS = {"jan": 1, "januari": 1, "feb": 2, "februari": 2, "febuari": 2, "mar": 3, "maret": 3,
              "apr": 4, "april": 4, "mei": 5, "jun": 6, "juni": 6, "jul": 7, "juli": 7, "agu": 8,
              "agus": 8, "agustus": 8, "sep": 9, "sept": 9, "september": 9, "okt": 10, "oktober": 10,
              "nov": 11, "november": 11, "des": 12, "desember": 12}
POCKET_TABS = {"(d) darurat": "Tabungan", "darurat": "Tabungan", "uang (d)": "Tabungan",
               "keluarga": "Keluarga"}
SKIP_TABS = {"(sum) um", "um", "template", "themeplate"}
MONTH_WORDS = {"januari": 1, "februari": 2, "febuari": 2, "maret": 3, "april": 4, "mei": 5, "juni": 6,
               "juli": 7, "agustus": 8, "september": 9, "oktober": 10, "november": 11, "desember": 12}
ACC_MAP = {"atm": "ATM", "s pay": "S Pay", "spay": "S Pay", "cash": "Cash", "dana": "Dana", "lupa": "Lupa"}
XFER_WORDS = re.compile(r"top ?up|dana|spay|s pay|shopee|shoppe|balik|ovo|gopay", re.I)


# ------------------------------------------------------------------ baca file
def read_workbook(data: bytes, filename: str):
    """-> dict[nama_tab] = list[list[cell]]"""
    if filename.lower().endswith((".xlsx", ".xlsm")):
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(data), data_only=True, read_only=True)
        return {ws.title: [list(r) for r in ws.iter_rows(values_only=True)] for ws in wb.worksheets}
    text = data.decode("utf-8-sig")  # format teks "## Sheet name: X" + CSV
    sheets, name, buf = {}, None, []

    def flush():
        if name is not None:
            sheets[name] = [r for r in csv.reader(buf)]
    for line in text.splitlines():
        m = re.match(r"^## Sheet name:\s*(.*)$", line)
        if m:
            flush(); name, buf = m.group(1).strip(), []
        elif name is not None:
            buf.append(line)
    flush()
    return sheets


def guess_year(filename, default):
    """'Keuangan Pribadi 26.xlsx' -> 2026; '...2025...' -> 2025."""
    base = re.sub(r"\.[A-Za-z0-9]+$", "", str(filename).replace("\\", "/").split("/")[-1])
    m = re.search(r"(?<!\d)(20\d{2})(?!\d)", base) or re.search(r"(?<!\d)(\d{2})(?!\d)", base)
    if not m:
        return default
    n = int(m.group(1))
    n = n if n > 100 else 2000 + n
    return n if 2015 <= n <= 2045 else default


def _cell(row, i):
    if i < len(row):
        v = row[i]
        return "" if v is None else v
    return ""


# ------------------------------------------------------------------ tanggal
def resolve_date(raw, year, ctx_month, prev):
    """-> (date, flag|None). 4 digit = mmdd (atau ddmm bila mmdd mundur ke belakang)."""
    if isinstance(raw, datetime):
        return raw.date(), None
    if isinstance(raw, date):
        return raw, None
    if isinstance(raw, float) and raw.is_integer():
        raw = int(raw)
    s = str(raw).strip().replace(" ", "")
    fallback = prev or date(year, ctx_month or 1, 1)
    if not s or not s.isdigit():
        return fallback, "tanggal kosong"
    n = len(s)
    if n <= 2:
        day = int(s)
        if ctx_month and day >= 1:
            try:
                return date(year, ctx_month, day), None
            except ValueError:
                pass
        return fallback, f"tanggal '{s}' tidak valid"
    cands = []
    if n == 3:
        cands = [(int(s[0]), int(s[1:]))]
    elif n == 4:
        cands = [(int(s[:2]), int(s[2:])), (int(s[2:]), int(s[:2]))]  # mmdd, ddmm  (bulan, hari)
    valid = []
    for mo, dy in cands:
        try:
            valid.append(date(year, mo, dy))
        except ValueError:
            pass
    if not valid:
        return fallback, f"tanggal '{s}' tidak valid"
    pick = next((d for d in valid if prev is None or d >= prev), valid[0])
    return pick, ("tanggal ditebak" if len(valid) > 1 else None)


# ------------------------------------------------------------------ tag
def extract_tags(desc):
    t = desc.lower()
    tags = []
    um = bool(re.search(r"\(\s*um\b|\bum\s+v\b", t))
    if um:
        tags.append("um")
    if re.search(r"\((?:[^)]*,)?\s*d\s*\)", t) or re.search(r"[∆△Δ]", t):
        tags.append("d")
    m = re.search(r"\(\s*([ub])\s+([a-z]+)", t)
    if m:
        tags.append(f"{m.group(1)}:{m.group(2)}")
    lunas = bool(re.search(r"(?<![a-z0-9])v(?![a-z0-9])", t)) and (um or any(x.startswith(("u:", "b:")) for x in tags))
    return ",".join(tags), lunas


def _acc(v):
    return ACC_MAP.get(str(v).strip().lower(), "Lupa" if not str(v).strip() else str(v).strip())


# ------------------------------------------------------------------ satu tab
def detect_v25(rows):
    """Format 2025: 'Uang masuk' (kolom B) | 'Uang Keluar' (kolom E), tanpa tanggal & sumber."""
    for i, r in enumerate(rows[:8]):
        if str(_cell(r, 1)).strip().lower() == "uang masuk" and str(_cell(r, 4)).strip().lower() == "uang keluar":
            return i
    return None


def _month_from_word(w):
    w = w.lower()
    for k, v in sorted(MONTH_WORDS.items(), key=lambda kv: -len(kv[0])):
        if len(w) >= 3 and (w.startswith(k[:3]) and k.startswith(w[:3])):
            return v
    return None


def parse_sheet_v25(name, rows, hdr, year):
    key = " ".join(name.strip().lower().split())
    pocket = POCKET_TABS.get(key, "Utama")
    title = next((str(c) for c in rows[0] if c not in (None, "")), "") if rows else ""
    month = MONTH_TABS.get(key) or _month_from_word(re.sub(r"[^A-Za-z]", "", title))
    day = 1
    m = re.match(r"^(\d{1,2})\s+\w+", key)  # tab "25 Juni" = mulai tanggal 25
    if m:
        day = int(m.group(1))
    tot = rows[hdr + 1] if hdr + 1 < len(rows) else []
    reported = {"masuk": parse_amount(_cell(tot, 1)), "keluar": parse_amount(_cell(tot, 4))}
    out, flags, no_date = [], [], 0
    for typ, ci in (("masuk", 1), ("keluar", 4)):
        for ri in range(hdr + 2, len(rows)):
            r = rows[ri]
            nom, ket = _cell(r, ci), _cell(r, ci + 1)
            amt = parse_amount(nom)
            if not amt:
                continue
            d, dflag = None, None
            if isinstance(ket, (datetime, date)):  # keterangan berisi tanggal
                d = ket.date() if isinstance(ket, datetime) else ket
                ket_s = ""
            else:
                ket_s = str(ket).strip()
                mm = re.search(r"([A-Za-z]{3,})\w*\s*\((\d{1,2})\)", ket_s)  # "oktober (08)"
                if mm and _month_from_word(mm.group(1)):
                    try:
                        d = date(year, _month_from_word(mm.group(1)), int(mm.group(2)))
                    except ValueError:
                        d = None
            if d is None and pocket == "Tabungan":
                mo = next((_month_from_word(w) for w in re.findall(r"[A-Za-z]{3,}", ket_s) if _month_from_word(w)), None)
                d = date(year, mo or 12, 1)
                dflag = "tanggal tidak ada"
            elif d is None:
                d = date(year, month or 1, min(day, 28) if month == 2 else day)
                dflag = "tanggal tidak ada"
            if dflag:
                no_date += 1
            tags, lunas = extract_tags(ket_s)
            low = ket_s.lower()
            if "d" in tags.split(",") or ("darurat" in low and pocket == "Utama"):
                cat = TRANSFER_CAT
            else:
                cat = guess_category(ket_s, typ)
            out.append({"date": d, "type": typ, "amount": amt, "category": cat, "description": ket_s[:200],
                        "source": "sheet", "account": "Lupa", "pocket": pocket, "tag": tags,
                        "lunas": lunas, "_tab": name.strip(), "_flag": ""})
    if no_date:
        where = "kantong Tabungan: bulan dari keterangan, selain itu 1 Des" if pocket == "Tabungan" else \
            f"diisi tgl {day} bulan {month}"
        flags.append(f"{name.strip()}: {no_date} baris tanpa tanggal di sheet -> {where} (bisa diedit)")
    return out, month, flags, reported


def parse_sheet(name, rows, year):
    hdr25 = detect_v25(rows)
    if hdr25 is not None:
        return parse_sheet_v25(name, rows, hdr25, year)
    key = name.strip().lower()
    pocket = POCKET_TABS.get(key, "Utama")
    month = MONTH_TABS.get(key)
    if month is None:  # tab kantong: bulan dari judul ("berobat Mei") bila ada
        title = " ".join(str(_cell(rows[0], 0)).lower().split()) if rows else ""
        month = next((m for w, m in MONTH_WORDS.items() if w in title), None)
    hdr = next((i for i, r in enumerate(rows) if str(_cell(r, 0)).strip().lower() == "tanggal"
                and str(_cell(r, 5)).strip().lower() == "tanggal"), None)
    if hdr is None:
        return [], None, [], {}
    reported = {}
    hr = rows[hdr]
    reported["masuk"] = parse_amount(_cell(hr, 11))
    reported["keluar"] = parse_amount(_cell(hr, 13))

    out, flags = [], []
    for typ, c0 in (("masuk", 0), ("keluar", 5)):
        prev, ctx_month = None, month
        for ri in range(hdr + 1, len(rows)):
            r = rows[ri]
            tgl, ket, nom, sumber = (_cell(r, c0 + k) for k in range(4))
            amt = parse_amount(nom)
            ket_s = str(ket).strip()
            if isinstance(nom, str) and re.fullmatch(r"\s*\d{1,3}(,\d{3})+\.\d+\s*", nom):
                flags.append(f"{name}: {typ} '{ket_s}' {nom} -> nominal format US/teks (catatan?), DILEWATI")
                continue
            if not amt:
                m = re.search(r"(\d+)\s*-\s*(\d+)\s+([A-Za-z]+)", str(tgl))  # catatan "21-27 JUNI"
                if m and m.group(3).lower() in MONTH_WORDS | MONTH_TABS:
                    w = m.group(3).lower()
                    ctx_month = MONTH_WORDS.get(w) or MONTH_TABS.get(w)
                continue
            d, flag = resolve_date(tgl, year, ctx_month, prev)
            prev = d
            tags, lunas = extract_tags(ket_s)
            low = ket_s.lower()
            if "d" in tags.split(",") or ("darurat" in low and pocket == "Utama"):
                cat = TRANSFER_CAT
            else:
                cat = guess_category(ket_s, typ)
            row = {"date": d, "type": typ, "amount": amt, "category": cat, "description": ket_s[:200],
                   "source": "sheet", "account": _acc(sumber), "pocket": pocket, "tag": tags,
                   "lunas": lunas, "_tab": name, "_flag": flag or ""}
            out.append(row)
            if not str(sumber).strip():
                row["_flag"] = (row["_flag"] + "; sumber kosong->Lupa").strip("; ")
                flags.append(f"{name}: {typ} {d} {amt:,} '{ket_s}' -> sumber kosong, dicatat 'Lupa'".replace(",", "."))
            if flag:
                flags.append(f"{name}: {typ} {d} {amt:,} '{ket_s}' -> {flag}".replace(",", "."))
    return out, month, flags, reported


def pair_transfers(rows):
    """Top-up/transfer antar sumber (mis. ATM -> Dana) tercatat dua kali. Tandai keduanya Transfer Internal."""
    n = 0
    by_tab = {}
    for r in rows:
        by_tab.setdefault((r["_tab"], r["date"].month), []).append(r)
    for rs in by_tab.values():
        outs = [r for r in rs if r["type"] == "keluar" and r["category"] != TRANSFER_CAT
                and XFER_WORDS.search(r["description"])]
        for m in [r for r in rs if r["type"] == "masuk" and r["category"] != TRANSFER_CAT
                  and XFER_WORDS.search(r["description"])]:
            hit = next((o for o in outs if o["amount"] == m["amount"] and o["account"] != m["account"]), None)
            if hit:
                outs.remove(hit)
                m["category"] = hit["category"] = TRANSFER_CAT
                n += 1
    return n


# ------------------------------------------------------------------ semua tab
def import_workbook(data: bytes, filename: str, year: int):
    sheets = read_workbook(data, filename)
    rows, report, flagged = [], [], []
    for name, srows in sheets.items():
        if name.strip().lower() in SKIP_TABS:
            continue
        r, month, flags, reported = parse_sheet(name, srows, year)
        if not r and not reported:
            continue
        rows += r
        flagged += flags
        mi = sum(x["amount"] for x in r if x["type"] == "masuk")
        ke = sum(x["amount"] for x in r if x["type"] == "keluar")
        report.append({"tab": name, "baris": len(r), "masuk": mi, "masuk_sheet": reported.get("masuk"),
                       "keluar": ke, "keluar_sheet": reported.get("keluar"),
                       "cocok": mi == reported.get("masuk") and ke == reported.get("keluar")})
    pairs = pair_transfers(rows)
    return rows, report, flagged, pairs
