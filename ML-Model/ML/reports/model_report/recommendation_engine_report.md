# Banking Product Recommendation Engine Report (Corrected)

**Cogni NPN Project — Step 9A Execution**

## 1. Executive Summary
- **Eligibility Source**: Raw business-unit fields from `customer_eligibility_profile.csv`, validated 1:1 against 50,000 customers.
- **Feature Separation**: Standardized features are used only for propensity scoring; raw values are used for eligibility and ownership.
- **Catalog Compliance**: All five catalog rules (`min_age`, `max_age`, `min_income`, `min_credit_score`, `min_balance`) are evaluated in raw units.
- **P008/P009 Limitation**: The source only provides `has_savings_account`, not variant-level savings ownership. Per approved MVP rule, any savings-account owner is excluded.
- **P010 Limitation**: No vehicle/auto-loan ownership field is supplied. P010 ownership is unavailable/not enforceable and is not inferred.

## 2. Customer Population & Recommendation Statistics
- **Total Customers Scored**: 50,000
- **Customers with ≥1 Recommendation**: 10,336
- **Customers with 0 Recommendations**: 39,664
- **Average Recommendations per Customer**: `0.31`

## 3. Product Recommendation Distribution
| Product ID | Product Name | Total Times Recommended |
| :--- | :--- | ---: |
| `P001` | Everyday Credit Card | 510 |
| `P002` | Premium Rewards Credit Card | 28 |
| `P003` | Quick Personal Loan | 941 |
| `P004` | Dream Home Loan | 657 |
| `P005` | Secure Fixed Deposit | 2,442 |
| `P006` | Growth Mutual Fund Plan | 4,275 |
| `P007` | Family Life Insurance | 5,540 |
| `P008` | Premium Savings Account | 0 |
| `P009` | Digital-First Savings Account | 0 |
| `P010` | Two-Wheeler / Auto Loan | 1,254 |

## 4. Step 9 vs Step 9A Comparison
| Metric | Old Step 9 | Corrected Step 9A | Change |
| :--- | ---: | ---: | ---: |
| Customers with ≥1 Rec | 13,536 | 10,336 | -3,200 |
| Total Recommendation Rows | 27,040 | 15,647 | -11,393 |
| Avg Recs / Customer | 0.54 | 0.31 | -0.23 |

### Removed Old Recommendations
- **Raw catalog eligibility**: 3,639 (P008 raw-eligibility failures: 3,639)
- **Raw ownership**: 10,159
- **Other reasons**: 2

## 5. Independent Validation
- **Full Candidate Evaluations**: `500,000`
- **Below-threshold Recommendations**: `0`
- **Eligibility Violations**: `0`
- **Already-owned Recommendations**: `0`
- **Unsupported Products**: `0`
- **P011–P016 Recommendations**: `0`
- **Duplicate Ranks**: `0`
- **Invalid Probabilities**: `0`
- **Missing Product Catalog Mappings**: `0`
- **Maximum Recommendations per Customer**: `3`
- **P008/P009 Savings Ownership Violations**: `0`
- **P010 Ownership Limitation Documented**: `True`
- **GenAI Marketing Text Generated**: **NO**
