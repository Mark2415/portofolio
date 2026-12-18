import calendar
import glob
import hmac
import os
from datetime import date, timedelta

import pandas as pd
import streamlit as st

import db
import export_utils
import parsers
import sheet_import

st.set_page_config(page_title="Catatan Keuangan", page_icon="💰", layout="centered",
                   initial_sidebar_state="collapsed")


def require_login():
    """Opsional: aktif bila secrets `app_password` diisi (wajib untuk deploy publik)."""
    try:
        expected = str(st.secrets.get("app_password", "") or "")
    except Exception:  # noqa: BLE001  (tidak ada secrets.toml)
        expected = ""
    if not expected or st.session_state.get("auth_ok"):
        return
    st.title("🔒 Catatan Keuangan")
    with st.form("login"):
        pw = st.text_input("Password", type="password")
        ok = st.form_submit_button("Masuk", type="primary", width="stretch")
    if ok:
        if hmac.compare_digest(pw.encode(), expected.encode()):
            st.session_state["auth_ok"] = True
            st.rerun()
        st.error("Password salah")
    st.stop()


require_login()
db.init_db()

st.markdown(
    """<style>
    .block-container {padding-top: 4.5rem; padding-bottom: 4rem; max-width: 900px;}
    div[data-testid="stMetricValue"] {font-size: 1.25rem;}
    @media (max-width: 640px) {div[data-testid="stMetricValue"] {font-size: 1.05rem;}}
    </style>""",
    unsafe_allow_html=True,
)


def rp(x):
    return ("-" if x < 0 else "") + "Rp " + f"{abs(int(x)):,}".replace(",", ".")


PAGES = ["➕ Catat Manual", "🧾 Scan Struk", "🏦 Import", "📜 Riwayat", "⬇️ Ekspor", "📈 Dashboard"]
page = st.radio("Menu", PAGES, index=len(PAGES) - 1, horizontal=True, label_visibility="collapsed")
st.divider()

COL_CFG = {
    "date": st.column_config.DateColumn("Tanggal"),
    "type": st.column_config.SelectboxColumn("Jenis", options=db.TYPES),
    "amount": st.column_config.NumberColumn("Nominal", format="%d"),
    "category": st.column_config.SelectboxColumn("Kategori", options=db.ALL_CATEGORIES),
    "description": st.column_config.TextColumn("Keterangan"),
    "account": st.column_config.SelectboxColumn("Sumber", options=db.ACCOUNTS),
    "pocket": st.column_config.SelectboxColumn("Kantong", options=db.POCKETS),
    "tag": st.column_config.TextColumn("Tag", help="um = utang keluarga, d = darurat, u:nama / b:nama"),
    "lunas": st.column_config.CheckboxColumn("Lunas", width="small"),
}


def extra_fields(default_account="ATM", key=""):
    """Sumber, kantong, utang keluarga, lunas -> dict kwargs untuk db.add_transaction."""
    c1, c2 = st.columns(2)
    acc = c1.selectbox("Sumber", db.ACCOUNTS, index=db.ACCOUNTS.index(default_account), key=f"acc{key}")
    pocket = c2.selectbox("Kantong", db.POCKETS, key=f"pk{key}")
    c3, c4 = st.columns(2)
    um = c3.checkbox("Utang keluarga (um)", key=f"um{key}")
    lunas = c4.checkbox("Lunas (v)", key=f"lu{key}")
    return {"account": acc, "pocket": pocket, "tag": "um" if um else "", "lunas": lunas}


# =============================================================== MANUAL
def page_manual():
    st.subheader("Catat Manual")
    typ = st.radio("Jenis", db.TYPES, horizontal=True, format_func=str.capitalize)
    d = st.date_input("Tanggal", date.today())
    amount = st.number_input("Nominal (Rp)", min_value=0, step=1000, value=0)
    cats = db.CATEGORIES_OUT if typ == "keluar" else db.CATEGORIES_IN
    cat = st.selectbox("Kategori", cats)
    desc = st.text_input("Keterangan")
    ex = extra_fields("ATM", "m")
    if st.button("Simpan", type="primary", width="stretch"):
        if amount <= 0:
            st.error("Nominal harus > 0")
        else:
            db.add_transaction(d, typ, amount, cat, desc, "manual", **ex)
            st.success(f"Tersimpan: {typ} {rp(amount)}")


