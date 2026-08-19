from app.config import settings
from app.models.ml_model import BaseMLModel
from app.models.mock_ml_model import MockMLModel
from app.models.local_ml_model import LocalMLModel

def get_ml_model() -> BaseMLModel:
    """
    Model Factory/Provider that returns the configured ML Model.
    If the configuration source is unsupported, it raises a clear ValueError configuration error.
    """
    source = settings.ML_MODEL_SOURCE.lower()
    
    if source in ["local", "real", "local_ml"]:
        return LocalMLModel()
    elif source == "mock":
        return MockMLModel()
    else:
        raise ValueError(
            f"Configuration Error: Unsupported ML_MODEL_SOURCE value '{settings.ML_MODEL_SOURCE}'. "
            f"Supported values are 'local', 'real', and 'mock'."
        )
