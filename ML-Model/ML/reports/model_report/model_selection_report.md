# Production Propensity Model Selection & Registry Report

**Cogni NPN Project — Step 7 Execution**

## 1. Model Selection Criteria & Methodology

- **Primary Selection Metric**: `Validation PR-AUC` (Precision-Recall Area Under Curve). Chosen due to class imbalance (~7% positive conversion rate).
- **Secondary Tie-Breaker**: `Validation ROC-AUC` followed by `Validation F1` and `Validation Brier Score`.
- **Test Holdout Strictness**: Test set metrics were calculated purely for final unbiased reporting and were **NOT used** for model selection.
- **Artifact Verification**: All 10 selected winning model `.joblib` files were verified for existence, loadability, and schema integrity.

## 2. Production Model Registry (1 Winning Model per Product)

| Product ID | Product Name | Winning Model | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Selection Rationale |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `P001` | Everyday Credit Card | **Random Forest** | `0.1221` | `0.6683` | `0.1773` | `0.1036` | `0.1307` | `0.6892` | Highest Validation PR-AUC (0.1221) compared to XGBoost (0.1193) and LightGBM (0.1155). |
| `P002` | Premium Rewards Credit Card | **Random Forest** | `0.1161` | `0.6606` | `0.0984` | `0.1264` | `0.1354` | `0.6862` | Highest Validation PR-AUC (0.1161) compared to LightGBM (0.1111) and XGBoost (0.1095). |
| `P003` | Quick Personal Loan | **LightGBM** | `0.1678` | `0.6996` | `0.2147` | `0.1713` | `0.1468` | `0.6914` | Highest Validation PR-AUC (0.1678) compared to XGBoost (0.1611) and Random Forest (0.1599). |
| `P004` | Dream Home Loan | **Random Forest** | `0.1594` | `0.7227` | `0.2268` | `0.1171` | `0.1564` | `0.7038` | Highest Validation PR-AUC (0.1594) compared to XGBoost (0.1502) and LightGBM (0.1465). |
| `P005` | Secure Fixed Deposit | **Random Forest** | `0.1194` | `0.6948` | `0.2090` | `0.1188` | `0.1478` | `0.7021` | Highest Validation PR-AUC (0.1194) compared to XGBoost (0.1160) and LightGBM (0.1087). |
| `P006` | Growth Mutual Fund Plan | **LightGBM** | `0.1706` | `0.6899` | `0.2131` | `0.1589` | `0.1283` | `0.6883` | Highest Validation PR-AUC (0.1706) compared to Random Forest (0.1639) and XGBoost (0.1616). |
| `P007` | Family Life Insurance | **LightGBM** | `0.1821` | `0.7182` | `0.2347` | `0.1558` | `0.1269` | `0.6866` | Highest Validation PR-AUC (0.1821) compared to Random Forest (0.1798) and XGBoost (0.1789). |
| `P008` | Premium Savings Account | **LightGBM** | `0.1508` | `0.7044` | `0.2113` | `0.1582` | `0.1602` | `0.7152` | Highest Validation PR-AUC (0.1508) compared to XGBoost (0.1448) and Random Forest (0.1388). |
| `P009` | Digital-First Savings Account | **Random Forest** | `0.1126` | `0.6399` | `0.1347` | `0.1230` | `0.1371` | `0.6737` | Highest Validation PR-AUC (0.1126) compared to LightGBM (0.1114) and XGBoost (0.1095). |
| `P010` | Two-Wheeler / Auto Loan | **XGBoost** | `0.1654` | `0.7000` | `0.2489` | `0.1689` | `0.1239` | `0.6721` | Highest Validation PR-AUC (0.1654) compared to LightGBM (0.1622) and Random Forest (0.1560). |

## 3. Product-by-Product Algorithm Comparison

### Product `P001` — Everyday Credit Card

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| Random Forest | `0.1221` | `0.6683` | `0.1773` | `0.1036` | `0.1307` | `0.6892` | **WINNER** |
| XGBoost | `0.1193` | `0.6646` | `0.1794` | `0.1524` | `0.1149` | `0.6488` | Benchmark |
| LightGBM | `0.1155` | `0.6476` | `0.1759` | `0.1449` | `0.1222` | `0.6361` | Benchmark |

> **Selection Decision**: Selected **Random Forest** for `P001` (Everyday Credit Card).

### Product `P002` — Premium Rewards Credit Card

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| Random Forest | `0.1161` | `0.6606` | `0.0984` | `0.1264` | `0.1354` | `0.6862` | **WINNER** |
| LightGBM | `0.1111` | `0.6564` | `0.1832` | `0.1533` | `0.1070` | `0.6441` | Benchmark |
| XGBoost | `0.1095` | `0.6557` | `0.1696` | `0.1569` | `0.1142` | `0.6589` | Benchmark |

> **Selection Decision**: Selected **Random Forest** for `P002` (Premium Rewards Credit Card).

