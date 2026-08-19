import os
import joblib
import json
import pandas as pd
import numpy as np
import yaml

base_dir = r"d:\Cognizant-NPN\ML-Model"
registry_path = os.path.join(base_dir, "ML/data/output/model_registry.csv")
thresh_path = os.path.join(base_dir, "ML/data/output/threshold_results.csv")
cust_full_path = os.path.join(base_dir, "ML/data/input/customer_kmeans_full.csv")
cust_km_path = os.path.join(base_dir, "ML/data/input/customer_kmeans_output.csv")
catalog_path = os.path.join(base_dir, "ML/data/input/banking_products_catalog.csv")
manifest_path = os.path.join(base_dir, "ML/config/feature_manifest.yaml")
encoder_path = os.path.join(base_dir, "ML/models/preprocessing/onehot_encoder.joblib")

df_reg = pd.read_csv(registry_path)
df_thresh = pd.read_csv(thresh_path)
df_cust_full = pd.read_csv(cust_full_path)
df_cust_km = pd.read_csv(cust_km_path)
df_catalog = pd.read_csv(catalog_path)
with open(manifest_path, "r", encoding="utf-8") as f:
    manifest = yaml.safe_load(f)
ohe = joblib.load(encoder_path)

# Merge 50,000 customers
km_cols = ['customer_id', 'segment', 'cluster_name']
df_cust = df_cust_full.merge(df_cust_km[km_cols], on='customer_id', how='inner')
print(f"Scoring Population Size: {len(df_cust)} customers")

# Mean/std constants for unscaling
AGE_MEAN, AGE_STD = 37.22632, 11.357216
INC_MEAN, INC_STD = 62831.462, 36939.147
CS_MEAN, CS_STD = 575.83816, 91.53453

# Compute unscaled features for eligibility checking
df_cust['raw_age'] = df_cust['age'] * AGE_STD + AGE_MEAN
df_cust['raw_income'] = df_cust['monthly_income'] * INC_STD + INC_MEAN
df_cust['raw_credit_score'] = df_cust['credit_score'] * CS_STD + CS_MEAN

# Add baseline neutral campaign context features if not in customer dataset
campaign_context_defaults = {
    'campaign_days_since_start': 0.0,
    'campaign_month_sin': 0.0,
    'campaign_month_cos': 1.0,
    'campaign_dow_sin': 0.0,
    'campaign_dow_cos': 1.0,
    'offer_value': 0.0,
    'channel_App Push': 1.0,
    'channel_Call': 0.0,
    'channel_Email': 0.0,
    'channel_SMS': 0.0,
    'channel_WhatsApp': 0.0,
    'offer_type_Bonus Reward Points': 0.0,
    'offer_type_Cashback': 0.0,
    'offer_type_Fee Waiver': 0.0,
    'offer_type_Interest Rate Discount': 0.0,
    'offer_type_No Offer': 1.0,
    'offer_type_Processing Fee Waiver': 0.0,
    'campaign_segment_Digitally Engaged': 1.0,
    'campaign_segment_High-Value Customers': 0.0,
    'campaign_segment_Investment-Oriented': 0.0,
    'campaign_segment_Loan-Oriented': 0.0,
    'campaign_segment_Regular Banking Customers': 0.0,
    'campaign_segment_Young Professionals': 0.0,
    'campaign_priority_High': 0.0,
    'campaign_priority_Low': 0.0,
    'campaign_priority_Medium': 1.0,
    'contact_time_Afternoon': 1.0,
    'contact_time_Evening': 0.0,
    'contact_time_Morning': 0.0,
    'contact_time_Night': 0.0
}

for col_name, default_val in campaign_context_defaults.items():
    if col_name not in df_cust.columns:
        df_cust[col_name] = default_val

