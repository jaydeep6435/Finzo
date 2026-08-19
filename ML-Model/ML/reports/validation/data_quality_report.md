# ML Dataset Discovery, Schema and Data Quality Validation Report

**Cogni NPN Project — Step 2 Execution**

## 1. Dataset Summary

| Dataset | Rows | Columns | File Size (MB) | Duplicate Rows | Null % | Status | Primary Path |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| `customer_kmeans_full.csv` | 50,000 | 55 | 46.15 | 0 | 0.00% | PASS | `d:\Cognizant-NPN\ML-Model\ML\data\input\customer_kmeans_full.csv` |
| `customer_kmeans_output.csv` | 50,000 | 59 | 49.01 | 0 | 0.00% | PASS | `d:\Cognizant-NPN\ML-Model\ML\data\input\customer_kmeans_output.csv` |
| `campaign_history_training_ready.csv` | 143,725 | 44 | 28.52 | 0 | 0.00% | PASS | `d:\Cognizant-NPN\ML-Model\ML\data\input\campaign_history_training_ready.csv` |
| `banking_products_catalog.csv` | 16 | 20 | 0.01 | 0 | 0.00% | PASS | `d:\Cognizant-NPN\ML-Model\ML\data\input\banking_products_catalog.csv` |

## 2. Customer Dataset (`customer_kmeans_full.csv`)

- **Total Customers / Rows**: 50,000
- **Customer ID Unique**: True (Unique IDs: 50,000, Duplicates: 0, Missing: 0)
- **Missing Values**: 0 across all 55 features
- **Data Normalization / Scaling Note**: **CRITICAL**: Numerical features (e.g., `age`, `monthly_income`, `credit_score`, `recency_days`, `frequency_12m`, `monetary_12m`) have mean ≈ 0 and std ≈ 1. They have ALREADY been Z-Score StandardScaled. Negative values are valid standardized scores.

### Feature Group Distribution
- **behavioral**: 24 features
- **demographic**: 8 features
- **existing_product**: 7 features
- **financial**: 7 features
- **RFM**: 6 features
- **categorical**: 2 features
- **identifier**: 1 features

### Column Data Type & Classification Breakdown

