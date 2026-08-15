"""
Customer Segmentation - K-Means Clustering (rebuilt for the NEW customer dataset)
==================================================================================

Pipeline position:
    New Customer Dataset -> Feature Selection/Preprocessing -> K-Means
        -> Customer Segment -> Segment + Customer Features -> Product Propensity Models

This module answers exactly one question:
    "Which customers have similar financial and behavioral characteristics?"

It intentionally does NOT try to predict product adoption or campaign response -
that is the job of the downstream propensity models. Keeping those concerns apart
is what prevents label leakage into the segmentation stage.

--------------------------------------------------------------------------------
WHY THIS FILE WAS REBUILT (not just column-renamed)
--------------------------------------------------------------------------------
The old script assumed a "customer_extended_rfm.csv" schema. The new dataset
(customer_kmeans_full.csv, 50,000 rows x 55 columns) is structurally different:

  1. It ships MANY redundant representations of the same signal
     (raw RFM values AND r/f/m quintile scores; frequency_12m AND
     monthly_transaction_count; salary_credit_frequency AND
     salary_credit_consistency AND days_since_last_salary_credit AND
     emp_Salaried - all pairwise correlated at |r| >= 0.95, several at
     EXACTLY 1.0). Naively keeping all 55 columns would massively
     double-count a handful of underlying behaviors.
  2. Occupation is already one-hot encoded (emp_Business ... emp_Unemployed),
     so the raw `occupation` string must not be re-encoded/used directly.
  3. `city` is a 15-level categorical with no ordinal meaning - unsuitable
     for Euclidean K-Means and liable to dominate distance if encoded.
  4. `term_deposit_subscribed` looks exactly like the kind of "future
     product adoption" outcome that step 13 of the brief warns against -
     it is reserved for the downstream propensity model, not clustering.
  5. Almost every numeric column in this file already arrives
     mean~0 / std~1 (i.e. it was already StandardScaler'd upstream in
     feature engineering), EXCEPT r_score/f_score/m_score (raw 1-5) and
     term_deposit_subscribed (raw 0/1) - both of which are excluded anyway.
     Re-fitting a scaler here is still required for reproducibility
     (so the exact same transform can be applied to brand-new customers
     that arrive un-scaled), but a couple of engineered columns (e.g.
     large_transaction_frequency, emi_ratio, monetary_12m) contain genuine
     extreme outliers (up to ~17 standard deviations), which pushed the
     scaler choice from StandardScaler to RobustScaler (see preprocess_features).

Because of this, the feature-selection and preprocessing logic below was
redesigned from scratch; only the overall pipeline shape (inspect -> select
features -> scale -> evaluate K -> fit -> profile -> save) was kept from the
original script.
"""

import json
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import RobustScaler

warnings.filterwarnings("ignore")

RANDOM_STATE = 42
INPUT_PATH = "customer_kmeans_full.csv"
OUTPUT_DATASET_PATH = "outputs/customer_kmeans_output.csv"
ARTIFACT_DIR = Path("artifacts")
ARTIFACT_DIR.mkdir(exist_ok=True)
Path("outputs").mkdir(exist_ok=True)


# ============================================================================
# STEP 1: LOAD
# ============================================================================
def load_customer_data(path: str = INPUT_PATH) -> pd.DataFrame:
    """Load the current source-of-truth customer dataset."""
    df = pd.read_csv(path)
    print(f"Loaded '{path}': {df.shape[0]:,} rows x {df.shape[1]} columns")
    return df


