from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any

class MLInputContract(BaseModel):
    customer_id: str = Field(..., description="Unique customer identifier")
    features: Dict[str, Any] = Field(..., description="Customer demographic and behavioral feature values (extensible)")
    segment: Optional[str] = Field(None, description="Current segment assigned to the customer (if any)")

class RecommendationPrediction(BaseModel):
    product: str = Field(..., description="Recommended banking product name")
    probability: float = Field(..., description="Propensity probability score", ge=0.0, le=1.0)
    rank: int = Field(..., description="Rank priority (1 being highest)", ge=1)

    @field_validator("product")
    @classmethod
    def validate_product_non_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Product name cannot be empty")
        return v

class MLOutputContract(BaseModel):
    customer_id: str = Field(..., description="Unique customer identifier")
    recommendations: List[RecommendationPrediction] = Field(..., description="List of product propensity predictions")
    model_version: str = Field(..., description="Version identifier of the prediction model used")

class SegmentOutputContract(BaseModel):
    customer_id: str = Field(..., description="Unique customer identifier")
    segment_id: Optional[int] = Field(None, description="Segment index ID")
    segment_name: Optional[str] = Field(None, description="Named description of the customer cluster")

class ExplanationContract(BaseModel):
    product: str = Field(..., description="Product name")
    score: float = Field(..., description="Score propensity value for reference", ge=0.0, le=1.0)
    key_factors: List[str] = Field(..., description="Drivers or factors contributing to recommendation")

    @field_validator("product")
    @classmethod
    def validate_product_non_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Product name cannot be empty")
        return v
