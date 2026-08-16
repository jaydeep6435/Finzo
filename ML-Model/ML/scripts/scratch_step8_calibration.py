import os
import joblib
import pandas as pd
import numpy as np
import yaml
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import brier_score_loss, log_loss, precision_score, recall_score, f1_score, roc_auc_score, average_precision_score

base_dir = r"d:\Cognizant-NPN\ML-Model"
registry_path = os.path.join(base_dir, "ML/data/output/model_registry.csv")
data_path = os.path.join(base_dir, "ML/data/intermediate/propensity_training_table.csv")
split_path = os.path.join(base_dir, "ML/data/intermediate/split_assignments.csv")
manifest_path = os.path.join(base_dir, "ML/config/feature_manifest.yaml")
encoder_path = os.path.join(base_dir, "ML/models/preprocessing/onehot_encoder.joblib")

df_registry = pd.read_csv(registry_path)
df_data = pd.read_csv(data_path)
df_splits = pd.read_csv(split_path)
with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = yaml.safe_load(f)
ohe = joblib.load(encoder_path)

df_full = df_data.merge(df_splits[['campaign_id', 'split']], on='campaign_id', how='left')

# Prepare one-hot features
cat_string_cols = ['city', 'occupation', 'cluster_name']
encoded_array = ohe.transform(df_full[cat_string_cols])
encoded_feature_names = ohe.get_feature_names_out(cat_string_cols).tolist()
encoded_df = pd.DataFrame(encoded_array, columns=encoded_feature_names, index=df_full.index)

num_cols = manifest['numerical_features']
bin_cols = [c for c in manifest['categorical_features'] if c not in cat_string_cols]
df_features = pd.concat([df_full[['campaign_id', 'customer_id', 'product_id', 'converted', 'split']], df_full[num_cols], df_full[bin_cols], encoded_df], axis=1)

print("=== STEP 8 CALIBRATION & THRESHOLD SEARCH EXPLORATION ===")

for idx, row in df_registry.iterrows():
    pid = row['product_id']
    pname = row['product_name']
    mname = row['selected_model']
    mpath = os.path.join(base_dir, row['model_path'])
    
    payload = joblib.load(mpath)
    model = payload['model']
    
    df_p = df_features[df_features['product_id'] == pid].copy()
    feature_cols = payload['metadata']['features_used']
    
    val_df = df_p[df_p['split'] == 'validation']
    test_df = df_p[df_p['split'] == 'test']
    
    X_val, y_val = val_df[feature_cols], val_df['converted']
    X_test, y_test = test_df[feature_cols], test_df['converted']
    
    val_probs = model.predict_proba(X_val)[:, 1]
    test_probs = model.predict_proba(X_test)[:, 1]
    
    brier_base = brier_score_loss(y_val, val_probs)
    ll_base = log_loss(y_val, val_probs)
    
    # Search optimal F1 threshold on Validation
    thresholds = np.arange(0.01, 1.00, 0.01)
    best_th = 0.5
    best_f1 = -1.0
    best_prec = 0.0
    best_rec = 0.0
    
    for th in thresholds:
        preds = (val_probs >= th).astype(int)
        p = precision_score(y_val, preds, zero_division=0)
        r = recall_score(y_val, preds, zero_division=0)
        f = f1_score(y_val, preds, zero_division=0)
        
        if f > best_f1:
            best_f1 = f
            best_th = th
            best_prec = p
            best_rec = r
        elif abs(f - best_f1) < 1e-6:
            if p > best_prec:
                best_f1 = f
                best_th = th
                best_prec = p
                best_rec = r
                
    pos_rate_val = (val_probs >= best_th).mean() * 100
    actual_pos_val = y_val.mean() * 100
    
    print(f"Product {pid} ({pname}) - Winner: {mname}")
    print(f"  Baseline Brier: {brier_base:.4f}, LogLoss: {ll_base:.4f}")
    print(f"  Best Val Threshold: {best_th:.2f} -> Val F1: {best_f1:.4f}, Prec: {best_prec:.4f}, Rec: {best_rec:.4f}")
    print(f"  Val Pred Pos Rate: {pos_rate_val:.2f}% (Actual: {actual_pos_val:.2f}%)\n")