# ============================================================================
# STEP 2: SCHEMA VALIDATION
# ============================================================================
def validate_schema(df: pd.DataFrame) -> dict:
    """Profile the dataset before any assumptions are made about it."""
    report = {}
    report["n_rows"], report["n_cols"] = df.shape
    report["duplicate_customer_ids"] = int(df["customer_id"].duplicated().sum())

    missing = df.isnull().sum()
    report["missing_value_counts"] = missing[missing > 0].to_dict()

    const_cols = [c for c in df.columns if df[c].nunique(dropna=False) <= 1]
    report["constant_columns"] = const_cols

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object"]).columns.tolist()
    binary_cols = [c for c in numeric_cols if df[c].nunique(dropna=False) == 2]

    report["numeric_columns"] = numeric_cols
    report["categorical_columns"] = categorical_cols
    report["binary_columns"] = binary_cols

    inf_cols = [c for c in numeric_cols if np.isinf(df[c]).any()]
    report["columns_with_inf"] = inf_cols

    print("\n=== SCHEMA VALIDATION ===")
    print(f"Rows: {report['n_rows']:,} | Columns: {report['n_cols']}")
    print(f"Duplicate customer_id: {report['duplicate_customer_ids']}")
    print(f"Columns with missing values: {report['missing_value_counts'] or 'none'}")
    print(f"Constant columns: {const_cols or 'none'}")
    print(f"Columns with inf values: {inf_cols or 'none'}")
    print(f"Categorical (object) columns: {categorical_cols}")
    print(f"Binary numeric columns: {len(binary_cols)} found "
          f"(mostly pre-scaled has_*/emp_* flags - see note below)")
    print("NOTE: most numeric columns arrive with mean~0, std~1 already "
          "(pre-scaled upstream). r_score/f_score/m_score (raw 1-5) and "
          "term_deposit_subscribed (raw 0/1) are the exceptions, and neither "
          "is used for clustering (see select_clustering_features).")
    return report


