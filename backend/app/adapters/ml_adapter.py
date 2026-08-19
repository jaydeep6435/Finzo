import logging
from typing import List, Dict, Any
from app.config import settings
from app.models.ml_model import BaseMLModel
from app.schemas.ml_contract import MLInputContract
from app.schemas.integration_contract import RecommendationItem, ExplanationContract

logger = logging.getLogger("ml_adapter")

PRODUCT_ID_MAPPING = {
    "P001": "everyday_credit_card",
    "P002": "premium_rewards_credit_card",
    "P003": "quick_personal_loan",
    "P004": "dream_home_loan",
    "P005": "secure_fixed_deposit",
    "P006": "growth_mutual_fund_plan",
    "P007": "family_life_insurance",
    "P008": "premium_savings_account",
    "P009": "digital_first_savings_account",
    "P010": "two_wheeler_auto_loan",
}

MODEL_NAME_MAPPING = {
    "xgboost": "xgboost",
    "XGBoost": "xgboost",
    "lightgbm": "lightgbm",
    "LightGBM": "lightgbm",
    "random forest": "random_forest",
    "Random Forest": "random_forest",
    "random_forest": "random_forest",
}

class MLAdapter:
    """
    Adapter layer between the Backend Services and the Machine Learning models.
    Validates model outputs against the canonical integration contract schemas.
    """
    def __init__(self, model: BaseMLModel):
        self.model = model

    def _log_features_structure(self, customer_id: str, features: Dict[str, Any]):
        """
        Development-only debugging helper.
        Logs the feature keys and data types without exposing sensitive PII or financial values.
        """
        if settings.APP_ENV.lower() == "development":
            feature_types = {k: str(type(v).__name__) for k, v in features.items()}
            logger.info(
                f"[ML DEBUG] Features snapshot structure for Customer '{customer_id}': {feature_types}"
            )
            # Print to stdout/console for local development visibility
            print(
                f"\n[ML DEBUG] Features snapshot structure for Customer '{customer_id}': {feature_types}\n"
            )

    def predict_contract_items(self, input_data: MLInputContract) -> List[RecommendationItem]:
        # 1. Log feature structures safely
        self._log_features_structure(input_data.customer_id, input_data.features)

        # 2. Query raw predictions from the underlying model
        raw_predictions = self.model.predict(input_data.features)

        # 3. Validate and clean predictions list
        cleaned_predictions: List[Dict[str, Any]] = []
        for pred in raw_predictions:
            # Check required keys
            required_keys = ["product_id", "model_used", "propensity_score", "threshold", "passed_threshold", "eligible", "age_segment_available", "reasons", "rank"]
            for key in required_keys:
                if key not in pred or pred[key] is None:
                    raise ValueError(f"Model prediction missing required key: '{key}'")
            
            pid_raw = pred["product_id"]
            pid = PRODUCT_ID_MAPPING.get(pid_raw, pid_raw)

            model_raw = pred["model_used"]
            model = MODEL_NAME_MAPPING.get(model_raw, model_raw.lower().replace(" ", "_"))

            prob = pred["propensity_score"]
            thresh = pred["threshold"]
            passed = pred["passed_threshold"]
            eligible = pred["eligible"]

            no_age_seg_products = [
                "P005", "P006", "P007", "P008", "P009",
                "secure_fixed_deposit", "growth_mutual_fund_plan", "family_life_insurance",
                "premium_savings_account", "digital_first_savings_account"
            ]
            age_avail = pid_raw not in no_age_seg_products and pid not in no_age_seg_products

            reasons = pred["reasons"]
            rank = pred["rank"]

            # Validate probability
            if not isinstance(prob, (int, float)) or not (0.0 <= float(prob) <= 1.0):
                raise ValueError(f"Model propensity_score must be a float in range [0, 1], got '{prob}'")
            
            # Validate threshold
            if not isinstance(thresh, (int, float)) or not (0.0 <= float(thresh) <= 1.0):
                raise ValueError(f"Model threshold must be a float in range [0, 1], got '{thresh}'")

            # Validate rank
            if not isinstance(rank, int) or rank < 1:
                raise ValueError(f"Model prediction rank must be a positive integer >= 1, got '{rank}'")

            # Validate passed_threshold is boolean
            if not isinstance(passed, bool):
                raise ValueError(f"Model passed_threshold must be a boolean, got '{passed}'")

            cleaned_predictions.append({
                "product_id": pid,
                "model_used": model,
                "propensity_score": float(prob),
                "threshold": float(thresh),
                "passed_threshold": passed,
                "eligible": eligible,
                "age_segment_available": age_avail,
                "reasons": reasons,
                "rank": rank
            })

        # 4. Enforce strict ML/product-analytics pipeline ranking ownership
        ranks = [p["rank"] for p in cleaned_predictions]
        if sorted(ranks) != list(range(1, len(cleaned_predictions) + 1)):
            raise ValueError(f"Model prediction ranks must be unique sequential integers starting from 1, got {ranks}")

        # Sort by the supplied rank (ascending) for presentation consistency
        cleaned_predictions.sort(key=lambda x: x["rank"])

        # 5. Convert to strongly-typed Pydantic model objects (will throw validation errors on schema failures)
        recommendations = [
            RecommendationItem(
                product_id=pred["product_id"],
                model_used=pred["model_used"],
                propensity_score=pred["propensity_score"],
                threshold=pred["threshold"],
                passed_threshold=pred["passed_threshold"],
                eligible=pred["eligible"],
                age_segment_available=pred["age_segment_available"],
                reasons=pred["reasons"],
                rank=pred["rank"]
            )
            for pred in cleaned_predictions
        ]

        return recommendations

    def explain_contract(self, input_data: MLInputContract, product_id: str) -> ExplanationContract:
        # Log feature structure
        self._log_features_structure(input_data.customer_id, input_data.features)

        if not product_id or not product_id.strip():
            raise ValueError("Explainability target product ID must be a non-empty string")

        raw_explanation = self.model.explain(input_data.features, product_id)

        # Validate explanation keys
        if "product" not in raw_explanation or "score" not in raw_explanation or "key_factors" not in raw_explanation:
            raise ValueError("Model explanation missing required fields: 'product', 'score', or 'key_factors'")

        prod = raw_explanation["product"]
        score = raw_explanation["score"]
        key_factors = raw_explanation["key_factors"]

        if not isinstance(score, (int, float)) or not (0.0 <= float(score) <= 1.0):
            raise ValueError(f"Model explanation score must be a float between 0 and 1, got '{score}'")

        if not isinstance(key_factors, list) or not all(isinstance(k, str) for k in key_factors):
            raise ValueError("Model explanation key_factors must be a list of strings")

        return ExplanationContract(
            product=prod,
            score=float(score),
            key_factors=key_factors
        )

    # Maintain legacy support methods:
    def predict(self, input_data: MLInputContract) -> Any:
        # Wrap return to support older schemas if needed
        from app.schemas.ml_contract import MLOutputContract, RecommendationPrediction
        recs = self.predict_contract_items(input_data)
        legacy_recs = [
            RecommendationPrediction(
                product=r.product_id.value,
                probability=r.propensity_score,
                rank=r.rank
            )
            for r in recs
        ]
        return MLOutputContract(
            customer_id=input_data.customer_id,
            recommendations=legacy_recs,
            model_version=settings.ML_MODEL_VERSION
        )

    def explain(self, input_data: MLInputContract, product: str) -> Any:
        from app.schemas.ml_contract import ExplanationContract as LegacyExplanationContract
        exp = self.explain_contract(input_data, product)
        return LegacyExplanationContract(
            product=exp.product,
            score=exp.score,
            key_factors=exp.key_factors
        )
