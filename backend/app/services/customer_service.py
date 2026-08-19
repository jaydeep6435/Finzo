from typing import List, Optional
from app.schemas.customer import Customer, Customer360Response
from app.repositories.customer_repository import get_customer_repository

class CustomerService:
    """
    Business layer for Customer management.
    Delegates all data access calls to the configured CustomerRepository.
    """
    def __init__(self):
        self.repository = get_customer_repository()

    def get_all_customers(self, search: Optional[str] = None, is_demo: bool = False) -> List[Customer]:
        return self.repository.get_all_customers(search, is_demo)

    def get_customer_by_id(self, customer_id: str) -> Optional[Customer]:
        return self.repository.get_customer_by_id(customer_id)

    def get_customer_360(self, customer_id: str) -> Optional[Customer360Response]:
        return self.repository.get_customer_360(customer_id)

customer_service = CustomerService()
