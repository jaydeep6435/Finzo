# FINZO — PostgreSQL Production Architecture & Database Guide

This guide details the database architecture of Finzo, explaining the transition from local development (SQLite/CSV) to an enterprise-grade PostgreSQL production cluster.

---

## 1. Database Architecture Overview

Finzo's backend uses **SQLAlchemy 2.0 ORM** with declarative base mappings defined in [`backend/app/database/models.py`](file:///e:/Finzo/backend/app/database/models.py). 

```
┌────────────────────────────────────────────────────────┐
│               Finzo Application Layer                  │
│       (Repositories & Services in Python/FastAPI)     │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────┐
│           SQLAlchemy 2.0 Object-Relational Mapper      │
│  - Models: Customer360, Product, Recommendation,       │
│            CampaignHistory, DeliveryRecord             │
│  - Session Management: SessionLocal via get_db()       │
└───────────────────────────┬────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
┌───────────────────────────┐   ┌───────────────────────────┐
│     Local Development     │   │   Production Deployment   │
│ ───────────────────────── │   │ ───────────────────────── │
│ • Engine: SQLite 3        │   │ • Engine: PostgreSQL 15+  │
│ • Driver: sqlite3         │   │ • Driver: psycopg2-binary │
│ • Storage: File on disk   │   │ • Storage: Dedicated RDBMS│
│ • Concurrency: WAL mode   │   │ • Concurrency: MVCC + Pool│
└───────────────────────────┘   └───────────────────────────┘
```

---

## 2. Complete PostgreSQL DDL (Data Definition Language) Schema

Run the following SQL commands in PostgreSQL to create the complete Finzo relational database schema:

```sql
-- 1. Create Database & User
CREATE USER finzo_admin WITH PASSWORD 'FinzoSecure2026!';
CREATE DATABASE finzo_db OWNER finzo_admin;
GRANT ALL PRIVILEGES ON DATABASE finzo_db TO finzo_admin;

\c finzo_db finzo_admin;

-- 2. Customer 360 Profile Table
CREATE TABLE customer_360 (
    customer_id VARCHAR(50) PRIMARY KEY,
    city VARCHAR(100),
    occupation VARCHAR(100),
    tenure INTEGER,
    r_score INTEGER,
    f_score INTEGER,
    m_score INTEGER,
    rfm_score DOUBLE PRECISION,
    digital_engagement DOUBLE PRECISION,
    existing_products TEXT, -- JSON serialized list
    has_raw_financials BOOLEAN DEFAULT FALSE,
    segment VARCHAR(100),
    age DOUBLE PRECISION,
    monthly_income DOUBLE PRECISION,
    balance DOUBLE PRECISION,
    credit_score DOUBLE PRECISION,
    email VARCHAR(100),
    phone VARCHAR(50)
);

CREATE INDEX idx_customer_360_segment ON customer_360(segment);
CREATE INDEX idx_customer_360_rfm ON customer_360(rfm_score);

-- 3. Product Catalog Table
CREATE TABLE products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(100),
    short_description TEXT,
    key_benefits TEXT,
    target_customer_type VARCHAR(100),
    min_age INTEGER,
    max_age INTEGER,
    min_income DOUBLE PRECISION,
    min_credit_score DOUBLE PRECISION,
    min_balance DOUBLE PRECISION,
    eligibility_notes TEXT,
    risk_level VARCHAR(50),
    minimum_investment DOUBLE PRECISION,
    minimum_loan_amount DOUBLE PRECISION,
    maximum_loan_amount DOUBLE PRECISION,
    available_channels VARCHAR(200),
    recommended_tone VARCHAR(100),
    offer_types VARCHAR(200),
    cta VARCHAR(100),
    product_type VARCHAR(50),
    income_segment VARCHAR(50),
    age_segment VARCHAR(50),
    product_priority_score DOUBLE PRECISION
);

-- 4. Recommendations Table
CREATE TABLE recommendations (
    id SERIAL PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL REFERENCES customer_360(customer_id) ON DELETE CASCADE,
    product_id VARCHAR(50) NOT NULL REFERENCES products(product_id),
    product_name VARCHAR(100),
    rank INTEGER NOT NULL,
    propensity_score DOUBLE PRECISION NOT NULL,
    threshold DOUBLE PRECISION NOT NULL,
    model_used VARCHAR(50) NOT NULL,
    cluster_id INTEGER,
    eligibility_status VARCHAR(50),
    already_owned BOOLEAN DEFAULT FALSE,
    recommendation_reason TEXT,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc')
);

CREATE INDEX idx_recommendations_customer_id ON recommendations(customer_id);
CREATE INDEX idx_recommendations_product_id ON recommendations(product_id);

-- 5. Campaign History Table
CREATE TABLE campaign_history (
    campaign_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL REFERENCES customer_360(customer_id) ON DELETE CASCADE,
    product_id VARCHAR(50) NOT NULL REFERENCES products(product_id),
    channel VARCHAR(50) NOT NULL,
    original_channel VARCHAR(50),
    execution_channel VARCHAR(50),
    fallback_applied BOOLEAN DEFAULT FALSE,
    fallback_reason TEXT,
    tone VARCHAR(50),
    subject TEXT,
    message TEXT,
    reason TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'generated',
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc'),
    sent_at TIMESTAMP WITHOUT TIME ZONE,
    converted INTEGER DEFAULT 0
);

CREATE INDEX idx_campaign_history_customer_id ON campaign_history(customer_id);
CREATE INDEX idx_campaign_history_status ON campaign_history(status);

-- 6. Delivery Records Audit Table
CREATE TABLE delivery_records (
    delivery_id VARCHAR(100) PRIMARY KEY,
    campaign_id VARCHAR(50) NOT NULL REFERENCES campaign_history(campaign_id) ON DELETE CASCADE,
    customer_id VARCHAR(50) NOT NULL,
    channel VARCHAR(50) NOT NULL,
    provider VARCHAR(50) NOT NULL,
    message_id VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'sent',
    sent_at TIMESTAMP WITHOUT TIME ZONE DEFAULT (NOW() AT TIME ZONE 'utc'),
    recipient VARCHAR(100),
    error TEXT
);

CREATE INDEX idx_delivery_records_campaign_id ON delivery_records(campaign_id);
CREATE INDEX idx_delivery_records_provider_msg ON delivery_records(message_id);
```

---

## 3. Database Connection Pooling Configuration

In [`backend/app/database/connection.py`](file:///e:/Finzo/backend/app/database/connection.py), connection pooling is managed as follows:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

# Configure connection arguments and pool parameters
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=20,          # Maintains up to 20 permanent database connections
    max_overflow=10,       # Can burst up to 10 additional connections under peak load
    pool_timeout=30.0,     # Max wait time in seconds before throwing connection timeout
    pool_recycle=1800,     # Recycles connections every 30 minutes to prevent stale sockets
    pool_pre_ping=True     # Actively tests connection liveness before handing it to a query
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """FastAPI dependency yielding a clean database session per request."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
```

---

## 4. Key Viva Questions on Database

1. **Why do we use Foreign Keys with `ON DELETE CASCADE`?**  
   If a customer profile is deleted (e.g. for GDPR compliance), all associated recommendations and campaign records are automatically cleaned up to prevent orphaned rows.
2. **What is the purpose of `pool_pre_ping=True`?**  
   If a PostgreSQL server or firewall resets idle TCP connections, `pool_pre_ping` sends a lightweight `SELECT 1` ping before executing the query. If stale, it transparently reconnects without failing the user's HTTP request.
3. **How does SQLite WAL mode differ from PostgreSQL MVCC?**  
   SQLite Write-Ahead Logging (WAL) allows concurrent readers alongside a single writer. PostgreSQL Multi-Version Concurrency Control (MVCC) allows concurrent readers and multiple concurrent writers across isolated transactions without locking table rows.
