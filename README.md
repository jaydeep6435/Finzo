<div align="center">

# 🏦 FINZO
### **AI-Powered Banking Cross-Selling & Personalized Marketing Platform**

*Next-Generation Next-Best-Product (NBP) Orchestration Engine Connecting Machine Learning Decisioning, Generative AI Personalization, and Multi-Channel Communication Gateways.*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-16.3-black.svg?style=for-the-badge&logo=next.js&logoColor=white)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19.2-61DAFB.svg?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6.svg?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-v4.0-38B2AC.svg?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00.svg?style=for-the-badge&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-4169E1.svg?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-3.5_Flash_Lite-8E75C2.svg?style=for-the-badge&logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)
[![SendGrid](https://img.shields.io/badge/SendGrid-v3_Mail_Send-0080FF.svg?style=for-the-badge&logo=twilio&logoColor=white)](https://sendgrid.com/)
[![Dograh AI](https://img.shields.io/badge/Dograh-Conversational_Voice-FF6B6B.svg?style=for-the-badge)](https://dograh.com/)
[![Tests](https://img.shields.io/badge/Pytest-132%2F132_Passing-brightgreen.svg?style=for-the-badge&logo=pytest&logoColor=white)](file:///e:/Finzo/backend/tests)

<br/>

**[Live Overview](#-system-architecture) • [Interactive API Explorer](#-interactive-api-explorer) • [ML & GenAI Engine](#-machine-learning--decision-engine) • [Omni-Channel Gateways](#-enterprise-communication-gateways) • [Local Setup](#-installation--quick-start) • [Viva Guide](#-viva--panel-defense-toolkit)**

</div>

---

## 🎯 Executive Summary & Philosophy

Traditional retail banking cross-selling suffers from severe friction: generic blast marketing, uncalibrated product recommendations, high unsubscribe rates, and fragmented dispatch tools. Every customer receives the exact same credit card flyer regardless of financial standing or life stage.

**Finzo solves this through algorithmic precision:**

$$\text{Right Customer} \xrightarrow{\text{ML Segmentation}} \text{Right Product} \xrightarrow{\text{Propensity Calibration}} \text{Right Channel} \xrightarrow{\text{Channel Engine}} \text{Tailored Message} \xrightarrow{\text{GenAI Guardrails}}$$

1. **Separation of Concerns**: Machine Learning *decides* the product and channel; Generative AI (Google Gemini) *crafts* hyper-personalized human copy. GenAI is cryptographically bounded by **Channel Immutability** and cannot override ML decisions.
2. **Human-in-the-Loop (HITL) Governance**: Campaign managers can review, edit, approve, or reject drafts before single or batch cohort dispatch.
3. **Enterprise Deliverability**: High-deliverability SendGrid v3 pipeline utilizing **Base64 Inline CID Multipart Attachments** to conquer Gmail image blocking, alongside **Dograh Conversational Voice AI** for dynamic phone outbound engagements.
4. **Production Readiness**: Built on FastAPI ASGI asynchronous architecture, backing 50,000 scored customer profiles, 5 relational SQLAlchemy models, and seamless migration path to PostgreSQL 15+.

---

## 🏗️ System Architecture

Finzo employs a decoupled **3-Tier Layered Architecture** with strict boundaries between Presentation, API Routing, Domain Business Logic, and Data Persistence.

```mermaid
graph TB
    subgraph Presentation_Layer["🎨 Presentation Layer (Next.js 16 + React 19)"]
        UI_Cust["Customer 360 & Demographics"]
        UI_Rev["HITL Campaign Review Gate"]
        UI_Dash["Executive Analytics & KPIs"]
        UI_Batch["Cohort Batch Dispatch Console"]
    end

    subgraph API_Layer["⚡ Backend Gateway (FastAPI ASGI / Uvicorn)"]
        Router_Cust["/api/v1/customers"]
        Router_Rec["/api/v1/recommendations"]
        Router_Camp["/api/v1/campaigns"]
        Router_Pipe["/api/v1/pipeline"]
        Router_Dash["/api/v1/dashboard"]
    end

    subgraph Service_Layer["🧠 Business & Intelligence Services"]
        Svc_Cust["CustomerService"]
        Svc_Rec["RecommendationService"]
        Svc_Camp["CampaignService"]
        Svc_GenAI["GenAIService + Guardrails"]
        Svc_Notif["NotificationService"]
        Svc_Asset["ProductAssetService"]
    end

    subgraph Intelligence_Layer["🤖 Model Inference & Generative AI"]
        ML_KMeans["K-Means Segmentation (8 Clusters)"]
        ML_Propensity["Propensity Ensemble (XGBoost/LightGBM/CatBoost/RF)"]
        ML_Channel["Channel Decision Engine"]
        LLM_Gemini["Google Gemini (gemini-3.5-flash-lite)"]
    end

    subgraph Persistence_Layer["💾 Data Persistence Layer (SQLAlchemy 2.0)"]
        Repo_Cust["CustomerRepository (50,000 Records)"]
        Repo_Camp["CampaignRepository (Drafts & Status)"]
        Repo_Prod["ProductRepository (P001-P010 Catalog)"]
        DB_Store[("SQLite 3 Dev / PostgreSQL 15+ Enterprise")]
    end

    subgraph Gateways_Layer["🚀 Multi-Channel Delivery Gateways"]
        Gate_Email["SendGrid Mail Send v3 (Inline CID Attachments)"]
        Gate_Voice["Dograh AI Voice Telephony (Dynamic Context)"]
        Target_User[("End Customer (Inbox & Phone)")]
    end

    Presentation_Layer <==>|HTTP / REST JSON| API_Layer
    API_Layer --> Service_Layer
    Service_Layer --> Intelligence_Layer
    Service_Layer --> Persistence_Layer
    Persistence_Layer --> DB_Store
    Svc_Notif --> Gateways_Layer
    Gateways_Layer --> Target_User
```

---

## 🔄 Campaign Approval & Delivery State Machine

Every marketing action in Finzo follows an immutable, auditable state machine preventing accidental dispatches or unauthorized claims:

```mermaid
stateDiagram-v2
    [*] --> Generated: POST /api/v1/campaigns/generate (Gemini GenAI)
    Generated --> Edited: PUT /api/v1/campaigns/{id} (Banker Polish)
    Generated --> Approved: POST /api/v1/campaigns/{id}/approve
    Edited --> Approved: POST /api/v1/campaigns/{id}/approve
    Generated --> Rejected: POST /api/v1/campaigns/{id}/reject
    Edited --> Rejected: POST /api/v1/campaigns/{id}/reject

    Approved --> Dispatching: POST /api/v1/campaigns/{id}/send
    
    state Dispatching {
        [*] --> CheckChannel
        CheckChannel --> SendGrid_Email: Channel == Email
        CheckChannel --> Dograh_Voice: Channel == Voice
        SendGrid_Email --> MIME_Packaging: Base64 CID Inline PNG
        Dograh_Voice --> Dynamic_Context: Payload Injection
        MIME_Packaging --> DeliveryRecord
        Dynamic_Context --> DeliveryRecord
    }

    Dispatching --> Dispatched: HTTP 202 Accepted / Success
    Dispatching --> Failed: Gateway Failure / Timeout
    Dispatched --> Delivered: Verified Delivery Webhook/Polling
    Rejected --> [*]
    Delivered --> [*]
```

---

## ⚡ Interactive API Explorer

<details>
<summary><b>🔍 1. Customer 360 & Recommendations <code>GET /api/v1/integration/customers/{id}</code></b> (Click to expand)</summary>

Returns a unified Next-Best-Product (NBP) contract including demographics, RFM metrics, precomputed propensity recommendations, and the ML-assigned channel.

```bash
curl -X GET "http://localhost:8000/api/v1/integration/customers/C18859" \
     -H "Accept: application/json"
```

**Response Payload (`200 OK`):**
```json
{
  "customer_id": "C18859",
  "name": "Harsh Patil",
  "age": 34,
  "gender": "Male",
  "income": 85000.0,
  "credit_score": 745,
  "account_balance": 182500.0,
  "cluster_id": 2,
  "cluster_name": "High Recency & Engagement",
  "recommended_channel": "Email",
  "best_contact_time": "Evening (6 PM - 8 PM)",
  "recommendations": [
    {
      "product_id": "P001",
      "product_name": "Everyday Credit Card",
      "propensity_score": 0.884,
      "rank": 1,
      "reasons": [
        "High retail transaction frequency",
        "Excellent credit profile (745)",
        "Zero prior credit card ownership"
      ]
    },
    {
      "product_id": "P006",
      "product_name": "Growth Mutual Fund Plan",
      "propensity_score": 0.642,
      "rank": 2,
      "reasons": [
        "High monthly savings surplus",
        "Long-term liquidity buffer"
      ]
    }
  ]
}
```
</details>

<details>
<summary><b>🤖 2. GenAI Campaign Generation <code>POST /api/v1/campaigns/generate</code></b> (Click to expand)</summary>

Triggers Google Gemini to synthesize personalized marketing copy based on customer demographics, product features, and ML-assigned channel with programmatic financial guardrails.

```bash
curl -X POST "http://localhost:8000/api/v1/campaigns/generate" \
     -H "Content-Type: application/json" \
     -d '{
       "customer_id": "C18859",
       "product_id": "P001",
       "channel": "Email"
     }'
```

**Response Payload (`201 Created`):**
```json
{
  "campaign_id": "camp_e9a1b2c3d4",
  "customer_id": "C18859",
  "product_id": "P001",
  "channel": "Email",
  "status": "generated",
  "subject": "Harsh, unlock 5% cashback on everyday essentials with Finzo Everyday Card",
  "headline": "Maximize Your Daily Spends in Delhi",
  "opening": "Hi Harsh, as a valued Finzo banking customer, you are pre-approved for our Everyday Credit Card.",
  "key_benefits": [
    "5% accelerated rewards on grocery & dining",
    "Zero annual fee in Year 1 on ₹50,000 spend",
    "Instant digital card issuance via Finzo App"
  ],
  "value_statement": "Tailored for your spending habits to turn everyday expenses into instant rewards.",
  "call_to_action": "Claim Your Pre-Approved Card",
  "landing_page_url": "https://finzo.bank/products/P001",
  "image_url": "cid:finzo-product-P001"
}
```
</details>

<details>
<summary><b>🛡️ 3. Human-in-the-Loop (HITL) Campaign Review Gates</b> (Click to expand)</summary>

Finzo enforces institutional governance: campaigns cannot be dispatched without an explicit audit trail.

**Approve Campaign:**
```bash
curl -X POST "http://localhost:8000/api/v1/campaigns/camp_e9a1b2c3d4/approve" \
     -H "Content-Type: application/json" \
     -d '{"reviewer": "senior_banker_01", "notes": "Approved for prime customer segment."}'
```

**Edit Draft Copy:**
```bash
curl -X PUT "http://localhost:8000/api/v1/campaigns/camp_e9a1b2c3d4" \
     -H "Content-Type: application/json" \
     -d '{
       "subject": "Exclusive Card Pre-Approval: Up to ₹10,000 annual cashback",
       "call_to_action": "Apply in 2 Minutes"
     }'
```

**Reject Campaign:**
```bash
curl -X POST "http://localhost:8000/api/v1/campaigns/camp_e9a1b2c3d4/reject" \
     -H "Content-Type: application/json" \
     -d '{"reason": "Customer submitted recent credit limit increase."}'
```
</details>

<details>
<summary><b>🚀 4. Omni-Channel Dispatch <code>POST /api/v1/campaigns/{id}/send</code></b> (Click to expand)</summary>

Dispatches approved campaigns via the determined channel with full payload integrity.

```bash
curl -X POST "http://localhost:8000/api/v1/campaigns/camp_e9a1b2c3d4/send" \
     -H "Accept: application/json"
```

**Response Payload (`200 OK`):**
```json
{
  "campaign_id": "camp_e9a1b2c3d4",
  "status": "dispatched",
  "channel": "Email",
  "provider": "SendGrid",
  "provider_message_id": "SG.7x91k2j_Q12m.abc123def",
  "dispatched_at": "2026-09-23T18:30:00Z",
  "recipient": "harshpatil2519@gmail.com",
  "cid_attachment_injected": true
}
```
</details>

<details>
<summary><b>👥 5. Cohort Batch Dispatch <code>POST /api/v1/campaigns/dispatch-cohort</code></b> (Click to expand)</summary>

Targets all qualified customers within an RFM/K-Means cluster with batch execution and delivery reporting.

```bash
curl -X POST "http://localhost:8000/api/v1/campaigns/dispatch-cohort" \
     -H "Content-Type: application/json" \
     -d '{
       "cluster_id": 2,
       "product_id": "P001",
       "limit": 10
     }'
```
</details>

<details>
<summary><b>📊 6. Executive Dashboard & Live Analytics <code>GET /api/v1/dashboard/summary</code></b> (Click to expand)</summary>

Returns real-time platform metrics, campaign conversion velocity, and channel distribution.

```bash
curl -X GET "http://localhost:8000/api/v1/dashboard/summary"
```

**Response Payload (`200 OK`):**
```json
{
  "total_customers": 50000,
  "scored_recommendations": 15647,
  "active_campaigns": 342,
  "campaigns_dispatched": 218,
  "overall_conversion_rate": 0.0708,
  "channel_split": {
    "Email": 0.68,
    "Voice": 0.32
  },
  "top_recommended_products": [
    {"product_id": "P006", "name": "Growth Mutual Fund Plan", "count": 4275},
    {"product_id": "P005", "name": "Secure Fixed Deposit", "count": 2442},
    {"product_id": "P003", "name": "Quick Personal Loan", "count": 941}
  ]
}
```
</details>

---

## 🧠 Machine Learning & Decision Engine

Finzo does not use naive rules or LLMs for financial decisioning. Instead, it relies on a battle-tested ML pipeline trained on historical banking interactions.

```mermaid
flowchart LR
    subgraph Data["1. Data Ingestion"]
        D1["50,000 Customers"]
        D2["143,725 Interactions"]
        D3["10 Products Catalog"]
    end

    subgraph Segmentation["2. Clustering"]
        KM["K-Means (k=8)"]
        S_Profile["RFM Behavioral Segments"]
    end

    subgraph Propensity["3. Propensity Engine"]
        M1["XGBoost (Credit Cards)"]
        M2["LightGBM (Deposits)"]
        M3["CatBoost (Loans)"]
        M4["Random Forest (Investments)"]
    end

    subgraph Policy["4. Policy & Calibration"]
        CAL["Sigmoid Calibration"]
        THR["Product Thresholds"]
        ELIG["Eligibility Filter (Age, Income, Credit)"]
        OWN["Ownership Filter"]
    end

    subgraph Output["5. Decision Payload"]
        NBP["Top-3 Calibrated Recommendations"]
        CHAN["Channel Engine (Email vs Voice)"]
    end

    Data --> Segmentation
    Segmentation --> Propensity
    Propensity --> Policy
    Policy --> Output
```

### 1. K-Means Customer Segmentation (8 Segments)
Customers are clustered based on Recency, Frequency, Monetary (RFM) metrics, tenure, and digital usage:
- **Cluster 0**: Dormant Depositors (Low recency, high average balance)
- **Cluster 1**: Digital Natives (High mobile app logins, low credit card penetration)
- **Cluster 2**: High Recency & Spending (Active transactors, ideal for premium credit products)
- **Cluster 3**: Conservative Savers (Fixed-deposit prone, low risk tolerance)
- **Cluster 4**: Aspirant Borrowers (Credit-seeking, personal & two-wheeler loan affinity)
- **Cluster 5**: Affluent Investors (High liquid net-worth, mutual fund & insurance candidates)
- **Cluster 6**: Home Builders (Mortgage & long-term secured credit affinity)
- **Cluster 7**: New-to-Bank Transactors (Onboarding phase, digital account features)

### 2. Multi-Model Propensity Matrix (P001–P010)

| Product Code | Product Name | Category | Primary Algorithm | Validation PR-AUC | Optimal Cutoff |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **P001** | Everyday Credit Card | Credit Card | **XGBoost Classifier** | 0.812 | 0.65 |
| **P002** | Premium Rewards Credit Card | Credit Card | **XGBoost Classifier** | 0.789 | 0.72 |
| **P003** | Quick Personal Loan | Personal Loan | **CatBoost Classifier** | 0.841 | 0.60 |
| **P004** | Dream Home Loan | Home Loan | **Random Forest** | 0.774 | 0.70 |
| **P005** | Secure Fixed Deposit | Fixed Deposit | **LightGBM Classifier** | 0.865 | 0.55 |
| **P006** | Growth Mutual Fund Plan | Investment | **Random Forest** | 0.828 | 0.58 |
| **P007** | Family Life Insurance | Life Insurance | **Random Forest** | 0.793 | 0.62 |
| **P008** | Premium Savings Account | Savings Account | **LightGBM Classifier** | 0.819 | 0.60 |
| **P009** | Digital-First Savings Account | Savings Account | **LightGBM Classifier** | 0.835 | 0.55 |
| **P010** | Two-Wheeler Auto Loan | Auto Loan | **CatBoost Classifier** | 0.852 | 0.58 |

### 3. Rigorous Eligibility & Policy Guardrails
- **Sigmoid Probability Calibration**: Raw tree probability outputs are scaled to reflect true empirical conversion frequencies.
- **Hard Eligibility Cutoffs**: Evaluates raw age, monthly income, credit score, and minimum balance against business guidelines before ML ranking.
- **Ownership Exclusion**: Automatically excludes products the customer already holds.

---

## 🤖 Generative AI & Enterprise Guardrails

Finzo integrates **Google Gemini** (`gemini-3.5-flash-lite`) strictly for language synthesis, ensuring that AI enhances creativity without risking financial misrepresentation.

<details>
<summary><b>🛡️ Deep Dive: The 3 Pillars of Finzo GenAI Guardrails</b> (Click to expand)</summary>

### 1. Channel Immutability
Under no circumstances is the LLM allowed to change or suggest an alternative product or delivery channel. The ML-selected product and channel are passed in the prompt system instruction as immutable constants.

### 2. Hallucination & Interest Rate Verifier
Financial regulations (e.g., RBI, FINRA) strictly penalize false claims:
- Prompt templates inject verified catalog attributes (`interest_rate`, `joining_fee`, `key_benefits`).
- Post-generation regex and semantic validators inspect the LLM output: if an unapproved interest rate (e.g., "0.5% personal loan") is detected, the draft is immediately quarantined for manual compliance review.

### 3. Structured Pydantic Outputs
All LLM prompts enforce strict JSON schemas (`MarketingResponse` or `CallHandoff`). The response is parsed directly into typed Pydantic models before persistence.

```python
class MarketingResponse(BaseModel):
    subject: str = Field(..., max_length=100)
    headline: str = Field(..., max_length=120)
    opening: str
    key_benefits: List[str] = Field(..., min_items=2, max_items=4)
    value_statement: str
    call_to_action: str = Field(..., max_length=35)
```
</details>

---

## 📬 Enterprise Communication Gateways

<details>
<summary><b>📧 1. SendGrid Mail Send v3 with Inline CID Attachments</b> (Click to expand)</summary>

### The Gmail Image Blocking Challenge
Modern email clients (especially Google Gmail and Google Workspace) block external images hosted on public CDNs or untrusted domains by default, resulting in ugly broken image squares and severely reduced click-through rates.

### The Finzo CID Pipeline Solution
Finzo solves this with a **Zero-External-Dependency Inline MIME Pipeline**:
1. When a campaign targeting product `P001` is approved, `ProductAssetService` resolves local asset `data/product_assets/P001.png`.
2. The image binary is read, validated, and converted to Base64 in-memory.
3. It is attached to the SendGrid v3 payload as an `inline` disposition with Content-ID `finzo-product-P001`.
4. The generated HTML references `<img src="cid:finzo-product-P001" />`.
5. **Result**: Gmail renders the high-resolution product creative natively, regardless of user external image blocking settings.

```json
{
  "content": [
    {"type": "text/html", "value": "<img src=\"cid:finzo-product-P001\" />"}
  ],
  "attachments": [
    {
      "content": "iVBORw0KGgoAAAANSUhEUgAA...",
      "type": "image/png",
      "filename": "P001.png",
      "disposition": "inline",
      "content_id": "finzo-product-P001"
    }
  ]
}
```
</details>

<details>
<summary><b>📞 2. Dograh Conversational AI Voice Telephony</b> (Click to expand)</summary>

When the Channel Engine selects **Voice / Telephony**, Finzo connects with **Dograh Conversational AI** integrated with **Vobiz telecom routing**.

### Dynamic Context Injection
Rather than playing a static IVR recording, Finzo generates an intelligent `CallHandoff` payload providing the voice agent with:
- **Customer Identity & Salutation**: Name, tenure, language preference.
- **Opening Pitch Hook**: High-relevance entry point tailored to recent activity.
- **Key Talking Points**: Bullet-pointed core product benefits.
- **Objection Handling Playbook**: Programmed responses for common questions (e.g., *"What is the annual fee?"*, *"Can I apply later?"*).
- **Optimal Call Time**: Dispatches calls strictly during banker-approved windows (e.g., 6:00 PM – 8:00 PM).

```json
{
  "customer_id": "C18859",
  "phone_number": "+919881659417",
  "agent_id": "dograh_banking_specialist_v1",
  "initial_context": {
    "customer_name": "Harsh Patil",
    "product_name": "Everyday Credit Card",
    "hook": "We noticed you frequently shop online and wanted to share an exclusive 5% cashback card offer.",
    "talking_points": ["No fee in Year 1", "Instant virtual card"],
    "objection_fee": "The annual fee is waived if you spend over ₹50,000 annually."
  }
}
```
</details>

---

## 🗄️ Database Architecture & Enterprise Schema

Finzo uses **SQLAlchemy 2.0 ORM** with absolute engine independence. It runs on local **SQLite 3** for instant zero-dependency testing, and seamlessly connects to **PostgreSQL 15+** in enterprise environments by simply changing `DATABASE_URL` in `.env`.

```mermaid
erDiagram
    CUSTOMER_360 ||--o{ RECOMMENDATIONS : "receives"
    CUSTOMER_360 ||--o{ CAMPAIGN_HISTORY : "targeted_in"
    PRODUCTS ||--o{ RECOMMENDATIONS : "recommended_as"
    PRODUCTS ||--o{ CAMPAIGN_HISTORY : "featured_in"
    CAMPAIGN_HISTORY ||--o{ DELIVERY_RECORDS : "logs"

    CUSTOMER_360 {
        string customer_id PK
        string name
        int age
        string gender
        float income
        int credit_score
        float account_balance
        int cluster_id
        string recommended_channel
        datetime created_at
    }

    PRODUCTS {
        string product_id PK
        string product_name
        string category
        string key_benefits
        float min_income
        int min_credit_score
        string risk_level
    }

    RECOMMENDATIONS {
        int id PK
        string customer_id FK
        string product_id FK
        float propensity_score
        int rank
        json reasons
        datetime generated_at
    }

    CAMPAIGN_HISTORY {
        string campaign_id PK
        string customer_id FK
        string product_id FK
        string channel
        string status
        string subject
        text message_copy
        datetime created_at
        datetime updated_at
    }

    DELIVERY_RECORDS {
        int id PK
        string campaign_id FK
        string provider
        string provider_message_id
        string status
        string recipient
        datetime sent_at
    }
```

---

## 🎭 Interactive Demo Customers & Personas

Test Finzo immediately using these pre-configured personas in the demo allowlist:

| Customer ID | Persona & Name | Demographics & Financials | K-Means Segment | Top Recommended Product | Delivery Channel |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **`C18859`** | **Harsh Patil** (Salaried Professional) | Age 34, ₹85k/mo, 745 CIBIL, ₹1.82L Balance | `Segment 2` (High Spending) | **P001** (Everyday Credit Card) | 📧 **Email** |
| **`C25828`** | **Vedant Gaikwad** (Tech Executive) | Age 42, ₹1.4L/mo, 780 CIBIL, ₹4.5L Balance | `Segment 5` (Affluent Investor) | **P002** (Premium Rewards Card) | 📧 **Email** |
| **`C12344`** | **Project Admin** (Young Professional) | Age 27, ₹45k/mo, 690 CIBIL, ₹65k Balance | `Segment 4` (Aspirant Borrower) | **P003** (Quick Personal Loan) | 📞 **AI Voice** |
| **`C18659`** | **Shivanjali Gangurde** (Medical Consultant)| Age 38, ₹1.2L/mo, 760 CIBIL, ₹3.2L Balance | `Segment 5` (Affluent Investor) | **P006** (Growth Mutual Fund) | 📧 **Email** |
| **`C1109`** | **Sikchi** (Entrepreneur) | Age 49, ₹2.1L/mo, 795 CIBIL, ₹12.4L Balance | `Segment 3` (Conservative Saver) | **P005** (Secure Fixed Deposit) | 📧 **Email** |
| **`C13639`** | **Ketan** (First-time Homeowner) | Age 32, ₹95k/mo, 730 CIBIL, ₹2.1L Balance | `Segment 6` (Home Builder) | **P004** (Dream Home Loan) | 📞 **AI Voice** |
| **`C12211`** | **Jaydeep Dongre** (Lead Architect) | Age 29, ₹1.1L/mo, 770 CIBIL, ₹2.8L Balance | `Segment 2` (High Engagement) | **P001** (Everyday Credit Card) | 📧 **Email** |
| **`C10872`** | **Harsh Patil Jr.** (College Graduate) | Age 22, ₹32k/mo, 665 CIBIL, ₹42k Balance | `Segment 7` (New-to-Bank) | **P010** (Two-Wheeler Loan) | 📞 **AI Voice** |

---

## 🛠️ Installation & Quick Start

### 1. Prerequisites
- **Python 3.10+** (Tested on Python 3.11.9)
- **Node.js 18+** & **npm**
- **Git**

### 2. Backend Setup (FastAPI)

```bash
# Clone the repository
git clone https://github.com/jaydeep6435/Finzo.git
cd Finzo/backend

# Create and activate Python virtual environment
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env and supply GEMINI_API_KEY, SENDGRID_API_KEY, and DOGRAH_API_KEY as needed

# Start FastAPI development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
*Backend Swagger UI is now live at: `http://localhost:8000/docs`*

### 3. Frontend Setup (Next.js 16)

```bash
# Open a new terminal and navigate to frontend directory
cd Finzo/frontend

# Install npm dependencies
npm install

# Start Next.js development server
npm run dev
```
*Frontend application is now live at: `http://localhost:3000`*

### 4. Running Automated Tests

```bash
# From workspace root or backend directory:
pytest backend/tests -v
```
*Expected: 132 tests passing with 100% success rate.*

---

## 🎓 Viva & Panel Defense Toolkit

<details>
<summary><b>📋 10-Point Rapid Revision Cheat Sheets</b> (Click to expand)</summary>

### ⚡ Backend Architecture in 10 Points
1. **Framework**: FastAPI running on an asynchronous ASGI runtime (Uvicorn).
2. **Design Pattern**: 3-Tier Layered Architecture (Routers → Services → Repositories).
3. **Data Validation**: Strict Pydantic v2 schemas validating every input and response payload.
4. **CORS Security**: Cross-Origin Resource Sharing enabled for Next.js frontend on port 3000.
5. **Endpoints**: 23 REST endpoints spanning customers, recommendations, campaigns, pipeline, and metrics.
6. **Execution Modes**: Synchronous single-customer queries and background batch threading jobs.
7. **Asset Delivery**: Static file mounting for local high-resolution banking creatives.
8. **Defensive Programming**: Automatic session rollbacks, exception shields, and safe fallbacks.
9. **Configuration**: 12-factor application design using `pydantic-settings` with `.env` files.
10. **Test Coverage**: 132 automated unit and integration tests in `pytest`.

### 🧠 Machine Learning in 10 Points
1. **Inference Decoupling**: Backend consumes pre-trained models; no training occurs during live web requests.
2. **Artifact Packaging**: Serialized `.joblib` model artifacts loaded into memory via `MLAdapter`.
3. **Segmentation**: Unsupervised K-Means clustering dividing 50,000 customers into 8 behavioral segments.
4. **Credit Cards**: XGBoost predicts calibrated conversion propensities for P001 and P002.
5. **Deposits & Savings**: LightGBM predicts conversion likelihood for P005, P008, and P009.
6. **Loans**: CatBoost models loan uptake for P003 (Personal Loan) and P010 (Two-Wheeler Loan).
7. **Wealth & Protection**: Random Forest classifies propensities for P006 (Mutual Funds) and P007 (Life Insurance).
8. **Calibration**: Sigmoid scaling applied to convert tree outputs into empirical probabilities.
9. **Explainability**: SHAP (SHapley Additive exPlanations) values provide bankers with clear decision reasons.
10. **Channel Engine**: Deterministic classifier assigning either Email or Voice as the primary engagement channel.

### 🤖 Generative AI in 10 Points
1. **LLM Engine**: Powered by Google Gemini (`gemini-3.5-flash-lite`).
2. **Role Isolation**: Operates exclusively as a copywriter, never as a strategic decision-maker.
3. **Channel Immutability**: LLM cannot alter the product or communication channel chosen by ML.
4. **Structured Output**: Strictly outputs JSON conforming to validated Pydantic models.
5. **Format Specialization**: Generates either responsive Email HTML or structured AI Voice call scripts.
6. **Financial Guardrails**: Built-in validators prevent hallucinated interest rates or unapproved perks.
7. **Personalization Context**: Ingests customer name, city, tenure, RFM scores, and product benefits.
8. **Voice Agent Playbook**: Produces opening hooks, talking points, and objection responses for phone calls.
9. **Cost Optimization**: Smart caching eliminates redundant API calls for identical segment-product combinations.
10. **Human Oversight**: All generated copy passes through a mandatory banker approval gate.
</details>

<details>
<summary><b>🎙️ 5-Minute Panel Presentation Script</b> (Click to expand)</summary>

> **Tone**: Confident, technical, and articulate.  
> **Duration**: ~4.5 minutes.

- **[0:00 – 0:45] The Problem**: *"Good morning. Today, I present Finzo — our AI-Powered Banking Cross-Selling Platform. In retail banking, customer cross-selling is notoriously spam-heavy. Finzo solves this by combining Machine Learning, Generative AI, and Enterprise Gateways to deliver the Right Product to the Right Customer over the Right Channel with a Tailored Message."*
- **[0:45 – 1:30] Architecture**: *"Our backend is built on FastAPI with a 3-Tier Layered Architecture separating Routers, Services, and Repositories. We use SQLAlchemy 2.0 ORM across 5 relational tables, offering zero-code migration between SQLite and PostgreSQL 15+."*
- **[1:30 – 2:30] ML & GenAI**: *"We separate decisioning from copywriting. K-Means clusters customers into 8 segments, while an ensemble of XGBoost, LightGBM, CatBoost, and Random Forest predicts product propensity for 10 banking products. Google Gemini then synthesizes tailored copy under strict Channel Immutability and financial guardrails."*
- **[2:30 – 3:30] Gateways**: *"We built a Human-in-the-Loop review gate. For email, we overcome Gmail image blocking using SendGrid v3 with Base64 Inline CID MIME attachments. For phone calls, we dispatch Dograh Conversational Voice AI with dynamic talking points and objection handling."*
- **[3:30 – 4:30] Live Walkthrough**: *"For demo customer C18859 in Delhi, K-Means identifies Segment 2, XGBoost outputs an 88% propensity for P001 Everyday Card, the Channel Engine selects Email, Gemini generates high-converting copy, and SendGrid dispatches the email with inline product graphics."*
- **[4:30 – 5:00] Conclusion**: *"With 132 passing tests and end-to-end integration, Finzo demonstrates how modern enterprise banking can deliver personalized, high-conversion experiences at scale. Thank you."*
</details>

---

## 📂 Repository File Structure

```text
Finzo/
├── README.md                               # Primary Interactive Platform Documentation
├── Data/                                   # Single Source of Truth Datasets
│   ├── customer360.csv                     # 50,000 Customer profiles & RFM data
│   ├── product_catalog.csv                 # Master banking products catalog
│   └── campaign_history_.csv               # Historical campaign interactions
├── Demo-Data/
│   └── demo_contacts.csv                   # Authoritative demo allowlist (emails & phones)
├── backend/                                # FastAPI Backend Application
│   ├── app/
│   │   ├── main.py                         # Application entrypoint & CORS config
│   │   ├── config.py                       # Pydantic Settings & environment config
│   │   ├── api/                            # 8 REST Sub-Routers
│   │   ├── services/                       # Business logic, GenAI, and Gateways
│   │   ├── repositories/                   # Data access layer (Customer, Product, Campaign)
│   │   ├── models/                         # ML adapters & model loaders
│   │   └── database/                       # SQLAlchemy connection & relational models
│   ├── data/product_assets/                # High-res product images (P001.png - P010.png)
│   ├── tests/                              # Pytest test suite (132 tests)
│   ├── Dockerfile                          # Containerization configuration
│   └── requirements.txt                    # Python dependencies
├── frontend/                               # Next.js 16 Web Application
│   ├── src/
│   │   ├── app/                            # App Router pages and layouts
│   │   └── lib/api.ts                      # Axios API client & TypeScript interfaces
│   ├── package.json                        # Frontend dependencies
│   └── tailwind.config.ts                  # Tailwind styling configuration
├── ML-Model/                               # Machine Learning Engineering Workspace
│   └── ML/                                 # Training pipelines, clustering, & propensity models
└── docs/                                   # Comprehensive Engineering Guides & Viva Sheets
    ├── BACKEND_API_FLOW.md                 # Step-by-step endpoint dataflow guide
    ├── BACKEND_FILE_MAP.md                 # Line-by-line file & function registry
    ├── BACKEND_PANEL_QUESTIONS.md          # 50 Viva questions and answers
    ├── BACKEND_POSTGRES_INTEGRATION_VIVA_GUIDE.md # 1,200+ line exhaustive architecture guide
    └── POSTGRESQL_GUIDE.md                 # Production DDL schemas and migration steps
```

---

## 📄 License & Attribution

This project was engineered as a high-performance banking demonstration platform. All code is licensed under the [MIT License](file:///e:/Finzo/LICENSE).

*Developed with passion for modern banking, machine learning, and clean software architecture.*