| Column | Data Type | Feature Group | Null % | Unique Count | Range / Sample Values |
| :--- | :--- | :--- | ---: | ---: | :--- |
| `customer_id` | `object` | identifier | 0.00% | 50,000 | `C1000, C1001, C1002` |
| `city` | `object` | categorical | 0.00% | 15 | `Bengaluru, Lucknow, Ahmedabad` |
| `occupation` | `object` | categorical | 0.00% | 7 | `Self-Employed, Salaried - Government, Business Owner` |
| `r_score` | `int64` | RFM | 0.00% | 5 | `[1.00, 5.00]` |
| `f_score` | `int64` | RFM | 0.00% | 5 | `[1.00, 5.00]` |
| `m_score` | `int64` | RFM | 0.00% | 5 | `[1.00, 5.00]` |
| `term_deposit_subscribed` | `int64` | existing_product | 0.00% | 2 | `[0.00, 1.00]` |
| `age` | `float64` | demographic | 0.00% | 58 | `[-1.69, 3.33]` |
| `dependents` | `float64` | demographic | 0.00% | 7 | `[-1.15, 4.14]` |
| `monthly_income` | `float64` | financial | 0.00% | 1,994 | `[-1.62, 6.56]` |
| `credit_score` | `float64` | financial | 0.00% | 539 | `[-3.01, 3.29]` |
| `has_credit_card` | `float64` | existing_product | 0.00% | 2 | `[-1.20, 0.83]` |
| `has_personal_loan` | `float64` | existing_product | 0.00% | 2 | `[-0.38, 2.66]` |
| `has_home_loan` | `float64` | existing_product | 0.00% | 2 | `[-0.41, 2.47]` |
| `has_fd` | `float64` | existing_product | 0.00% | 2 | `[-0.59, 1.69]` |
| `has_insurance` | `float64` | existing_product | 0.00% | 2 | `[-0.62, 1.60]` |
| `has_investment` | `float64` | existing_product | 0.00% | 2 | `[-0.81, 1.24]` |
| `customer_tenure_months` | `float64` | behavioral | 0.00% | 240 | `[-2.44, 1.89]` |
| `branch_visits` | `float64` | behavioral | 0.00% | 11 | `[-1.14, 3.45]` |
| `mobile_banking_usage` | `float64` | behavioral | 0.00% | 38 | `[-2.60, 4.48]` |
| `internet_banking_usage` | `float64` | behavioral | 0.00% | 23 | `[-1.97, 5.97]` |
| `app_logins_monthly` | `float64` | behavioral | 0.00% | 51 | `[-2.81, 3.88]` |
| `marketing_consent` | `float64` | behavioral | 0.00% | 2 | `[-1.89, 0.53]` |
| `recency_days` | `float64` | RFM | 0.00% | 24 | `[-0.85, 7.02]` |
| `frequency_12m` | `float64` | RFM | 0.00% | 206 | `[-2.93, 3.64]` |
| `monetary_12m` | `float64` | RFM | 0.00% | 49,302 | `[-1.50, 12.39]` |
| `monthly_transaction_count` | `float64` | behavioral | 0.00% | 206 | `[-2.93, 3.64]` |
| `monthly_transaction_value` | `float64` | behavioral | 0.00% | 49,302 | `[-1.50, 12.39]` |
| `avg_transaction_amount` | `float64` | behavioral | 0.00% | 49,871 | `[-1.59, 8.85]` |
| `debit_transaction_count` | `float64` | behavioral | 0.00% | 194 | `[-2.80, 3.70]` |
| `credit_transaction_count` | `float64` | behavioral | 0.00% | 12 | `[-1.76, 0.77]` |
| `avg_debit_amount` | `float64` | behavioral | 0.00% | 49,608 | `[-4.50, 4.65]` |
| `avg_credit_amount` | `float64` | behavioral | 0.00% | 38,625 | `[-1.42, 6.44]` |
| `salary_credit_frequency` | `float64` | behavioral | 0.00% | 2 | `[-1.00, 1.00]` |
| `salary_credit_consistency` | `float64` | behavioral | 0.00% | 2 | `[-1.00, 1.00]` |
| `days_since_last_salary_credit` | `float64` | behavioral | 0.00% | 5 | `[-1.01, 1.00]` |
| `essential_spending_ratio` | `float64` | behavioral | 0.00% | 900 | `[-2.25, 3.74]` |
| `discretionary_spending_ratio` | `float64` | behavioral | 0.00% | 549 | `[-2.13, 3.08]` |
| `online_spending_ratio` | `float64` | behavioral | 0.00% | 598 | `[-1.75, 3.24]` |
| `investment_spending_ratio` | `float64` | behavioral | 0.00% | 202 | `[-0.73, 4.50]` |
| `active_transaction_months` | `float64` | behavioral | 0.00% | 2 | `[-3.28, 0.30]` |
| `transaction_consistency` | `float64` | behavioral | 0.00% | 2 | `[-3.28, 0.30]` |
| `large_transaction_frequency` | `float64` | behavioral | 0.00% | 33 | `[-1.54, 3.60]` |
| `net_disposable_income` | `float64` | financial | 0.00% | 6,470 | `[-21.21, 6.75]` |
| `emi_ratio` | `float64` | financial | 0.00% | 12,051 | `[-0.43, 16.97]` |
| `savings_ratio` | `float64` | financial | 0.00% | 47,739 | `[-1.65, 3.57]` |
| `balance_income_ratio` | `float64` | financial | 0.00% | 49,913 | `[-1.77, 6.72]` |
| `debt_income_ratio` | `float64` | financial | 0.00% | 11,691 | `[-0.55, 4.15]` |
| `digital_transaction_ratio` | `float64` | behavioral | 0.00% | 16,938 | `[-2.26, 1.69]` |
| `emp_Business` | `float64` | demographic | 0.00% | 2 | `[-0.38, 2.66]` |
| `emp_Retired` | `float64` | demographic | 0.00% | 2 | `[-0.31, 3.22]` |
| `emp_Salaried` | `float64` | demographic | 0.00% | 2 | `[-1.00, 1.00]` |
| `emp_Self-Employed` | `float64` | demographic | 0.00% | 2 | `[-0.43, 2.30]` |
| `emp_Student` | `float64` | demographic | 0.00% | 2 | `[-0.30, 3.36]` |
| `emp_Unemployed` | `float64` | demographic | 0.00% | 2 | `[-0.23, 4.40]` |

## 3. K-Means Dataset (`customer_kmeans_output.csv`)

- **Total Rows**: 50,000
- **Total Columns**: 59 (55 base features + `segment`, `pca_x`, `pca_y`, `cluster_name`)
- **Cluster Count**: 8 clusters (Segments 0 through 7)

### Customers Per Cluster / Segment

| Segment ID | Cluster Name | Customer Count | Percentage |
| ---: | :--- | ---: | ---: |
| 2 | High Investment Spend | 18,068 | 36.14% |
| 1 | Low Tenure | 6,809 | 13.62% |
| 0 | Low Savings Behavior | 6,436 | 12.87% |
| 5 | High Income | 4,896 | 9.79% |
| 7 | Low Spend Value | 4,306 | 8.61% |
| 6 | Low Investment Spend | 4,079 | 8.16% |
| 3 | High Recency (higher=less recent) | 2,947 | 5.89% |
| 4 | Low Credit Score | 2,459 | 4.92% |

