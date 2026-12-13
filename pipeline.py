"""
pipeline.py - Script utama untuk menjalankan seluruh proses data wrangling
Mulai dari data raw -> cleaning -> feature engineering -> validasi -> simpan laporan & grafik.
"""

import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Pakai relative path biar bisa dijalankan di laptop mana saja
base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(base_dir)

from src.cleaning import apply_strategy_1_baseline, apply_strategy_2_robust, harmonize_categories
from src.transformation import add_engineered_features, aggregate_monthly_summary
from src.validation import run_all_validations

print("Loading raw hotels.csv...")
raw_path = os.path.join(base_dir, "data", "raw", "hotels.csv")
df_raw = pd.read_csv(raw_path)
print("Raw shape:", df_raw.shape)

# 1. Data Dictionary
data_dict = []
for col in df_raw.columns:
    sample_val = str(df_raw[col].dropna().iloc[0]) if not df_raw[col].dropna().empty else ""
    dtype = str(df_raw[col].dtype)
    null_count = int(df_raw[col].isnull().sum())
    unique_count = int(df_raw[col].nunique())
    data_dict.append({
        "Variable": col,
        "DataType": dtype,
        "NullCount": null_count,
        "NullPct": round(null_count / len(df_raw) * 100, 2),
        "UniqueValues": unique_count,
        "SampleValue": sample_val
    })
df_dict = pd.DataFrame(data_dict)
df_dict.to_csv(os.path.join(base_dir, "reports", "data_dictionary.csv"), index=False)
print("Data dictionary saved.")

