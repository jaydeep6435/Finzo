# ML-Model Project Structure

This inventory reflects the current workspace contents. Classifications describe the role of each path; they do not imply that every script should be re-run.

```text
ML-Model/
├── requirements.txt                         Dependency manifest
├── PROJECT_INSPECTION.md                    Historical Step 1 inspection document
├── config/
│   └── config.yaml                          Root-level configuration file
└── ML/
    ├── README.md                            Current ML documentation
    ├── PROJECT_STRUCTURE.md                 This folder inventory
    ├── __init__.py                          Python package marker
    ├── __pycache__/                         Generated Python bytecode cache
    ├── config/                              ML configuration
    ├── data/                                Inputs, intermediates, and outputs
    ├── models/                              Preprocessing, benchmark, and calibration artifacts
    ├── preprocessing/                       Data validation, assembly, and split scripts
    ├── propensity/                          Training, selection, and calibration scripts
    ├── recommendation/                      Eligibility, ownership, and ranking implementation
    ├── segmentation/                        Segmentation package marker
    ├── explainability/                      Explainability package marker
    ├── scripts/                             Batch and exploratory execution scripts
    ├── tests/                               Test package marker
    └── reports/                             Markdown reports and calibration plots
```

## Workspace root

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `requirements.txt` | Configuration | Python dependency list for the project runtime. |
| `PROJECT_INSPECTION.md` | Documentation | Historical Step 1 inspection report; it predates the implemented pipeline. |
| `config/config.yaml` | Configuration | Root-level configuration file present alongside the ML package. |
| `ML/` | Package / project module | The complete ML implementation documented below. |

## `ML/config/` — configuration

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/config/config.yaml` | Configuration | ML configuration file. |
| `ML/config/feature_manifest.yaml` | Configuration | Feature identifiers, numerical/categorical feature lists, exclusions, encoded feature names, and product-specific P005 exclusion. |
| `ML/config/recommendation_config.yaml` | Configuration | Trainable P001–P010 scope, catalog-only P011–P016 scope, Top-3 setting, calibration/threshold settings, and recommendation filter settings. |
| `ML/config/product_ownership_mapping.yaml` | Configuration | Raw ownership mappings for P001–P009 and the explicitly unenforceable P010 ownership status/limitation. |

## `ML/data/input/` — supplied scoring and training inputs

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/data/input/customer_kmeans_full.csv` | Input | 50,000-customer engineered feature table. Customer features are standardized for ML scoring. |
| `ML/data/input/customer_kmeans_output.csv` | Input | Customer feature table enriched with the existing K-Means `segment`, PCA coordinates, and `cluster_name`. |
| `ML/data/input/campaign_history_training_ready.csv` | Input | 143,725 campaign interactions with product/campaign fields and conversion target. |
| `ML/data/input/banking_products_catalog.csv` | Input | 16-product master catalog, P001–P016, including raw-unit eligibility constraints and product metadata. |

## `ML/data/intermediate/` — derived pipeline artifacts

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/data/intermediate/propensity_training_table.csv` | Intermediate artifact | 143,725-row campaign-contact training table created by joining trainable campaign history to customer and K-Means features. |
| `ML/data/intermediate/split_assignments.csv` | Intermediate artifact | Customer-grouped train/validation/test assignments for reproducible, leakage-safe evaluation. |
| `ML/data/intermediate/customer_eligibility_profile.csv` | Intermediate artifact | 50,000-customer raw profile used exclusively for eligibility and ownership decisions: raw age, income, credit score, balance, and raw 0/1 ownership flags. |

## `ML/data/output/` — result and registry artifacts

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/data/output/validation_report.json` | Output | Dataset validation results from Step 2. |
| `ML/data/output/relationship_analysis.json` | Output | Customer, segment, campaign, and product relationship-analysis results. |
| `ML/data/output/propensity_training_summary.json` | Output | Training-table construction summary. |
| `ML/data/output/preprocessing_summary.json` | Output | Preprocessing and customer-grouped split summary. |
| `ML/data/output/model_comparison.csv` | Output | Metrics for all 30 benchmark models (10 products × 3 algorithms). |
| `ML/data/output/best_model_per_product.csv` | Output | One selected production model per P001–P010. |
| `ML/data/output/model_registry.csv` | Model registry | Selected production model paths, validation/test metrics, calibration references, and selected thresholds for P001–P010. |
| `ML/data/output/threshold_results.csv` | Output | Sigmoid-calibration and product-specific threshold results for P001–P010. |
| `ML/data/output/customer_recommendations.csv` | Output | Corrected Step 9A flat recommendation output: ranked, eligible, threshold-qualified products. |
| `ML/data/output/customer_recommendations.json` | Output | Corrected Step 9A structured recommendation payload for downstream consumers; includes all scored customers. |

