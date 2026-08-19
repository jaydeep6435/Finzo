# Step 5 — Feature & Leakage Audit Report

**Cogni NPN Project — Data Quality & Security Assessment**

## 1. Executive Summary
Every candidate feature in `propensity_training_table.csv` was audited for semantic validity, information leakage, and product specificity before preprocessing.

## 2. Feature Audit Manifest Table

| Feature Column | Data Type Class | Included in Model? | Inclusion / Exclusion Rationale | Product-Specific Rule |
| :--- | :--- | :--- | :--- | :--- |
| `campaign_id` | Identifier | NO | Pure interaction event identifier. Used for tracking only. | Global Exclusion |
| `customer_id` | Identifier | NO | Pure customer identifier. Used for GroupKFold splitting and tracking. | Global Exclusion |
| `product_id` | Identifier | NO (Filtering) | Used to partition training sets per product. | Filter Column |
| `converted` | Target | NO (Target) | Supervised target variable. Isolated as y label. | Target Column |
| `pca_x`, `pca_y` | Excluded | NO | Dimensionality reduction coordinate excluded to prevent arbitrary information loss. | Global Exclusion |
| `product_id_P001` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `product_id_P002` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `product_id_P003` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `product_id_P004` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `product_id_P005` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `product_id_P006` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `product_id_P007` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `product_id_P008` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `product_id_P009` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `product_id_P010` | Excluded | NO | One-hot product column redundant when filtering dataset per product model. | Global Exclusion |
| `term_deposit_subscribed` | Binary | YES (Conditional) | Pre-existing account ownership feature for general products. Excluded for Fixed Deposit (P005) to eliminate target leakage. | Excluded for P005 |
| `campaign_days_since_start` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `campaign_month_sin` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `campaign_month_cos` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `campaign_dow_sin` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `campaign_dow_cos` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `offer_value` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `r_score` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `f_score` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `m_score` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `age` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `dependents` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `monthly_income` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `credit_score` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `customer_tenure_months` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `branch_visits` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `mobile_banking_usage` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `internet_banking_usage` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `app_logins_monthly` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `marketing_consent` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `recency_days` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `frequency_12m` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `monetary_12m` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `monthly_transaction_count` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `monthly_transaction_value` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `avg_transaction_amount` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `debit_transaction_count` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `credit_transaction_count` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `avg_debit_amount` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `avg_credit_amount` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `salary_credit_frequency` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `salary_credit_consistency` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `days_since_last_salary_credit` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `essential_spending_ratio` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `discretionary_spending_ratio` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `online_spending_ratio` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `investment_spending_ratio` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `active_transaction_months` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `transaction_consistency` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `large_transaction_frequency` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `net_disposable_income` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `emi_ratio` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `savings_ratio` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `balance_income_ratio` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `debt_income_ratio` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `digital_transaction_ratio` | Numerical | YES | Valid baseline customer / campaign behavioral metric. | Included for All |
| `city` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `occupation` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `segment` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `cluster_name` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `has_credit_card` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `has_personal_loan` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `has_home_loan` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `has_fd` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `has_insurance` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `has_investment` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `emp_Business` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `emp_Retired` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `emp_Salaried` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `emp_Self-Employed` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `emp_Student` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `emp_Unemployed` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `channel_App Push` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `channel_Call` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `channel_Email` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `channel_SMS` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `channel_WhatsApp` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `offer_type_Bonus Reward Points` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `offer_type_Cashback` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `offer_type_Fee Waiver` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `offer_type_Interest Rate Discount` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `offer_type_No Offer` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `offer_type_Processing Fee Waiver` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `campaign_segment_Digitally Engaged` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `campaign_segment_High-Value Customers` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `campaign_segment_Investment-Oriented` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `campaign_segment_Loan-Oriented` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `campaign_segment_Regular Banking Customers` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `campaign_segment_Young Professionals` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `campaign_priority_High` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `campaign_priority_Low` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `campaign_priority_Medium` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `contact_time_Afternoon` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `contact_time_Evening` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `contact_time_Morning` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
| `contact_time_Night` | Categorical | YES | Valid baseline customer / campaign categorical attribute. | Included for All |