# 2. Quality Issue Log
issue_log = [
    {
        "Issue_ID": "ISSUE-01",
        "Category": "Completeness",
        "Dimension": "Missing Values",
        "Variable": "company",
        "Count": 112593,
        "Percentage": 94.31,
        "Evidence": "112,593 missing entries (NaN)",
        "Proposed_Treatment": "Impute with 0 (No Company) and create indicator variable has_company",
        "Justification": "Missing di company artinya tamu pesan sebagai individu bukan lewat perusahaan, bukan error sistem."
    },
    {
        "Issue_ID": "ISSUE-02",
        "Category": "Completeness",
        "Dimension": "Missing Values",
        "Variable": "agent",
        "Count": 16340,
        "Percentage": 13.69,
        "Evidence": "16,340 missing entries (NaN)",
        "Proposed_Treatment": "Impute with 0 (Direct Booking) and create indicator variable has_agent",
        "Justification": "Tamu pesan langsung ke hotel tanpa perantara travel agent, jadi wajar kalau kosong."
    },
    {
        "Issue_ID": "ISSUE-03",
        "Category": "Completeness",
        "Dimension": "Missing Values",
        "Variable": "country",
        "Count": 488,
        "Percentage": 0.41,
        "Evidence": "488 missing values (NaN)",
        "Proposed_Treatment": "Impute with 'Unknown' string category",
        "Justification": "Kalau diisi modus (PRT/Portugal), nanti proporsi tamu lokal jadi kebesaran. Lebih aman pakai 'Unknown'."
    },
    {
        "Issue_ID": "ISSUE-04",
        "Category": "Completeness",
        "Dimension": "Missing Values",
        "Variable": "children",
        "Count": 4,
        "Percentage": 0.003,
        "Evidence": "4 missing entries (NaN)",
        "Proposed_Treatment": "Impute with median value (0) and cast to integer",
        "Justification": "Cuma 4 baris yang kosong dan semuanya ada tamu dewasa, jadi masuk akal dianggap tidak bawa anak (0)."
    },
    {
        "Issue_ID": "ISSUE-05",
        "Category": "Uniqueness",
        "Dimension": "Duplicate Records",
        "Variable": "All columns",
        "Count": 31994,
        "Percentage": 26.80,
        "Evidence": "31,994 exact duplicate rows across all 32 features",
        "Proposed_Treatment": "Deduplicate dataset (drop identical rows)",
        "Justification": "Dataset tidak punya booking ID unik. Kalau duplikat identik dibiarkan, angka pembatalan bakal menggelembung."
    },
    {
        "Issue_ID": "ISSUE-06",
        "Category": "Validity",
        "Dimension": "Invalid Observations",
        "Variable": "adults, children, babies",
        "Count": 180,
        "Percentage": 0.15,
        "Evidence": "180 rows where adults == 0, children == 0, and babies == 0",
        "Proposed_Treatment": "Filter out records where total guests == 0",
        "Justification": "Tidak mungkin ada reservasi kamar tapi jumlah tamunya 0 semua, kemungkinan besar salah input sistem."
    },
    {
        "Issue_ID": "ISSUE-07",
        "Category": "Accuracy / Outliers",
        "Dimension": "Domain Anomaly",
        "Variable": "adr",
        "Count": 1,
        "Percentage": 0.0008,
        "Evidence": "Negative ADR record: -6.38",
        "Proposed_Treatment": "Filter out negative ADR values",
        "Justification": "Harga kamar per malam tidak mungkin negatif, kemungkinan ini transaksi refund atau koreksi."
    },
    {
        "Issue_ID": "ISSUE-08",
        "Category": "Accuracy / Outliers",
        "Dimension": "Extreme Outlier",
        "Variable": "adr",
        "Count": 1,
        "Percentage": 0.0008,
        "Evidence": "ADR extreme value: $5400.0 (next highest is ~$508)",
        "Proposed_Treatment": "Cap/Winsorize at 99.9th percentile ($500)",
        "Justification": "Ada 1 baris bernilai $5,400 padahal tertinggi berikutnya cuma ~$508, jadi di-cap di $500 biar rata-rata tidak ketarik."
    },
    {
        "Issue_ID": "ISSUE-09",
        "Category": "Consistency",
        "Dimension": "Category Inconsistency",
        "Variable": "meal",
        "Count": 1169,
        "Percentage": 0.98,
        "Evidence": "1,169 records labeled as 'Undefined'",
        "Proposed_Treatment": "Harmonize 'Undefined' to 'SC' (Self Catering)",
        "Justification": "Berdasarkan dokumentasi dataset asli, 'Undefined' dan 'SC' artinya sama-sama tanpa paket makan."
    },
    {
        "Issue_ID": "ISSUE-10",
        "Category": "Consistency",
        "Dimension": "Category Inconsistency",
        "Variable": "market_segment, distribution_channel",
        "Count": 7,
        "Percentage": 0.006,
        "Evidence": "2 rows Undefined market segment, 5 rows Undefined distribution channel",
        "Proposed_Treatment": "Harmonize Undefined to dominant mode (Online TA / TA/TO)",
        "Justification": "Jumlahnya sangat kecil (7 baris), diseragamkan ke kategori terbanyak biar kolom kategorik bersih."
    }
]
df_issue = pd.DataFrame(issue_log)
df_issue.to_csv(os.path.join(base_dir, "reports", "quality_issue_log.csv"), index=False)
print("Quality issue log saved.")

# 3. Figures (Task B & C)
figures_dir = os.path.join(base_dir, "figures")
os.makedirs(figures_dir, exist_ok=True)

# Fig 1: Missing values bar
plt.figure(figsize=(8, 4))
missing = df_raw.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)
plt.bar(missing.index, missing.values, color="#1f77b4")
plt.title("Missing Values pada Dataset Mentah", fontsize=12, fontweight="bold")
plt.xlabel("Variabel")
plt.ylabel("Jumlah Missing")
for i, v in enumerate(missing.values):
    plt.text(i, v + 1500, f"{v:,} ({v/len(df_raw)*100:.1f}%)", ha="center", fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(figures_dir, "missing_values_summary.png"), dpi=200)
plt.close()

# Fig 2: ADR Boxplot before and after capping
plt.figure(figsize=(9, 4))
plt.subplot(1, 2, 1)
plt.boxplot(df_raw["adr"], orientation="horizontal")
plt.title("ADR Mentah (Outlier Ekstrem: $5,400)", fontsize=10, fontweight="bold")
plt.xlabel("ADR ($)")

