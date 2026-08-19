# Cogni NPN — ML Model

## Current status

**Step 9A — eligibility and ownership correction: COMPLETE / PASS.**

The ML platform delivers **RIGHT CUSTOMER → RIGHT PRODUCT → RIGHT MESSAGE** by producing ranked, policy-filtered product recommendations. It provides the structured recommendation payload only; personalized GenAI marketing messages, prompts, email/SMS copy, and downstream integrations are intentionally outside this ML module.

## End-to-end ML workflow

```text
Customer data + campaign history + product catalog
    → validation and relationship analysis
    → existing K-Means segment enrichment (8 segments)
    → propensity-training table
    → leakage-safe customer-grouped train/validation/test split
    → XGBoost, LightGBM, and Random Forest benchmarking
    → selected production model per product
    → sigmoid probability calibration and product-specific threshold
    → raw-unit catalog eligibility + raw ownership filtering
    → ranked Top-3 recommendations per customer
    → structured CSV/JSON output for future GenAI consumption
```

## Data and product scope

- **Customers**: 50,000.
- **K-Means segments**: 8.
- **Campaign records**: 143,725 for 49,480 customers; 520 customers are retained for scoring without campaign history.
- **Conversions**: 10,171 (7.08% overall).
- **Master catalog**: 16 products, P001–P016.
- **Trainable/recommendable MVP scope**: P001–P010 only. These are the products with campaign-history training data.
- **Catalog-only scope**: P011–P016. These have no propensity models or probabilities and cannot be recommended by the current MVP.

## Modeling and decisioning

For each P001–P010 product, the project trained three benchmark algorithms—**XGBoost**, **LightGBM**, and **Random Forest**—for a total of **30 benchmark models**. One model per product was selected by validation PR-AUC, resulting in **10 production models**.

Each selected model has a sigmoid calibration artifact and an independently optimized product-specific threshold. At scoring time, standardized engineered features are used only for propensity inference. The decision layer then evaluates raw business-unit age, monthly income, credit score, and account balance against catalog eligibility rules before applying ownership filtering and ranking the remaining candidates by calibrated probability. Each customer receives at most three recommendations; the engine never fills a Top-3 slot with a product that fails its threshold.

## Step 9A raw eligibility and ownership rules

- Raw eligibility/ownership source: `ML/data/intermediate/customer_eligibility_profile.csv`, built from `D:\Cognizant-NPN\Datasets\customer_extended_rfm (6).csv` and validated 1:1 with the 50,000-customer scoring population.
- Eligibility evaluates `min_age`, `max_age`, `min_income`, `min_credit_score`, and `min_balance` in raw business units.
- P001–P007 ownership is enforced using raw 0/1 flags from the eligibility profile.
- **P008/P009 limitation**: the supplied data has only the generic `has_savings_account` flag and cannot distinguish savings variants. Per the approved MVP rule, any savings-account owner is excluded from both products. Because this flag is `1` for all supplied customers, P008/P009 have zero recommendations in the current output.
- **P010 limitation**: no vehicle/auto-loan ownership field is supplied. P010 ownership is unavailable/not enforceable and is not inferred from unrelated fields or campaign history.

## Current recommendation output

The corrected Step 9A run scored all **50,000** customers and generated **15,647** recommendation rows for **10,336** customers; **39,664** customers have no qualified recommendation. The average is **0.31** recommendations per customer.

| Product | Recommendations |
| :--- | ---: |
| P001 | 510 |
| P002 | 28 |
| P003 | 941 |
| P004 | 657 |
| P005 | 2,442 |
| P006 | 4,275 |
| P007 | 5,540 |
| P008 | 0 |
| P009 | 0 |
| P010 | 1,254 |

Independent validation evaluated all 500,000 customer-product candidates and found: zero below-threshold recommendations, zero raw-eligibility violations, zero enforceable ownership violations, zero P011–P016 recommendations, zero duplicate ranks, zero invalid probabilities, and a maximum of three recommendations per customer.

## Key files

| Purpose | Location |
| :--- | :--- |
| Recommendation configuration | `ML/config/recommendation_config.yaml` |
| Ownership rules and limitations | `ML/config/product_ownership_mapping.yaml` |
| Selected-model registry | `ML/data/output/model_registry.csv` |
| Calibration and threshold decisions | `ML/data/output/threshold_results.csv` |
| Raw eligibility/ownership profile | `ML/data/intermediate/customer_eligibility_profile.csv` |
| Recommendation CSV | `ML/data/output/customer_recommendations.csv` |
| Recommendation JSON for downstream consumers | `ML/data/output/customer_recommendations.json` |
| Corrected Step 9A report | `ML/reports/model_report/recommendation_engine_report.md` |
| Eligibility and ownership audit | `ML/reports/validation/eligibility_audit.md` |
| Folder and artifact inventory | `ML/PROJECT_STRUCTURE.md` |

## GenAI boundary

This repository’s ML scope ends at structured, ranked recommendations and supporting reason/score fields. A separate team can consume the JSON/CSV output to generate personalized messages. This module does not create GenAI prompts, marketing copy, emails, SMS, campaigns, or backend integrations.