# Prepare feature matrices
cat_string_cols = ['city', 'occupation', 'cluster_name']
encoded_array = ohe.transform(df_cust[cat_string_cols])
encoded_feature_names = ohe.get_feature_names_out(cat_string_cols).tolist()
encoded_df = pd.DataFrame(encoded_array, columns=encoded_feature_names, index=df_cust.index)

num_cols = manifest['numerical_features']
bin_cols = [c for c in manifest['categorical_features'] if c not in cat_string_cols]

df_feat = pd.concat([df_cust[['customer_id', 'segment', 'cluster_name', 'raw_age', 'raw_income', 'raw_credit_score']], df_cust[num_cols], df_cust[bin_cols], encoded_df], axis=1)
df_feat = df_feat.loc[:, ~df_feat.columns.duplicated()].copy()

# Ownership check dictionary per customer
ownership_dict = {}
for idx, r in df_cust.iterrows():
    cid = r['customer_id']
    ownership_dict[cid] = {
        'P001': r['has_credit_card'] > 0,
        'P002': r['has_credit_card'] > 0,
        'P003': r['has_personal_loan'] > 0,
        'P004': r['has_home_loan'] > 0,
        'P005': (r['has_fd'] > 0) or (r['term_deposit_subscribed'] == 1),
        'P006': r['has_investment'] > 0,
        'P007': r['has_insurance'] > 0,
        'P008': False,
        'P009': False,
        'P010': False
    }

# Eligibility catalog map
catalog_map = df_catalog.set_index('product_id').to_dict(orient='index')

print("=== SCORING & RECOMMENDATION TESTING ===")

# Predict calibrated probabilities for P001-P010
trainable_products = [f"P00{i}" if i < 10 else f"P0{i}" for i in range(1, 11)]

scores = {}
threshold_map = df_thresh.set_index('product_id')['selected_threshold'].to_dict()
calib_method_map = df_thresh.set_index('product_id')['calibration_method'].to_dict()

eps = 1e-7

for pid in trainable_products:
    reg_row = df_reg[df_reg['product_id'] == pid].iloc[0]
    mname = reg_row['selected_model']
    mpath = os.path.join(base_dir, reg_row['model_path'])
    
    payload = joblib.load(mpath)
    model = payload['model']
    feature_cols = payload['metadata']['features_used']
    
    # Reorder X_score to match exact training feature names and order
    X_score = df_feat.reindex(columns=feature_cols)
    raw_prob = model.predict_proba(X_score)[:, 1]
    
    cmethod = calib_method_map[pid]
    if cmethod == 'sigmoid':
        cpath = os.path.join(base_dir, f"ML/models/calibration/{pid}_calibrator.joblib")
        calib_payload = joblib.load(cpath)
        calibrator = calib_payload['calibrator']
        
        clipped = np.clip(raw_prob, eps, 1 - eps)
        logit = np.log(clipped / (1 - clipped)).reshape(-1, 1)
        calib_prob = calibrator.predict_proba(logit)[:, 1]
    else:
        calib_prob = raw_prob
        
    scores[pid] = calib_prob

print("Scores generated for all 50,000 customers across P001-P010.")

# Build customer recommendation engine logic
recommendations_list = []
json_recommendations = {}

cust_recs_count = {0: 0, 1: 0, 2: 0, 3: 0}
prod_rec_distribution = {pid: 0 for pid in trainable_products}

below_threshold_violations = 0
already_owned_violations = 0
eligibility_violations = 0
untrainable_violations = 0

