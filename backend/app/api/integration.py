from fastapi import APIRouter, HTTPException, status
from app.schemas.integration_contract import IntegrationContract
from app.services.recommendation_service import recommendation_service

router = APIRouter(prefix="/integration", tags=["Integration"])

@router.get("/customers/{customer_id}", response_model=IntegrationContract, summary="Get canonical integration contract for customer")
def get_customer_integration_contract(customer_id: str):
    """
    Retrieve unified Dataforge NBP integration contract details for the specified customer.
    Combines profile metrics, K-Means segment name, ranked recommendations list, priority score,
    and GenAI context.
    """
    contract = recommendation_service.get_integration_contract(customer_id)
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    return contract
