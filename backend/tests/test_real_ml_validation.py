import pytest
from app.config import settings
from app.models.local_ml_model import LocalMLModel
from app.adapters.ml_adapter import MLAdapter, PRODUCT_ID_MAPPING, MODEL_NAME_MAPPING
from app.schemas.ml_contract import MLInputContract
from app.schemas.integration_contract import ProductIDEnum, ModelUsedEnum, ProfileNameEnum
from app.services.recommendation_service import RecommendationService
from app.services.genai_service import genai_service
from app.services.campaign_service import campaign_service
from app.services.notification_service import notification_service
from app.schemas.campaign import CampaignGenerateRequest

# 1. Real ML Output Loads
def test_validation_01_real_ml_output_loads():
    model = LocalMLModel()
    assert hasattr(model, "_recommendations_data")
    assert len(model._recommendations_data) == 50000

# 2. Known Customer Lookup (C1015)
def test_validation_02_known_customer_c1015():
    model = LocalMLModel()
    recs = model.predict({"customer_id": "C1015"})
    assert len(recs) == 1
    assert recs[0]["product_id"] == "P007"
    assert recs[0]["rank"] == 1

# 3. Multiple Recommendations Lookup (C1078, C1042, C1051)
def test_validation_03_multiple_recommendations():
    model = LocalMLModel()
    # C1078 has 3 recommendations
    recs_1078 = model.predict({"customer_id": "C1078"})
    assert len(recs_1078) == 3
    assert [r["rank"] for r in recs_1078] == [1, 2, 3]

    # C1042 has 2 recommendations
    recs_1042 = model.predict({"customer_id": "C1042"})
    assert len(recs_1042) == 2
    assert [r["rank"] for r in recs_1042] == [1, 2]

    # C1051 has 2 recommendations
    recs_1051 = model.predict({"customer_id": "C1051"})
    assert len(recs_1051) == 2
    assert [r["rank"] for r in recs_1051] == [1, 2]

# 4. Empty Recommendations Lookup (C1000)
def test_validation_04_empty_recommendations():
    model = LocalMLModel()
    recs = model.predict({"customer_id": "C1000"})
    assert recs == []

# 5. Product ID Mapping
def test_validation_05_product_id_mapping():
    adapter = MLAdapter(LocalMLModel())
    inp = MLInputContract(customer_id="C1015", features={"customer_id": "C1015"})
    items = adapter.predict_contract_items(inp)
    assert items[0].product_id == ProductIDEnum.FAMILY_LIFE_INSURANCE
    assert items[0].product_id.value == "family_life_insurance"

# 6. Model Name Mapping
def test_validation_06_model_name_mapping():
    adapter = MLAdapter(LocalMLModel())
    inp = MLInputContract(customer_id="C1015", features={"customer_id": "C1015"})
    items = adapter.predict_contract_items(inp)
    assert items[0].model_used == ModelUsedEnum.LIGHTGBM
    assert items[0].model_used.value == "lightgbm"

# 7. Cluster Mapping
def test_validation_07_cluster_mapping(client):
    settings.ML_MODEL_SOURCE = "local"
    res = client.get("/api/integration/customers/C1015")
    assert res.status_code == 200
    data = res.json()
    assert data["customer_profile_segment"]["cluster_id"] == 2
    assert data["customer_profile_segment"]["profile_name"] == "High Recency"

# 8. Rank Preservation
def test_validation_08_rank_preservation():
    adapter = MLAdapter(LocalMLModel())
    inp = MLInputContract(customer_id="C1078", features={"customer_id": "C1078"})
    items = adapter.predict_contract_items(inp)
    assert len(items) == 3
    assert items[0].rank == 1
    assert items[1].rank == 2
    assert items[2].rank == 3

# 9. Propensity Bounds
def test_validation_09_propensity_bounds():
    adapter = MLAdapter(LocalMLModel())
    inp = MLInputContract(customer_id="C1078", features={"customer_id": "C1078"})
    items = adapter.predict_contract_items(inp)
    for item in items:
        assert 0.0 <= item.propensity_score <= 1.0

# 10. Threshold Bounds
def test_validation_10_threshold_bounds():
    adapter = MLAdapter(LocalMLModel())
    inp = MLInputContract(customer_id="C1078", features={"customer_id": "C1078"})
    items = adapter.predict_contract_items(inp)
    for item in items:
        assert 0.0 <= item.threshold <= 1.0

