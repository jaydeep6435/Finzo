"""Batch scoring, independent validation, and reporting for Step 9A."""

import json
import os
import sys

import numpy as np
import pandas as pd

base_dir = r"d:\Cognizant-NPN\ML-Model"
sys.path.append(base_dir)

from ML.recommendation.recommendation_engine import BankingRecommendationEngine
from ML.channel.channel_engine import ChannelEngine


PRODUCT_RECOMMENDATION_COLUMNS = [
    'customer_id', 'recommendation_rank', 'product_id', 'product_name',
    'calibrated_probability', 'threshold', 'model_used', 'cluster_id',
    'eligibility_status', 'already_owned', 'recommendation_reason'
]


def validate_product_recommendation_regression(baseline, regenerated):
    """Assert channel integration has not changed a final product recommendation."""
    missing = set(PRODUCT_RECOMMENDATION_COLUMNS) - set(baseline.columns) - set(regenerated.columns)
    if missing:
        raise ValueError(f'Missing product-recommendation columns for regression check: {sorted(missing)}')
    def ordered(frame):
        return frame[PRODUCT_RECOMMENDATION_COLUMNS].sort_values(
            ['customer_id', 'recommendation_rank', 'product_id']
        ).reset_index(drop=True)
    old, new = ordered(baseline), ordered(regenerated)
    try:
        pd.testing.assert_frame_equal(old, new, check_dtype=False, check_exact=True)
    except AssertionError as exc:
        raise RuntimeError(f'Step 9A product recommendation regression detected: {exc}') from exc
    return {
        'customer_count_unchanged': old['customer_id'].nunique() == new['customer_id'].nunique(),
        'recommendation_count_unchanged': len(old) == len(new),
        'product_distribution_unchanged': old['product_id'].value_counts().sort_index().equals(new['product_id'].value_counts().sort_index()),
        'propensities_unchanged': old['calibrated_probability'].equals(new['calibrated_probability']),
        'ranks_unchanged': old['recommendation_rank'].equals(new['recommendation_rank']),
        'thresholds_unchanged': old['threshold'].equals(new['threshold']),
        'eligibility_unchanged': old['eligibility_status'].equals(new['eligibility_status']),
        'ownership_unchanged': old['already_owned'].equals(new['already_owned']),
    }


def enrich_json_recommendations(json_recommendations, enriched_recommendations):
    """Attach Channel Engine decisions to each JSON recommendation without changing products."""
    channel_columns = ['customer_id', 'product_id', 'recommended_channel', 'channel_selection_level',
                       'channel_data_sufficient', 'sms_conversion_rate', 'email_conversion_rate']
    decisions = {(str(row.customer_id), row.product_id): row
                 for row in enriched_recommendations[channel_columns].itertuples(index=False)}
    for customer_id, payload in json_recommendations.items():
        for recommendation in payload['recommendations']:
            decision = decisions.get((str(customer_id), recommendation['product_id']))
            if decision is None:
                raise RuntimeError(f'Missing Channel Engine decision for {(customer_id, recommendation["product_id"])}')
            recommendation.update({
                'recommended_channel': decision.recommended_channel,
                'channel_selection_level': decision.channel_selection_level,
                'channel_data_sufficient': bool(decision.channel_data_sufficient),
                'sms_conversion_rate': round(float(decision.sms_conversion_rate), 6),
                'email_conversion_rate': round(float(decision.email_conversion_rate), 6),
            })
    return json_recommendations


