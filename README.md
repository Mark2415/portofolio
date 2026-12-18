# Proyek Akhir: Menyelesaikan Permasalahan Perusahaan Jaya Jaya Institute Students

## Business Understanding

Jaya Jaya Institut merupakan salah satu institusi pendidikan perguruan yang telah berdiri sejak tahun 2000. Hingga saat ini ia telah mencetak banyak lulusan dengan reputasi yang sangat baik. Akan tetapi, terdapat banyak juga siswa yang tidak menyelesaikan pendidikannya alias dropout.

Jumlah dropout yang tinggi ini tentunya menjadi salah satu masalah yang besar untuk sebuah institusi pendidikan. Oleh karena itu, Jaya Jaya Institut ingin mendeteksi secepat mungkin siswa yang mungkin akan melakukan dropout sehingga dapat diberi bimbingan khusus.

### Permasalahan Bisnis


1. Apakah profil demografis siswa saat ini sudah mencerminkan target pasar institusi?
2. Seberapa besar kerugian institusi akibat tingginya angka dropout?
3. Apakah kriteria seleksi penerimaan siswa sudah efektif memprediksi kelulusan?
4. Apakah program beasiswa yang ada sudah cukup efektif sebagai instrumen retensi siswa?
5. Apakah tekanan finansial menjadi hambatan utama siswa dalam menyelesaikan studi?

### Cakupan Proyek

### Tujuan Utama
Menganalisis profil demografi siswa dan mengidentifikasi pengaruh status beasiswa terhadap tingkat dropout untuk menjawab pertanyaan bisnis terkait faktor risiko dan intervensi preventif.

#### 1. Distribusi Demografi
- **Demografi dasar**: Usia, jenis kelamin, kewarganegaraan
- **Status siswa**: Internasional vs lokal, tipe kehadiran
- **Distribusi mata kuliah**: Berdasarkan jenis kelamin dan status internasional
- **Distribusi nilai masuk**: Berdasarkan usia dan status siswa

#### 2. Analisis Beasiswa
- **Distribusi status beasiswa**: Proporsi siswa penerima vs non-penerima
- **Korelasi beasiswa dengan status siswa**: Dropout rate penerima vs non-penerima beasiswa
- **Analisis finansial**: Status utang mahasiswa dan hubungannya dengan beasiswa
- **Segmentasi**: Beasiswa berdasarkan kategori siswa (usia, jenis kelamin, mata kuliah)

#### 3. Output yang Dihasilkan
- Visualisasi distribusi demografi (histogram, pie chart, bar chart)
- Heatmap korelasi antar variabel demografi dan beasiswa
- Tabel ringkasan statistik deskriptif
- Insight tentang kelompok siswa berisiko tinggi dropout
- Rekomendasi untuk program beasiswa yang lebih efektif

### Persiapan

