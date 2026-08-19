from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional

class ProductResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    product_id: str = Field(..., description="Unique product identifier (e.g. P001)")
    product_name: str = Field(..., description="Name of the banking product")
    category: str = Field(..., description="Category (e.g. Credit Card, Savings Account, Loan)")
    short_description: str = Field(..., description="Brief description of the product")
    key_benefits: str = Field(..., description="Key benefits of the product")
    cta: str = Field(..., description="Call to action text (e.g., Apply Now, Explore Card)")
    cta_text: Optional[str] = Field(None, description="Alias or explicit CTA label")
    image_url: Optional[str] = Field(None, description="Public HTTPS or static product image URL")
    landing_page_url: Optional[str] = Field(None, description="Authoritative landing page destination URL")
    
    # Optional fields from catalog to maintain extensibility
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    min_income: Optional[float] = None
    min_credit_score: Optional[int] = None
    min_balance: Optional[float] = None
    eligibility_notes: Optional[str] = None
    risk_level: Optional[str] = None
    minimum_investment: Optional[float] = None
    available_channels: Optional[str] = None
    recommended_tone: Optional[str] = None
    offer_types: Optional[str] = None
