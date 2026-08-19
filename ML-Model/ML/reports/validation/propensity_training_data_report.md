# Propensity Training Dataset Construction & Validation Report

**Cogni NPN Project — Step 4 Execution**

## 1. Training Table Structure & Granularity

- **File Location**: `ML/data/intermediate/propensity_training_table.csv`
- **Total Rows**: 143,725
- **Total Columns**: 102
- **Observation Granularity**: `1 row = 1 campaign contact interaction`
- **Unique Customers Represented**: 49,480 (out of 50,000 master customers)
- **Cold-Start Customers**: 520 customers have 0 campaign contacts. Excluded from supervised training table; retained for scoring.

## 2. Product Coverage & Target Distribution

| Product ID | Product Name | Campaign Rows | Unique Customers | Positives (1) | Negatives (0) | Positive Rate |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `P001` | Everyday Credit Card | 10,530 | 8,902 | 692 | 9,838 | 6.57% |
| `P002` | Premium Rewards Credit Card | 9,143 | 8,058 | 683 | 8,460 | 7.47% |
| `P003` | Quick Personal Loan | 18,830 | 15,622 | 1,368 | 17,462 | 7.27% |
| `P004` | Dream Home Loan | 18,134 | 14,969 | 1,307 | 16,827 | 7.21% |
| `P005` | Secure Fixed Deposit | 13,532 | 11,685 | 907 | 12,625 | 6.70% |
| `P006` | Growth Mutual Fund Plan | 14,124 | 11,995 | 897 | 13,227 | 6.35% |
| `P007` | Family Life Insurance | 15,998 | 13,358 | 1,103 | 14,895 | 6.89% |
| `P008` | Premium Savings Account | 14,861 | 12,786 | 1,104 | 13,757 | 7.43% |
| `P009` | Digital-First Savings Account | 15,012 | 12,953 | 1,098 | 13,914 | 7.31% |
| `P010` | Two-Wheeler / Auto Loan | 13,561 | 11,752 | 1,012 | 12,549 | 7.46% |

## 3. Target Definition

- **Target Field**: `converted`
- **Valid Values**: `0` (Non-conversion) and `1` (Conversion)
- **Total Positive Conversions**: 10,171
- **Total Negative Conversions**: 133,554
- **Overall Positive Rate**: 7.08%

## 4. Candidate Feature Groups

- **Total Candidate Features**: 86
- **Numerical Features**: 45
- **Categorical & Binary Features**: 41
- **Identifier Columns**: 2 (`campaign_id`, `customer_id`)

## 5. Excluded Features & Leakage Decisions

| Column Name | Exclusion Category | Reason for Exclusion |
| :--- | :--- | :--- |
| `converted` | TARGET | Supervised target outcome variable (isolated as y). |
| `pca_x` | REDUNDANT / DIM-REDUCTION | Dimensionality reduction coordinate excluded to prevent arbitrary compression. |
| `pca_y` | REDUNDANT / DIM-REDUCTION | Dimensionality reduction coordinate excluded to prevent arbitrary compression. |
| `product_id_P001` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding (dataset is filtered per product model). |
| `product_id_P002` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding. |
| `product_id_P003` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding. |
| `product_id_P004` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding. |
| `product_id_P005` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding. |
| `product_id_P006` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding. |
| `product_id_P007` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding. |
| `product_id_P008` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding. |
| `product_id_P009` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding. |
| `product_id_P010` | REDUNDANT / DIM-REDUCTION | Redundant product one-hot encoding. |
| `term_deposit_subscribed` | LEAKAGE GUARD | Excluded from P005 (Fixed Deposit) model features to prevent target leakage / redundant label overlap. Retained for other products. |

## 6. Term Deposit Feature Decision (`term_deposit_subscribed`)

- **Investigation**: `term_deposit_subscribed` is an unscaled binary flag (0/1) in `customer_kmeans_full.csv`. `has_fd` is also present as a StandardScaled feature.
- **Decision**: `term_deposit_subscribed` is retained as a valid pre-campaign account ownership feature for products P001–P004 and P006–P010. However, for the **P005 (Secure Fixed Deposit)** model, `term_deposit_subscribed` is explicitly **EXCLUDED** from X to eliminate target leakage and label duplication.

## 7. Duplicate Observations & Interaction Granularity

- **Finding**: 19,222 `(customer_id, product_id)` pairs received multiple campaign attempts over time (up to 6 contact events for a single pair).
- **Handling**: Retained as event-level observations in `propensity_training_table.csv` so historical campaign timing (`campaign_days_since_start`) and offer variations (`offer_value`) are preserved.

## 8. Point-in-Time Limitations & Data Quality

- **Missing Values**: 0 missing values across all selected features in `propensity_training_table.csv`.
- **Scaling Status**: Customer features are already Z-Score StandardScaled (mean ≈ 0, std ≈ 1). No additional scaling applied.
- **Point-in-Time Limitation**: Customer demographic and financial features reflect static snapshot baselines. Campaign timing features (`campaign_days_since_start`, cyclical month/day) provide time context.
