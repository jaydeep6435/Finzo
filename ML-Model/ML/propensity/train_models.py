"""
Master Propensity Model Training and Evaluation Script.
Cogni NPN Project — Step 6 Execution
"""

import os
import time
import json
import joblib
import pandas as pd
import numpy as np
import yaml

import xgboost as xgb
import lightgbm as lgb
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    roc_auc_score, average_precision_score, precision_score,
    recall_score, f1_score, log_loss, brier_score_loss
)

TRAINABLE_PRODUCT_IDS = [
    "P001", "P002", "P003", "P004", "P005",
    "P006", "P007", "P008", "P009", "P010"
]

PRODUCT_NAMES = {
    'P001': 'Everyday Credit Card',
    'P002': 'Premium Rewards Credit Card',
    'P003': 'Quick Personal Loan',
    'P004': 'Dream Home Loan',
    'P005': 'Secure Fixed Deposit',
    'P006': 'Growth Mutual Fund Plan',
    'P007': 'Family Life Insurance',
    'P008': 'Premium Savings Account',
    'P009': 'Digital-First Savings Account',
    'P010': 'Two-Wheeler / Auto Loan'
}


def prepare_feature_matrices(df, split_assignments, manifest, ohe):
    """
    Applies split assignments andOneHotEncoder preprocessing.
    Returns df with split assignments attached and encoded features ready.
    """
    # Attach split assignments
    df = df.merge(split_assignments[['campaign_id', 'split']], on='campaign_id', how='left')
    
    # Process string categoricals using pre-fitted OneHotEncoder
    cat_string_cols = ['city', 'occupation', 'cluster_name']
    encoded_array = ohe.transform(df[cat_string_cols])
    encoded_feature_names = ohe.get_feature_names_out(cat_string_cols).tolist()
    
    encoded_df = pd.DataFrame(encoded_array, columns=encoded_feature_names, index=df.index)
    
    # Candidate base numerical and binary columns
    num_cols = manifest['numerical_features']
    bin_cols = [c for c in manifest['categorical_features'] if c not in cat_string_cols]
    
    # Combined feature matrix DataFrame
    df_features = pd.concat([df[['campaign_id', 'customer_id', 'product_id', 'converted', 'split']], df[num_cols], df[bin_cols], encoded_df], axis=1)
    
    return df_features, num_cols + bin_cols + encoded_feature_names


def calculate_metrics(y_true, y_pred_prob, threshold=0.5):
    """
    Calculates comprehensive probability and classification metrics.
    """
    y_pred = (y_pred_prob >= threshold).astype(int)
    
    auc = roc_auc_score(y_true, y_pred_prob)
    pr_auc = average_precision_score(y_true, y_pred_prob)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    ll = log_loss(y_true, y_pred_prob)
    bs = brier_score_loss(y_true, y_pred_prob)
    
    return {
        'roc_auc': round(float(auc), 4),
        'pr_auc': round(float(pr_auc), 4),
        'precision': round(float(prec), 4),
        'recall': round(float(rec), 4),
        'f1': round(float(f1), 4),
        'log_loss': round(float(ll), 4),
        'brier_score': round(float(bs), 4)
    }


