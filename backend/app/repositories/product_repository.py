from abc import ABC, abstractmethod
from typing import List, Optional
from app.schemas.product import ProductResponse
from app.config import settings

class BaseProductRepository(ABC):
    @abstractmethod
    def get_all_products(self) -> List[ProductResponse]:
        pass

    @abstractmethod
    def get_product_by_id(self, product_id: str) -> Optional[ProductResponse]:
        pass

class MockProductRepository(BaseProductRepository):
    def __init__(self):
        from app.services.product_asset_service import product_asset_service
        self._products = {
            "P001": ProductResponse(
                product_id="P001",
                product_name="Everyday Credit Card",
                category="Credit Card",
                short_description="Entry-level credit card for everyday purchases and payments.",
                key_benefits="Everyday spending convenience; reward points; purchase offers",
                cta="Apply Now",
                cta_text="Apply Now",
                image_url=product_asset_service.get_image_url("P001"),
                landing_page_url=product_asset_service.get_landing_page_url("P001"),
                min_age=21,
                max_age=60,
                min_income=25000.0,
                min_credit_score=650,
                min_balance=0.0,
                eligibility_notes="Subject to bank credit assessment and KYC.",
                risk_level="Medium"
            ),
            "P002": ProductResponse(
                product_id="P002",
                product_name="Premium Rewards Credit Card",
                category="Credit Card",
                short_description="Premium credit card designed for customers with higher spending and income.",
                key_benefits="Premium rewards; travel benefits; lifestyle offers",
                cta="Explore Card",
                cta_text="Explore Card",
                image_url=product_asset_service.get_image_url("P002"),
                landing_page_url=product_asset_service.get_landing_page_url("P002"),
                min_age=25,
                max_age=65,
                min_income=75000.0,
                min_credit_score=720,
                min_balance=0.0,
                eligibility_notes="Subject to credit assessment and KYC.",
                risk_level="Medium"
            ),
            "P003": ProductResponse(
                product_id="P003",
                product_name="Quick Personal Loan",
                category="Personal Loan",
                short_description="Unsecured personal loan for planned or urgent personal expenses.",
                key_benefits="Flexible tenure; quick application; digital processing",
                cta="Check Eligibility",
                cta_text="Check Eligibility",
                image_url=product_asset_service.get_image_url("P003"),
                landing_page_url=product_asset_service.get_landing_page_url("P003"),
                min_age=21,
                max_age=60,
                min_income=30000.0,
                min_credit_score=680,
                min_balance=0.0,
                eligibility_notes="Subject to income, credit profile and bank assessment.",
                risk_level="High"
            ),
            "P004": ProductResponse(
                product_id="P004",
                product_name="Dream Home Loan",
                category="Home Loan",
                short_description="Long-term secured loan for purchasing or constructing a residential property.",
                key_benefits="Long repayment tenure; competitive pricing",
                cta="Check Home Loan Eligibility",
                cta_text="Check Home Loan Eligibility",
                image_url=product_asset_service.get_image_url("P004"),
                landing_page_url=product_asset_service.get_landing_page_url("P004"),
                min_age=23,
                max_age=65,
                min_income=40000.0,
                min_credit_score=700,
                min_balance=0.0,
                risk_level="High"
            ),
            "P005": ProductResponse(
                product_id="P005",
                product_name="Secure Fixed Deposit",
                category="Fixed Deposit",
                short_description="Fixed-term deposit designed for customers seeking predictable returns on savings.",
                key_benefits="Predictable returns; capital preservation focus",
                cta="Start Fixed Deposit",
                cta_text="Start Fixed Deposit",
                image_url=product_asset_service.get_image_url("P005"),
                landing_page_url=product_asset_service.get_landing_page_url("P005"),
                min_age=18,
                max_age=85,
                min_income=0.0,
                min_credit_score=0,
                min_balance=0.0,
                risk_level="Low"
            ),
            "P006": ProductResponse(
                product_id="P006",
                product_name="Growth Mutual Fund Plan",
                category="Investment",
                short_description="Investment-oriented mutual fund offering for customers seeking long-term growth potential.",
                key_benefits="Diversification; systematic investing; growth potential",
                cta="Learn More",
                cta_text="Learn More",
                image_url=product_asset_service.get_image_url("P006"),
                landing_page_url=product_asset_service.get_landing_page_url("P006"),
                min_age=18,
                max_age=70,
                min_income=25000.0,
                risk_level="High"
            ),
            "P007": ProductResponse(
                product_id="P007",
                product_name="Family Life Insurance",
                category="Life Insurance",
                short_description="Life insurance solution intended to provide financial protection for dependents.",
                key_benefits="Financial protection; family security; long-term planning",
                cta="Explore Protection",
                cta_text="Explore Protection",
                image_url=product_asset_service.get_image_url("P007"),
                landing_page_url=product_asset_service.get_landing_page_url("P007"),
                min_age=18,
                max_age=60,
                min_income=25000.0,
                risk_level="Low"
            ),
            "P008": ProductResponse(
                product_id="P008",
                product_name="Premium Savings Account",
                category="Savings Account",
                short_description="Enhanced savings account for customers maintaining higher balances and seeking premium services.",
                key_benefits="Premium service; digital banking access; relationship rewards",
                cta="Upgrade Account",
                cta_text="Upgrade Account",
                image_url=product_asset_service.get_image_url("P008"),
                landing_page_url=product_asset_service.get_landing_page_url("P008"),
                min_age=18,
                max_age=75,
                min_income=50000.0,
                min_balance=100000.0,
                risk_level="Low"
            ),
            "P009": ProductResponse(
                product_id="P009",
                product_name="Digital-First Savings Account",
                category="Savings Account",
                short_description="Digitally managed savings account designed for customers who prefer online banking.",
                key_benefits="Digital onboarding; mobile banking; convenient payments",
                cta="Open Account",
                cta_text="Open Account",
                image_url=product_asset_service.get_image_url("P009"),
                landing_page_url=product_asset_service.get_landing_page_url("P009"),
                min_age=18,
                max_age=55,
                min_income=10000.0,
                risk_level="Low"
            ),
            "P010": ProductResponse(
                product_id="P010",
                product_name="Two-Wheeler / Auto Loan",
                category="Auto Loan",
                short_description="Vehicle financing solution with structured EMIs and flexible repayment options.",
                key_benefits="Structured EMIs; flexible tenure; fast digital approvals",
                cta="Apply for Auto Loan",
                cta_text="Apply for Auto Loan",
                image_url=product_asset_service.get_image_url("P010"),
                landing_page_url=product_asset_service.get_landing_page_url("P010"),
                min_age=21,
                max_age=60,
                min_income=20000.0,
                risk_level="Medium"
            )
        }

    def get_all_products(self) -> List[ProductResponse]:
        return list(self._products.values())

    def get_product_by_id(self, product_id: str) -> Optional[ProductResponse]:
        return self._products.get(product_id)

