import os
import joblib
import pandas as pd
import numpy as np
import yaml
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import brier_score_loss, log_loss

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

print("=== CALIBRATION METHOD COMPARISON ===")

for idx, row in df_registry.iterrows():
    pid = row['product_id']
    pname = row['product_name']
    mname = row['selected_model']
    mpath = os.path.join(base_dir, row['model_path'])
    
    payload = joblib.load(mpath)
    model = payload['model']
    feature_cols = payload['metadata']['features_used']
    
    df_p = df_features[df_features['product_id'] == pid].copy()
    
    train_df = df_p[df_p['split'] == 'train']
    val_df = df_p[df_p['split'] == 'validation']
    test_df = df_p[df_p['split'] == 'test']
    
    X_tr, y_tr = train_df[feature_cols], train_df['converted']
    X_va, y_va = val_df[feature_cols], val_df['converted']
    X_te, y_te = test_df[feature_cols], test_df['converted']
    
    # Raw probabilities
    tr_raw = model.predict_proba(X_tr)[:, 1]
    va_raw = model.predict_proba(X_va)[:, 1]
    te_raw = model.predict_proba(X_te)[:, 1]
    
    brier_raw_va = brier_score_loss(y_va, va_raw)
    ll_raw_va = log_loss(y_va, va_raw)
    
    brier_raw_te = brier_score_loss(y_te, te_raw)
    ll_raw_te = log_loss(y_te, te_raw)
    
    # Fit Platt Scaling (Sigmoid) on Training Probs
    # To calibrate, map logit(tr_raw) to y_tr using Logistic Regression
    # We clip raw probs slightly to avoid inf logit
    eps = 1e-7
    tr_clipped = np.clip(tr_raw, eps, 1 - eps)
    va_clipped = np.clip(va_raw, eps, 1 - eps)
    te_clipped = np.clip(te_raw, eps, 1 - eps)
    
    tr_logit = np.log(tr_clipped / (1 - tr_clipped)).reshape(-1, 1)
    va_logit = np.log(va_clipped / (1 - va_clipped)).reshape(-1, 1)
    te_logit = np.log(te_clipped / (1 - te_clipped)).reshape(-1, 1)
    
    lr_calib = LogisticRegression(C=1e5, solver='lbfgs')
    lr_calib.fit(tr_logit, y_tr)
    
    va_sig = lr_calib.predict_proba(va_logit)[:, 1]
    te_sig = lr_calib.predict_proba(te_logit)[:, 1]
    
    brier_sig_va = brier_score_loss(y_va, va_sig)
    ll_sig_va = log_loss(y_va, va_sig)
    
    brier_sig_te = brier_score_loss(y_te, te_sig)
    ll_sig_te = log_loss(y_te, te_sig)
    
    print(f"Product {pid} ({pname}) [{mname}]")
    print(f"  RAW      -> Val Brier: {brier_raw_va:.4f}, Val LogLoss: {ll_raw_va:.4f} | Test Brier: {brier_raw_te:.4f}, Test LogLoss: {ll_raw_te:.4f}")
    print(f"  SIGMOID  -> Val Brier: {brier_sig_va:.4f}, Val LogLoss: {ll_sig_va:.4f} | Test Brier: {brier_sig_te:.4f}, Test LogLoss: {ll_sig_te:.4f}")
    
    if brier_sig_va < brier_raw_va:
        print(f"  => Decision: SIGMOID calibration improves Brier score from {brier_raw_va:.4f} to {brier_sig_va:.4f}\n")
    else:
        print(f"  => Decision: NO_CALIBRATION (Raw probabilities perform best)\n")

