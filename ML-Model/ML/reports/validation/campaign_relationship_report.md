# Customer, K-Means & Campaign Relationship Analysis Report

**Cogni NPN Project — Step 3 Execution**

## A. Customer Coverage

- **Total Customers in Master File (`customer_kmeans_full`)**: 50,000
- **Customers with Campaign Interactions**: 49,480 (98.96%)
- **Customers without Campaign Interactions**: 520 (Cold-start customers)
- **Orphan Campaign Customers**: 0 (0 campaign records exist without a valid customer profile)

## B. K-Means Mapping

Customer profiles match K-Means segments 1:1 with 100.00% integrity across 50,000 records.

| Cluster ID | Segment Name | Customer Count | Percentage |
| ---: | :--- | ---: | ---: |
| 0 | Low Savings Behavior | 6,436 | 12.87% |
| 1 | Low Tenure | 6,809 | 13.62% |
| 2 | High Investment Spend | 18,068 | 36.14% |
| 3 | High Recency (higher=less recent) | 2,947 | 5.89% |
| 4 | Low Credit Score | 2,459 | 4.92% |
| 5 | High Income | 4,896 | 9.79% |
| 6 | Low Investment Spend | 4,079 | 8.16% |
| 7 | Low Spend Value | 4,306 | 8.61% |

## C. Campaign Observation Structure

- **Observation Granularity**: `1 row = 1 customer + 1 product + 1 campaign contact interaction`
- **Total Campaign Rows**: 143,725
- **Unique Customers Engaged**: 49,480
- **Unique Campaign IDs**: 143,725
- **Unique Trainable Products**: 10
- **Campaign Interactions per Customer**: Min = 1, Max = 10, Mean = 2.9, Median = 3.0

## D. Customer / Product Interaction Granularity & Duplicates

- **Total Unique `(customer_id, product_id)` Pairs**: 122,080
- **Pairs with Single Campaign Contact**: 102,858 (84.25%)
- **Pairs with Multiple Campaign Contacts**: 19,222 (15.75%)
- **Maximum Campaign Contacts for Single Customer/Product Pair**: 6
- **Interpretation**: Repeated records for a given customer and product represent sequential marketing attempts over time with different offer types or values, rather than data duplication errors.

## E. Trainable Product Scope & Response Distribution (P001–P010)

| Product ID | Product Name | Category | Total Campaigns | Unique Customers | Conversions (1) | Non-Conversions (0) | Positive Rate |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `P001` | Everyday Credit Card | Credit Card | 10,530 | 8,902 | 692 | 9,838 | 6.57% |
| `P002` | Premium Rewards Credit Card | Credit Card | 9,143 | 8,058 | 683 | 8,460 | 7.47% |
| `P003` | Quick Personal Loan | Personal Loan | 18,830 | 15,622 | 1,368 | 17,462 | 7.27% |
| `P004` | Dream Home Loan | Home Loan | 18,134 | 14,969 | 1,307 | 16,827 | 7.21% |
| `P005` | Secure Fixed Deposit | Fixed Deposit | 13,532 | 11,685 | 907 | 12,625 | 6.70% |
| `P006` | Growth Mutual Fund Plan | Investment | 14,124 | 11,995 | 897 | 13,227 | 6.35% |
| `P007` | Family Life Insurance | Life Insurance | 15,998 | 13,358 | 1,103 | 14,895 | 6.89% |
| `P008` | Premium Savings Account | Savings Account | 14,861 | 12,786 | 1,104 | 13,757 | 7.43% |
| `P009` | Digital-First Savings Account | Savings Account | 15,012 | 12,953 | 1,098 | 13,914 | 7.31% |
| `P010` | Two-Wheeler / Auto Loan | Vehicle Loan | 13,561 | 11,752 | 1,012 | 12,549 | 7.46% |

## F. Products Available in Catalog but Not Currently Trainable (P011–P016)

The following 6 products exist in the master product catalog but have **0 historical campaign observations** in `campaign_history_training_ready.csv`:

| Product ID | Product Name | Category | Reason Not Trainable |
| :--- | :--- | :--- | :--- |
| `P011` | Recurring Deposit | Deposit | No historical campaign observations currently available in campaign_history_training_ready.csv |
| `P012` | Education Loan | Education Loan | No historical campaign observations currently available in campaign_history_training_ready.csv |
| `P013` | Gold Loan | Secured Loan | No historical campaign observations currently available in campaign_history_training_ready.csv |
| `P014` | MSME / Business Loan | Business Loan | No historical campaign observations currently available in campaign_history_training_ready.csv |
| `P015` | Health Insurance | Health Insurance | No historical campaign observations currently available in campaign_history_training_ready.csv |
| `P016` | Travel / Lifestyle Credit Card | Credit Card | No historical campaign observations currently available in campaign_history_training_ready.csv |

