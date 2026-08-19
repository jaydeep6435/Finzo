# AI-Powered Banking Cross-Selling & Personalized Marketing Backend Foundation

This is the FastAPI backend foundation skeleton for the **AI-Powered Banking Cross-Selling & Personalized Marketing Platform**. It provides a clean, modular structure and defines all API endpoints and schemas using Pydantic. 

> [!NOTE]
> ML models and GenAI copy-writing services are currently **mocked** and will be replaced by the team's real implementations in future steps.

---

## Folder Structure

The project has been organized with clean separation between routers, services, schemas, and database layers:

```text
backend/
├── app/
│   ├── main.py                     # App entry point, CORS config & health check
│   ├── config.py                   # Pydantic Settings configuration
│   ├── api/                        # API route handlers
│   │   ├── customers.py            # Customer retrieval endpoints (including Customer 360)
│   │   ├── recommendations.py      # ML recommendations & explanation endpoints
│   │   ├── campaigns.py            # GenAI campaign copy generation & status lifecycle
│   │   ├── products.py             # Product catalog retrieval endpoints
│   │   └── dashboard.py            # Dashboard summary KPIs
│   ├── schemas/                    # Pydantic data schemas for requests/responses
│   │   ├── customer.py             # Includes Customer360Response schemas
│   │   ├── product.py              # ProductResponse catalog schemas
│   │   ├── recommendation.py
│   │   └── campaign.py
│   ├── repositories/               # Pluggable Data Access Layer repositories
│   │   ├── customer_repository.py  # Mock/pluggable customer repository
│   │   ├── product_repository.py   # Banking products mock repository
│   │   └── campaign_repository.py  # Shared in-memory campaigns persistence
│   ├── services/                   # Business and ML model mock integration logic
│   │   ├── customer_service.py     # Delegates querying to customer repository
│   │   ├── product_service.py      # Product catalog business layer
│   │   ├── recommendation_service.py # Propensity scores and explanation drivers
│   │   ├── genai_service.py        # Marketing text copy mockup engine
│   │   ├── campaign_service.py     # Delegates persistence to campaign repository
│   │   └── dashboard_service.py    # Summary metrics calculation
│   ├── models/
│   │   └── ml_model.py             # Future ML model base class/interface
│   └── database/
│       ├── connection.py           # Dependency injection for DB session
│       └── models.py               # Future SQLAlchemy DB model definitions
├── tests/                          # Pytest suite
│   ├── conftest.py
│   ├── test_health.py
│   ├── test_customers.py
│   ├── test_recommendations.py
│   ├── test_campaigns.py
│   ├── test_products.py
│   └── test_dashboard.py
├── requirements.txt                # Python package list
├── Dockerfile                      # Production build container config
├── .env.example                    # Sample environment configurations
└── README.md                       # This file
```

---

## Data Architecture & Datasets

`Finzo/Data/` is the **Single Source of Truth** for the application and database seed datasets:

```text
Finzo/
├── Data/                             # Authoritative Application Datasets
│   ├── customer360.csv               # 50,000 Customer profiles & RFM metrics
│   ├── product_catalog.csv           # Master banking product catalog
│   └── campaign_history_.csv         # Historical campaign interactions
│
├── ML-Model/ML/data/output/          # Authoritative Finalized ML Outputs
│   ├── customer_recommendations.json # Precomputed ML recommendations
│   └── customer_recommendations.csv  # Detailed ML recommendations & reasons
```

> [!IMPORTANT]
> The backend references `Data/` via configurable relative paths (`DATA_DIR=../Data`). Legacy duplicate CSV files at the workspace root have been removed to prevent dataset fragmentation.

## Installation & Setup

### Prerequisites
* Python 3.10+
* Virtualenv (recommended)

### Local Development Setup

