from sqlalchemy import Column, String, Integer, Float, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.connection import Base

class Customer360Model(Base):
    __tablename__ = "customer_360"

    customer_id = Column(String(50), primary_key=True, index=True)
    city = Column(String(100), nullable=True)
    occupation = Column(String(100), nullable=True)
    tenure = Column(Integer, nullable=True)
    r_score = Column(Integer, nullable=True)
    f_score = Column(Integer, nullable=True)
    m_score = Column(Integer, nullable=True)
    rfm_score = Column(Float, nullable=True)
    digital_engagement = Column(Float, nullable=True)
    existing_products = Column(Text, nullable=True)  # JSON serialized list
    has_raw_financials = Column(Boolean, default=False)
    segment = Column(String(100), nullable=True)
    age = Column(Float, nullable=True)
    monthly_income = Column(Float, nullable=True)
    balance = Column(Float, nullable=True)
    credit_score = Column(Float, nullable=True)
    email = Column(String(100), nullable=True)
    phone = Column(String(50), nullable=True)

    recommendations = relationship("RecommendationModel", back_populates="customer", cascade="all, delete-orphan")
    campaigns = relationship("CampaignHistoryModel", back_populates="customer", cascade="all, delete-orphan")


class ProductModel(Base):
    __tablename__ = "products"

    product_id = Column(String(50), primary_key=True, index=True)
    product_name = Column(String(100), nullable=False)
    category = Column(String(100), nullable=True)
    short_description = Column(Text, nullable=True)
    key_benefits = Column(Text, nullable=True)
    target_customer_type = Column(String(100), nullable=True)
    min_age = Column(Integer, nullable=True)
    max_age = Column(Integer, nullable=True)
    min_income = Column(Float, nullable=True)
    min_credit_score = Column(Float, nullable=True)
    min_balance = Column(Float, nullable=True)
    eligibility_notes = Column(Text, nullable=True)
    risk_level = Column(String(50), nullable=True)
    minimum_investment = Column(Float, nullable=True)
    minimum_loan_amount = Column(Float, nullable=True)
    maximum_loan_amount = Column(Float, nullable=True)
    available_channels = Column(String(200), nullable=True)
    recommended_tone = Column(String(100), nullable=True)
    offer_types = Column(String(200), nullable=True)
    cta = Column(String(100), nullable=True)
    product_type = Column(String(50), nullable=True)
    income_segment = Column(String(50), nullable=True)
    age_segment = Column(String(50), nullable=True)
    product_priority_score = Column(Float, nullable=True)

    recommendations = relationship("RecommendationModel", back_populates="product")
    campaigns = relationship("CampaignHistoryModel", back_populates="product")


class RecommendationModel(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String(50), ForeignKey("customer_360.customer_id"), index=True, nullable=False)
    product_id = Column(String(50), ForeignKey("products.product_id"), index=True, nullable=False)
    product_name = Column(String(100), nullable=True)
    rank = Column(Integer, nullable=False)
    propensity_score = Column(Float, nullable=False)
    threshold = Column(Float, nullable=False)
    model_used = Column(String(50), nullable=False)
    cluster_id = Column(Integer, nullable=True)
    eligibility_status = Column(String(50), nullable=True)
    already_owned = Column(Boolean, default=False)
    recommendation_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer360Model", back_populates="recommendations")
    product = relationship("ProductModel", back_populates="recommendations")


class CampaignHistoryModel(Base):
    __tablename__ = "campaign_history"

    campaign_id = Column(String(50), primary_key=True, index=True)
    customer_id = Column(String(50), ForeignKey("customer_360.customer_id"), index=True, nullable=False)
    product_id = Column(String(50), ForeignKey("products.product_id"), index=True, nullable=False)
    channel = Column(String(50), nullable=False)
    original_channel = Column(String(50), nullable=True)
    execution_channel = Column(String(50), nullable=True)
    fallback_applied = Column(Boolean, default=False)
    fallback_reason = Column(Text, nullable=True)
    tone = Column(String(50), nullable=True)
    subject = Column(Text, nullable=True)
    message = Column(Text, nullable=True)
    reason = Column(Text, nullable=True)
    status = Column(String(50), nullable=False, default="generated")
    created_at = Column(DateTime, default=datetime.utcnow)
    sent_at = Column(DateTime, nullable=True)
    converted = Column(Integer, default=0)

    customer = relationship("Customer360Model", back_populates="campaigns")
    product = relationship("ProductModel", back_populates="campaigns")
    deliveries = relationship("DeliveryRecordModel", back_populates="campaign", cascade="all, delete-orphan")


class DeliveryRecordModel(Base):
    __tablename__ = "delivery_records"

    delivery_id = Column(String(100), primary_key=True, index=True)
    campaign_id = Column(String(50), ForeignKey("campaign_history.campaign_id"), index=True, nullable=False)
    customer_id = Column(String(50), nullable=False)
    channel = Column(String(50), nullable=False)
    provider = Column(String(50), nullable=False)
    message_id = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False, default="sent")
    sent_at = Column(DateTime, default=datetime.utcnow)
    recipient = Column(String(100), nullable=True)
    error = Column(Text, nullable=True)

    campaign = relationship("CampaignHistoryModel", back_populates="deliveries")
