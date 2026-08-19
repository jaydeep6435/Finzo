from typing import Dict, Any, List
from app.models.ml_model import BaseMLModel

class MockMLModel(BaseMLModel):
    """
    Mock ML Model implementation generating predictions and explanations conforming 
    to the final shared Integration Contract.
    """
    
    def predict(self, customer_features: Dict[str, Any]) -> List[Dict[str, Any]]:
        # Get existing products owned by the customer
        existing_products = customer_features.get("existing_products", [])
        tenure = customer_features.get("tenure", 12)
        digital_engagement = customer_features.get("digital_engagement", 50.0)

        # Build raw recommendations base list conforming to exact product IDs and rules
        all_recs = [
            {
                "product_id": "premium_rewards_credit_card",
                "model_used": "xgboost",
                "propensity_score": 0.91 if digital_engagement > 70 else 0.45,
                "threshold": 0.72,
                "eligible": True,
                "age_segment_available": True,
                "reasons": ["high digital transaction frequency", "stable banking behaviour"]
            },
            {
                "product_id": "everyday_credit_card",
                "model_used": "xgboost",
                "propensity_score": 0.85 if digital_engagement > 50 else 0.35,
                "threshold": 0.65,
                "eligible": True,
                "age_segment_available": True,
                "reasons": ["consistent monthly retail transaction activity"]
            },
            {
                "product_id": "growth_mutual_fund_plan",
                "model_used": "random_forest",
                "propensity_score": 0.78 if tenure > 18 else 0.30,
                "threshold": 0.60,
                "eligible": True,
                "age_segment_available": False,  # False as per contract spec
                "reasons": ["moderate-to-high risk appetite indicators", "long-term investment preference"]
            },
            {
                "product_id": "secure_fixed_deposit",
                "model_used": "lightgbm",
                "propensity_score": 0.74 if tenure > 36 else 0.40,
                "threshold": 0.50,
                "eligible": True,
                "age_segment_available": False,  # False as per contract spec
                "reasons": ["conservative risk profile", "capital preservation focus"]
            },
            {
                "product_id": "quick_personal_loan",
                "model_used": "xgboost",
                "propensity_score": 0.61 if digital_engagement > 40 else 0.20,
                "threshold": 0.55,
                "eligible": True,
                "age_segment_available": True,
                "reasons": ["stable tenure with active accounts"]
            },
            {
                "product_id": "premium_savings_account",
                "model_used": "lightgbm",
                "propensity_score": 0.80 if digital_engagement > 60 else 0.30,
                "threshold": 0.70,
                "eligible": True,
                "age_segment_available": False,  # False as per contract spec
                "reasons": ["potential high balance segment profile"]
            },
            {
                "product_id": "digital_first_savings_account",
                "model_used": "lightgbm",
                "propensity_score": 0.88 if digital_engagement > 80 else 0.50,
                "threshold": 0.40,
                "eligible": True,
                "age_segment_available": False,  # False as per contract spec
                "reasons": ["younger age category or mobile usage priority"]
            }
        ]

        # Filter out existing products and set propensity passed threshold
        filtered_recs = []
        for rec in all_recs:
            pid = rec["product_id"]
            
            # Exclusion rule: do not recommend already owned products
            if pid in existing_products:
                continue

            # Calculate passed threshold
            rec["passed_threshold"] = rec["propensity_score"] >= rec["threshold"]
            filtered_recs.append(rec)

        # Sort by propensity score descending and assign ranks
        filtered_recs.sort(key=lambda x: x["propensity_score"], reverse=True)
        for idx, rec in enumerate(filtered_recs):
            rec["rank"] = idx + 1

        return filtered_recs

    def explain(self, customer_features: Dict[str, Any], product: str) -> Dict[str, Any]:
        factors_map = {
            "premium_rewards_credit_card": [
                "high digital transaction frequency",
                "stable banking behaviour"
            ],
            "everyday_credit_card": [
                "consistent monthly retail transaction activity"
            ],
            "growth_mutual_fund_plan": [
                "moderate-to-high risk appetite indicators",
                "long-term investment preference"
            ],
            "secure_fixed_deposit": [
                "conservative risk profile",
                "capital preservation focus"
            ],
            "quick_personal_loan": [
                "stable tenure with active accounts"
            ],
            "premium_savings_account": [
                "potential high balance segment profile"
            ],
            "digital_first_savings_account": [
                "younger age category or mobile usage priority"
            ]
        }
        
        factors = factors_map.get(product, [
            "consistent banking interaction pattern",
            "aligned demographic segment profile"
        ])
        
        score = 0.85
        if "premium" in product:
            score = 0.91
        elif "digital" in product:
            score = 0.88
            
        return {
            "product": product,
            "score": score,
            "key_factors": factors
        }