class PostgresProductRepository(BaseProductRepository):
    def get_all_products(self) -> List[ProductResponse]:
        from app.database.connection import SessionLocal
        from app.database.models import ProductModel
        from app.services.product_asset_service import product_asset_service
        db = SessionLocal()
        try:
            models = db.query(ProductModel).all()
            return [
                ProductResponse(
                    product_id=m.product_id,
                    product_name=m.product_name,
                    category=m.category or "Banking",
                    short_description=m.short_description or "",
                    key_benefits=m.key_benefits or "",
                    cta=m.cta or "Apply Now",
                    cta_text=m.cta or "Apply Now",
                    image_url=product_asset_service.get_image_url(m.product_id),
                    landing_page_url=product_asset_service.get_landing_page_url(m.product_id),
                    min_age=m.min_age,
                    max_age=m.max_age,
                    min_income=m.min_income,
                    min_credit_score=m.min_credit_score,
                    min_balance=m.min_balance,
                    eligibility_notes=m.eligibility_notes,
                    risk_level=m.risk_level or "Low"
                )
                for m in models
            ]
        finally:
            db.close()

    def get_product_by_id(self, product_id: str) -> Optional[ProductResponse]:
        from app.database.connection import SessionLocal
        from app.database.models import ProductModel
        from app.services.product_asset_service import product_asset_service
        db = SessionLocal()
        try:
            m = db.query(ProductModel).filter(ProductModel.product_id == product_id).first()
            if not m:
                # Fallback to in-memory mock if not seeded in Postgres
                return MockProductRepository().get_product_by_id(product_id)
            return ProductResponse(
                product_id=m.product_id,
                product_name=m.product_name,
                category=m.category or "Banking",
                short_description=m.short_description or "",
                key_benefits=m.key_benefits or "",
                cta=m.cta or "Apply Now",
                cta_text=m.cta or "Apply Now",
                image_url=product_asset_service.get_image_url(m.product_id),
                landing_page_url=product_asset_service.get_landing_page_url(m.product_id),
                min_age=m.min_age,
                max_age=m.max_age,
                min_income=m.min_income,
                min_credit_score=m.min_credit_score,
                min_balance=m.min_balance,
                eligibility_notes=m.eligibility_notes,
                risk_level=m.risk_level or "Low"
            )
        finally:
            db.close()

def get_product_repository() -> BaseProductRepository:
    """
    Factory function to retrieve the configured product repository instance.
    """
    if settings.DATABASE_SOURCE.lower() == "postgres":
        return PostgresProductRepository()
    return MockProductRepository()
