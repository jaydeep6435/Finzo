from fastapi import APIRouter, HTTPException, status
from typing import List
from app.schemas.product import ProductResponse
from app.services.product_service import product_service

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("", response_model=List[ProductResponse], summary="Get list of all banking products")
def get_products():
    """
    Retrieve all products listed in the banking catalog.
    Initially loaded from an in-memory mock repository.
    """
    return product_service.get_all_products()

@router.get("/{product_id}", response_model=ProductResponse, summary="Get details of a specific product")
def get_product(product_id: str):
    """
    Retrieve details of a specific banking product by its ID.
    Raises HTTP 404 if the product does not exist.
    """
    product = product_service.get_product_by_id(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found"
        )
    return product
