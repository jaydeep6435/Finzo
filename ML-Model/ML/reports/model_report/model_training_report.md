# Master Propensity Model Benchmark & Evaluation Report

**Cogni NPN Project — Step 6 Execution**

## 1. Executive Summary
30 propensity models (10 products × 3 algorithms: XGBoost, LightGBM, Random Forest) were successfully trained on the customer-grouped training split and evaluated on validation and test holdout sets.

## 2. Product-by-Product Model Evaluation Results

### Product `P001` — Everyday Credit Card

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1193` | `0.6646` | `0.1794` | `0.1524` | `0.1149` | `0.6488` | `0.1822` | `0.1531` | 0.42s |
| **LightGBM** | `0.1155` | `0.6476` | `0.1759` | `0.1449` | `0.1222` | `0.6361` | `0.2010` | `0.1467` | 0.18s |
| **Random Forest** | `0.1221` | `0.6683` | `0.1773` | `0.1036` | `0.1307` | `0.6892` | `0.1493` | `0.1038` | 0.23s |

### Product `P002` — Premium Rewards Credit Card

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1095` | `0.6557` | `0.1696` | `0.1569` | `0.1142` | `0.6589` | `0.1709` | `0.1583` | 0.16s |
| **LightGBM** | `0.1111` | `0.6564` | `0.1832` | `0.1533` | `0.1070` | `0.6441` | `0.1746` | `0.1534` | 0.12s |
| **Random Forest** | `0.1161` | `0.6606` | `0.0984` | `0.1264` | `0.1354` | `0.6862` | `0.1912` | `0.1232` | 0.2s |

### Product `P003` — Quick Personal Loan

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1611` | `0.6992` | `0.2141` | `0.1742` | `0.1494` | `0.6882` | `0.2054` | `0.1779` | 0.2s |
| **LightGBM** | `0.1678` | `0.6996` | `0.2147` | `0.1713` | `0.1468` | `0.6914` | `0.2164` | `0.1739` | 0.14s |
| **Random Forest** | `0.1599` | `0.7065` | `0.2310` | `0.1298` | `0.1618` | `0.7063` | `0.2387` | `0.1309` | 0.26s |

### Product `P004` — Dream Home Loan

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1502` | `0.7146` | `0.2186` | `0.1660` | `0.1578` | `0.7003` | `0.2211` | `0.1688` | 0.19s |
| **LightGBM** | `0.1465` | `0.7030` | `0.2052` | `0.1645` | `0.1488` | `0.6964` | `0.2135` | `0.1682` | 0.14s |
| **Random Forest** | `0.1594` | `0.7227` | `0.2268` | `0.1171` | `0.1564` | `0.7038` | `0.2237` | `0.1225` | 0.25s |

### Product `P005` — Secure Fixed Deposit

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1160` | `0.6830` | `0.1684` | `0.1685` | `0.1563` | `0.7065` | `0.2326` | `0.1659` | 0.19s |
| **LightGBM** | `0.1087` | `0.6668` | `0.1513` | `0.1578` | `0.1447` | `0.6993` | `0.2232` | `0.1575` | 0.12s |
| **Random Forest** | `0.1194` | `0.6948` | `0.2090` | `0.1188` | `0.1478` | `0.7021` | `0.2092` | `0.1223` | 0.22s |

### Product `P006` — Growth Mutual Fund Plan

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1616` | `0.7028` | `0.2138` | `0.1623` | `0.1213` | `0.6765` | `0.1695` | `0.1662` | 0.18s |
| **LightGBM** | `0.1706` | `0.6899` | `0.2131` | `0.1589` | `0.1283` | `0.6883` | `0.1913` | `0.1607` | 0.12s |
| **Random Forest** | `0.1639` | `0.7057` | `0.2340` | `0.1096` | `0.1468` | `0.7034` | `0.1994` | `0.1110` | 0.22s |

