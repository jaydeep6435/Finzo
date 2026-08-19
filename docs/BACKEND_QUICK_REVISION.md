# FINZO — Rapid Viva Revision Sheet (10 Points Each)

---

## 1. Backend in 10 Points
1. **Framework**: Built with **FastAPI** on an asynchronous **ASGI / Uvicorn** server.
2. **Architecture**: 3-Tier Layered Architecture (**Routers** → **Services** → **Repositories**).
3. **Entry Point**: [`backend/app/main.py`](file:///e:/Finzo/backend/app/main.py) registers 8 sub-routers and mounts `/static/product_assets`.
4. **Validation**: **Pydantic** models validate all HTTP request/response payloads automatically.
5. **CORS**: Configured in `main.py` allowing communication with the Next.js React frontend on port 3000.
6. **Endpoints**: **23 distinct REST endpoints** spanning customers, recommendations, campaigns, dashboard, and pipeline.
7. **Execution**: Supports both synchronous single-customer requests and asynchronous 8-step batch pipeline jobs.
8. **Configuration**: Managed via `pydantic-settings` in [`app/config.py`](file:///e:/Finzo/backend/app/config.py), reading `.env`.
9. **Defensive Design**: Automatic rollback on exceptions, input sanitization, and safety checks on copy.
10. **Test Coverage**: **132 automated tests** in `pytest` with 100% pass rate.

---

## 2. PostgreSQL / Database in 10 Points
1. **ORM**: **SQLAlchemy 2.0** declarative base provides database engine independence.
2. **Current State**: SQLite 3 (`finzo_database.db`) / CSV caching for local demo portability.
3. **Production State**: Fully mapped DDL schema ready for **PostgreSQL 15+** on port 5432.
4. **Core Tables**: 5 tables—`customer_360`, `products`, `recommendations`, `campaign_history`, `delivery_records`.
5. **Relationships**: `Customer360` (1:N `recommendations`, 1:N `campaigns`), `CampaignHistory` (1:N `delivery_records`).
6. **Integrity**: Enforced with Primary Keys, Foreign Keys, and `ON DELETE CASCADE`.
7. **Connection Lifecycle**: `get_db()` FastAPI dependency yields a session and closes it in a `finally` block.
8. **Connection Pooling**: Uses `pool_pre_ping=True` to detect and refresh stale connections.
9. **Security**: Parameterized queries through SQLAlchemy prevent SQL injection attacks.
10. **Zero Code Changes**: Switching between SQLite and PostgreSQL only requires updating `DATABASE_URL` in `.env`.

---

## 3. API Flow in 10 Points
1. **Customer 360**: `GET /api/v1/integration/customers/{id}` returns unified demographics, RFM, and recommendations.
2. **Campaign Generation**: `POST /api/v1/campaigns/generate` builds personalized copy with status `"generated"`.
3. **Manual Editing**: `PUT /api/v1/campaigns/{id}` updates message copy and transitions status to `"edited"`.
4. **Approval Gate**: `POST /api/v1/campaigns/{id}/approve` transitions status to `"approved"`.
5. **Rejection Gate**: `POST /api/v1/campaigns/{id}/reject` marks status as `"rejected"`.
6. **Dispatch**: `POST /api/v1/campaigns/{id}/send` triggers SendGrid or Dograh and logs delivery records.
7. **Delivery Status**: `GET /api/v1/campaigns/{id}/delivery-status` retrieves provider message IDs and timestamps.
8. **Cohort Batch Dispatch**: `POST /api/v1/campaigns/dispatch-cohort` batch-targets customers in the same segment.
9. **Dashboard Intelligence**: `GET /api/v1/dashboard/summary` computes live aggregated cross-sell KPIs.
10. **Pipeline Job**: `POST /api/v1/pipeline/run` initiates an asynchronous 8-step background thread execution.

---

## 4. Machine Learning (ML) in 10 Points
1. **Inference Only**: Backend consumes pre-trained model artifacts; it **never** retrains during live requests.
2. **Artifact Location**: Pre-trained `.joblib` files loaded from `ML-Model/ML/`.
3. **Segmentation**: **K-Means Clustering** categorizes customers into 8 behavioral segments.
4. **Credit Cards**: **XGBoost** predicts propensity probabilities for `P001` and `P002`.
5. **Deposits & Savings**: **LightGBM** predicts propensities for `P005`, `P008`, and `P009`.
6. **Loans**: **CatBoost** predicts propensities for `P003` (Personal Loan) and `P010` (Auto Loan).
7. **Investments & Insurance**: **Random Forest** predicts propensities for `P006` and `P007`.
8. **Thresholding**: Products are filtered against calibrated propensity score thresholds before ranking.
9. **Explainability**: SHAP values explain key demographic drivers behind top recommendations.
10. **Channel Engine**: ML decision module selects optimal communication channel (Email vs SMS/Voice).

---

## 5. GenAI Integration in 10 Points
1. **LLM Engine**: Powered by **Google Gemini** (`gemini-3.5-flash-lite`).
2. **Role**: Acts strictly as a **copywriter/personalization engine**, not a strategic decision-maker.
3. **Channel Immutability**: GenAI cannot modify the product or channel determined by ML.
4. **Structured Outputs**: Prompts enforce strict JSON responses conforming to Pydantic schemas.
5. **Copy Formats**: Generates Email marketing copy (`MarketingResponse`) or AI Voice scripts (`CallHandoff`).
6. **Guardrails**: Programmatic validators block fabricated interest rates and unverified financial perks.
7. **Dynamic Context**: Ingests customer name, occupation, tenure, RFM scores, and product benefits.
8. **Voice Strategy**: Generates opening hooks, talking points, objection handling, and closing CTAs.
9. **Caching**: Memory caching prevents redundant LLM API calls for identical segment-product combinations.
10. **Safety Checks**: The backend blocks messages if raw product codes (e.g. `P001`) leak into user-facing text.

---

## 6. Email & Voice Providers in 10 Points
1. **Email Provider**: **SendGrid v3 Mail Send API** handles transactional and marketing delivery.
2. **Broken Image Solution**: Replaced external CDN URLs with **MIME Multipart Inline CID Attachments**.
3. **Local Assets**: High-resolution PNGs (`P001.png`–`P010.png`) stored locally in `data/product_assets/`.
4. **CID Reference**: Email HTML references images via `<img src="cid:finzo-product-Pxxx" ...>`.
5. **Gmail Reliability**: CID attachments completely bypass Gmail's GoogleImageProxy blocking.
6. **Voice Provider**: **Dograh Conversational AI** orchestrates dynamic outbound voice bot calls.
7. **Telephony Carrier**: **Vobiz** provides underlying SIP trunking and PSTN carrier connectivity inside Dograh.
8. **Dynamic Voice Context**: Finzo transmits customer name, product perks, objection handling, and CTA to Dograh.
9. **Demo Allowlist**: `DEMO_MODE=True` restricts live dispatches to allowlisted test contacts only.
10. **Audit Trail**: Every send logs provider message ID, timestamp, and delivery status in `delivery_records`.
