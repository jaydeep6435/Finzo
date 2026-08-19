import os
import sys
import io
import json
from unittest.mock import patch, MagicMock

# Set UTF-8 output encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, os.path.abspath("."))

from app.config import settings
from app.services.recommendation_service import recommendation_service
from app.services.campaign_service import campaign_service
from app.services.notification_service import notification_service
from app.services.dograh_voice_service import dograh_voice_service
from app.services.genai_service import genai_service


def verify_customer_voice_flow(customer_id: str):
    print("=" * 75)
    print(f"VERIFYING COMPLETE PRODUCTION VOICE PATH FOR: {customer_id}")
    print("=" * 75)

    # 1. ML Recommendation
    rec_result = recommendation_service.get_integration_contract(customer_id)
    top_rec = rec_result.recommendations[0] if rec_result and rec_result.recommendations else None
    ml_product_id = top_rec.product_id.value if top_rec else "everyday_credit_card"
    ml_product_name = top_rec.product_name if top_rec else "Everyday Credit Card"

    print("\n[1. ML Recommendation]")
    print(f"  - Customer Profile Segment : {rec_result.customer_profile_segment}")
    print(f"  - Recommended Product ID   : {ml_product_id}")
    print(f"  - Recommended Product Name : {ml_product_name}")
    pref_channel = rec_result.generated_campaign.channel.value if rec_result.generated_campaign else "email"
    print(f"  - Preferred Channel        : {pref_channel}")
    print(f"  - Propensity Score         : {top_rec.propensity_score if top_rec else 0.0}")

    # 2. Campaign Generation with GenAI Voice Strategy (ai_voice channel)
    # Clear cache to guarantee fresh live Gemini generation
    genai_service.cache.clear()

    campaign = campaign_service.generate_campaign(
        customer_id=customer_id,
        product=ml_product_id,
        channel="ai_voice",
        tone="professional",
    )

    print("\n[2. Campaign & GenAI VoiceStrategy]")
    print(f"  - Campaign ID              : {campaign.campaign_id}")
    print(f"  - Execution Channel        : {campaign.execution_channel}")
    print(f"  - Product ID               : {campaign.product}")
    print(f"  - Product Name             : {campaign.product_name}")
    print(f"  - Has call_handoff         : {bool(campaign.call_handoff)}")
    print(f"  - Has voice_strategy       : {bool(campaign.voice_strategy)}")

    # 3. Intercept and mock Dograh HTTP call
    captured_request = {}

    def mock_urlopen(req):
        captured_request["url"] = req.full_url
        captured_request["headers"] = {k: v for k, v in req.headers.items()}
        captured_request["data"] = json.loads(req.data.decode("utf-8"))
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({"call_id": f"MOCK-DOGRAH-{customer_id}"}).encode("utf-8")
        mock_resp.__enter__.return_value = mock_resp
        return mock_resp

    orig_key = dograh_voice_service.api_key
    orig_uuid = dograh_voice_service.agent_uuid
    dograh_voice_service.api_key = getattr(settings, "DOGRAH_API_KEY", None) or "test-dograh-key"
    dograh_voice_service.agent_uuid = getattr(settings, "DOGRAH_AGENT_UUID", None) or "test-dograh-agent-uuid"

    try:
        with patch("urllib.request.urlopen", side_effect=mock_urlopen):
            with patch("app.config.settings.DEMO_MODE", True):
                delivery_res = notification_service.send_campaign(campaign.campaign_id)
    finally:
        dograh_voice_service.api_key = orig_key
        dograh_voice_service.agent_uuid = orig_uuid

    print("\n[3. Notification Service Dispatch]")
    print(f"  - Dispatch Status          : {delivery_res.status}")
    print(f"  - Provider                 : {delivery_res.provider}")
    print(f"  - Call ID                  : {delivery_res.message_id}")

    target_url = captured_request.get("url")
    print("\n[4. Exact Dograh HTTP Request]")
    print(f"  - Target Endpoint          : POST {target_url}")
    print("  - EXACT JSON Payload Sent to Dograh:")
    payload_json = json.dumps(captured_request.get("data"), indent=2)
    print(payload_json)

    # 5. Validation of fields in initial_context
    data = captured_request.get("data", {})
    ctx = data.get("initial_context", {})
    vs = ctx.get("voice_strategy", {})

    checks = {
        "customer_name": bool(ctx.get("customer_name")),
        "product_name": bool(ctx.get("product_name")),
        "voice_strategy.opening": bool(vs.get("opening")),
        "voice_strategy.purpose": bool(vs.get("purpose")),
        "voice_strategy.product_introduction": bool(vs.get("product_introduction")),
        "voice_strategy.customer_relevance": bool(vs.get("customer_relevance")),
        "voice_strategy.key_benefits": bool(vs.get("key_benefits") and len(vs.get("key_benefits")) == 3),
        "voice_strategy.talking_points": bool(vs.get("talking_points") and len(vs.get("talking_points")) >= 2),
        "voice_strategy.objection_handling": bool(vs.get("objection_handling") and len(vs.get("objection_handling")) >= 1),
        "voice_strategy.closing": bool(vs.get("closing")),
        "voice_strategy.call_to_action": bool(vs.get("call_to_action")),
        "recommended_call_period": "recommended_call_period" in vs,
        "recommended_call_time": "recommended_call_time" in vs,
    }

    print("\n[5. Initial Context Field Audit]")
    all_passed = True
    for field, passed in checks.items():
        if "voice_strategy." in field:
            raw_field = field.replace("voice_strategy.", "")
            val = vs.get(raw_field)
        elif "recommended" in field:
            val = vs.get(field)
        else:
            val = ctx.get(field)

        status_str = "PASS" if passed else "FAIL"
        if not passed:
            all_passed = False
        print(f"  - {field:<36}: [{status_str}] (Value: {repr(val)[:65]}...)")

    return {
        "customer_id": customer_id,
        "ml_product": ml_product_name,
        "genai_product": campaign.product_name,
        "dograh_product": ctx.get("product_name"),
        "payload": data,
        "all_passed": all_passed,
    }


if __name__ == "__main__":
    res_12211 = verify_customer_voice_flow("C12211")
    print("\n\n")
    res_18859 = verify_customer_voice_flow("C18859")

    print("\n" + "=" * 75)
    print("CROSS-CUSTOMER STRATEGY COMPARISON & AUDIT")
    print("=" * 75)
    print(f"C12211 ML Product: {res_12211['ml_product']} -> Dograh Product: {res_12211['dograh_product']}")
    print(f"C18859 ML Product: {res_18859['ml_product']} -> Dograh Product: {res_18859['dograh_product']}")

    diff_products = res_12211["dograh_product"] != res_18859["dograh_product"]
    diff_purposes = (
        res_12211["payload"]["initial_context"]["voice_strategy"]["purpose"]
        != res_18859["payload"]["initial_context"]["voice_strategy"]["purpose"]
    )
    diff_benefits = (
        res_12211["payload"]["initial_context"]["voice_strategy"]["key_benefits"]
        != res_18859["payload"]["initial_context"]["voice_strategy"]["key_benefits"]
    )

    print(f"\n- Unique Products     : {diff_products}")
    print(f"- Unique Purposes     : {diff_purposes}")
    print(f"- Unique Benefits     : {diff_benefits}")

    if (
        res_12211["all_passed"]
        and res_18859["all_passed"]
        and diff_products
        and diff_purposes
        and diff_benefits
    ):
        print("\nFINAL STATUS: GENAI -> DOGRAH CONNECTION: PASS")
    else:
        print("\nFINAL STATUS: GENAI -> DOGRAH CONNECTION: FAIL")
