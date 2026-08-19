import pytest
from app.config import settings
from app.database.connection import engine, SessionLocal, Base
from app.database.models import Customer360Model, ProductModel, RecommendationModel, CampaignHistoryModel, DeliveryRecordModel
from app.schemas.campaign import CampaignStatus
from app.schemas.integration_contract import ProductIDEnum, ModelUsedEnum

def test_db_01_orm_tables_exist():
    Base.metadata.create_all(bind=engine)
    assert Customer360Model.__tablename__ == "customer_360"
    assert ProductModel.__tablename__ == "products"
    assert RecommendationModel.__tablename__ == "recommendations"
    assert CampaignHistoryModel.__tablename__ == "campaign_history"
    assert DeliveryRecordModel.__tablename__ == "delivery_records"

def test_db_02_direct_campaign_dispatch(client):
    settings.ML_MODEL_SOURCE = "local"
    settings.DEMO_MODE = False
    payload = {"customer_id": "C1078", "product": "quick_personal_loan", "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    assert res_gen.status_code == 201
    camp = res_gen.json()
    camp_id = camp["campaign_id"]
    
    # Direct send without approval step!
    res_send = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send.status_code == 200
    data = res_send.json()
    assert data["status"] == "dry_run"
    assert data["message_id"].startswith("DRY-RUN")

def test_db_03_duplicate_send_conflict(client):
    settings.ML_MODEL_SOURCE = "local"
    settings.DEMO_MODE = False
    payload = {"customer_id": "C1078", "product": "quick_personal_loan", "channel": "email", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    camp_id = res_gen.json()["campaign_id"]
    
    # Send first time
    res_send1 = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send1.status_code == 200
    
    # Send second time -> expect 409 Conflict
    res_send2 = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send2.status_code == 409

def test_db_04_delivery_records_persistence(client):
    settings.ML_MODEL_SOURCE = "local"
    settings.DEMO_MODE = False
    payload = {"customer_id": "C1078", "product": "quick_personal_loan", "channel": "sms", "tone": "friendly"}
    res_gen = client.post("/api/campaigns/generate", json=payload)
    camp_id = res_gen.json()["campaign_id"]
    
    # Direct send SMS
    client.post(f"/api/campaigns/{camp_id}/send")
    
    res_status = client.get(f"/api/campaigns/{camp_id}/delivery-status")
    assert res_status.status_code == 200
    data = res_status.json()
    assert data["campaign_id"] == camp_id
    assert data["status"] == "dry_run"
    assert data["message_id"].startswith("DRY-RUN")

def test_db_05_contract_compliance(client):
    settings.ML_MODEL_SOURCE = "local"
    res = client.get("/api/integration/customers/C1078")
    assert res.status_code == 200
    data = res.json()
    assert data["customer_id"] == "C1078"
    assert data["recommendations"][0]["product_id"] == "quick_personal_loan"
    assert data["recommendations"][0]["rank"] == 1
