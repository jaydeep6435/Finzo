"""
Customer Eligibility Profile Builder Script.
Cogni NPN Project — Step 9A Execution
"""

import os
import pandas as pd


def build_eligibility_profile():
    raw_data_path = r"D:\Cognizant-NPN\Datasets\customer_extended_rfm (6).csv"
    output_path = r"d:\Cognizant-NPN\ML-Model\ML\data\intermediate\customer_eligibility_profile.csv"
    kmeans_data_path = r"d:\Cognizant-NPN\ML-Model\ML\data\input\customer_kmeans_full.csv"
    
    assert os.path.exists(raw_data_path), f"Raw dataset not found: {raw_data_path}"
    df_raw = pd.read_csv(raw_data_path)
    df_km = pd.read_csv(kmeans_data_path)
    
    # 1. Validation Assertions
    assert len(df_raw) == 50000, f"Expected 50,000 rows, found {len(df_raw)}"
    assert df_raw['customer_id'].nunique() == 50000, "Customer IDs not unique in raw dataset"

    ownership_fields = [
        'has_savings_account', 'has_credit_card', 'has_personal_loan',
        'has_home_loan', 'has_fd', 'has_insurance', 'has_investment',
        'term_deposit_subscribed'
    ]
    for field in ownership_fields:
        values = set(df_raw[field].dropna().unique())
        assert values.issubset({0, 1}), f"{field} must be a raw 0/1 ownership flag, found {values}"
    
    matched_ids = set(df_raw['customer_id']).intersection(set(df_km['customer_id']))
    assert len(matched_ids) == 50000, f"Customer ID mismatch: only {len(matched_ids)} matched"
    
    # 2. Select & Rename Raw Business-Unit & Ownership Fields
    df_profile = pd.DataFrame({
        'customer_id': df_raw['customer_id'],
        'raw_age': df_raw['age'],
        'raw_income': df_raw['monthly_income'],
        'raw_credit_score': df_raw['credit_score'],
        'raw_account_balance': df_raw['account_balance'],
        'has_savings_account': df_raw['has_savings_account'],
        'has_credit_card': df_raw['has_credit_card'],
        'has_personal_loan': df_raw['has_personal_loan'],
        'has_home_loan': df_raw['has_home_loan'],
        'has_fd': df_raw['has_fd'],
        'has_insurance': df_raw['has_insurance'],
        'has_investment': df_raw['has_investment'],
        'term_deposit_subscribed': df_raw['term_deposit_subscribed']
    })
    
    # Ensure correct sorting matching KMeans order
    df_profile = df_profile.set_index('customer_id').reindex(df_km['customer_id']).reset_index()
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df_profile.to_csv(output_path, index=False)
    print(f"Successfully generated customer eligibility profile at {output_path} ({len(df_profile):,} rows)")
    
    return df_profile


if __name__ == "__main__":
    build_eligibility_profile()
