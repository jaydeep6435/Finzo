from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any

class CustomerBase(BaseModel):
    customer_id: str = Field(..., description="Unique customer identifier")
    age: Optional[int] = Field(None, description="Age of the customer")
    gender: Optional[str] = Field("Male", description="Gender of customer")
    income: Optional[float] = Field(None, description="Income of the customer (INR)")
    monthly_income: Optional[float] = Field(None, description="Monthly income (INR)")
    balance: Optional[float] = Field(None, description="Total account balance (INR)")
    account_balance: Optional[float] = Field(None, description="Account balance alias (INR)")
    monthly_expenses: Optional[float] = Field(None, description="Monthly expenses (INR)")
    savings_amount: Optional[float] = Field(None, description="Savings amount (INR)")
    credit_score: Optional[int] = Field(None, description="Credit score of customer")
    tenure: int = Field(24, description="Tenure in months")
    customer_tenure: Optional[str] = Field(None, description="Formatted tenure string")
    segment: Optional[str] = Field(None, description="Assigned customer segment")
    product_count: int = Field(1, description="Number of products currently owned")
    existing_products: List[str] = Field(default_factory=list, description="List of products currently owned")
    
    # Financial portfolio flags
    has_savings_account: bool = Field(True, description="Has savings account")
    has_credit_card: bool = Field(False, description="Has credit card")
    has_personal_loan: bool = Field(False, description="Has personal loan")
    has_home_loan: bool = Field(False, description="Has home loan")
    has_fd: bool = Field(False, description="Has fixed deposit")
    has_insurance: bool = Field(False, description="Has insurance")
    has_investment: bool = Field(False, description="Has investment")
    
    # Banking behaviour & channel mix
    monthly_transactions: Optional[int] = Field(25, description="Monthly transaction count")
    avg_transaction_amount: Optional[float] = Field(1800.0, description="Avg spend per transaction")
    upi_transactions: Optional[int] = Field(45, description="UPI transactions percentage")
    online_transactions: Optional[int] = Field(35, description="Online transactions percentage")
    cash_transactions: Optional[int] = Field(20, description="Cash transactions percentage")
    
    # Demographics & engagement
    city: Optional[str] = Field(None, description="City")
    occupation: Optional[str] = Field(None, description="Occupation")
    rfm_score: Optional[float] = Field(None, description="RFM score")
    digital_engagement: Optional[float] = Field(None, description="Digital engagement score")
    has_raw_financials: Optional[bool] = Field(True, description="Flag indicating if raw financials are present")
    email: Optional[str] = Field(None, description="Synthetic display email")
    phone: Optional[str] = Field(None, description="Synthetic display phone")

class Customer(CustomerBase):
    pass

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    age: Optional[int] = None
    gender: Optional[str] = None
    income: Optional[float] = None
    monthly_income: Optional[float] = None
    balance: Optional[float] = None
    account_balance: Optional[float] = None
    monthly_expenses: Optional[float] = None
    savings_amount: Optional[float] = None
    credit_score: Optional[int] = None
    tenure: Optional[int] = None
    segment: Optional[str] = None
    product_count: Optional[int] = None
    existing_products: Optional[List[str]] = None
    city: Optional[str] = None
    occupation: Optional[str] = None
    rfm_score: Optional[float] = None
    digital_engagement: Optional[float] = None
    has_raw_financials: Optional[bool] = None
    email: Optional[str] = None
    phone: Optional[str] = None

from app.schemas.recommendation import RecommendationItem

class CustomerProfile(BaseModel):
    model_config = ConfigDict(extra="allow")
    
    customer_id: Optional[str] = Field(None, description="Customer ID")
    age: Optional[int] = Field(None, description="Age")
    gender: Optional[str] = Field(None, description="Gender")
    city: Optional[str] = Field(None, description="City")
    occupation: Optional[str] = Field(None, description="Occupation")
    tenure: int = Field(24, description="Tenure in months")
    monthly_income: Optional[float] = Field(None, description="Monthly income in INR")
    income: Optional[float] = Field(None, description="Income alias")
    account_balance: Optional[float] = Field(None, description="Account balance in INR")
    balance: Optional[float] = Field(None, description="Balance alias")
    monthly_expenses: Optional[float] = Field(None, description="Monthly expenses in INR")
    savings_amount: Optional[float] = Field(None, description="Savings amount in INR")
    credit_score: Optional[int] = Field(None, description="Credit score")
    monthly_transactions: Optional[int] = Field(None, description="Monthly transaction count")
    avg_transaction_amount: Optional[float] = Field(None, description="Avg transaction amount")
    upi_transactions: Optional[int] = Field(None, description="UPI percentage")
    online_transactions: Optional[int] = Field(None, description="Online percentage")
    cash_transactions: Optional[int] = Field(None, description="Cash percentage")
    has_savings_account: bool = Field(True, description="Has savings account")
    has_credit_card: bool = Field(False, description="Has credit card")
    has_personal_loan: bool = Field(False, description="Has personal loan")
    has_home_loan: bool = Field(False, description="Has home loan")
    has_fd: bool = Field(False, description="Has fixed deposit")
    has_insurance: bool = Field(False, description="Has insurance")
    has_investment: bool = Field(False, description="Has investment")
    rfm_score: Optional[float] = Field(None, description="RFM score")
    digital_engagement: Optional[float] = Field(None, description="Digital engagement score")
    existing_products: List[str] = Field(default_factory=list, description="List of existing products")
    has_raw_financials: bool = Field(True, description="Flag indicating if raw financials are present")
    email: Optional[str] = Field(None, description="Synthetic display email")
    phone: Optional[str] = Field(None, description="Synthetic display phone")

class CustomerFinancial(BaseModel):
    model_config = ConfigDict(extra="allow")
    
    monthly_income: Optional[float] = Field(None, description="Monthly income in INR")
    account_balance: Optional[float] = Field(None, description="Account balance in INR")
    balance: Optional[float] = Field(None, description="Account balance alias")
    monthly_expenses: Optional[float] = Field(None, description="Monthly expenses in INR")
    savings_amount: Optional[float] = Field(None, description="Savings amount in INR")
    credit_score: Optional[int] = Field(None, description="Credit score")

class Customer360Response(BaseModel):
    customer_id: str = Field(..., description="Unique customer identifier")
    profile: CustomerProfile = Field(..., description="Customer demographic profile features")
    financial: CustomerFinancial = Field(..., description="Customer financial profile features")
    behavior: Dict[str, Any] = Field(default_factory=dict, description="Customer behavior features (extensible)")
    products: List[str] = Field(default_factory=list, description="List of existing products owned")
    segment: Optional[str] = Field(None, description="Assigned segment (null if not yet run/available)")
    recommendations: List[RecommendationItem] = Field(default_factory=list, description="List of product recommendations")