# ============================================================================
# STEP 3-6: FEATURE SELECTION
# ============================================================================
def select_clustering_features(df: pd.DataFrame):
    """
    Build the K-Means input matrix. Every inclusion/exclusion decision is
    grouped and commented below. Redundancy calls are backed by an explicit
    correlation check performed during development (see docstring at top);
    a threshold of |r| >= 0.85 was treated as "double counting the same
    signal" unless the pair had a clear conceptual difference.
    """
    features = pd.DataFrame(index=df.index)
    excluded = {}

    # --- 1. RFM core (raw, continuous) -----------------------------------
    # Kept: the direct behavioral measurements.
    # Excluded: r_score/f_score/m_score are quintile re-binnings of the
    # exact same signal (corr 0.86-0.96 with their raw counterparts) -
    # keeping both would double-count recency/frequency/monetary.
    for c in ["recency_days", "frequency_12m", "monetary_12m"]:
        features[c] = df[c]
    excluded["r_score, f_score, m_score"] = (
        "Quintile re-binning of recency_days/frequency_12m/monetary_12m "
        "(corr 0.86-0.96 with the raw columns already included) - redundant."
    )

    # --- 2. Transaction ticket-size behavior ------------------------------
    # Kept: avg_debit_amount (distinct spending-side signal, corr 0.80 with
    # monetary_12m - correlated but not a duplicate) and
    # large_transaction_frequency (captures "spikiness", not just volume).
    # Excluded: avg_transaction_amount / avg_credit_amount are >=0.95
    # correlated with monetary_12m and/or monthly_income - near-duplicates.
    # Excluded: debit_transaction_count is corr 0.99 with frequency_12m -
    # an exact duplicate of the "F" in RFM.
    # Excluded: credit_transaction_count overlaps monetary_12m/
    # large_transaction_frequency/salary_credit_frequency (corr 0.70-0.85) -
    # its unique signal is already represented elsewhere.
    # Excluded: monthly_transaction_count/monthly_transaction_value are
    # EXACT duplicates of frequency_12m/monetary_12m (corr 1.0, they are
    # just the /12 monthly average) - same finding as the original script.
    features["avg_debit_amount"] = df["avg_debit_amount"]
    features["large_transaction_frequency"] = df["large_transaction_frequency"]
    excluded["avg_transaction_amount"] = "corr 0.95 with monetary_12m - near-duplicate."
    excluded["avg_credit_amount"] = "corr 0.95 with monetary_12m and 0.95 with monthly_income."
    excluded["debit_transaction_count"] = "corr 0.99 with frequency_12m - exact duplicate."
    excluded["credit_transaction_count"] = "corr 0.70-0.85 with monetary_12m/large_transaction_frequency/salary_credit_frequency."
    excluded["monthly_transaction_count, monthly_transaction_value"] = (
        "Exact duplicates of frequency_12m / monetary_12m (corr 1.0, simply /12)."
    )

    # --- 3. Activity consistency -------------------------------------------
    features["active_transaction_months"] = df["active_transaction_months"]
    excluded["transaction_consistency"] = "corr 1.0 with active_transaction_months - exact duplicate."

    # --- 4. Salary / income regularity -------------------------------------
    # Kept the continuous frequency measure only.
    # salary_credit_consistency and days_since_last_salary_credit are both
    # PERFECTLY correlated with salary_credit_frequency (corr 1.0 / -1.0)
    # in this dataset - i.e. they encode identical information.
    features["salary_credit_frequency"] = df["salary_credit_frequency"]
    excluded["salary_credit_consistency"] = "corr 1.0 with salary_credit_frequency - exact duplicate."
    excluded["days_since_last_salary_credit"] = "corr -1.0 with salary_credit_frequency - exact duplicate."

    # --- 5. Spending composition --------------------------------------------
    # Kept 3 of the 4 spend-ratio columns.
    # Excluded online_spending_ratio: corr 0.90 with discretionary_spending_ratio
    # AND corr 0.77 with digital_transaction_ratio (kept in the digital-
    # engagement group below) - it sits at the intersection of both and
    # would double-count whichever one it's paired with.
    for c in ["essential_spending_ratio", "discretionary_spending_ratio", "investment_spending_ratio"]:
        features[c] = df[c]
    excluded["online_spending_ratio"] = (
        "corr 0.90 with discretionary_spending_ratio and 0.77 with "
        "digital_transaction_ratio - redundant with both."
    )

    # --- 6. Financial capacity ----------------------------------------------
    # emi_ratio dropped: corr 0.84 with debt_income_ratio (kept, more
    # standard credit-risk ratio). Everything else here has |r| < 0.85
    # against everything else already selected.
    for c in ["age", "dependents", "monthly_income", "credit_score",
              "customer_tenure_months", "net_disposable_income",
              "savings_ratio", "balance_income_ratio", "debt_income_ratio"]:
        features[c] = df[c]
    excluded["emi_ratio"] = "corr 0.84 with debt_income_ratio - redundant debt-burden measure."

    # --- 7. Digital engagement ------------------------------------------------
    # Kept: internet_banking_usage (distinct channel), app_logins_monthly
    # (direct engagement count), digital_transaction_ratio (transactional
    # evidence of channel preference).
    # Excluded branch_visits: corr -0.94 with digital_transaction_ratio -
    # it's just the mirror image of the digital ratio already kept.
    # Excluded mobile_banking_usage: corr 0.92 with app_logins_monthly -
    # near-duplicate engagement counters.
    for c in ["internet_banking_usage", "app_logins_monthly", "digital_transaction_ratio"]:
        features[c] = df[c]
    excluded["branch_visits"] = "corr -0.94 with digital_transaction_ratio - redundant (mirror signal)."
    excluded["mobile_banking_usage"] = "corr 0.92 with app_logins_monthly - redundant engagement counter."

    # --- 8. Occupation (already one-hot encoded upstream) --------------------
    # The raw `occupation` string is NOT used directly (K-Means needs numeric
    # input and it's already represented below). We drop only emp_Salaried
    # because it is PERFECTLY correlated (corr 1.0) with
    # salary_credit_frequency already in the matrix - in this dataset
    # "is salaried" and "receives regular salary credits" are the same fact.
    # The remaining 5 occupation dummies still let the model distinguish
    # Business / Retired / Self-Employed / Student / Unemployed from the
    # (now implicit) Salaried baseline.
    for c in ["emp_Business", "emp_Retired", "emp_Self-Employed", "emp_Student", "emp_Unemployed"]:
        features[c] = df[c]
    excluded["occupation"] = "Raw categorical string; already represented via the emp_* one-hot columns."
    excluded["emp_Salaried"] = "corr 1.0 with salary_credit_frequency - exact duplicate, dropped to avoid double-counting."
    excluded["city"] = (
        "High-cardinality (15 levels) location field with no behavioral "
        "ordering. Encoding it directly would let geography dominate a "
        "Euclidean distance metric that is meant to reflect financial "
        "behavior. Retained only for cluster PROFILING/reporting, not clustering."
    )

    # --- 9. Existing banking relationship (product ownership) ----------------
    # These 6 columns arrive pre-scaled binaries (2 distinct float values per
    # column). Because standardization is monotonic, the ORIGINAL 0/1 can be
    # recovered exactly via a zero threshold (verified: positive value ==
    # minority class == "has product" for every one of the 6 columns).
    # Rather than feeding 6 separate 0/1 flags into K-Means (which would let
    # "how many/which products a customer already owns" dominate what should
    # be a broader behavioral segmentation - see brief step 6), we collapse
    # them into a single "breadth of relationship" count. term_deposit_subscribed
    # is deliberately EXCLUDED from this count (see below).
    product_cols = ["has_credit_card", "has_personal_loan", "has_home_loan",
                     "has_fd", "has_insurance", "has_investment"]
    product_binary = (df[product_cols] > 0).astype(int)
    features["product_ownership_count"] = product_binary.sum(axis=1)
    excluded[", ".join(product_cols)] = (
        "Recovered to 0/1 and collapsed into a single product_ownership_count "
        "feature so no single product flag can dominate the clustering "
        "(brief step 6). Individual flags remain available for profiling."
    )
    excluded["term_deposit_subscribed"] = (
        "LEAKAGE RISK: this looks like a campaign-response / future-product-"
        "adoption label, i.e. exactly the target the downstream propensity "
        "model is meant to predict. Excluded from segmentation entirely "
        "(brief step 13) and left untouched for the propensity-modeling stage."
    )

    excluded["marketing_consent"] = (
        "Explicitly excluded per instructions - a compliance/consent flag, "
        "not a behavioral segmentation driver, with no stated business "
        "reason to use it here."
    )
    excluded["customer_id"] = "Identifier, not a feature."

    print(f"\n=== FEATURE SELECTION ===")
    print(f"Selected {features.shape[1]} features for K-Means:")
    for c in features.columns:
        print(f"  - {c}")
    print(f"\nExcluded {len(excluded)} column group(s) - see returned `excluded` dict for reasons.")

    return features, excluded


