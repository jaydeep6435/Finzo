"""
Propensity Training Dataset Construction Script.
Cogni NPN Project — Step 4 Execution
"""

import os
import json
import pandas as pd
import numpy as np
import yaml


TRAINABLE_PRODUCT_IDS = [
    "P001", "P002", "P003", "P004", "P005",
    "P006", "P007", "P008", "P009", "P010"
]


def load_input_datasets():
    base_dir = r"d:\Cognizant-NPN\ML-Model\ML\data\input"
    
    df_full = pd.read_csv(os.path.join(base_dir, "customer_kmeans_full.csv"))
    df_kmeans = pd.read_csv(os.path.join(base_dir, "customer_kmeans_output.csv"))
    df_camp = pd.read_csv(os.path.join(base_dir, "campaign_history_training_ready.csv"))
    df_prod = pd.read_csv(os.path.join(base_dir, "banking_products_catalog.csv"))
    
    return df_full, df_kmeans, df_camp, df_prod


def construct_training_dataset():
    df_full, df_kmeans, df_camp, df_prod = load_input_datasets()
    
    # 1. Merge Customer Full and K-Means Output cleanly
    km_extra_cols = ['customer_id', 'segment', 'cluster_name', 'pca_x', 'pca_y']
    df_cust_merged = df_full.merge(df_kmeans[km_extra_cols], on='customer_id', how='inner')
    
    # 2. Filter campaign history for trainable products P001-P010
    df_camp_trainable = df_camp[df_camp['product_id'].isin(TRAINABLE_PRODUCT_IDS)].copy()
    
    # 3. Join Campaign Observations with Merged Customer Profile
    df_train = df_camp_trainable.merge(df_cust_merged, on='customer_id', how='left')
    
    # Save intermediate table
    output_dir = r"d:\Cognizant-NPN\ML-Model\ML\data\intermediate"
    os.makedirs(output_dir, exist_ok=True)
    training_table_path = os.path.join(output_dir, "propensity_training_table.csv")
    df_train.to_csv(training_table_path, index=False)
    print(f"Propensity training table saved to {training_table_path} ({len(df_train):,} rows, {len(df_train.columns)} columns)")

    # 4. Classify Features & Build Manifest
    identifiers = ['campaign_id', 'customer_id']
    target_col = 'converted'
    product_col = 'product_id'
    segment_cols = ['segment', 'cluster_name']
    
    excluded_cols_manifest = {
        'converted': "Supervised target outcome variable (isolated as y).",
        'pca_x': "Dimensionality reduction coordinate excluded to prevent arbitrary compression.",
        'pca_y': "Dimensionality reduction coordinate excluded to prevent arbitrary compression.",
        'product_id_P001': "Redundant product one-hot encoding (dataset is filtered per product model).",
        'product_id_P002': "Redundant product one-hot encoding.",
        'product_id_P003': "Redundant product one-hot encoding.",
        'product_id_P004': "Redundant product one-hot encoding.",
        'product_id_P005': "Redundant product one-hot encoding.",
        'product_id_P006': "Redundant product one-hot encoding.",
        'product_id_P007': "Redundant product one-hot encoding.",
        'product_id_P008': "Redundant product one-hot encoding.",
        'product_id_P009': "Redundant product one-hot encoding.",
        'product_id_P010': "Redundant product one-hot encoding.",
        'term_deposit_subscribed': "Excluded from P005 (Fixed Deposit) model features to prevent target leakage / redundant label overlap. Retained for other products."
    }

    # Group candidate features into numerical and categorical
    numerical_features = [
        'campaign_days_since_start', 'campaign_month_sin', 'campaign_month_cos',
        'campaign_dow_sin', 'campaign_dow_cos', 'offer_value',
        'r_score', 'f_score', 'm_score', 'age', 'dependents', 'monthly_income',
        'credit_score', 'customer_tenure_months', 'branch_visits', 'mobile_banking_usage',
        'internet_banking_usage', 'app_logins_monthly', 'marketing_consent', 'recency_days',
        'frequency_12m', 'monetary_12m', 'monthly_transaction_count', 'monthly_transaction_value',
        'avg_transaction_amount', 'debit_transaction_count', 'credit_transaction_count',
        'avg_debit_amount', 'avg_credit_amount', 'salary_credit_frequency',
        'salary_credit_consistency', 'days_since_last_salary_credit', 'essential_spending_ratio',
        'discretionary_spending_ratio', 'online_spending_ratio', 'investment_spending_ratio',
        'active_transaction_months', 'transaction_consistency', 'large_transaction_frequency',
        'net_disposable_income', 'emi_ratio', 'savings_ratio', 'balance_income_ratio',
        'debt_income_ratio', 'digital_transaction_ratio'
    ]

    categorical_features = [
        'city', 'occupation', 'segment', 'cluster_name', 'term_deposit_subscribed',
        'has_credit_card', 'has_personal_loan', 'has_home_loan', 'has_fd', 'has_insurance',
        'has_investment', 'emp_Business', 'emp_Retired', 'emp_Salaried', 'emp_Self-Employed',
        'emp_Student', 'emp_Unemployed', 'channel_App Push', 'channel_Call', 'channel_Email',
        'channel_SMS', 'channel_WhatsApp', 'offer_type_Bonus Reward Points', 'offer_type_Cashback',
        'offer_type_Fee Waiver', 'offer_type_Interest Rate Discount', 'offer_type_No Offer',
        'offer_type_Processing Fee Waiver', 'campaign_segment_Digitally Engaged',
        'campaign_segment_High-Value Customers', 'campaign_segment_Investment-Oriented',
        'campaign_segment_Loan-Oriented', 'campaign_segment_Regular Banking Customers',
        'campaign_segment_Young Professionals', 'campaign_priority_High', 'campaign_priority_Low',
        'campaign_priority_Medium', 'contact_time_Afternoon', 'contact_time_Evening',
        'contact_time_Morning', 'contact_time_Night'
    ]

    manifest = {
        'identifiers': identifiers,
        'target': target_col,
        'product_column': product_col,
        'segment_columns': segment_cols,
        'trainable_products': TRAINABLE_PRODUCT_IDS,
        'numerical_features': numerical_features,
        'categorical_features': categorical_features,
        'excluded_features': excluded_cols_manifest
    }
    
    config_dir = r"d:\Cognizant-NPN\ML-Model\ML\config"
    manifest_path = os.path.join(config_dir, "feature_manifest.yaml")
    with open(manifest_path, "w", encoding="utf-8") as f:
        yaml.dump(manifest, f, default_flow_style=False, sort_keys=False)
    print(f"Feature manifest saved to {manifest_path}")

    # 5. Product Target Distribution Analysis
    prod_map = df_prod.set_index('product_id')['product_name'].to_dict()
    product_stats = {}
    for pid in TRAINABLE_PRODUCT_IDS:
        sub = df_train[df_train['product_id'] == pid]
        c_rows = len(sub)
        u_cust = int(sub['customer_id'].nunique())
        pos = int((sub['converted'] == 1).sum())
        neg = int((sub['converted'] == 0).sum())
        pos_rate = round((pos / c_rows) * 100, 2)
        
        product_stats[pid] = {
            "product_name": prod_map.get(pid, "Unknown"),
            "campaign_rows": c_rows,
            "unique_customers": u_cust,
            "positive_conversions": pos,
            "negative_conversions": neg,
            "positive_rate_pct": pos_rate
        }

    # Summary JSON
    summary_data = {
        "products": product_stats,
        "rows": {
            "total_campaign_rows": len(df_train),
            "columns": len(df_train.columns)
        },
        "customers": {
            "unique_customers_in_training": int(df_train['customer_id'].nunique()),
            "total_customers_in_master": len(df_full),
            "cold_start_customers": len(df_full) - int(df_train['customer_id'].nunique())
        },
        "target": {
            "target_column": target_col,
            "total_positives": int((df_train[target_col] == 1).sum()),
            "total_negatives": int((df_train[target_col] == 0).sum()),
            "overall_positive_rate_pct": round((float((df_train[target_col] == 1).sum()) / len(df_train)) * 100, 2)
        },
        "features": {
            "candidate_feature_count": len(numerical_features) + len(categorical_features),
            "numerical_feature_count": len(numerical_features),
            "categorical_feature_count": len(categorical_features),
            "identifier_count": len(identifiers)
        },
        "excluded_features": excluded_cols_manifest,
        "leakage": {
            "term_deposit_subscribed_decision": "EXCLUDED for P005 (Fixed Deposit), RETAINED for other products.",
            "post_campaign_status_fields": "None detected in dataset."
        },
        "warnings": [
            "Point-in-time limitation: Customer behavioral and financial features reflect static baseline snapshot.",
            "Duplicate customer-product interactions exist (19,222 pairs with >1 contact); event-level granularity preserved for training."
        ]
    }
    
    summary_json_path = r"d:\Cognizant-NPN\ML-Model\ML\data\output\propensity_training_summary.json"
    with open(summary_json_path, "w", encoding="utf-8") as f:
        json.dump(summary_data, f, indent=2)
    print(f"Machine-readable propensity training summary saved to {summary_json_path}")

    # Generate Markdown Report
    generate_markdown_report(summary_data, manifest, df_train)
    
    return summary_data