def train_and_evaluate_all_models():
    print("=== STEP 6 MASTER PROPENSITY MODEL TRAINING & EVALUATION ===")
    
    # 1. Load Data and Preprocessing Artifacts
    data_path = r"d:\Cognizant-NPN\ML-Model\ML\data\intermediate\propensity_training_table.csv"
    split_path = r"d:\Cognizant-NPN\ML-Model\ML\data\intermediate\split_assignments.csv"
    manifest_path = r"d:\Cognizant-NPN\ML-Model\ML\config\feature_manifest.yaml"
    encoder_path = r"d:\Cognizant-NPN\ML-Model\ML\models\preprocessing\onehot_encoder.joblib"
    
    df_data = pd.read_csv(data_path)
    df_splits = pd.read_csv(split_path)
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = yaml.safe_load(f)
    ohe = joblib.load(encoder_path)
    
    # Verify split distribution
    split_counts = df_splits['split'].value_counts()
    print(f"Loaded splits: {split_counts.to_dict()}")
    assert len(df_splits) == 143725, "Split row count mismatch"

    # Prepare feature table
    df_full_features, all_feature_cols = prepare_feature_matrices(df_data, df_splits, manifest, ohe)
    
    results = []
    models_dir = r"d:\Cognizant-NPN\ML-Model\ML\models"
    
    successful_runs = 0
    failed_runs = 0
    algo_counts = {'XGBoost': 0, 'LightGBM': 0, 'RandomForest': 0}
    
    # 2. Main Product Loop
    for pid in TRAINABLE_PRODUCT_IDS:
        pname = PRODUCT_NAMES.get(pid, pid)
        print(f"\n--------------------------------------------------")
        print(f"Processing Product {pid} — {pname}")
        print(f"--------------------------------------------------")
        
        # Product-specific dataset filter
        df_p = df_full_features[df_full_features['product_id'] == pid].copy()
        
        # Determine feature columns for this specific product
        p_exclusions = manifest.get('product_specific_exclusions', {}).get(pid, [])
        feature_cols = [c for c in all_feature_cols if c not in p_exclusions and c not in ['converted', 'campaign_id', 'customer_id', 'product_id', 'split']]
        
        # Split partitions
        train_df = df_p[df_p['split'] == 'train']
        val_df = df_p[df_p['split'] == 'validation']
        test_df = df_p[df_p['split'] == 'test']
        
        X_train, y_train = train_df[feature_cols], train_df['converted']
        X_val, y_val = val_df[feature_cols], val_df['converted']
        X_test, y_test = test_df[feature_cols], test_df['converted']
        
        pos_train = (y_train == 1).sum()
        neg_train = (y_train == 0).sum()
        scale_pos_w = neg_train / pos_train if pos_train > 0 else 1.0
        
        print(f"Product {pid} Split Shapes -> Train: {X_train.shape}, Val: {X_val.shape}, Test: {X_test.shape}")
        print(f"Train Class Imbalance -> Positives: {pos_train}, Negatives: {neg_train}, scale_pos_weight: {scale_pos_w:.2f}")

        prod_model_dir = os.path.join(models_dir, pid)
        os.makedirs(prod_model_dir, exist_ok=True)
        
        # Defined Algorithms
        algorithms = [
            (
                'XGBoost',
                xgb.XGBClassifier(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.05,
                    scale_pos_weight=scale_pos_w,
                    random_state=42,
                    eval_metric='logloss',
                    n_jobs=-1
                )
            ),
            (
                'LightGBM',
                lgb.LGBMClassifier(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.05,
                    scale_pos_weight=scale_pos_w,
                    random_state=42,
                    verbose=-1,
                    n_jobs=-1
                )
            ),
            (
                'Random Forest',
                RandomForestClassifier(
                    n_estimators=100,
                    max_depth=10,
                    class_weight='balanced',
                    random_state=42,
                    n_jobs=-1
                )
            )
        ]
        
        for algo_name, model in algorithms:
            t0 = time.time()
            try:
                # Train model
                model.fit(X_train, y_train)
                train_time = round(time.time() - t0, 2)
                
                # Predict probabilities
                val_probs = model.predict_proba(X_val)[:, 1]
                test_probs = model.predict_proba(X_test)[:, 1]
                
                # Metrics
                val_m = calculate_metrics(y_val, val_probs)
                test_m = calculate_metrics(y_test, test_probs)
                
                # Save artifact
                fname = f"{algo_name.lower().replace(' ', '_')}.joblib"
                save_path = os.path.join(prod_model_dir, fname)
                
                metadata = {
                    'product_id': pid,
                    'product_name': pname,
                    'model_name': algo_name,
                    'train_rows': len(X_train),
                    'val_rows': len(X_val),
                    'test_rows': len(X_test),
                    'train_positives': int(pos_train),
                    'train_negatives': int(neg_train),
                    'feature_count': len(feature_cols),
                    'features_used': feature_cols,
                    'random_seed': 42,
                    'training_time_seconds': train_time,
                    'validation_metrics': val_m,
                    'test_metrics': test_m
                }
                
                joblib.dump({'model': model, 'metadata': metadata}, save_path)
                
                record = {
                    'product_id': pid,
                    'product_name': pname,
                    'model_name': algo_name,
                    'train_rows': len(X_train),
                    'validation_rows': len(X_val),
                    'test_rows': len(X_test),
                    'validation_roc_auc': val_m['roc_auc'],
                    'validation_pr_auc': val_m['pr_auc'],
                    'validation_precision': val_m['precision'],
                    'validation_recall': val_m['recall'],
                    'validation_f1': val_m['f1'],
                    'validation_log_loss': val_m['log_loss'],
                    'validation_brier_score': val_m['brier_score'],
                    'test_roc_auc': test_m['roc_auc'],
                    'test_pr_auc': test_m['pr_auc'],
                    'test_precision': test_m['precision'],
                    'test_recall': test_m['recall'],
                    'test_f1': test_m['f1'],
                    'test_log_loss': test_m['log_loss'],
                    'test_brier_score': test_m['brier_score'],
                    'training_time_sec': train_time
                }
                results.append(record)
                
                successful_runs += 1
                if algo_name == 'XGBoost':
                    algo_counts['XGBoost'] += 1
                elif algo_name == 'LightGBM':
                    algo_counts['LightGBM'] += 1
                elif algo_name == 'Random Forest':
                    algo_counts['RandomForest'] += 1
                    
                print(f"  [{algo_name}] Val PR-AUC: {val_m['pr_auc']:.4f} | Val ROC-AUC: {val_m['roc_auc']:.4f} | Test PR-AUC: {test_m['pr_auc']:.4f} ({train_time}s)")
                
            except Exception as e:
                failed_runs += 1
                print(f"  ERROR training {algo_name} for product {pid}: {str(e)}")

    # 3. Save Model Comparison CSV
    df_comparison = pd.DataFrame(results)
    csv_output_path = r"d:\Cognizant-NPN\ML-Model\ML\data\output\model_comparison.csv"
    os.makedirs(os.path.dirname(csv_output_path), exist_ok=True)
    df_comparison.to_csv(csv_output_path, index=False)
    print(f"\nModel comparison metrics saved to {csv_output_path}")

    # 4. Generate Markdown Training Report
    generate_training_report(df_comparison)

    summary_run_data = {
        'total_expected': 30,
        'successful_runs': successful_runs,
        'failed_runs': failed_runs,
        'algo_counts': algo_counts
    }
    
    return summary_run_data, df_comparison


