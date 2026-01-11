"""
AdRecon - Financial Reconciliation Logic
Reconciles Ad Spend data against Bank Statements
"""

import pandas as pd
from datetime import timedelta


def reconcile_data(ad_df: pd.DataFrame, bank_df: pd.DataFrame) -> tuple:
    """
    Reconcile ad spend data against bank statements.
    
    Matching Logic:
    - Bank Date is 0-5 days AFTER Ad Date
    - Amount difference is within $0.50
    
    Args:
        ad_df: DataFrame with 'Date', 'Amount', and optionally 'Platform', 'Campaign'
        bank_df: DataFrame with 'Date', 'Amount', and optionally 'Description'
    
    Returns:
        Tuple of (matches, unmatched_ads, unmatched_bank) DataFrames
    """
    # Create copies to avoid modifying originals
    ad_df = ad_df.copy()
    bank_df = bank_df.copy()
    
    # Convert Date columns to datetime
    ad_df['Date'] = pd.to_datetime(ad_df['Date'], errors='coerce')
    bank_df['Date'] = pd.to_datetime(bank_df['Date'], errors='coerce')
    
    # Track which records have been matched
    ad_matched = [False] * len(ad_df)
    bank_matched = [False] * len(bank_df)
    
    matches = []
    
    # For each ad spend record, find matching bank transactions
    for i, ad_row in ad_df.iterrows():
        if ad_matched[i]:
            continue
            
        ad_date = ad_row['Date']
        ad_amount = abs(ad_row['Amount'])
        
        for j, bank_row in bank_df.iterrows():
            if bank_matched[j]:
                continue
                
            bank_date = bank_row['Date']
            bank_amount = abs(bank_row['Amount'])
            
            # Check if bank date is 0-5 days after ad date
            date_diff = (bank_date - ad_date).days
            if not (0 <= date_diff <= 5):
                continue
            
            # Check if amount difference is within $0.50
            amount_diff = abs(ad_amount - bank_amount)
            if amount_diff > 0.50:
                continue
            
            # Match found!
            match_record = {
                'Ad_Date': ad_date,
                'Ad_Amount': ad_row['Amount'],
                'Bank_Date': bank_date,
                'Bank_Amount': bank_row['Amount'],
                'Date_Diff_Days': date_diff,
                'Amount_Diff': round(amount_diff, 2)
            }
            
            # Include optional columns if present
            if 'Platform' in ad_df.columns:
                match_record['Platform'] = ad_row['Platform']
            if 'Campaign' in ad_df.columns:
                match_record['Campaign'] = ad_row['Campaign']
            if 'Description' in bank_df.columns:
                match_record['Bank_Description'] = bank_row['Description']
            
            matches.append(match_record)
            ad_matched[i] = True
            bank_matched[j] = True
            break
    
    # Create result DataFrames
    matches_df = pd.DataFrame(matches) if matches else pd.DataFrame()
    unmatched_ads_df = ad_df[~pd.Series(ad_matched)].reset_index(drop=True)
    unmatched_bank_df = bank_df[~pd.Series(bank_matched)].reset_index(drop=True)
    
    return matches_df, unmatched_ads_df, unmatched_bank_df


def generate_dummy_data() -> tuple:
    """
    Generate sample ad spend and bank statement data for testing.
    
    Returns:
        Tuple of (ad_df, bank_df) DataFrames
    """
    # Sample Ad Spend Data (Facebook & Google Ads)
    ad_data = {
        'Date': [
            '2024-01-05', '2024-01-08', '2024-01-10', '2024-01-12',
            '2024-01-15', '2024-01-18', '2024-01-20', '2024-01-22',
            '2024-01-25', '2024-01-28'
        ],
        'Platform': [
            'Facebook', 'Google', 'Facebook', 'Google', 'Facebook',
            'Google', 'Facebook', 'Google', 'Facebook', 'Google'
        ],
        'Campaign': [
            'Brand Awareness', 'Search - Brand', 'Retargeting', 'Display',
            'Lead Gen', 'Search - Generic', 'Video Views', 'Shopping',
            'Engagement', 'Performance Max'
        ],
        'Amount': [
            150.00, 245.30, 89.50, 312.75, 178.00,
            425.50, 67.25, 198.00, 134.80, 276.45
        ]
    }
    
    # Sample Bank Statement Data (includes matching and non-matching entries)
    bank_data = {
        'Date': [
            '2024-01-07', '2024-01-10', '2024-01-14', '2024-01-14',
            '2024-01-17', '2024-01-21', '2024-01-23', '2024-01-25',
            '2024-01-29', '2024-01-30', '2024-01-15'
        ],
        'Description': [
            'FACEBOOK ADS *1234', 'GOOGLE ADS *5678', 'FACEBOOK ADS *9012',
            'GOOGLE *ADWORDS', 'FACEBOOK ADS *3456', 'GOOGLE ADS *7890',
            'FACEBOOK ADS *2345', 'GOOGLE *ADWORDS', 'FACEBOOK ADS *6789',
            'GOOGLE ADS *0123', 'OFFICE SUPPLIES'
        ],
        'Amount': [
            -150.25, -245.50, -89.40, -312.50, -178.30,
            -425.75, -67.00, -198.20, -134.90, -276.50, -45.99
        ]
    }
    
    ad_df = pd.DataFrame(ad_data)
    bank_df = pd.DataFrame(bank_data)
    
    return ad_df, bank_df