# =============================================================== STRUK
@st.cache_data(show_spinner=False, max_entries=20)
def run_ocr(img_bytes):
    import ocr
    return ocr.ocr_lines(img_bytes)


def page_receipt():
    st.subheader("Scan Struk")
    tab_cam, tab_up = st.tabs(["📷 Kamera", "📁 Upload"])
    img = None
    with tab_cam:
        shot = st.camera_input("Foto struk (HP: kamera belakang)", label_visibility="collapsed")
        if shot:
            img = shot.getvalue()
    with tab_up:
        up = st.file_uploader("Gambar struk", type=["jpg", "jpeg", "png", "webp"],
                              label_visibility="collapsed")
        if up:
            img = up.getvalue()
    if not img:
        st.caption("Foto struk lurus, terang, tanpa bayangan. Hasil bisa diedit sebelum disimpan.")
        return
    with st.spinner("Membaca struk..."):
        try:
            lines = run_ocr(img)
        except Exception as e:  # noqa: BLE001
            st.error(f"OCR gagal: {e}")
            return
    if not lines:
        st.warning("Teks tidak terbaca. Coba foto ulang.")
        return
    r = parsers.parse_receipt(lines)
    if not r["found_total"]:
        st.warning("Total tidak ditemukan, isi manual.")
    d = st.date_input("Tanggal", r["date"], key="r_d")
    amount = st.number_input("Total (Rp)", min_value=0, step=500, value=int(r["amount"]), key="r_a")
    cats = db.CATEGORIES_OUT
    cat = st.selectbox("Kategori", cats, index=cats.index(r["category"]) if r["category"] in cats else len(cats) - 1, key="r_c")
    desc = st.text_input("Toko / keterangan", r["merchant"], key="r_t")
    ex = extra_fields("ATM", "r")
    if st.button("Simpan sebagai pengeluaran", type="primary", width="stretch"):
        if amount <= 0:
            st.error("Nominal harus > 0")
        else:
            db.add_transaction(d, "keluar", amount, cat, desc, "struk", **ex)
            st.success(f"Tersimpan: {rp(amount)}")
    with st.expander("Teks hasil OCR"):
        st.text("\n".join(lines))


# =============================================================== IMPORT
def preview_and_save(rows, key, source):
    df = pd.DataFrame(rows)
    for c, dv in (("account", ""), ("pocket", "Utama"), ("tag", ""), ("lunas", False)):
        if c not in df:
            df[c] = dv
    df["lunas"] = df["lunas"].astype(bool)
    if "_flag" in df:
        df["cek"] = df["_flag"]
    else:
        df["cek"] = ""
    df.insert(0, "simpan", True)
    df = df[["simpan", "date", "type", "amount", "category", "description", "account", "pocket", "tag", "lunas", "cek"]]
    st.markdown(f"**{len(df)} transaksi terbaca.** Cek & edit, lalu simpan.")
    edited = st.data_editor(
        df, hide_index=True, width="stretch", num_rows="fixed", key=f"ed_{key}",
        disabled=["cek"],
        column_config={**COL_CFG, "simpan": st.column_config.CheckboxColumn("✔", width="small"),
                       "cek": st.column_config.TextColumn("Cek", width="small")},
    )
    sel = edited[edited["simpan"]]
    real = sel[sel.category != db.TRANSFER_CAT]
    mi = int(real.loc[real.type == "masuk", "amount"].sum())
    mo = int(real.loc[real.type == "keluar", "amount"].sum())
    st.caption(f"Terpilih {len(sel)}: masuk {rp(mi)} · keluar {rp(mo)} (tanpa transfer internal)")
    if st.button(f"Simpan {len(sel)} transaksi", type="primary", width="stretch", key=f"sv_{key}"):
        out = [dict(r, source=source) for r in sel.drop(columns=["simpan", "cek"]).to_dict("records")]
        ins, skip = db.add_many(out)
        st.success(f"Tersimpan {ins}, duplikat dilewati {skip}.")
        st.session_state[key] = None


DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
UPLOAD_OPT = "📤 Upload dari komputer…"


def list_data_files(exts):
    files = [f for e in exts for f in glob.glob(os.path.join(DATA_DIR, f"*.{e}"))]
    return sorted(files, key=lambda p: os.path.basename(p).lower())


def pick_file(exts, key):
    """Dropdown file dari folder data/ (+ opsi upload). Return (bytes, nama) atau None."""
    files = list_data_files(exts)
    names = [os.path.basename(p) for p in files]
    choice = st.selectbox("File", names + [UPLOAD_OPT], key=f"pf_{key}",
                          help=f"Daftar file .{'/.'.join(exts)} di folder data/. Taruh file di sana agar muncul.")
    if choice == UPLOAD_OPT:
        up = st.file_uploader("Upload file", type=exts, key=f"up_{key}")
        return (up.getvalue(), up.name) if up else None
    with open(files[names.index(choice)], "rb") as fh:
        return fh.read(), choice


def page_import():
    st.subheader("Import")
    src = st.radio("Sumber", ["Sheet lama", "BCA", "ShopeePay"], horizontal=True)
    if src == "Sheet lama":
        import_old_sheet()
        return
    st.caption("BCA: e-statement PDF (m-BCA/KlikBCA) atau CSV/XLSX. ShopeePay: PDF/CSV/XLSX riwayat.")
    picked = pick_file(["pdf", "csv", "xlsx", "xls"], src)
    pw = st.text_input("Password PDF (jika ada)", type="password")
    acc = "ATM" if src == "BCA" else "S Pay"
    key = f"imp_{src}"
    if picked and st.button("Baca file", type="primary", width="stretch"):
        data, name = picked
        try:
            fn = parsers.parse_bca if src == "BCA" else parsers.parse_shopeepay
            rows = fn(data, name, pw or None)
            for r in rows:
                r["account"] = acc
            st.session_state[key] = rows
            if not rows:
                st.warning("Tidak ada transaksi terbaca. Format mungkin beda, lihat teks mentah di bawah.")
        except Exception as e:  # noqa: BLE001
            st.session_state[key] = None
            st.error(f"Gagal baca file: {e}")
        if name.lower().endswith(".pdf"):
            try:
                st.session_state[key + "_raw"] = parsers.pdf_to_text(data, pw or None)
            except Exception:  # noqa: BLE001
                st.session_state[key + "_raw"] = ""
    rows = st.session_state.get(key)
    if rows:
        preview_and_save(rows, key, src.lower())
    raw = st.session_state.get(key + "_raw")
    if raw:
        with st.expander("Teks mentah PDF (debug)"):
            st.text(raw[:6000])


def import_old_sheet():
    st.caption("Google Sheets → File → Download → Microsoft Excel (.xlsx), simpan ke folder data/. "
               "Format 2026 (Tanggal/Keterangan/Nominal/Sumber) dan format 2025 (Uang masuk/Uang Keluar, tanpa tanggal) "
               "dikenali otomatis.")
    picked = pick_file(["xlsx"], "sheet")
    guess = sheet_import.guess_year(picked[1], date.today().year) if picked else date.today().year
    year = st.number_input("Tahun data", 2000, 2100, guess, step=1, key=f"yr_{picked[1] if picked else ''}",
                           help="Ditebak dari nama file (mis. 'Keuangan Pribadi 25' = 2025)")
    key = "imp_sheet"
    if picked and st.button("Baca sheet", type="primary", width="stretch"):
        data, name = picked
        try:
            rows, report, flagged, pairs = sheet_import.import_workbook(data, name, int(year))
            st.session_state[key] = rows
            st.session_state[key + "_rep"] = (report, flagged, pairs)
        except Exception as e:  # noqa: BLE001
            st.session_state[key] = None
            st.error(f"Gagal baca sheet: {e}")
    rep = st.session_state.get(key + "_rep")
    if rep and st.session_state.get(key):
        report, flagged, pairs = rep
        st.markdown("**Cocokkan dengan total di sheet**")
        rdf = pd.DataFrame(report).rename(columns={"masuk_sheet": "masuk (sheet)", "keluar_sheet": "keluar (sheet)"})
        st.dataframe(rdf, hide_index=True, width="stretch")
        st.caption("Beda angka biasanya karena total sheet tidak menghitung baris tanpa Sumber atau Sumber 'Dana'. "
                   f"{pairs} pasang top-up/transfer antar sumber otomatis ditandai Transfer Internal.")
        if flagged:
            with st.expander(f"⚠️ {len(flagged)} baris perlu dicek"):
                st.text("\n".join(flagged))
    rows = st.session_state.get(key)
    if rows:
        preview_and_save(rows, key, "sheet")


