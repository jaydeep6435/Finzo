# FINZO — Backend File-to-Function Architecture Map

This document provides a line-by-line and file-by-file reference for every significant backend component in Finzo.

---

## 1. File-to-Function Registry Table

| File Path | Main Class / Function | Responsibility | Called By | Calls / Communicates With |
|:---|:---|:---|:---|:---|
| `app/main.py` | `FastAPI(app)`, `health_check()` | Application boot, CORS configuration, sub-router registration, static asset mount | Uvicorn ASGI Server | `app/api/*`, `StaticFiles` |
| `app/config.py` | `Settings(BaseSettings)` | Loads and validates environment variables from `.env` (database URLs, API keys, demo flags) | All backend modules | Pydantic Settings, `.env` |
| `app/database/connection.py` | `engine`, `SessionLocal`, `get_db()` | Manages SQLAlchemy engine, connection pooling, SQLite PRAGMA configuration, request session lifecycle | `app/api/*`, Repositories | SQLAlchemy, SQLite / PostgreSQL |
| `app/database/models.py` | `Customer360Model`, `ProductModel`, `RecommendationModel`, `CampaignHistoryModel`, `DeliveryRecordModel` | Defines SQLAlchemy ORM table schemas, primary keys, foreign keys, and relationships | `app/database/connection.py`, Repositories | SQLAlchemy `Base` |
| `app/api/customers.py` | `get_customers()`, `get_customer()`, `get_customer_360()` | REST endpoints for querying customer profiles and Customer 360 views | Next.js Frontend | `app/services/customer_service.py` |
| `app/api/recommendations.py` | `get_customer_recommendations()`, `get_recommendation_explanation()` | REST endpoints for ML propensity recommendations and SHAP explainability | Next.js Frontend | `app/services/recommendation_service.py` |
| `app/api/campaigns.py` | `generate_campaign()`, `approve_campaign()`, `reject_campaign()`, `send_campaign()`, `dispatch_cohort_campaigns()` | REST endpoints for campaign lifecycle, approval gates, dispatch, and cohort execution | Next.js Frontend | `app/services/campaign_service.py`, `app/services/notification_service.py` |
| `app/api/dashboard.py` | `get_dashboard_summary()`, `get_model_benchmarks()` | REST endpoints for cross-sell KPIs, conversion metrics, and ML evaluation benchmarks | Next.js Frontend | `app/services/dashboard_service.py` |
| `app/api/products.py` | `get_products()`, `get_product()` | REST endpoints for the 10 banking products in the catalog | Next.js Frontend | `app/services/product_service.py` |
| `app/api/integration.py` | `get_customer_integration_contract()` | REST endpoint returning unified NBP IntegrationContract specification | Next.js Frontend | `app/services/recommendation_service.py` |
| `app/api/pipeline.py` | `run_pipeline()`, `get_pipeline_status()`, `get_pipeline_results()` | REST endpoints for triggering background 8-step pipeline execution and polling progress | Next.js Frontend | `app/services/pipeline_service.py` |
| `app/api/datasets.py` | `list_datasets()`, `get_dataset()` | REST endpoints describing available datasets (Interactive Demo vs Full Customer Dataset) | Next.js Frontend | None (In-memory registry) |
| `app/services/campaign_service.py` | `CampaignService.generate_campaign()`, `generate_and_dispatch_cohort()` | Orchestrates GenAI copy generation, persists drafts, handles edits/approvals, executes batch cohorts | `app/api/campaigns.py` | `genai_service.py`, `customer_service.py`, `campaign_repository.py`, `notification_service.py` |
| `app/services/customer_service.py` | `CustomerService.get_all_customers()`, `get_customer_by_id()` | Customer query abstraction with search filtering and demo allowlisting | `app/api/customers.py`, `campaign_service.py` | `customer_repository.py` |
| `app/services/dashboard_service.py` | `DashboardService.get_summary_metrics()`, `get_model_benchmarks()` | Computes live dashboard metrics, average acceptance rates, and model benchmark tables | `app/api/dashboard.py` | `customer_repository.py`, `campaign_repository.py`, `product_repository.py` |
| `app/services/demo_contact_service.py` | `DemoContactService.get_contact()`, `is_demo_customer()` | Provides authoritative demo contact information (phone, email) for the 8 demo customer IDs | `notification_service.py`, `email_service.py` | `data/demo_contacts.csv` |
| `app/services/dograh_voice_service.py` | `DograhVoiceService.initiate_call()` | Dispatches outbound AI voice calls via Dograh API with dynamic customer & product context | `notification_service.py` | Dograh Public Agent API (`api.dograh.com`) |
| `app/services/email_service.py` | `SendGridEmailProvider.send_email()`, `build_sendgrid_payload()` | Builds multipart MIME email payloads with inline CID product image attachments and sends via SendGrid | `notification_service.py` | SendGrid Mail Send v3 API, local filesystem PNGs |
| `app/services/genai_service.py` | `GenAIService.generate_marketing_message()` | Coordinates Gemini GenAI message generation, response caching, and structured schema validation | `campaign_service.py`, `recommendation_service.py` | `app/services/genai/*`, Google Gemini API |
| `app/services/genai/prompt.py` | `build_system_instruction()`, `build_prompt()` | Constructs structured system and user prompts with full banking context and strict financial rules | `genai_service.py` | Google Generative AI SDK |
| `app/services/genai/guardrails.py` | `validate_response()` | Enforces financial accuracy, blocks fabricated interest rates, and verifies tone/channel compliance | `genai_service.py` | Pydantic validation |
| `app/services/genai/adapter.py` | `GenAIAdapter.resolve_product()`, `apply_channel_decision()` | Normalizes product keys, adapts copy for Email vs Voice (Call Handoff) | `genai_service.py` | `product_service.py` |
| `app/services/notification_service.py`| `NotificationService.send_campaign()` | Whitelist gating, safety checks against raw IDs, routes execution to Email (SendGrid) or Voice (Dograh) | `app/api/campaigns.py`, `campaign_service.py` | `email_service.py`, `dograh_voice_service.py`, `demo_contact_service.py` |
| `app/services/pipeline_service.py` | `PipelineService.start_pipeline()` | Manages background worker threads executing the 8-step ML → GenAI → Delivery batch pipeline | `app/api/pipeline.py` | Python `threading.Thread`, all backend services |
| `app/services/product_asset_service.py`| `ProductAssetService.resolve_product_id()`, `get_product_image_path()`, `get_product_cid()` | Authoritative source of product IDs (`P001`-`P010`), local PNG asset paths, and CID identifiers | `email_service.py`, `notification_service.py`, `campaign_service.py` | Local filesystem `data/product_assets/` |
| `app/services/product_service.py` | `ProductService.get_all_products()`, `get_product_by_id()` | Product catalog query interface | `app/api/products.py`, `genai_service.py` | `product_repository.py` |
| `app/services/recommendation_service.py`| `RecommendationService.get_integration_contract()`, `get_recommendations()` | Feeds customer features to ML models, maps K-Means cluster names, formats IntegrationContract | `app/api/recommendations.py`, `app/api/integration.py` | `ml_adapter.py`, `channel_adapter.py`, `customer_repository.py` |
| `app/adapters/channel_adapter.py` | `ChannelAdapter.get_recommended_channel()` | Invokes the ML ChannelEngine to deterministically select Email or SMS/Voice | `recommendation_service.py`, `campaign_service.py` | `ML.channel.channel_engine.ChannelEngine` |
| `app/adapters/ml_adapter.py` | `MLAdapter.predict_contract_items()` | Ingests ML model outputs, maps product strings, validates propensities against `MLInputContract` | `recommendation_service.py` | `LocalMLModel`, `MockMLModel` |
| `app/models/local_ml_model.py` | `LocalMLModel.predict()` | Loads trained scikit-learn/XGBoost/LightGBM/CatBoost `.joblib` model artifacts and runs inference | `ml_adapter.py` | Joblib, pre-trained model files |
| `app/models/mock_ml_model.py` | `MockMLModel.predict()` | Generates deterministic mock predictions for unit testing without loading large ML binary weights | `ml_adapter.py` | None |
| `app/models/model_factory.py` | `get_ml_model()` | Factory pattern returning `LocalMLModel` or `MockMLModel` based on `settings.ML_MODEL_SOURCE` | `recommendation_service.py`, `ml_adapter.py` | `LocalMLModel`, `MockMLModel` |
| `app/repositories/customer_repository.py` | `CustomerRepository` | Ingests 50,000 customers from CSV/DB, manages indexing, searching, and demo subset slicing | `customer_service.py`, `recommendation_service.py` | SQLite / PostgreSQL / CSV |
| `app/repositories/campaign_repository.py` | `CampaignRepository` | Stores generated campaigns, delivery logs, status transitions, and customer history | `campaign_service.py`, `notification_service.py` | SQLite / PostgreSQL / In-memory store |
| `app/repositories/product_repository.py` | `ProductRepository` | Manages the 10 static banking product definitions, eligibility rules, and credit score cutoffs | `product_service.py` | SQLite / In-memory store |

---

## 2. Directory Inter-Communication Architecture

```
                 app/main.py
                      │
                      ▼
                  app/api/
               (FastAPI HTTP)
                      │
                      ▼
                 app/services/
             (Business Logic Layer)
            ┌─────────┼─────────┐
            │         │         │
            ▼         ▼         ▼
      app/adapters/ app/models/ app/services/genai/
       (ML/Channel)  (Inference)  (Gemini Prompts)
            │         │         │
            └─────────┼─────────┘
                      │
                      ▼
              app/repositories/
             (Data Access Layer)
                      │
                      ▼
               app/database/
          (SQLAlchemy Connection)
                      │
                      ▼
            SQLite / PostgreSQL
```