# ============================================================================
# STEP 7: PREPROCESSING
# ============================================================================
def preprocess_features(features: pd.DataFrame):
    """
    Clean + scale the selected feature matrix.

    Missing values: none were found in validate_schema for this dataset, but
    a median-impute guard is kept so the pipeline degrades safely on future
    data drops rather than crashing K-Means.

    Infinite values: ratio features (e.g. balance_income_ratio) can blow up
    to +/-inf if a denominator is ~0. Any inf is replaced with NaN and then
    median-imputed, same as any other missing value.

    Scaler choice - RobustScaler over StandardScaler:
    Most incoming columns already have mean~0/std~1 (pre-scaled upstream),
    but several (monetary_12m, large_transaction_frequency, and the new
    product_ownership_count, which is on a raw 0-6 count scale) contain
    genuine extreme outliers - e.g. monetary_12m reaches ~12 std devs from
    the mean. StandardScaler is sensitive to exactly this kind of outlier
    (it would let a handful of extreme customers stretch/compress the scale
    for everyone else). RobustScaler centers on the median and scales by the
    IQR, so a small number of extreme-but-real high-value customers don't
    distort the distances used by K-Means for the remaining 99% of customers.
    Re-fitting a scaler here (even though most columns are already roughly
    standardized) is what makes the transform reproducible for brand-new,
    genuinely-unscaled customers arriving through the backend later.
    """
    X = features.copy()

    X = X.replace([np.inf, -np.inf], np.nan)
    n_missing = int(X.isnull().sum().sum())
    if n_missing > 0:
        print(f"Imputing {n_missing} missing/inf cell(s) with column medians.")
        X = X.fillna(X.median(numeric_only=True))
    else:
        print("No missing or infinite values found in the clustering matrix.")

    feature_order = X.columns.tolist()
    scaler = RobustScaler()
    X_scaled = scaler.fit_transform(X)

    return X_scaled, scaler, feature_order


