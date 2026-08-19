import pytest
from pydantic import ValidationError
from app.config import settings
from app.models.model_factory import get_ml_model
from app.models.mock_ml_model import MockMLModel
from app.adapters.ml_adapter import MLAdapter
from app.schemas.ml_contract import MLInputContract

def test_model_factory_mock():
    # Verify that get_ml_model returns MockMLModel when configured as mock
    settings.ML_MODEL_SOURCE = "mock"
    model = get_ml_model()
    assert isinstance(model, MockMLModel)

def test_model_factory_unsupported():
    # Verify that get_ml_model raises a ValueError configuration error on unsupported sources
    settings.ML_MODEL_SOURCE = "unsupported"
    with pytest.raises(ValueError) as excinfo:
        get_ml_model()
    assert "Unsupported ML_MODEL_SOURCE" in str(excinfo.value)
    
    # Restore configuration
    settings.ML_MODEL_SOURCE = "mock"

def test_adapter_validation_success():
    class ValidModel(MockMLModel):
        def predict(self, features):
            return [{
                "product_id": "everyday_credit_card",
                "model_used": "xgboost",
                "propensity_score": 0.85,
                "threshold": 0.65,
                "passed_threshold": True,
                "eligible": True,
                "age_segment_available": True,
                "reasons": ["high digital activity"],
                "rank": 1
            }]
            
    adapter = MLAdapter(ValidModel())
    inp = MLInputContract(customer_id="C123", features={"age": 30})
    res = adapter.predict(inp)
    assert res.customer_id == "C123"
    assert len(res.recommendations) == 1
    assert res.recommendations[0].product == "everyday_credit_card"
    assert res.recommendations[0].probability == 0.85
    assert res.recommendations[0].rank == 1

def test_adapter_validation_invalid_probability():
    class BadModel(MockMLModel):
        def predict(self, features):
            return [{
                "product_id": "everyday_credit_card",
                "model_used": "xgboost",
                "propensity_score": 1.5,  # Invalid probability (>1)
                "threshold": 0.65,
                "passed_threshold": True,
                "eligible": True,
                "age_segment_available": True,
                "reasons": ["high digital activity"],
                "rank": 1
            }]
            
    adapter = MLAdapter(BadModel())
    inp = MLInputContract(customer_id="C123", features={"age": 30})
    with pytest.raises(ValueError) as excinfo:
        adapter.predict_contract_items(inp)
    assert "propensity_score" in str(excinfo.value)

def test_adapter_validation_invalid_rank():
    class BadModel(MockMLModel):
        def predict(self, features):
            return [{
                "product_id": "everyday_credit_card",
                "model_used": "xgboost",
                "propensity_score": 0.85,
                "threshold": 0.65,
                "passed_threshold": True,
                "eligible": True,
                "age_segment_available": True,
                "reasons": ["high digital activity"],
                "rank": 0  # Invalid rank (<1)
            }]
            
    adapter = MLAdapter(BadModel())
    inp = MLInputContract(customer_id="C123", features={"age": 30})
    with pytest.raises(ValueError) as excinfo:
        adapter.predict_contract_items(inp)
    assert "rank" in str(excinfo.value)

def test_adapter_validation_empty_product():
    class BadModel(MockMLModel):
        def predict(self, features):
            return [{
                "product_id": "",  # Invalid product_id
                "model_used": "xgboost",
                "propensity_score": 0.85,
                "threshold": 0.65,
                "passed_threshold": True,
                "eligible": True,
                "age_segment_available": True,
                "reasons": ["high digital activity"],
                "rank": 1
            }]
            
    adapter = MLAdapter(BadModel())
    inp = MLInputContract(customer_id="C123", features={"age": 30})
    with pytest.raises(ValidationError):  # ValidationError thrown by Pydantic Enum mapping
        adapter.predict_contract_items(inp)

def test_adapter_sorting_logic():
    class UnorderedRanksModel(MockMLModel):
        def predict(self, features):
            return [
                {
                    "product_id": "growth_mutual_fund_plan",
                    "model_used": "random_forest",
                    "propensity_score": 0.65,
                    "threshold": 0.60,
                    "passed_threshold": True,
                    "eligible": True,
                    "age_segment_available": False,
                    "reasons": ["investment plan"],
                    "rank": 3
                },
                {
                    "product_id": "everyday_credit_card",
                    "model_used": "xgboost",
                    "propensity_score": 0.95,
                    "threshold": 0.65,
                    "passed_threshold": True,
                    "eligible": True,
                    "age_segment_available": True,
                    "reasons": ["high spending"],
                    "rank": 1
                },
                {
                    "product_id": "secure_fixed_deposit",
                    "model_used": "lightgbm",
                    "propensity_score": 0.75,
                    "threshold": 0.50,
                    "passed_threshold": True,
                    "eligible": True,
                    "age_segment_available": False,
                    "reasons": ["savings preference"],
                    "rank": 2
                }
            ]
            
    adapter = MLAdapter(UnorderedRanksModel())
    inp = MLInputContract(customer_id="C123", features={"age": 30})
    res = adapter.predict(inp)
    
    assert len(res.recommendations) == 3
    assert res.recommendations[0].product == "everyday_credit_card"
    assert res.recommendations[0].rank == 1
    assert res.recommendations[1].product == "secure_fixed_deposit"
    assert res.recommendations[1].rank == 2
    assert res.recommendations[2].product == "growth_mutual_fund_plan"
    assert res.recommendations[2].rank == 3

def test_recommendation_endpoint_version(client):
    settings.ML_MODEL_VERSION = "custom-test-v2"
    response = client.get("/api/customers/C1024/recommendations")
    assert response.status_code == 200
    data = response.json()
    assert data["model_version"] == "custom-test-v2"
    
    # Reset version
    settings.ML_MODEL_VERSION = "mock-v1"
