"""
Master Propensity Model Selection & Registry Script.
Cogni NPN Project — Step 7 Execution
"""

import os
import json
import joblib
import pandas as pd
import numpy as np


TRAINABLE_PRODUCT_IDS = [
    "P001", "P002", "P003", "P004", "P005",
    "P006", "P007", "P008", "P009", "P010"
]


def execute_model_selection():
    print("=== STEP 7 MODEL SELECTION & REGISTRY CREATION ===")
    
    # 1. Load Model Comparison CSV
    comparison_path = r"d:\Cognizant-NPN\ML-Model\ML\data\output\model_comparison.csv"
    assert os.path.exists(comparison_path), f"Comparison file missing: {comparison_path}"
    
    df_comp = pd.read_csv(comparison_path)
    assert len(df_comp) == 30, f"Expected 30 model evaluation rows, found {len(df_comp)}"
    print(f"Successfully loaded {len(df_comp)} model evaluation results across 10 products.")

    registry_records = []
    summary_records = []
    
    base_dir = r"d:\Cognizant-NPN\ML-Model"
    verified_count = 0

    # 2. Select Winning Model per Product
    for pid in TRAINABLE_PRODUCT_IDS:
        sub = df_comp[df_comp['product_id'] == pid].copy()
        pname = sub['product_name'].iloc[0]
        
        # Sort by Validation PR-AUC (Primary), ROC-AUC (Secondary), F1 (Tertiary), Brier Score (Quaternary)
        sub_sorted = sub.sort_values(
            by=['validation_pr_auc', 'validation_roc_auc', 'validation_f1', 'validation_brier_score'],
            ascending=[False, False, False, True]
        )
        
        winner_row = sub_sorted.iloc[0]
        runner_up_row = sub_sorted.iloc[1]
        
        winner_name = winner_row['model_name']
        winner_pr = winner_row['validation_pr_auc']
        winner_roc = winner_row['validation_roc_auc']
        runner_up_name = runner_up_row['model_name']
        runner_up_pr = runner_up_row['validation_pr_auc']
        
        # Formulate explicit selection rationale
        pr_diff = winner_pr - runner_up_pr
        if pr_diff < 0.0005:
            reason = (
                f"Validation PR-AUC practically tied ({winner_name} {winner_pr:.4f} vs {runner_up_name} {runner_up_pr:.4f}); "
                f"selected {winner_name} based on higher Validation ROC-AUC ({winner_roc:.4f} vs {runner_up_row['validation_roc_auc']:.4f}) / F1 ({winner_row['validation_f1']:.4f})."
            )
        else:
            reason = (
                f"Highest Validation PR-AUC ({winner_pr:.4f}) compared to {runner_up_name} ({runner_up_pr:.4f}) "
                f"and {sub_sorted.iloc[2]['model_name']} ({sub_sorted.iloc[2]['validation_pr_auc']:.4f})."
            )
            
        m_filename = f"{winner_name.lower().replace(' ', '_')}.joblib"
        rel_model_path = f"ML/models/{pid}/{m_filename}"
        abs_model_path = os.path.join(base_dir, rel_model_path)
        
        # Verify artifact on disk
        artifact_exists = os.path.exists(abs_model_path)
        artifact_loadable = False
        if artifact_exists:
            try:
                loaded_obj = joblib.load(abs_model_path)
                assert 'model' in loaded_obj and 'metadata' in loaded_obj, "Invalid artifact payload"
                assert loaded_obj['metadata']['product_id'] == pid, "Product ID mismatch in artifact"
                artifact_loadable = True
                verified_count += 1
            except Exception as e:
                print(f"Artifact loading error for {pid} {winner_name}: {str(e)}")
                artifact_loadable = False

        registry_record = {
            'product_id': pid,
            'product_name': pname,
            'selected_model': winner_name,
            'model_path': rel_model_path,
            'validation_pr_auc': winner_row['validation_pr_auc'],
            'validation_roc_auc': winner_row['validation_roc_auc'],
            'validation_precision': winner_row['validation_precision'],
            'validation_recall': winner_row['validation_recall'],
            'validation_f1': winner_row['validation_f1'],
            'validation_log_loss': winner_row['validation_log_loss'],
            'validation_brier_score': winner_row['validation_brier_score'],
            'test_pr_auc': winner_row['test_pr_auc'],
            'test_roc_auc': winner_row['test_roc_auc'],
            'test_precision': winner_row['test_precision'],
            'test_recall': winner_row['test_recall'],
            'test_f1': winner_row['test_f1'],
            'test_log_loss': winner_row['test_log_loss'],
            'test_brier_score': winner_row['test_brier_score'],
            'artifact_verified': artifact_loadable,
            'selection_reason': reason
        }
        registry_records.append(registry_record)

        summary_record = {
            'product_id': pid,
            'product_name': pname,
            'best_model': winner_name,
            'model_path': rel_model_path,
            'primary_metric': 'Validation PR-AUC',
            'primary_metric_value': winner_row['validation_pr_auc'],
            'validation_roc_auc': winner_row['validation_roc_auc'],
            'validation_f1': winner_row['validation_f1'],
            'validation_precision': winner_row['validation_precision'],
            'validation_recall': winner_row['validation_recall'],
            'test_pr_auc': winner_row['test_pr_auc'],
            'test_roc_auc': winner_row['test_roc_auc'],
            'selection_reason': reason
        }
        summary_records.append(summary_record)
        
        print(f"Product {pid} ({pname}): WINNER -> {winner_name} (Val PR-AUC: {winner_pr:.4f}, Val ROC-AUC: {winner_roc:.4f})")

    print(f"\nArtifact Verification: {verified_count}/10 winning model files verified and loadable.")
    assert verified_count == 10, "Not all winning model artifacts could be verified!"

    # 3. Save Model Registry CSV
    df_registry = pd.DataFrame(registry_records)
    registry_csv_path = r"d:\Cognizant-NPN\ML-Model\ML\data\output\model_registry.csv"
    df_registry.to_csv(registry_csv_path, index=False)
    print(f"Saved complete Model Registry to {registry_csv_path}")

    # 4. Save Best Model Summary CSV
    df_summary = pd.DataFrame(summary_records)
    summary_csv_path = r"d:\Cognizant-NPN\ML-Model\ML\data\output\best_model_per_product.csv"
    df_summary.to_csv(summary_csv_path, index=False)
    print(f"Saved Best Model Per Product Summary to {summary_csv_path}")

    # 5. Generate Markdown Model Selection Report
    generate_selection_report(df_comp, df_registry)
    
    return df_registry


