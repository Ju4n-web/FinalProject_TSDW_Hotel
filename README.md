# Advanced Data Wrangling: Hotel Booking Demand Pipeline
## Final Project Checkpoint [Week 14]

**Course:** Teknik Sampling dan Data Wrangling (TSDW)  
**Study Program:** S-1 Sains Data, Fakultas Sains dan Analitika Data  
**Institution:** Institut Teknologi Sepuluh Nopember (ITS), Surabaya  
**Academic Year:** Semester Gasal  

### Group Members:
1. **Juan Glori** — NRP: `5052241031` (GitHub: [@Ju4n-web](https://github.com/Ju4n-web))
2. **Grandys Aldizar Santoso** — NRP: `5052251027` (GitHub: [@ssinnyyo](https://github.com/ssinnyyo))

---

## 1. Project Overview & Week 14 Checkpoint Deliverables

Proyek ini mengembangkan pipeline *end-to-end data wrangling* berbasis bukti (*evidence-based data cleaning*) menggunakan **Hotel Booking Demand Dataset** (Antonio, de Almeida, and Nunes, 2019). Dataset ini memuat data riil transaksi pemesanan kamar hotel pada dua jenis properti di Portugal: **H1 (Resort Hotel)** dan **H2 (City Hotel)**.

Berdasarkan ketentuan **Mandatory Week 14 Checkpoint**, repository ini telah memuat seluruh *deliverables* yang disyaratkan:
1. **Data Profiling & Understanding:** Pemahaman skema, unit observasi, perumusan 3 pertanyaan analitis, dan pembuatan kamus data (`reports/data_dictionary.csv`).
2. **Data Quality Assessment:** Investigasi mendalam pada 6 dimensi kualitas data, identifikasi anomali/outlier, kuantifikasi missing values dan duplikat, serta penyusunan log resmi (`reports/quality_issue_log.csv`).
3. **Cleaning & Transformation Pipeline:** Perbandingan empiris 2 strategi preprocessing, pembersihan anomali 0-tamu dan ADR negatif, imputasi ramah domain, deduplikasi terjustifikasi, dan rekayasa fitur domain perhotelan.
4. **Automated Validation:** Eksekusi 7 aturan validasi otomatis berbasis domain di `src/validation.py` dengan hasil **100% PASS**.
5. **Checkpoint Presentation:** Dokumen presentasi profesional (maksimal 5 slide) dalam format **PDF** (`reports/checkpoint_presentation.pdf`) dan **PPTX** (`reports/checkpoint_presentation.pptx`).

---

## 2. Repository Architecture

Struktur repository dirancang modular mengikuti standar reproduktifitas ilmiah:

```text
FP TSDW/
├── data/
│   ├── raw/                           # Data mentah asli (H1.csv, H2.csv, hotels.csv)
│   ├── interim/                       # Data pasca pembersihan dasar (hotel_bookings_interim.csv)
│   └── processed/                     # Data bersih siap analisis & rekayasa fitur (hotel_bookings_cleaned.csv)
├── notebooks/
│   ├── 01_data_understanding.ipynb    # Task A: Profiling, kamus data & 3 pertanyaan analitis
│   ├── 02_quality_assessment.ipynb    # Task B: Analisis 6 dimensi kualitas & log masalah
│   ├── 03_cleaning_transformation.ipynb# Task C: Komparasi strategi preprocessing & transformasi
│   └── 04_validation_eda.ipynb        # Task D & E: Validasi otomatis PASS/FAIL & preliminary EDA
├── src/
│   ├── __init__.py
│   ├── cleaning.py                    # Fungsi modular pembersihan, imputasi, dan deduplikasi
│   ├── transformation.py              # Rekayasa fitur (total_stay, total_guests, is_family, dll.)
│   └── validation.py                  # 7 aturan validasi otomatis berbasis domain
├── reports/
│   ├── data_dictionary.csv            # Kamus data lengkap 32 variabel
│   ├── quality_issue_log.csv          # Log 10 isu kualitas data terstruktur
│   ├── quality_comparison.csv         # Perbandingan indikator kualitas data (Before vs After)
│   ├── checkpoint_presentation.pdf    # Deliverable 2: Slide presentasi checkpoint (5 slides, PDF)
│   └── checkpoint_presentation.pptx   # Slide presentasi format editable PowerPoint
├── figures/
│   ├── missing_values_summary.png     # Visualisasi distribusi missing data
│   ├── outliers_adr_boxplot.png       # Boxplot deteksi pencilan ADR ($5,400)
│   └── cancellation_comparison.png    # Grafik sensitivitas cancellation rate (Strategy 1 vs 2)
├── pipeline.py                        # Script eksekusi otomasi pipeline data
├── requirements.txt                   # Daftar dependensi library Python
├── README.md                          # Dokumentasi utama proyek
└── .gitignore                         # File filter git
```

---

## 3. Dataset Profile & Summary of Quality Issues

- **Sumber Data:** Antonio, N., de Almeida, A., & Nunes, L. (2019). *Hotel booking demand datasets*. Data in Brief, 22, 41–49.
- **Unit Observasi:** Satu baris merepresentasikan satu transaksi reservasi kamar hotel.
- **Ukuran Mentah:** 119.390 baris × 32 kolom (H1: 40.060 baris, H2: 79.330 baris).

### Temuan Kualitas Data Utama (Task B):
| Issue ID | Dimensi Kualitas | Variabel Terdampak | Jumlah Kasus | % Terdampak | Tindakan Preprocessing Terpilih |
|---|---|---|---|---|---|
| **ISSUE-01** | Completeness | `company` | 112.593 | 94,31% | Diisi 0 + dibuat fitur biner `has_company` (non-korporat) |
| **ISSUE-02** | Completeness | `agent` | 16.340 | 13,69% | Diisi 0 + dibuat fitur biner `has_agent` (pemesanan langsung) |
| **ISSUE-03** | Completeness | `country` | 488 | 0,41% | Diimputasi `'Unknown'` (mencegah distorsi proporsi domestik PRT) |
| **ISSUE-04** | Completeness | `children` | 4 | 0,003% | Diimputasi median (0) dan dikonversi ke integer |
| **ISSUE-05** | Uniqueness | Seluruh kolom | 31.994 | 26,80% | Dihapus (deduplikasi data log identik PMS) |
| **ISSUE-06** | Validity | `adults`, `children`, `babies` | 180 | 0,15% | Dihapus (reservasi tanpa tamu tidak valid secara domain) |
| **ISSUE-07** | Accuracy / Outlier | `adr` | 1 | 0,0008% | Dihapus (ADR negatif -$6,38 adalah galat akuntansi) |
| **ISSUE-08** | Accuracy / Outlier | `adr` | 1 | 0,0008% | Di-winsorize / di-cap pada persentil 99.9 ($500) |
| **ISSUE-09** | Consistency | `meal` | 1.169 | 0,98% | Harmonisasi `'Undefined'` menjadi `'SC'` (*Self-Catering*) |
| **ISSUE-10** | Consistency | `market_segment`, `dist_channel` | 7 | 0,006% | Harmonisasi ke kategori modus dominan |

---

## 4. Comparison of Preprocessing Strategies & Sensitivity Analysis (Task C)

Salah satu capaian paling krusial pada checkpoint ini adalah analisis sensitivitas atas dua strategi preprocessing yang berbeda:

| Aspek Metodologi | Strategi 1 (Baseline / Naive) | Strategi 2 (Robust / Domain-Informed - Terpilih) |
|---|---|---|
| **Penanganan Missing Data** | *Listwise deletion* pada `children` & `country`; `agent`/`company` diisi 0 | Imputasi domain (`children`=0, `country`='Unknown'); indikator `has_agent` & `has_company` dibuat |
| **Deduplikasi Baris** | Mempertahankan seluruh 31.994 duplikat | Melakukan deduplikasi penuh (menghapus 31.994 baris duplikat identik) |
| **Pembersihan Anomali** | Filter sederhana `adr <= 0` dan `adr > 5000` | Filter 0-tamu, filter ADR < 0, capping ADR pada persentil 99.9 ($500) |
| **Harmonisasi Kategori** | Dibiarkan *as-is* | Harmonisasi `'Undefined'` pada `meal` menjadi `'SC'` |
| **Ukuran Dataset Akhir** | 118.898 baris × 32 kolom | **87.229 baris × 40 kolom** (siap analisis) |

### Dampak Kritis terhadap Metrik Analitis (Sensitivity Analysis):
- **Cancellation Rate:**
  - Data Mentah: **37,04%**
  - Strategi 1 (Retain Duplicates): **37,02%**
  - Strategi 2 (Deduplicated Robust): **27,49%**
  - **Kesimpulan Metodologis:** Mempertahankan duplikat menggelembungkan estimasi tingkat pembatalan sebesar **+9,5 poin persentase**. Duplikat pada dataset ini timbul karena re-entri log PMS atau pemesanan rombongan (*group bookings*) yang dibatalkan secara massal, sehingga mendistorsi estimasi probabilitas pembatalan individual.
- **Average Daily Rate (ADR):**
  - Data mentah terdistorsi pencilan tunggal $5.400 (standar deviasi terganggu).
  - Strategi 2 menghasilkan mean ADR yang stabil sebesar **$105,15** dengan deviasi standar yang wajar ($48,24).

---

## 5. Automated Data Validation Suite (Task D)

Tujuh aturan validasi otomatis telah diimplementasikan dalam `src/validation.py` dan dievaluasi pada dataset hasil pemrosesan:

| Rule ID | Nama Pengujian Validasi | Kriteria Domain | Status Sebelum | Status Sesudah |
|---|---|---|:---:|:---:|
| **VAL-01** | Required Columns Presence | 12 kolom analitis utama wajib ada | PASS | **PASS** |
| **VAL-02** | Guest Count Domain Validity | `adults + children + babies >= 1` | FAIL (180 kasus) | **PASS (0 kasus)** |
| **VAL-03** | ADR Domain & Outlier Constraint | ADR non-negatif dan $\le \$500$ | FAIL (negatif & $5.400) | **PASS** |
| **VAL-04** | Meal Category Integrity | Hanya berisi `{'BB', 'HB', 'FB', 'SC'}` | FAIL (`Undefined`) | **PASS** |
| **VAL-05** | Critical Columns Completeness | 0 missing pada variabel inti | FAIL | **PASS (0 nulls)** |
| **VAL-06** | Arrival Datetime Parse Consistency | 100% tanggal kedatangan ter-parse ISO | FAIL | **PASS (100% valid)** |
| **VAL-07** | Stay Duration Non-Negative | `total_stay >= 0` | PASS | **PASS** |

---

## 6. How to Reproduce and Run

Untuk menjalankan dan memvalidasi seluruh pipeline secara lokal:

```bash
# 1. Clone repository
git clone https://github.com/Ju4n-web/FinalProject_TSDW_Hotel.git
cd FinalProject_TSDW_Hotel

# 2. Buat virtual environment (opsional namun disarankan)
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Install seluruh dependensi pustaka
pip install -r requirements.txt

# 4. Jalankan pipeline pembersihan data & pembuatan laporan
python pipeline.py
```

Notebooks dapat dieksekusi secara interaktif melalui Jupyter:
```bash
jupyter notebook notebooks/
```

---

## 7. Individual Contributions & Milestone Roadmap

### Pembagian Kontribusi Individu (50% : 50%):
- **Juan Glori (NRP: 5052241031):**
  - Perancangan pemahaman data, formulasi unit observasi, pembuatan kamus data (`notebooks/01_data_understanding.ipynb`).
  - Desain strategi imputasi missing data & rekayasa fitur domain (`src/transformation.py`).
  - Pembuatan slide presentasi checkpoint (PDF & PPTX) dan arsitektur repository.
- **Grandys Aldizar Santoso (NRP: 5052251027):**
  - Asesmen mendalam 6 dimensi kualitas data & kompilasi issue log (`notebooks/02_quality_assessment.ipynb`).
  - Implementasi fungsi pembersihan anomali, outlier capping ADR, harmonisasi kategori (`src/cleaning.py`).
  - Perancangan aturan validasi otomatis 7 rules (`src/validation.py`) dan komparasi indikator sebelum-sesudah.

### Roadmap Selanjutnya (Weeks 15–16):
- **Week 15:** Analisis Eksplorasi Data (EDA) lanjutan yang menjawab 3 pertanyaan analitis dengan minimal 4 visualisasi dan 2 tabel ringkasan mendalam; pemodelan interaksi faktor pembatalan.
- **Week 16:** Publikasi resmi di Kaggle Notebook, finalisasi laporan teknis (`final_report.md`), pengujian reproduktifitas pada *clean container*, dan presentasi akhir.

---

## 8. Academic Integrity & AI Disclosure
Sesuai dengan ketentuan Bagian 10 *Final Project Instructions*, proyek ini menggunakan bantuan AI (sebagai alat produktivitas dan pemrograman) untuk membantu akselerasi penulisan skrip pipeline, pembuatan struktur slide, dan formatting dokumentasi. Seluruh kode, justifikasi metodologis, dan hasil validasi telah diverifikasi secara manual oleh kedua anggota kelompok.
