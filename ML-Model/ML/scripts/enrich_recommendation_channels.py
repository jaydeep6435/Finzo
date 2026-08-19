"""Attach deterministic Channel Engine decisions to finalized Step 9A outputs.

This script is intentionally downstream-only: it reads the existing final product
recommendations and never loads, scores, trains, or changes a propensity model.
"""

import json
import os
import sys

import pandas as pd

base_dir = r'D:\Cognizant-NPN\ML-Model'
sys.path.append(base_dir)

from ML.channel.channel_engine import ChannelEngine
from ML.scripts.generate_recommendations import (
    enrich_json_recommendations,
    generate_channel_engine_report,
    validate_product_recommendation_regression,
)


def build_structured_recommendation_json(enriched_recommendations, segment_mapping):
    """Create a valid all-customer JSON output from final recommendations and K-Means IDs."""
    required = {'customer_id', 'segment'}
    if required - set(segment_mapping.columns) or segment_mapping['customer_id'].duplicated().any():
        raise ValueError('customer_segment_mapping.json must contain unique customer_id and segment values')
    payload = {
        str(row.customer_id): {'customer_id': str(row.customer_id), 'segment': int(row.segment), 'recommendations': []}
        for row in segment_mapping[['customer_id', 'segment']].itertuples(index=False)
    }
    for row in enriched_recommendations.sort_values(['customer_id', 'recommendation_rank']).itertuples(index=False):
        customer = payload.get(str(row.customer_id))
        if customer is None:
            raise RuntimeError(f'Missing K-Means segment for recommendation customer {row.customer_id}')
        customer['recommendations'].append({
            'rank': int(row.recommendation_rank), 'product_id': row.product_id,
            'product_name': row.product_name, 'propensity': float(row.calibrated_probability),
            'threshold': float(row.threshold), 'model': row.model_used,
            'recommended_channel': row.recommended_channel,
            'channel_selection_level': row.channel_selection_level,
            'channel_data_sufficient': bool(row.channel_data_sufficient),
            'sms_conversion_rate': round(float(row.sms_conversion_rate), 6),
            'email_conversion_rate': round(float(row.email_conversion_rate), 6),
        })
    return payload


def enrich_existing_recommendation_outputs():
    csv_path = os.path.join(base_dir, 'ML/data/output/customer_recommendations.csv')
    json_path = os.path.join(base_dir, 'ML/data/output/customer_recommendations.json')
    mapping_path = os.path.join(base_dir, 'ML/data/output/customer_segment_mapping.json')
    baseline = pd.read_csv(csv_path)
    baseline_product_fields = baseline.copy()
    channel_engine = ChannelEngine(base_dir=base_dir)
    enriched = channel_engine.enrich_recommendations(baseline)
    regression = validate_product_recommendation_regression(baseline_product_fields, enriched)
    if not all(regression.values()):
        raise RuntimeError(f'Product-recommendation regression check failed: {regression}')
    if not enriched['recommended_channel'].isin(channel_engine.allowed_channels).all():
        raise RuntimeError('Channel Engine emitted an unsupported channel')
    if enriched['recommended_channel'].isna().any():
        raise RuntimeError('Channel Engine emitted a missing channel')

    with open(mapping_path, encoding='utf-8-sig') as handle:
        segment_mapping = pd.DataFrame(json.load(handle))
    json_payload = build_structured_recommendation_json(enriched, segment_mapping)

    enriched.to_csv(csv_path, index=False)
    with open(json_path, 'w', encoding='utf-8') as handle:
        json.dump(json_payload, handle, indent=2)
    channel_validation = generate_channel_engine_report(enriched, regression, channel_engine)
    print(json.dumps({'product_recommendation_regression': regression,
                      'channel_validation': channel_validation}, indent=2))
    return regression, channel_validation


if __name__ == '__main__':
    enrich_existing_recommendation_outputs()