### ID Compatibility (`customer_kmeans_full` ↔ `customer_kmeans_output`)
- Customer IDs in Full: 50,000
- Customer IDs in K-Means Output: 50,000
- Present in both: 50,000
- Match Percentage: **100.00%** (Perfect 1:1 match)

## 4. Campaign History Dataset (`campaign_history_training_ready.csv`)

- **Total Campaign Rows**: 143,725
- **Unique Customers**: 49,480
- **Average Campaigns per Customer**: 2.9
- **Max Campaigns for Single Customer**: 10
- **Target Response Field**: `converted` (Binary: 0 = No Conversion, 1 = Converted)
- **Overall Conversion Rate**: 10,171 / 143,725 (**7.08%**)

### Product Response Breakdown in Campaign History

| Product ID | Total Campaigns | Conversions | Conversion Rate |
| :--- | ---: | ---: | ---: |
| `P001` | 10,530 | 692 | 6.57% |
| `P002` | 9,143 | 683 | 7.47% |
| `P003` | 18,830 | 1,368 | 7.27% |
| `P004` | 18,134 | 1,307 | 7.21% |
| `P005` | 13,532 | 907 | 6.70% |
| `P006` | 14,124 | 897 | 6.35% |
| `P007` | 15,998 | 1,103 | 6.89% |
| `P008` | 14,861 | 1,104 | 7.43% |
| `P009` | 15,012 | 1,098 | 7.31% |
| `P010` | 13,561 | 1,012 | 7.46% |

### ID Compatibility (`customer_kmeans_full` ↔ `campaign_history_training_ready`)
- Unique Customers in Campaign History: 49,480
- Matched Customers in Full Customer Dataset: 49,480
- Customers in Full without Campaign History: 520 (98.96% coverage)
- Campaign Customers missing from Full Customer Dataset: 0 (100.00% campaign customers exist in full dataset)

## 5. Banking Product Catalog (`banking_products_catalog.csv`)

- **Total Products in Catalog**: 16
- **Products in Campaign History**: 10
- **MVP Target Architecture**: 10
- **Scope Conflict Identified**: **YES**

> [!WARNING]
> **10 VS 16 PRODUCT SCOPE CONFLICT**:
> The supplied product catalog contains **16 products** (P001 to P016), whereas campaign history contains **10 products** (P001 to P010), and the MVP architecture target specifies **10 products**.
> No products have been added or filtered in Step 2. Product scope resolution will take place prior to model training.

### Product Catalog Inventory

| Product ID | Product Name | Category | Risk Level | Min Income | Min Credit Score | Min Age | Max Age |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: |
| `P001` | Everyday Credit Card | Credit Card | Medium | 25000 | 650 | 21 | 60 |
| `P002` | Premium Rewards Credit Card | Credit Card | Medium | 75000 | 720 | 25 | 65 |
| `P003` | Quick Personal Loan | Personal Loan | High | 30000 | 680 | 21 | 60 |
| `P004` | Dream Home Loan | Home Loan | High | 40000 | 700 | 23 | 65 |
| `P005` | Secure Fixed Deposit | Fixed Deposit | Low | 0 | 0 | 18 | 85 |
| `P006` | Growth Mutual Fund Plan | Investment | High | 25000 | 0 | 18 | 70 |
| `P007` | Family Life Insurance | Life Insurance | Low | 25000 | 0 | 18 | 60 |
| `P008` | Premium Savings Account | Savings Account | Low | 50000 | 0 | 18 | 75 |
| `P009` | Digital-First Savings Account | Savings Account | Low | 10000 | 0 | 18 | 55 |
| `P010` | Two-Wheeler / Auto Loan | Vehicle Loan | High | 25000 | 680 | 21 | 65 |
| `P011` | Recurring Deposit | Deposit | Low | 15000 | 0 | 18 | 75 |
| `P012` | Education Loan | Education Loan | High | 20000 | 650 | 18 | 55 |
| `P013` | Gold Loan | Secured Loan | High | 15000 | 0 | 21 | 65 |
| `P014` | MSME / Business Loan | Business Loan | High | 50000 | 680 | 21 | 70 |
| `P015` | Health Insurance | Health Insurance | Low | 20000 | 0 | 18 | 65 |
| `P016` | Travel / Lifestyle Credit Card | Credit Card | Medium | 50000 | 700 | 23 | 65 |

## 6. Cross-Dataset Validation Summary

| Cross-Validation Relationship | Match Status | Match % | Key Metric / Note |
| :--- | :--- | ---: | :--- |
| Customer ↔ K-Means Output | PERFECT MATCH | 100.00% | Exactly 50,000 customers matched 1:1 |
| Customer ↔ Campaign History | HIGH COVERAGE | 98.96% | 49,480 of 50,000 customers have campaign logs; 0 orphaned campaign customers |
| Campaign History ↔ Product Catalog | PARTIAL OVERLAP | 62.50% | 10 of 16 catalog products have historical campaign data (P001 - P010) |
