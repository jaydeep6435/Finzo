from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import List, Optional, Dict, Any
from enum import Enum

class ProductIDEnum(str, Enum):
    EVERYDAY_CREDIT_CARD = "everyday_credit_card"
    PREMIUM_REWARDS_CREDIT_CARD = "premium_rewards_credit_card"
    QUICK_PERSONAL_LOAN = "quick_personal_loan"
    DREAM_HOME_LOAN = "dream_home_loan"
    SECURE_FIXED_DEPOSIT = "secure_fixed_deposit"
    GROWTH_MUTUAL_FUND_PLAN = "growth_mutual_fund_plan"
    FAMILY_LIFE_INSURANCE = "family_life_insurance"
    PREMIUM_SAVINGS_ACCOUNT = "premium_savings_account"
    DIGITAL_FIRST_SAVINGS_ACCOUNT = "digital_first_savings_account"
    TWO_WHEELER_AUTO_LOAN = "two_wheeler_auto_loan"

class ProfileNameEnum(str, Enum):
    HIGH_INCOME = "High Income"
    HIGH_INVESTMENT_SPEND = "High Investment Spend"
    HIGH_RECENCY = "High Recency"
    LOW_CREDIT_SCORE = "Low Credit Score"
    LOW_INVESTMENT_SPEND = "Low Investment Spend"
    LOW_SAVINGS_BEHAVIOR = "Low Savings Behavior"
    LOW_SPEND_VALUE = "Low Spend Value"
    LOW_TENURE = "Low Tenure"

class CampaignAngleNameEnum(str, Enum):
    DIGITALLY_ENGAGED = "Digitally Engaged"
    HIGH_VALUE_CUSTOMERS = "High-Value Customers"
    INVESTMENT_ORIENTED = "Investment-Oriented"
    LOAN_ORIENTED = "Loan-Oriented"
    REGULAR_BANKING_CUSTOMERS = "Regular Banking Customers"
    YOUNG_PROFESSIONALS = "Young Professionals"