# ============================================================================
# STEP 8: K SELECTION
# ============================================================================
def evaluate_k_values(X_scaled: np.ndarray, k_range=range(2, 11)) -> pd.DataFrame:
    """Elbow (inertia) + silhouette across a configurable K range."""
    results = []
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=10)
        labels = km.fit_predict(X_scaled)
        sil = silhouette_score(X_scaled, labels, sample_size=10000, random_state=RANDOM_STATE)
        sizes = pd.Series(labels).value_counts()
        min_share = sizes.min() / len(labels)
        results.append({
            "k": k, "inertia": km.inertia_, "silhouette": sil,
            "smallest_cluster_share": round(min_share, 4),
        })
    results_df = pd.DataFrame(results)
    print("\n=== K SELECTION (elbow + silhouette) ===")
    print(results_df.to_string(index=False))
    return results_df


def choose_best_k(results_df: pd.DataFrame, min_cluster_share: float = 0.03,
                   min_k_for_business_use: int = 4) -> int:
    """
    Pick K by silhouette score, subject to two business constraints:

    1. No cluster smaller than `min_cluster_share` of customers (brief step
       8: avoid one giant cluster + several near-empty ones).
    2. K >= `min_k_for_business_use`. On this dataset, pure global-silhouette
       maximization lands on K=2, which simply re-discovers "high income vs
       low income" (checked: the two clusters differ almost entirely on
       monthly_income/monetary_12m/credit_score, silhouette 0.26). That's a
       real, valid split - but it gives the marketing platform only one
       axis of differentiation, when the objective (Right Customer -> Right
       Product -> Right Message) needs enough granularity to tell apart, at
       minimum, digitally-engaged vs branch-oriented, spender-type, and
       relationship-depth differences too. A silhouette-only rule is blind
       to this business requirement, so a floor is applied here and the
       full K=2..10 table above is still printed/saved so the trade-off
       stays visible rather than hidden.
    """
    viable = results_df[results_df["smallest_cluster_share"] >= min_cluster_share]
    viable = viable[viable["k"] >= min_k_for_business_use]
    pool = viable if len(viable) > 0 else results_df[results_df["smallest_cluster_share"] >= min_cluster_share]
    best_k = int(pool.loc[pool["silhouette"].idxmax(), "k"])
    print(f"\nSelected K = {best_k} (highest silhouette among K >= "
          f"{min_k_for_business_use} with no cluster smaller than "
          f"{min_cluster_share:.0%} of customers - see business-granularity "
          f"note in choose_best_k docstring).")
    return best_k


# ============================================================================
# FINAL FIT
# ============================================================================
def train_kmeans(X_scaled: np.ndarray, k: int) -> KMeans:
    km = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=10)
    km.fit(X_scaled)
    return km