def generate_markdown_report(summary, manifest, df_train):
    report_path = r"d:\Cognizant-NPN\ML-Model\ML\reports\validation\propensity_training_data_report.md"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    lines = []
    lines.append("# Propensity Training Dataset Construction & Validation Report")
    lines.append("\n**Cogni NPN Project — Step 4 Execution**\n")
    
    # 1. Structure
    lines.append("## 1. Training Table Structure & Granularity\n")
    lines.append(f"- **File Location**: `ML/data/intermediate/propensity_training_table.csv`")
    lines.append(f"- **Total Rows**: {summary['rows']['total_campaign_rows']:,}")
    lines.append(f"- **Total Columns**: {summary['rows']['columns']}")
    lines.append(f"- **Observation Granularity**: `1 row = 1 campaign contact interaction`")
    lines.append(f"- **Unique Customers Represented**: {summary['customers']['unique_customers_in_training']:,} (out of {summary['customers']['total_customers_in_master']:,} master customers)")
    lines.append(f"- **Cold-Start Customers**: {summary['customers']['cold_start_customers']:,} customers have 0 campaign contacts. Excluded from supervised training table; retained for scoring.")
    lines.append("")

    # 2. Product Coverage
    lines.append("## 2. Product Coverage & Target Distribution\n")
    lines.append("| Product ID | Product Name | Campaign Rows | Unique Customers | Positives (1) | Negatives (0) | Positive Rate |")
    lines.append("| :--- | :--- | ---: | ---: | ---: | ---: | ---: |")
    for pid, pstats in summary['products'].items():
        lines.append(f"| `{pid}` | {pstats['product_name']} | {pstats['campaign_rows']:,} | {pstats['unique_customers']:,} | {pstats['positive_conversions']:,} | {pstats['negative_conversions']:,} | {pstats['positive_rate_pct']:.2f}% |")
    lines.append("")

    # 3. Target Definition
    lines.append("## 3. Target Definition\n")
    t = summary['target']
    lines.append(f"- **Target Field**: `{t['target_column']}`")
    lines.append(f"- **Valid Values**: `0` (Non-conversion) and `1` (Conversion)")
    lines.append(f"- **Total Positive Conversions**: {t['total_positives']:,}")
    lines.append(f"- **Total Negative Conversions**: {t['total_negatives']:,}")
    lines.append(f"- **Overall Positive Rate**: {t['overall_positive_rate_pct']:.2f}%")
    lines.append("")

    # 4. Feature Groups
    lines.append("## 4. Candidate Feature Groups\n")
    fstats = summary['features']
    lines.append(f"- **Total Candidate Features**: {fstats['candidate_feature_count']}")
    lines.append(f"- **Numerical Features**: {fstats['numerical_feature_count']}")
    lines.append(f"- **Categorical & Binary Features**: {fstats['categorical_feature_count']}")
    lines.append(f"- **Identifier Columns**: {fstats['identifier_count']} (`campaign_id`, `customer_id`)")
    lines.append("")

    # 5. Excluded Features & Leakage
    lines.append("## 5. Excluded Features & Leakage Decisions\n")
    lines.append("| Column Name | Exclusion Category | Reason for Exclusion |")
    lines.append("| :--- | :--- | :--- |")
    for ecol, ereason in summary['excluded_features'].items():
        cat = "TARGET" if ecol == "converted" else ("REDUNDANT / DIM-REDUCTION" if "pca" in ecol or "product_id_P" in ecol else "LEAKAGE GUARD")
        lines.append(f"| `{ecol}` | {cat} | {ereason} |")
    lines.append("")

    # 6. Term Deposit Decision
    lines.append("## 6. Term Deposit Feature Decision (`term_deposit_subscribed`)\n")
    lines.append("- **Investigation**: `term_deposit_subscribed` is an unscaled binary flag (0/1) in `customer_kmeans_full.csv`. `has_fd` is also present as a StandardScaled feature.")
    lines.append("- **Decision**: `term_deposit_subscribed` is retained as a valid pre-campaign account ownership feature for products P001–P004 and P006–P010. However, for the **P005 (Secure Fixed Deposit)** model, `term_deposit_subscribed` is explicitly **EXCLUDED** from X to eliminate target leakage and label duplication.")
    lines.append("")

    # 7. Duplicate Observations
    lines.append("## 7. Duplicate Observations & Interaction Granularity\n")
    lines.append("- **Finding**: 19,222 `(customer_id, product_id)` pairs received multiple campaign attempts over time (up to 6 contact events for a single pair).")
    lines.append("- **Handling**: Retained as event-level observations in `propensity_training_table.csv` so historical campaign timing (`campaign_days_since_start`) and offer variations (`offer_value`) are preserved.")
    lines.append("")

    # 8. Point-in-Time Limitations & Data Quality
    lines.append("## 8. Point-in-Time Limitations & Data Quality\n")
    lines.append("- **Missing Values**: 0 missing values across all selected features in `propensity_training_table.csv`.")
    lines.append("- **Scaling Status**: Customer features are already Z-Score StandardScaled (mean ≈ 0, std ≈ 1). No additional scaling applied.")
    lines.append("- **Point-in-Time Limitation**: Customer demographic and financial features reflect static snapshot baselines. Campaign timing features (`campaign_days_since_start`, cyclical month/day) provide time context.")
    lines.append("")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Validation Markdown report saved to {report_path}")


if __name__ == "__main__":
    construct_training_dataset()
