"""
validation.py - Automated Data Validation Rules and Quality Checks
Teknik Sampling dan Data Wrangling - Institut Teknologi Sepuluh Nopember (ITS)
Author: Juan Glori (5052241031) & Grandys Aldizar Santoso (5052251027)
"""

import pandas as pd
import numpy as np


def run_all_validations(df):
    """
    Executes automated PASS/FAIL validation rules:
    Rule 1: Required columns presence
    Rule 2: Non-zero guest constraint (adults + children + babies > 0)
    Rule 3: ADR domain constraint (ADR >= 0 and ADR <= 1000)
    Rule 4: Categorical integrity for meal package ({'BB', 'HB', 'FB', 'SC'})
    Rule 5: No unhandled null values in critical columns
    Rule 6: Datetime consistency for arrival date
    Rule 7: Stays duration integrity (total stay duration >= 0)
    """
    results = []
    
    # Rule 1: Required columns
    required_cols = ['hotel', 'is_canceled', 'lead_time', 'arrival_date_year', 
                     'arrival_date_month', 'stays_in_weekend_nights', 'stays_in_week_nights', 
                     'adults', 'children', 'meal', 'country', 'adr']
    missing_cols = [c for c in required_cols if c not in df.columns]
    results.append({
        'Rule_ID': 'VAL-01',
        'Check_Name': 'Required Columns Presence',
        'Status': 'PASS' if len(missing_cols) == 0 else 'FAIL',
        'Details': 'All 12 required columns present' if len(missing_cols) == 0 else f'Missing: {missing_cols}'
    })
    
    # Rule 2: Non-zero guests
    if 'total_guests' in df.columns:
        zero_guests_count = (df['total_guests'] == 0).sum()
    else:
        zero_guests_count = ((df['adults'] == 0) & (df['children'] == 0) & (df['babies'] == 0)).sum()
    results.append({
        'Rule_ID': 'VAL-02',
        'Check_Name': 'Guest Count Domain Validity',
        'Status': 'PASS' if zero_guests_count == 0 else 'FAIL',
        'Details': f'{zero_guests_count} records with 0 guests found' if zero_guests_count > 0 else 'All records have >= 1 guest'
    })
    
    # Rule 3: ADR domain constraint (0 <= ADR <= 1000)
    neg_adr = (df['adr'] < 0).sum()
    extreme_adr = (df['adr'] > 1000).sum()
    adr_pass = (neg_adr == 0) and (extreme_adr == 0)
    results.append({
        'Rule_ID': 'VAL-03',
        'Check_Name': 'ADR Domain & Outlier Constraint',
        'Status': 'PASS' if adr_pass else 'FAIL',
        'Details': f'Negative ADR: {neg_adr}, ADR > 1000: {extreme_adr}' if not adr_pass else 'All ADR within [0, 1000]'
    })
    
    # Rule 4: Categorical integrity for meal
    valid_meals = {'BB', 'HB', 'FB', 'SC'}
    invalid_meals = set(df['meal'].dropna().unique()) - valid_meals
    results.append({
        'Rule_ID': 'VAL-04',
        'Check_Name': 'Meal Category Domain Integrity',
        'Status': 'PASS' if len(invalid_meals) == 0 else 'FAIL',
        'Details': f'Invalid meal codes: {invalid_meals}' if len(invalid_meals) > 0 else 'All meal categories valid'
    })
    
    # Rule 5: Critical columns null check
    crit_cols = ['is_canceled', 'lead_time', 'children', 'country']
    null_counts = df[crit_cols].isnull().sum().to_dict()
    has_nulls = any(v > 0 for v in null_counts.values())
    results.append({
        'Rule_ID': 'VAL-05',
        'Check_Name': 'Critical Columns Completeness',
        'Status': 'PASS' if not has_nulls else 'FAIL',
        'Details': 'No missing values in critical columns' if not has_nulls else f'Nulls: {null_counts}'
    })
    
    # Rule 6: Datetime consistency
    if 'arrival_date' in df.columns:
        null_dates = df['arrival_date'].isnull().sum()
        results.append({
            'Rule_ID': 'VAL-06',
            'Check_Name': 'Arrival Datetime Parse Consistency',
            'Status': 'PASS' if null_dates == 0 else 'FAIL',
            'Details': f'{null_dates} unparseable dates' if null_dates > 0 else 'All arrival dates successfully parsed'
        })
        
    # Rule 7: Total stay non-negative
    if 'total_stay' in df.columns:
        neg_stay = (df['total_stay'] < 0).sum()
        results.append({
            'Rule_ID': 'VAL-07',
            'Check_Name': 'Stay Duration Non-Negative',
            'Status': 'PASS' if neg_stay == 0 else 'FAIL',
            'Details': f'{neg_stay} negative stays' if neg_stay > 0 else 'All total stay values >= 0'
        })

    return pd.DataFrame(results)
