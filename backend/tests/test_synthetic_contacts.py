import os
import csv
import pytest
from app.config import settings
from app.services.demo_contact_service import demo_contact_service

def test_synth_01_customer360_dataset_columns():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    cust_csv = os.path.join(base_dir, "Data", "customer360.csv")
    
    with open(cust_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        
    assert len(rows) == 50000
    assert "email" in reader.fieldnames
    assert "phone" in reader.fieldnames
    
    # Assert first row
    assert rows[0]["email"] == "test1@gmail.com"
    assert rows[0]["phone"] == "0000000001"
    
    # Assert last row
    assert rows[49999]["email"] == "test50000@gmail.com"
    assert rows[49999]["phone"] == "0000050000"
    
    # Assert 50,000 unique emails and 10-digit zero-padded phones
    emails = set(r["email"] for r in rows)
    phones = set(r["phone"] for r in rows)
    assert len(emails) == 50000
    assert len(phones) == 50000
    assert all(len(p) == 10 and p.isdigit() for p in phones)

def test_synth_02_customer360_api_returns_display_contacts(client):
    res = client.get("/api/customers/C1015/360")
    assert res.status_code == 200
    data = res.json()
    assert "profile" in data
    assert "email" in data["profile"]
    assert "phone" in data["profile"]
    assert data["profile"]["email"] == "test16@gmail.com"
    assert data["profile"]["phone"] == "0000000016"

def test_synth_03_delivery_uses_demo_contacts_never_synthetic(client, monkeypatch):
    settings.DEMO_MODE = True
    settings.ML_MODEL_SOURCE = "local"
    
    # Mock send_email to prevent real network calls during tests
    from app.services.notification_service import notification_service
    monkeypatch.setattr(notification_service.email_provider, "send_email", 
                       lambda to_email, subject, body, cta: {"status": "sent", "message_id": f"MOCK-{to_email}", "channel": "email", "provider": "mock_email"})
    
    # Customer C18859 is in demo contacts
    payload = {"customer_id": "C18859", "product": "everyday_credit_card", "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    camp_id = res_gen.json()["campaign_id"]
    
    res_send = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send.status_code == 200
    delivery_data = res_send.json()
    
    # Verify delivery did NOT use synthetic test...@gmail.com
    assert not delivery_data["message_id"].endswith("test18860@gmail.com")
    
    settings.DEMO_MODE = False

def test_synth_04_synthetic_contacts_blocked_from_delivery(client, monkeypatch):
    settings.DEMO_MODE = True
    
    # Monkeypatch demo_contact_service to return a synthetic email
    monkeypatch.setattr(
        demo_contact_service,
        "get_contact",
        lambda cid: {"customer_id": cid, "email": "test1@gmail.com", "phone": "0000000001", "is_demo": True}
    )
    monkeypatch.setattr(demo_contact_service, "is_customer_whitelisted", lambda cid: True)
    
    payload = {"customer_id": "C18859", "product": "everyday_credit_card", "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    camp_id = res_gen.json()["campaign_id"]
    
    res_send = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send.status_code == 400
    assert "Synthetic Customer 360 email cannot be used for live delivery" in res_send.json()["detail"]
    
    settings.DEMO_MODE = False