## `ML/models/` — model artifacts

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/models/__init__.py` | Package marker | Python package marker. |
| `ML/models/preprocessing/onehot_encoder.joblib` | Preprocessing artifact | Training-fitted `OneHotEncoder` reused by scoring and calibration workflows. |
| `ML/models/calibration/P001_calibrator.joblib` … `P010_calibrator.joblib` | Calibration artifacts | Ten sigmoid calibration artifacts, one for each trainable product. |
| `ML/models/P001/` … `ML/models/P010/` | Benchmark model artifacts | Each product folder contains `xgboost.joblib`, `lightgbm.joblib`, and `random_forest.joblib`: 30 trained benchmark artifacts total. The selected artifact for each product is recorded in `model_registry.csv`. |
| `ML/models/xgboost/__init__.py` | Package marker | XGBoost model namespace marker. |
| `ML/models/lightgbm/__init__.py` | Package marker | LightGBM model namespace marker. |
| `ML/models/random_forest/__init__.py` | Package marker | Random Forest model namespace marker. |

## `ML/preprocessing/` — preprocessing scripts

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/preprocessing/__init__.py` | Package marker | Python package marker. |
| `ML/preprocessing/validate_datasets.py` | Script | Validates source datasets, schemas, coverage, and data quality. |
| `ML/preprocessing/analyze_campaign_relationship.py` | Script | Analyzes customer, K-Means segment, campaign, and product relationships. |
| `ML/preprocessing/build_propensity_training_data.py` | Script | Builds the event-level P001–P010 propensity training table and feature manifest. |
| `ML/preprocessing/preprocess_features.py` | Script | Creates leakage-safe customer-grouped splits and fits/saves the OneHotEncoder. |
| `ML/preprocessing/build_eligibility_profile.py` | Script | Builds and validates the raw eligibility/ownership profile from the authoritative raw customer source. |
| `ML/preprocessing/__pycache__/` | Generated cache | Python bytecode created by local execution. |

## `ML/propensity/` — supervised propensity workflow

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/propensity/__init__.py` | Package marker | Python package marker. |
| `ML/propensity/train_models.py` | Script | Trains and evaluates XGBoost, LightGBM, and Random Forest benchmarks per trainable product. |
| `ML/propensity/select_models.py` | Script | Selects one production model per product and produces the model registry. |
| `ML/propensity/calibrate_and_threshold.py` | Script | Fits sigmoid calibration, searches product-specific validation thresholds, and writes threshold artifacts/reports. |

## `ML/recommendation/` — recommendation decision layer

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/recommendation/__init__.py` | Package marker | Python package marker. |
| `ML/recommendation/eligibility.py` | Script/module | Raw-unit catalog eligibility checks and raw-profile ownership checks. |
| `ML/recommendation/recommendation_engine.py` | Script/module | Loads registry, models, calibrators, feature encoder, catalog, and config; scores P001–P010, filters candidates, ranks Top-3 results, and emits candidate audit data. |
| `ML/recommendation/__pycache__/` | Generated cache | Python bytecode created by local execution. |

## Supporting packages

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/segmentation/__init__.py` | Package marker | Segmentation package marker; current K-Means outputs are consumed from `ML/data/input/`. |
| `ML/explainability/__init__.py` | Package marker | Explainability package marker; no explainability implementation files are currently present. |
| `ML/tests/__init__.py` | Package marker | Test package marker; no test modules are currently present. |
| `ML/__pycache__/` | Generated cache | Python bytecode created by local execution. |

## `ML/scripts/` — batch and exploratory scripts

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/scripts/__init__.py` | Package marker | Python package marker. |
| `ML/scripts/generate_recommendations.py` | Batch script | Runs Step 9A scoring, independent validation, before/after comparison, and writes recommendation CSV/JSON/report. |
| `ML/scripts/train.py` | Script | General training entry point present in the project. |
| `ML/scripts/deep_analysis.py` | Script | Additional analysis script. |
| `ML/scripts/scratch_inspect.py` | Exploratory script | Step 1 inspection scratch script. |
| `ML/scripts/scratch_step3_analysis.py` | Exploratory script | Step 3 analysis scratch script. |
| `ML/scripts/scratch_step4_build.py` | Exploratory script | Step 4 build scratch script. |
| `ML/scripts/scratch_step5_split.py` | Exploratory script | Step 5 split scratch script. |
| `ML/scripts/scratch_step7_select.py` | Exploratory script | Step 7 selection scratch script. |
| `ML/scripts/scratch_step8_calibration.py` | Exploratory script | Step 8 calibration scratch script. |
| `ML/scripts/scratch_step9_engine.py` | Exploratory script | Step 9 recommendation-engine scratch script. |
| `ML/scripts/scratch_test_calib.py` | Exploratory script | Calibration test scratch script. |
| `ML/scripts/__pycache__/` | Generated cache | Python bytecode created by local execution. |

## `ML/reports/` — reports and visual artifacts

| Path | Type | Purpose and contents |
| :--- | :--- | :--- |
| `ML/reports/model_report/model_training_report.md` | Report | Benchmark training metrics for the 30 models. |
| `ML/reports/model_report/model_selection_report.md` | Report | Production-model selection rationale and registry summary. |
| `ML/reports/model_report/threshold_calibration_report.md` | Report | Calibration and product-specific threshold methodology/results. |
| `ML/reports/model_report/recommendation_engine_report.md` | Report | Corrected Step 9A recommendation output, comparison, and independent validation. |
| `ML/reports/validation/data_quality_report.md` | Report | Dataset discovery, schema, quality, and coverage validation. |
| `ML/reports/validation/campaign_relationship_report.md` | Report | Campaign and customer/segment relationship analysis. |
| `ML/reports/validation/propensity_training_data_report.md` | Report | Propensity-training-table construction report. |
| `ML/reports/validation/preprocessing_report.md` | Report | Leakage-safe preprocessing and split report. |
| `ML/reports/validation/step5_feature_audit.md` | Report | Feature and leakage audit. |
| `ML/reports/validation/eligibility_audit.md` | Report | Step 9A raw-value eligibility and ownership audit, including P008/P009 and P010 limitations. |
| `ML/reports/plots/calibration/P001_calibration.png` … `P010_calibration.png` | Report visual artifacts | Ten validation calibration-curve plots, one per trainable product. |
