import pytest
from app.config import settings
from app.models.model_factory import get_ml_model
from app.models.local_ml_model import LocalMLModel
from app.adapters.ml_adapter import MLAdapter
from app.schemas.ml_contract import MLInputContract
from app.schemas.integration_contract import ProductIDEnum, ModelUsedEnum

def test_real_ml_model_loading():
    # Verify that LocalMLModel initializes and parses customer_recommendations.json
    model = LocalMLModel()
    assert hasattr(model, "_recommendations_data")
    assert len(model._recommendations_data) > 0

def test_known_customer_c1015_recommendation():
    # Customer C1015 has 1 recommendation: P007 (Family Life Insurance), LightGBM model, rank 1
    model = LocalMLModel()
    recs = model.predict({"customer_id": "C1015"})
    assert len(recs) == 1
    rec = recs[0]
    assert rec["product_id"] == "P007"
    assert rec["rank"] == 1
    assert rec["model_used"] == "LightGBM"
    assert rec["propensity_score"] == 0.41
    assert rec["threshold"] == 0.12
    assert rec["cluster_id"] == 2

def test_known_customer_c1078_top3_recommendations():
    # Customer C1078 has 3 recommendations: P003 (rank 1), P005 (rank 2), P010 (rank 3)
    model = LocalMLModel()
    recs = model.predict({"customer_id": "C1078"})
    assert len(recs) == 3
    assert recs[0]["rank"] == 1
    assert recs[0]["product_id"] == "P003"
    assert recs[1]["rank"] == 2
    assert recs[1]["product_id"] == "P005"
    assert recs[2]["rank"] == 3
    assert recs[2]["product_id"] == "P010"

def test_empty_recommendation_customer():
    # Customer C1000 has 0 recommendations
    model = LocalMLModel()
    recs = model.predict({"customer_id": "C1000"})
    assert recs == []

def test_adapter_mapping_with_real_ml_model():
    model = LocalMLModel()
    adapter = MLAdapter(model)
    inp = MLInputContract(customer_id="C1015", features={"customer_id": "C1015"})
    items = adapter.predict_contract_items(inp)
    
    assert len(items) == 1
    item = items[0]
    assert item.product_id == ProductIDEnum.FAMILY_LIFE_INSURANCE
    assert item.model_used == ModelUsedEnum.LIGHTGBM
    assert item.rank == 1
    assert item.propensity_score == 0.41
    assert item.threshold == 0.12
    assert item.passed_threshold is True
    assert item.eligible is True
    assert item.age_segment_available is False  # P007 is False

def test_real_ml_integration_endpoint_c1015(client):
    settings.ML_MODEL_SOURCE = "local"
    response = client.get("/api/integration/customers/C1015")
    assert response.status_code == 200
    data = response.json()
    
    assert data["customer_id"] == "C1015"
    assert data["customer_profile_segment"]["cluster_id"] == 2
    assert data["customer_profile_segment"]["profile_name"] == "High Recency"
    assert len(data["recommendations"]) == 1
    
    rec = data["recommendations"][0]
    assert rec["product_id"] == "family_life_insurance"
    assert rec["model_used"] == "lightgbm"
    assert rec["rank"] == 1
    assert rec["propensity_score"] == 0.41
    assert rec["threshold"] == 0.12

def test_real_ml_integration_endpoint_c1078(client):
    settings.ML_MODEL_SOURCE = "local"
    response = client.get("/api/integration/customers/C1078")
    assert response.status_code == 200
    data = response.json()
    
    assert data["customer_id"] == "C1078"
    assert len(data["recommendations"]) == 3
    assert data["recommendations"][0]["product_id"] == "quick_personal_loan"
    assert data["recommendations"][1]["product_id"] == "secure_fixed_deposit"
    assert data["recommendations"][2]["product_id"] == "two_wheeler_auto_loan"

def test_real_ml_integration_endpoint_no_recs(client):
    settings.ML_MODEL_SOURCE = "local"
    response = client.get("/api/integration/customers/C1000")
    assert response.status_code == 200
    data = response.json()
    
    assert data["customer_id"] == "C1000"
    assert data["recommendations"] == []
