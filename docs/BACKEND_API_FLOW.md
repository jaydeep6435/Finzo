# FINZO — Backend API Flow & JSON Contract Specification

This document details the exact JSON payloads, HTTP headers, request lifecycles, and data-flow sequences across all Finzo API routes.

---

## 1. Core API Request-Response Specifications

### A. Customer 360 & Integration Contract
- **Endpoint**: `GET /api/v1/integration/customers/{customer_id}`
- **Example**: `GET /api/v1/integration/customers/C18859`
- **Response Schema (`IntegrationContract`)**:
```json
{
  "customer_id": "C18859",
  "name": "Customer C18859",
  "email": "pr****12@gmail.com",
  "phone": "+91 98765 43210",
  "demographics": {
    "age": 30,
    "gender": "Male",
    "city": "Delhi",
    "occupation": "Salaried"
  },
  "financials": {
    "monthly_income": 85000.0,
    "account_balance": 142500.0,
    "credit_score": 745,
    "tenure_months": 24
  },
  "behavioral": {
    "rfm_score": 4.2,
    "digital_usage_score": 82.5,
    "segment_id": 2,
    "segment_name": "High Recency"
  },
  "existing_products": ["digital_first_savings_account"],
  "recommendations": [
    {
      "rank": 1,
      "product_id": "everyday_credit_card",
      "product_name": "Everyday Credit Card",
      "propensity_score": 0.88,
      "threshold": 0.65,
      "passed_threshold": true,
      "model_used": "xgboost",
      "optimal_channel": "email",
      "reasons": ["High daily retail transaction frequency", "Stable income profile"]
    },
    {
      "rank": 2,
      "product_id": "quick_personal_loan",
      "product_name": "Quick Personal Loan",
      "propensity_score": 0.62,
      "threshold": 0.60,
      "passed_threshold": true,
      "model_used": "catboost",
      "optimal_channel": "email",
      "reasons": ["Eligible credit score above 720"]
    }
  ],
  "generated_campaign": {
    "subject": "Unlock Exclusive Everyday Cashback with Finzo Everyday Credit Card",
    "message": "Hello,\n\nUpgrade your daily spending with the Everyday Credit Card.\n\nKEY BENEFITS\n• 5% cashback on groceries and dining\n• Zero annual fees for the first year\n• Instant digital card activation\n\nApply now to experience effortless rewards tailored to your lifestyle.",
    "cta": "Apply Now",
    "optimal_channel": "email"
  }
}
```

---

### B. Campaign Generation
- **Endpoint**: `POST /api/v1/campaigns/generate`
- **Request Schema (`CampaignGenerateRequest`)**:
```json
{
  "customer_id": "C18859",
  "product": "everyday_credit_card",
  "channel": "email",
  "tone": "professional"
}
```
- **Response Schema (`CampaignResponse`)** *(HTTP 201 Created)*:
```json
{
  "campaign_id": "CAMP-7E1413F0",
  "customer_id": "C18859",
  "product": "everyday_credit_card",
  "product_name": "Everyday Credit Card",
  "channel": "email",
  "original_channel": "email",
  "execution_channel": "email",
  "fallback_applied": false,
  "fallback_reason": null,
  "tone": "professional",
  "subject": "Unlock Exclusive Everyday Cashback with Finzo Everyday Credit Card",
  "message": "Looking for smarter value on daily essentials? Upgrade to the Everyday Credit Card.\n\nKEY BENEFITS\n• 5% cashback on groceries and dining\n• Zero annual fee for year one\n• Instant contactless digital card\n\nTake the next step today.",
  "reason": "Customer targeted based on high retail propensity and high digital score.",
  "image_url": "https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto,w_600,c_limit/P001_gvb0u2",
  "landing_page_url": "https://finzo.bank/products/everyday-credit-card",
  "cta_text": "Apply Now",
  "status": "generated"
}
```

---

### C. Campaign Approval Gate
- **Endpoint**: `POST /api/v1/campaigns/{campaign_id}/approve`
- **Response**: Returns updated `CampaignResponse` with `"status": "approved"`.

---