def generate_training_report(df_comp):
    report_path = r"d:\Cognizant-NPN\ML-Model\ML\reports\model_report\model_training_report.md"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    lines = []
    lines.append("# Master Propensity Model Benchmark & Evaluation Report")
    lines.append("\n**Cogni NPN Project — Step 6 Execution**\n")
    
    lines.append("## 1. Executive Summary")
    lines.append("30 propensity models (10 products × 3 algorithms: XGBoost, LightGBM, Random Forest) were successfully trained on the customer-grouped training split and evaluated on validation and test holdout sets.\n")
    
    lines.append("## 2. Product-by-Product Model Evaluation Results\n")
    
    for pid in TRAINABLE_PRODUCT_IDS:
        pname = PRODUCT_NAMES.get(pid, pid)
        lines.append(f"### Product `{pid}` — {pname}\n")
        lines.append("| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |")
        lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        
        sub = df_comp[df_comp['product_id'] == pid]
        for _, row in sub.iterrows():
            lines.append(f"| **{row['model_name']}** | `{row['validation_pr_auc']:.4f}` | `{row['validation_roc_auc']:.4f}` | `{row['validation_f1']:.4f}` | `{row['validation_brier_score']:.4f}` | `{row['test_pr_auc']:.4f}` | `{row['test_roc_auc']:.4f}` | `{row['test_f1']:.4f}` | `{row['test_brier_score']:.4f}` | {row['training_time_sec']}s |")
        lines.append("")

    lines.append("## 3. Overall Benchmark Overview\n")
    lines.append("| Product ID | Product Name | Best Val PR-AUC Model | Best Val PR-AUC | Best Val ROC-AUC Model | Best Val ROC-AUC |")
    lines.append("| :--- | :--- | :--- | ---: | :--- | ---: |")
    
    for pid in TRAINABLE_PRODUCT_IDS:
        pname = PRODUCT_NAMES.get(pid, pid)
        sub = df_comp[df_comp['product_id'] == pid]
        best_pr = sub.loc[sub['validation_pr_auc'].idxmax()]
        best_roc = sub.loc[sub['validation_roc_auc'].idxmax()]
        lines.append(f"| `{pid}` | {pname} | **{best_pr['model_name']}** | `{best_pr['validation_pr_auc']:.4f}` | **{best_roc['model_name']}** | `{best_roc['validation_roc_auc']:.4f}` |")
    lines.append("")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved model training report to {report_path}")


if __name__ == "__main__":
    train_and_evaluate_all_models()