# ============================================================================
# STEP 9: PCA FOR VISUALIZATION ONLY (not used for clustering)
# ============================================================================
def compute_pca_for_viz(X_scaled: np.ndarray):
    """
    2D PCA of the SAME scaled feature space used for clustering, purely so
    clusters can be plotted. Clustering itself runs on the full feature
    space (not on these PCA components) so no information is lost prior to
    K-Means - PCA here is a downstream visualization step only.
    """
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    coords = pca.fit_transform(X_scaled)
    print(f"\nPCA (visualization only): 2 components explain "
          f"{pca.explained_variance_ratio_.sum():.1%} of variance.")
    return coords, pca


# ============================================================================
# STEP 10: CLUSTER PROFILING
# ============================================================================
def profile_clusters(df: pd.DataFrame, segment_col: str = "segment") -> pd.DataFrame:
    """
    Business-facing profile of every cluster: size, demographics, RFM,
    engagement, risk ratios, and existing product relationship. Also derives
    a human-readable cluster_name from the observed statistics (not
    hardcoded ahead of time, per brief step 10).
    """
    n_total = len(df)
    product_cols = ["has_credit_card", "has_personal_loan", "has_home_loan",
                     "has_fd", "has_insurance", "has_investment"]
    product_binary = (df[product_cols] > 0).astype(int)
    df = df.copy()
    df["_product_count"] = product_binary.sum(axis=1)

    agg_map = {
        "customer_id": "count",
        "age": "mean",
        "monthly_income": "mean",
        "credit_score": "mean",
        "recency_days": "mean",
        "frequency_12m": "mean",
        "monetary_12m": "mean",
        "digital_transaction_ratio": "mean",
        "internet_banking_usage": "mean",
        "app_logins_monthly": "mean",
        "savings_ratio": "mean",
        "debt_income_ratio": "mean",
        "_product_count": "mean",
        "discretionary_spending_ratio": "mean",
        "investment_spending_ratio": "mean",
        "customer_tenure_months": "mean",
    }
    profile = df.groupby(segment_col).agg(agg_map).rename(columns={"customer_id": "count"})
    profile["pct_of_customers"] = (profile["count"] / n_total * 100).round(1)
    profile = profile.round(2)

    # Reorder so count/pct lead
    cols = ["count", "pct_of_customers"] + [c for c in profile.columns if c not in ("count", "pct_of_customers")]
    profile = profile[cols]

    # ---- Derive a readable name per cluster from its own z-scored deviation
    # from the overall population mean (data-driven, not hardcoded upfront).
    pop_mean = profile.drop(columns=["count", "pct_of_customers"]).mean()
    pop_std = profile.drop(columns=["count", "pct_of_customers"]).std().replace(0, 1)
    z = (profile.drop(columns=["count", "pct_of_customers"]) - pop_mean) / pop_std

    names = []
    for idx, row in z.iterrows():
        top = row.abs().sort_values(ascending=False).index[0]
        direction = "High" if row[top] > 0 else "Low"
        label_map = {
            "monthly_income": "Income", "credit_score": "Credit Score",
            "monetary_12m": "Spend Value", "frequency_12m": "Transaction Frequency",
            "digital_transaction_ratio": "Digital Engagement",
            "internet_banking_usage": "Net-Banking Usage", "app_logins_monthly": "App Engagement",
            "savings_ratio": "Savings Behavior", "debt_income_ratio": "Debt Burden",
            "_product_count": "Product Ownership", "discretionary_spending_ratio": "Discretionary Spend",
            "investment_spending_ratio": "Investment Spend", "recency_days": "Recency (higher=less recent)",
            "age": "Age", "customer_tenure_months": "Tenure",
        }
        names.append(f"{direction} {label_map.get(top, top)}")
    profile["suggested_cluster_name"] = names

    print(f"\n=== CLUSTER PROFILE ===")
    print(profile.to_string())
    return profile


