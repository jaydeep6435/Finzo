import pytest
from pydantic import ValidationError
from datetime import datetime
from app.schemas.integration_contract import (
    IntegrationContract,
    CustomerProfile,
    CustomerProfileSegment,
    CampaignAngle,
    RecommendationItem,
    CampaignContext,
    GeneratedCampaign,
    ProfileNameEnum,
    CampaignAngleNameEnum,
    PreferredChannelEnum,
    ModelUsedEnum,
    ProductIDEnum,
    ApprovalStatusEnum
)

@pytest.fixture
def valid_contract_dict():
    return {
        "contract_version": "1.0.0",
        "customer_id": "C1024",
        "customer_profile": {
            "city": "Pune",
            "occupation": "Salaried",
            "tenure": 24,
            "rfm_score": 7.8,
            "digital_engagement": 82.0,
            "existing_products": ["premium_savings_account"],
            "has_raw_financials": False
        },
        "customer_profile_segment": {
            "cluster_id": 2,
            "profile_name": "High Recency"
        },
        "campaign_angle": {
            "angle_name": "Digitally Engaged",
            "historical_conversion_rate": 0.078
        },
        "recommendations": [
            {
                "product_id": "everyday_credit_card",
                "model_used": "xgboost",
                "propensity_score": 0.91,
                "threshold": 0.72,
                "passed_threshold": True,
                "eligible": True,
                "age_segment_available": True,
                "reasons": ["high digital transaction frequency", "stable banking behaviour"],
                "rank": 1
            }
        ],
        "conversion_probability": 0.84,
        "priority_score": 0.87,
        "campaign_context": {
            "preferred_channel": "email",
            "tone": "friendly",
            "objective": "drive credit card signup"
        },
        "generated_campaign": None,
        "generated_at": "2026-08-15T19:30:00+05:30",
        "model_version": "mock-v1"
    }

# 1. Valid complete contract
def test_valid_complete_contract(valid_contract_dict):
    contract = IntegrationContract(**valid_contract_dict)
    assert contract.customer_id == "C1024"
    assert contract.recommendations[0].product_id == ProductIDEnum.EVERYDAY_CREDIT_CARD

# 2. Missing customer_id
def test_missing_customer_id(valid_contract_dict):
    data = valid_contract_dict.copy()
    del data["customer_id"]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 3. Missing customer_profile_segment
def test_missing_customer_profile_segment(valid_contract_dict):
    data = valid_contract_dict.copy()
    del data["customer_profile_segment"]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 4. Missing recommendations
def test_missing_recommendations(valid_contract_dict):
    data = valid_contract_dict.copy()
    del data["recommendations"]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 5. Missing generated_at
def test_missing_generated_at(valid_contract_dict):
    data = valid_contract_dict.copy()
    del data["generated_at"]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 6. Invalid cluster_id below 0