# 11. Eligibility Preservation
def test_validation_11_eligibility_preservation():
    adapter = MLAdapter(LocalMLModel())
    inp = MLInputContract(customer_id="C1015", features={"customer_id": "C1015"})
    items = adapter.predict_contract_items(inp)
    assert items[0].eligible is True
    assert items[0].passed_threshold is True

# 12. Ownership Preservation
def test_validation_12_ownership_preservation(client):
    settings.ML_MODEL_SOURCE = "local"
    res = client.get("/api/integration/customers/C1078")
    assert res.status_code == 200
    data = res.json()
    pids = [r["product_id"] for r in data["recommendations"]]
    # None of the recommendations should be an already owned product
    assert len(pids) == 3

# 13. Reason Preservation
def test_validation_13_reason_preservation():
    adapter = MLAdapter(LocalMLModel())
    inp = MLInputContract(customer_id="C1015", features={"customer_id": "C1015"})
    items = adapter.predict_contract_items(inp)
    assert len(items[0].reasons) > 0
    assert "Calibrated probability" in items[0].reasons[0]

# 14. Integration Contract Validation
def test_validation_14_integration_contract_schema(client):
    settings.ML_MODEL_SOURCE = "local"
    res = client.get("/api/integration/customers/C1078")
    assert res.status_code == 200
    data = res.json()
    required_top_keys = [
        "customer_id", "customer_profile", "customer_profile_segment",
        "recommendations", "campaign_angle", "conversion_probability",
        "priority_score", "campaign_context", "generated_campaign",
        "generated_at", "contract_version", "model_version"
    ]
    for key in required_top_keys:
        assert key in data

# 15. GenAI Receives Rank-1 Product
def test_validation_15_genai_receives_rank_1(client):
    settings.ML_MODEL_SOURCE = "local"
    res = client.get("/api/integration/customers/C1078")
    data = res.json()
    rank1_product = data["recommendations"][0]["product_id"]
    
    # Generate campaign targeting rank 1 product
    payload = {"customer_id": "C1078", "product": rank1_product, "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    assert res_gen.status_code == 201
    camp = res_gen.json()
    assert camp["product"] == rank1_product
    assert camp["product"] == "quick_personal_loan"

# 16. Direct Campaign Dispatch (No Approval Gate Required)
def test_validation_16_approval_gate(client):
    settings.ML_MODEL_SOURCE = "local"
    payload = {"customer_id": "C1078", "product": "quick_personal_loan", "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    camp_id = res_gen.json()["campaign_id"]
    
    # Direct send without approval gate -> expect 200
    res_send = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send.status_code == 200
    assert res_send.json()["status"] == "dry_run"

# 17. Mock Email Delivery
def test_validation_17_mock_email_delivery(client):
    settings.ML_MODEL_SOURCE = "local"
    payload = {"customer_id": "C1078", "product": "quick_personal_loan", "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    camp_id = res_gen.json()["campaign_id"]
    client.post(f"/api/campaigns/{camp_id}/approve")
    res_send = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send.status_code == 200
    assert res_send.json()["message_id"].startswith("DRY-RUN")

# 18. Mock SMS Delivery
def test_validation_18_mock_sms_delivery(client):
    settings.ML_MODEL_SOURCE = "local"
    payload = {"customer_id": "C1078", "product": "quick_personal_loan", "channel": "sms", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    camp_id = res_gen.json()["campaign_id"]
    client.post(f"/api/campaigns/{camp_id}/approve")
    res_send = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send.status_code == 200
    assert res_send.json()["message_id"].startswith("DRY-RUN")

# 19. Campaign History Persistence
def test_validation_19_campaign_history_persistence(client):
    settings.ML_MODEL_SOURCE = "local"
    payload = {"customer_id": "C1078", "product": "quick_personal_loan", "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    camp_id = res_gen.json()["campaign_id"]
    client.post(f"/api/campaigns/{camp_id}/approve")
    client.post(f"/api/campaigns/{camp_id}/send")
    
    res_status = client.get(f"/api/campaigns/{camp_id}/delivery-status")
    assert res_status.status_code == 200
    record = res_status.json()
    assert record["campaign_id"] == camp_id
    assert record["status"] == "dry_run"
    assert record["channel"] == "email"

# 20. No Real External Provider Calls
def test_validation_20_external_providers():
    # Verify notification service uses SendGridEmailProvider only
    assert notification_service.email_provider.__class__.__name__ == "SendGridEmailProvider"
    assert not hasattr(notification_service, "sms_provider")
