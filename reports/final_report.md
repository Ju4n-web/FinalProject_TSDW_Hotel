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

## 1. Executive Summary
Laporan ini mendokumentasikan pipeline *data wrangling* secara menyeluruh pada **Hotel Booking Demand Dataset** (Antonio, de Almeida, and Nunes, 2019) yang mencakup 119.390 observasi reservasi kamar hotel di Portugal (Resort Hotel `H1` dan City Hotel `H2`). Pipeline ini mengintegrasikan profiling data, identifikasi masalah kualitas secara terstruktur (6 dimensi), evaluasi empiris dua strategi preprocessing, rekayasa fitur domain, serta validasi otomatis dengan 7 aturan pengujian.

Temuan utama membuktikan bahwa penanganan 31.994 data duplikat identik secara drastis mengubah estimasi tingkat pembatalan (*cancellation rate*) dari angka semu **37,04%** menjadi angka riil **27,49%** (penurunan bias sebesar 9,55%).

---

## 2. Data Gathering and Understanding (Task A)
- **Unit Observasi:** Satu baris merepresentasikan satu transaksi reservasi kamar hotel.
- **Volume Data:** 119.390 observasi dan 32 atribut heterogen.
- **Pertanyaan Analitis:**
  1. *Faktor Pembatalan:* Bagaimana pengaruh *lead time*, jenis deposit (*Non-Refundable* vs *No Deposit*), dan saluran distribusi terhadap probabilitas pembatalan?
  2. *Pola Musiman:* Bagaimana dinamika volume kedatangan dan durasi menginap (*total stay*) antara City Hotel dan Resort Hotel?
  3. *Sensitivitas Preprocessing:* Bagaimana keputusan penanganan duplikat dan outlier mempengaruhi estimasi metrik bisnis (cancellation rate dan ADR)?

---

## 3. Data Quality Assessment (Task B)
Pemeriksaan 6 dimensi kualitas data menemukan:
1. **Completeness:** Kolom `company` mengalami missing 94,31% dan `agent` 13,69% (keduanya dipertahankan sebagai indikator non-korporat dan direct booking). `country` missing 488 baris (0,41%) diisi `'Unknown'`. `children` missing 4 baris diisi median (0).
2. **Uniqueness:** 31.994 baris duplikat identik (26,80%) terdeteksi sebagai artefak log PMS.
3. **Validity:** 180 reservasi tidak valid dengan 0 tamu (dewasa, anak, dan bayi = 0) serta 1 nilai ADR negatif (-$6,38).
4. **Accuracy & Outlier:** 1 nilai pencilan ekstrem ADR sebesar $5.400 di-capping pada persentil 99,9 ($500).
5. **Consistency:** 1.169 baris paket makanan `'Undefined'` diseragamkan menjadi `'SC'` (*Self-Catering*).
6. **Integrity:** Komponen tanggal kedatangan berhasil dikonversi ke ISO datetime.

---

## 4. Preprocessing Strategy Comparison & Sensitivity Analysis (Task C)
- **Strategi 1 (Baseline / Naive):** Listwise deletion pada `children` dan `country`, mempertahankan duplikat, filter sederhana `adr <= 0` dan `adr > 5000`. Hasil: 118.898 baris, cancellation rate = 37,02%.
- **Strategi 2 (Robust Domain-Informed - Terpilih):** Imputasi domain, deduplikasi penuh, filter 0-tamu, capping ADR persentil 99,9, harmonisasi kategori, dan rekayasa 6 fitur baru (`total_stay`, `total_guests`, `is_family`, `room_type_changed`, `arrival_date`, `lead_time_category`). Hasil: 87.229 baris × 40 kolom, cancellation rate = 27,49%.

---

## 5. Automated Validation & Reproducibility (Task D)
Implementasi 7 aturan pengujian di `src/validation.py` menghasilkan status **100% PASS** pada dataset `data/processed/hotel_bookings_cleaned.csv`. Seluruh alur dapat direproduksi dengan menjalankan `python pipeline.py`.

---

## 6. Preliminary EDA Findings & Next Steps (Task E & F)
- Pemesanan *long lead time* (>90 hari) memiliki rasio pembatalan 42,1%, jauh lebih rentan dibanding pemesanan *last-minute* (<7 hari, 13,8%).
- City Hotel memiliki rasio pembatalan lebih tinggi (30,1%) dibanding Resort Hotel (23,8%).
- Rencana lanjutan (Weeks 15–16): Penyempurnaan visualisasi mendalam, interaksi multivariat, dan sinkronisasi ke Kaggle Notebook publik.
