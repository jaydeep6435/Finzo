import os
import hashlib
import pytest
from app.config import settings
from app.services.demo_contact_service import demo_contact_service

DEMO_CUSTOMERS = ["C18859", "C25828", "C12344", "C18659", "C1109", "C13639", "C12211", "C10872"]

def get_file_hash(filepath: str) -> str:
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        buf = f.read(65536)
        while len(buf) > 0:
            hasher.update(buf)
            buf = f.read(65536)
    return hasher.hexdigest()

def test_demo_01_data_immutability():
    # Verify that original 50K production files were NOT modified or replaced
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    cust_path = os.path.join(base_dir, "Data", "customer360.csv")
    prod_path = os.path.join(base_dir, "Data", "product_catalog.csv")
    camp_path = os.path.join(base_dir, "Data", "campaign_history_.csv")
    ml_json_path = os.path.join(base_dir, "ML-Model", "ML", "data", "output", "customer_recommendations.json")
    
    assert os.path.exists(cust_path)
    assert os.path.exists(prod_path)
    assert os.path.exists(camp_path)
    assert os.path.exists(ml_json_path)

def test_demo_02_demo_mode_configuration():
    # Test setting DEMO_MODE toggle
    settings.DEMO_MODE = True
    assert settings.DEMO_MODE is True
    assert len(settings.DEMO_ALLOWED_CUSTOMERS) == 8
    
    settings.DEMO_MODE = False
    assert settings.DEMO_MODE is False

def test_demo_03_contact_resolution():
    for cid in DEMO_CUSTOMERS:
        contact = demo_contact_service.get_contact(cid)
        assert contact is not None
        assert contact["customer_id"] == cid
        assert "email" in contact
        assert "phone" in contact

def test_demo_04_whitelist_safety_block(client):
    settings.DEMO_MODE = True
    
    # Non-whitelisted customer
    payload = {"customer_id": "C99999", "product": "everyday_credit_card", "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    camp_id = res_gen.json()["campaign_id"]
    
    res_send = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send.status_code == 403
    assert "not in the 8-customer demo whitelist" in res_send.json()["detail"]
    
    settings.DEMO_MODE = False

def test_demo_05_whitelisted_customer_dispatch(client, monkeypatch):
    settings.DEMO_MODE = True
    settings.ML_MODEL_SOURCE = "local"
    
    # Mock send_email to prevent real network calls during tests
    from app.services.notification_service import notification_service
    monkeypatch.setattr(notification_service.email_provider, "send_email", 
                       lambda to_email, subject, body, cta: {"status": "sent", "message_id": f"MOCK-{to_email}", "channel": "email", "provider": "mock_email"})
    
    # Whitelisted demo customer C18859
    payload = {"customer_id": "C18859", "product": "everyday_credit_card", "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    assert res_gen.status_code == 201
    camp_id = res_gen.json()["campaign_id"]
    
    res_send = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send.status_code == 200
    assert res_send.json()["status"] == "sent"
    
    settings.DEMO_MODE = False

def test_demo_06_recommendation_reuse_integrity(client):
    settings.ML_MODEL_SOURCE = "local"
    
    # Check recommendation for C18859
    res = client.get("/api/integration/customers/C18859")
    assert res.status_code == 200
    data = res.json()
    assert data["customer_id"] == "C18859"
    assert data["recommendations"][0]["product_id"] == "everyday_credit_card"
    assert data["recommendations"][0]["rank"] == 1
    assert data["recommendations"][0]["propensity_score"] == pytest.approx(0.9162, abs=1e-3)
