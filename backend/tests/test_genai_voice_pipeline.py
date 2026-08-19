import json
import pytest
from unittest.mock import patch, MagicMock
from app.services.genai_service import genai_service
from app.services.genai.schemas import CallHandoff
from app.services.dograh_voice_service import dograh_voice_service
from app.services.campaign_service import campaign_service
from app.services.notification_service import notification_service
from app.repositories.campaign_repository import get_campaign_repository


def test_01_voice_strategy_call_handoff_structure():
    """Verify GenAI produces complete, structured CallHandoff for voice channels."""
    customer = {
        "customer_id": "C12211",
        "segment": "High Income",
        "city": "Bangalore",
        "occupation": "Tech Professional",
        "tenure_months": 24,
    }
    ml_result = {
        "recommended_channel": "call",
        "recommended_call_period": "evening",
        "recommended_call_time": "18:00 - 19:00",
        "reasons": ["High propensity for Family Life Insurance"],
    }
    product = {
        "product_id": "P007",
        "product_name": "Family Life Insurance",
        "category": "Insurance",
        "key_benefits": "Financial protection; Family security; Long-term planning",
        "cta": "Explore Protection",
    }

    res = genai_service.generate_strategy(customer, ml_result, product)
    assert isinstance(res, CallHandoff)
    assert res.channel == "Call"
    assert res.opening and len(res.opening) > 5
    assert res.purpose and len(res.purpose) > 5
    assert "Family Life Insurance" in res.product_introduction or "Insurance" in res.product_introduction
    assert len(res.key_benefits) == 3
    assert len(res.talking_points) >= 2
    assert len(res.objection_handling) >= 2
    assert res.closing and len(res.closing) > 5
    assert res.call_to_action and len(res.call_to_action) > 3


def test_02_voice_strategies_differ_by_customer_and_product():
    """Verify two different customers/products generate distinct, customized voice strategies."""
    # Customer A: Everyday Credit Card
    res_a = genai_service.generate_marketing_message(
        customer_id="C18859",
        customer_details={"segment": "High Recency", "city": "Mumbai"},
        product="everyday_credit_card",
        channel="ai_voice",
        tone="professional",
        recommendation_details={"reasons": ["Daily transaction activity"]},
    )

    # Customer B: Two-Wheeler / Auto Loan
    res_b = genai_service.generate_marketing_message(
        customer_id="C10872",
        customer_details={"segment": "High Recency", "city": "Delhi"},
        product="two_wheeler_auto_loan",
        channel="ai_voice",
        tone="professional",
        recommendation_details={"reasons": ["High vehicle loan affinity"]},
    )

    assert "call_handoff" in res_a
    assert "call_handoff" in res_b
    assert "voice_strategy" in res_a
    assert "voice_strategy" in res_b

    # Product references must be different
    assert res_a["product_name"] == "Everyday Credit Card"
    assert res_b["product_name"] == "Two-Wheeler / Auto Loan"

    # Voice strategies must reflect different key benefits
    assert res_a["voice_strategy"]["key_benefits"] != res_b["voice_strategy"]["key_benefits"]


