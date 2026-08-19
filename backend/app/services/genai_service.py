import json
import logging
from typing import Dict, Any, Optional, Union
from collections import OrderedDict

from app.config import settings
from app.services.genai import (
    MarketingResponse,
    TargetCustomer,
    RecommendedProduct,
    ChannelStrategy,
    MarketingStrategy,
    CustomerMessage,
    CallHandoff,
    CallCustomerMessage,
    VoiceStrategyResponse,
    CampaignNotGenerated,
    SYSTEM_PROMPT,
    VOICE_SYSTEM_PROMPT,
    build_user_prompt,
    SimpleGuardrailValidator,
    GuardrailValidationError,
    GenAIAdapter,
)

logger = logging.getLogger(__name__)

# Expose mapping for external services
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


def resolve_product_from_catalog(product_id_or_name: str) -> Optional[Dict[str, Any]]:
    """Helper preserving legacy product resolution function signature."""
    return GenAIAdapter.resolve_product(product_id_or_name)


def build_genai_context(
    customer_id: str,
    customer_details: Dict[str, Any],
    product_id: str,
    product_catalog: Optional[Dict[str, Any]],
    channel: str,
    tone: str,
    recommendation_details: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build the canonical GenAI context object sent for personalization."""
    safe_customer = {
        "customer_id": customer_id,
        "segment": customer_details.get("segment", "General"),
        "city": customer_details.get("city", ""),
        "occupation": customer_details.get("occupation", ""),
        "tenure_months": customer_details.get("tenure", 0),
        "digital_engagement": customer_details.get("digital_engagement", 0),
        "existing_products": customer_details.get("existing_products", []),
    }

    product_context = {}
    if product_catalog:
        product_context = {
            "product_id": product_catalog.get("product_id", product_id),
            "product_name": product_catalog.get("product_name", product_id),
            "category": product_catalog.get("category", ""),
            "description": product_catalog.get("short_description", ""),
            "key_benefits": product_catalog.get("key_benefits", ""),
            "cta": product_catalog.get("cta", "Learn More"),
            "eligibility_notes": product_catalog.get("eligibility_notes", ""),
        }
    else:
        product_context = {
            "product_id": product_id,
            "product_name": product_id,
            "category": "Banking Product",
            "description": "",
            "key_benefits": "",
            "cta": "Learn More",
        }

    channel_context = {
        "recommended_channel": channel,
        "channel_reason": "Determined by Channel Engine based on customer segment and conversion rate analysis.",
    }

    rec_context = recommendation_details or {}

    return {
        "customer": safe_customer,
        "product": product_context,
        "channel": channel_context,
        "recommendation": rec_context,
        "tone": tone,
    }


class GenAIService:
    """
    GenAI service for marketing campaign strategy and copy generation.
    Enforces strict ML authority, channel immutability, 10-product catalog resolution,
    and deterministic guardrail validation.
    """

    def __init__(self, cache_size: int = 100):
        self.cache = OrderedDict()
        self.cache_size = cache_size
        self.client = None
        self.model_name = settings.GEMINI_MODEL
        self.guardrails = SimpleGuardrailValidator()
        self.adapter = GenAIAdapter()

        api_key = settings.GEMINI_API_KEY or settings.GENAI_API_KEY
        if api_key and api_key != "mock-key-for-now":
            try:
                from google import genai
                from google.genai import types
                self.client = genai.Client(api_key=api_key)
                self.types = types
                logger.info("Successfully initialized Gemini API Client for GenAI Service.")
            except ImportError as e:
                logger.error(f"Google GenAI SDK is not installed: {e}")
        else:
            logger.warning("GEMINI_API_KEY is not set. GenAIService will use verified template fallback.")

    def _get_cache_key(self, segment: str, product: str, channel: str, tone: str) -> str:
        return f"{segment}|{product}|{channel}|{tone}"

    def _add_to_cache(self, key: str, value: Dict[str, Any]):
        self.cache[key] = value
        self.cache.move_to_end(key)
        if len(self.cache) > self.cache_size:
            self.cache.popitem(last=False)

    def _get_from_cache(self, key: str) -> Optional[Dict[str, Any]]:
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        return None

    def generate_strategy(
        self,
        customer: Dict[str, Any],
        ml_result: Dict[str, Any],
        product: Dict[str, Any]
    ) -> Union[MarketingResponse, CallHandoff, CampaignNotGenerated]:
        """
        Generate structured MarketingResponse or CallHandoff based on ML recommendation.
        If channel is Call / ai_voice, text generation is bypassed in favor of a CallHandoff payload.
        """
        recommended_channel = ml_result.get("recommended_channel", "email")

        # 1. Voice Channel Strategy Generation (Gemini with VOICE_SYSTEM_PROMPT or Fallback)
        if self.adapter.is_call_channel(recommended_channel):
            logger.info(f"Channel is '{recommended_channel}'. Generating personalized CallHandoff voice strategy.")
            prompt_content = build_user_prompt(customer, ml_result, product)

            if self.client:
                models_to_try = [self.model_name, "gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-flash-latest"]
                seen_models = set()
                ordered_models = [m for m in models_to_try if m and not (m in seen_models or seen_models.add(m))]

                for model_candidate in ordered_models:
                    try:
                        config = self.types.GenerateContentConfig(
                            system_instruction=VOICE_SYSTEM_PROMPT,
                            response_mime_type="application/json",
                            response_schema=VoiceStrategyResponse,
                            temperature=0.2,
                        )
                        response = self.client.models.generate_content(
                            model=model_candidate,
                            contents=prompt_content,
                            config=config
                        )
                        if response.text:
                            vs_resp = VoiceStrategyResponse.model_validate_json(response.text)
                            call_handoff = CallHandoff(
                                channel="Call",
                                customer=customer,
                                product=product,
                                recommended_call_period=ml_result.get("recommended_call_period"),
                                recommended_call_time=ml_result.get("recommended_call_time"),
                                opening=vs_resp.opening,
                                purpose=vs_resp.purpose,
                                product_introduction=vs_resp.product_introduction,
                                customer_relevance=vs_resp.customer_relevance,
                                key_benefits=vs_resp.key_benefits,
                                talking_points=vs_resp.talking_points,
                                objection_handling=vs_resp.objection_handling,
                                closing=vs_resp.closing,
                                call_to_action=vs_resp.call_to_action,
                                customer_message=CallCustomerMessage(
                                    channel="Call",
                                    message=f"{vs_resp.opening}\n\nPurpose: {vs_resp.purpose}\n\nProduct: {product.get('product_name')}\n\nKey Benefits:\n" + "\n".join(f"• {b}" for b in vs_resp.key_benefits) + f"\n\nCTA: {vs_resp.call_to_action}",
                                    cta="Connect Call"
                                )
                            )
                            logger.info(f"Successfully generated voice strategy with model '{model_candidate}'")
                            return call_handoff
                    except Exception as e:
                        logger.warning(f"Gemini voice generation with '{model_candidate}' encountered issue: {e}. Trying next...")

            return self.adapter.build_call_handoff(
                customer=customer,
                product=product,
                recommended_call_period=ml_result.get("recommended_call_period"),
                recommended_call_time=ml_result.get("recommended_call_time"),
                reasons=ml_result.get("reasons", [])
            )

        # 2. Build user prompt for Written Channels (Email/SMS)
        prompt_content = build_user_prompt(customer, ml_result, product)

        # 3. Call Gemini API if configured
        if self.client:
            models_to_try = [self.model_name, "gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-flash-latest"]
            # Deduplicate while preserving order
            seen_models = set()
            ordered_models = [m for m in models_to_try if m and not (m in seen_models or seen_models.add(m))]

            for model_candidate in ordered_models:
                try:
                    config = self.types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        response_mime_type="application/json",
                        response_schema=MarketingResponse,
                        temperature=0.2,
                    )
                    response = self.client.models.generate_content(
                        model=model_candidate,
                        contents=prompt_content,
                        config=config
                    )
                    if response.text:
                        strategy = MarketingResponse.model_validate_json(response.text)
                        # Enforce channel immutability
                        strategy = self.adapter.apply_channel_decision(strategy, recommended_channel)
                        # Add emoji if missing
                        strategy = self.guardrails.ensure_customer_emoji(
                            strategy, product_name=product.get("product_name", "")
                        )
                        # Validate against guardrails
                        self.guardrails.validate(
                            strategy,
                            product_name=product.get("product_name", ""),
                            recommended_channel=recommended_channel
                        )
                        logger.info(f"Successfully generated campaign with model '{model_candidate}'")
                        return strategy
                except Exception as e:
                    logger.warning(f"Gemini generation with '{model_candidate}' encountered issue: {e}. Trying next...")

        # 4. Fallback mock generation
        mock_resp = self.adapter.mock_marketing_response(
            customer_id=customer.get("customer_id", "Unknown"),
            segment=customer.get("segment", "General"),
            product=product,
            channel=recommended_channel,
            tone=ml_result.get("tone", "professional"),
            reasons=ml_result.get("reasons", [])
        )
        return self.adapter.apply_channel_decision(mock_resp, recommended_channel)

    def generate_marketing_message(
        self,
        customer_id: str,
        customer_details: Dict[str, Any],
        product: str,
        channel: str,
        tone: str,
        recommendation_details: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Generate a personalized marketing message dict (for campaign service compatibility).
        Enforces channel immutability, catalog product resolution, and caching.
        """
        # Step 1: Resolve product from catalog
        product_catalog = self.adapter.resolve_product(product)
        if not product_catalog:
            product_catalog = {
                "product_id": product,
                "product_name": product.replace("_", " ").title(),
                "category": "Banking Product",
                "short_description": "Banking solution customized for your needs.",
                "key_benefits": "Competitive rates; digital onboarding; rewards",
                "cta": "Apply Now",
            }

        product_name = product_catalog["product_name"]
        segment = customer_details.get("segment", "General")
        cache_key = self._get_cache_key(str(segment), product, channel, tone)

        cached = self._get_from_cache(cache_key)
        if cached:
            logger.info(f"Returning cached GenAI result for {cache_key}")
            return cached

        # Step 2: Build normalized structures
        customer_dict = {
            "customer_id": customer_id,
            "segment": segment,
            "city": customer_details.get("city", ""),
            "occupation": customer_details.get("occupation", ""),
            "tenure": customer_details.get("tenure", customer_details.get("tenure_months", 0)),
            "monthly_income": customer_details.get("monthly_income", customer_details.get("income")),
            "account_balance": customer_details.get("account_balance", customer_details.get("balance")),
            "existing_products": customer_details.get("existing_products", []),
            "digital_engagement": customer_details.get("digital_engagement", customer_details.get("digital_usage_score", 0)),
        }

        rec_details = recommendation_details or {}
        ml_result = {
            "product_id": product_catalog["product_id"],
            "product_name": product_name,
            "recommended_channel": channel,
            "tone": tone,
            "reasons": rec_details.get("reasons", [f"High propensity for {product_name}"]),
            "recommended_call_period": rec_details.get("recommended_call_period"),
            "recommended_call_time": rec_details.get("recommended_call_time"),
            "sms_conversion_rate": rec_details.get("sms_conversion_rate"),
            "email_conversion_rate": rec_details.get("email_conversion_rate"),
        }

        # Step 3: Run pipeline
        res = self.generate_strategy(customer_dict, ml_result, product_catalog)

        # Step 4: Format response dict for Finzo Campaign Service
        if isinstance(res, CallHandoff):
            voice_strategy_dict = res.to_voice_strategy_dict()
            msg_text = (
                f"{res.opening}\n\n"
                f"Purpose: {res.purpose}\n\n"
                f"Product Introduction: {res.product_introduction}\n\n"
                f"Customer Relevance: {res.customer_relevance}\n\n"
                f"Key Benefits:\n" + "\n".join(f"• {b}" for b in res.key_benefits) + "\n\n"
                f"Closing: {res.closing}\n\n"
                f"CTA: {res.call_to_action}"
            )
            final_response = {
                "customer_id": customer_id,
                "product_name": product_name,
                "subject": f"Call Strategy: {product_name}",
                "headline": f"Voice Strategy: {product_name}",
                "opening": res.opening,
                "key_benefits": res.key_benefits,
                "value_statement": res.customer_relevance,
                "cta": res.call_to_action,
                "message": msg_text,
                "reason": f"Customer targeted for {product_name} via AI Voice conversation.",
                "channel": channel,
                "call_handoff": res.model_dump(),
                "voice_strategy": voice_strategy_dict,
                "genai_context": build_genai_context(
                    customer_id, customer_details, product, product_catalog, channel, tone, recommendation_details
                ),
            }
        elif isinstance(res, MarketingResponse):
            cta = res.customer_message.cta or product_catalog.get("cta", "Apply Now")
            msg_text = res.customer_message.message
            headline = res.customer_message.headline or res.customer_message.subject
            opening = res.customer_message.opening
            key_benefits = res.customer_message.key_benefits or []
            value_statement = res.customer_message.value_statement

            # If message doesn't have the clean structured layout, assemble it cleanly
            if not msg_text or "KEY BENEFITS" not in msg_text:
                bullets_text = "\n".join(f"• {b}" for b in key_benefits) if key_benefits else ""
                parts = []
                if opening:
                    parts.append(opening)
                if bullets_text:
                    parts.append(f"KEY BENEFITS\n{bullets_text}")
                if value_statement:
                    parts.append(value_statement)
                if cta and cta not in parts[-1] if parts else True:
                    parts.append(cta)
                if parts:
                    msg_text = "\n\n".join(parts)

            final_response = {
                "customer_id": customer_id,
                "product_name": product_name,
                "product_id": product_catalog.get("product_id"),
                "subject": res.customer_message.subject,
                "headline": headline,
                "opening": opening,
                "key_benefits": key_benefits,
                "value_statement": value_statement,
                "cta": cta,
                "cta_text": cta,
                "image_url": product_catalog.get("image_url"),
                "landing_page_url": product_catalog.get("landing_page_url"),
                "message": msg_text,
                "reason": res.recommended_product.recommendation_reason,
                "channel": channel,  # Strict channel immutability
                "genai_context": build_genai_context(
                    customer_id, customer_details, product, product_catalog, channel, tone, recommendation_details
                ),
            }
        else:
            final_response = {
                "customer_id": customer_id,
                "product_name": product_name,
                "product_id": product_catalog.get("product_id"),
                "subject": f"Notice: {product_name}",
                "message": f"Explore options for {product_name}.",
                "image_url": product_catalog.get("image_url") if channel.lower() not in ("call", "ai_voice") else None,
                "landing_page_url": product_catalog.get("landing_page_url"),
                "cta": product_catalog.get("cta", "Apply Now"),
                "cta_text": product_catalog.get("cta", "Apply Now"),
                "reason": "Recommendation review required.",
                "channel": channel,
                "genai_context": build_genai_context(
                    customer_id, customer_details, product, product_catalog, channel, tone, recommendation_details
                ),
            }

        self._add_to_cache(cache_key, final_response)
        return final_response


genai_service = GenAIService()
