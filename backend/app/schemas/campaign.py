from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class CampaignStatus(str, Enum):
    DRAFT = "draft"
    EDITED = "edited"
    APPROVED = "approved"
    REJECTED = "rejected"
    GENERATED = "generated"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    BLOCKED = "blocked"
    DRY_RUN = "dry_run"

class CampaignGenerateRequest(BaseModel):
    customer_id: str = Field(..., description="Unique customer identifier")
    product: str = Field(..., description="Target banking product ID")
    channel: str = Field(..., description="Preferred communication channel (email, sms)")
    tone: str = Field(..., description="Tone for copy generation (e.g., professional, friendly, premium)")
    original_channel: Optional[str] = Field(None, description="Original channel chosen by ML before fallback")
    execution_channel: Optional[str] = Field(None, description="Actual channel selected for dispatch")
    fallback_applied: Optional[bool] = Field(False, description="Whether fallback was applied")
    fallback_reason: Optional[str] = Field(None, description="Reason for fallback")

class CampaignUpdateRequest(BaseModel):
    subject: Optional[str] = Field(None, description="Updated subject line of the message")
    message: Optional[str] = Field(None, description="Updated body text of the message")

class CampaignResponse(BaseModel):
    campaign_id: str = Field(..., description="Unique campaign instance identifier")
    customer_id: str = Field(..., description="Unique customer identifier")
    product: str = Field(..., description="Target banking product ID")
    product_name: Optional[str] = Field(None, description="Resolved product name from catalog")
    channel: str = Field(..., description="Communication channel used")
    original_channel: Optional[str] = Field(None, description="Original channel chosen by ML before fallback")
    execution_channel: Optional[str] = Field(None, description="Actual channel selected for dispatch")
    fallback_applied: Optional[bool] = Field(False, description="Whether fallback was applied")
    fallback_reason: Optional[str] = Field(None, description="Reason for fallback")
    tone: str = Field(..., description="Tone utilized for copy generation")
    subject: str = Field(..., description="Generated subject line")
    message: str = Field(..., description="Generated body copy")
    reason: str = Field(..., description="Brief reason/rationale for recommending this product to this customer")
    image_url: Optional[str] = Field(None, description="Product image URL for email/preview")
    landing_page_url: Optional[str] = Field(None, description="Product landing page URL")
    cta_text: Optional[str] = Field(None, description="Product call to action label")
    call_handoff: Optional[dict] = Field(None, description="Structured call handoff payload if voice channel")
    voice_strategy: Optional[dict] = Field(None, description="Structured voice strategy dictionary for Dograh")
    status: CampaignStatus = Field(..., description="Current lifecycle status of the campaign")

class CohortCampaignRequest(BaseModel):
    segment_id: Optional[int] = Field(None, description="Cluster segment ID (e.g. 0 to 7)")
    segment_name: Optional[str] = Field(None, description="Cluster segment name")
    product_id: str = Field(..., description="Target banking product ID or key")
    channel: str = Field(..., description="Target communication channel (email, sms)")
    tone: str = Field("professional", description="Tone utilized for copy generation")
    is_demo_only: bool = Field(True, description="Limit dispatch to allowed demo customers")
    dispatch_mode: str = Field("automated", description="Dispatch mode (automated vs manual) to control duplicate protection")

from typing import List

class DeliveryResultItem(BaseModel):
    customer_id: str
    execution_channel: str
    provider: str
    status: str
    provider_message_id: str
    campaign_id: Optional[str] = None
    error: Optional[str] = None

class CohortCampaignResponse(BaseModel):
    cohort_key: str
    target_count: int
    generated_count: int = 0
    dispatched_count: int = 0
    failed_count: int = 0
    generated_campaigns: List[CampaignResponse] = []
    delivery_results: List[DeliveryResultItem] = []
    status: str
    message: str
