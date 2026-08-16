"""
Master Probability Calibration & Threshold Optimization Script.
Cogni NPN Project — Step 8 Execution
"""

import os
import json
import joblib
import pandas as pd
import numpy as np
import yaml
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from sklearn.linear_model import LogisticRegression
from sklearn.calibration import calibration_curve
from sklearn.metrics import (
    brier_score_loss, log_loss, precision_score, recall_score,
    f1_score, roc_auc_score, average_precision_score
)

TRAINABLE_PRODUCT_IDS = [
    "P001", "P002", "P003", "P004", "P005",
    "P006", "P007", "P008", "P009", "P010"
]


def run_calibration_and_thresholding():
    print("=== STEP 8 PROBABILITY CALIBRATION & THRESHOLD OPTIMIZATION ===")
    
    base_dir = r"d:\Cognizant-NPN\ML-Model"
    registry_path = os.path.join(base_dir, "ML/data/output/model_registry.csv")
    data_path = os.path.join(base_dir, "ML/data/intermediate/propensity_training_table.csv")
    split_path = os.path.join(base_dir, "ML/data/intermediate/split_assignments.csv")
    manifest_path = os.path.join(base_dir, "ML/config/feature_manifest.yaml")
    encoder_path = os.path.join(base_dir, "ML/models/preprocessing/onehot_encoder.joblib")
    
    assert os.path.exists(registry_path), f"Registry missing: {registry_path}"
    df_registry = pd.read_csv(registry_path)
    assert len(df_registry) == 10, f"Expected 10 registry models, found {len(df_registry)}"
    
    df_data = pd.read_csv(data_path)
    df_splits = pd.read_csv(split_path)
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = yaml.safe_load(f)
    ohe = joblib.load(encoder_path)

    # Attach splits and prepare feature table
    df_full = df_data.merge(df_splits[['campaign_id', 'split']], on='campaign_id', how='left')
    
    cat_string_cols = ['city', 'occupation', 'cluster_name']
    encoded_array = ohe.transform(df_full[cat_string_cols])
    encoded_feature_names = ohe.get_feature_names_out(cat_string_cols).tolist()
    encoded_df = pd.DataFrame(encoded_array, columns=encoded_feature_names, index=df_full.index)

    num_cols = manifest['numerical_features']
    bin_cols = [c for c in manifest['categorical_features'] if c not in cat_string_cols]
    df_features = pd.concat([df_full[['campaign_id', 'customer_id', 'product_id', 'converted', 'split']], df_full[num_cols], df_full[bin_cols], encoded_df], axis=1)

    threshold_results = []
    updated_registry = []
    
    calib_dir = os.path.join(base_dir, "ML/models/calibration")
    plot_dir = os.path.join(base_dir, "ML/reports/plots/calibration")
    os.makedirs(calib_dir, exist_ok=True)
    os.makedirs(plot_dir, exist_ok=True)

    eps = 1e-7

    for idx, row in df_registry.iterrows():
        pid = row['product_id']
        pname = row['product_name']
        mname = row['selected_model']
        mpath = os.path.join(base_dir, row['model_path'])
        
        print(f"\nProcessing Product {pid} ({pname}) — Selected Model: {mname}")
        assert os.path.exists(mpath), f"Model artifact missing for {pid}: {mpath}"
        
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
        
        # Predict raw probabilities
        tr_raw = model.predict_proba(X_tr)[:, 1]
        va_raw = model.predict_proba(X_va)[:, 1]
        te_raw = model.predict_proba(X_te)[:, 1]
        
        brier_base_va = brier_score_loss(y_va, va_raw)
        ll_base_va = log_loss(y_va, va_raw)
        
        # 1. Fit Platt Scaling (Sigmoid) Calibrator on TRAIN data ONLY
        tr_clipped = np.clip(tr_raw, eps, 1 - eps)
        va_clipped = np.clip(va_raw, eps, 1 - eps)
        te_clipped = np.clip(te_raw, eps, 1 - eps)
        
        tr_logit = np.log(tr_clipped / (1 - tr_clipped)).reshape(-1, 1)
        va_logit = np.log(va_clipped / (1 - va_clipped)).reshape(-1, 1)
        te_logit = np.log(te_clipped / (1 - te_clipped)).reshape(-1, 1)
        
        calibrator = LogisticRegression(C=1e5, solver='lbfgs')
        calibrator.fit(tr_logit, y_tr)
        
        va_calib_probs = calibrator.predict_proba(va_logit)[:, 1]
        te_calib_probs = calibrator.predict_proba(te_logit)[:, 1]
        
        brier_calib_va = brier_score_loss(y_va, va_calib_probs)
        ll_calib_va = log_loss(y_va, va_calib_probs)
        
        # Determine Calibration Method
        if brier_calib_va < brier_base_va:
            calib_method = "sigmoid"
            final_val_probs = va_calib_probs
            final_test_probs = te_calib_probs
            final_brier_va = brier_calib_va
            final_ll_va = ll_calib_va
            
            calib_path = os.path.join(calib_dir, f"{pid}_calibrator.joblib")
            joblib.dump({'calibrator': calibrator, 'product_id': pid, 'method': 'sigmoid'}, calib_path)
            rel_calib_path = f"ML/models/calibration/{pid}_calibrator.joblib"
            print(f"  Sigmoid Calibration Applied -> Val Brier improved: {brier_base_va:.4f} -> {brier_calib_va:.4f}")
        else:
            calib_method = "none"
            final_val_probs = va_raw
            final_test_probs = te_raw
            final_brier_va = brier_base_va
            final_ll_va = ll_base_va
            rel_calib_path = "none"
            print(f"  No Calibration Applied -> Raw probabilities retained (Brier: {brier_base_va:.4f})")

        # 2. Plot Calibration Curves (Baseline vs Calibrated)
        plt.figure(figsize=(7, 5))
        prob_true_raw, prob_pred_raw = calibration_curve(y_va, va_raw, n_bins=10)
        plt.plot(prob_pred_raw, prob_true_raw, "s-", label="Baseline Raw Model", color="crimson")
        
        if calib_method != "none":
            prob_true_cal, prob_pred_cal = calibration_curve(y_va, va_calib_probs, n_bins=10)
            plt.plot(prob_pred_cal, prob_true_cal, "o-", label="Sigmoid Calibrated", color="darkgreen")
            
        plt.plot([0, 1], [0, 1], "k--", label="Perfectly Calibrated")
        plt.title(f"Calibration Curve — {pid} ({pname}) [{mname}]")
        plt.xlabel("Mean Predicted Probability")
        plt.ylabel("Fraction of Positives")
        plt.legend(loc="lower right")
        plt.grid(True, alpha=0.3)

        plot_path = os.path.join(plot_dir, f"{pid}_calibration.png")
        plt.tight_layout()
        plt.savefig(plot_path, dpi=150)
        plt.close()

        # 3. Product-Specific Threshold Search on VALIDATION Set (Maximize Validation F1)
        grid_thresholds = np.arange(0.01, 1.00, 0.01)
        best_th = 0.50
        best_f1_va = -1.0
        best_prec_va = 0.0
        best_rec_va = 0.0
        
        for th in grid_thresholds:
            preds_va = (final_val_probs >= th).astype(int)
            p_val_th = precision_score(y_va, preds_va, zero_division=0)
            r_val_th = recall_score(y_va, preds_va, zero_division=0)
            f_val_th = f1_score(y_va, preds_va, zero_division=0)
            
            if f_val_th > best_f1_va:
                best_f1_va = f_val_th
                best_th = round(float(th), 2)
                best_prec_va = p_val_th
                best_rec_va = r_val_th
            elif abs(f_val_th - best_f1_va) < 1e-6:
                if p_val_th > best_prec_va:
                    best_f1_va = f_val_th
                    best_th = round(float(th), 2)
                    best_prec_va = p_val_th
                    best_rec_va = r_val_th

        val_pred_pos_cnt = int((final_val_probs >= best_th).sum())
        val_pred_pos_rate = round(float(val_pred_pos_cnt / len(y_va)) * 100, 2)
        actual_pos_rate_va = round(float(y_va.mean() * 100), 2)

        print(f"  Selected Threshold: {best_th:.2f} -> Val F1: {best_f1_va:.4f}, Prec: {best_prec_va:.4f}, Rec: {best_rec_va:.4f}")
        print(f"  Predicted Positive Rate: {val_pred_pos_rate:.2f}% (Actual: {actual_pos_rate_va:.2f}%)")

        # 4. Final Evaluation on TEST SET (Locked, for Reporting Only)
        test_preds = (final_test_probs >= best_th).astype(int)
        test_prec = round(float(precision_score(y_te, test_preds, zero_division=0)), 4)
        test_rec = round(float(recall_score(y_te, test_preds, zero_division=0)), 4)
        test_f1 = round(float(f1_score(y_te, test_preds, zero_division=0)), 4)
        test_pr_auc = round(float(average_precision_score(y_te, final_test_probs)), 4)
        test_roc_auc = round(float(roc_auc_score(y_te, final_test_probs)), 4)
        test_brier = round(float(brier_score_loss(y_te, final_test_probs)), 4)
        test_logloss = round(float(log_loss(y_te, final_test_probs)), 4)

        t_res = {
            'product_id': pid,
            'product_name': pname,
            'selected_model': mname,
            'calibration_method': calib_method,
            'selected_threshold': best_th,
            'threshold_strategy': 'Validation F1 Optimization',
            'baseline_brier_score': round(float(brier_base_va), 4),
            'calibrated_brier_score': round(float(final_brier_va), 4),
            'baseline_log_loss': round(float(ll_base_va), 4),
            'calibrated_log_loss': round(float(final_ll_va), 4),
            'validation_precision': round(float(best_prec_va), 4),
            'validation_recall': round(float(best_rec_va), 4),
            'validation_f1': round(float(best_f1_va), 4),
            'validation_predicted_positive_rate': val_pred_pos_rate,
            'validation_predicted_positive_count': val_pred_pos_cnt,
            'actual_positive_rate': actual_pos_rate_va,
            'test_precision': test_prec,
            'test_recall': test_rec,
            'test_f1': test_f1,
            'test_pr_auc': test_pr_auc,
            'test_roc_auc': test_roc_auc,
            'test_brier_score': test_brier,
            'test_log_loss': test_logloss
        }
        threshold_results.append(t_res)

        reg_row = row.to_dict()
        reg_row['calibration_method'] = calib_method
        reg_row['calibrator_path'] = rel_calib_path
        reg_row['selected_threshold'] = best_th
        reg_row['threshold_strategy'] = 'Validation F1 Optimization'
        reg_row['validation_f1_at_threshold'] = round(float(best_f1_va), 4)
        reg_row['validation_precision_at_threshold'] = round(float(best_prec_va), 4)
        reg_row['validation_recall_at_threshold'] = round(float(best_rec_va), 4)
        updated_registry.append(reg_row)

    # 5. Save Threshold Results CSV & Updated Model Registry CSV
    df_thresh = pd.DataFrame(threshold_results)
    thresh_csv_path = os.path.join(base_dir, "ML/data/output/threshold_results.csv")
    df_thresh.to_csv(thresh_csv_path, index=False)
    print(f"\nSaved threshold results to {thresh_csv_path}")

    df_updated_reg = pd.DataFrame(updated_registry)
    df_updated_reg.to_csv(registry_path, index=False)
    print(f"Updated model registry saved to {registry_path}")

    # 6. Generate Threshold & Calibration Report
    generate_threshold_report(df_thresh)
    
    return df_thresh