class PreferredChannelEnum(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    WHATSAPP = "whatsapp"
    IN_APP = "in_app"
    AI_VOICE = "ai_voice"
    CALL = "call"

class ModelUsedEnum(str, Enum):
    XGBOOST = "xgboost"
    LIGHTGBM = "lightgbm"
    RANDOM_FOREST = "random_forest"

class ApprovalStatusEnum(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class CustomerProfile(BaseModel):
    model_config = ConfigDict(extra="allow")

    customer_id: Optional[str] = Field(None, description="Customer ID")
    age: Optional[int] = Field(None, description="Customer age")
    gender: Optional[str] = Field("Male", description="Customer gender")
    city: str = Field(..., description="Customer city name")
    occupation: str = Field(..., description="Customer occupation status")
    tenure: int = Field(..., description="Customer tenure in months")
    monthly_income: Optional[float] = Field(None, description="Monthly income in INR")
    income: Optional[float] = Field(None, description="Monthly income alias")
    account_balance: Optional[float] = Field(None, description="Account balance in INR")
    balance: Optional[float] = Field(None, description="Account balance alias")
    monthly_expenses: Optional[float] = Field(None, description="Monthly expenses in INR")
    savings_amount: Optional[float] = Field(None, description="Savings amount in INR")
    credit_score: Optional[int] = Field(None, description="Credit score value")
    monthly_transactions: Optional[int] = Field(None, description="Monthly transaction count")
    avg_transaction_amount: Optional[float] = Field(None, description="Avg transaction amount in INR")
    upi_transactions: Optional[int] = Field(None, description="UPI percentage")
    online_transactions: Optional[int] = Field(None, description="Online percentage")
    cash_transactions: Optional[int] = Field(None, description="Cash percentage")
    has_savings_account: bool = Field(True, description="Has savings account")
    has_credit_card: bool = Field(False, description="Has credit card")
    has_personal_loan: bool = Field(False, description="Has personal loan")
    has_home_loan: bool = Field(False, description="Has home loan")
    has_fd: bool = Field(False, description="Has fixed deposit")
    has_insurance: bool = Field(False, description="Has insurance")
    has_investment: bool = Field(False, description="Has investment")
    rfm_score: float = Field(..., description="Customer RFM score value")
    digital_engagement: float = Field(..., description="Digital engagement score indicator")
    existing_products: List[str] = Field(default_factory=list, description="List of product IDs currently owned")
    has_raw_financials: bool = Field(True, description="Flag indicating whether raw financial data was resolved")
    email: Optional[str] = Field(None, description="Synthetic display email")
    phone: Optional[str] = Field(None, description="Synthetic display phone")

class CustomerProfileSegment(BaseModel):
    cluster_id: int = Field(..., description="K-Means cluster ID between 0 and 7", ge=0, le=7)
    profile_name: ProfileNameEnum = Field(..., description="Named profile segment")

class CampaignAngle(BaseModel):
    angle_name: CampaignAngleNameEnum = Field(..., description="Targeting frame for the campaign")
    historical_conversion_rate: float = Field(..., description="Historical campaign conversion rate", ge=0.0, le=1.0)

class RecommendationItem(BaseModel):
    product_id: ProductIDEnum = Field(..., description="Unique product identifier")
    product_name: Optional[str] = Field(None, description="Human readable product name")
    model_used: ModelUsedEnum = Field(..., description="Winning model for this product selection")
    propensity_score: float = Field(..., description="Propensity probability score", ge=0.0, le=1.0)
    threshold: float = Field(..., description="Product-specific threshold value", ge=0.0, le=1.0)
    passed_threshold: bool = Field(..., description="True if propensity score is greater than or equal to threshold")
    eligible: bool = Field(..., description="Eligibility validation status")
    age_segment_available: bool = Field(..., description="True if age segment details are present")
    reasons: List[str] = Field(default_factory=list, description="SHAP drivers for recommendations")
    rank: int = Field(..., description="Rank priority index", ge=1)
    recommended_channel: Optional[str] = Field(None, description="Recommended delivery channel (email or sms)")

class CampaignContext(BaseModel):
    preferred_channel: PreferredChannelEnum = Field(..., description="Delivery channel for GenAI copy")
    tone: str = Field(..., description="Copywriting tone")
    objective: str = Field(..., description="Objective of the marketing message")

class GeneratedCampaign(BaseModel):
    channel: PreferredChannelEnum = Field(..., description="Communication channel copy is generated for")
    headline: str = Field(..., description="Subject line or header text")
    opening: Optional[str] = Field(None, description="Personalized opening sentence")
    key_benefits: List[str] = Field(default_factory=list, description="Concise key benefit bullets")
    value_statement: Optional[str] = Field(None, description="Value connection statement")
    message_body: str = Field(..., description="Generated message body text")
    call_to_action: str = Field(..., description="CTA text")
    image_url: Optional[str] = Field(None, description="Deterministic public product image URL for email/preview")
    landing_page_url: Optional[str] = Field(None, description="Deterministic product landing page destination URL")
    cta_text: Optional[str] = Field(None, description="CTA label")
    original_channel: Optional[str] = Field(None, description="Original channel chosen by ML before fallback")
    execution_channel: Optional[str] = Field(None, description="Actual channel selected for dispatch")
    fallback_applied: Optional[bool] = Field(False, description="Whether fallback was applied")
    fallback_reason: Optional[str] = Field(None, description="Reason for fallback")
    call_handoff: Optional[dict] = Field(None, description="Structured call handoff payload if voice channel")
    voice_strategy: Optional[dict] = Field(None, description="Structured voice strategy dictionary for Dograh")
    approval_status: ApprovalStatusEnum = Field(default=ApprovalStatusEnum.PENDING, description="Marketing review status")

class IntegrationContract(BaseModel):
    contract_version: str = Field(..., description="Schema contract version identifier")
    customer_id: str = Field(..., description="Unique customer identifier")
    customer_profile: CustomerProfile = Field(..., description="Demographics and metadata snapshot")
    customer_profile_segment: CustomerProfileSegment = Field(..., description="Assigned profile segments")
    campaign_angle: CampaignAngle = Field(..., description="Campaign targeting strategy parameters")
    recommendations: List[RecommendationItem] = Field(..., description="Ranked list of recommended items")
    conversion_probability: float = Field(..., description="Calibrated conversion likelihood for top rank recommendation", ge=0.0, le=1.0)
    priority_score: float = Field(..., description="Priority index for sorting dashboard lists", ge=0.0)
    campaign_context: CampaignContext = Field(..., description="Copywriting constraints for copy generation")
    generated_campaign: Optional[GeneratedCampaign] = Field(None, description="Output from GenAI copywriter (nullable)")
    generated_at: str = Field(..., description="ISO 8601 date-time timestamp")
    model_version: str = Field(..., description="Overall model version identifier")

class ExplanationContract(BaseModel):
    product: ProductIDEnum = Field(..., description="Target product ID for driver explanation")
    score: float = Field(..., description="Calibrated propensity/explanation score", ge=0.0, le=1.0)
    key_factors: List[str] = Field(default_factory=list, description="List of SHAP driver strings")