### D. Campaign Dispatch (SendGrid Email / Dograh Voice)
- **Endpoint**: `POST /api/v1/campaigns/{campaign_id}/send`
- **Response Schema (`NotificationDeliveryResponse`)**:
```json
{
  "delivery_id": "DEL-98401EE2",
  "campaign_id": "CAMP-7E1413F0",
  "customer_id": "C18859",
  "channel": "email",
  "provider": "sendgrid",
  "message_id": "LHacwST-QpuTX69RHH1F3w",
  "status": "sent",
  "sent_at": "2026-08-20T00:15:30Z",
  "recipient": "pr****12@gmail.com",
  "error": null
}
```

---

### E. Cohort Batch Dispatch
- **Endpoint**: `POST /api/v1/campaigns/dispatch-cohort`
- **Request Schema (`CohortCampaignRequest`)**:
```json
{
  "product_id": "P003",
  "channel": "email",
  "tone": "professional",
  "segment_id": 5,
  "is_demo_only": true,
  "dispatch_mode": "manual"
}
```
- **Response Schema (`CohortCampaignResponse`)**:
```json
{
  "cohort_key": "Segment(5)|P003|email",
  "target_count": 1,
  "generated_count": 1,
  "dispatched_count": 1,
  "failed_count": 0,
  "generated_campaigns": [
    {
      "campaign_id": "CAMP-482EED06",
      "customer_id": "C12344",
      "product": "P003",
      "product_name": "Quick Personal Loan",
      "channel": "email",
      "status": "sent"
    }
  ],
  "delivery_results": [
    {
      "customer_id": "C12344",
      "execution_channel": "email",
      "provider": "sendgrid",
      "status": "sent",
      "provider_message_id": "Nn9hjzt4QlyDLwn9f3YWvw",
      "campaign_id": "CAMP-482EED06",
      "error": null
    }
  ],
  "status": "completed",
  "message": "Successfully generated 1 campaigns and dispatched 1 to cohort Segment(5)|P003|email."
}
```

---

### F. Pipeline Execution Job (8-Step Asynchronous Run)
- **Trigger**: `POST /api/v1/pipeline/run` with `{ "dataset_id": "demo", "mode": "LIVE_DEMO" }`
- **Response** *(HTTP 202 Accepted)*:
```json
{
  "job_id": "PIPE-9F8A21C0",
  "status": "running",
  "message": "Pipeline started in LIVE_DEMO mode for dataset 'demo'."
}
```
- **Status Polling**: `GET /api/v1/pipeline/status/PIPE-9F8A21C0`
```json
{
  "job_id": "PIPE-9F8A21C0",
  "status": "completed",
  "current_step": "completed",
  "progress_pct": 100,
  "steps": {
    "dataset_loaded": "completed",
    "preprocessing": "completed",
    "kmeans_segmentation": "completed",
    "product_propensity": "completed",
    "recommendation": "completed",
    "channel_engine": "completed",
    "genai_generation": "completed",
    "delivery": "completed",
    "completed": "completed"
  }
}
```

---

## 2. Step-by-Step Data Flow Diagram

```
Frontend (Next.js)
       │
       │ HTTP POST /api/v1/campaigns/generate { customer_id: "C18859", product: "P001", channel: "email" }
       ▼
app/api/campaigns.py
       │
       │ Calls campaign_service.generate_campaign(...)
       ▼
app/services/campaign_service.py
       │
       ├──► 1. customer_service.get_customer_by_id("C18859")
       │         └──► customer_repository.get_customer(...) ──► Returns Customer dict
       │
       ├──► 2. product_asset_service.resolve_product_id("P001") ──► Canonical "P001"
       │
       ├──► 3. genai_service.generate_marketing_message(...)
       │         ├──► prompt.py: Build structured system & user prompts
       │         ├──► Google Gemini API (gemini-3.5-flash-lite)
       │         └──► guardrails.py: Verify financial claims & tone
       │
       └──► 4. campaign_repository.create_campaign(...) ──► Saves CampaignResponse in DB
       │
       ▼
HTTP 201 Created Response returned to Frontend
```