def test_03_dograh_payload_receives_full_genai_voice_strategy():
    """Verify the outgoing payload to Dograh contains all GenAI voice strategy fields."""
    voice_strategy = {
        "opening": "Hello, this is Finzo calling regarding your account.",
        "purpose": "To discuss personalized credit options.",
        "product_introduction": "We are pleased to introduce the Everyday Credit Card.",
        "customer_relevance": "Designed for frequent daily transactions.",
        "key_benefits": ["Cashback on purchases", "Zero annual fee", "Contactless payments"],
        "talking_points": ["Highlight cashback", "Explain digital activation"],
        "objection_handling": [
            {"objection": "Not interested", "response": "Understood, no pressure at all."}
        ],
        "closing": "Thank you for your time today.",
        "call_to_action": "Apply Now",
        "recommended_call_period": "afternoon",
        "recommended_call_time": "14:00 - 15:00",
    }

    context_payload = {
        "customer_name": "Test Customer",
        "product_name": "Everyday Credit Card",
        "campaign_context": "Campaign body copy",
        "cta": "Apply Now",
        "voice_strategy": voice_strategy,
    }

    captured_payload = None

    def mock_urlopen(req):
        nonlocal captured_payload
        captured_payload = json.loads(req.data.decode("utf-8"))
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({"call_id": "MOCK-DOGRAH-1234"}).encode("utf-8")
        mock_resp.__enter__.return_value = mock_resp
        return mock_resp

    orig_key = dograh_voice_service.api_key
    orig_uuid = dograh_voice_service.agent_uuid
    dograh_voice_service.api_key = "test-key"
    dograh_voice_service.agent_uuid = "test-agent-uuid"

    try:
        with patch("urllib.request.urlopen", side_effect=mock_urlopen):
            call_id, status_val = dograh_voice_service.initiate_call("+919999999999", context_payload)
    finally:
        dograh_voice_service.api_key = orig_key
        dograh_voice_service.agent_uuid = orig_uuid

    assert status_val == "initiated"
    assert call_id == "MOCK-DOGRAH-1234"
    assert captured_payload is not None
    assert captured_payload["phone_number"] == "+919999999999"

    ctx = captured_payload["initial_context"]
    assert ctx["customer_name"] == "Test Customer"
    assert ctx["product_name"] == "Everyday Credit Card"
    assert "voice_strategy" in ctx

    vs = ctx["voice_strategy"]
    assert vs["opening"] == voice_strategy["opening"]
    assert vs["product_introduction"] == voice_strategy["product_introduction"]
    assert vs["key_benefits"] == voice_strategy["key_benefits"]
    assert vs["closing"] == voice_strategy["closing"]
    assert vs["call_to_action"] == voice_strategy["call_to_action"]

    # Also verify top-level variables for dynamic prompt injection
    assert ctx["voice_opening"] == voice_strategy["opening"]
    assert ctx["call_purpose"] == voice_strategy["purpose"]
    assert ctx["product_introduction"] == voice_strategy["product_introduction"]
    assert ctx["key_benefits"] == voice_strategy["key_benefits"]


def test_04_end_to_end_voice_campaign_dispatch_pipeline():
    """Verify full pipeline: Campaign generation -> Voice Strategy -> Notification -> Dograh."""
    # 1. Generate campaign with voice channel
    campaign = campaign_service.generate_campaign(
        customer_id="C18859",
        product="everyday_credit_card",
        channel="ai_voice",
        tone="professional",
    )

    assert campaign is not None
    assert campaign.execution_channel == "ai_voice"
    assert campaign.voice_strategy is not None

    # 2. Dispatch campaign and verify Dograh payload received the strategy
    captured_payload = None

    def mock_urlopen(req):
        nonlocal captured_payload
        captured_payload = json.loads(req.data.decode("utf-8"))
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({"call_id": "MOCK-DOGRAH-E2E"}).encode("utf-8")
        mock_resp.__enter__.return_value = mock_resp
        return mock_resp

    orig_key = dograh_voice_service.api_key
    orig_uuid = dograh_voice_service.agent_uuid
    dograh_voice_service.api_key = "test-key"
    dograh_voice_service.agent_uuid = "test-agent-uuid"

    try:
        with patch("urllib.request.urlopen", side_effect=mock_urlopen):
            with patch("app.config.settings.DEMO_MODE", True):
                delivery_res = notification_service.send_campaign(campaign.campaign_id)
    finally:
        dograh_voice_service.api_key = orig_key
        dograh_voice_service.agent_uuid = orig_uuid

    assert delivery_res.status == "initiated"
    assert delivery_res.provider == "dograh_vobiz"
    assert delivery_res.channel == "ai_voice"
    assert captured_payload is not None
    assert captured_payload["initial_context"]["voice_strategy"]["opening"] == campaign.voice_strategy["opening"]
