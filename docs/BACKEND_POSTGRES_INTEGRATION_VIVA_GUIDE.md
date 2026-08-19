# FINZO — Backend, Database & System Integration Viva Study Guide

> **Author**: Finzo Backend & System Engineering Team  
> **Target Audience**: Third-Year Engineering Student preparing for Technical Viva / Project Defense Panel  
> **Scope**: FastAPI Backend, Database Architecture (SQLite Demo vs PostgreSQL Production), ML Integration, GenAI Integration, Notification Channels (SendGrid, Dograh, Vobiz), and End-to-End System Flow.

---

## Table of Contents
1. [Section 1 — Project Overview](#section-1--project-overview)
2. [Section 2 — Complete Backend Folder Structure](#section-2--complete-backend-folder-structure)
3. [Section 3 — Backend Entry Point](#section-3--backend-entry-point)
4. [Section 4 — FastAPI Layered Architecture](#section-4--fastapi-layered-architecture)
5. [Section 5 — All API Routes](#section-5--all-api-routes)
6. [Section 6 — API Request Lifecycle](#section-6--api-request-lifecycle)
7. [Section 7 — Database Fundamentals: SQLite vs PostgreSQL](#section-7--database-fundamentals-sqlite-vs-postgresql)
8. [Section 8 — How to Create & Configure PostgreSQL Database](#section-8--how-to-create--configure-postgresql-database)
9. [Section 9 — Database Connection Flow & Engine Lifecycle](#section-9--database-connection-flow--engine-lifecycle)
10. [Section 10 — Database Tables & ORM Models](#section-10--database-tables--orm-models)
11. [Section 11 — The Repository Pattern](#section-11--the-repository-pattern)
12. [Section 12 — Customer Data Flow](#section-12--customer-data-flow)
13. [Section 13 — Machine Learning (ML) Integration](#section-13--machine-learning-ml-integration)
14. [Section 14 — GenAI Personalization & Guardrails](#section-14--genai-personalization--guardrails)
15. [Section 15 — Email Integration (SendGrid + Inline CID Images)](#section-15--email-integration-sendgrid--inline-cid-images)
16. [Section 16 — SMS Fallback Integration](#section-16--sms-fallback-integration)
17. [Section 17 — Dograh AI Voice + Vobiz Telephony Integration](#section-17--dograh-ai-voice--vobiz-telephony-integration)
18. [Section 18 — Environment Variables & Secrets Management](#section-18--environment-variables--secrets-management)
19. [Section 19 — Complete End-to-End System Flow](#section-19--complete-end-to-end-system-flow)
20. [Section 20 — Real Customer Walkthrough (C18859)](#section-20--real-customer-walkthrough-c18859)
21. [Section 21 — Cohort Campaign Generation & Dispatch](#section-21--cohort-campaign-generation--dispatch)
22. [Section 22 — Error Handling & Defensive Engineering](#section-22--error-handling--defensive-engineering)
23. [Section 23 — Automated Testing & Quality Assurance](#section-23--automated-testing--quality-assurance)
24. [Section 24 — Security & Privacy Architecture](#section-24--security--privacy-architecture)
25. [Section 25 — Architectural Trade-offs & Panel Justifications](#section-25--architectural-trade-offs--panel-justifications)
26. [Section 26 — Top Panel Questions & Answers](#section-26--top-panel-questions--answers)
27. [Section 27 — Rapid Revision Sheet](#section-27--rapid-revision-sheet)
28. [Section 28 — 5-Minute Presentation Script](#section-28--5-minute-presentation-script)
29. [Section 29 — File-to-Function Mapping](#section-29--file-to-function-mapping)
30. [Section 30 — Data-Flow Mapping](#section-30--data-flow-mapping)

---

## Section 1 — Project Overview

### What is Finzo?
**Finzo** is an AI-powered banking cross-selling and hyper-personalized marketing platform. In traditional banking, cross-selling is generic: every customer receives the same spam credit card email or marketing SMS. Finzo transforms this into an intelligent, data-driven workflow where every customer receives the **Right Product**, over the **Right Communication Channel**, with the **Right Personalized Message**, at the **Right Time**.

### Core Value Formula
$$\text{Right Customer} \longrightarrow \text{Right Product} \longrightarrow \text{Optimal Channel} \longrightarrow \text{Personalized Message} \longrightarrow \text{Safe Delivery}$$

```
Customer 360 Profile (50,000+ Records)
           │
           ▼
[1] Feature Preprocessing & RFM Scoring
           │
           ▼
[2] K-Means Clustering (8 Behavioral Segments)
           │
           ▼
[3] Multi-Model Propensity Scoring (XGBoost, LightGBM, CatBoost, Random Forest)
           │
           ▼
[4] Channel Engine Decision (Email vs AI Voice / SMS)
           │
           ▼
[5] GenAI Strategy & Copy Generation (Google Gemini + Strict Banking Guardrails)
           │
           ▼
[6] Backend Campaign Management & Approval Gate (Draft → Review → Approved)
           │
           ▼
[7] Dispatch Engine (SendGrid Inline CID Email | Dograh Outbound AI Voice)
           │
           ▼
[8] Employee Dashboard (Conversion Tracking & Live Analytics)
```

### What is the Backend's Core Responsibility?
1. **API Gateway & Orchestration**: Expose clean REST endpoints connecting the Next.js React frontend to the backend services.
2. **Data Ingestion & Integrity**: Manage customer profiles, product catalog, campaign histories, and delivery logs.
3. **ML Inference Bridge**: Feed customer features to pre-trained ML models and consume calibrated propensity probabilities.
4. **Channel Engine Bridge**: Route communication channels deterministically based on behavioral customer segments.
5. **GenAI Pipeline Orchestration**: Call Google Gemini models, validate structured JSON outputs against Pydantic schemas, and enforce strict financial guardrails.
6. **Safe Communication Dispatch**: Dispatch transactional and promotional emails via SendGrid (with inline CID product images) and outbound AI voice calls via Dograh.
7. **Audit & Safety**: Enforce human-in-the-loop review, demo allowlist gating, and delivery logging.

---

## Section 2 — Complete Backend Folder Structure

Below is the exact tree structure of `e:/Finzo/backend`:

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI application entry point, middleware & route mounting
│   ├── config.py                # Pydantic Settings & environment variable configuration
│   ├── adapters/                # Bridge between external models/engines and backend contracts
│   │   ├── channel_adapter.py   # Adapter for ML ChannelEngine (Email vs SMS/Voice)
│   │   └── ml_adapter.py        # Adapter validating ML model outputs against MLInputContract
│   ├── api/                     # FastAPI Route Controllers (REST Endpoints)
│   │   ├── campaigns.py         # Campaign generation, CRUD, approval, dispatch & cohort routes
│   │   ├── customers.py         # Customer list, single customer details, and 360 view
│   │   ├── dashboard.py         # Aggregated KPIs and ML benchmark evaluation metrics
│   │   ├── datasets.py          # Dataset catalog & execution mode registry (Demo vs Full)
│   │   ├── integration.py       # Canonical integration contract endpoint (/integration/customers/{id})
│   │   ├── pipeline.py          # Background 8-step pipeline execution job trigger & status polling
│   │   ├── products.py          # Banking product catalog listing & product detail lookup
│   │   └── recommendations.py   # Product recommendation list & explainability lookup
│   ├── database/                # SQLAlchemy Database connection and ORM models
│   │   ├── connection.py        # SQLAlchemy engine, sessionmaker & get_db dependency
│   │   ├── models.py            # 5 ORM models: Customer360, Product, Recommendation, Campaign, Delivery
│   │   └── finzo_database.db    # SQLite file used for portable local runtime
│   ├── models/                  # ML Model Loading & Prediction Interface
│   │   ├── ml_model.py          # Abstract BaseMLModel class
│   │   ├── local_ml_model.py    # Loads real trained scikit-learn / XGBoost joblib artifacts
│   │   ├── mock_ml_model.py     # Deterministic mock ML predictions for isolated unit testing
│   │   └── model_factory.py     # Factory pattern selecting LocalMLModel or MockMLModel
│   ├── repositories/            # Data Access Layer (Abstraction over DB / CSV / In-Memory)
│   │   ├── campaign_repository.py # Repository for CampaignResponse and DeliveryRecordModel
│   │   ├── customer_repository.py # Repository for 50,000+ Customer360 records and demo filtering
│   │   └── product_repository.py  # Repository for 10 Banking Products (P001-P010)
│   ├── schemas/                 # Pydantic Data Models & Request/Response Validation
│   │   ├── campaign.py          # CampaignGenerateRequest, CampaignResponse, CohortCampaignRequest
│   │   ├── customer.py          # Customer, Customer360Response, Demographics, Financials
│   │   ├── integration_contract.py # Canonical NBP IntegrationContract specification
│   │   ├── ml_contract.py       # MLInputContract and MLPredictionItem
│   │   ├── notification.py      # NotificationDeliveryResponse
│   │   ├── pipeline.py          # PipelineRunRequest, PipelineStatusResponse, PipelineResultsResponse
│   │   ├── product.py           # ProductResponse
│   │   └── recommendation.py    # CustomerRecommendationsResponse, RecommendationExplanationResponse
│   └── services/                # Core Business Logic Layer
│       ├── campaign_service.py  # Campaign generation, state transitions, cohort orchestration
│       ├── customer_service.py  # Customer retrieval and filtering logic
│       ├── dashboard_service.py # Aggregate KPI calculations & model performance benchmarks
│       ├── demo_contact_service.py # Authoritative allowlist of demo contacts (phone, email)
│       ├── dograh_voice_service.py # Outbound AI Voice calls via Dograh API
│       ├── email_service.py     # SendGrid email provider & inline CID MIME payload builder
│       ├── genai_service.py     # Gemini prompt orchestrator, cache & campaign copy generator
│       ├── genai/               # Modular GenAI sub-package
│       │   ├── adapter.py       # Adapter formatting responses for Email vs AI Voice
│       │   ├── guardrails.py    # Compliance & hallucination guardrails
│       │   ├── prompt.py        # Structured prompt construction for Gemini
│       │   └── schemas.py       # Pydantic structured output models (MarketingResponse, CallHandoff)
│       ├── notification_service.py # Whitelist gating, safety checks, email/voice dispatch routing
│       ├── pipeline_service.py  # Asynchronous 8-step pipeline execution job manager
│       ├── product_asset_service.py # Authoritative mapping of P001-P010 to local PNGs, CIDs, Cloudinary
│       ├── product_service.py   # Product retrieval service
│       └── recommendation_service.py # Orchestrates ML recommendations and builds IntegrationContract
├── data/
│   ├── product_assets/          # Local high-res PNG product images (P001.png to P010.png)
│   └── ...                      # Cached datasets & model outputs
├── tests/                       # Automated Pytest Suite (132 Passing Tests)
│   ├── test_campaigns.py
│   ├── test_customers.py
│   ├── test_dograh_voice_integration.py
│   ├── test_genai_integration.py
│   ├── test_genai_voice_pipeline.py
│   ├── test_integration_contract.py
│   ├── test_notification_service.py
│   ├── test_pipeline_execution.py
│   ├── test_product_assets_pipeline.py
│   ├── test_products.py
│   ├── test_real_ml_validation.py
│   └── test_recommendations.py
├── .env.example                 # Template for environment configuration
├── pytest.ini                   # Pytest configuration
└── requirements.txt             # Python dependencies
```

---

## Section 3 — Backend Entry Point

### The Entry Point File: `backend/app/main.py`
The backend application starts through `backend/app/main.py`.

```python
# Conceptual Flow of main.py
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# 1. Instantiate FastAPI Application
app = FastAPI(
    title="Finzo — AI-Powered Banking Cross-Selling & Personalized Marketing Platform",
    version="2.0.0",
    description="End-to-end ML pipeline with GenAI campaign generation, Channel Engine routing, and safe demo delivery."
)

# 2. Add CORS Middleware (Allow frontend cross-origin requests)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Register Health Endpoint
@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": "finzo-banking-platform"}

# 4. Register Sub-Routers under "/api/v1" and alias to "/api"
app.include_router(customers_router, prefix="/api/v1")
app.include_router(recommendations_router, prefix="/api/v1")
app.include_router(campaigns_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")
app.include_router(integration_router, prefix="/api/v1")
app.include_router(pipeline_router, prefix="/api/v1")
app.include_router(datasets_router, prefix="/api/v1")

# 5. Mount Static Assets for Local Product Images
assets_dir = os.path.join(os.path.dirname(__file__), "..", "data", "product_assets")
if os.path.exists(assets_dir):
    app.mount("/static/product_assets", StaticFiles(directory=assets_dir), name="product_assets")
```

### What Happens Step-by-Step When the Backend Boots?
1. **Command Executed**: `uvicorn app.main:app --reload --port 8000` (or `python -m uvicorn ...`).
2. **Configuration Load**: `app.config.settings` initializes, reading `.env` variables (e.g. `DATABASE_URL`, `DEMO_MODE`, API keys).
3. **Model & Repositories Pre-load**: `CustomerRepository`, `ProductRepository`, and `CampaignRepository` load seed records from database or CSV into memory.
4. **Router Registration**: 8 specialized routers are mounted under both `/api/v1` and `/api` (for backward compatibility).
5. **Static File Server**: Static directory `backend/data/product_assets/` is mounted at `/static/product_assets`.
6. **Server Ready**: Uvicorn listens on port 8000 for incoming HTTP requests.

---

## Section 4 — FastAPI Layered Architecture

Finzo adheres to the **Clean 3-Tier Layered Architecture**:

```
┌─────────────────────────────────────────────────────────┐
│               1. Router Layer (app/api/)                │
│  - Receives HTTP requests & path/query parameters        │
│  - Validates inputs using Pydantic Schemas              │
│  - Calls appropriate Service function                   │
│  - Returns typed HTTP response / status codes           │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│              2. Service Layer (app/services/)           │
│  - Implements core business logic & workflows           │
│  - Orchestrates ML, GenAI, and External Providers       │
│  - Enforces domain rules (e.g., max 30s selection,      │
│    channel immutability, approval gates)                │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│         3. Repository Layer (app/repositories/)         │
│  - Abstracts data access & persistence                  │
│  - Performs DB queries / CSV reads / In-Memory caching  │
│  - Completely isolates database logic from business code│
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│           4. Database / Storage Layer (app/database/)   │
│  - SQLite (Local development) / PostgreSQL (Production) │
│  - Filesystem Assets (P001.png - P010.png)               │
└─────────────────────────────────────────────────────────┘
```

### Why Separate Routes, Services, and Repositories?
> **Panel Answer**:  
> *"Separating into Routes, Services, and Repositories follows the **Single Responsibility Principle (SRP)** and **Separation of Concerns (SoC)**.  
> 1. **Routes** handle HTTP protocol concerns, serialization, and status codes.  
> 2. **Services** contain pure business logic and orchestration independent of HTTP.  
> 3. **Repositories** isolate database queries so we can switch between SQLite, PostgreSQL, or in-memory mocks during unit testing without touching a single line of business logic."*

---

## Section 5 — All API Routes

Here is the complete, verified list of all **23 API endpoints** implemented in Finzo:

| HTTP Method | Endpoint | File | Purpose | Request Body | Response Model / Output |
|:---|:---|:---|:---|:---|:---|
| `GET` | `/health` | `app/main.py` | Service health check | None | `{"status": "healthy", ...}` |
| `GET` | `/api/v1/customers` | `app/api/customers.py` | List all customers (optional search & demo filter) | Query: `search`, `is_demo` | `List[Customer]` |
| `GET` | `/api/v1/customers/{id}` | `app/api/customers.py` | Get single customer details by ID | Path: `customer_id` | `Customer` |
| `GET` | `/api/v1/customers/{id}/360` | `app/api/customers.py` | Get unified Customer 360 profile | Path: `customer_id` | `Customer360Response` |
| `GET` | `/api/v1/customers/{id}/recommendations` | `app/api/recommendations.py` | Get top recommended products for customer | Path: `customer_id` | `CustomerRecommendationsResponse` |
| `GET` | `/api/v1/customers/{id}/recommendations/explanation` | `app/api/recommendations.py` | Get explainability factors for top product | Path: `customer_id` | `RecommendationExplanationResponse` |
| `GET` | `/api/v1/integration/customers/{id}` | `app/api/integration.py` | Get canonical NBP integration contract | Path: `customer_id` | `IntegrationContract` |
| `POST` | `/api/v1/campaigns/generate` | `app/api/campaigns.py` | Generate GenAI marketing campaign draft | `CampaignGenerateRequest` | `CampaignResponse` (201 Created) |
| `GET` | `/api/v1/campaigns` | `app/api/campaigns.py` | List all generated campaigns history | None | `List[CampaignResponse]` |
| `GET` | `/api/v1/campaigns/{id}` | `app/api/campaigns.py` | Get details of specific campaign by ID | Path: `campaign_id` | `CampaignResponse` |
| `PUT` | `/api/v1/campaigns/{id}` | `app/api/campaigns.py` | Manually edit campaign subject/message | `CampaignUpdateRequest` | `CampaignResponse` |
| `POST` | `/api/v1/campaigns/{id}/approve` | `app/api/campaigns.py` | Approve campaign draft for dispatch | Path: `campaign_id` | `CampaignResponse` |
| `POST` | `/api/v1/campaigns/{id}/reject` | `app/api/campaigns.py` | Reject campaign draft | Path: `campaign_id` | `CampaignResponse` |
| `POST` | `/api/v1/campaigns/{id}/send` | `app/api/campaigns.py` | Dispatch campaign via SendGrid or Dograh | Path: `campaign_id` | `NotificationDeliveryResponse` |
| `GET` | `/api/v1/campaigns/{id}/delivery-status` | `app/api/campaigns.py` | Get delivery status and message logs | Path: `campaign_id` | `NotificationDeliveryResponse` |
| `POST` | `/api/v1/campaigns/dispatch-cohort` | `app/api/campaigns.py` | Batch generate & dispatch to targeted cohort | `CohortCampaignRequest` | `CohortCampaignResponse` |
| `GET` | `/api/v1/dashboard/summary` | `app/api/dashboard.py` | Get live business KPIs & cross-sell metrics | None | `Dict[str, Any]` |
| `GET` | `/api/v1/dashboard/models` | `app/api/dashboard.py` | Get real ML evaluation benchmarks (AUC, etc.)| None | `List[Dict[str, Any]]` |
| `GET` | `/api/v1/products` | `app/api/products.py` | List all 10 banking products in catalog | None | `List[ProductResponse]` |
| `GET` | `/api/v1/products/{id}` | `app/api/products.py` | Get specific banking product details | Path: `product_id` | `ProductResponse` |
| `POST` | `/api/v1/pipeline/run` | `app/api/pipeline.py` | Trigger background 8-step pipeline execution | `PipelineRunRequest` | `PipelineRunResponse` (202 Accepted) |
| `GET` | `/api/v1/pipeline/status/{job_id}`| `app/api/pipeline.py` | Poll pipeline step progress and status | Path: `job_id` | `PipelineStatusResponse` |
| `GET` | `/api/v1/pipeline/results/{job_id}`| `app/api/pipeline.py` | Fetch final results summary of completed job | Path: `job_id` | `PipelineResultsResponse` |
| `GET` | `/api/v1/datasets` | `app/api/datasets.py` | List registered datasets (Demo vs Full) | None | `List[DatasetInfo]` |
| `GET` | `/api/v1/datasets/{id}` | `app/api/datasets.py` | Get specific dataset metadata | Path: `dataset_id` | `DatasetInfo` |

*(Note: All routes are also accessible under `/api/*` for compatibility).*

---

## Section 6 — API Request Lifecycle

### Example 1: Customer Selection & 360 View Loading
1. **Frontend**: User clicks on Customer **C18859** in the Customer 360 dropdown.
2. **Frontend Request**: `GET /api/v1/integration/customers/C18859`
3. **Router** (`app/api/integration.py`): Validates `customer_id` and calls `recommendation_service.get_integration_contract("C18859")`.
4. **Service** (`app/services/recommendation_service.py`):
   - Fetches demographic/financial features via `customer_repository.get_customer_by_id("C18859")`.
   - Passes features to `ml_adapter.predict_contract_items(...)`.
   - Queries `channel_adapter.get_recommended_channel(...)` which calls `ChannelEngine`.
   - Resolves product metadata via `product_asset_service.get_asset_info(...)`.
   - Invokes `genai_service.generate_marketing_message(...)` to build initial campaign copy.
5. **Response**: Returns canonical `IntegrationContract` JSON with demographics, RFM score, recommendations, optimal channel, and copy.

### Example 2: Campaign Generation & Dispatch
1. **Frontend**: Banker clicks **"Generate Campaign"** button.
2. **Frontend Request**: `POST /api/v1/campaigns/generate` with `{ customer_id: "C18859", product: "P001", channel: "email", tone: "professional" }`.
3. **Router** (`app/api/campaigns.py`): Calls `campaign_service.generate_campaign(...)`.
4. **Service** (`app/services/campaign_service.py`):
   - Invokes Gemini API via `genai_service.generate_marketing_message(...)`.
   - Creates a new `CampaignResponse` with status `"generated"`.
   - Persists the campaign in `campaign_repository`.
5. **Approval**: Banker reviews draft and clicks **"Approve"** (`POST /api/v1/campaigns/{id}/approve`).
6. **Dispatch**: Banker clicks **"Send Campaign"** (`POST /api/v1/campaigns/{id}/send`).
7. **Notification Service** (`app/services/notification_service.py`):
   - Verifies customer is in demo allowlist (`C18859` is allowed).
   - Verifies raw product ID is not in copy.
   - For **Email**: Calls `email_service.SendGridEmailProvider.send_email(...)`.
     - Reads local `backend/data/product_assets/P001.png`.
     - Encodes image to Base64 with MIME headers: `disposition: inline`, `content_id: finzo-product-P001`.
     - Renders HTML containing `<img src="cid:finzo-product-P001" ...>`.
     - Calls SendGrid API (`POST https://api.sendgrid.com/v3/mail/send`).
   - For **Voice**: Calls `dograh_voice_service.initiate_call(...)`.
     - Builds dynamic `initial_context` with customer name, product, key benefits, and objections.
     - Calls Dograh API (`POST https://api.dograh.com/api/v1/public/agent/{agent_uuid}`).
8. **Logging**: Saves delivery record to `DeliveryRecordModel` with status `"sent"` and provider message ID.

---

## Section 7 — Database Fundamentals: SQLite vs PostgreSQL

### What is a Relational Database Management System (RDBMS)?
An RDBMS stores data in structured **tables** consisting of **columns** (attributes with defined types) and **rows** (records). It guarantees **ACID properties**:
- **Atomicity**: All operations in a transaction succeed or all roll back.
- **Consistency**: Data adheres to foreign keys, constraints, and data types.
- **Isolation**: Concurrent transactions do not corrupt each other.
- **Durability**: Committed data survives system crashes.

### Current Implementation vs Production Architecture

| Dimension | Current Local Implementation (Finzo Prototype) | Production Enterprise Architecture (PostgreSQL) |
|:---|:---|:---|
| **Database Engine** | **SQLite 3** (`finzo_database.db`) / In-Memory & CSV | **PostgreSQL 15+** (`finzo_db`) |
| **Server Architecture** | Embedded file-based engine inside Python process | Dedicated client-server database daemon on port 5432 |
| **Concurrency** | Single-writer with WAL (Write-Ahead Logging) | Multi-Version Concurrency Control (MVCC) with thousands of concurrent connections |
| **Connection Pooling** | `NullPool` / simple connection | SQLAlchemy `QueuePool` with 20-50 pooled connections |
| **ORM Layer** | **SQLAlchemy 2.0** (Fully mapped models in `app/database/models.py`) | **SQLAlchemy 2.0** (Zero code changes needed to swap) |
| **Driver / Library** | `sqlite3` (built into standard library) | `psycopg2-binary` or `asyncpg` |

> [!IMPORTANT]
> **Panel Clarification**:  
> Finzo's backend is architected using **SQLAlchemy ORM**. The data models in [`backend/app/database/models.py`](file:///e:/Finzo/backend/app/database/models.py) are completely database-agnostic. In local demo mode, SQLite is used for zero-install portability. To deploy to PostgreSQL in production, simply update `DATABASE_URL` in `.env`.

---

## Section 8 — How to Create & Configure PostgreSQL Database

### Step-by-Step Setup Guide for PostgreSQL

#### 1. Install PostgreSQL & Verify Service
```bash
# Ubuntu/Debian
sudo apt update && sudo apt install -y postgresql postgresql-contrib

# macOS (Homebrew)
brew install postgresql@15 && brew services start postgresql@15

# Windows: Download from https://www.postgresql.org/download/windows/
```

#### 2. Create PostgreSQL User and Database
Run inside `psql` shell:
```sql
-- 1. Create dedicated user
CREATE USER finzo_admin WITH PASSWORD 'FinzoSecure2026!';

-- 2. Create database
CREATE DATABASE finzo_db OWNER finzo_admin;

-- 3. Grant full privileges
GRANT ALL PRIVILEGES ON DATABASE finzo_db TO finzo_admin;
```

#### 3. Connection String Breakdown
$$\text{postgresql+psycopg2}://\underbrace{\text{finzo\_admin}}_{\text{User}}:\underbrace{\text{FinzoSecure2026!}}_{\text{Password}}@\underbrace{\text{localhost}}_{\text{Host}}:\underbrace{5432}_{\text{Port}}/\underbrace{\text{finzo\_db}}_{\text{Database}}$$

- `postgresql+psycopg2`: Dialect (PostgreSQL) + DBAPI Driver (`psycopg2`).
- `finzo_admin:FinzoSecure2026!`: Authentication credentials.
- `localhost:5432`: Hostname and default PostgreSQL port.
- `finzo_db`: Database name.

#### 4. Configure `backend/.env`
```env
DATABASE_URL=postgresql+psycopg2://finzo_admin:FinzoSecure2026!@localhost:5432/finzo_db
DATABASE_SOURCE=postgres
```

---

## Section 9 — Database Connection Flow & Engine Lifecycle

### Connection Flow in Finzo (`backend/app/database/connection.py`)

```
FastAPI Request Starts
           │
           ▼
get_db() Dependency Invoked (yield db)
           │
           ▼
SessionLocal() checks SQLAlchemy Connection Pool
           │
           ▼
Acquires TCP Connection to PostgreSQL / File handle to SQLite
           │
           ▼
Repository executes Query (e.g. session.query(Customer360Model).filter(...))
           │
           ▼
   [Did an Error Occur?]
   ├── YES ──► db.rollback() ──► Raise HTTPException
   └── NO  ──► db.commit()
           │
           ▼
finally: db.close() (Connection returned to Pool)
```

### Key Concepts Explained:
1. **Engine (`create_engine`)**: The core interface to the database. It manages connection pooling and translates Python statements into dialect-specific SQL.
2. **Session (`SessionLocal`)**: A transactional scope representing a single conversation with the database.
3. **Connection Pool (`pool_pre_ping=True`)**: Recycles and tests open connections before executing queries to prevent stale connection errors.

---

## Section 10 — Database Tables & ORM Models

Finzo defines **5 core tables** in [`backend/app/database/models.py`](file:///e:/Finzo/backend/app/database/models.py):

| Table Name | Purpose | Primary Key | Foreign Keys | Relationships |
|:---|:---|:---|:---|:---|
| `customer_360` | Stores customer demographic, behavioral, RFM, and financial attributes | `customer_id` (VARCHAR 50) | None | `recommendations`, `campaigns` |
| `products` | Product catalog with eligibility rules and priority scores | `product_id` (VARCHAR 50) | None | `recommendations`, `campaigns` |
| `recommendations` | Ranked product propensity scores generated by ML models | `id` (INTEGER AUTOINCREMENT) | `customer_id` → `customer_360`<br>`product_id` → `products` | Belongs to `Customer360Model` and `ProductModel` |
| `campaign_history`| Generated marketing messages, tones, review states, and metadata | `campaign_id` (VARCHAR 50) | `customer_id` → `customer_360`<br>`product_id` → `products` | Has many `delivery_records` |
| `delivery_records`| Dispatch audit logs, provider message IDs, delivery statuses, errors | `delivery_id` (VARCHAR 100) | `campaign_id` → `campaign_history` | Belongs to `CampaignHistoryModel` |

### Entity-Relationship (ER) Diagram

```
┌───────────────────────────┐         1:N         ┌───────────────────────────┐
│       customer_360        │────────────────────<│      recommendations      │
│ ───────────────────────── │                     │ ───────────────────────── │
│ * customer_id (PK)        │                     │ * id (PK)                 │
│   city, occupation, tenure│                     │   customer_id (FK)        │
│   r_score, f_score, m_scor│                     │   product_id (FK)         │
│   rfm_score, digital_score│                     │   rank, propensity_score  │
│   segment, balance, income│                     │   model_used, cluster_id  │
└─────────────┬─────────────┘                     └─────────────▲─────────────┘
              │                                                 │
              │ 1:N                                             │ N:1
              ▼                                                 │
┌───────────────────────────┐         N:1         ┌─────────────┴─────────────┐
│     campaign_history      │>────────────────────│         products          │
│ ───────────────────────── │                     │ ───────────────────────── │
│ * campaign_id (PK)        │                     │ * product_id (PK)         │
│   customer_id (FK)        │                     │   product_name, category  │
│   product_id (FK)         │                     │   short_desc, key_benefits│
│   channel, execution_chan │                     │   min_income, min_credit  │
│   tone, subject, message  │                     │   cta, risk_level         │
│   status (generated/sent) │                     └───────────────────────────┘
└─────────────┬─────────────┘
              │
              │ 1:N
              ▼
┌───────────────────────────┐
│     delivery_records      │
│ ───────────────────────── │
│ * delivery_id (PK)        │
│   campaign_id (FK)        │
│   customer_id, channel    │
│   provider (sendgrid/dogr)│
│   message_id, status      │
│   sent_at, recipient      │
└───────────────────────────┘
```

---

## Section 11 — The Repository Pattern

### Implemented Repositories (`backend/app/repositories/`)
1. **`CustomerRepository`** (`app/repositories/customer_repository.py`):
   - Loads customer dataset into memory / database.
   - Provides methods: `get_customer(id)`, `get_all_customers(search, is_demo)`, `get_customers_by_segment(segment_id)`.
2. **`ProductRepository`** (`app/repositories/product_repository.py`):
   - Maintains catalog of 10 banking products (`P001` through `P010`).
   - Provides methods: `get_product(id)`, `get_all_products()`.
3. **`CampaignRepository`** (`app/repositories/campaign_repository.py`):
   - Handles campaign draft persistence and status updates.
   - Provides methods: `create_campaign(camp)`, `get_campaign(id)`, `update_campaign(id, data)`, `log_delivery(record)`.

---

## Section 12 — Customer Data Flow

### Lifecycle of Customer C18859

```
[1] Ingestion: CustomerRepository loads C18859 from customer_360 (Age 30, Salaried, High Recency, Credit 745)
      │
      ▼
[2] Segmentation: K-Means assigns C18859 to Cluster 2 ("High Recency")
      │
      ▼
[3] ML Propensity Scoring:
    - XGBoost Card Model evaluates C18859 → P001 Propensity = 0.88 (Rank 1)
    - Personal Loan Model evaluates C18859 → P003 Propensity = 0.62 (Rank 2)
      │
      ▼
[4] Channel Decision: ChannelEngine evaluates Segment 2 + P001 → Optimal Channel = "Email"
      │
      ▼
[5] GenAI Strategy: Gemini builds structured copy for P001 ("Everyday Credit Card") with Tone="Professional"
      │
      ▼
[6] Asset Resolution: ProductAssetService maps P001 → P001.png, CID=finzo-product-P001
      │
      ▼
[7] Dispatch: SendGrid delivers email with Inline CID image attachment to allowlisted demo contact
```

---

## Section 13 — Machine Learning (ML) Integration

### Real Models Utilized in Finzo
Finzo integrates **offline-trained ML model artifacts** located in `ML-Model/ML/`:
1. **K-Means Clustering**: Unsupervised segmentation grouping customers into **8 behavioral clusters** based on RFM and digital engagement scores.
2. **XGBoost (Extreme Gradient Boosting)**: Predicts propensity for Credit Cards (`P001`, `P002`).
3. **LightGBM (Light Gradient Boosted Machine)**: Predicts propensity for Term Deposits & Savings (`P005`, `P008`, `P009`).
4. **CatBoost**: Handles categorical loan features for Personal & Auto Loans (`P003`, `P010`).
5. **Random Forest**: Predicts propensities for Investment & Insurance products (`P006`, `P007`).

### Model Training vs. Model Inference
- **Model Training (Offline / Data Science Pipeline)**: Performed in Jupyter/Python scripts on historical datasets to compute model weights and save `.joblib` / `.pkl` artifacts.
- **Model Inference (Backend Responsibility)**: The backend **NEVER** retrains models on live requests. It loads pre-trained artifacts into memory via [`LocalMLModel`](file:///e:/Finzo/backend/app/models/local_ml_model.py) and executes `.predict_proba()` in sub-millisecond response times.

---

## Section 14 — GenAI Personalization & Guardrails

### GenAI Architecture (`backend/app/services/genai/`)
Finzo utilizes **Google Gemini** (`gemini-3.5-flash-lite`) to generate personalized messages.

```
ML Recommendations + Customer Demographics + Product Catalog
                           │
                           ▼
          Prompt Builder (app/services/genai/prompt.py)
                           │
                           ▼
          Google Gemini API (Structured JSON Schema)
                           │
                           ▼
      Guardrails Validator (app/services/genai/guardrails.py)
       - Strict financial truth verification
       - Blocks hallucinated interest rates
       - Enforces Tone & Channel Immutability
                           │
                           ▼
               Structured MarketingResponse / CallHandoff
```

### Channel Immutability Rule
> [!IMPORTANT]
> **Key Viva Principle**:  
> The **ML Layer and Channel Engine** make the strategic decision (Which product? Which channel?). **GenAI is strictly a copywriter**: it formats and personalizes the message for the pre-determined channel. GenAI is **never** permitted to change the product or channel.

---

## Section 15 — Email Integration (SendGrid + Inline CID Images)

### Why Inline CID Attachments Instead of External Image URLs?
Major email clients (especially **Gmail**) use an aggressive caching image proxy (`GoogleImageProxy`) that frequently blocks external third-party CDN URLs or causes broken image icons.

Finzo solves this using **MIME Multipart Inline CID Embedding**:
1. Local PNG image (`backend/data/product_assets/P001.png`) is read from disk.
2. It is converted to Base64 and attached to the email with MIME headers:
   ```json
   {
     "content": "<BASE64_DATA>",
     "type": "image/png",
     "filename": "P001.png",
     "disposition": "inline",
     "content_id": "finzo-product-P001"
   }
   ```
3. The HTML template references the image locally using the Content-ID:
   ```html
   <img src="cid:finzo-product-P001" alt="Everyday Credit Card" width="600" />
   ```
4. Gmail renders the image directly from the email payload without making external HTTP requests.

---

## Section 16 — SMS Fallback Integration

- If SMS is selected but the SMS gateway is unavailable, Finzo automatically falls back to **AI Voice** (`execution_channel = "ai_voice"`, `fallback_applied = True`, `fallback_reason = "SMS unavailable; AI Voice fallback"`).
- In dry-run mode, SMS logs a `DRY-RUN-SMS-{phone}` record for auditing.

---

## Section 17 — Dograh AI Voice + Vobiz Telephony Integration

### Architecture

$$\text{Finzo Backend} \xrightarrow{\text{REST API}} \text{Dograh AI Voice Agent} \xrightarrow{\text{SIP / WebRTC}} \text{Vobiz Telephony} \xrightarrow{\text{PSTN}} \text{Customer Phone}$$

```python
# Exact payload sent to Dograh (app/services/dograh_voice_service.py)
payload = {
    "phone_number": customer_phone,
    "initial_context": {
        "customer_name": "Jaydeep",
        "product_name": "Everyday Credit Card",
        "cta": "Apply Online",
        "voice_strategy": {
            "opening": "Hello Jaydeep, I am calling from Finzo regarding your everyday spending benefits...",
            "purpose": "Introduce card cashback perks tailored to retail activity",
            "key_benefits": ["5% cashback on groceries", "Zero annual fee first year"],
            "talking_points": ["Matches your frequent UPI transactions"],
            "objection_handling": ["If customer mentions existing card: Highlight zero annual fee"],
            "closing": "Shall I text you the secure activation link?"
        }
    }
}
```

- **Dograh**: Provides the LLM-powered Conversational AI Voice Agent and dialogue management.
- **Vobiz**: Telephony infrastructure provider (SIP trunking and carrier connection) configured inside Dograh.

---

## Section 18 — Environment Variables & Secrets Management

| Variable Name | Purpose | Used In | Sensitive? |
|:---|:---|:---|:---|
| `DATABASE_URL` | Connection string for SQLAlchemy | `app/config.py`, `app/database/connection.py` | Yes |
| `GEMINI_API_KEY` | Authentication key for Google Gemini GenAI | `app/services/genai/prompt.py` | **CRITICAL** |
| `SENDGRID_API_KEY` | SendGrid Email API Key | `app/services/email_service.py` | **CRITICAL** |
| `DOGRAH_API_KEY` | Dograh Voice Platform API Key | `app/services/dograh_voice_service.py` | **CRITICAL** |
| `DOGRAH_AGENT_UUID` | Unique Agent Identifier for Dograh Voice Bot | `app/services/dograh_voice_service.py` | Yes |
| `DEMO_MODE` | Restricts live dispatches to allowlist | `app/services/notification_service.py` | No |
| `ML_MODEL_SOURCE` | Toggle between `"local"` and `"mock"` | `app/models/model_factory.py` | No |

---

## Section 19 — Complete End-to-End System Flow

```
[Browser / Next.js Frontend]
           │
           │  1. User selects customer & clicks "Generate" (POST /api/v1/campaigns/generate)
           ▼
[FastAPI Router: app/api/campaigns.py]
           │
           │  2. Delegate to Service
           ▼
[Campaign Service: app/services/campaign_service.py]
           │
           ├──► 3. Fetch Customer 360 features (app/repositories/customer_repository.py)
           │
           ├──► 4. Run ML Propensity Inference (app/models/local_ml_model.py)
           │
           ├──► 5. Determine Channel via ChannelEngine (app/adapters/channel_adapter.py)
           │
           ├──► 6. Call Google Gemini API for Personalized Copy (app/services/genai_service.py)
           │
           └──► 7. Save Draft Campaign (app/repositories/campaign_repository.py)
           │
           ▼
[Banker Dashboard Review & Approval: POST /api/v1/campaigns/{id}/approve]
           │
           │  8. Banker clicks "Send" (POST /api/v1/campaigns/{id}/send)
           ▼
[Notification Service: app/services/notification_service.py]
           │
           ├──► Channel == "email"  ──► [SendGrid Provider + Local CID Image Embedding]
           │                                 │
           │                                 ▼
           │                             Customer Gmail Inbox
           │
           └──► Channel == "ai_voice"──► [Dograh Voice Service + Dynamic Context]
                                             │
                                             ▼
                                         Vobiz Telephony ──► Customer Phone Call
```

---

## Section 20 — Real Customer Walkthrough (C18859)

1. **Customer ID**: `C18859` (Demo customer in Delhi, age 30, salaried).
2. **K-Means Segment**: Cluster 2 (`High Recency`).
3. **ML Recommendation**: `P001` (`Everyday Credit Card`) with Propensity Score = `0.88` (Rank 1).
4. **Channel Selection**: `email` (Selected deterministically by `ChannelEngine`).
5. **GenAI Output**: Structured email highlighting everyday cashback benefits and digital activation CTA.
6. **Product Asset Resolution**: `P001` maps to `data/product_assets/P001.png`, CID=`finzo-product-P001`.
7. **Delivery**: SendGrid dispatches email with inline MIME image; SendGrid returns HTTP 202 Accepted.

---

## Section 21 — Cohort Campaign Generation & Dispatch

When a banker clicks **"Send to Cohort (Segment 2, Everyday Credit Card, Email)"**:
1. Frontend calls `POST /api/v1/campaigns/dispatch-cohort`.
2. Backend identifies all matching demo customers (e.g. `C18859`, `C25828`).
3. It normalizes all product keys (e.g. `everyday_credit_card` → `P001`) using `ProductAssetService`.
4. It iterates through the cohort, generates personalized copy for each, and immediately executes dispatch through `notification_service.send_campaign`.
5. Every cohort recipient receives their own personalized message with the appropriate inline CID product image.

---

## Section 22 — Error Handling & Defensive Engineering

1. **Safety Checks**: Blocks campaign dispatch if raw product IDs (e.g. `P001`) appear inside user-facing copy.
2. **Demo Gating**: In demo mode, rejects dispatches to non-allowlisted email addresses or phone numbers.
3. **Database Rollback**: `get_db` dependency in `connection.py` automatically executes `db.rollback()` on unhandled exceptions.
4. **Channel Fallback**: Automatically falls back to AI voice if SMS transport fails.

---

## Section 23 — Automated Testing & Quality Assurance

- **Test Framework**: `pytest`
- **Total Tests**: **132 Passing Tests** (0 Failures)
- **Command**: `pytest tests -q`
- **Test Categories**:
  - Unit tests for Pydantic schemas and data validation.
  - Integration tests for SendGrid email rendering and inline CID attachments.
  - Integration tests for Dograh dynamic voice payloads.
  - Real ML model validation tests (AUC-ROC, Rank 1 integrity).
  - End-to-end API pipeline tests.

---

## Section 24 — Security & Privacy Architecture

1. **Zero Hardcoded Secrets**: All API keys loaded via environment variables (`.env`).
2. **PII Masking**: Development logs mask customer email and phone numbers (e.g. `pr****12@gmail.com`).
3. **SQL Injection Immunity**: SQLAlchemy ORM uses parameterized queries exclusively.
4. **Input Validation**: Pydantic models strictly validate types and reject malformed JSON payloads.

---

## Section 25 — Architectural Trade-offs & Panel Justifications

1. **Why FastAPI?**: High performance (ASGI), automatic OpenAPI documentation, native Pydantic schema validation, and modern async support.
2. **Why PostgreSQL in Production?**: ACID compliance, strong relational integrity, connection pooling, and proven scalability for financial data.
3. **Why Inline CID Email Images?**: Bypasses Gmail proxy caching issues and guarantees product images load reliably.
4. **Why Decouple ML from GenAI?**: Ensures ML models handle quantitative risk and propensity decisions while GenAI focuses strictly on language personalization.

---

## Section 26 — Top Panel Questions & Answers

*(See [`docs/BACKEND_PANEL_QUESTIONS.md`](file:///e:/Finzo/docs/BACKEND_PANEL_QUESTIONS.md) for all 50+ questions with detailed spoken responses).*

---

## Section 27 — Rapid Revision Sheet

*(See [`docs/BACKEND_QUICK_REVISION.md`](file:///e:/Finzo/docs/BACKEND_QUICK_REVISION.md) for the 10-point rapid review cards).*

---

## Section 28 — 5-Minute Presentation Script

*(See [`docs/BACKEND_PRESENTATION_SCRIPT.md`](file:///e:/Finzo/docs/BACKEND_PRESENTATION_SCRIPT.md) for the spoken presentation script).*

---

## Section 29 — File-to-Function Mapping

*(See [`docs/BACKEND_FILE_MAP.md`](file:///e:/Finzo/docs/BACKEND_FILE_MAP.md) for the exhaustive function registry).*

---

## Section 30 — Data-Flow Mapping

*(See [`docs/BACKEND_API_FLOW.md`](file:///e:/Finzo/docs/BACKEND_API_FLOW.md) for detailed JSON payloads and data-flow diagrams).*
