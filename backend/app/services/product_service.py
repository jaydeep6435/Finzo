from typing import List, Optional
from app.schemas.product import ProductResponse
from app.repositories.product_repository import get_product_repository

class ProductService:
    """
    Business layer for Product catalog management.
    Delegates calls to ProductRepository.
    """
    def __init__(self):
        self.repository = get_product_repository()

    def get_all_products(self) -> List[ProductResponse]:
        return self.repository.get_all_products()

    def get_product_by_id(self, product_id: str) -> Optional[ProductResponse]:
        return self.repository.get_product_by_id(product_id)

product_service = ProductService()
