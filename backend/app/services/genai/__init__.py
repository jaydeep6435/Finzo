"""GenAI Personalization Package for Finzo."""

from app.services.genai.schemas import (
    MarketingResponse,
    TargetCustomer,
    RecommendedProduct,
    ChannelStrategy,
    MarketingStrategy,
    CustomerMessage,
    CallHandoff,
    CallCustomerMessage,
    VoiceStrategyResponse,
    CampaignNotGenerated
)
from app.services.genai.prompt import SYSTEM_PROMPT, VOICE_SYSTEM_PROMPT, build_user_prompt
from app.services.genai.guardrails import SimpleGuardrailValidator, GuardrailValidationError
from app.services.genai.adapter import GenAIAdapter

__all__ = [
    "MarketingResponse",
    "TargetCustomer",
    "RecommendedProduct",
    "ChannelStrategy",
    "MarketingStrategy",
    "CustomerMessage",
    "CallHandoff",
    "CallCustomerMessage",
    "CampaignNotGenerated",
    "SYSTEM_PROMPT",
    "VOICE_SYSTEM_PROMPT",
    "build_user_prompt",
    "SimpleGuardrailValidator",
    "GuardrailValidationError",
    "GenAIAdapter",
]