plt.subplot(1, 2, 2)
adr_cleaned = df_raw["adr"].clip(lower=0, upper=500)
plt.boxplot(adr_cleaned, orientation="horizontal")
plt.title("ADR Setelah Capping ($500)", fontsize=10, fontweight="bold")
plt.xlabel("ADR ($)")
plt.tight_layout()
plt.savefig(os.path.join(figures_dir, "outliers_adr_boxplot.png"), dpi=200)
plt.close()

# 4. Pipeline Execution: Strategy 1 vs Strategy 2
df_strat1 = apply_strategy_1_baseline(df_raw)
df_strat2 = apply_strategy_2_robust(df_raw)
df_processed = add_engineered_features(df_strat2)

# Save interim and processed data
interim_path = os.path.join(base_dir, "data", "interim", "hotel_bookings_interim.csv")
processed_path = os.path.join(base_dir, "data", "processed", "hotel_bookings_cleaned.csv")
df_strat2.to_csv(interim_path, index=False)
df_processed.to_csv(processed_path, index=False)
print(f"Interim dataset saved: {interim_path}")
print(f"Processed dataset saved: {processed_path}. Shape: {df_processed.shape}")

# Fig 3: Strategy comparison on cancellation rate
plt.figure(figsize=(7.5, 4.2))
raw_cancel_pct = df_raw["is_canceled"].mean() * 100
s1_cancel_pct = df_strat1["is_canceled"].mean() * 100
s2_cancel_pct = df_processed["is_canceled"].mean() * 100

labels = ["Raw Data\n(Semua Baris)", "Strategi 1\n(Duplikat Disimpan)", "Strategi 2\n(Duplikat Dihapus)"]
bars = plt.bar(
    labels,
    [raw_cancel_pct, s1_cancel_pct, s2_cancel_pct],
    color=["#7f7f7f", "#ff7f0e", "#2ca02c"],
    width=0.55
)
plt.title("Sensitivitas Cancellation Rate: Raw vs Strategi 1 vs Strategi 2", fontsize=11, fontweight="bold", pad=12)
plt.ylabel("Cancellation Rate (%)", fontsize=10)
plt.xticks(fontsize=10, fontweight="bold")
for b in bars:
    y = b.get_height()
    plt.text(b.get_x() + b.get_width() / 2, y + 1.0, f"{y:.2f}%", ha="center", fontsize=11, fontweight="bold")
plt.ylim(0, 45)
plt.tight_layout()
plt.savefig(os.path.join(figures_dir, "cancellation_comparison.png"), dpi=300)
plt.close()

# Fig 4 (EDA): Lead time & Deposit type cancellation
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
lt_cancel = df_processed.groupby("lead_time_category", observed=False)["is_canceled"].mean() * 100
axes[0].bar(range(len(lt_cancel)), lt_cancel.values, color="#2b5c8f")
axes[0].set_xticks(range(len(lt_cancel)))
axes[0].set_xticklabels(["0-7h", "8-30h", "31-90h", "91-365h", ">365h"], fontsize=9)
axes[0].set_title("Cancellation Rate per Kategori Lead Time", fontsize=10, fontweight="bold")
axes[0].set_ylabel("Cancellation Rate (%)")
axes[0].set_ylim(0, 55)
for i, v in enumerate(lt_cancel.values):
    axes[0].text(i, v + 1.2, f"{v:.1f}%", ha="center", fontsize=9, fontweight="bold")

dep_cancel = df_processed.groupby("deposit_type")["is_canceled"].mean() * 100
axes[1].bar(dep_cancel.index, dep_cancel.values, color=["#4c9f70", "#d95f02", "#7570b3"])
axes[1].set_title("Cancellation Rate per Jenis Deposit", fontsize=10, fontweight="bold")
axes[1].set_ylabel("Cancellation Rate (%)")
axes[1].set_ylim(0, 110)
for i, v in enumerate(dep_cancel.values):
    axes[1].text(i, v + 2.0, f"{v:.1f}%", ha="center", fontsize=9, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(figures_dir, "eda_leadtime_deposit.png"), dpi=200)
plt.close()