def generate_channel_engine_report(enriched_recommendations, regression, channel_engine):
    """Write an independent validation report for the downstream Channel Engine."""
    report_path = os.path.join(base_dir, 'ML/reports/validation/channel_engine_report.md')
    channel_counts = enriched_recommendations['recommended_channel'].value_counts().to_dict()
    selection_counts = enriched_recommendations['channel_selection_level'].value_counts().to_dict()
    invalid_channels = int((~enriched_recommendations['recommended_channel'].isin(channel_engine.allowed_channels)).sum())
    missing_channels = int(enriched_recommendations['recommended_channel'].isna().sum())
    tie_cases, deterministic = 0, True
    for product_id, segment in enriched_recommendations[['product_id', 'cluster_id']].drop_duplicates().itertuples(index=False):
        first = channel_engine.select_channel('validation', int(segment), product_id)
        second = channel_engine.select_channel('validation', int(segment), product_id)
        tie_cases += int(first['tie_case'])
        deterministic = deterministic and first == second
    status = 'PASS' if all([invalid_channels == 0, missing_channels == 0, deterministic,
                            all(regression.values()), int(enriched_recommendations['channel_data_sufficient'].isna().sum()) == 0]) else 'FAIL'
    lines = [
        '# Channel Engine Validation Report', '',
        '**Cogni NPN Project — downstream deterministic Channel Engine**', '',
        '## CHANNEL ENGINE VALIDATION', '',
        '- **Allowed channels**: SMS, Email',
        f'- **Invalid channels returned**: {invalid_channels}',
        f'- **Missing channel for a valid recommendation**: {missing_channels}',
        f'- **App Push selections**: {int((enriched_recommendations["recommended_channel"] == "App Push").sum())}',
        f'- **Call selections**: {int((enriched_recommendations["recommended_channel"] == "Call").sum())}',
        f'- **WhatsApp selections**: {int((enriched_recommendations["recommended_channel"] == "WhatsApp").sum())}',
        f'- **Customers/recommendations processed**: {enriched_recommendations["customer_id"].nunique():,} / {len(enriched_recommendations):,}',
        f'- **SMS selections**: {channel_counts.get("SMS", 0):,}',
        f'- **Email selections**: {channel_counts.get("Email", 0):,}',
        f'- **Product+Segment selections**: {selection_counts.get("product_segment", 0):,}',
        f'- **Product fallback selections**: {selection_counts.get("product", 0):,}',
        f'- **Overall fallback selections**: {selection_counts.get("overall", 0):,}',
        f'- **Default/insufficient-data selections**: {selection_counts.get("default", 0):,}',
        f'- **Tie cases (unique product/segment decisions)**: {tie_cases:,}',
        f'- **Deterministic selection**: {"YES" if deterministic else "NO"}',
        '- **GenAI channel override possible**: NO — no GenAI component exists in this repository; future callers must use the Channel Engine result and its SMS/Email validator.', '',
        '## Regression validation against Step 9A product recommendations',
    ]
    for name, passed in regression.items():
        lines.append(f'- **{name.replace("_", " ").capitalize()}**: {"PASS" if passed else "FAIL"}')
    lines += ['', f'## Overall status: {status}', '']
    with open(report_path, 'w', encoding='utf-8') as handle:
        handle.write('\n'.join(lines))
    return {'sms_selections': int(channel_counts.get('SMS', 0)), 'email_selections': int(channel_counts.get('Email', 0)),
            'product_segment_selections': int(selection_counts.get('product_segment', 0)),
            'product_fallback_selections': int(selection_counts.get('product', 0)),
            'overall_fallback_selections': int(selection_counts.get('overall', 0)),
            'insufficient_data_cases': int(selection_counts.get('default', 0)), 'tie_cases': tie_cases, 'status': status}


def compare_with_old_output(df_old, df_new, df_candidate_audit, trainable_products):
    """Classify old recommendations excluded by the corrected Step 9A rules."""
    product_ids = list(trainable_products)
    old_distribution = (df_old['product_id'].value_counts().reindex(product_ids, fill_value=0).to_dict()
                        if not df_old.empty else {pid: 0 for pid in product_ids})
    new_distribution = df_new['product_id'].value_counts().reindex(product_ids, fill_value=0).to_dict()
    base = {
        'old_rows': len(df_old), 'new_rows': len(df_new),
        'old_customers': df_old['customer_id'].nunique() if not df_old.empty else 0,
        'new_customers': df_new['customer_id'].nunique(),
        'old_distribution': old_distribution, 'new_distribution': new_distribution,
    }
    if df_old.empty:
        return base | {'removed_total': 0, 'removed_eligibility': 0, 'removed_ownership': 0,
                       'removed_other': 0, 'removed_p008_raw_eligibility': 0}

    new_keys = pd.MultiIndex.from_frame(df_new[['customer_id', 'product_id']])
    old_keys = pd.MultiIndex.from_frame(df_old[['customer_id', 'product_id']])
    removed = df_old.loc[~old_keys.isin(new_keys), ['customer_id', 'product_id']].merge(
        df_candidate_audit, on=['customer_id', 'product_id'], how='left', validate='one_to_one'
    )
    eligibility_removed = ~removed['eligible']
    ownership_removed = (~eligibility_removed) & removed['already_owned'] & removed['ownership_enforceable']
    other_removed = ~(eligibility_removed | ownership_removed)
    return base | {
        'removed_total': len(removed),
        'removed_eligibility': int(eligibility_removed.sum()),
        'removed_ownership': int(ownership_removed.sum()),
        'removed_other': int(other_removed.sum()),
        'removed_p008_raw_eligibility': int(((removed['product_id'] == 'P008') & eligibility_removed).sum()),
    }


