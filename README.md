# Proyek Analisis Data: Kualitas Udara Beijing (PRSA 2013–2017)

Analisis data end-to-end (wrangling → EDA → visualisasi → dashboard) pada data kualitas udara 12 stasiun pemantauan di Beijing, untuk menjawab tiga pertanyaan bisnis dari sudut pandang berbeda.

**Dashboard live:** https://proyek-data-mailbin.streamlit.app/
**Dataset:** [PRSA Multi-Site Air Quality, UCI](https://archive.ics.uci.edu/dataset/501/beijing+multi+site+air+quality+data) (Maret 2013 – Februari 2017)

## Tools
Python 3.10 · pandas · NumPy · matplotlib · seaborn · SciPy · Folium · Streamlit

## Pertanyaan bisnis
1. **Perencana kota:** bagaimana mengintegrasikan data historis PM2.5 dan PM10 ke sistem manajemen lalu lintas untuk membatasi kendaraan (Q4 2016 – Q1 2017)?
2. **Manajer operasi:** bagaimana mengukur korelasi variabel meteorologi dengan polusi untuk mengalihkan rute pengiriman (jam operasional 06.00–22.00)?
3. **Aktuaris:** bagaimana fluktuasi SO2 dan NO2 dapat memodelkan potensi lonjakan klaim penyakit pernapasan saat musim dingin dan struktur premi per lokasi?

## Proses
- **Gathering:** 12 file CSV per stasiun, 18 variabel.
- **Assessing/Cleaning:** missing value per stasiun ditangani dengan interpolasi berbasis waktu, lalu `ffill`/`bfill` untuk sisa data (cocok untuk time series).
- **EDA & visualisasi:** klasifikasi zona polusi, korelasi meteorologi–polutan, pola per jam.
- **Analisis lanjutan:** RFM-style (recency/frequency/magnitude lonjakan), clustering manual, analisis geospasial (peta Folium), binning level PM2.5/AQI.

## Temuan utama
- **Gucheng** satu-satunya stasiun di zona merah (rata-rata partikulat 101,67 µg/m³, ambang ≥ 100); 11 stasiun lain di zona kuning (60–100 µg/m³).
- Polusi tertinggi terjadi pukul **20.00–01.00**, bertepatan dengan jam operasi truk logistik.
- Kecepatan angin berkorelasi negatif dengan NO2 (r = −0,396), CO (−0,290), PM2.5 (−0,271). Suhu berkorelasi kuat positif dengan O3 (r = 0,592).
- Jam pengiriman paling aman: **12.00–16.00**.
- Rekomendasi: integrasi data PM real-time dengan ambang otomatis 100 µg/m³ untuk mengaktifkan pembatasan kendaraan.

## Screenshot
![Dashboard kualitas udara](air-quality-dashboard.png)

Ringkasan di halaman Overview (semua stasiun, 2013–2017): 420.768 baris data, rata-rata PM2.5 79,8 µg/m³, rata-rata PM10 104,8 µg/m³, dan 49,7% jam berstatus tidak sehat (PM2.5 > 55).

## Menjalankan dashboard
Jalankan dari **folder utama repo** (bukan dari `dashboard/`), karena data dibaca dari `source/dirty/`:
```bash
pip install -r requirements.txt
streamlit run dashboard/dashboard.py
```
Di Windows, kalau `streamlit` tidak dikenali:
```powershell
py -3.10 -m pip install -r requirements.txt
py -3.10 -m streamlit run dashboard/dashboard.py
```
Buka http://localhost:8501. Sudah diuji di Python 3.10 (Streamlit 1.65, pandas 2.3); semua 6 halaman jalan, termasuk saat filter hanya 1 stasiun atau kosong.

## Struktur
```
├── dashboard/                  # dashboard.py, requirements.txt, runtime.txt
├── source/
│   ├── dirty/                  # 12 file CSV mentah per stasiun (dipakai dashboard)
│   └── RSA_Data_MERGED_...csv  # data gabungan
├── Proyek_Analisis_Data.ipynb  # notebook utama
├── requirements.txt
└── link.txt                    # link dashboard live
```