### Product `P007` — Family Life Insurance

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1789` | `0.7226` | `0.2378` | `0.1614` | `0.1439` | `0.7037` | `0.2240` | `0.1690` | 0.18s |
| **LightGBM** | `0.1821` | `0.7182` | `0.2347` | `0.1558` | `0.1269` | `0.6866` | `0.1983` | `0.1650` | 0.13s |
| **Random Forest** | `0.1798` | `0.7224` | `0.2388` | `0.1179` | `0.1433` | `0.6993` | `0.2016` | `0.1232` | 0.24s |

### Product `P008` — Premium Savings Account

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1448` | `0.7045` | `0.2117` | `0.1642` | `0.1605` | `0.7138` | `0.2198` | `0.1737` | 0.2s |
| **LightGBM** | `0.1508` | `0.7044` | `0.2113` | `0.1582` | `0.1602` | `0.7152` | `0.2189` | `0.1697` | 0.18s |
| **Random Forest** | `0.1388` | `0.6967` | `0.2060` | `0.1183` | `0.1514` | `0.7208` | `0.2207` | `0.1250` | 0.25s |

### Product `P009` — Digital-First Savings Account

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1095` | `0.6198` | `0.1698` | `0.1705` | `0.1382` | `0.6630` | `0.2083` | `0.1767` | 0.21s |
| **LightGBM** | `0.1114` | `0.6086` | `0.1733` | `0.1659` | `0.1265` | `0.6522` | `0.2092` | `0.1699` | 0.16s |
| **Random Forest** | `0.1126` | `0.6399` | `0.1347` | `0.1230` | `0.1371` | `0.6737` | `0.1896` | `0.1277` | 0.24s |

### Product `P010` — Two-Wheeler / Auto Loan

| Algorithm | Val PR-AUC | Val ROC-AUC | Val F1 | Val Brier | Test PR-AUC | Test ROC-AUC | Test F1 | Test Brier | Train Time (s) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **XGBoost** | `0.1654` | `0.7000` | `0.2489` | `0.1689` | `0.1239` | `0.6721` | `0.1939` | `0.1789` | 0.19s |
| **LightGBM** | `0.1622` | `0.6918` | `0.2365` | `0.1654` | `0.1250` | `0.6614` | `0.1969` | `0.1760` | 0.16s |
| **Random Forest** | `0.1560` | `0.6982` | `0.2256` | `0.1189` | `0.1419` | `0.6931` | `0.2147` | `0.1196` | 0.22s |

## 3. Overall Benchmark Overview

| Product ID | Product Name | Best Val PR-AUC Model | Best Val PR-AUC | Best Val ROC-AUC Model | Best Val ROC-AUC |
| :--- | :--- | :--- | ---: | :--- | ---: |
| `P001` | Everyday Credit Card | **Random Forest** | `0.1221` | **Random Forest** | `0.6683` |
| `P002` | Premium Rewards Credit Card | **Random Forest** | `0.1161` | **Random Forest** | `0.6606` |
| `P003` | Quick Personal Loan | **LightGBM** | `0.1678` | **Random Forest** | `0.7065` |
| `P004` | Dream Home Loan | **Random Forest** | `0.1594` | **Random Forest** | `0.7227` |
| `P005` | Secure Fixed Deposit | **Random Forest** | `0.1194` | **Random Forest** | `0.6948` |
| `P006` | Growth Mutual Fund Plan | **LightGBM** | `0.1706` | **Random Forest** | `0.7057` |
| `P007` | Family Life Insurance | **LightGBM** | `0.1821` | **XGBoost** | `0.7226` |
| `P008` | Premium Savings Account | **LightGBM** | `0.1508` | **XGBoost** | `0.7045` |
| `P009` | Digital-First Savings Account | **Random Forest** | `0.1126` | **Random Forest** | `0.6399` |
| `P010` | Two-Wheeler / Auto Loan | **XGBoost** | `0.1654` | **XGBoost** | `0.7000` |
