# Eligibility and Ownership Audit Report

**Cogni NPN Project — Step 9A Execution**

## Raw source validation

- **Source**: `D:\Cognizant-NPN\Datasets\customer_extended_rfm (6).csv`
- **Customers**: 50,000 rows; 50,000 unique IDs; 50,000/50,000 IDs match `customer_kmeans_full.csv`.
- **Profile match**: `customer_eligibility_profile.csv` exactly matches the raw source for all eligibility and ownership fields used below.
- **Missing data correction**: `days_since_last_salary_credit` has 25,050 nulls in the raw source. This field is not used by the current eligibility or ownership profile. All fields actually used below are complete.

## Eligibility fields and units

| Decision field | Raw profile field | Catalog field | Unit |
| :--- | :--- | :--- | :--- |
| Age | `raw_age` | `min_age`, `max_age` | Years |
| Income | `raw_income` | `min_income` | Currency |
| Credit score | `raw_credit_score` | `min_credit_score` | Score points |
| Account balance | `raw_account_balance` | `min_balance` | Currency |

The recommendation engine uses these raw values only for eligibility. Standardized K-Means values remain available solely for propensity model scoring.

## Raw ownership fields

The following raw profile fields were verified to be complete binary `0/1` flags: `has_savings_account`, `has_credit_card`, `has_personal_loan`, `has_home_loan`, `has_fd`, `has_insurance`, `has_investment`, and `term_deposit_subscribed`.

- P001–P007 use their corresponding raw ownership fields.
- P008/P009 have no variant-level savings ownership field. Per the approved MVP decision, `has_savings_account == 1` suppresses both products.
- P010 has no supplied vehicle/auto-loan ownership field. Its ownership is unavailable/not enforceable and is not inferred from unrelated data or campaign history.
