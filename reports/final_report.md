# Final Project Report
## Advanced Data Wrangling: From Raw Data to Reproducible Data Products
### Studi Kasus: Hotel Booking Demand Dataset

**Mata Kuliah:** Teknik Sampling dan Data Wrangling (TSDW)  
**Program Studi:** S-1 Sains Data, Fakultas Sains dan Analitika Data  
**Institusi:** Institut Teknologi Sepuluh Nopember (ITS), Surabaya  

**Disusun Oleh Kelompok:**
1. **Juan Glori** (NRP: 5052241031) - GitHub: [@Ju4n-web](https://github.com/Ju4n-web)
2. **Grandys Aldizar Santoso** (NRP: 5052251027) - GitHub: [@ssinnyyo](https://github.com/ssinnyyo)

---

## 1. Ringkasan Eksekutif
Laporan ini mendokumentasikan proses *data wrangling* lengkap pada **Hotel Booking Demand Dataset** (Antonio, de Almeida, & Nunes, 2019) yang berisi 119.390 transaksi reservasi hotel di Portugal (Resort Hotel `H1` dan City Hotel `H2`). Pipeline yang kami bangun mencakup profiling data, asesmen kualitas pada 6 dimensi, perbandingan empiris dua strategi preprocessing, feature engineering, integrasi tabel, validasi otomatis 7 aturan, serta Exploratory Data Analysis (EDA).

Temuan paling penting dari proyek ini menunjukkan bahwa keputusan menghapus 31.994 baris duplikat identik menurunkan angka *cancellation rate* dari **37,04%** (data mentah) menjadi **27,52%** (data bersih). Selisih sekitar 9,5 poin persentase ini membuktikan bahwa tahap *data cleaning* sangat mempengaruhi kesimpulan bisnis.

---

## 2. Pengumpulan & Pemahaman Data (Task A)
- **Unit Observasi:** Satu baris data mewakili satu transaksi pemesanan kamar hotel.
- **Volume Data Awal:** 119.390 baris dan 32 kolom (`H1.csv`: 40.060 baris; `H2.csv`: 79.330 baris).
- **Pertanyaan Analisis:**
  1. Faktor operasional apa (`lead_time`, `deposit_type`, `market_segment`) yang paling memicu pembatalan pemesanan?
  2. Bagaimana pola musiman kedatangan tamu dan lama menginap antara City Hotel dan Resort Hotel?
  3. Seberapa besar pengaruh keputusan preprocessing (deduplikasi dan penanganan outlier) terhadap metrik cancellation rate dan rata-rata ADR?

---

## 3. Asesmen Kualitas Data (Task B)
Dari pengecekan 6 dimensi kualitas data (didokumentasikan lengkap di `reports/quality_issue_log.csv`), ditemukan 10 masalah utama:
1. **Completeness:** `company` kosong 94,31% dan `agent` kosong 13,69% — keduanya bukan error, melainkan tamu individu/pesan langsung, sehingga diisi `0` + dibuatkan flag `has_company` & `has_agent`. `country` kosong 488 baris (0,41%) diisi `'Unknown'` agar tidak membias ke Portugal (`PRT`). `children` kosong 4 baris diisi median `0` dan diubah ke integer.
2. **Uniqueness:** 31.994 baris duplikat identik (26,80%) yang mendongkrak cancellation rate secara semu.
3. **Validity:** 180 reservasi cacat dengan 0 tamu (`adults + children + babies == 0`) dan 1 baris ADR negatif (`-$6,38`).
4. **Accuracy / Outlier:** 1 nilai ekstrem ADR sebesar `$5.400` (padahal tertinggi berikutnya `~$508`), di-capping pada persentil 99,9 (`$500`).
5. **Consistency:** 1.169 baris pada `meal` berlabel `'Undefined'` disamakan menjadi `'SC'` (*Self-Catering*), serta 7 baris `'Undefined'` pada `market_segment` dan `distribution_channel` disamakan ke modus.
6. **Integrity:** Komponen tahun, bulan, dan tanggal digabungkan menjadi kolom `arrival_date` bertipe datetime.

---

## 4. Perbandingan Strategi Cleaning, Transformasi & Integrasi (Task C)
- **Strategi 1 (Baseline / Naif):** *Listwise deletion* pada `children` dan `country`, mempertahankan seluruh duplikat, dan filter sederhana `adr <= 0` serta `adr > 5000`. Hasil: 118.898 baris, cancellation rate = **37,58%**.
- **Strategi 2 (Robust / Domain-Informed - Terpilih):** Imputasi berbasis konteks hotel, deduplikasi penuh, filter 0-tamu dan ADR negatif, capping ADR di `$500`, harmonisasi kategori, serta penambahan 6 fitur baru (`total_stay`, `total_guests`, `is_family`, `room_type_changed`, `arrival_date`, `lead_time_category`). Hasil: **87.229 baris × 40 kolom**, cancellation rate = **27,52%**.
- **Integrasi Data (Task C4):** Memverifikasi integrasi `H1.csv` + `H2.csv` terhadap `hotels.csv` (119.390 baris, 32 kolom cocok) serta menghasilkan tabel agregasi bulanan (`aggregate_monthly_summary`).

---

## 5. Validasi Otomatis & Reproduksibilitas (Task D)
Tujuh aturan validasi domain pada `src/validation.py` menghasilkan **7/7 PASS** pada dataset hasil cleaning (`data/processed/hotel_bookings_cleaned.csv`), dibandingkan 4 FAIL pada data mentah. Seluruh pipeline menggunakan *relative path* sehingga dapat dijalankan ulang di komputer mana saja lewat perintah `python pipeline.py`.

---

## 6. Hasil Exploratory Data Analysis & Temuan Utama (Task E)
Berdasarkan 4 visualisasi utama di `figures/` dan 2 tabel ringkasan di `notebooks/04_validation_eda.ipynb`:

1. **Pengaruh Lead Time & Deposit Type (Q1):** Pemesanan jauh hari (`>365` hari) memiliki cancellation rate **46,5%** dan `91–365` hari sebesar **41,0%**, jauh lebih tinggi dibanding *last-minute* (`0–7` hari) yang hanya **13,8%**. Segmen *Online TA* memiliki rasio batal sekitar 35%, sedangkan segmen *Corporate* hanya ~12%.
2. **Pola Musiman City vs Resort Hotel (Q2):** Kedua hotel mengalami puncak kunjungan pada musim panas (**Juli–Agustus**) dan titik terendah pada musim dingin (**November–Januari**). City Hotel memiliki volume lebih besar dan cancellation rate lebih tinggi (**30,1%**) dibanding Resort Hotel (**23,5%**), sedangkan tamu Resort Hotel menginap lebih lama rata-rata (**4,38 malam** vs **3,08 malam**).
3. **Dampak Preprocessing terhadap Hasil Analisis (Q3):** Tanpa deduplikasi, angka cancellation rate membengkak **+9,5 poin persentase** (`37,04%` vs `27,52%`), yang dapat menyesatkan manajemen hotel dalam perencanaan kapasitas dan strategi *overbooking*.

### Keterbatasan & Potensi Bias Preprocessing
- **Asumsi Penghapusan Duplikat:** Karena tidak ada ID transaksi unik, menghapus seluruh baris duplikat identik berasumsi tidak ada dua tamu berbeda yang memesan di hari dan spesifikasi yang persis sama.
- **Capping ADR ($500):** Membatasi ADR di `$500` menjaga kestabilan rata-rata, namun berpotensi menekan nilai asli jika ada analisis khusus kamar mewah (*luxury suite*).
- **Imputasi `'Unknown'` pada Negara:** Mencegah bias ke Portugal, tetapi menambah kategori buatan sebesar 0,41% data.
- **Cakupan Data:** Data terbatas pada periode 2015–2017 di Portugal sehingga belum tentu mencerminkan pola pemesanan pasca-pandemi atau wilayah lain.
