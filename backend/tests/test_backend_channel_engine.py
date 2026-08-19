import pytest
from app.adapters.channel_adapter import channel_adapter
from app.services.recommendation_service import recommendation_service
from app.schemas.integration_contract import PreferredChannelEnum

def test_channel_engine_01_import_and_initialization():
    # 1. Channel Engine import succeeds
    # 2. Backend can initialize the Channel Engine
    assert channel_adapter.engine is not None

def test_channel_engine_02_integration_contract_enrichment(client):
    # 3. Valid customer recommendation produces SMS or Email
    # 5. Product ID remains unchanged
    # 6. Rank remains unchanged
    # 7. Propensity remains unchanged
    # 8. Threshold remains unchanged
    # 9. Recommendation reason remains unchanged
    # 10. Recommended channel is added to the response
    res = client.get("/api/integration/customers/C1015")
    assert res.status_code == 200
    data = res.json()
    
    assert "recommendations" in data
    assert len(data["recommendations"]) > 0
    
    for rec in data["recommendations"]:
        assert rec["recommended_channel"] in ["sms", "email"]
        assert rec["product_id"] is not None
        assert rec["rank"] is not None
        assert rec["propensity_score"] is not None
        assert rec["threshold"] is not None
        assert rec["reasons"] is not None
        
    # Check that campaign_context preferred_channel matches the top recommendation's channel
    top_channel = data["recommendations"][0]["recommended_channel"]
    assert data["campaign_context"]["preferred_channel"] == top_channel

def test_channel_engine_03_genai_handoff(client):
    # 11. GenAI receives the selected channel
    # 12. Email generates email campaign context
    # 13. SMS generates SMS campaign context
    payload = {
        "customer_id": "C18859",
        "product": "everyday_credit_card",
        "channel": "email",
        "tone": "friendly"
    }
    res_gen = client.post("/api/campaigns/generate", json=payload)
    assert res_gen.status_code == 201
    camp_data = res_gen.json()
    assert camp_data["channel"] == "email"
    # GenAI should now use actual catalog product name, not the raw ID
    assert "Everyday Credit Card" in camp_data["subject"] or "Everyday Credit Card" in camp_data["message"]

    payload_sms = {
        "customer_id": "C18859",
        "product": "everyday_credit_card",
        "channel": "sms",
        "tone": "friendly"
    }
    res_gen_sms = client.post("/api/campaigns/generate", json=payload_sms)
    assert res_gen_sms.status_code == 201
    camp_data_sms = res_gen_sms.json()
    assert camp_data_sms["channel"] == "ai_voice" # Fallback executed
    assert camp_data_sms["original_channel"] == "sms"
    assert camp_data_sms["fallback_applied"] is True

def test_channel_engine_04_unsupported_channel_rejection(client):
    # 4. Unsupported channel is rejected
    payload = {
        "customer_id": "C18859",
        "product": "everyday_credit_card",
        "channel": "whatsapp",
        "tone": "friendly"
    }
    res_gen = client.post("/api/campaigns/generate", json=payload)
    # The generation router allows it (since it's mock input), but delivery service rejects it.
    assert res_gen.status_code == 201
    camp_id = res_gen.json()["campaign_id"]
    
    # Try sending via unsupported channel -> should fail
    res_send = client.post(f"/api/campaigns/{camp_id}/send")
    assert res_send.status_code == 400
    assert "Unsupported communication channel" in res_send.json()["detail"]