1. **Clone and navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment**:
   * Windows:
     ```powershell
     python -m venv venv
     .\venv\Scripts\activate
     ```
   * Linux/macOS:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup Environment**:
   ```bash
   copy .env.example .env
   ```

5. **Run the local development server**:
   ```bash
   uvicorn app.main:app --reload
   ```
   * The API will start at `http://127.0.0.1:8000`.
   * Access the interactive API docs (Swagger) at `http://127.0.0.1:8000/docs`.

---

## Running the Test Suite

Run unit and integration tests using `pytest`:
```bash
pytest tests/
```

---

## Running with Docker

1. **Build the Docker Image**:
   ```bash
   docker build -t banking-marketing-backend .
   ```

2. **Run the Container**:
   ```bash
   docker run -p 8000:8000 banking-marketing-backend
   ```

---

## Implemented API Endpoints

### Health check
* `GET /health` - Heartbeat endpoint returning the service status.

### Customers
* `GET /api/customers` - Returns a list of all registered customers.
* `GET /api/customers/{customer_id}` - Returns detail for a specific customer.
* `GET /api/customers/{customer_id}/360` - Returns the unified Customer 360 profile views (demographics, financials, owned products, etc.).

### Products Catalog
* `GET /api/products` - Returns a list of all products in the catalog.
* `GET /api/products/{product_id}` - Returns details for a specific product.

### Recommendations (ML)
* `GET /api/customers/{customer_id}/recommendations` - Returns top product recommendations with propensity scores.
* `GET /api/customers/{customer_id}/recommendations/explanation` - Returns model explanations/key drivers (SHAP factors) for top recommended products.

### GenAI & Campaigns
* `POST /api/campaigns/generate` - Generates draft marketing copy (subject, message copy) customized for the customer.
* `GET /api/campaigns` - Retrieves history of all created campaigns.
* `GET /api/campaigns/{campaign_id}` - Retrieves detail for a specific campaign.
* `PUT /api/campaigns/{campaign_id}` - Modifies campaign message content and changes status to `edited`.
* `POST /api/campaigns/{campaign_id}/approve` - Changes status to `approved`.
* `POST /api/campaigns/{campaign_id}/reject` - Changes status to `rejected`.

### Dashboard
* `GET /api/dashboard/summary` - High-level metrics for dashboard (total customers, active opportunities, segments).

---

## ML Integration Contract & Adapter Specifications

The backend handles integrations with the ML and GenAI models using a strongly-typed adapter layer.

### ML Integration Contract

#### 1. Input Contract
Features are supplied to the model as an extensible dictionary structure mapping keys to demographic/financial/behavioral values:
```json
{
  "customer_id": "C1024",
  "features": {
    "age": 32,
    "income": 850000,
    "balance": 420000,
    "recency": 5,
    "frequency": 47,
    "monetary": 182000,
    "digital_usage": 65
  },
  "segment": null
}
```

#### 2. Output Contract
The propensity prediction results returned by the model must comply with:
* `product`: Non-empty string.
* `probability`: Float value satisfying `0 <= probability <= 1`.
* `rank`: Positive integer >= 1.
* `model_version`: Optional string specifying the model version.
```json
{
  "customer_id": "C1024",
  "model_version": "mock-v1",
  "recommendations": [
    {
      "product": "Premium Credit Card",
      "probability": 0.91,
      "rank": 1
    }
  ]
}
```

#### 3. Explanation Contract
The driver analysis / explainability results returned by the model must comply with:
```json
{
  "product": "Premium Credit Card",
  "score": 0.91,
  "key_factors": [
    "High digital transaction frequency",
    "High monthly spending",
    "Stable income",
    "Low existing credit product penetration"
  ]
}
```

> [!NOTE]
> The backend loads the finalized ML model pipeline outputs from `ML-Model/ML/data/output/customer_recommendations.json` via `LocalMLModel` (subclassing `BaseMLModel`). The ML pipeline benchmarks XGBoost, LightGBM, and Random Forest per product to select the best performing model.

