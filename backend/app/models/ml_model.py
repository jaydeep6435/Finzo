from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BaseMLModel(ABC):
    """
    Interface for future Machine Learning models (e.g. XGBoost, CatBoost, Random Forest).
    The backend architecture remains decoupled from the specific algorithm chosen by the ML team.
    """
    
    @abstractmethod
    def predict(self, customer_features: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Exposes prediction method for propensity scores.
        Should return a list of recommendations, each with product, probability, and rank.
        """
        pass

    @abstractmethod
    def explain(self, customer_features: Dict[str, Any], product: str) -> Dict[str, Any]:
        """
        Exposes model explanation method (e.g., SHAP value explanation).
        Should return a dictionary containing key factors contributing to the recommendation.
        """
        pass