### Product `P003` — Quick Personal Loan

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| LightGBM | `0.1678` | `0.6996` | `0.2147` | `0.1713` | `0.1468` | `0.6914` | **WINNER** |
| XGBoost | `0.1611` | `0.6992` | `0.2141` | `0.1742` | `0.1494` | `0.6882` | Benchmark |
| Random Forest | `0.1599` | `0.7065` | `0.2310` | `0.1298` | `0.1618` | `0.7063` | Benchmark |

> **Selection Decision**: Selected **LightGBM** for `P003` (Quick Personal Loan).

### Product `P004` — Dream Home Loan

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| Random Forest | `0.1594` | `0.7227` | `0.2268` | `0.1171` | `0.1564` | `0.7038` | **WINNER** |
| XGBoost | `0.1502` | `0.7146` | `0.2186` | `0.1660` | `0.1578` | `0.7003` | Benchmark |
| LightGBM | `0.1465` | `0.7030` | `0.2052` | `0.1645` | `0.1488` | `0.6964` | Benchmark |

> **Selection Decision**: Selected **Random Forest** for `P004` (Dream Home Loan).

### Product `P005` — Secure Fixed Deposit

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| Random Forest | `0.1194` | `0.6948` | `0.2090` | `0.1188` | `0.1478` | `0.7021` | **WINNER** |
| XGBoost | `0.1160` | `0.6830` | `0.1684` | `0.1685` | `0.1563` | `0.7065` | Benchmark |
| LightGBM | `0.1087` | `0.6668` | `0.1513` | `0.1578` | `0.1447` | `0.6993` | Benchmark |

> **Selection Decision**: Selected **Random Forest** for `P005` (Secure Fixed Deposit).

### Product `P006` — Growth Mutual Fund Plan

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| LightGBM | `0.1706` | `0.6899` | `0.2131` | `0.1589` | `0.1283` | `0.6883` | **WINNER** |
| Random Forest | `0.1639` | `0.7057` | `0.2340` | `0.1096` | `0.1468` | `0.7034` | Benchmark |
| XGBoost | `0.1616` | `0.7028` | `0.2138` | `0.1623` | `0.1213` | `0.6765` | Benchmark |

> **Selection Decision**: Selected **LightGBM** for `P006` (Growth Mutual Fund Plan).

### Product `P007` — Family Life Insurance

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| LightGBM | `0.1821` | `0.7182` | `0.2347` | `0.1558` | `0.1269` | `0.6866` | **WINNER** |
| Random Forest | `0.1798` | `0.7224` | `0.2388` | `0.1179` | `0.1433` | `0.6993` | Benchmark |
| XGBoost | `0.1789` | `0.7226` | `0.2378` | `0.1614` | `0.1439` | `0.7037` | Benchmark |

> **Selection Decision**: Selected **LightGBM** for `P007` (Family Life Insurance).

### Product `P008` — Premium Savings Account

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| LightGBM | `0.1508` | `0.7044` | `0.2113` | `0.1582` | `0.1602` | `0.7152` | **WINNER** |
| XGBoost | `0.1448` | `0.7045` | `0.2117` | `0.1642` | `0.1605` | `0.7138` | Benchmark |
| Random Forest | `0.1388` | `0.6967` | `0.2060` | `0.1183` | `0.1514` | `0.7208` | Benchmark |

> **Selection Decision**: Selected **LightGBM** for `P008` (Premium Savings Account).

### Product `P009` — Digital-First Savings Account

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| Random Forest | `0.1126` | `0.6399` | `0.1347` | `0.1230` | `0.1371` | `0.6737` | **WINNER** |
| LightGBM | `0.1114` | `0.6086` | `0.1733` | `0.1659` | `0.1265` | `0.6522` | Benchmark |
| XGBoost | `0.1095` | `0.6198` | `0.1698` | `0.1705` | `0.1382` | `0.6630` | Benchmark |

> **Selection Decision**: Selected **Random Forest** for `P009` (Digital-First Savings Account).

### Product `P010` — Two-Wheeler / Auto Loan

| Algorithm | Validation PR-AUC | Validation ROC-AUC | Validation F1 | Validation Brier Score | Test PR-AUC | Test ROC-AUC | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| XGBoost | `0.1654` | `0.7000` | `0.2489` | `0.1689` | `0.1239` | `0.6721` | **WINNER** |
| LightGBM | `0.1622` | `0.6918` | `0.2365` | `0.1654` | `0.1250` | `0.6614` | Benchmark |
| Random Forest | `0.1560` | `0.6982` | `0.2256` | `0.1189` | `0.1419` | `0.6931` | Benchmark |

> **Selection Decision**: Selected **XGBoost** for `P010` (Two-Wheeler / Auto Loan).

## 4. Production Architecture & Next Steps

- **Production Models Selected**: 10 winning model files mapped in `ML/data/output/model_registry.csv`.
- **Next Step (Step 8)**: Probability calibration and product-specific recommendation threshold optimization.