for idx, r in df_cust.iterrows():
    cid = r['customer_id']
    c_age = r['raw_age']
    c_inc = r['raw_income']
    c_cs = r['raw_credit_score']
    
    c_candidates = []
    
    for pid in trainable_products:
        p_prob = scores[pid][idx]
        p_th = threshold_map[pid]
        cat_info = catalog_map[pid]
        pname = cat_info['product_name']
        
        # 1. Eligibility Check
        eligible = True
        reasons = []
        
        if c_age < cat_info['min_age'] or c_age > cat_info['max_age']:
            eligible = False
            reasons.append("age_out_of_range")
        if c_inc < cat_info['min_income']:
            eligible = False
            reasons.append("income_below_minimum")
        if c_cs < cat_info['min_credit_score']:
            eligible = False
            reasons.append("credit_score_below_minimum")
            
        # 2. Ownership Check
        owned = ownership_dict[cid][pid]
        
        # 3. Threshold Check
        passes_th = p_prob >= p_th
        
        if eligible and (not owned) and passes_th:
            c_candidates.append({
                'product_id': pid,
                'product_name': pname,
                'calibrated_probability': round(float(p_prob), 4),
                'threshold': p_th,
                'model_used': df_reg[df_reg['product_id'] == pid]['selected_model'].iloc[0],
                'cluster_id': int(r['segment']),
                'eligibility_status': 'ELIGIBLE',
                'already_owned': False,
                'reason': {
                    'type': 'high_propensity',
                    'probability': round(float(p_prob), 4),
                    'threshold': p_th
                }
            })
            
    # Rank candidates by calibrated_probability descending
    c_candidates.sort(key=lambda x: x['calibrated_probability'], reverse=True)
    
    # Take TOP_N = 3
    top_candidates = c_candidates[:3]
    
    cust_recs_count[len(top_candidates)] = cust_recs_count.get(len(top_candidates), 0) + 1
    
    c_json_list = []
    for rank_idx, cand in enumerate(top_candidates, 1):
        prod_rec_distribution[cand['product_id']] += 1
        
        # Sanity checks
        if cand['calibrated_probability'] < cand['threshold']:
            below_threshold_violations += 1
        if cand['already_owned']:
            already_owned_violations += 1
        if cand['product_id'] not in trainable_products:
            untrainable_violations += 1
            
        flat_rec = {
            'customer_id': cid,
            'recommendation_rank': rank_idx,
            'product_id': cand['product_id'],
            'product_name': cand['product_name'],
            'calibrated_probability': cand['calibrated_probability'],
            'threshold': cand['threshold'],
            'model_used': cand['model_used'],
            'cluster_id': cand['cluster_id'],
            'eligibility_status': cand['eligibility_status'],
            'already_owned': cand['already_owned'],
            'recommendation_reason': json.dumps(cand['reason'])
        }
        recommendations_list.append(flat_rec)
        
        c_json_list.append({
            'rank': rank_idx,
            'product_id': cand['product_id'],
            'product_name': cand['product_name'],
            'propensity': cand['calibrated_probability'],
            'threshold': cand['threshold'],
            'model': cand['model_used']
        })
        
    json_recommendations[cid] = {
        'customer_id': cid,
        'segment': int(r['segment']),
        'recommendations': c_json_list
    }

print("\n--- RECOMMENDATION ENGINE SUMMARY ---")
print(f"Total customers scored: {len(df_cust):,}")
print(f"Customers with >=1 recommendation: {sum([v for k, v in cust_recs_count.items() if k > 0]):,}")
print(f"Customers with 0 recommendations: {cust_recs_count[0]:,}")
print(f"Rec Breakdown -> 3 recs: {cust_recs_count[3]:,}, 2 recs: {cust_recs_count[2]:,}, 1 rec: {cust_recs_count[1]:,}, 0 recs: {cust_recs_count[0]:,}")

avg_recs = sum([k * v for k, v in cust_recs_count.items()]) / len(df_cust)
print(f"Average recommendations per customer: {avg_recs:.2f}")

print("\nProduct Recommendation Counts:")
for pid, cnt in prod_rec_distribution.items():
    print(f"  {pid} ({catalog_map[pid]['product_name']}): {cnt:,}")

print("\nSanity Check Violations:")
print(f"  Below threshold recommendations: {below_threshold_violations}")
print(f"  Already-owned recommendations: {already_owned_violations}")
print(f"  Eligibility violations: {eligibility_violations}")
print(f"  P011-P016 recommendations: {untrainable_violations}")