def generate_selection_report(df_comp, df_reg):
    report_path = r"d:\Cognizant-NPN\ML-Model\ML\reports\model_report\model_selection_report.md"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    lines = []
    lines.append("# Production Propensity Model Selection & Registry Report")
    lines.append("\n**Cogni NPN Project — Step 7 Execution**\n")
    
    lines.append("## 1. Model Selection Criteria & Methodology\n")
    lines.append("- **Primary Selection Metric**: `Validation PR-AUC` (Precision-Recall Area Under Curve). Chosen due to class imbalance (~7% positive conversion rate).")
    lines.append("- **Secondary Tie-Breaker**: `Validation ROC-AUC` followed by `Validation F1` and `Validation Brier Score`.")
    lines.append("- **Test Holdout Strictness**: Test set metrics were calculated purely for final unbiased reporting and were **NOT used** for model selection.")
    lines.append("- **Artifact Verification**: All 10 selected winning model `.joblib` files were verified for existence, loadability, and schema integrity.")
    lines.append("")

    lines.append("## 2. Production Model Registry (1 Winning Model per Product)\n")
    lines.append("| Product ID | Product Name | Winning Model | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Selection Rationale |")
    lines.append("| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |")
    
    for _, row in df_reg.iterrows():
        lines.append(f"| `{row['product_id']}` | {row['product_name']} | **{row['selected_model']}** | `{row['validation_pr_auc']:.4f}` | `{row['validation_roc_auc']:.4f}` | `{row['validation_f1']:.4f}` | `{row['validation_brier_score']:.4f}` | `{row['test_pr_auc']:.4f}` | `{row['test_roc_auc']:.4f}` | {row['selection_reason']} |")
    lines.append("")

    lines.append("## 3. Product-by-Product Algorithm Comparison\n")
    for pid in TRAINABLE_PRODUCT_IDS:
        pname = df_comp[df_comp['product_id'] == pid]['product_name'].iloc[0]
        lines.append(f"### Product `{pid}` — {pname}\n")
        lines.append("| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |")
        lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |")
        
        sub = df_comp[df_comp['product_id'] == pid].sort_values(by='validation_pr_auc', ascending=False)
        winner_model_name = df_reg[df_reg['product_id'] == pid]['selected_model'].iloc[0]
        
        for _, mrow in sub.iterrows():
            status = "**WINNER**" if mrow['model_name'] == winner_model_name else "Benchmark"
            lines.append(f"| {mrow['model_name']} | `{mrow['validation_pr_auc']:.4f}` | `{mrow['validation_roc_auc']:.4f}` | `{mrow['validation_f1']:.4f}` | `{mrow['validation_brier_score']:.4f}` | `{mrow['test_pr_auc']:.4f}` | `{mrow['test_roc_auc']:.4f}` | {status} |")
        
        lines.append(f"\n> **Selection Decision**: Selected **{winner_model_name}** for `{pid}` ({pname}).\n")

    lines.append("## 4. Production Architecture & Next Steps\n")
    lines.append("- **Production Models Selected**: 10 winning model files mapped in `ML/data/output/model_registry.csv`.")
    lines.append("- **Next Step (Step 8)**: Probability calibration and product-specific recommendation threshold optimization.")
    lines.append("")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved model selection report to {report_path}")


if __name__ == "__main__":
    execute_model_selection()
