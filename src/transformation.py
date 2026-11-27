"""
transformation.py - Feature Engineering and Data Transformation
Teknik Sampling dan Data Wrangling - Institut Teknologi Sepuluh Nopember (ITS)
Author: Juan Glori (5052241031) & Grandys Aldizar Santoso (5052251027)
"""

import pandas as pd
import numpy as np


def add_engineered_features(df):
    """
    Constructs meaningful domain-specific features:
    1. total_stay: total nights stayed (weekend + week)
    2. total_guests: adults + children + babies
    3. is_family: binary indicator if booking includes children/babies
    4. room_type_changed: 1 if assigned room differs from reserved room (upgrade/downgrade)
    5. arrival_date: parsed datetime object from year, month, and day
    6. lead_time_category: grouped categorical lead time (Short, Moderate, Long, Extreme)
    """
    df_trans = df.copy()
    
    # 1. Total stay duration
    df_trans['total_stay'] = df_trans['stays_in_weekend_nights'] + df_trans['stays_in_week_nights']
    
    # 2. Total guest count
    df_trans['total_guests'] = df_trans['adults'] + df_trans['children'] + df_trans['babies']
    
    # 3. Family indicator
    df_trans['is_family'] = ((df_trans['children'] > 0) | (df_trans['babies'] > 0)).astype(int)
    
    # 4. Room discrepancy indicator (operational upgrade/downgrade)
    if 'reserved_room_type' in df_trans.columns and 'assigned_room_type' in df_trans.columns:
        df_trans['room_type_changed'] = (df_trans['reserved_room_type'] != df_trans['assigned_room_type']).astype(int)
        
    # 5. Datetime transformation
    month_map = {
        'January': 1, 'February': 2, 'March': 3, 'April': 4,
        'May': 5, 'June': 6, 'July': 7, 'August': 8,
        'September': 9, 'October': 10, 'November': 11, 'December': 12
    }
    if 'arrival_date_month' in df_trans.columns:
        month_num = df_trans['arrival_date_month'].map(month_map)
        df_trans['arrival_date'] = pd.to_datetime({
            'year': df_trans['arrival_date_year'],
            'month': month_num,
            'day': df_trans['arrival_date_day_of_month']
        }, errors='coerce')
        
    # 6. Categorical binning of lead time
    if 'lead_time' in df_trans.columns:
        df_trans['lead_time_category'] = pd.cut(
            df_trans['lead_time'],
            bins=[-1, 7, 30, 90, 365, 1000],
            labels=['Last Minute (0-7d)', 'Short (8-30d)', 'Medium (31-90d)', 'Long (91-365d)', 'Very Long (>365d)']
        )
        
    return df_trans


def aggregate_monthly_summary(df):
    """Aggregate booking cancellations and revenue (ADR) by hotel and arrival month."""
    if 'arrival_date' not in df.columns or df['arrival_date'].isnull().all():
        return None
    summary = df.groupby(['hotel', pd.Grouper(key='arrival_date', freq='ME')]).agg(
        total_bookings=('is_canceled', 'count'),
        total_cancellations=('is_canceled', 'sum'),
        cancellation_rate=('is_canceled', 'mean'),
        average_adr=('adr', 'mean'),
        average_lead_time=('lead_time', 'mean')
    ).reset_index()
    return summary
