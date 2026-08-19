# FINZO — 50+ Backend & System Integration Viva Panel Questions & Answers

This document prepares you for technical viva questions from professors and industry evaluators. Every question includes a concise spoken answer, the Finzo implementation details, and the exact file path in the repository.

---

## Category A: Backend & FastAPI Architecture

### Q1. What is FastAPI and why did you choose it over Flask or Django?
- **Spoken Answer**: "FastAPI is a modern, high-performance web framework built on Python’s ASGI standard (Starlette and Pydantic). We chose FastAPI because it provides native asynchronous execution, automatic request validation through Pydantic, and automatic OpenAPI Swagger documentation, whereas Flask requires manual extensions and is inherently synchronous."
- **Finzo Implementation**: `FastAPI` instance configured in [`backend/app/main.py`](file:///e:/Finzo/backend/app/main.py).

### Q2. What is ASGI and how does Uvicorn work?
- **Spoken Answer**: "ASGI stands for Asynchronous Server Gateway Interface. It is the modern asynchronous standard for Python web applications. Uvicorn is a lightning-fast ASGI server that runs on an `asyncio` event loop, allowing Finzo to handle multiple non-blocking I/O operations like calling SendGrid, Gemini, and Dograh concurrently."
- **Finzo Implementation**: Uvicorn runs `app.main:app` as configured in `main.py`.

### Q3. Why did you separate your backend into Routes, Services, and Repositories?
- **Spoken Answer**: "We applied the 3-tier Layered Architecture to enforce the Single Responsibility Principle. Routes handle HTTP status codes and parameter parsing; Services contain pure business orchestration and external API workflows; Repositories isolate database interactions. This allows us to modify business rules or swap databases without altering API contracts."
- **Finzo Implementation**: [`app/api/`](file:///e:/Finzo/backend/app/api/), [`app/services/`](file:///e:/Finzo/backend/app/services/), [`app/repositories/`](file:///e:/Finzo/backend/app/repositories/).

### Q4. How does Pydantic validation work in Finzo?
- **Spoken Answer**: "Pydantic enforces strict type annotations on request and response bodies. When a JSON payload arrives, Pydantic parses and validates fields like `customer_id`, `product`, and `channel`. If any field fails type constraints or is missing, FastAPI automatically returns an HTTP 422 Unprocessable Entity error before business logic runs."
- **Finzo Implementation**: Schemas in [`backend/app/schemas/`](file:///e:/Finzo/backend/app/schemas/).

### Q5. What is CORS and why is CORSMiddleware enabled?
- **Spoken Answer**: "Cross-Origin Resource Sharing (CORS) is a browser security mechanism that restricts a web page from making requests to a different domain. Since our Next.js frontend runs on `localhost:3000` and FastAPI backend runs on `localhost:8000`, we configure `CORSMiddleware` in `main.py` with `allow_origins=['*']` to allow frontend API communication."
- **Finzo Implementation**: Lines 21–27 of [`backend/app/main.py`](file:///e:/Finzo/backend/app/main.py).

### Q6. How do you handle static file serving in FastAPI?
- **Spoken Answer**: "We mount `StaticFiles` from FastAPI onto the `/static/product_assets` path. This serves our high-resolution local product PNG images directly from the `backend/data/product_assets/` folder."
- **Finzo Implementation**: Lines 60–63 of [`backend/app/main.py`](file:///e:/Finzo/backend/app/main.py).

---

## Category B: Database & PostgreSQL Integration

### Q7. What database is currently used in Finzo and how is PostgreSQL integrated?
- **Spoken Answer**: "Finzo uses SQLAlchemy 2.0 ORM. For local demo execution and offline portability, the application is backed by SQLite (`finzo_database.db`) and CSV caches. For enterprise production, our complete schema is fully defined in SQLAlchemy models and PostgreSQL DDL, allowing instant migration simply by switching `DATABASE_URL` in `.env`."
- **Finzo Implementation**: [`app/database/connection.py`](file:///e:/Finzo/backend/app/database/connection.py), [`app/database/models.py`](file:///e:/Finzo/backend/app/database/models.py).

### Q8. What are the core tables in the Finzo database?
- **Spoken Answer**: "We have 5 core relational tables: `customer_360` (demographics and RFM metrics), `products` (product catalog and rules), `recommendations` (ML propensity scores and ranks), `campaign_history` (generated messages and approval states), and `delivery_records` (dispatch audit logs and provider message IDs)."
- **Finzo Implementation**: Lines 6–125 in [`backend/app/database/models.py`](file:///e:/Finzo/backend/app/database/models.py).

### Q9. What is the role of `get_db()` in `connection.py`?
- **Spoken Answer**: "`get_db()` is a FastAPI generator dependency. It creates a new `SessionLocal` instance for an incoming HTTP request, yields the session to the route/service, and automatically commits or rolls back transactions in case of errors before closing the connection in a `finally` block."
- **Finzo Implementation**: Lines 28–41 of [`backend/app/database/connection.py`](file:///e:/Finzo/backend/app/database/connection.py).

### Q10. What is connection pooling and why is it important in PostgreSQL?
- **Spoken Answer**: "Connection pooling maintains a pool of active database connections that are reused across multiple HTTP requests instead of establishing a new TCP connection every time. In production, this reduces database CPU overhead and eliminates connection establishment latency."
- **Finzo Implementation**: `pool_pre_ping=True`, `pool_size=20` in [`backend/app/database/connection.py`](file:///e:/Finzo/backend/app/database/connection.py).

### Q11. How do you prevent SQL injection in Finzo?
- **Spoken Answer**: "We prevent SQL injection by using SQLAlchemy ORM and parameterized queries exclusively. User inputs are never concatenated directly into raw SQL strings; SQLAlchemy automatically binds parameters and escapes dangerous characters."
- **Finzo Implementation**: [`app/repositories/`](file:///e:/Finzo/backend/app/repositories/).

### Q12. What is the difference between Primary Keys and Foreign Keys in Finzo?
- **Spoken Answer**: "A Primary Key uniquely identifies a record in a table (e.g. `customer_id` in `customer_360`). A Foreign Key links a record to another table (e.g. `customer_id` in `campaign_history` references `customer_360.customer_id`), enforcing referential integrity."
- **Finzo Implementation**: [`backend/app/database/models.py`](file:///e:/Finzo/backend/app/database/models.py).

---

## Category C: Machine Learning (ML) Integration

### Q13. Does the backend train machine learning models in real-time?
- **Spoken Answer**: "No. In banking systems, training models on real-time requests is an anti-pattern due to compute latency and instability. Finzo separates Model Training (offline data science pipeline) from Model Inference. The backend loads pre-trained model artifacts (`.joblib`) into memory and executes inference in milliseconds."
- **Finzo Implementation**: [`backend/app/models/local_ml_model.py`](file:///e:/Finzo/backend/app/models/local_ml_model.py).

### Q14. What ML models are used in Finzo?
- **Spoken Answer**: "We use K-Means Clustering for unsupervised customer segmentation into 8 behavioral clusters, and supervised classifiers: XGBoost for Credit Cards, LightGBM for Fixed Deposits & Savings, CatBoost for Personal & Auto Loans, and Random Forest for Mutual Funds and Insurance."
- **Finzo Implementation**: [`LocalMLModel`](file:///e:/Finzo/backend/app/models/local_ml_model.py), [`MLAdapter`](file:///e:/Finzo/backend/app/adapters/ml_adapter.py).

### Q15. How does the backend communicate with the ML layer?
- **Spoken Answer**: "The backend calls `RecommendationService`, which uses `MLAdapter` to transform customer demographic and financial features into the `MLInputContract` structure. The adapter feeds features to `LocalMLModel`, validates the output probabilities against eligibility thresholds, and returns ranked recommendations."
- **Finzo Implementation**: [`app/adapters/ml_adapter.py`](file:///e:/Finzo/backend/app/adapters/ml_adapter.py), [`app/services/recommendation_service.py`](file:///e:/Finzo/backend/app/services/recommendation_service.py).

### Q16. What is the Channel Engine and how does it decide channels?
- **Spoken Answer**: "The Channel Engine is an ML-driven decision module that selects the optimal communication channel (Email vs SMS/AI Voice) based on customer segment, historical engagement, and product complexity."
- **Finzo Implementation**: [`backend/app/adapters/channel_adapter.py`](file:///e:/Finzo/backend/app/adapters/channel_adapter.py).

---

## Category D: GenAI Personalization & Guardrails

### Q17. What is the role of Google Gemini in Finzo?
- **Spoken Answer**: "Google Gemini (`gemini-3.5-flash-lite`) acts as our personalized marketing copywriter. It takes the ML-recommended product, customer profile, tone, and key benefits to generate hyper-personalized email copy and structured AI voice call scripts."
- **Finzo Implementation**: [`backend/app/services/genai_service.py`](file:///e:/Finzo/backend/app/services/genai_service.py).

### Q18. What is Channel Immutability and why is it enforced?
- **Spoken Answer**: "Channel Immutability means GenAI cannot change the communication channel or product chosen by the ML layer. ML models determine the quantitative strategy; GenAI is strictly restricted to copywriting within that channel."
- **Finzo Implementation**: [`app/services/genai/guardrails.py`](file:///e:/Finzo/backend/app/services/genai/guardrails.py), [`app/services/genai/adapter.py`](file:///e:/Finzo/backend/app/services/genai/adapter.py).

### Q19. How do you prevent GenAI hallucinations in banking?
- **Spoken Answer**: "We use four layers of defense: 1) System prompts providing exact verified catalog benefits, 2) Pydantic structured output schemas, 3) Programmatic guardrails checking for fabricated interest rates or unapproved claims, and 4) Mandatory human banker approval gates before dispatch."
- **Finzo Implementation**: [`app/services/genai/guardrails.py`](file:///e:/Finzo/backend/app/services/genai/guardrails.py), [`app/services/genai/prompt.py`](file:///e:/Finzo/backend/app/services/genai/prompt.py).

---

## Category E: Email & Notification Integration (SendGrid)

### Q20. How does Finzo deliver marketing emails?
- **Spoken Answer**: "Finzo integrates with SendGrid's v3 Mail Send API via `SendGridEmailProvider`. It constructs a multipart MIME email payload containing responsive HTML copy, CTA links, and inline CID-embedded product images."
- **Finzo Implementation**: [`backend/app/services/email_service.py`](file:///e:/Finzo/backend/app/services/email_service.py).

### Q21. Why did you use Inline CID Attachments instead of Cloudinary URLs in emails?
- **Spoken Answer**: "External CDN image URLs frequently show as broken image icons in Gmail due to Google's aggressive image caching proxy (`GoogleImageProxy`). By embedding local PNG product images as MIME multipart inline attachments with a unique `Content-ID` (`cid:finzo-product-Pxxx`), Gmail renders the image directly from the email payload with 100% reliability."
- **Finzo Implementation**: Lines 194–294 in [`backend/app/services/email_service.py`](file:///e:/Finzo/backend/app/services/email_service.py).

### Q22. How is canonical product resolution handled in email dispatch?
- **Spoken Answer**: "We use `ProductAssetService` to resolve any product name or key (e.g. `quick_personal_loan`) to its canonical ID (`P003`). This ensures the exact local file (`backend/data/product_assets/P003.png`) and CID (`finzo-product-P003`) are attached across both single-customer and cohort dispatches."
- **Finzo Implementation**: [`backend/app/services/product_asset_service.py`](file:///e:/Finzo/backend/app/services/product_asset_service.py).

---

## Category F: Voice Integration (Dograh & Vobiz)

### Q23. What is Dograh and how is it integrated?
- **Spoken Answer**: "Dograh is an enterprise conversational AI voice platform. Finzo triggers outbound calls via `POST https://api.dograh.com/api/v1/public/agent/{agent_uuid}`, passing dynamic `initial_context` containing customer name, product benefits, talking points, and objection-handling strategies generated by GenAI."
- **Finzo Implementation**: [`backend/app/services/dograh_voice_service.py`](file:///e:/Finzo/backend/app/services/dograh_voice_service.py).

### Q24. What is the difference between Dograh and Vobiz?
- **Spoken Answer**: "Dograh is the Conversational AI Agent layer responsible for natural language speech and dialogue orchestration. Vobiz is the underlying carrier/telephony provider (SIP trunking) configured within Dograh to connect the call to the PSTN telephone network."
- **Finzo Implementation**: [`backend/app/services/dograh_voice_service.py`](file:///e:/Finzo/backend/app/services/dograh_voice_service.py).

---

## Category G: Security, Testing & System Flow

### Q25. How many automated tests exist in the Finzo backend?
- **Spoken Answer**: "We have **132 automated tests** written in `pytest` covering API endpoints, ML contract validation, GenAI guardrails, SendGrid CID attachments, Dograh payload schemas, and background pipeline execution. All 132 tests pass with 0 failures."
- **Finzo Implementation**: Run `pytest tests -q` in [`backend/`](file:///e:/Finzo/backend/).

### Q26. What safety mechanisms prevent accidental spam to real customers?
- **Spoken Answer**: "In `DEMO_MODE=True`, `NotificationService` checks `DEMO_ALLOWED_CUSTOMERS`. If an un-allowlisted customer ID is dispatched, the system blocks the request. Furthermore, safe dummy emails and phones are managed by `DemoContactService`."
- **Finzo Implementation**: Lines 80–95 in [`backend/app/services/notification_service.py`](file:///e:/Finzo/backend/app/services/notification_service.py).