---

### How to Integrate Model Pipelines

#### For the ML Team
1. **Extend the Interface**: Inherit from `BaseMLModel` defined in [ml_model.py](file:///e:/Finzo/backend/app/models/ml_model.py).
2. **Implement `predict()` & `explain()`**:
   - Write your propensity prediction and SHAP calculation pipeline.
   - Return raw outputs matching the specifications above.
3. **Register your model in the Factory**:
   - Open [model_factory.py](file:///e:/Finzo/backend/app/models/model_factory.py).
   - Add your class instantiation mapping for `ML_MODEL_SOURCE` (e.g. `local`, `xgboost`).
4. **Deploy**: Update your deployment configuration environment setting `ML_MODEL_SOURCE=local`.

#### For the GenAI Team
To plug in your LLM copywriting engine (e.g., Gemini, LangChain):
1. **Locate the Service**: Navigate to [genai_service.py](file:///e:/Finzo/backend/app/services/genai_service.py) and modify `GenAIService.generate_marketing_message()`.
2. **Inputs provided by the caller**:
   - `customer_id`: Unique customer identifier.
   - `customer_details`: Full profile dictionary (features, segment, existing products) to inject into the LLM prompt.
   - `product`: Recommended banking product name.
   - `channel`: Preferred channel (`email`, `sms`).
   - `tone`: Voice tone (`friendly`, `professional`, `premium`, `aspirational`).
3. **Expected return values**:
   - `subject`: Header or subject line text.
   - `message`: Body message copy.
   - `reason`: Rationale text explaining why the card/loan was chosen.
   - `status`: Campaign status (`generated` / `sent`).

---

## Dataforge NBP Integration Contract

This backend integrates the final shared contract schema that serves as the single source of truth across ML models, backend APIs, frontend UI pages, and GenAI writing systems.

### Workflow Pipeline

```text
       ML / Product Analytics (K-Means + XGBoost/LightGBM/RF)
                 ↓
      Backend (Unified Integration Endpoint)
                 ↓
      GenAI Copywriter (Copy generation)
                 ↓
      Automated Campaign Delivery (Mock Email / Mock SMS)
                 ↓
      Delivery Status & Campaign History Persistence
```

### Schema Parameters Definition

* **`customer_profile`**: Contains demographics and metadata snapshot fields (`city`, `occupation`, `tenure`, `rfm_score`, `digital_engagement`, `existing_products`, `has_raw_financials`).
* **`customer_profile_segment`**: Contains `cluster_id` (0-7) and `profile_name` mapping representing the K-Means customer cluster assignment.
* **`campaign_angle`**: Represents the messaging target frames (`Digitally Engaged`, `Investment-Oriented`, etc.) and the `historical_conversion_rate`.
* **`recommendations`**: A ranked list of qualified recommended items that passed propensity thresholds and eligibility rules.
* **`conversion_probability`**: Calibrated aggregate conversion likelihood for the top-ranked recommendation item.
* **`priority_score`**: Index calculated to prioritize high-value customer records on the dashboard views.
* **`campaign_context`**: Constraints used to dictate GenAI message construction (`preferred_channel`, `tone`, `objective`).
* **`generated_campaign`**: Nullable object containing details of generated copy (`channel`, `headline`, `message_body`, `call_to_action`, `approval_status`).
* **`model_version`**: Version identifier for auditing model calculations.

### Crucial Integration Rules

> [!WARNING]
> **Segment vs Angle**: `customer_profile_segment` (fixed K-Means behavior cluster) and `campaign_angle` (marketing positioning message) are different concepts and must NOT be used interchangeably.
> 
> **Recommendation Ranking**: The `recommendations` list is strictly pre-sorted by descending probability rank. GenAI COPYWRITERS MUST NOT REORDER THIS LIST, and must write messages targeting the rank-1 (`recommendations[0]`) product.

---

## Mock Email & SMS Delivery

To support local offline evaluation, the backend features a mock campaign notification dispatch pipeline.

### Operational Workflow

```text
  Campaign (Draft / Edited)
            ↓
  Approve (Employee approval gate)
            ↓
  POST /api/campaigns/{campaign_id}/send
            ↓
  Notification Dispatcher (Routing checks)
      ├── email → MockEmailProvider (MOCK-EMAIL-uuid)
      └── sms   → MockSMSProvider   (MOCK-SMS-uuid)
            ↓
  Lightweight Delivery Logs (In-memory persistence)
            ↓
  GET /api/campaigns/{campaign_id}/delivery-status
```

### Key Dispatch Rules

1. **Gatekeeper Validation**: Campaigns cannot be sent unless their review status is exactly `approved`. Attempts to dispatch `draft`, `edited`, or `rejected` campaigns will fail.
2. **Channel Restrictions**: Supported channels are strictly restricted to `email` and `sms`. Other channel values (e.g. `whatsapp`, `in_app`) are rejected by the routing layer.
3. **Double Dispatch Protection**: Sent campaigns are protected from repeated delivery. Second send requests will result in an `HTTP 409 Conflict`.
4. **Offline Mock Architecture**: Dispatches do not interact with SendGrid, Twilio, Vonage, or any external third-party servers. Mock providers generate unique UUID identifiers.
5. **Provider Swapping**: The email and SMS providers implement `BaseEmailProvider` and `BaseSMSProvider` abstract interfaces. Real implementations (e.g. Vonage SMS, SendGrid Email) can replace them later by injecting concrete subclasses without changing campaign core code.

---

## Real ML Integration (Step 6)

The backend directly integrates the finalized ML pipeline artifacts and outputs from the `ML-Model/ML` folder.

### Architectural Overview

```text
  ML Team Artifacts (ML-Model/ML/data/output/customer_recommendations.json)
                                ↓
                 LocalMLModel (Singleton Artifact Loader)
                                ↓
                 MLAdapter (Product ID, Model Name, Cluster Mappings)
                                ↓
               RecommendationService & Integration API
                                ↓
     Dataforge NBP Contract Payload (Single Source of Truth)
```

### Key Integration Rules

1. **Source of Truth**: The `ML-Model/` folder and `ML/data/output/customer_recommendations.json` dataset serve as the ML pipeline source of truth for all 50,000 customers scored during Step 9A execution.
2. **Zero Retraining**: Model scoring, calibration, and thresholding have been completed by the ML team. The FastAPI request pipeline operates in **inference/consumption mode only** and never retrains models, recalculates thresholds, or alters ML ranking.
3. **Product ID Mapping**: ML product IDs (`P001`–`P010`) are mapped at the adapter boundary to canonical string enums:
   - `P001` → `everyday_credit_card`
   - `P002` → `premium_rewards_credit_card`
   - `P003` → `quick_personal_loan`
   - `P004` → `dream_home_loan`
   - `P005` → `secure_fixed_deposit`
   - `P006` → `growth_mutual_fund_plan`
   - `P007` → `family_life_insurance`
   - `P008` → `premium_savings_account`
   - `P009` → `digital_first_savings_account`
   - `P010` → `two_wheeler_auto_loan`
4. **Model Name Mapping**: Human-readable benchmark algorithm names (`LightGBM`, `Random Forest`, `XGBoost`) map directly to backend enums (`lightgbm`, `random_forest`, `xgboost`).
5. **Cluster Segment Mapping**: Numeric K-Means cluster IDs (`0`–`7`) map 1:1 to `CustomerProfileSegment` profile names (`0` → `High Income`, `2` → `High Recency`, etc.).
6. **Configuration**: Set `ML_MODEL_SOURCE=local` in `.env` to enable the real ML pipeline artifact loader. Set `ML_MODEL_SOURCE=mock` for mock unit testing.


