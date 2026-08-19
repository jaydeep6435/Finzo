from fastapi import APIRouter, HTTPException, status
from app.schemas.recommendation import CustomerRecommendationsResponse, RecommendationExplanationResponse
from app.services.recommendation_service import recommendation_service

router = APIRouter(prefix="/customers", tags=["Recommendations"])

@router.get("/{customer_id}/recommendations", response_model=CustomerRecommendationsResponse, summary="Get product recommendations for a customer")
def get_customer_recommendations(customer_id: str):
    """
    Retrieve product recommendations with propensity probabilities and ranks.
    Currently utilizes the MockRecommendationService and will integrate with real ML models later.
    """
    res = recommendation_service.get_recommendations(customer_id)
    if not res:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    return res

@router.get("/{customer_id}/recommendations/explanation", response_model=RecommendationExplanationResponse, summary="Get explanation for top recommendation")
def get_recommendation_explanation(customer_id: str):
    """
    Retrieve explainability information (e.g., key demographic/behavioral drivers)
    for the top-ranked recommendation. Integrates with SHAP/model explanations in the future.
    """
    res = recommendation_service.get_explanation(customer_id)
    if not res:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer or recommendation explanation not found for ID {customer_id}"
        )
    return res
