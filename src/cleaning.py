"""
cleaning.py - Data Cleaning Procedures for Hotel Booking Demand Dataset
Teknik Sampling dan Data Wrangling - Institut Teknologi Sepuluh Nopember (ITS)
Author: Juan Glori (5052241031) & Grandys Aldizar Santoso (5052251027)
"""

import pandas as pd
import numpy as np


def detect_outliers_iqr(series):
    """Detect outliers in a series using the 1.5 * IQR rule."""
    q25 = series.quantile(0.25)
    q75 = series.quantile(0.75)
    iqr = q75 - q25
    lower_bound = q25 - 1.5 * iqr
    upper_bound = q75 + 1.5 * iqr
    return (series < lower_bound) | (series > upper_bound), lower_bound, upper_bound


def harmonize_categories(df):
    """
    Standardize categorical inconsistencies:
    - Meal: 'Undefined' is equivalent to 'SC' (Self Catering)
    - Market segment & Distribution channel: replace 'Undefined' with np.nan or mode
    """
    df_clean = df.copy()
    if 'meal' in df_clean.columns:
        df_clean['meal'] = df_clean['meal'].replace({'Undefined': 'SC'})
    
    if 'market_segment' in df_clean.columns:
        df_clean['market_segment'] = df_clean['market_segment'].replace({'Undefined': 'Online TA'})
        
    if 'distribution_channel' in df_clean.columns:
        df_clean['distribution_channel'] = df_clean['distribution_channel'].replace({'Undefined': 'TA/TO'})
        
    return df_clean


def apply_strategy_1_baseline(df):
    """
    Strategy 1 (Naive / Baseline Strategy):
    - Missing data: Listwise deletion for small missingness (children, country).
    - Agent & Company: fill missing with 0 (numeric ID).
    - Duplicates: Retain all exact duplicates.
    - Outliers: Filter out adr <= 0 and adr > 5000.
    """
    df_res = df.copy()
    # Listwise deletion
    df_res = df_res.dropna(subset=['children', 'country'])
    # Impute agent and company
    df_res['agent'] = df_res['agent'].fillna(0)
    df_res['company'] = df_res['company'].fillna(0)
    # Remove obvious invalid ADR
    df_res = df_res[(df_res['adr'] > 0) & (df_res['adr'] <= 5000)]
    return df_res


def apply_strategy_2_robust(df):
    """
    Strategy 2 (Robust / Domain-Informed Strategy):
    - Missing data:
      * children: impute with 0 (median/mode, assumed no children if omitted).
      * country: impute with 'Unknown' (prevents distortion of domestic/PRT proportion).
      * agent & company: impute with 0 AND create binary indicator features has_agent & has_company.
    - Duplicates: Remove 31,994 exact duplicate rows (prevents estimation bias & data leakage).
    - Invalids: Remove 180 rows where adults + children + babies == 0 (zero-guest bookings).
    - Outliers: Remove negative ADR (-6.38) and cap extreme outlier at 99.9th percentile ($500).
    - Categories: Harmonize meal 'Undefined' -> 'SC'.
    """
    df_res = df.copy()
    
    # 1. Remove exact duplicate rows
    df_res = df_res.drop_duplicates().reset_index(drop=True)
    
    # 2. Filter invalid zero-guest records
    zero_guests = (df_res['adults'] == 0) & (df_res['children'].fillna(0) == 0) & (df_res['babies'] == 0)
    df_res = df_res[~zero_guests].copy()
    
    # 3. Impute missing values with domain logic
    df_res['children'] = df_res['children'].fillna(0).astype(int)
    df_res['country'] = df_res['country'].fillna('Unknown')
    
    # Binary indicators before imputation
    df_res['has_agent'] = df_res['agent'].notnull().astype(int)
    df_res['has_company'] = df_res['company'].notnull().astype(int)
    df_res['agent'] = df_res['agent'].fillna(0).astype(int)
    df_res['company'] = df_res['company'].fillna(0).astype(int)
    
    # 4. Outlier & invalid value handling for ADR
    # Remove negative ADR (error/refund records)
    df_res = df_res[df_res['adr'] >= 0].copy()
    # Winsorize / cap adr at 99.9th percentile ($500)
    cap_value = 500.0
    df_res['adr'] = df_res['adr'].clip(upper=cap_value)
    
    # 5. Harmonize categories
    df_res = harmonize_categories(df_res)
    
    return df_res.reset_index(drop=True)
