from pydantic import BaseModel, Field
from typing import Any, Dict, Literal, Optional, List, Union
from datetime import datetime


class TargetCustomer(BaseModel):
    customer_id: str
    segment: Union[str, int]
    target_reason: str


class RecommendedProduct(BaseModel):
    product_name: str
    recommendation_reason: str
    eligibility_status: str


class ChannelStrategy(BaseModel):
    recommended_channel: str
    channel_reason: str


class MarketingStrategy(BaseModel):
    marketing_angle: str
    key_message: str
    offer: str


class CustomerMessage(BaseModel):
    channel: str
    subject: str
    headline: Optional[str] = None
    opening: Optional[str] = None
    key_benefits: List[str] = Field(default_factory=list, description="Exactly 3 concise benefit bullets")
    value_statement: Optional[str] = None
    message: str = Field(..., description="Complete compiled customer message")
    cta: str


class MarketingResponse(BaseModel):
    target_customer: TargetCustomer
    recommended_product: RecommendedProduct
    channel_strategy: ChannelStrategy
    marketing_strategy: MarketingStrategy
    customer_message: CustomerMessage


class ObjectionHandlingItem(BaseModel):
    objection: str = Field(..., description="Customer concern or hesitation")
    response: str = Field(..., description="Professional, empathetic response")


class VoiceStrategy(BaseModel):
    opening: str = Field(..., description="Natural opening greeting and context check")
    purpose: str = Field(..., description="Core purpose of the conversation")
    product_introduction: str = Field(..., description="Conversational introduction to the product")
    customer_relevance: str = Field(..., description="Why this product is relevant for the customer")
    key_benefits: List[str] = Field(default_factory=list, description="Top verified product benefits")
    talking_points: List[str] = Field(default_factory=list, description="Key talking points for the conversational flow")
    objection_handling: List[ObjectionHandlingItem] = Field(default_factory=list, description="Prepared answers to common objections")
    closing: str = Field(..., description="Polite closing or next step invitation")
    call_to_action: str = Field(..., description="Clear, conversational call to action")


class VoiceStrategyResponse(BaseModel):
    """Clean typed schema for Gemini LLM voice strategy generation."""
    channel: str = Field(default="Call", description="Must be Call")
    opening: str = Field(..., description="Natural opening greeting and context check")
    purpose: str = Field(..., description="Core purpose of the conversation")
    product_introduction: str = Field(..., description="Conversational introduction to the product")
    customer_relevance: str = Field(..., description="Why this product is relevant for the customer")
    key_benefits: List[str] = Field(default_factory=list, description="Exactly 3 concise verified product benefits")
    talking_points: List[str] = Field(default_factory=list, description="Key talking points for the conversational flow")
    objection_handling: List[ObjectionHandlingItem] = Field(default_factory=list, description="Prepared answers to common objections")
    closing: str = Field(..., description="Polite closing or next step invitation")
    call_to_action: str = Field(..., description="Clear, conversational call to action")


class CallCustomerMessage(BaseModel):
    """Customer-facing voice message summary."""
    channel: Literal["Call", "ai_voice"] = "Call"
    message: str = ""
    cta: str = "Connect Call"


class CallHandoff(BaseModel):
    """Structured voice strategy payload for Dograh AI Agent."""
    channel: Literal["Call", "ai_voice"] = "Call"
    customer: Dict[str, Any] = Field(default_factory=dict)
    product: Dict[str, Any] = Field(default_factory=dict)
    recommended_call_period: Optional[str] = None
    recommended_call_time: Optional[str] = None

    # Comprehensive voice strategy fields
    opening: str = Field(..., description="Natural greeting and permission to talk")
    purpose: str = Field(..., description="Clear purpose of the outreach")
    product_introduction: str = Field(..., description="Conversational product introduction")
    customer_relevance: str = Field(..., description="Relevance to customer profile")
    key_benefits: List[str] = Field(default_factory=list, description="Exactly 3 concise verified benefits")
    talking_points: List[str] = Field(default_factory=list, description="2-3 key talking points")
    objection_handling: List[ObjectionHandlingItem] = Field(default_factory=list, description="Natural objection responses")
    closing: str = Field(..., description="Respectful closing statement")
    call_to_action: str = Field(..., description="Actionable next step")
    customer_message: CallCustomerMessage = Field(default_factory=CallCustomerMessage)

    def to_voice_strategy_dict(self) -> Dict[str, Any]:
        """Format as voice_strategy dictionary for Dograh initial_context."""
        return {
            "opening": self.opening,
            "purpose": self.purpose,
            "product_introduction": self.product_introduction,
            "customer_relevance": self.customer_relevance,
            "key_benefits": self.key_benefits,
            "talking_points": self.talking_points,
            "objection_handling": [
                item.model_dump() if hasattr(item, "model_dump") else item
                for item in self.objection_handling
            ],
            "closing": self.closing,
            "call_to_action": self.call_to_action,
            "recommended_call_period": self.recommended_call_period,
            "recommended_call_time": self.recommended_call_time,
        }


class CampaignNotGenerated(BaseModel):
    """Structured response when the ML model supplies no eligible product."""
    campaign_status: Literal["not_generated"] = "not_generated"
    reason: str