def validate_recommendations(df_recs, df_candidate_audit, engine):
    """Validate output independently from the filtering path using all 500,000 candidates."""
    rec_audit = df_recs.merge(
        df_candidate_audit, on=['customer_id', 'product_id'], how='left', validate='one_to_one'
    )
    invalid_probabilities = (~np.isfinite(rec_audit['calibrated_probability'])) | \
        (rec_audit['calibrated_probability'] < 0) | (rec_audit['calibrated_probability'] > 1)
    rec_products = set(df_recs['product_id']) if not df_recs.empty else set()
    duplicate_ranks = int(df_recs.duplicated(['customer_id', 'recommendation_rank']).sum())
    max_recs = int(df_recs.groupby('customer_id').size().max()) if not df_recs.empty else 0
    return {
        'candidate_evaluations': len(df_candidate_audit),
        'below_threshold_recommendations': int((rec_audit['calibrated_probability'] < rec_audit['threshold_x']).sum()),
        'eligibility_violations': int((~rec_audit['eligible']).sum()),
        'already_owned_recommendations': int((rec_audit['already_owned_y'] & rec_audit['ownership_enforceable']).sum()),
        'unsupported_products': len(rec_products - set(engine.trainable_products)),
        'p011_p016_recommendations': int(df_recs['product_id'].isin({'P011', 'P012', 'P013', 'P014', 'P015', 'P016'}).sum()),
        'duplicate_ranks': duplicate_ranks,
        'maximum_recommendations_per_customer': max_recs,
        'invalid_probabilities': int(invalid_probabilities.sum()),
        'missing_product_catalog_mappings': int((~df_candidate_audit['catalog_mapped']).sum()),
        'p008_p009_savings_ownership_violations': int(
            ((rec_audit['product_id'].isin(['P008', 'P009'])) & rec_audit['already_owned_y']).sum()
        ),
        'p010_ownership_documented': bool(
            engine.ownership_config['P010'].get('ownership_enforceable') is False
            and engine.ownership_config['P010'].get('limitation')
        ),
    }