# =============================================================== RIWAYAT
def page_history():
    st.subheader("Riwayat")
    c1, c2 = st.columns(2)
    today = date.today()
    start = c1.date_input("Dari", date(today.year, today.month, 1))
    end = c2.date_input("Sampai", today)
    if start > end:
        start, end = end, start
    c3, c4 = st.columns(2)
    typ = c3.selectbox("Jenis", ["semua"] + db.TYPES)
    pk = c4.selectbox("Kantong", ["semua"] + db.POCKETS)
    df = db.query(start, end, None if typ == "semua" else typ, pocket=None if pk == "semua" else pk)
    if df.empty:
        st.info("Kosong.")
        return
    df = df.drop(columns=["source"])
    df["hapus"] = False
    edited = st.data_editor(
        df, hide_index=True, width="stretch", num_rows="fixed", key="hist",
        disabled=["id"],
        column_config={**COL_CFG, "id": st.column_config.NumberColumn("ID", width="small"),
                       "hapus": st.column_config.CheckboxColumn("Hapus", width="small")},
    )
    if st.button("Simpan perubahan", type="primary", width="stretch"):
        u, d = db.apply_edits(edited)
        st.success(f"Diubah {u}, dihapus {d}.")
        st.rerun()
    st.download_button("⬇️ Unduh CSV", df.drop(columns="hapus").to_csv(index=False).encode(),
                       "transaksi.csv", "text/csv", width="stretch")


# =============================================================== FILTER BERSAMA
def period_ui(key):
    today = date.today()
    opt = st.selectbox("Periode", ["Bulan ini", "Bulan lalu", "3 bulan terakhir", "Tahun ini", "Semua", "Custom"],
                       key=f"per_{key}")
    first = today.replace(day=1)
    if opt == "Bulan ini":
        return first, date(today.year, today.month, calendar.monthrange(today.year, today.month)[1])
    if opt == "Bulan lalu":
        e = first - timedelta(days=1)
        return e.replace(day=1), e
    if opt == "3 bulan terakhir":
        m = today.month - 2
        y = today.year + (m - 1) // 12
        m = (m - 1) % 12 + 1
        return date(y, m, 1), date(today.year, today.month, calendar.monthrange(today.year, today.month)[1])
    if opt == "Tahun ini":
        return date(today.year, 1, 1), date(today.year, 12, 31)
    if opt == "Semua":
        return None, None
    c1, c2 = st.columns(2)
    s = c1.date_input("Dari", first, key=f"cs_{key}")
    e = c2.date_input("Sampai", today, key=f"ce_{key}")
    return (s, e) if s <= e else (e, s)


def filter_controls(key):
    s, e = period_ui(key)
    c1, c2 = st.columns(2)
    types = c1.multiselect("Jenis", db.TYPES, default=db.TYPES, key=f"ty_{key}")
    pockets = c2.multiselect("Kantong", db.POCKETS, default=["Utama"], key=f"pk_{key}")
    c3, c4 = st.columns(2)
    cats = c3.multiselect("Kategori", sorted(db.ALL_CATEGORIES), key=f"ct_{key}", placeholder="Semua kategori")
    accs = c4.multiselect("Sumber", db.ACCOUNTS, key=f"ac_{key}", placeholder="Semua sumber")
    inc_tr = st.checkbox("Termasuk transfer internal", key=f"tr_{key}")
    return {"start": s, "end": e, "types": types, "pockets": pockets, "cats": cats, "accs": accs, "inc_tr": inc_tr}


