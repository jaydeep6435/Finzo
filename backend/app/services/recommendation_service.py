from typing import Optional, List
from datetime import datetime
from app.schemas.recommendation import CustomerRecommendationsResponse, RecommendationItem, RecommendationExplanationResponse
from app.services.customer_service import customer_service
from app.services.genai_service import genai_service, resolve_product_from_catalog
from app.schemas.ml_contract import MLInputContract
from app.adapters.ml_adapter import MLAdapter
from app.models.model_factory import get_ml_model
from app.schemas.integration_contract import (
    IntegrationContract,
    CustomerProfile,
    CustomerProfileSegment,
    CampaignAngle,
    CampaignContext,
    GeneratedCampaign,
    ApprovalStatusEnum,
    ProfileNameEnum,
    CampaignAngleNameEnum,
    PreferredChannelEnum
)

CLUSTER_PROFILE_MAPPING = {
    0: ProfileNameEnum.HIGH_INCOME,
    1: ProfileNameEnum.HIGH_INVESTMENT_SPEND,
    2: ProfileNameEnum.HIGH_RECENCY,
    3: ProfileNameEnum.LOW_CREDIT_SCORE,
    4: ProfileNameEnum.LOW_INVESTMENT_SPEND,
    5: ProfileNameEnum.LOW_SAVINGS_BEHAVIOR,
    6: ProfileNameEnum.LOW_SPEND_VALUE,
    7: ProfileNameEnum.LOW_TENURE,
}

