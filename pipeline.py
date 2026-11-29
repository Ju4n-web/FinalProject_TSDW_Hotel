"""
run_pipeline.py - Pipeline execution script for generating reports, figures, and datasets
"""

import os
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

base_dir = r"c:\Users\VICTUS\OneDrive\Documents\Semester 5\TSDW\FP TSDW"
sys.path.append(base_dir)

from src.cleaning import apply_strategy_1_baseline, apply_strategy_2_robust, harmonize_categories
from src.transformation import add_engineered_features, aggregate_monthly_summary
from src.validation import run_all_validations

print("Loading raw hotels.csv...")
raw_path = os.path.join(base_dir, "data/raw/hotels.csv")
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
df_dict.to_csv(os.path.join(base_dir, "reports/data_dictionary.csv"), index=False)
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
        "Justification": "Missingness indicates individual/private booking without corporate sponsorship, not missing data error."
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
        "Justification": "Direct bookings made by customers without third-party travel agent."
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
        "Justification": "Prevents artificial inflation of Portugal (PRT) mode and preserves country missingness signal."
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
        "Justification": "Negligible missingness; adults > 0 in these rows, assumed no accompanying children."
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
        "Justification": "Without unique booking IDs, identical records inflate cancellation rates and risk data leakage."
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
        "Justification": "A booking with zero guests is logically invalid and represents system errors or phantom entries."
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
        "Justification": "Room rate cannot be negative in booking demand context."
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
        "Justification": "A single isolated outlier of $5,400 distorts linear models and revenue aggregates."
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
        "Justification": "Domain documentation specifies 'Undefined' and 'SC' both represent no meal package."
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
        "Justification": "Standardizes rare undefined categorical artifacts."
    }
]
df_issue = pd.DataFrame(issue_log)
df_issue.to_csv(os.path.join(base_dir, "reports/quality_issue_log.csv"), index=False)
print("Quality issue log saved.")

# 3. Figures
figures_dir = os.path.join(base_dir, "figures")
os.makedirs(figures_dir, exist_ok=True)

# Fig 1: Missing values bar
plt.figure(figsize=(8, 4))
missing = df_raw.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)
plt.bar(missing.index, missing.values, color="#1f77b4")
plt.title("Identified Missing Values in Raw Dataset", fontsize=12, fontweight="bold")
plt.xlabel("Variable")
plt.ylabel("Missing Count")
for i, v in enumerate(missing.values):
    plt.text(i, v + 1500, f"{v:,} ({v/len(df_raw)*100:.1f}%)", ha="center", fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(figures_dir, "missing_values_summary.png"), dpi=200)
plt.close()

# Fig 2: ADR Boxplot before and after capping
plt.figure(figsize=(9, 4))
plt.subplot(1, 2, 1)
plt.boxplot(df_raw["adr"], vert=False)
plt.title("ADR Raw (Extreme Outlier: $5,400)", fontsize=10, fontweight="bold")
plt.xlabel("ADR ($)")

plt.subplot(1, 2, 2)
adr_cleaned = df_raw["adr"].clip(lower=0, upper=500)
plt.boxplot(adr_cleaned, vert=False)
plt.title("ADR Cleaned (Capped at $500)", fontsize=10, fontweight="bold")
plt.xlabel("ADR ($)")
plt.tight_layout()
plt.savefig(os.path.join(figures_dir, "outliers_adr_boxplot.png"), dpi=200)
plt.close()

# 4. Pipeline Execution: Strategy 1 vs Strategy 2
df_strat1 = apply_strategy_1_baseline(df_raw)
df_strat2 = apply_strategy_2_robust(df_raw)
df_processed = add_engineered_features(df_strat2)

# Save interim and processed data
interim_path = os.path.join(base_dir, "data/interim/hotel_bookings_interim.csv")
processed_path = os.path.join(base_dir, "data/processed/hotel_bookings_cleaned.csv")
df_strat2.to_csv(interim_path, index=False)
df_processed.to_csv(processed_path, index=False)
print(f"Interim dataset saved: {interim_path}")
print(f"Processed dataset saved: {processed_path}. Shape: {df_processed.shape}")

# Fig 3: Strategy comparison on cancellation rate
plt.figure(figsize=(7.5, 4.2))
raw_cancel_pct = df_raw["is_canceled"].mean() * 100
s1_cancel_pct = df_strat1["is_canceled"].mean() * 100
s2_cancel_pct = df_processed["is_canceled"].mean() * 100

labels = ["Raw Data\n(All)", "Strategy 1\n(Retain Duplicates)", "Strategy 2\n(Deduplicated Clean)"]
bars = plt.bar(labels, 
        [raw_cancel_pct, s1_cancel_pct, s2_cancel_pct],
        color=["#7f7f7f", "#ff7f0e", "#2ca02c"],
        width=0.55)
plt.title("Cancellation Rate Sensitivity Analysis", fontsize=12, fontweight="bold", pad=12)
plt.ylabel("Cancellation Rate (%)", fontsize=10)
plt.xticks(fontsize=10, fontweight="semibold")
for b in bars:
    y = b.get_height()
    plt.text(b.get_x() + b.get_width()/2, y + 1.0, f"{y:.2f}%", ha="center", fontsize=11, fontweight="bold")
plt.ylim(0, 45)
plt.tight_layout()
plt.savefig(os.path.join(figures_dir, "cancellation_comparison.png"), dpi=300)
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
    {"Indicator": "Total Records", "Raw_Dataset": len(df_raw), "Processed_Dataset": len(df_processed), "Status": "Optimized (-32k redundant)"},
    {"Indicator": "Duplicate Records", "Raw_Dataset": raw_duplicates, "Processed_Dataset": clean_duplicates, "Status": "100% Resolved"},
    {"Indicator": "Missing Entries (Cells)", "Raw_Dataset": raw_nulls, "Processed_Dataset": clean_nulls, "Status": "100% Imputed / Handled"},
    {"Indicator": "Zero-Guest Records", "Raw_Dataset": raw_zero_guests, "Processed_Dataset": clean_zero_guests, "Status": "Filtered Out"},
    {"Indicator": "ADR Domain Violations", "Raw_Dataset": raw_invalid_adr, "Processed_Dataset": clean_invalid_adr, "Status": "Capped & Cleaned"},
    {"Indicator": "Cancellation Rate", "Raw_Dataset": f"{raw_cancel_pct:.2f}%", "Processed_Dataset": f"{s2_cancel_pct:.2f}%", "Status": "Unbiased Metric"}
]
df_comp = pd.DataFrame(comp)
df_comp.to_csv(os.path.join(base_dir, "reports/quality_comparison.csv"), index=False)
print("Quality comparison saved.")

# 6. Validations
val_raw = run_all_validations(df_raw)
val_clean = run_all_validations(df_processed)
print("Validation Raw:\n", val_raw[["Rule_ID", "Check_Name", "Status"]])
print("Validation Clean:\n", val_clean[["Rule_ID", "Check_Name", "Status"]])
print("PIPELINE COMPLETED SUCCESSFULLY!")
