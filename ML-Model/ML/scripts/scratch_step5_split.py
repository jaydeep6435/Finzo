import os
import pandas as pd
import numpy as np

training_table_path = r"d:\Cognizant-NPN\ML-Model\ML\data\intermediate\propensity_training_table.csv"
df_train = pd.read_csv(training_table_path)

print("=== STEP 5 EXPLORATION ===")
print(f"Loaded rows: {len(df_train)}")
print(f"Unique customers: {df_train['customer_id'].nunique()}")
print(f"Products: {sorted(df_train['product_id'].unique())}")
print(f"Target 'converted' counts:\n{df_train['converted'].value_counts(dropna=False)}")

# Inspect timeline feature: campaign_days_since_start
print("\n--- Timeline Analysis (campaign_days_since_start) ---")
days = df_train['campaign_days_since_start']
print(f"Min: {days.min():.4f}, Max: {days.max():.4f}, Mean: {days.mean():.4f}, Median: {days.median():.4f}")
print("Quantiles (10%, 25%, 50%, 75%, 90%):")
print(days.quantile([0.1, 0.25, 0.5, 0.70, 0.85, 0.90, 1.0]))

# 1. Chronological Split Option (e.g., 70% Train, 15% Val, 15% Test based on campaign_days_since_start)
train_cutoff = days.quantile(0.70)
val_cutoff = days.quantile(0.85)

train_time_mask = days <= train_cutoff
val_time_mask = (days > train_cutoff) & (days <= val_cutoff)
test_time_mask = days > val_cutoff

print(f"\nChronological Split (70/15/15 based on timeline):")
print(f"  Train rows: {train_time_mask.sum()} (Positives: {df_train.loc[train_time_mask, 'converted'].sum()}, Pos Rate: {df_train.loc[train_time_mask, 'converted'].mean()*100:.2f}%)")
print(f"  Val rows:   {val_time_mask.sum()} (Positives: {df_train.loc[val_time_mask, 'converted'].sum()}, Pos Rate: {df_train.loc[val_time_mask, 'converted'].mean()*100:.2f}%)")
print(f"  Test rows:  {test_time_mask.sum()} (Positives: {df_train.loc[test_time_mask, 'converted'].sum()}, Pos Rate: {df_train.loc[test_time_mask, 'converted'].mean()*100:.2f}%)")

train_custs = set(df_train.loc[train_time_mask, 'customer_id'])
val_custs = set(df_train.loc[val_time_mask, 'customer_id'])
test_custs = set(df_train.loc[test_time_mask, 'customer_id'])

print(f"  Unique customers in Train: {len(train_custs)}")
print(f"  Unique customers in Val:   {len(val_custs)}")
print(f"  Unique customers in Test:  {len(test_custs)}")
print(f"  Overlap Train -> Val:  {len(train_custs.intersection(val_custs))}")
print(f"  Overlap Train -> Test: {len(train_custs.intersection(test_custs))}")
print(f"  Overlap Val -> Test:   {len(val_custs.intersection(test_custs))}")

# 2. Customer Grouped Split Option (Strict customer isolation 70/15/15)
print("\n--- Customer Grouped Split Option ---")
np.random.seed(42)
all_custs = np.array(sorted(list(df_train['customer_id'].unique())))
np.random.shuffle(all_custs)

n_cust = len(all_custs)
n_train = int(n_cust * 0.70)
n_val = int(n_cust * 0.15)

train_cust_set = set(all_custs[:n_train])
val_cust_set = set(all_custs[n_train:n_train+n_val])
test_cust_set = set(all_custs[n_train+n_val:])

train_grp_mask = df_train['customer_id'].isin(train_cust_set)
val_grp_mask = df_train['customer_id'].isin(val_cust_set)
test_grp_mask = df_train['customer_id'].isin(test_cust_set)

print(f"Customer Grouped Split (70/15/15 by customer_id):")
print(f"  Train rows: {train_grp_mask.sum()} (Positives: {df_train.loc[train_grp_mask, 'converted'].sum()}, Pos Rate: {df_train.loc[train_grp_mask, 'converted'].mean()*100:.2f}%)")
print(f"  Val rows:   {val_grp_mask.sum()} (Positives: {df_train.loc[val_grp_mask, 'converted'].sum()}, Pos Rate: {df_train.loc[val_grp_mask, 'converted'].mean()*100:.2f}%)")
print(f"  Test rows:  {test_grp_mask.sum()} (Positives: {df_train.loc[test_grp_mask, 'converted'].sum()}, Pos Rate: {df_train.loc[test_grp_mask, 'converted'].mean()*100:.2f}%)")

print(f"  Overlap Train -> Val:  {len(train_cust_set.intersection(val_cust_set))}")
print(f"  Overlap Train -> Test: {len(train_cust_set.intersection(test_cust_set))}")
print(f"  Overlap Val -> Test:   {len(val_cust_set.intersection(test_cust_set))}")

# Product breakdown for Customer Grouped Split
print("\nProduct-level breakdown for Customer Grouped Split:")
for p in sorted(df_train['product_id'].unique()):
    sub = df_train[df_train['product_id'] == p]
    tr_p = sub[sub['customer_id'].isin(train_cust_set)]
    va_p = sub[sub['customer_id'].isin(val_cust_set)]
    te_p = sub[sub['customer_id'].isin(test_cust_set)]
    print(f"  {p} -> Train: {len(tr_p)} (pos {tr_p['converted'].sum()}, {tr_p['converted'].mean()*100:.2f}%) | Val: {len(va_p)} (pos {va_p['converted'].sum()}, {va_p['converted'].mean()*100:.2f}%) | Test: {len(te_p)} (pos {te_p['converted'].sum()}, {te_p['converted'].mean()*100:.2f}%)")