def test_invalid_cluster_id_below_zero(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["customer_profile_segment"] = {"cluster_id": -1, "profile_name": "High Recency"}
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 7. Invalid cluster_id above 7
def test_invalid_cluster_id_above_seven(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["customer_profile_segment"] = {"cluster_id": 8, "profile_name": "High Recency"}
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 8. Invalid profile_name
def test_invalid_profile_name(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["customer_profile_segment"] = {"cluster_id": 2, "profile_name": "Invalid Segment Name"}
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 9. Invalid product_id
def test_invalid_product_id(valid_contract_dict):
    data = valid_contract_dict.copy()
    rec = data["recommendations"][0].copy()
    rec["product_id"] = "invalid_product_id"
    data["recommendations"] = [rec]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 10. Invalid model_used
def test_invalid_model_used(valid_contract_dict):
    data = valid_contract_dict.copy()
    rec = data["recommendations"][0].copy()
    rec["model_used"] = "invalid_model"
    data["recommendations"] = [rec]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 11. propensity_score < 0
def test_propensity_score_below_zero(valid_contract_dict):
    data = valid_contract_dict.copy()
    rec = data["recommendations"][0].copy()
    rec["propensity_score"] = -0.1
    data["recommendations"] = [rec]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 12. propensity_score > 1
def test_propensity_score_above_one(valid_contract_dict):
    data = valid_contract_dict.copy()
    rec = data["recommendations"][0].copy()
    rec["propensity_score"] = 1.1
    data["recommendations"] = [rec]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 13. threshold < 0
def test_threshold_below_zero(valid_contract_dict):
    data = valid_contract_dict.copy()
    rec = data["recommendations"][0].copy()
    rec["threshold"] = -0.05
    data["recommendations"] = [rec]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 14. threshold > 1
def test_threshold_above_one(valid_contract_dict):
    data = valid_contract_dict.copy()
    rec = data["recommendations"][0].copy()
    rec["threshold"] = 1.05
    data["recommendations"] = [rec]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 15. passed_threshold must be boolean
def test_passed_threshold_must_be_boolean(valid_contract_dict):
    data = valid_contract_dict.copy()
    rec = data["recommendations"][0].copy()
    rec["passed_threshold"] = "not a boolean"
    data["recommendations"] = [rec]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 16. invalid channel
def test_invalid_channel(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["campaign_context"] = {
        "preferred_channel": "invalid_channel",
        "tone": "friendly",
        "objective": "drive signup"
    }
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 17. invalid campaign angle
def test_invalid_campaign_angle(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["campaign_angle"] = {
        "angle_name": "Invalid Angle",
        "historical_conversion_rate": 0.05
    }
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 18. invalid approval status
def test_invalid_approval_status(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["generated_campaign"] = {
        "channel": "email",
        "headline": "Subject",
        "message_body": "Body",
        "call_to_action": "CTA",
        "approval_status": "invalid_status"
    }
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 19. invalid generated_at (optional schema format verification handled at serializer/application level)
# (In Pydantic, generated_at is a string, which can be validated as standard ISO datetime or format)

# 20. invalid rank
def test_invalid_rank(valid_contract_dict):
    data = valid_contract_dict.copy()
    rec = data["recommendations"][0].copy()
    rec["rank"] = 0
    data["recommendations"] = [rec]
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 21. invalid conversion_probability
def test_invalid_conversion_probability(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["conversion_probability"] = 1.2
    with pytest.raises(ValidationError):
        IntegrationContract(**data)

# 22. valid generated_campaign = null
def test_valid_generated_campaign_null(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["generated_campaign"] = None
    contract = IntegrationContract(**data)
    assert contract.generated_campaign is None

# 23. valid generated campaign
def test_valid_generated_campaign_populated(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["generated_campaign"] = {
        "channel": "email",
        "headline": "Subject line",
        "message_body": "Body text",
        "call_to_action": "Apply Now",
        "approval_status": "pending"
    }
    contract = IntegrationContract(**data)
    assert contract.generated_campaign.headline == "Subject line"
    assert contract.generated_campaign.approval_status == ApprovalStatusEnum.PENDING

# 24. recommendations remain ranked
def test_recommendations_sorted_order(valid_contract_dict):
    data = valid_contract_dict.copy()
    data["recommendations"] = [
        {
            "product_id": "quick_personal_loan",
            "model_used": "xgboost",
            "propensity_score": 0.95,
            "threshold": 0.65,
            "passed_threshold": True,
            "eligible": True,
            "age_segment_available": True,
            "reasons": ["high digital activity"],
            "rank": 1
        },
        {
            "product_id": "everyday_credit_card",
            "model_used": "xgboost",
            "propensity_score": 0.85,
            "threshold": 0.65,
            "passed_threshold": True,
            "eligible": True,
            "age_segment_available": True,
            "reasons": ["monthly spends"],
            "rank": 2
        }
    ]
    contract = IntegrationContract(**data)
    assert contract.recommendations[0].rank == 1
    assert contract.recommendations[1].rank == 2
    assert contract.recommendations[0].propensity_score > contract.recommendations[1].propensity_score

# 25. GenAI uses rank-1 recommendation (Orchestrated by service/adapter layer)
# 26. existing product exclusion is respected (Orchestrated by MockMLModel predict method)
# 27. age_segment_available=false is handled (e.g. growth_mutual_fund_plan should set age_segment_available to False)

# 28. Mock ML output conforms to contract
def test_mock_ml_model_prediction_conformance():
    from app.models.mock_ml_model import MockMLModel
    model = MockMLModel()
    features = {"digital_engagement": 85.0, "tenure": 24, "existing_products": ["everyday_credit_card"]}
    recs = model.predict(features)
    assert len(recs) > 0
    # The everyday_credit_card is in existing products so it must be filtered out
    assert not any(r["product_id"] == "everyday_credit_card" for r in recs)
    # Check that growth_mutual_fund_plan has age_segment_available = False
    for r in recs:
        if r["product_id"] == "growth_mutual_fund_plan":
            assert r["age_segment_available"] is False

# 29. Unified integration endpoint returns valid contract
def test_unified_integration_endpoint_success(client):
    response = client.get("/api/integration/customers/C1078")
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == "C1078"
    assert data["contract_version"] == "1.0.0"
    assert "customer_profile" in data
    assert "customer_profile_segment" in data
    assert "recommendations" in data
    assert len(data["recommendations"]) > 0
    
    # Assert specific product exclusion
    # C1078 recommendations: quick_personal_loan, secure_fixed_deposit, two_wheeler_auto_loan
    pids = [r["product_id"] for r in data["recommendations"]]
    assert "everyday_credit_card" not in pids

def test_unified_integration_endpoint_not_found(client):
    response = client.get("/api/integration/customers/NON_EXISTENT")
    assert response.status_code == 404
