import os
import json
import pandas as pd
import numpy as np

base_dir = r"d:\Cognizant-NPN\ML-Model\ML\data\input"

files = {
    "customer_kmeans_full": os.path.join(base_dir, "customer_kmeans_full.csv"),
    "customer_kmeans_output": os.path.join(base_dir, "customer_kmeans_output.csv"),
    "campaign_history_training_ready": os.path.join(base_dir, "campaign_history_training_ready.csv"),
    "banking_products_catalog": os.path.join(base_dir, "banking_products_catalog.csv")
}

print("=== DEEP DATASET ANALYSIS ===")

df_full = pd.read_csv(files["customer_kmeans_full"])
df_kmeans = pd.read_csv(files["customer_kmeans_output"])
df_camp = pd.read_csv(files["campaign_history_training_ready"])
df_prod = pd.read_csv(files["banking_products_catalog"])

print("\n--- 1. Customer Full Dataset ---")
print(f"Shape: {df_full.shape}")
print(f"Memory: {df_full.memory_usage(deep=True).sum() / (1024**2):.2f} MB")
print(f"Duplicates (all cols): {df_full.duplicated().sum()}")
print(f"Customer ID exists: {'customer_id' in df_full.columns}")
print(f"Customer ID unique: {df_full['customer_id'].nunique() == len(df_full)}")
print(f"Duplicate Customer IDs: {df_full['customer_id'].duplicated().sum()}")
print(f"Null Customer IDs: {df_full['customer_id'].isnull().sum()}")

print("\n--- 2. Customer KMeans Output ---")
print(f"Shape: {df_kmeans.shape}")
print(f"Memory: {df_kmeans.memory_usage(deep=True).sum() / (1024**2):.2f} MB")
print(f"Duplicates: {df_kmeans.duplicated().sum()}")
print(f"Customer ID unique: {df_kmeans['customer_id'].nunique() == len(df_kmeans)}")
print(f"Duplicate Customer IDs: {df_kmeans['customer_id'].duplicated().sum()}")
if 'segment' in df_kmeans.columns:
    print(f"Cluster count: {df_kmeans['segment'].nunique()}")
    print("Cluster value counts:\n", df_kmeans['segment'].value_counts())
if 'cluster_name' in df_kmeans.columns:
    print("Cluster names:\n", df_kmeans['cluster_name'].value_counts())

print("\n--- 3. Customer ID Compatibility (Full vs KMeans) ---")
full_ids = set(df_full['customer_id'])
kmeans_ids = set(df_kmeans['customer_id'])
both_ids = full_ids.intersection(kmeans_ids)
only_full = full_ids - kmeans_ids
only_kmeans = kmeans_ids - full_ids
print(f"Full IDs count: {len(full_ids)}")
print(f"KMeans IDs count: {len(kmeans_ids)}")
print(f"Present in both: {len(both_ids)}")
print(f"Only in Full: {len(only_full)}")
print(f"Only in KMeans: {len(only_kmeans)}")
print(f"Match %: {(len(both_ids) / len(full_ids)) * 100:.2f}%")

print("\n--- 4. Campaign History Dataset ---")
print(f"Shape: {df_camp.shape}")
print(f"Memory: {df_camp.memory_usage(deep=True).sum() / (1024**2):.2f} MB")
print(f"Duplicates: {df_camp.duplicated().sum()}")
camp_cust_ids = set(df_camp['customer_id'])
print(f"Unique customers in campaigns: {len(camp_cust_ids)}")
print(f"Total campaign rows: {len(df_camp)}")
print(f"Avg campaigns/customer: {len(df_camp) / len(camp_cust_ids):.2f}")
print(f"Max campaigns/customer: {df_camp['customer_id'].value_counts().max()}")
print(f"Target column 'converted' unique values: {df_camp['converted'].value_counts(dropna=False).to_dict()}")

print("\n--- 5. Customer ID Compatibility (Full vs Campaign) ---")
camp_both = full_ids.intersection(camp_cust_ids)
only_camp = camp_cust_ids - full_ids
only_full_camp = full_ids - camp_cust_ids
print(f"Matched customers (Full & Campaign): {len(camp_both)}")
print(f"Campaign-only customers: {len(only_camp)}")
print(f"Customer-only customers: {len(only_full_camp)}")
print(f"Match % (Campaign custs in Full): {(len(camp_both) / len(camp_cust_ids)) * 100:.2f}%")
print(f"Match % (Full custs in Campaign): {(len(camp_both) / len(full_ids)) * 100:.2f}%")

print("\n--- 6. Product Catalog ---")
print(f"Shape: {df_prod.shape}")
print(f"Unique product_id: {df_prod['product_id'].nunique()}")
print(f"Unique product_name: {df_prod['product_name'].nunique()}")
print(f"Duplicate product_ids: {df_prod['product_id'].duplicated().sum()}")
print(f"Duplicate product_names: {df_prod['product_name'].duplicated().sum()}")

print("\nProduct Inventory:")
for _, row in df_prod.iterrows():
    print(f"  {row['product_id']} | {row['product_name']} | {row['category']}")

print("\n--- 7. Response Distribution per Product ---")
resp_by_prod = df_camp.groupby('product_id')['converted'].agg(['count', 'sum', 'mean'])
resp_by_prod.columns = ['total_campaigns', 'conversions', 'conversion_rate']
print(resp_by_prod)

print("\n--- 8. Missing Values Check ---")
for name, df in [("Full", df_full), ("KMeans", df_kmeans), ("Campaign", df_camp), ("Catalog", df_prod)]:
    nulls = df.isnull().sum()
    null_cols = nulls[nulls > 0]
    print(f"\nMissing values in {name} dataset:")
    if len(null_cols) == 0:
        print("  No missing values found!")
    else:
        for col, cnt in null_cols.items():
            pct = (cnt / len(df)) * 100
            print(f"  {col}: {cnt} ({pct:.2f}%)")

print("\n--- 9. Numerical Validity & Suspicious Values ---")
print("Age range in Full:", df_full['age'].min(), "to", df_full['age'].max())
print("Credit score range in Full:", df_full['credit_score'].min(), "to", df_full['credit_score'].max())
print("Monthly income min in Full:", df_full['monthly_income'].min())
print("Negative monthly income count:", (df_full['monthly_income'] < 0).sum())
print("Negative age count:", (df_full['age'] < 0).sum())
print("Infinite values count in Full:", np.isinf(df_full.select_dtypes(include=np.number)).sum().sum())

