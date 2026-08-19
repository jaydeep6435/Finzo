"""Deterministic SMS/Email selection from historical campaign performance."""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd
import yaml


class ChannelEngine:
    """Select exactly one supported channel after a product recommendation is finalized."""

    def __init__(self, base_dir: str | Path = r'D:\Cognizant-NPN\ML-Model', performance: pd.DataFrame | None = None, config: dict | None = None):
        self.base_dir = Path(base_dir)
        if config is None:
            with open(self.base_dir / 'ML/config/channel_engine.yaml', encoding='utf-8') as handle:
                config = yaml.safe_load(handle)
        self.config = config
        self.allowed_channels = tuple(config['allowed_channels'])
        if set(self.allowed_channels) != {'SMS', 'Email'}:
            raise ValueError('Channel Engine supports exactly SMS and Email')
        if config['default_channel'] not in self.allowed_channels:
            raise ValueError('default_channel must be SMS or Email')
        if performance is None:
            performance = pd.read_csv(self.base_dir / 'ML/data/output/channel_performance.csv')
        self.performance = self._validate_performance(performance.copy())

    @staticmethod
    def _validate_performance(performance: pd.DataFrame) -> pd.DataFrame:
        required = {'product_id', 'customer_segment', 'channel', 'campaign_count', 'conversion_count', 'conversion_rate'}
        missing = required - set(performance.columns)
        if missing:
            raise ValueError(f'Channel performance lookup is missing columns: {sorted(missing)}')
        if not set(performance['channel']).issubset({'SMS', 'Email'}):
            raise ValueError('Channel performance lookup has unsupported channel values')
        if (performance['campaign_count'] <= 0).any() or (performance['conversion_count'] > performance['campaign_count']).any():
            raise ValueError('Invalid channel performance counts')
        return performance

    def _aggregate(self, product_id: str | None = None, customer_segment: int | None = None) -> pd.DataFrame:
        data = self.performance
        if product_id is not None:
            data = data[data['product_id'] == product_id]
        if customer_segment is not None:
            data = data[data['customer_segment'] == int(customer_segment)]
        aggregate = data.groupby('channel', as_index=False).agg(
            campaign_count=('campaign_count', 'sum'), conversion_count=('conversion_count', 'sum')
        )
        aggregate = aggregate.set_index('channel').reindex(self.allowed_channels, fill_value=0).reset_index()
        aggregate['conversion_rate'] = aggregate.apply(
            lambda row: row['conversion_count'] / row['campaign_count'] if row['campaign_count'] else 0.0,
            axis=1,
        )
        return aggregate

    def _sufficient(self, aggregate: pd.DataFrame, level: str) -> bool:
        minimum = self.config['minimum_campaigns'][level]
        return bool((aggregate['campaign_count'] >= minimum).all())

    def _select_from_aggregate(self, aggregate: pd.DataFrame) -> tuple[str, bool]:
        sms = aggregate.loc[aggregate['channel'] == 'SMS'].iloc[0]
        email = aggregate.loc[aggregate['channel'] == 'Email'].iloc[0]
        if not math.isclose(float(sms['conversion_rate']), float(email['conversion_rate']), rel_tol=0.0, abs_tol=1e-12):
            return ('SMS' if sms['conversion_rate'] > email['conversion_rate'] else 'Email'), False
        if sms['conversion_count'] != email['conversion_count']:
            return ('SMS' if sms['conversion_count'] > email['conversion_count'] else 'Email'), True
        return self.config['default_channel'], True

    def select_channel(self, customer_id: str, customer_segment: int, recommended_product: str) -> dict:
        """Return the deterministic channel decision for a finalized recommendation."""
        hierarchy = (
            ('product_segment', self._aggregate(recommended_product, customer_segment)),
            ('product', self._aggregate(recommended_product)),
            ('overall', self._aggregate()),
        )
        for level, aggregate in hierarchy:
            if self._sufficient(aggregate, level):
                selected, tie_case = self._select_from_aggregate(aggregate)
                rates = aggregate.set_index('channel')['conversion_rate']
                return {
                    'customer_id': customer_id,
                    'product_id': recommended_product,
                    'recommended_channel': selected,
                    'selection_level': level,
                    'sms_conversion_rate': float(rates['SMS']),
                    'email_conversion_rate': float(rates['Email']),
                    'data_sufficient': True,
                    'tie_case': tie_case,
                }
        aggregate = hierarchy[-1][1]
        rates = aggregate.set_index('channel')['conversion_rate']
        return {
            'customer_id': customer_id,
            'product_id': recommended_product,
            'recommended_channel': self.config['default_channel'],
            'selection_level': 'default',
            'sms_conversion_rate': float(rates['SMS']),
            'email_conversion_rate': float(rates['Email']),
            'data_sufficient': False,
            'tie_case': False,
        }

    def enrich_recommendations(self, recommendations: pd.DataFrame) -> pd.DataFrame:
        """Add channel fields without changing product-recommendation fields or ordering."""
        required = {'customer_id', 'cluster_id', 'product_id'}
        missing = required - set(recommendations.columns)
        if missing:
            raise ValueError(f'Recommendation output is missing columns: {sorted(missing)}')
        channel_output_columns = [
            'recommended_channel', 'channel_selection_level', 'channel_data_sufficient',
            'sms_conversion_rate', 'email_conversion_rate'
        ]
        recommendations = recommendations.drop(columns=channel_output_columns, errors='ignore')
        decision_cache = {}
        decisions = []
        for row in recommendations.itertuples(index=False):
            key = (row.product_id, int(row.cluster_id))
            if key not in decision_cache:
                decision_cache[key] = self.select_channel('cached', key[1], key[0])
            decision = decision_cache[key].copy()
            decision['customer_id'] = row.customer_id
            decision['product_id'] = row.product_id
            decisions.append(decision)
        decision_df = pd.DataFrame(decisions).rename(columns={
            'selection_level': 'channel_selection_level',
            'data_sufficient': 'channel_data_sufficient',
        })
        return pd.concat([recommendations.reset_index(drop=True), decision_df[channel_output_columns]], axis=1)

    def validate_engine_channel(self, channel: str) -> str:
        """Reject anything except the deterministic engine's two supported channels."""
        if channel not in self.allowed_channels:
            raise ValueError(f'Unsupported channel: {channel}')
        return channel

    def build_genai_context(self, channel: str) -> str:
        """Provide a strict channel instruction for a future GenAI component."""
        selected = self.validate_engine_channel(channel)
        other = 'Email' if selected == 'SMS' else 'SMS'
        return (
            f'Recommended Channel: {selected}\n'
            f'Generate a {selected} marketing campaign only.\n'
            'Do not change the channel.\n'
            f'Do not suggest {other}, WhatsApp, Call, App Push, or any other channel.'
        )
