from pydantic import BaseModel, Field
from typing import List, Optional

class RecommendationItem(BaseModel):
    product: str = Field(..., description="Recommended banking product name")
    probability: float = Field(..., description="Propensity score probability between 0 and 1")
    rank: int = Field(..., description="Rank of recommendation (1 being highest)")

class CustomerRecommendationsResponse(BaseModel):
    customer_id: str = Field(..., description="Unique customer identifier")
    recommendations: List[RecommendationItem] = Field(..., description="List of recommendations")
    model_version: Optional[str] = Field(None, description="Optional version identifier of the model used")

class RecommendationExplanationResponse(BaseModel):
    customer_id: str = Field(..., description="Unique customer identifier")
    product: str = Field(..., description="Product name for explanation")
    score: float = Field(..., description="Recommendation confidence/propensity score")
    key_factors: List[str] = Field(..., description="Key features or factors influencing the recommendation")