def load_filtered(f, start="_", end="_"):
    start = f["start"] if start == "_" else start
    end = f["end"] if end == "_" else end
    df = db.query(start, end)
    if df.empty:
        return df
    m = df.type.isin(f["types"]) & df.pocket.isin(f["pockets"])
    if f["cats"]:
        m &= df.category.isin(f["cats"])
    if f["accs"]:
        m &= df.account.replace("", "Lupa").isin(f["accs"])
    if not f["inc_tr"]:
        m &= df.category != db.TRANSFER_CAT
    return df[m]


def totals(df):
    if df.empty:
        return 0, 0
    return (int(df.loc[df.type == "masuk", "amount"].sum()), int(df.loc[df.type == "keluar", "amount"].sum()))


def delta_txt(diff):
    return None if diff == 0 else ("+" if diff > 0 else "") + rp(diff)


# =============================================================== DASHBOARD
def page_dashboard():
    st.subheader("Dashboard")
    if msg := st.session_state.pop("flash", None):
        st.success(msg)
    with st.expander("🔎 Filter", expanded=True):
        f = filter_controls("dash")

    with st.expander("➕ Tambah transaksi cepat"):
        with st.form("dash_add", clear_on_submit=True):
            c1, c2 = st.columns(2)
            typ = c1.radio("Jenis", db.TYPES, horizontal=True, format_func=str.capitalize, key="da_t")
            d = c2.date_input("Tanggal", date.today(), key="da_d")
            amount = st.number_input("Nominal (Rp)", min_value=0, step=1000, value=0, key="da_a")
            cat = st.selectbox("Kategori", db.ALL_CATEGORIES, index=db.ALL_CATEGORIES.index("Lainnya"), key="da_c")
            desc = st.text_input("Keterangan", key="da_k")
            ex = extra_fields("ATM", "d")
            if st.form_submit_button("Simpan", type="primary", width="stretch"):
                if amount <= 0:
                    st.error("Nominal harus > 0")
                else:
                    db.add_transaction(d, typ, amount, cat, desc, "manual", **ex)
                    st.session_state["flash"] = f"Tersimpan: {typ} {rp(amount)}"
                    st.rerun()

    df = load_filtered(f)
    inc, out = totals(df)
    d_inc = d_out = 0
    if f["start"] and f["end"]:  # bandingkan dengan periode sebelumnya yang sama panjang
        n = (f["end"] - f["start"]).days + 1
        pe = f["start"] - timedelta(days=1)
        pi, po = totals(load_filtered(f, pe - timedelta(days=n - 1), pe))
        d_inc, d_out = inc - pi, out - po
    k1, k2, k3 = st.columns(3)
    k1.metric("Pemasukan", rp(inc), delta=delta_txt(d_inc))
    k2.metric("Pengeluaran", rp(out), delta=delta_txt(d_out), delta_color="inverse")
    k3.metric("Selisih", rp(inc - out))
    st.caption("Panah = perubahan dibanding periode sebelumnya (panjang sama)." if f["start"] and f["end"]
               else "Periode: semua data.")
    um_total, um_n = db.utang_keluarga()
    kel = db.query(f["start"], f["end"], pocket="Keluarga")
    kel_out = int(kel.loc[kel.type == "keluar", "amount"].sum()) if not kel.empty else 0
    u1, u2, u3 = st.columns(3)
    u1.metric("Utang keluarga (belum v)", rp(um_total), help=f"{um_n} transaksi bertanda um tanpa lunas (semua waktu)")
    u2.metric("Saldo Tabungan", rp(db.pocket_balance("Tabungan")), help="Semua waktu")
    u3.metric("Keluarga (periode)", rp(kel_out), help="Pengeluaran kantong Keluarga pada periode terpilih")
    if df.empty:
        st.info("Tidak ada transaksi untuk filter ini.")
        return

    k4, k5 = st.columns(2)
    k4.metric("Jumlah transaksi", f"{len(df)}")
    days = ((f["end"] - f["start"]).days + 1) if f["start"] and f["end"] else max((max(df.date) - min(df.date)).days + 1, 1)
    k5.metric("Rata-rata pengeluaran/hari", rp(out / days))

    t1, t2, t3, t4 = st.tabs(["Tren", "Kategori", "Sumber", "Transaksi"])
    with t1:
        span = (max(df.date) - min(df.date)).days
        g = df.copy()
        g["periode"] = pd.to_datetime(g["date"]).dt.strftime("%Y-%m" if span > 62 else "%Y-%m-%d")
        pv = g.pivot_table(index="periode", columns="type", values="amount", aggfunc="sum", fill_value=0)
        for c in db.TYPES:
            if c not in pv:
                pv[c] = 0
        st.bar_chart(pv[["masuk", "keluar"]].rename(columns={"masuk": "Pemasukan", "keluar": "Pengeluaran"}),
                     stack=False)  # berdampingan, bukan ditumpuk
    with t2:
        exp = df[df.type == "keluar"]
        if exp.empty:
            st.caption("Tidak ada pengeluaran.")
        else:
            by = exp.groupby("category")["amount"].sum().sort_values(ascending=False)
            st.bar_chart(by, horizontal=True)
            st.dataframe(by.rename("Nominal").map(rp), width="stretch")
    with t3:
        by = df.assign(account=df.account.replace("", "Lupa")).pivot_table(
            index="account", columns="type", values="amount", aggfunc="sum", fill_value=0)
        st.bar_chart(by, stack=False)
    with t4:
        show = df[["date", "type", "amount", "category", "description", "account"]].head(200).copy()
        show["amount"] = show["amount"].map(rp)
        st.dataframe(show, hide_index=True, width="stretch")


