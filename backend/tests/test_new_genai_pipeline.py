import pytest
from app.services.genai import (
    MarketingResponse,
    TargetCustomer,
    RecommendedProduct,
    ChannelStrategy,
    MarketingStrategy,
    CustomerMessage,
    CallHandoff,
    SimpleGuardrailValidator,
    GuardrailValidationError,
    GenAIAdapter,
)
from app.services.genai_service import genai_service, INTERNAL_TO_CATALOG_ID


def test_channel_immutability_email():
    """Verify that email channel input strictly yields email output."""
    customer = {"customer_id": "C1001", "segment": "High Income"}
    product = {"product_id": "P001", "product_name": "Everyday Credit Card", "category": "Credit Card"}
    ml_result = {"recommended_channel": "email", "reasons": ["Good digital score"]}

    res = genai_service.generate_strategy(customer, ml_result, product)
    assert isinstance(res, MarketingResponse)
    assert res.channel_strategy.recommended_channel == "email"
    assert res.customer_message.channel == "email"


def test_channel_immutability_sms():
    """Verify that sms channel input strictly yields sms output."""
    customer = {"customer_id": "C1002", "segment": "Young Professionals"}
    product = {"product_id": "P005", "product_name": "Secure Fixed Deposit", "category": "Fixed Deposit"}
    ml_result = {"recommended_channel": "sms", "reasons": ["High savings balance"]}

    res = genai_service.generate_strategy(customer, ml_result, product)
    assert isinstance(res, MarketingResponse)
    assert res.channel_strategy.recommended_channel == "sms"
    assert res.customer_message.channel == "sms"


def test_channel_immutability_call_handoff():
    """Verify that call channel input produces CallHandoff and bypasses text generation."""
    customer = {"customer_id": "C1003", "segment": "High Net Worth"}
    product = {"product_id": "P004", "product_name": "Dream Home Loan", "category": "Home Loan"}
    ml_result = {
        "recommended_channel": "call",
        "recommended_call_period": "afternoon",
        "recommended_call_time": "14:30 - 15:30",
        "reasons": ["Home loan enquiry"]
    }

    res = genai_service.generate_strategy(customer, ml_result, product)
    assert isinstance(res, CallHandoff)
    assert res.channel == "Call"
    assert res.recommended_call_period == "afternoon"
    assert res.customer_message.channel == "Call"
    assert res.opening is not None
    assert res.purpose is not None
    assert len(res.key_benefits) == 3


def test_all_10_products_catalog_resolution():
    """Verify that all 10 banking products resolve accurately."""
    expected_products = [
        ("everyday_credit_card", "P001", "Everyday Credit Card"),
        ("premium_rewards_credit_card", "P002", "Premium Rewards Credit Card"),
        ("quick_personal_loan", "P003", "Quick Personal Loan"),
        ("dream_home_loan", "P004", "Dream Home Loan"),
        ("secure_fixed_deposit", "P005", "Secure Fixed Deposit"),
        ("growth_mutual_fund_plan", "P006", "Growth Mutual Fund Plan"),
        ("family_life_insurance", "P007", "Family Life Insurance"),
        ("premium_savings_account", "P008", "Premium Savings Account"),
        ("digital_first_savings_account", "P009", "Digital-First Savings Account"),
        ("two_wheeler_auto_loan", "P010", "Two-Wheeler / Auto Loan"),
    ]

    for key, catalog_id, expected_name in expected_products:
        # Test resolution from internal key
        resolved = GenAIAdapter.resolve_product(key)
        assert resolved is not None, f"Failed to resolve key '{key}'"
        assert resolved["product_id"] == catalog_id
        assert resolved["product_name"] == expected_name

        # Test resolution from catalog code
        resolved_code = GenAIAdapter.resolve_product(catalog_id)
        assert resolved_code is not None, f"Failed to resolve code '{catalog_id}'"
        assert resolved_code["product_id"] == catalog_id


def test_guardrails_blocks_internal_terms():
    """Verify guardrails block internal ML terms in customer-facing copy."""
    validator = SimpleGuardrailValidator()
    
    bad_strategy = MarketingResponse(
        target_customer=TargetCustomer(customer_id="C1", segment="S1", target_reason="R1"),
        recommended_product=RecommendedProduct(
            product_name="Everyday Credit Card",
            recommendation_reason="R1",
            eligibility_status="E1"
        ),
        channel_strategy=ChannelStrategy(recommended_channel="email", channel_reason="C1"),
        marketing_strategy=MarketingStrategy(marketing_angle="A1", key_message="K1", offer="O1"),
        customer_message=CustomerMessage(
            channel="email",
            subject="Exclusive Offer",
            message="Your high propensity score puts you in cluster 2.",
            cta="Apply Now"
        )
    )

    with pytest.raises(GuardrailValidationError) as exc:
        validator.validate(bad_strategy, product_name="Everyday Credit Card", recommended_channel="email")
    assert "internal term" in str(exc.value)


def test_guardrails_blocks_unsupported_assurances():
    """Verify guardrails block unverified guarantees."""
    validator = SimpleGuardrailValidator()
    
    bad_strategy = MarketingResponse(
        target_customer=TargetCustomer(customer_id="C1", segment="S1", target_reason="R1"),
        recommended_product=RecommendedProduct(
            product_name="Quick Personal Loan",
            recommendation_reason="R1",
            eligibility_status="E1"
        ),
        channel_strategy=ChannelStrategy(recommended_channel="email", channel_reason="C1"),
        marketing_strategy=MarketingStrategy(marketing_angle="A1", key_message="K1", offer="O1"),
        customer_message=CustomerMessage(
            channel="email",
            subject="Pre-approved Loan",
            message="Your loan is pre-approved and guaranteed.",
            cta="Get Cash"
        )
    )

    with pytest.raises(GuardrailValidationError) as exc:
        validator.validate(bad_strategy, product_name="Quick Personal Loan", recommended_channel="email")
    assert "unsupported assurance" in str(exc.value)


def test_guardrails_emoji_fallback():
    """Verify that emoji fallback adds an appropriate icon when omitted."""
    validator = SimpleGuardrailValidator()
    strategy = MarketingResponse(
        target_customer=TargetCustomer(customer_id="C1", segment="S1", target_reason="R1"),
        recommended_product=RecommendedProduct(
            product_name="Everyday Credit Card",
            recommendation_reason="R1",
            eligibility_status="E1"
        ),
        channel_strategy=ChannelStrategy(recommended_channel="email", channel_reason="C1"),
        marketing_strategy=MarketingStrategy(marketing_angle="A1", key_message="K1", offer="O1"),
        customer_message=CustomerMessage(
            channel="email",
            subject="Great Benefits for Daily Purchases",
            message="Enjoy cashback on dining and groceries.",
            cta="Apply Now"
        )
    )

    updated = validator.ensure_customer_emoji(strategy, product_name="Everyday Credit Card")
    assert "💳" in updated.customer_message.message


def test_generate_marketing_message_compatibility():
    """Verify that generate_marketing_message returns the expected dict format."""
    msg = genai_service.generate_marketing_message(
        customer_id="C18859",
        customer_details={"segment": "High Recency", "city": "Mumbai"},
        product="everyday_credit_card",
        channel="email",
        tone="professional"
    )
    assert "customer_id" in msg
    assert msg["customer_id"] == "C18859"
    assert "product_name" in msg
    assert "Everyday Credit Card" in msg["product_name"]
    assert "subject" in msg
    assert "message" in msg
    assert "reason" in msg
    assert msg["channel"] == "email"
