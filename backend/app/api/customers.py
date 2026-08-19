from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from app.schemas.customer import Customer, Customer360Response
from app.services.customer_service import customer_service

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("", response_model=List[Customer], summary="Get list of all customers")
def get_customers(search: Optional[str] = None, is_demo: bool = False):
    """
    Retrieve all customers registered in the banking platform.
    Initially loaded from an in-memory mock repository.
    """
    return customer_service.get_all_customers(search, is_demo)

@router.get("/{customer_id}", response_model=Customer, summary="Get details of a customer")
def get_customer(customer_id: str):
    """
    Retrieve details of a specific customer by their ID.
    Raises HTTP 404 if the customer does not exist.
    """
    customer = customer_service.get_customer_by_id(customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    return customer

@router.get("/{customer_id}/360", response_model=Customer360Response, summary="Get customer 360 view")
def get_customer_360(customer_id: str):
    """
    Retrieve unified Customer 360 details (profile, financial, behavior, owned products, segment).
    Currently, segment and recommendations are not yet integrated and return null/empty.
    """
    customer_360 = customer_service.get_customer_360(customer_id)
    if not customer_360:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    return customer_360
