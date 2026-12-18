# LearnGuard: Early Warning Siswa Berisiko (Bagian Data Science)

Bagian Data Science dari **LearnGuard**, capstone tim CC26-PSU030: sistem peringatan dini yang mendeteksi siswa berisiko gagal atau mengundurkan diri dari pola interaksi mereka di Virtual Learning Environment (VLE).

Saya mengerjakan bagian **Data Science** (pembersihan data, EDA, pertanyaan bisnis, pemodelan ML, dan dashboard Streamlit) bersama rekan tim DS. Bagian AI (API model) dan Full Stack (web app) dikerjakan anggota tim lain.

- Repo tim: [LearnGuard-Proyek-CC26-PSU030](https://github.com/Mark2415/LearnGuard-Proyek-CC26-PSU030)
- Dashboard live: https://learnguard-data.streamlit.app/
- Web app tim: https://capstonebare-bbnf-merry-novias-projects.vercel.app/

## Tools
Python 3.11 · pandas · NumPy · matplotlib · seaborn · SciPy · scikit-learn · XGBoost · Streamlit

## Data
[Open University Learning Analytics Dataset (OULAD), UCI](https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset): 7 tabel (siswa, registrasi, tugas, nilai, VLE, klik VLE harian). Data mentah tidak disertakan di branch ini karena `studentVle.csv` berukuran 433 MB; unduh dari tautan UCI ke `data/dirty/`.

## Pertanyaan bisnis
1. Berapa rata-rata klik mingguan (`sum_click`) pada 4 minggu pertama yang membedakan siswa lulus (Pass/Distinction) dengan siswa berisiko?
2. Bagaimana korelasi selisih waktu pengumpulan tugas pertama (`date_submitted` vs deadline) dengan skor akhir?
3. Kelompok demografi mana (`highest_education` atau `disability`) yang aktivitas VLE-nya turun paling drastis selama 4 minggu pertama?

## Proses
1. **Data preparation:** penggabungan 7 tabel, cek kualitas data, agregasi klik mingguan.
2. **EDA:** menjawab 3 pertanyaan bisnis di atas.
3. **Feature engineering:** 31 fitur per siswa, antara lain klik minggu 1–4, tren dan laju pertumbuhan klik, minggu aktif, status dan keterlambatan submit, serta demografi (one-hot).
4. **Modeling:** Logistic Regression, Random Forest, Gradient Boosting (weighted), dan XGBoost dengan 5-fold stratified CV, dilanjutkan threshold tuning.

## Hasil model
27.795 siswa; data uji 5.559 siswa (rasio kelas 58:42).

| Model | ROC-AUC (CV) | ROC-AUC (test) | F1 macro |
|---|---|---|---|
| Gradient Boosting (weighted) | 0.720 | **0.721** | 0.657 |
| XGBoost | **0.721** | 0.720 | 0.659 |
| Random Forest | 0.716 | 0.716 | 0.647 |
| Logistic Regression | 0.710 | 0.712 | 0.659 |

- Threshold optimal untuk XGBoost: **0.55** (F1 macro tertinggi). Menurunkan threshold ke 0.30 menaikkan recall siswa berisiko ke **0.91**, cocok jika tujuan utamanya tidak melewatkan siswa berisiko.
- **Model produksi: XGBoost**, dipilih karena ROC-AUC CV-nya tertinggi. Threshold di-tuning untuk model yang sama, lalu model di-fit ulang pada seluruh data (`model_xgboost.pkl`, `threshold.pkl`, `feature_names.pkl`). Artefak ini dipakai oleh API tim AI.

## Dashboard
![Dashboard LearnGuard](assets/learnguard-dashboard.png)

Tiga halaman: **Stat Data Bersih** (ringkasan kualitas data), **Pertanyaan Bisnis** (3 analisis interaktif), dan **Model MLM** (performa model, threshold tuning, feature importance).

Proyek ini memakai **Python 3.11**. Jalankan dari folder `code/dashboard`:
```powershell
cd code/dashboard
py -3.11 -m pip install -r requirements.txt
py -3.11 -m streamlit run dashboard.py
```
Sudah diuji di Python 3.11 dengan versi library dari `requirements.txt` (Streamlit 1.45, pandas 2.2.3): ketiga halaman dan semua pilihan pertanyaan bisnis jalan tanpa error, dan model XGBoost berhasil dimuat (XGBoost 3.2.0, scikit-learn 1.8.0).

## Struktur
```
├── code/
│   ├── main.ipynb                 # notebook utama (prep, EDA, modeling)
│   └── dashboard/                 # dashboard.py, requirements.txt, data & gambar untuk dashboard
├── data/
│   └── processed/                 # df_final, data mingguan, df_model, artefak model
└── laporan_teknis_learnguard.pdf  # laporan teknis tim
```

## Tim
Sesuai daftar author di repo tim: [Andri Agustian](https://github.com/Andri1302), [juliuskristover67](https://github.com/juliuskristover67), [louisaurelius343](https://github.com/louisaurelius343), [Merry](https://github.com/Merry-Novia), [RidwanRmdhan](https://github.com/RidwanRmdhan), dan saya ([Mark2415](https://github.com/Mark2415)).
