"""
Master Banking Product Recommendation Engine.
Cogni NPN Project — Step 9A Execution
"""

import os
import json
import joblib
import pandas as pd
import numpy as np
import yaml

from .eligibility import check_product_eligibility, check_product_ownership


class BankingRecommendationEngine:
    def __init__(self, base_dir=r"d:\Cognizant-NPN\ML-Model"):
        self.base_dir = base_dir
        
        # Load Configs
        rec_config_path = os.path.join(base_dir, "ML/config/recommendation_config.yaml")
        ownership_config_path = os.path.join(base_dir, "ML/config/product_ownership_mapping.yaml")
        manifest_path = os.path.join(base_dir, "ML/config/feature_manifest.yaml")
        registry_path = os.path.join(base_dir, "ML/data/output/model_registry.csv")
        thresh_path = os.path.join(base_dir, "ML/data/output/threshold_results.csv")
        catalog_path = os.path.join(base_dir, "ML/data/input/banking_products_catalog.csv")
        encoder_path = os.path.join(base_dir, "ML/models/preprocessing/onehot_encoder.joblib")
        
        with open(rec_config_path, "r", encoding="utf-8") as f:
            self.rec_config = yaml.safe_load(f)
        with open(ownership_config_path, "r", encoding="utf-8") as f:
            self.ownership_config = yaml.safe_load(f)
        with open(manifest_path, "r", encoding="utf-8") as f:
            self.manifest = yaml.safe_load(f)
            
        self.df_registry = pd.read_csv(registry_path)
        self.df_thresh = pd.read_csv(thresh_path)
        self.df_catalog = pd.read_csv(catalog_path)
        self.ohe = joblib.load(encoder_path)
        
        self.trainable_products = self.rec_config['trainable_products']
        self.top_n = self.rec_config.get('top_n', 3)
        
        self.threshold_map = self.df_thresh.set_index('product_id')['selected_threshold'].to_dict()
        self.calib_method_map = self.df_thresh.set_index('product_id')['calibration_method'].to_dict()
        self.catalog_map = self.df_catalog.set_index('product_id').to_dict(orient='index')
        
        # Preload models and calibrators
        self.models = {}
        self.calibrators = {}
        self.feature_cols_map = {}
        
        for pid in self.trainable_products:
            reg_row = self.df_registry[self.df_registry['product_id'] == pid].iloc[0]
            mpath = os.path.join(self.base_dir, reg_row['model_path'])
            payload = joblib.load(mpath)
            
            self.models[pid] = payload['model']
            self.feature_cols_map[pid] = payload['metadata']['features_used']
            
            cmethod = self.calib_method_map[pid]
            if cmethod == 'sigmoid':
                cpath = os.path.join(self.base_dir, f"ML/models/calibration/{pid}_calibrator.joblib")
                calib_payload = joblib.load(cpath)
                self.calibrators[pid] = calib_payload['calibrator']
            else:
                self.calibrators[pid] = None

    def prepare_customer_features(self, df_cust_full, df_cust_km, df_eligibility_profile):
        """
        Prepares customer scoring feature matrix and merges raw eligibility profile.
        """
        km_cols = ['customer_id', 'segment', 'cluster_name']
        df_cust = df_cust_full.merge(df_cust_km[km_cols], on='customer_id', how='inner')
        
        # Retain standardized features for propensity scoring, but merge raw profile
        # values for every eligibility and ownership decision.
        raw_ownership_fields = [
            'has_savings_account', 'has_credit_card', 'has_personal_loan',
            'has_home_loan', 'has_fd', 'has_insurance', 'has_investment',
            'term_deposit_subscribed'
        ]
        profile_cols = [
            'customer_id', 'raw_age', 'raw_income', 'raw_credit_score',
            'raw_account_balance', *raw_ownership_fields
        ]
        profile = df_eligibility_profile[profile_cols].rename(
            columns={field: f'raw_{field}' for field in raw_ownership_fields}
        )
        df_cust = df_cust.merge(profile, on='customer_id', how='inner', validate='one_to_one')
        
        # Add neutral baseline campaign context values if not present
        campaign_defaults = {
            'campaign_days_since_start': 0.0,
            'campaign_month_sin': 0.0, 'campaign_month_cos': 1.0,
            'campaign_dow_sin': 0.0, 'campaign_dow_cos': 1.0,
            'offer_value': 0.0,
            'channel_App Push': 1.0, 'channel_Call': 0.0, 'channel_Email': 0.0, 'channel_SMS': 0.0, 'channel_WhatsApp': 0.0,
            'offer_type_Bonus Reward Points': 0.0, 'offer_type_Cashback': 0.0, 'offer_type_Fee Waiver': 0.0,
            'offer_type_Interest Rate Discount': 0.0, 'offer_type_No Offer': 1.0, 'offer_type_Processing Fee Waiver': 0.0,
            'campaign_segment_Digitally Engaged': 1.0, 'campaign_segment_High-Value Customers': 0.0,
            'campaign_segment_Investment-Oriented': 0.0, 'campaign_segment_Loan-Oriented': 0.0,
            'campaign_segment_Regular Banking Customers': 0.0, 'campaign_segment_Young Professionals': 0.0,
            'campaign_priority_High': 0.0, 'campaign_priority_Low': 0.0, 'campaign_priority_Medium': 1.0,
            'contact_time_Afternoon': 1.0, 'contact_time_Evening': 0.0, 'contact_time_Morning': 0.0, 'contact_time_Night': 0.0
        }
        for k, v in campaign_defaults.items():
            if k not in df_cust.columns:
                df_cust[k] = v
                
        cat_string_cols = ['city', 'occupation', 'cluster_name']
        encoded_array = self.ohe.transform(df_cust[cat_string_cols])
        encoded_feature_names = self.ohe.get_feature_names_out(cat_string_cols).tolist()
        encoded_df = pd.DataFrame(encoded_array, columns=encoded_feature_names, index=df_cust.index)

        num_cols = self.manifest['numerical_features']
        bin_cols = [c for c in self.manifest['categorical_features'] if c not in cat_string_cols]

        df_feat = pd.concat([df_cust[['customer_id', 'segment', 'cluster_name']], df_cust[num_cols], df_cust[bin_cols], encoded_df], axis=1)
        df_feat = df_feat.loc[:, ~df_feat.columns.duplicated()].copy()
        
        return df_cust, df_feat

    def score_all_customers(self, df_feat):
        """
        Generates calibrated propensity scores for all customers across P001-P010.
        """
        scores = {}
        eps = 1e-7
        
        for pid in self.trainable_products:
            model = self.models[pid]
            feature_cols = self.feature_cols_map[pid]
            
            X_score = df_feat.reindex(columns=feature_cols)
            raw_prob = model.predict_proba(X_score)[:, 1]
            
            calibrator = self.calibrators[pid]
            if calibrator is not None:
                clipped = np.clip(raw_prob, eps, 1 - eps)
                logit = np.log(clipped / (1 - clipped)).reshape(-1, 1)
                calib_prob = calibrator.predict_proba(logit)[:, 1]
            else:
                calib_prob = raw_prob
                
            scores[pid] = calib_prob
            
        return scores

    def generate_recommendations(self, df_cust, scores):
        """
        Applies raw business-unit eligibility, explicit ownership mapping, threshold filtering, and ranking.
        """
        recommendations_list = []
        json_recommendations = {}

        cust_recs_count = {0: 0, 1: 0, 2: 0, 3: 0}
        prod_rec_distribution = {pid: 0 for pid in self.trainable_products}
        candidate_audit = []

        for idx, r in df_cust.iterrows():
            cid = r['customer_id']
            c_age = r['raw_age']
            c_inc = r['raw_income']
            c_cs = r['raw_credit_score']
            c_bal = r['raw_account_balance']
            
            c_candidates = []
            
            for pid in self.trainable_products:
                p_prob = scores[pid][idx]
                p_th = self.threshold_map[pid]
                cat_info = self.catalog_map[pid]
                pname = cat_info['product_name']
                
                # 1. Eligibility Check (Raw Business Units)
                eligible, elig_reasons = check_product_eligibility(c_age, c_inc, c_cs, c_bal, cat_info)
                
                # 2. Ownership Check (Explicit Mapping)
                owned = check_product_ownership(r, pid, self.ownership_config)
                
                # 3. Threshold Check
                passes_th = p_prob >= p_th

                candidate_audit.append({
                    'customer_id': cid,
                    'product_id': pid,
                    'probability': float(p_prob),
                    'threshold': float(p_th),
                    'passes_threshold': bool(passes_th),
                    'eligible': bool(eligible),
                    'eligibility_reasons': ' | '.join(elig_reasons),
                    'already_owned': bool(owned),
                    'ownership_enforceable': bool(self.ownership_config[pid].get('ownership_enforceable', True)),
                    'catalog_mapped': bool(pid in self.catalog_map),
                })
                
                if eligible and (not owned) and passes_th:
                    c_candidates.append({
                        'product_id': pid,
                        'product_name': pname,
                        'calibrated_probability': round(float(p_prob), 4),
                        'threshold': p_th,
                        'model_used': self.df_registry[self.df_registry['product_id'] == pid]['selected_model'].iloc[0],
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
            top_candidates = c_candidates[:self.top_n]
            
            num_candidates = len(top_candidates)
            cust_recs_count[num_candidates] = cust_recs_count.get(num_candidates, 0) + 1
            
            c_json_list = []
            for rank_idx, cand in enumerate(top_candidates, 1):
                prod_rec_distribution[cand['product_id']] += 1
                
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

        df_flat_recs = pd.DataFrame(recommendations_list)
        
        df_candidate_audit = pd.DataFrame(candidate_audit)
        summary_metrics = {
            'total_customers_scored': len(df_cust),
            'customers_with_recommendations': sum([v for k, v in cust_recs_count.items() if k > 0]),
            'customers_without_recommendations': cust_recs_count[0],
            'recommendations_count_breakdown': cust_recs_count,
            'avg_recommendations_per_customer': round(sum([k * v for k, v in cust_recs_count.items()]) / len(df_cust), 2),
            'product_recommendation_distribution': prod_rec_distribution,
        }

        return df_flat_recs, json_recommendations, summary_metrics, df_candidate_audit