## G. Response / Target Semantics

- **Target Column**: `converted`
- **Data Type**: Binary Integer (`int64` / `0` or `1`)
- **Positive Class (`1`)**: Customer accepted campaign offer / subscribed to product.
- **Negative Class (`0`)**: Customer did not convert.
- **Overall Positives**: 10,171 conversions across 143,725 observations (**7.08% positive rate**).

## H. Campaign Date / Timeline Analysis

- **Timeline Field**: `campaign_days_since_start` (Z-Score StandardScaled numerical continuous feature, range `[-1.73, +1.73]`).
- **Cyclical Features**: `campaign_month_sin`, `campaign_month_cos`, `campaign_dow_sin`, `campaign_dow_cos` represent month and day-of-week cyclical encodings.
- **Train/Validation Split Plan**: A time-aware train/validation split can be constructed using `campaign_days_since_start` to test model generalization across time.

## I. Potential Target Leakage Assessment

| Column | Dataset | Potential Leakage | Reason | Decision |
| :--- | :--- | :--- | :--- | :--- |
| `converted` | `campaign_history_training_ready` | YES (TARGET) | Primary binary response outcome variable. | `TARGET` |
| `term_deposit_subscribed` | `customer_kmeans_full` | YES | Historical term deposit account flag. Potential feature leakage or label overlap for Fixed Deposit (P005) or Recurring Deposit (P011). | `REVIEW` |
| `has_credit_card` | `customer_kmeans_full` | NO | Baseline credit card ownership feature prior to campaign. | `SAFE` |
| `has_personal_loan` | `customer_kmeans_full` | NO | Baseline personal loan ownership feature prior to campaign. | `SAFE` |
| `has_home_loan` | `customer_kmeans_full` | NO | Baseline home loan ownership feature prior to campaign. | `SAFE` |
| `has_fd` | `customer_kmeans_full` | NO | Baseline fixed deposit ownership feature prior to campaign. | `SAFE` |
| `has_insurance` | `customer_kmeans_full` | NO | Baseline insurance ownership feature prior to campaign. | `SAFE` |
| `has_investment` | `customer_kmeans_full` | NO | Baseline investment ownership feature prior to campaign. | `SAFE` |

## J. Product Catalog Mapping (P001–P010)

All 10 trainable campaign products map 1:1 to catalog records without missing entries:

| Campaign Product | Catalog Product Name | Category | Status |
| :--- | :--- | :--- | :--- |
| `P001` | Everyday Credit Card | Credit Card | MATCHED |
| `P002` | Premium Rewards Credit Card | Credit Card | MATCHED |
| `P003` | Quick Personal Loan | Personal Loan | MATCHED |
| `P004` | Dream Home Loan | Home Loan | MATCHED |
| `P005` | Secure Fixed Deposit | Fixed Deposit | MATCHED |
| `P006` | Growth Mutual Fund Plan | Investment | MATCHED |
| `P007` | Family Life Insurance | Life Insurance | MATCHED |
| `P008` | Premium Savings Account | Savings Account | MATCHED |
| `P009` | Digital-First Savings Account | Savings Account | MATCHED |
| `P010` | Two-Wheeler / Auto Loan | Vehicle Loan | MATCHED |

## K. Key Architectural Issues Requiring Decision Before Step 4 (Training Dataset Construction)

1. **Row Granularity Selection for Propensity Training Table**:
   - *Option A*: Retain campaign event-level granularity (143,725 rows). Each campaign contact is a training sample.
   - *Option B*: Aggregate to Customer-Product pair level (122,080 rows) by taking max(`converted`) as target and latest campaign features.
2. **Cold-Start Handling**:
   - 520 customers in `customer_kmeans_full` have 0 campaign history rows. They must be excluded during model training, but included during final propensity scoring and recommendation inference.
3. **Fixed Deposit Feature Leakage Guard**:
   - `term_deposit_subscribed` in `customer_kmeans_full` should be reviewed before training the P005 (Secure Fixed Deposit) model to avoid target leakage.