# Fig 5 (EDA): Monthly arrivals City vs Resort Hotel
months_order = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]
monthly_arrivals = df_processed.groupby(["arrival_date_month", "hotel"])["is_canceled"].count().unstack().reindex(months_order)
plt.figure(figsize=(10, 4.2))
plt.plot(range(12), monthly_arrivals["City Hotel"], marker="o", label="City Hotel", linewidth=2)
plt.plot(range(12), monthly_arrivals["Resort Hotel"], marker="s", label="Resort Hotel", linewidth=2)
plt.xticks(range(12), [m[:3] for m in months_order])
plt.title("Pola Musiman Kedatangan Tamu: City Hotel vs Resort Hotel", fontsize=11, fontweight="bold")
plt.xlabel("Bulan Kedatangan")
plt.ylabel("Jumlah Reservasi")
plt.legend()
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(figures_dir, "eda_monthly_arrivals.png"), dpi=200)
plt.close()

# Fig 6 (EDA): Cancellation Rate by Market Segment & Hotel
seg_cancel = (df_processed.groupby(["market_segment", "hotel"])["is_canceled"].mean() * 100).unstack()
seg_cancel = seg_cancel.loc[seg_cancel.mean(axis=1).sort_values(ascending=True).index]
ax = seg_cancel.plot(kind="barh", figsize=(9, 4.5), color=["#1f77b4", "#ff7f0e"])
plt.title("Cancellation Rate per Market Segment dan Tipe Hotel", fontsize=11, fontweight="bold")
plt.xlabel("Cancellation Rate (%)")
plt.ylabel("Market Segment")
plt.legend(title="Tipe Hotel")
plt.tight_layout()
plt.savefig(os.path.join(figures_dir, "eda_market_segment.png"), dpi=200)
plt.close()

# 5. Quality Comparison (Before vs After)
raw_duplicates = int(df_raw.duplicated().sum())
raw_nulls = int(df_raw.isnull().sum().sum())
raw_zero_guests = int(((df_raw["adults"] == 0) & (df_raw["children"].fillna(0) == 0) & (df_raw["babies"] == 0)).sum())
raw_invalid_adr = int((df_raw["adr"] < 0).sum() + (df_raw["adr"] > 1000).sum())

clean_duplicates = int(df_processed.duplicated().sum())
clean_nulls = int(df_processed.isnull().sum().sum())
clean_zero_guests = int((df_processed["total_guests"] == 0).sum())
clean_invalid_adr = int((df_processed["adr"] < 0).sum() + (df_processed["adr"] > 1000).sum())

comp = [
    {"Indicator": "Total Records", "Raw_Dataset": len(df_raw), "Processed_Dataset": len(df_processed), "Status": "Berkurang ~32rb baris duplikat/cacat"},
    {"Indicator": "Duplicate Records", "Raw_Dataset": raw_duplicates, "Processed_Dataset": clean_duplicates, "Status": "100% Teratasi"},
    {"Indicator": "Missing Entries (Cells)", "Raw_Dataset": raw_nulls, "Processed_Dataset": clean_nulls, "Status": "100% Ditangani"},
    {"Indicator": "Zero-Guest Records", "Raw_Dataset": raw_zero_guests, "Processed_Dataset": clean_zero_guests, "Status": "Dihapus"},
    {"Indicator": "ADR Domain Violations", "Raw_Dataset": raw_invalid_adr, "Processed_Dataset": clean_invalid_adr, "Status": "Dibersihkan & Di-cap"},
    {"Indicator": "Cancellation Rate", "Raw_Dataset": f"{raw_cancel_pct:.2f}%", "Processed_Dataset": f"{s2_cancel_pct:.2f}%", "Status": "Lebih Representatif"}
]
df_comp = pd.DataFrame(comp)
df_comp.to_csv(os.path.join(base_dir, "reports", "quality_comparison.csv"), index=False)
print("Quality comparison saved.")

# 6. Automated Validation
val_raw = run_all_validations(df_raw)
val_clean = run_all_validations(df_processed)
print("\nValidation Raw:")
print(val_raw[["Rule_ID", "Check_Name", "Status"]].to_string(index=False))
print("\nValidation Clean:")
print(val_clean[["Rule_ID", "Check_Name", "Status"]].to_string(index=False))
print("\nPIPELINE COMPLETED SUCCESSFULLY!")