# =============================================================== EKSPOR
def backup_section():
    with st.expander("💾 Backup & restore database"):
        st.caption("Di hosting gratis (Streamlit Cloud) file database bisa hilang saat app restart. "
                   "Unduh backup berkala, dan restore bila data kosong.")
        st.download_button("⬇️ Unduh backup (.db)", db.backup_bytes(), f"backup_keuangan_{date.today()}.db",
                           "application/octet-stream", width="stretch")
        up = st.file_uploader("Restore dari file backup (.db)", type=["db"], key="restore_up")
        if up:
            try:
                n = db.inspect_backup(up.getvalue())
            except ValueError as e:
                st.error(str(e))
                return
            st.warning(f"File backup berisi {n} transaksi. Database sekarang berisi {db.count_rows()} transaksi. "
                       "Restore akan MENGGANTI semua data sekarang.")
            if st.checkbox("Saya paham, ganti semua data dengan file ini", key="restore_ok") and \
                    st.button("Restore sekarang", type="primary", width="stretch"):
                st.session_state["flash"] = f"Restore selesai: {db.restore_bytes(up.getvalue())} transaksi."
                st.rerun()


def page_export():
    st.subheader("Ekspor Data")
    if msg := st.session_state.pop("flash", None):
        st.success(msg)
    backup_section()
    f = filter_controls("exp")
    df = load_filtered(f)
    if df.empty:
        st.info("Tidak ada transaksi untuk filter ini.")
        return
    inc, out = totals(df)
    st.caption(f"{len(df)} transaksi · masuk {rp(inc)} · keluar {rp(out)}")
    prev = export_utils.prepare(df).head(100)
    st.dataframe(prev, hide_index=True, width="stretch")
    s = f["start"].isoformat() if f["start"] else "awal"
    e = f["end"].isoformat() if f["end"] else "akhir"
    base = f"transaksi_{s}_{e}"
    c1, c2 = st.columns(2)
    c1.download_button("⬇️ CSV", export_utils.to_csv(df), f"{base}.csv", "text/csv", width="stretch")
    c2.download_button("⬇️ Excel (.xlsx)", export_utils.to_xlsx(df), f"{base}.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                       type="primary", width="stretch")


{
    PAGES[0]: page_manual,
    PAGES[1]: page_receipt,
    PAGES[2]: page_import,
    PAGES[3]: page_history,
    PAGES[4]: page_export,
    PAGES[5]: page_dashboard,
}[page]()