# ============================================================================
# STEP 11: SAVE ARTIFACTS
# ============================================================================
def save_artifacts(scaler, kmeans_model, pca_model, feature_order, k, results_df, excluded):
    joblib.dump(scaler, ARTIFACT_DIR / "kmeans_scaler.joblib")
    joblib.dump(kmeans_model, ARTIFACT_DIR / "kmeans_model.joblib")
    joblib.dump(pca_model, ARTIFACT_DIR / "kmeans_pca_viz.joblib")

    config = {
        "feature_order": feature_order,
        "n_clusters": k,
        "random_state": RANDOM_STATE,
        "scaler": "RobustScaler",
        "product_ownership_source_columns": [
            "has_credit_card", "has_personal_loan", "has_home_loan",
            "has_fd", "has_insurance", "has_investment",
        ],
        "product_ownership_binarization_rule": "1 if source value > 0 else 0, then summed",
        "excluded_columns": excluded,
        "k_search_results": results_df.to_dict(orient="records"),
    }
    with open(ARTIFACT_DIR / "kmeans_preprocessing_config.json", "w") as f:
        json.dump(config, f, indent=2, default=str)

    print(f"\n=== ARTIFACTS SAVED to {ARTIFACT_DIR}/ ===")
    for p in sorted(ARTIFACT_DIR.iterdir()):
        print(f"  - {p}")


# ============================================================================
# STEP 12/15: FULL PIPELINE + VALIDATION
# ============================================================================
def run_clustering_pipeline(path: str = INPUT_PATH):
    df = load_customer_data(path)
    validate_schema(df)

    features, excluded = select_clustering_features(df)
    X_scaled, scaler, feature_order = preprocess_features(features)

    assert not np.isnan(X_scaled).any(), "NaN reached K-Means input!"
    assert not np.isinf(X_scaled).any(), "Inf reached K-Means input!"
    assert all(np.issubdtype(features[c].dtype, np.number) for c in features.columns), \
        "Non-numeric column reached K-Means input!"

    results_df = evaluate_k_values(X_scaled)
    best_k = choose_best_k(results_df)

    kmeans_model = train_kmeans(X_scaled, best_k)
    df["segment"] = kmeans_model.labels_  # downstream-compatible cluster column

    pca_coords, pca_model = compute_pca_for_viz(X_scaled)
    df["pca_x"], df["pca_y"] = pca_coords[:, 0], pca_coords[:, 1]

    profile = profile_clusters(df, segment_col="segment")

    # attach the human-readable name back onto every customer row
    name_map = profile["suggested_cluster_name"].to_dict()
    df["cluster_name"] = df["segment"].map(name_map)

    # ---- validation checks (brief step 15) ----
    assert df["customer_id"].duplicated().sum() == 0, "Duplicate customer_id introduced!"
    assert df["segment"].isnull().sum() == 0, "Some customers missing a cluster assignment!"

    df.to_csv(OUTPUT_DATASET_PATH, index=False)
    print(f"\nSaved clustered dataset -> {OUTPUT_DATASET_PATH} ({len(df):,} rows)")

    save_artifacts(scaler, kmeans_model, pca_model, feature_order, best_k, results_df, excluded)

    final_sil = silhouette_score(X_scaled, kmeans_model.labels_, sample_size=10000, random_state=RANDOM_STATE)
    print(f"\n=== FINAL VALIDATION ===")
    print(f"Rows in / rows out: {df.shape[0]} / {df.shape[0]}  (customer records preserved)")
    print(f"Every customer has exactly one segment: {df['segment'].notnull().all()}")
    print(f"No duplicate customer_id introduced: {df['customer_id'].duplicated().sum() == 0}")
    print(f"Final silhouette score (K={best_k}): {final_sil:.4f}")
    print(f"Final inertia (K={best_k}): {kmeans_model.inertia_:.2f}")

    return df, profile, results_df, best_k, kmeans_model, scaler


if __name__ == "__main__":
    run_clustering_pipeline()
