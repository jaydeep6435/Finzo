# Data Preprocessing & Leakage-Safe Splitting Report

**Cogni NPN Project — Step 5 Execution**

## 1. Feature Classification & Audit Summary

- **Total Candidate Features**: 86
- **Numerical Features**: 45
- **Categorical / Binary Features**: 41
- **One-Hot Encoded String Categories**: 30 binary columns generated via `OneHotEncoder`

## 2. Split Strategy & Leakage Prevention

- **Chosen Split Strategy**: `Grouped Customer Split (GroupKFold by customer_id, 70% Train / 15% Validation / 15% Test)`
- **Rationale**: The dataset contains 19,222 customer-product pairs with multiple campaign interactions. A naive random row split or chronological split would place different campaign records of the SAME customer across Train and Validation/Test sets, causing severe customer-level feature leakage. Grouping by `customer_id` guarantees **100% customer isolation** between splits.

## 3. Global Split Statistics & Customer Overlap

| Split | Row Count | Customer Count | Positives (1) | Negatives (0) | Positive Rate |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `TRAIN` | 100,637 | 34,636 | 7,093 | 93,544 | 7.05% |
| `VALIDATION` | 21,487 | 7,422 | 1,511 | 19,976 | 7.03% |
| `TEST` | 21,601 | 7,422 | 1,567 | 20,034 | 7.25% |

### Customer Overlap Check
- **Train ↔ Validation Overlap**: 0 customers (**0.00%**)
- **Train ↔ Test Overlap**: 0 customers (**0.00%**)
- **Validation ↔ Test Overlap**: 0 customers (**0.00%**)

## 4. Product-Level Data & Class Distributions

| Product ID | Product Name | Train Rows (Pos %) | Val Rows (Pos %) | Test Rows (Pos %) | Overall Positives |
| :--- | :--- | :--- | :--- | :--- | ---: |
| `P001` | Everyday Credit Card | 7,356 (6.65%) | 1,639 (6.22%) | 1,535 (6.58%) | 692 |
| `P002` | Premium Rewards Credit Card | 6,421 (7.57%) | 1,346 (7.28%) | 1,376 (7.19%) | 683 |
| `P003` | Quick Personal Loan | 13,108 (7.35%) | 2,872 (7.03%) | 2,850 (7.09%) | 1,368 |
| `P004` | Dream Home Loan | 12,662 (7.15%) | 2,723 (7.12%) | 2,749 (7.57%) | 1,307 |
| `P005` | Secure Fixed Deposit | 9,439 (6.72%) | 2,020 (5.35%) | 2,073 (7.96%) | 907 |
| `P006` | Growth Mutual Fund Plan | 9,874 (6.18%) | 2,163 (6.89%) | 2,087 (6.61%) | 897 |
| `P007` | Family Life Insurance | 11,172 (6.60%) | 2,374 (7.92%) | 2,452 (7.26%) | 1,103 |
| `P008` | Premium Savings Account | 10,500 (7.70%) | 2,127 (6.63%) | 2,234 (6.94%) | 1,104 |
| `P009` | Digital-First Savings Account | 10,568 (7.05%) | 2,220 (7.66%) | 2,224 (8.23%) | 1,098 |
| `P010` | Two-Wheeler / Auto Loan | 9,537 (7.50%) | 2,003 (7.94%) | 2,021 (6.83%) | 1,012 |

## 5. P005 Fixed Deposit Leakage Rule & Preprocessing Artifacts

- **P005 Fixed Deposit Handling**: `term_deposit_subscribed` is explicitly excluded from X features during P005 training and inference to avoid target leakage.
- **One-Hot Encoder Artifact**: `ML/models/preprocessing/onehot_encoder.joblib` (fitted exclusively on training set rows).
- **Reproducibility Assignment File**: `ML/data/intermediate/split_assignments.csv`.