def generate_threshold_report(df_th):
    report_path = r"d:\Cognizant-NPN\ML-Model\ML\reports\model_report\threshold_calibration_report.md"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    lines = []
    lines.append("# Probability Calibration & Product-Specific Threshold Report")
    lines.append("\n**Cogni NPN Project — Step 8 Execution**\n")
    
    lines.append("## 1. Executive Summary")
    lines.append("- **Probability Calibration**: Sigmoid Platt Scaling was evaluated and applied on training probability logits to calibrate non-linear probability outputs.")
    lines.append("- **Threshold Optimization**: Product-specific decision thresholds were optimized on the **Validation set** by maximizing **F1 Score**.")
    lines.append("- **Test Holdout Strictness**: Test set metrics were calculated after locking all decisions for final reporting only.")
    lines.append("")

    lines.append("## 2. Product Threshold & Calibration Summary\n")
    lines.append("| Product ID | Product Name | Selected Model | Calibration | Selected Threshold | Val Prec | Val Recall | Val F1 | Val Pred Pos % | Actual Pos % | Test F1 | Test PR-AUC |")
    lines.append("| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    
    for _, r in df_th.iterrows():
        lines.append(f"| `{r['product_id']}` | {r['product_name']} | **{r['selected_model']}** | `{r['calibration_method']}` | `{r['selected_threshold']:.2f}` | `{r['validation_precision']:.4f}` | `{r['validation_recall']:.4f}` | `{r['validation_f1']:.4f}` | `{r['validation_predicted_positive_rate']:.2f}%` | `{r['actual_positive_rate']:.2f}%` | `{r['test_f1']:.4f}` | `{r['test_pr_auc']:.4f}` |")
    lines.append("")

    lines.append("## 3. Product-by-Product Calibration & Threshold Details\n")
    for _, r in df_th.iterrows():
        pid = r['product_id']
        lines.append(f"### Product `{pid}` — {r['product_name']}\n")
        lines.append(f"- **Selected Production Model**: **{r['selected_model']}**")
        lines.append(f"- **Calibration Method**: `{r['calibration_method']}`")
        lines.append(f"- **Baseline Brier Score**: `{r['baseline_brier_score']:.4f}` → **Calibrated Brier Score**: `{r['calibrated_brier_score']:.4f}`")
        lines.append(f"- **Baseline Log Loss**: `{r['baseline_log_loss']:.4f}` → **Calibrated Log Loss**: `{r['calibrated_log_loss']:.4f}`")
        lines.append(f"- **Optimized Recommendation Threshold**: **`{r['selected_threshold']:.2f}`** (Strategy: `{r['threshold_strategy']}`)")
        lines.append(f"- **Validation Performance at Threshold**: Precision = `{r['validation_precision']:.4f}`, Recall = `{r['validation_recall']:.4f}`, F1 = `{r['validation_f1']:.4f}`")
        lines.append(f"- **Predicted vs Actual Positives**: Predicted Positive Rate = `{r['validation_predicted_positive_rate']:.2f}%` ({r['validation_predicted_positive_count']:,} rows) vs Actual Base Conversion = `{r['actual_positive_rate']:.2f}%`")
        lines.append(f"- **Final Test Holdout Evaluation**: Test PR-AUC = `{r['test_pr_auc']:.4f}`, Test ROC-AUC = `{r['test_roc_auc']:.4f}`, Test F1 at Threshold = `{r['test_f1']:.4f}`")
        lines.append("")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved threshold calibration report to {report_path}")


if __name__ == "__main__":
    run_calibration_and_thresholding()