Sumber data: [Dataset Students Performance (Dicoding)](https://github.com/dicodingacademy/dicoding_dataset/tree/bce7a57a496d083716138922bc5839b5c30fa4ea/students_performance) sesuai dengan instruksi dari submission proyek ini.

Setup environment:
- buat directory env\
python -m venv venv 

- pindah ke directory\
venv\Scripts\activate

- isntall liabry yang dibutuh kan\
pip install -r requirements.txt


## Business Dashboard[Dashboard Jaya Jaya Institut](https://public.tableau.com/app/profile/melvin.cdcc325d6y0626/viz/Book1_17869458976800/Dashboard5?publish=yes)

### Analisis Dashboard Jaya Jaya Institut

### Pertayaan 1 — Apakah profil demografis siswa mencerminkan target pasar?

**Gender Distribution**
- Female jauh lebih dominan (~2900) vs Male (~1600)
- Proporsi dropout Female lebih kecil secara relatif dibanding Male
- Graduate Female lebih tinggi, artinya Female lebih berhasil menyelesaikan studi

**Marital Status vs Tuition**
- Pola kritis: siswa **Unpaid + Single, Divorced, Legally Separated** memiliki proporsi dropout (merah) sangat tinggi, hampir mendominasi
- Siswa **Paid** di semua status perkawinan punya proporsi Graduate lebih sehat
- **Widower + Unpaid** = 100% merah (dropout), meski populasinya kecil

**Age Distribution**
- Kelompok **Under 20** adalah yang terbesar, namun proporsi Graduate-nya juga tinggi
- Kelompok **25-29 dan 30+** memiliki proporsi dropout yang jauh lebih besar secara relatif
- Makin tua usia masuk, makin tinggi risiko dropout

**Application Mode**
- Didominasi jalur reguler (2nd/3rd Phase General Contingent)
- Jalur khusus (Azores, Madeira, International) porsinya kecil

**Insight Utama**
> Profil siswa didominasi perempuan muda (<20 tahun) jalur reguler. Siswa laki-laki, berusia lebih tua, dan dengan tuition unpaid adalah segmen berisiko tinggi.

### Pertayaan 2 — Seberapa besar kerugian institusi akibat tingginya angka dropout?

**Angka Kunci**
| Metrik | Nilai |
|---|---|
| Total Dropout | 1.421 siswa |
| Dropout Rate | 32.12% |
| Estimasi Kerugian | Rp457.000 |

*Catatan: Satuan kerugian kemungkinan dalam ribuan/juta tergantung asumsi unit cost per siswa*

**Kerugian per Course (Top 5)**
| Course | Kerugian |
|---|---|
| Management (Evening Attendance) | Rp47.000 |
| Agronomy | Rp44.000 |
| Management | Rp44.000 |
| Journalism and Communication | Rp40.000 |
| Advertising & Marketing Mgmt | Rp32.000 |

- **Management (Evening)** jadi beban terbesar, konsisten dengan tipe kehadiran yang lebih rentan dropout
- Kelas malam secara umum memiliki siswa yang lebih tua dan bekerja, sehingga lebih rawan

**Insight Utama**
> Program Evening Attendance dan jurusan besar (Management, Agronomy) menjadi sumber kerugian terbesar. Intervensi sebaiknya diprioritaskan di sini.

### Pertayaan 3 — Apakah kriteria seleksi sudah efektif memprediksi kelulusan?

**Scatter Admission vs Previous Grade**
- Tidak ada pola klaster yang jelas antara ketiga status (Graduate, Dropout, Enrolled)
- Titik-titik menyebar merata, menunjukkan **nilai masuk bukan prediktor kuat** secara mandiri

**Box Plot Previous Grade**
- Graduate memiliki median Previous Grade tertinggi
- Dropout dan Enrolled relatif lebih rendah, tapi overlap besar
- Distribusi tidak cukup terpisah untuk dijadikan cut-off andal

**Heatmap Grade vs Status**
| Previous Grade | High Admission (>120) | Medium (100-120) | Low (<100) |
|---|---|---|---|
| High (>120) | 27.09% dropout | 40.41% | 58.82% |
| Low (<100) | 50.00% dropout | 0% | — |
| Medium (100-120) | 43.78% | 38.05% | 41.67% |

- Kombinasi **Previous Grade High + Admission High** punya dropout terendah (27%)
- **Previous Grade Low + Admission High** masih 50% dropout — nilai masuk tinggi tidak menjamin retensi

**Threshold Accuracy: 54%**
> Hanya 54% akurasi threshold saat ini. Kriteria seleksi yang ada **tidak cukup efektif** memprediksi kelulusan. Perlu variabel tambahan (finansial, demografi) untuk seleksi yang lebih baik.

### Pertayaan 4 — Apakah program beasiswa sudah cukup efektif sebagai instrumen retensi?

**Dropout Rate per Scholarship**
| Status Beasiswa | Dropout Rate |
|---|---|
| No (Non-penerima) | ~39% |
| Yes (Penerima) | ~13% |

Selisih **26 poin persentase** — beasiswa terbukti sangat signifikan menekan dropout.

**Status per Scholarship**
- Non-penerima: populasi besar (~3.300), proporsi Graduate dan Enrolled lebih kecil secara relatif
- Penerima: populasi lebih kecil (~1.100), tapi didominasi **Graduate (hijau)**

**Dropout Rate Scholarship vs Age**
- Kelompok **25-29 dan 30+** punya dropout tertinggi, bahkan di penerima beasiswa pun tetap tinggi (biru)
- **Under 20** punya dropout rate terendah, beasiswa sangat efektif di kelompok ini
- Kesimpulan: beasiswa efektif, tapi **tidak cukup untuk mengatasi risiko usia tua**

**Insight Utama**
> Beasiswa adalah instrumen retensi paling kuat yang tersedia. Namun cakupannya terbatas. Perluasan program ke segmen 25-29 tahun dan 30+ perlu dipertimbangkan karena kelompok ini tetap dropout meski ada beasiswa.

### Pertayaan 5 — Apakah tekanan finansial menjadi hambatan utama?

**Angka Kunci: Gap Dropout Rate = 26.51%**

**Dropout Rate per Debtor Status**
| Status | Dropout Rate |
|---|---|
| Debtor (memiliki utang) | 62.03% |
| Non-Debtor | 28.28% |

Selisih hampir **2x lipat** — utang adalah sinyal risiko sangat kuat.

**Dropout Rate per Tuition Status**
| Status Tuition | Dropout Rate |
|---|---|
| Unpaid | 86.55% |
| Paid | 24.74% |

> Siswa dengan tuition unpaid hampir pasti dropout (86.55%). Ini adalah **indikator paling prediktif** di seluruh dashboard.

**Heatmap Debtor vs Tuition**
- Kombinasi **Debtor + Unpaid** = nilai odds tertinggi (merah gelap, mendekati 19.55)
- Non-Debtor + Paid = risiko paling rendah (hijau)
- Debtor + Paid masih dropout rate tinggi, artinya **riwayat utang saja sudah berbahaya** meski tuition sudah dibayar

**Age vs Debtor**
- Non-Debtor: distribusi usia jauh lebih muda (puncak di bawah 20K)
- Debtor: usia lebih tua, konsisten dengan temuan bahwa siswa tua lebih rentan

**Insight Utama**
> Tekanan finansial adalah hambatan **terbesar dan paling terukur**. Tuition unpaid (86.55% dropout) dan debtor status (62.03%) harus jadi trigger utama sistem early warning.


## Menjalankan Sistem Machine Learning

Proyek ini memakai **Python 3.10**. Jalankan dari folder utama proyek:
```powershell
py -3.10 -m pip install -r dashboard/requirements.txt
py -3.10 -m streamlit run dashboard/prediksi.py
```
Hentikan aplikasi dengan `ctrl + c`.

![Aplikasi prediksi](assets/jaya-prediction-app.png)

Aplikasi memuat `dashboard/model_pipeline.joblib`, yaitu StandardScaler yang di-fit pada data training dan Random Forest hasil tuning, sehingga skala input sama persis dengan saat training. `scikit-learn` harus versi **1.5.2** karena model disimpan dengan versi tersebut.

Sistem prediksi juga sudah di-deploy ke Streamlit Cloud: [Jaya Jaya Institute Students Dropout Prediction](https://jaya-jaya-institute-student-dropout-predict.streamlit.app/).

### Performa Model
Random Forest (500 trees, max_depth 20, `class_weight='balanced'`) dengan 11 fitur yang berkorelasi ≥ 0.1 terhadap status.

| Evaluasi | Accuracy | Recall Dropout | F1 Dropout |
|---|---|---|---|
| Notebook (SMOTE sebelum split) | 91.4% | 88% | 91% |
| Data uji asli tanpa data sintetis (SMOTE hanya di train) | **86.8%** | **79.9%** | **82.5%** |

Baris kedua adalah angka yang lebih jujur: pada notebook, SMOTE dijalankan sebelum train/test split sehingga data uji ikut berisi baris sintetis.

## Conclusion

Proyek ini berhasil membangun sistem prediksi dropout mahasiswa Jaya Jaya Institut menggunakan pendekatan machine learning berbasis data historis 4.424 mahasiswa dengan tingkat dropout sebesar 32.12%.

| Faktor Risiko | Dropout Rate | Prioritas Intervensi |
|---|---|---|
| Tuition Unpaid | 86.55% | Sangat Tinggi |
| Debtor | 62.03% | Sangat Tinggi |
| Usia 25-29 / 30+ | ~70-80% | Tinggi |
| Non-penerima Beasiswa | ~39% | Tinggi |
| Threshold Seleksi Saat Ini | 54% akurasi | Perlu Perubahan |
| Laki-laki, Evening Attendance | Di atas rata-rata | Sedang |

**Performa Model**
Model terbaik yang dipilih untuk deployment menghasilkan performa yang memadai dalam mendeteksi mahasiswa berisiko dropout, dengan mempertimbangkan keseimbangan antara akurasi, Precision, Recall, dan F1-Score. Prioritas evaluasi diberikan pada nilai **Recall kelas Dropout**, karena biaya kesalahan melewatkan mahasiswa yang benar-benar akan dropout (False Negative) jauh lebih mahal bagi institusi dibandingkan kesalahan menandai mahasiswa aman sebagai berisiko (False Positive).

Dari hasil analisis dan pemodelan, diperoleh beberapa temuan kritis:

- Status pembayaran biaya kuliah (`Tuition_Unpaid`) dan status utang (`Debtor`) adalah dua prediktor terkuat dropout, dengan dropout rate masing-masing mencapai **86.55%** dan **62.03%**.
- Mahasiswa tanpa beasiswa memiliki risiko dropout **3x lebih tinggi** dibandingkan penerima beasiswa (39% vs 13%), menunjukkan bahwa tekanan finansial adalah hambatan utama keberlangsungan studi.
- Kelompok usia **25 tahun ke atas**, khususnya yang mengikuti kelas malam (*Evening Attendance*), merupakan segmen paling rentan yang selama ini belum mendapat intervensi memadai.
- Kriteria seleksi penerimaan berbasis nilai akademik saja hanya menghasilkan akurasi prediksi **54%**, jauh di bawah potensi model machine learning yang mengintegrasikan variabel finansial dan demografi.
- Program studi **Management (Evening Attendance)** dan **Agronomy** menjadi penyumbang kerugian finansial terbesar bagi institusi akibat tingginya angka dropout.

## Rekomendasi Action Items
Berikut beberapa rekomendasi strategis yang dapat diambil oleh institusi untuk menekan angka dropout, memaksimalkan retensi, dan mengurangi kerugian finansial berdasarkan temuan analisis:

*   **Implementasi Sistem Peringatan Dini (Early Warning System) Berbasis Risiko Finansial**
    Mengingat temuan bahwa siswa dengan tunggakan biaya (`Unpaid`) memiliki risiko dropout hingga 86.55%, institusi harus segera membangun sistem monitoring otomatis. Sistem ini akan memberikan alert instan kepada tim administrasi dan akademik begitu siswa terdeteksi gagal bayar di awal periode, memungkinkan intervensi cepat berupa negosiasi pembayaran atau penangguhan sementara sebelum status mereka berubah menjadi "Dropout".

*   **Reformulasi Program Beasiswa dengan Skema "Retensi Berbasis Risiko"**
    Memperluas cakupan beasiswa tidak hanya untuk siswa berprestasi akademik, tetapi juga memprioritaskan siswa berisiko tinggi (usia 25+, status Debtor, dan kelas Evening). Beasiswa ini dapat dikondisikan dengan kewajiban kehadiran atau bimbingan khusus, karena data menunjukkan penerima beasiswa memiliki tingkat dropout yang jauh lebih rendah (13%) dibandingkan non-penerima (39%).

*   **Penyediaan Skema Pembayaran Fleksibel dan Program Penangguhan Utang**
    Menghadapi tekanan finansial sebagai hambatan utama, institusi perlu meluncurkan opsi cicilan biaya kuliah per bulan (bukan per semester) dengan bunga 0% atau keringanan cicilan bagi siswa yang teridentifikasi sebagai "Debtor". Ini akan langsung menargetkan akar masalah dropout tertinggi (siswa yang tidak bisa membayar biaya penuh sekaligus).

*   **Program Pendampingan Akademik dan Psikologis Khusus untuk Siswa Dewasa & Kelas Malam**
    Mengingat kelompok usia 25+ dan siswa kelas malam (Evening Attendance) memiliki risiko tinggi, institusi perlu menyediakan program bimbingan belajar yang disesuaikan dengan jadwal kerja mereka, serta pusat konseling yang memahami dinamika siswa yang bekerja. Fokus intervensi ini adalah pada manajemen waktu dan keseimbangan beban kerja-studi untuk mencegah kelelahan yang berujung pada dropout.

*   **Revitalisasi Kriteria Seleksi Penerimaan dengan Integrasi Profil Finansial**
    Merevisi model seleksi penerimaan siswa dengan memasukkan variabel non-akademik (seperti status ekonomi, riwayat utang, dan kesanggupan pembayaran) sebagai bobot penting di samping nilai akademik. Hal ini bertujuan untuk menyaring calon siswa yang memiliki potensi finansial untuk bertahan hingga lulus, meningkatkan akurasi prediksi kelulusan dari 54% menjadi lebih tinggi dan mengurangi kerugian institusi di masa depan.

*   **Penerapan Dashboard Real-Time untuk Monitoring Retensi per Program Studi**
- Melakukan peninjauan dan pemantauan lebih lanjut terhadap siswa yang saat ini sedang terdaftar (enrolled)  prediksi kemungkinan siswa untuk tidak lulus/dropout melalui sistem yang telah dibangun menggunakan teknologi machine learning melalui website prediksi [berikut ini](https://jaya-jaya-institute-student-dropout-predict.streamlit.app/ 'Jaya Jaya Institute Students Dropout Prediction').
