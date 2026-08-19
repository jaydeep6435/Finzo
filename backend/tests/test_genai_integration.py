import pytest
from app.services.genai_service import GenAIService
from app.schemas.campaign import CampaignResponse

def test_genai_missing_api_key_fallback():
    # If API key is missing or invalid, should gracefully fallback to mock
    # rather than crashing the backend
    service = GenAIService()
    service.client = None # Force mock
    
    res = service.generate_marketing_message(
        customer_id="C1234",
        customer_details={"segment": 2},
        product="everyday_credit_card",
        channel="sms",
        tone="friendly"
    )
    
    assert res["channel"] == "sms"
    assert res["customer_id"] == "C1234"
    assert "SMS Alert" in res["subject"]
    assert "Everyday Credit Card" in res["message"]

def test_genai_caching_mechanism():
    service = GenAIService()
    service.client = None
    
    # First call - cache miss
    res1 = service.generate_marketing_message(
        customer_id="C1234",
        customer_details={"segment": 2},
        product="everyday_credit_card",
        channel="sms",
        tone="friendly"
    )
    
    # Second call - same context but different customer id -> should hit cache
    # But wait, our cache logic currently keys on segment, product, channel, tone
    # Let's inspect the cache
    cache_key = service._get_cache_key("2", "everyday_credit_card", "sms", "friendly")
    assert cache_key in service.cache
    
    # We test cache hit by modifying the cached entry and seeing if it returns
    service.cache[cache_key]["subject"] = "MODIFIED_CACHED_SUBJECT"
    
    res2 = service.generate_marketing_message(
        customer_id="C9999", # Different customer, but same segment
        customer_details={"segment": 2},
        product="everyday_credit_card",
        channel="sms",
        tone="friendly"
    )
    
    assert res2["subject"] == "MODIFIED_CACHED_SUBJECT"

def test_genai_endpoint_integration_contract_compliance(client):
    # Test generation from endpoint - checks campaign_service pipeline
    payload = {
        "customer_id": "C1015",
        "product": "everyday_credit_card",
        "channel": "email",
        "tone": "professional"
    }
    res = client.post("/api/campaigns/generate", json=payload)
    assert res.status_code == 201
    
    data = res.json()
    assert data["customer_id"] == "C1015"
    assert data["product"] == "everyday_credit_card"
    assert data["channel"] == "email"
    assert data["status"] == "generated"
