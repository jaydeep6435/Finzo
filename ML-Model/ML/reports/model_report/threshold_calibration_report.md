# Probability Calibration & Product-Specific Threshold Report

**Cogni NPN Project — Step 8 Execution**

## 1. Executive Summary
- **Probability Calibration**: Sigmoid Platt Scaling was evaluated and applied on training probability logits to calibrate non-linear probability outputs.
- **Threshold Optimization**: Product-specific decision thresholds were optimized on the **Validation set** by maximizing **F1 Score**.
- **Test Holdout Strictness**: Test set metrics were calculated after locking all decisions for final reporting only.

## 2. Product Threshold & Calibration Summary

| Product ID | Product Name | Selected Model | Calibration | Selected Threshold | Val Prec | Val Recall | Val F1 | Val Pred Pos % | Actual Pos % | Test F1 | Test PR-AUC |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `P001` | Everyday Credit Card | **Random Forest** | `sigmoid` | `0.06` | `0.1534` | `0.2647` | `0.1942` | `10.74%` | `6.22%` | `0.1977` | `0.1307` |
| `P002` | Premium Rewards Credit Card | **Random Forest** | `sigmoid` | `0.01` | `0.1257` | `0.4388` | `0.1955` | `25.41%` | `7.28%` | `0.2243` | `0.1354` |
| `P003` | Quick Personal Loan | **LightGBM** | `sigmoid` | `0.18` | `0.1870` | `0.3267` | `0.2378` | `12.29%` | `7.03%` | `0.2269` | `0.1468` |
| `P004` | Dream Home Loan | **Random Forest** | `sigmoid` | `0.04` | `0.1657` | `0.4639` | `0.2442` | `19.94%` | `7.12%` | `0.2217` | `0.1564` |
| `P005` | Secure Fixed Deposit | **Random Forest** | `sigmoid` | `0.10` | `0.1535` | `0.3426` | `0.2120` | `11.93%` | `5.35%` | `0.2073` | `0.1478` |
| `P006` | Growth Mutual Fund Plan | **LightGBM** | `sigmoid` | `0.13` | `0.1731` | `0.3289` | `0.2269` | `13.08%` | `6.89%` | `0.1741` | `0.1283` |
| `P007` | Family Life Insurance | **LightGBM** | `sigmoid` | `0.12` | `0.2006` | `0.3404` | `0.2525` | `13.44%` | `7.92%` | `0.1926` | `0.1269` |
| `P008` | Premium Savings Account | **LightGBM** | `sigmoid` | `0.09` | `0.1495` | `0.4326` | `0.2222` | `19.18%` | `6.63%` | `0.2233` | `0.1602` |
| `P009` | Digital-First Savings Account | **Random Forest** | `sigmoid` | `0.02` | `0.1123` | `0.3000` | `0.1635` | `20.45%` | `7.66%` | `0.2279` | `0.1371` |
| `P010` | Two-Wheeler / Auto Loan | **XGBoost** | `sigmoid` | `0.14` | `0.1954` | `0.3711` | `0.2560` | `15.08%` | `7.94%` | `0.2000` | `0.1239` |

## 3. Product-by-Product Calibration & Threshold Details

### Product `P001` — Everyday Credit Card

- **Selected Production Model**: **Random Forest**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1036` → **Calibrated Brier Score**: `0.0661`
- **Baseline Log Loss**: `0.3544` → **Calibrated Log Loss**: `0.4229`
- **Optimized Recommendation Threshold**: **`0.06`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.1534`, Recall = `0.2647`, F1 = `0.1942`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `10.74%` (176 rows) vs Actual Base Conversion = `6.22%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1307`, Test ROC-AUC = `0.6892`, Test F1 at Threshold = `0.1977`

### Product `P002` — Premium Rewards Credit Card

- **Selected Production Model**: **Random Forest**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1264` → **Calibrated Brier Score**: `0.0837`
- **Baseline Log Loss**: `0.3989` → **Calibrated Log Loss**: `0.6171`
- **Optimized Recommendation Threshold**: **`0.01`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.1257`, Recall = `0.4388`, F1 = `0.1955`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `25.41%` (342 rows) vs Actual Base Conversion = `7.28%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1354`, Test ROC-AUC = `0.6862`, Test F1 at Threshold = `0.2243`

### Product `P003` — Quick Personal Loan

