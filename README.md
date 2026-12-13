# Hotel Booking Demand — Data Wrangling Pipeline

**Mata Kuliah:** Teknik Sampling dan Data Wrangling (TSDW)  
**Program Studi:** S-1 Sains Data, Fakultas Sains dan Analitika Data  
**Kampus:** Institut Teknologi Sepuluh Nopember (ITS), Surabaya  

### Anggota Kelompok:
1. **Juan Glori** — NRP: `5052241031` (GitHub: [@Ju4n-web](https://github.com/Ju4n-web))
2. **Grandys Aldizar Santoso** — NRP: `5052251027` (GitHub: [@ssinnyyo](https://github.com/ssinnyyo))

---

## 1. Gambaran Proyek
Proyek ini membangun pipeline *data wrangling* end-to-end menggunakan **Hotel Booking Demand Dataset** (Antonio, de Almeida, & Nunes, 2019) yang mencakup 119.390 data pemesanan kamar di **H1 (Resort Hotel)** dan **H2 (City Hotel)** Portugal tahun 2015–2017. Setiap tahap dilengkapi dengan alasan/justifikasi pemilihan metode, perbandingan strategi cleaning, validasi otomatis, dan Exploratory Data Analysis (EDA).

---

## 2. Struktur Repository

```text
FinalProject_TSDW_Hotel/
├── data/
│   ├── raw/                           # Data mentah asli (H1.csv, H2.csv, hotels.csv)
│   ├── interim/                       # Data setelah cleaning dasar (hotel_bookings_interim.csv)
│   └── processed/                     # Data bersih + fitur baru (hotel_bookings_cleaned.csv)
├── notebooks/
│   ├── 01_data_understanding.ipynb    # Task A: Eksplorasi awal, skema, kamus data & pertanyaan analisis
│   ├── 02_quality_assessment.ipynb    # Task B: Cek 6 dimensi kualitas data & issue log
│   ├── 03_cleaning_transformation.ipynb# Task C: Perbandingan Strategi 1 vs 2, integrasi H1+H2, & fitur baru
│   ├── 04_validation_eda.ipynb        # Task D & E: Validasi 7 aturan PASS/FAIL & EDA (4+ grafik, 2 tabel)
│   └── 05_kaggle_publication.ipynb    # Task F: Ringkasan lengkap siap publikasi di Kaggle
├── src/
│   ├── __init__.py
│   ├── cleaning.py                    # Fungsi cleaning, imputasi, capping ADR, deduplikasi
│   ├── transformation.py              # Feature engineering & agregasi bulanan
│   └── validation.py                  # 7 aturan validasi otomatis (PASS/FAIL)
├── reports/
│   ├── data_dictionary.csv            # Kamus data 32 variabel
│   ├── quality_issue_log.csv          # Log 10 temuan masalah kualitas data & justifikasinya
│   ├── quality_comparison.csv         # Perbandingan kualitas Before vs After
│   ├── final_report.md                # Laporan akhir proyek
│   └── Presentasi_CheckPoint.pdf      # Slide presentasi checkpoint (5 halaman)
├── figures/
│   ├── missing_values_summary.png     # Grafik missing values pada data mentah
│   ├── outliers_adr_boxplot.png       # Boxplot ADR sebelum & sesudah capping $500
│   ├── cancellation_comparison.png    # Perbandingan cancellation rate Strategi 1 vs 2
│   ├── eda_leadtime_deposit.png       # Cancellation rate per lead time & deposit type
│   ├── eda_monthly_arrivals.png       # Pola musiman kedatangan City vs Resort Hotel
│   └── eda_market_segment.png         # Cancellation rate per market segment & hotel
├── pipeline.py                        # Script utama untuk menjalankan ulang seluruh pipeline
├── requirements.txt                   # Daftar library Python yang dibutuhkan
└── README.md
```

---

## 3. Ringkasan Temuan & Keputusan Wrangling

| Masalah (Task B) | Jumlah | Keputusan & Justifikasi (Task C) |
|---|---:|---|
| `company` & `agent` missing | 112.593 & 16.340 | Bukan error (tamu individu/direct booking). Diisi `0` + dibuatkan flag `has_company` & `has_agent` |
| `country` missing | 488 | Diisi `'Unknown'` agar tidak memperbesar proporsi Portugal (`PRT`) secara buatan |
| `children` missing | 4 | Diisi median `0` dan diubah ke integer karena semua baris memiliki tamu dewasa |
| Baris duplikat identik | 31.994 | Dihapus (deduplikasi) agar tidak menggelembungkan *cancellation rate* (+9,5%) |
| Reservasi 0 tamu | 180 | Dihapus karena tidak valid secara domain (tidak ada tamu yang menginap) |
| `adr` negatif (`-$6,38`) & ekstrem (`$5.400`) | 1 & 1 | ADR negatif dihapus; outlier `$5.400` di-cap di persentil 99,9 (`$500`) |
| `meal` `'Undefined'` | 1.169 | Diseragamkan ke `'SC'` (*Self Catering*) sesuai definisi dataset |

### Ringkasan Hasil EDA (Task E):
1. **Dampak Deduplikasi:** Membiarkan duplikat membuat *cancellation rate* terlihat **37,04%** (atau **37,58%** di Strategi 1), padahal angka bersihnya **27,52%**.
2. **Faktor Pembatalan:** Pemesanan `lead_time > 365 hari` punya rasio batal **46,5%** dibanding `0–7 hari` yang hanya **13,8%**.
3. **City vs Resort Hotel:** City Hotel lebih padat dan lebih sering dibatalkan (**30,1%** vs **23,5%**), sedangkan tamu Resort Hotel rata-rata menginap lebih lama (**4,38** vs **3,08 malam**). Puncak kunjungan terjadi di bulan **Juli–Agustus**.

---

## 4. Cara Menjalankan Ulang (Reproducibility)

Pipeline menggunakan *relative path* sehingga bisa langsung dijalankan di lingkungan Python mana saja:

```bash
# 1. Clone repository
git clone https://github.com/Ju4n-web/FinalProject_TSDW_Hotel.git
cd FinalProject_TSDW_Hotel

# 2. Install dependensi
pip install -r requirements.txt

# 3. Jalankan seluruh pipeline (cleaning, feature engineering, grafik, laporan, & validasi)
python pipeline.py
```

---

## 5. Pembagian Kontribusi & Publikasi

- **Juan Glori (5052241031):** Pemahaman data & kamus data (Task A), desain perbandingan strategi cleaning & feature engineering (Task C), penyusunan notebook Kaggle & laporan akhir.
- **Grandys Aldizar Santoso (5052251027):** Asesmen 6 dimensi kualitas & issue log (Task B), implementasi pembersihan outlier & harmonisasi (`src/cleaning.py`), validasi otomatis 7 aturan (`src/validation.py`), dan visualisasi EDA (Task D & E).
- **Kaggle Notebook:** [FP TSDW - Hotel Booking Demand (Kaggle)](https://www.kaggle.com/code/juanglori/fp-tsdw)

---

## 6. Pengakuan Penggunaan AI (Academic Integrity)
Sesuai Bagian 10 *Final Project Instructions*, proyek ini memanfaatkan bantuan tools AI sebagai pendamping pemrograman dalam menyusun kerangka script pipeline dan merapikan dokumentasi. Seluruh kode, angka hasil eksekusi, justifikasi metodologi, dan validasi telah dijalankan dan diperiksa secara langsung oleh kedua anggota kelompok.
