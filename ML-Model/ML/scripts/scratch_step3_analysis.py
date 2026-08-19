import os
import pandas as pd
import numpy as np

# Load input files
base_dir = r"d:\Cognizant-NPN\ML-Model\ML\data\input"

df_full = pd.read_csv(os.path.join(base_dir, "customer_kmeans_full.csv"))
df_kmeans = pd.read_csv(os.path.join(base_dir, "customer_kmeans_output.csv"))
df_camp = pd.read_csv(os.path.join(base_dir, "campaign_history_training_ready.csv"))
df_prod = pd.read_csv(os.path.join(base_dir, "banking_products_catalog.csv"))

print("=== STEP 3 ANALYSIS SCRIPT ===")

# 1. Customer & K-Means
print("\n--- 1. Customer & K-Means ---")
print(f"Customer Full rows: {len(df_full)}")
print(f"K-Means Output rows: {len(df_kmeans)}")
print(f"Cluster column: 'segment'")
print(f"Cluster name column: 'cluster_name'")

segment_summary = df_kmeans.groupby(['segment', 'cluster_name'])['customer_id'].count().reset_index()
segment_summary.columns = ['cluster_id', 'segment_name', 'customer_count']
segment_summary['percentage'] = (segment_summary['customer_count'] / len(df_kmeans)) * 100
print(segment_summary.to_string(index=False))

# 2. Campaign Structure & Columns
print("\n--- 2. Campaign Structure ---")
print(f"Total campaign rows: {len(df_camp)}")
print(f"Unique customers in campaigns: {df_camp['customer_id'].nunique()}")
print(f"Unique campaigns (campaign_id): {df_camp['campaign_id'].nunique()}")
print(f"Unique products (product_id): {df_camp['product_id'].nunique()}")

# Rows per customer stats
rows_per_cust = df_camp.groupby('customer_id')['campaign_id'].count()
print(f"Rows per customer -> Min: {rows_per_cust.min()}, Max: {rows_per_cust.max()}, Mean: {rows_per_cust.mean():.2f}, Median: {rows_per_cust.median():.2f}")

# Rows per customer-product pair
cp_pairs = df_camp.groupby(['customer_id', 'product_id'])['campaign_id'].count()
print(f"Total unique (customer_id, product_id) pairs: {len(cp_pairs)}")
print(f"Pairs appearing exactly once: {(cp_pairs == 1).sum()} ({(cp_pairs == 1).mean()*100:.2f}%)")
print(f"Pairs appearing multiple times: {(cp_pairs > 1).sum()} ({(cp_pairs > 1).mean()*100:.2f}%)")
print(f"Max records for single (customer, product) pair: {cp_pairs.max()}")

print("\nExample repeated customer-product pairs:")
repeated_pairs = cp_pairs[cp_pairs > 1].head(3)
for (c_id, p_id), count in repeated_pairs.items():
    print(f"  Customer {c_id}, Product {p_id} -> {count} records")
    subset = df_camp[(df_camp['customer_id'] == c_id) & (df_camp['product_id'] == p_id)]
    print(subset[['campaign_id', 'customer_id', 'product_id', 'campaign_days_since_start', 'offer_value', 'converted']].to_string(index=False))

# 3. Product Coverage & Catalog Mapping
print("\n--- 3. Product Coverage & Response Rates ---")
prod_map = df_prod.set_index('product_id')['product_name'].to_dict()
cat_map = df_prod.set_index('product_id')['category'].to_dict()

trainable_prods = [f"P00{i}" if i < 10 else f"P0{i}" for i in range(1, 11)]

prod_summary = []
for p in trainable_prods:
    sub = df_camp[df_camp['product_id'] == p]
    pname = prod_map.get(p, "Unknown")
    c_rows = len(sub)
    u_cust = sub['customer_id'].nunique() if c_rows > 0 else 0
    pos = (sub['converted'] == 1).sum() if c_rows > 0 else 0
    neg = (sub['converted'] == 0).sum() if c_rows > 0 else 0
    crate = (pos / c_rows * 100) if c_rows > 0 else 0.0
    prod_summary.append({
        'product_id': p,
        'product_name': pname,
        'category': cat_map.get(p, "N/A"),
        'campaign_rows': c_rows,
        'unique_customers': u_cust,
        'positive_responses': pos,
        'negative_responses': neg,
        'conversion_rate_pct': round(crate, 2)
    })

df_prod_summary = pd.DataFrame(prod_summary)
print(df_prod_summary.to_string(index=False))

print("\n--- 4. Catalog-Only Products (P011-P016) ---")
catalog_only = [f"P0{i}" for i in range(11, 17)]
for p in catalog_only:
    pname = prod_map.get(p, "Unknown")
    c_rows = (df_camp['product_id'] == p).sum()
    print(f"  {p} | {pname} | In Catalog: YES | Campaign Rows: {c_rows} | Reason: No historical campaign observations available")

# 4. Dates Analysis
print("\n--- 5. Campaign Dates Analysis ---")
if 'campaign_days_since_start' in df_camp.columns:
    days = df_camp['campaign_days_since_start']
    print(f"campaign_days_since_start -> Min: {days.min()}, Max: {days.max()}, Median: {days.median()}, Mean: {days.mean():.2f}")

# 5. Potential Leakage Check
print("\n--- 6. Potential Leakage Check ---")
print("Full dataset columns related to targets/subscriptions:")
print(f"term_deposit_subscribed in Full dataset: {df_full['term_deposit_subscribed'].value_counts().to_dict()}")

leakage_items = [
    {"column": "converted", "dataset": "campaign_history", "potential_leakage": "YES (TARGET)", "reason": "This is the primary binary response variable to be predicted.", "decision": "TARGET"},
    {"column": "term_deposit_subscribed", "dataset": "customer_kmeans_full", "potential_leakage": "YES", "reason": "Existing product ownership / historical subscription flag. If predicting deposit product propensity (e.g., P005/P011), could cause target leakage or duplicate signal.", "decision": "REVIEW"},
    {"column": "has_credit_card", "dataset": "customer_kmeans_full", "potential_leakage": "NO", "reason": "Current product ownership feature (baseline profile at start of campaign).", "decision": "SAFE"},
    {"column": "has_personal_loan", "dataset": "customer_kmeans_full", "potential_leakage": "NO", "reason": "Current product ownership feature.", "decision": "SAFE"},
    {"column": "has_home_loan", "dataset": "customer_kmeans_full", "potential_leakage": "NO", "reason": "Current product ownership feature.", "decision": "SAFE"},
    {"column": "has_fd", "dataset": "customer_kmeans_full", "potential_leakage": "NO", "reason": "Current product ownership feature.", "decision": "SAFE"},
    {"column": "has_insurance", "dataset": "customer_kmeans_full", "potential_leakage": "NO", "reason": "Current product ownership feature.", "decision": "SAFE"},
    {"column": "has_investment", "dataset": "customer_kmeans_full", "potential_leakage": "NO", "reason": "Current product ownership feature.", "decision": "SAFE"},
]
df_leak = pd.DataFrame(leakage_items)
print(df_leak.to_string(index=False))