- **Selected Production Model**: **LightGBM**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1713` → **Calibrated Brier Score**: `0.0672`
- **Baseline Log Loss**: `0.5017` → **Calibrated Log Loss**: `0.3107`
- **Optimized Recommendation Threshold**: **`0.18`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.1870`, Recall = `0.3267`, F1 = `0.2378`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `12.29%` (353 rows) vs Actual Base Conversion = `7.03%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1468`, Test ROC-AUC = `0.6914`, Test F1 at Threshold = `0.2269`

### Product `P004` — Dream Home Loan

- **Selected Production Model**: **Random Forest**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1171` → **Calibrated Brier Score**: `0.0733`
- **Baseline Log Loss**: `0.3798` → **Calibrated Log Loss**: `0.3784`
- **Optimized Recommendation Threshold**: **`0.04`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.1657`, Recall = `0.4639`, F1 = `0.2442`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `19.94%` (543 rows) vs Actual Base Conversion = `7.12%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1564`, Test ROC-AUC = `0.7038`, Test F1 at Threshold = `0.2217`

### Product `P005` — Secure Fixed Deposit

- **Selected Production Model**: **Random Forest**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1188` → **Calibrated Brier Score**: `0.0606`
- **Baseline Log Loss**: `0.3893` → **Calibrated Log Loss**: `0.3629`
- **Optimized Recommendation Threshold**: **`0.10`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.1535`, Recall = `0.3426`, F1 = `0.2120`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `11.93%` (241 rows) vs Actual Base Conversion = `5.35%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1478`, Test ROC-AUC = `0.7021`, Test F1 at Threshold = `0.2073`

### Product `P006` — Growth Mutual Fund Plan

- **Selected Production Model**: **LightGBM**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1589` → **Calibrated Brier Score**: `0.0680`
- **Baseline Log Loss**: `0.4784` → **Calibrated Log Loss**: `0.3342`
- **Optimized Recommendation Threshold**: **`0.13`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.1731`, Recall = `0.3289`, F1 = `0.2269`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `13.08%` (283 rows) vs Actual Base Conversion = `6.89%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1283`, Test ROC-AUC = `0.6883`, Test F1 at Threshold = `0.1741`

### Product `P007` — Family Life Insurance

- **Selected Production Model**: **LightGBM**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1558` → **Calibrated Brier Score**: `0.0749`
- **Baseline Log Loss**: `0.4714` → **Calibrated Log Loss**: `0.3517`
- **Optimized Recommendation Threshold**: **`0.12`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.2006`, Recall = `0.3404`, F1 = `0.2525`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `13.44%` (319 rows) vs Actual Base Conversion = `7.92%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1269`, Test ROC-AUC = `0.6866`, Test F1 at Threshold = `0.1926`

### Product `P008` — Premium Savings Account

- **Selected Production Model**: **LightGBM**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1582` → **Calibrated Brier Score**: `0.0676`
- **Baseline Log Loss**: `0.4755` → **Calibrated Log Loss**: `0.3075`
- **Optimized Recommendation Threshold**: **`0.09`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.1495`, Recall = `0.4326`, F1 = `0.2222`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `19.18%` (408 rows) vs Actual Base Conversion = `6.63%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1602`, Test ROC-AUC = `0.7152`, Test F1 at Threshold = `0.2233`

### Product `P009` — Digital-First Savings Account

- **Selected Production Model**: **Random Forest**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1230` → **Calibrated Brier Score**: `0.0847`
- **Baseline Log Loss**: `0.4008` → **Calibrated Log Loss**: `0.5612`
- **Optimized Recommendation Threshold**: **`0.02`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.1123`, Recall = `0.3000`, F1 = `0.1635`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `20.45%` (454 rows) vs Actual Base Conversion = `7.66%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1371`, Test ROC-AUC = `0.6737`, Test F1 at Threshold = `0.2279`

### Product `P010` — Two-Wheeler / Auto Loan

- **Selected Production Model**: **XGBoost**
- **Calibration Method**: `sigmoid`
- **Baseline Brier Score**: `0.1689` → **Calibrated Brier Score**: `0.0766`
- **Baseline Log Loss**: `0.5025` → **Calibrated Log Loss**: `0.3270`
- **Optimized Recommendation Threshold**: **`0.14`** (Strategy: `Validation F1 Optimization`)
- **Validation Performance at Threshold**: Precision = `0.1954`, Recall = `0.3711`, F1 = `0.2560`
- **Predicted vs Actual Positives**: Predicted Positive Rate = `15.08%` (302 rows) vs Actual Base Conversion = `7.94%`
- **Final Test Holdout Evaluation**: Test PR-AUC = `0.1239`, Test ROC-AUC = `0.6721`, Test F1 at Threshold = `0.2000`
