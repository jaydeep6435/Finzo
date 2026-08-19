"""Adapter between Finzo's ML/Channel Engine contract and the GenAI Pipeline."""

import logging
from typing import Dict, Any, Optional, Union
from app.services.product_service import product_service
from app.services.genai.schemas import (
    MarketingResponse,
    TargetCustomer,
    RecommendedProduct,
    ChannelStrategy,
    MarketingStrategy,
    CustomerMessage,
    CallHandoff,
    CallCustomerMessage,
    CampaignNotGenerated
)

logger = logging.getLogger(__name__)

INTERNAL_TO_CATALOG_ID = {
    "everyday_credit_card": "P001",
    "premium_rewards_credit_card": "P002",
    "quick_personal_loan": "P003",
    "dream_home_loan": "P004",
    "secure_fixed_deposit": "P005",
    "growth_mutual_fund_plan": "P006",
    "family_life_insurance": "P007",
    "premium_savings_account": "P008",
    "digital_first_savings_account": "P009",
    "two_wheeler_auto_loan": "P010",
}


class GenAIAdapter:
    """Handles product resolution, channel immutability enforcement, and call handoffs."""

    @staticmethod
    def resolve_product(product_id_or_name: str) -> Optional[Dict[str, Any]]:
        """Resolve any product ID, key, or name to full catalog information."""
        if not product_id_or_name:
            return None

        # 1. Direct catalog code (e.g. P001)
        prod = product_service.get_product_by_id(product_id_or_name)
        if prod:
            return prod.model_dump()

        # 2. Key mapping
        norm_key = str(product_id_or_name).strip().lower().replace("-", "_").replace(" ", "_")
        catalog_id = INTERNAL_TO_CATALOG_ID.get(norm_key)
        if catalog_id:
            prod = product_service.get_product_by_id(catalog_id)
            if prod:
                return prod.model_dump()

        # 3. Match by name in full catalog
        all_prods = product_service.get_all_products()
        for p in all_prods:
            if p.product_name.lower() == str(product_id_or_name).lower():
                return p.model_dump()
            if p.product_id.lower() == str(product_id_or_name).lower():
                return p.model_dump()

        return None

    @staticmethod
    def is_call_channel(channel: Optional[str]) -> bool:
        """Check if channel requires a voice call handoff instead of written text generation."""
        if not channel:
            return False
        return str(channel).strip().lower() in ("call", "ai_voice", "voice")

    @staticmethod
    def build_call_handoff(
        customer: Dict[str, Any],
        product: Dict[str, Any],
        *,
        recommended_call_period: Optional[str] = None,
        recommended_call_time: Optional[str] = None,
        reasons: Optional[list] = None,
    ) -> CallHandoff:
        """Build a personalized CallHandoff object for the Dograh/telephony layer."""
        product_name = product.get("product_name", "Financial Solution")
        category = product.get("category", "Banking Product")
        benefits = product.get("key_benefits", "")
        raw_benefits = [b.strip() for b in benefits.split(";") if b.strip()] if benefits else []
        default_benefits = [
            f"Tailored {category.lower()} solution",
            "Convenient digital account management",
            "Competitive rates with transparent terms"
        ]
        key_benefits = (raw_benefits + default_benefits)[:3]

        opening = "Hello! This is Finzo calling regarding your banking relationship. Do you have a brief moment to speak?"
        purpose = f"To introduce tailored options for our {product_name} that fit your financial goals."
        product_introduction = f"We are reaching out to introduce our {product_name}, designed to provide {key_benefits[0].lower()}."
        customer_relevance = f"Given your relationship with Finzo, the {product_name} provides flexible options aligned with your needs."
        if reasons:
            customer_relevance = f"We identified that {product_name} aligns well with your account profile."

        talking_points = [
            f"Highlight key features of {product_name}",
            f"Emphasize {key_benefits[0]} and {key_benefits[1]}",
            "Explain seamless digital onboarding"
        ]

        from app.services.genai.schemas import ObjectionHandlingItem
        objection_handling = [
            ObjectionHandlingItem(
                objection="I don't have time to talk right now.",
                response="I completely understand. May I send the key details to your verified email, or schedule a quick callback?"
            ),
            ObjectionHandlingItem(
                objection="I'm not interested in taking up a new product.",
                response="Understood, and there's absolutely no pressure. We simply wanted to ensure you're aware of options available to you."
            ),
            ObjectionHandlingItem(
                objection="Is there a long application process?",
                response="Not at all. The entire application is digital with minimal paperwork and fast processing."
            )
        ]

        closing = "Thank you very much for your time today. Have a great day!"
        call_to_action = f"Would you like us to share more information on {product_name} or help you check eligibility?"

        return CallHandoff(
            channel="Call",
            customer=customer,
            product=product,
            recommended_call_period=recommended_call_period,
            recommended_call_time=recommended_call_time,
            opening=opening,
            purpose=purpose,
            product_introduction=product_introduction,
            customer_relevance=customer_relevance,
            key_benefits=key_benefits,
            talking_points=talking_points,
            objection_handling=objection_handling,
            closing=closing,
            call_to_action=call_to_action,
            customer_message=CallCustomerMessage(
                channel="Call",
                message=f"{opening}\n\nPurpose: {purpose}\n\nProduct: {product_name}\n\nKey Benefits:\n" + "\n".join(f"• {b}" for b in key_benefits) + f"\n\nCTA: {call_to_action}",
                cta="Connect Call"
            )
        )

    @staticmethod
    def apply_channel_decision(
        strategy: MarketingResponse, recommended_channel: Optional[str]
    ) -> MarketingResponse:
        """Enforce the authoritative ML/Channel Engine decision on the strategy response."""
        if not recommended_channel:
            return strategy

        return strategy.model_copy(
            update={
                "channel_strategy": strategy.channel_strategy.model_copy(
                    update={"recommended_channel": recommended_channel}
                ),
                "customer_message": strategy.customer_message.model_copy(
                    update={"channel": recommended_channel}
                ),
            }
        )

    @staticmethod
    def mock_marketing_response(
        customer_id: str,
        segment: str,
        product: Dict[str, Any],
        channel: str,
        tone: str = "professional",
        reasons: Optional[list] = None
    ) -> MarketingResponse:
        """Deterministic mock response generator for offline/testing scenarios."""
        product_name = product.get("product_name", "Financial Solution")
        category = product.get("category", "Banking Product")
        description = product.get("short_description", product.get("description", ""))
        benefits = product.get("key_benefits", "")
        cta = product.get("cta", "Apply Now")

        raw_benefits = [b.strip() for b in benefits.split(";") if b.strip()] if benefits else []
        default_benefits = [
            f"Tailored {category.lower()} solution",
            "Convenient digital account management",
            "Competitive rates with transparent terms"
        ]
        
        # Ensure exactly 3 benefits
        key_benefits = (raw_benefits + default_benefits)[:3]

        is_sms = channel.lower() == "sms"
        is_email = channel.lower() == "email"

        if is_sms:
            subject = f"SMS Alert: {product_name}"
            headline = subject
            opening = f"Explore the {product_name}."
            value_statement = "Designed for your day-to-day convenience."
            message = f"Explore the {product_name} with {key_benefits[0]}. {cta}: Visit your nearest branch or apply online."
        elif is_email:
            subject = f"Simplify your finances with {product_name} ✨"
            headline = subject
            opening = f"Looking for a reliable way to support your financial goals with {product_name}?"
            value_statement = f"Take the next step in managing your financial growth with an option designed for your lifestyle."
            message = (
                f"{opening}\n\n"
                f"KEY BENEFITS\n"
                f"• {key_benefits[0]}\n"
                f"• {key_benefits[1]}\n"
                f"• {key_benefits[2]}\n\n"
                f"{value_statement}\n\n"
                f"{cta}"
            )
        else:
            subject = f"Your {product_name} Opportunity"
            headline = subject
            opening = f"Unlock new features with our {product_name}."
            value_statement = "Experience premium banking support."
            message = f"Unlock new features with our {product_name}. {key_benefits[0]}."

        target_reason = f"Customer belongs to {segment} segment with high affinity for {category}."
        if reasons:
            target_reason = "; ".join(str(r) for r in reasons)

        return MarketingResponse(
            target_customer=TargetCustomer(
                customer_id=customer_id,
                segment=str(segment),
                target_reason=target_reason
            ),
            recommended_product=RecommendedProduct(
                product_name=product_name,
                recommendation_reason=f"High propensity score for {product_name} based on verified transaction patterns.",
                eligibility_status="Pre-qualified"
            ),
            channel_strategy=ChannelStrategy(
                recommended_channel=channel,
                channel_reason=f"Optimal engagement via {channel} based on customer channel propensity metrics."
            ),
            marketing_strategy=MarketingStrategy(
                marketing_angle=f"Value-driven empowerment via {product_name}",
                key_message=f"Experience premium banking benefits with {product_name}.",
                offer="Special introductory rate and zero processing fee for qualified applications."
            ),
            customer_message=CustomerMessage(
                channel=channel,
                subject=subject,
                headline=headline,
                opening=opening,
                key_benefits=key_benefits,
                value_statement=value_statement,
                message=message,
                cta=cta
            )
        )
