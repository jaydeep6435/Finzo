import os
import pandas as pd
import numpy as np
import yaml

base_dir = r"d:\Cognizant-NPN\ML-Model\ML\data\input"

df_full = pd.read_csv(os.path.join(base_dir, "customer_kmeans_full.csv"))
df_kmeans = pd.read_csv(os.path.join(base_dir, "customer_kmeans_output.csv"))
df_camp = pd.read_csv(os.path.join(base_dir, "campaign_history_training_ready.csv"))
df_prod = pd.read_csv(os.path.join(base_dir, "banking_products_catalog.csv"))

print("=== STEP 4 DATASET BUILDING EXPLORATION ===")

# 1. Merge Customer Full + K-Means Output
# customer_kmeans_output has: 55 base cols + segment, pca_x, pca_y, cluster_name
km_extra_cols = ['customer_id', 'segment', 'cluster_name', 'pca_x', 'pca_y']
df_cust_merged = df_full.merge(df_kmeans[km_extra_cols], on='customer_id', how='inner')
print(f"Merged Customer Profile Shape: {df_cust_merged.shape}")

# 2. Join Campaign History with Customer Profile
df_train = df_camp.merge(df_cust_merged, on='customer_id', how='left')
print(f"Joined Propensity Training Table Shape: {df_train.shape}")

# Verify target values
print(f"Target 'converted' value counts:\n{df_train['converted'].value_counts(dropna=False)}")

# Verify products
print(f"Products in training table: {sorted(df_train['product_id'].unique())}")

# Identify all columns in df_train
print(f"Total columns in joined table: {len(df_train.columns)}")
print("Sample columns:", df_train.columns[:15].tolist())

