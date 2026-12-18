# 💰 Personal Finance Tracker — Catatan Keuangan (Streamlit + SQLite)

![Dashboard (data demo)](assets/finance-dashboard.png)
*Screenshot memakai data demo buatan, bukan data pribadi.*

**Peran saya:** perancangan & pengembangan penuh: data pipeline (OCR struk, parser mutasi BCA/ShopeePay, importer Google Sheet lama dengan rekonsiliasi total), skema SQLite + migrasi, dashboard KPI, ekspor, dan tes otomatis (pytest + CI).

**Skill yang ditunjukkan:** data cleaning & parsing teks semi-terstruktur (regex, PDF, Excel), rekonsiliasi data, deduplikasi berbasis hash, desain KPI dashboard, Streamlit, SQLite, pandas, pytest/GitHub Actions.

Aplikasi pencatat keuangan pribadi yang jalan di desktop dan HP.

**Fitur**
- Scan struk (OCR offline) → dicatat sebagai pengeluaran
- Catat manual masuk/keluar, dengan sumber (ATM/S Pay/Cash/Dana), kantong (Utama/Tabungan/Keluarga), utang keluarga (`um`) dan lunas (`v`)
- Import laporan bulanan **BCA** dan **ShopeePay** (PDF/CSV/XLSX)
- Import **Google Sheet lama** (format 2026 dan 2025 dikenali otomatis, dengan pencocokan total)
- **Dashboard** (halaman awal): filter, KPI Pemasukan/Pengeluaran/Selisih, grafik
- **Ekspor** CSV/Excel dengan filter tanggal, jenis, kategori
- Backup & restore database, login password opsional

## Jalankan lokal
Gunakan **Python 3.12**.
```bash
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Buka http://localhost:8501. Data tersimpan di `data/finance.db` (dibuat otomatis, tidak ikut Git).

Dari HP (satu WiFi): `streamlit run app.py --server.address 0.0.0.0`, lalu buka `http://<IP-laptop>:8501`. Kamera langsung butuh HTTPS; di HP lewat WiFi lokal pakai tab **Upload** (menawarkan ambil foto).

## Import
Taruh file di folder `data/` lalu pilih dari dropdown **File** (atau upload).
- **Sheet lama**: Google Sheets → File → Download → .xlsx. Tahun ditebak dari nama file (`... 25.xlsx` = 2025). Format 2025 tidak punya tanggal/sumber, jadi tanggal diisi tgl 1 bulan tab (bisa diedit di Riwayat).
- Kode di keterangan: `(um)` utang keluarga, `v` lunas, `(d)` atau `∆` darurat (dianggap Transfer Internal, tidak dihitung masuk/keluar), `(u nama)`/`(b nama)` utang/bayar.
- Tabel pencocokan membandingkan hasil import dengan total di sheet. Baris bertanggal tebakan ada di panel ⚠️.
- BCA: e-statement PDF (isi password PDF bila ada) atau CSV/XLSX. Import ulang file yang sama aman (duplikat dilewati).

## Deploy (GitHub + Streamlit Community Cloud)
1. **Repo privat** (data keuangan!). `.gitignore` sudah mengecualikan `data/`, `*.db`, `*.xlsx`, `secrets.toml`.
   ```bash
   git init && git add . && git commit -m "Catatan keuangan"
   git branch -M main
   git remote add origin https://github.com/<user>/<repo>.git
   git push -u origin main
   ```
2. share.streamlit.io → **New app** → pilih repo, branch `main`, file `app.py`. Di **Advanced settings** pilih **Python 3.12**.
3. Di **Secrets** isi `app_password = "password-kuat"` (contoh: `.streamlit/secrets.toml.example`). Tanpa ini siapa pun yang tahu URL bisa membuka data.
4. `packages.txt` memasang library sistem untuk OCR secara otomatis.

⚠️ **Penyimpanan di hosting gratis tidak permanen.** File SQLite bisa hilang saat app restart/redeploy. Gunakan **Ekspor → Backup & restore database** (unduh `.db` berkala, restore bila kosong). Untuk penyimpanan permanen, pindahkan ke database online (mis. Turso/Supabase), atau jalankan di komputer/VPS sendiri.

## Struktur
```
app.py            UI Streamlit (semua halaman)
db.py             SQLite, migrasi skema, backup/restore
parsers.py        parser struk, BCA, ShopeePay, kategori otomatis
sheet_import.py   importer Google Sheet lama (2026 & 2025)
export_utils.py   bangun CSV/XLSX
ocr.py            OCR struk (RapidOCR)
tests/            pytest (CI: .github/workflows/tests.yml)
```

## Tes
`pip install pytest reportlab` lalu `pytest -q`

## Perbaikan terbaru
- Tanggal struk tetap terbaca saat OCR menempelkan jam ke tanggal (`12/11/202610:21`), plus tes regresi.
- Grafik Tren & Sumber kini batang berdampingan (`stack=False`), bukan ditumpuk, agar pemasukan vs pengeluaran bisa dibandingkan langsung.
- Riwayat: rentang tanggal terbalik otomatis ditukar (sebelumnya selalu "Kosong").
- Label dibuat netral: kantong "Keluarga" dan "utang keluarga" (DB lama otomatis dimigrasi).