def generate_recommendation_report(summary, catalog_map, comparison, validation):
    report_path = os.path.join(base_dir, 'ML/reports/model_report/recommendation_engine_report.md')
    total_recs = sum(summary['product_recommendation_distribution'].values())
    old_avg = round(comparison['old_rows'] / 50000, 2)
    lines = [
        '# Banking Product Recommendation Engine Report (Corrected)', '',
        '**Cogni NPN Project — Step 9A Execution**', '',
        '## 1. Executive Summary',
        '- **Eligibility Source**: Raw business-unit fields from `customer_eligibility_profile.csv`, validated 1:1 against 50,000 customers.',
        '- **Feature Separation**: Standardized features are used only for propensity scoring; raw values are used for eligibility and ownership.',
        '- **Catalog Compliance**: All five catalog rules (`min_age`, `max_age`, `min_income`, `min_credit_score`, `min_balance`) are evaluated in raw units.',
        '- **P008/P009 Limitation**: The source only provides `has_savings_account`, not variant-level savings ownership. Per approved MVP rule, any savings-account owner is excluded.',
        '- **P010 Limitation**: No vehicle/auto-loan ownership field is supplied. P010 ownership is unavailable/not enforceable and is not inferred.', '',
        '## 2. Customer Population & Recommendation Statistics',
        f"- **Total Customers Scored**: {summary['total_customers_scored']:,}",
        f"- **Customers with ≥1 Recommendation**: {summary['customers_with_recommendations']:,}",
        f"- **Customers with 0 Recommendations**: {summary['customers_without_recommendations']:,}",
        f"- **Average Recommendations per Customer**: `{summary['avg_recommendations_per_customer']}`", '',
        '## 3. Product Recommendation Distribution',
        '| Product ID | Product Name | Total Times Recommended |', '| :--- | :--- | ---: |',
    ]
    for pid, count in summary['product_recommendation_distribution'].items():
        lines.append(f"| `{pid}` | {catalog_map[pid]['product_name']} | {count:,} |")
    lines += [
        '', '## 4. Step 9 vs Step 9A Comparison',
        '| Metric | Old Step 9 | Corrected Step 9A | Change |', '| :--- | ---: | ---: | ---: |',
        f"| Customers with ≥1 Rec | {comparison['old_customers']:,} | {comparison['new_customers']:,} | {comparison['new_customers'] - comparison['old_customers']:+,} |",
        f"| Total Recommendation Rows | {comparison['old_rows']:,} | {comparison['new_rows']:,} | {comparison['new_rows'] - comparison['old_rows']:+,} |",
        f"| Avg Recs / Customer | {old_avg} | {summary['avg_recommendations_per_customer']} | {summary['avg_recommendations_per_customer'] - old_avg:+.2f} |",
        '', '### Removed Old Recommendations',
        f"- **Raw catalog eligibility**: {comparison['removed_eligibility']:,} (P008 raw-eligibility failures: {comparison['removed_p008_raw_eligibility']:,})",
        f"- **Raw ownership**: {comparison['removed_ownership']:,}",
        f"- **Other reasons**: {comparison['removed_other']:,}", '',
        '## 5. Independent Validation',
        f"- **Full Candidate Evaluations**: `{validation['candidate_evaluations']:,}`",
        f"- **Below-threshold Recommendations**: `{validation['below_threshold_recommendations']}`",
        f"- **Eligibility Violations**: `{validation['eligibility_violations']}`",
        f"- **Already-owned Recommendations**: `{validation['already_owned_recommendations']}`",
        f"- **Unsupported Products**: `{validation['unsupported_products']}`",
        f"- **P011–P016 Recommendations**: `{validation['p011_p016_recommendations']}`",
        f"- **Duplicate Ranks**: `{validation['duplicate_ranks']}`",
        f"- **Invalid Probabilities**: `{validation['invalid_probabilities']}`",
        f"- **Missing Product Catalog Mappings**: `{validation['missing_product_catalog_mappings']}`",
        f"- **Maximum Recommendations per Customer**: `{validation['maximum_recommendations_per_customer']}`",
        f"- **P008/P009 Savings Ownership Violations**: `{validation['p008_p009_savings_ownership_violations']}`",
        f"- **P010 Ownership Limitation Documented**: `{validation['p010_ownership_documented']}`",
        '- **GenAI Marketing Text Generated**: **NO**', '',
    ]
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"Saved recommendation engine report to {report_path}")


def generate_all_recommendations():
    print('=== STEP 9A RECOMMENDATION GENERATION WITH DOWNSTREAM CHANNEL ENGINE ===')
    df_cust_full = pd.read_csv(os.path.join(base_dir, 'ML/data/input/customer_kmeans_full.csv'))
    df_cust_km = pd.read_csv(os.path.join(base_dir, 'ML/data/input/customer_kmeans_output.csv'))
    df_profile = pd.read_csv(os.path.join(base_dir, 'ML/data/intermediate/customer_eligibility_profile.csv'))
    csv_output_path = os.path.join(base_dir, 'ML/data/output/customer_recommendations.csv')
    df_old_recs = pd.read_csv(csv_output_path) if os.path.exists(csv_output_path) else pd.DataFrame()

    engine = BankingRecommendationEngine(base_dir=base_dir)
    df_cust, df_feat = engine.prepare_customer_features(df_cust_full, df_cust_km, df_profile)
    scores = engine.score_all_customers(df_feat)
    df_recs, json_recs, summary, df_candidate_audit = engine.generate_recommendations(df_cust, scores)
    validation = validate_recommendations(df_recs, df_candidate_audit, engine)
    regression = validate_product_recommendation_regression(df_old_recs, df_recs)
    channel_engine = ChannelEngine(base_dir=base_dir)
    df_recs = channel_engine.enrich_recommendations(df_recs)
    json_recs = enrich_json_recommendations(json_recs, df_recs)
    channel_validation = generate_channel_engine_report(df_recs, regression, channel_engine)

    df_recs.to_csv(csv_output_path, index=False)
    json_output_path = os.path.join(base_dir, 'ML/data/output/customer_recommendations.json')
    with open(json_output_path, 'w', encoding='utf-8') as f:
        json.dump(json_recs, f, indent=2)
    # Preserve the existing Step 9A product report; channel validation has its own report.
    print(json.dumps({'summary': summary, 'validation': validation,
                      'product_recommendation_regression': regression,
                      'channel_validation': channel_validation}, indent=2))
    return summary, validation, regression, channel_validation


if __name__ == '__main__':
    generate_all_recommendations()