class RecommendationService:
    """
    Business layer for Product recommendations.
    Utilizes the MLAdapter to query models and construct validation objects.
    """
    def __init__(self):
        # Initialize model from factory and wrap with adapter
        self.model = get_ml_model()
        self.adapter = MLAdapter(self.model)

    def get_recommendations(self, customer_id: str) -> Optional[CustomerRecommendationsResponse]:
        customer = customer_service.get_customer_by_id(customer_id)
        if not customer:
            return None

        # Build legacy feature dictionary
        features = customer.model_dump(exclude={"customer_id", "segment"})
        features["customer_id"] = customer_id
        input_contract = MLInputContract(
            customer_id=customer_id,
            features=features,
            segment=customer.segment
        )

        ml_output = self.adapter.predict(input_contract)

        recommendations = [
            RecommendationItem(
                product=rec.product,
                probability=rec.probability,
                rank=rec.rank
            )
            for rec in ml_output.recommendations
        ]

        return CustomerRecommendationsResponse(
            customer_id=customer_id,
            recommendations=recommendations,
            model_version=ml_output.model_version
        )

    def get_explanation(self, customer_id: str) -> Optional[RecommendationExplanationResponse]:
        customer = customer_service.get_customer_by_id(customer_id)
        if not customer:
            return None

        features = customer.model_dump(exclude={"customer_id", "segment"})
        features["customer_id"] = customer_id
        input_contract = MLInputContract(
            customer_id=customer_id,
            features=features,
            segment=customer.segment
        )

        # Call predict first to get top product ID
        recs = self.adapter.predict_contract_items(input_contract)
        if not recs:
            return None

        top_product_id = recs[0].product_id.value
        
        # Explain top product
        explanation = self.adapter.explain_contract(input_contract, top_product_id)

        return RecommendationExplanationResponse(
            customer_id=customer_id,
            product=explanation.product,
            score=explanation.score,
            key_factors=explanation.key_factors
        )

    def get_integration_contract(self, customer_id: str) -> Optional[IntegrationContract]:
        customer = customer_service.get_customer_by_id(customer_id)
        if not customer:
            return None

        # 1. Fetch recommendations using final schemas via adapter
        features = customer.model_dump(exclude={"customer_id", "segment"})
        features["customer_id"] = customer_id
        input_contract = MLInputContract(
            customer_id=customer_id,
            features=features,
            segment=customer.segment
        )
        recommendations = self.adapter.predict_contract_items(input_contract)
        
        # Populate real product names from product catalog
        for rec in recommendations:
            cat = resolve_product_from_catalog(rec.product_id.value)
            if cat and cat.get("product_name"):
                rec.product_name = cat.get("product_name")
            else:
                rec.product_name = rec.product_id.value.replace("_", " ").title()

        # 2. Extract real cluster_id from raw model prediction if available
        raw_preds = self.model.predict({"customer_id": customer_id})
        if raw_preds and "cluster_id" in raw_preds[0]:
            cluster_id = raw_preds[0]["cluster_id"]
            profile_name = CLUSTER_PROFILE_MAPPING.get(cluster_id, ProfileNameEnum.HIGH_RECENCY)
        else:
            segment_str = customer.segment or "General"
            if "Digital" in segment_str:
                cluster_id = 2
                profile_name = ProfileNameEnum.HIGH_RECENCY
            elif "Youth" in segment_str:
                cluster_id = 7
                profile_name = ProfileNameEnum.LOW_TENURE
            elif "Saver" in segment_str:
                cluster_id = 5
                profile_name = ProfileNameEnum.LOW_SAVINGS_BEHAVIOR
            elif "Salaried" in segment_str:
                cluster_id = 0
                profile_name = ProfileNameEnum.HIGH_INCOME
            elif "Emerging" in segment_str:
                cluster_id = 6
                profile_name = ProfileNameEnum.LOW_SPEND_VALUE
            else:
                cluster_id = 4
                profile_name = ProfileNameEnum.LOW_INVESTMENT_SPEND

        customer_profile_segment = CustomerProfileSegment(
            cluster_id=cluster_id,
            profile_name=profile_name
        )

        # 3. Construct CampaignAngle mapping rules
        dig_engagement = customer.digital_engagement or 50.0
        occ = customer.occupation or "Salaried"
        if dig_engagement > 70:
            angle_name = CampaignAngleNameEnum.DIGITALLY_ENGAGED
            hist_conv = 0.078
        elif occ == "Salaried":
            angle_name = CampaignAngleNameEnum.YOUNG_PROFESSIONALS
            hist_conv = 0.052
        else:
            angle_name = CampaignAngleNameEnum.REGULAR_BANKING_CUSTOMERS
            hist_conv = 0.045

        campaign_angle = CampaignAngle(
            angle_name=angle_name,
            historical_conversion_rate=hist_conv
        )

        # 4. Construct CustomerProfile
        profile = CustomerProfile(
            customer_id=customer.customer_id,
            age=customer.age,
            gender=getattr(customer, "gender", "Male") or "Male",
            city=customer.city or "Unknown",
            occupation=customer.occupation or "Unknown",
            tenure=customer.tenure,
            monthly_income=customer.monthly_income or customer.income,
            income=customer.income or customer.monthly_income,
            account_balance=customer.account_balance or customer.balance,
            balance=customer.balance or customer.account_balance,
            monthly_expenses=getattr(customer, "monthly_expenses", None),
            savings_amount=getattr(customer, "savings_amount", None),
            credit_score=customer.credit_score,
            monthly_transactions=getattr(customer, "monthly_transactions", 25),
            avg_transaction_amount=getattr(customer, "avg_transaction_amount", 1800.0),
            upi_transactions=getattr(customer, "upi_transactions", 45),
            online_transactions=getattr(customer, "online_transactions", 35),
            cash_transactions=getattr(customer, "cash_transactions", 20),
            has_savings_account=getattr(customer, "has_savings_account", True),
            has_credit_card=getattr(customer, "has_credit_card", False),
            has_personal_loan=getattr(customer, "has_personal_loan", False),
            has_home_loan=getattr(customer, "has_home_loan", False),
            has_fd=getattr(customer, "has_fd", False),
            has_insurance=getattr(customer, "has_insurance", False),
            has_investment=getattr(customer, "has_investment", False),
            rfm_score=customer.rfm_score or 0.0,
            digital_engagement=customer.digital_engagement or 0.0,
            existing_products=customer.existing_products or [],
            has_raw_financials=customer.has_raw_financials if customer.has_raw_financials is not None else True,
            email=customer.email,
            phone=customer.phone
        )

        # 5. CampaignContext with dynamic Channel Engine resolution
        from app.adapters.channel_adapter import channel_adapter
        for rec in recommendations:
            rec.recommended_channel = channel_adapter.get_recommended_channel(
                customer_id=customer_id,
                customer_segment=cluster_id,
                product_id=rec.product_id.value
            )

        top_channel = recommendations[0].recommended_channel if recommendations else "email"
        
        # Apply SMS -> AI Voice fallback for execution channel
        original_channel = top_channel
        execution_channel = top_channel
        fallback_applied = False
        fallback_reason = None
        if top_channel.lower() == "sms":
            execution_channel = "ai_voice"
            fallback_applied = True
            fallback_reason = "SMS unavailable; AI Voice fallback"

        campaign_context = CampaignContext(
            preferred_channel=PreferredChannelEnum(execution_channel),
            tone="friendly",
            objective="drive signups and relationship value"
        )

        # Calculate mock aggregate conversion likelihood & priority
        top_propensity = recommendations[0].propensity_score if recommendations else 0.5
        conversion_prob = top_propensity * 0.9
        priority_score = (conversion_prob * 10) + (profile.rfm_score or 0.0)

        # 6. Generate or retrieve personalized campaign payload
        generated_campaign_obj = None
        if recommendations:
            top_rec = recommendations[0]
            prod_name = top_rec.product_name or top_rec.product_id.value.replace("_", " ").title()
            generated_copy = genai_service.generate_marketing_message(
                customer_id=customer_id,
                customer_details=customer.model_dump(),
                product=top_rec.product_id.value,
                channel=execution_channel,
                tone="professional",
                recommendation_details={"propensity_score": top_rec.propensity_score}
            )
            generated_campaign_obj = GeneratedCampaign(
                channel=PreferredChannelEnum(execution_channel),
                headline=generated_copy.get("headline") or generated_copy.get("subject") or f"Personalized Offer: {prod_name}",
                opening=generated_copy.get("opening"),
                key_benefits=generated_copy.get("key_benefits") or [],
                value_statement=generated_copy.get("value_statement"),
                message_body=generated_copy.get("message") or f"Discover how {prod_name} fits your financial goals.",
                call_to_action=generated_copy.get("cta") or "Apply Now",
                image_url=generated_copy.get("image_url"),
                landing_page_url=generated_copy.get("landing_page_url"),
                cta_text=generated_copy.get("cta_text") or generated_copy.get("cta") or "Apply Now",
                original_channel=original_channel,
                execution_channel=execution_channel,
                fallback_applied=fallback_applied,
                fallback_reason=fallback_reason,
                call_handoff=generated_copy.get("call_handoff"),
                voice_strategy=generated_copy.get("voice_strategy"),
                approval_status=ApprovalStatusEnum.PENDING
            )

        # Output the complete IntegrationContract
        return IntegrationContract(
            contract_version="1.0.0",
            customer_id=customer_id,
            customer_profile=profile,
            customer_profile_segment=customer_profile_segment,
            campaign_angle=campaign_angle,
            recommendations=recommendations,
            conversion_probability=conversion_prob,
            priority_score=priority_score,
            campaign_context=campaign_context,
            generated_campaign=generated_campaign_obj,
            generated_at=datetime.now().astimezone().isoformat(),
            model_version=self.adapter.model.explain(features, "dummy").get("model_version", "mock-v1") if hasattr(self.adapter.model, "explain") else "mock-v1"
        )

# Instantiate the service
recommendation_service = RecommendationService()
