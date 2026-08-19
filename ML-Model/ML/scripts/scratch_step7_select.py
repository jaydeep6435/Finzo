import os
import joblib
import pandas as pd
import numpy as np

comparison_path = r"d:\Cognizant-NPN\ML-Model\ML\data\output\model_comparison.csv"
df_comp = pd.read_csv(comparison_path)

print("=== STEP 7 MODEL SELECTION EXPLORATION ===")
print(f"Total model runs loaded: {len(df_comp)}")
print(f"Unique products: {df_comp['product_id'].nunique()}")

trainable_products = [f"P00{i}" if i < 10 else f"P0{i}" for i in range(1, 11)]

winners = []
for pid in trainable_products:
    sub = df_comp[df_comp['product_id'] == pid].copy()
    pname = sub['product_name'].iloc[0]
    
    # Sort by validation_pr_auc descending, then validation_roc_auc descending, then validation_f1 descending
    sub_sorted = sub.sort_values(
        by=['validation_pr_auc', 'validation_roc_auc', 'validation_f1', 'validation_brier_score'],
        ascending=[False, False, False, True]
    )
    
    best_row = sub_sorted.iloc[0]
    best_model = best_row['model_name']
    best_pr = best_row['validation_pr_auc']
    best_roc = best_row['validation_roc_auc']
    
    # Check for close ties (within 0.0005)
    second_row = sub_sorted.iloc[1]
    if (best_pr - second_row['validation_pr_auc']) < 0.0005:
        reason = f"Practically tied PR-AUC ({best_pr:.4f} vs {second_row['validation_pr_auc']:.4f}); selected {best_model} based on higher ROC-AUC ({best_roc:.4f} vs {second_row['validation_roc_auc']:.4f}) / F1."
    else:
        reason = f"Highest validation PR-AUC ({best_pr:.4f}) vs {second_row['model_name']} ({second_row['validation_pr_auc']:.4f})."
        
    m_filename = f"{best_model.lower().replace(' ', '_')}.joblib"
    m_path = f"ML/models/{pid}/{m_filename}"
    full_m_path = os.path.join(r"d:\Cognizant-NPN\ML-Model", m_path)
    
    # Verify artifact
    exists = os.path.exists(full_m_path)
    loadable = False
    if exists:
        try:
            art = joblib.load(full_m_path)
            loadable = True
        except Exception as e:
            loadable = False
            
    winners.append({
        'product_id': pid,
        'product_name': pname,
        'selected_model': best_model,
        'model_path': m_path,
        'validation_pr_auc': best_pr,
        'validation_roc_auc': best_roc,
        'validation_f1': best_row['validation_f1'],
        'test_pr_auc': best_row['test_pr_auc'],
        'test_roc_auc': best_row['test_roc_auc'],
        'artifact_verified': exists and loadable,
        'reason': reason
    })

df_win = pd.DataFrame(winners)
print(df_win[['product_id', 'product_name', 'selected_model', 'validation_pr_auc', 'validation_roc_auc', 'artifact_verified']].to_string(index=False))

