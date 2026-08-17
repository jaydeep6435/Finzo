"""Unit tests for the deterministic downstream Channel Engine."""

import unittest

import pandas as pd

from ML.channel.channel_engine import ChannelEngine


def config(product_segment=10, product=20, overall=30, default='Email'):
    return {
        'allowed_channels': ['SMS', 'Email'],
        'minimum_campaigns': {'product_segment': product_segment, 'product': product, 'overall': overall},
        'default_channel': default,
    }


def row(product, segment, channel, campaigns, conversions):
    return {
        'product_id': product, 'customer_segment': segment, 'channel': channel,
        'campaign_count': campaigns, 'conversion_count': conversions,
        'conversion_rate': conversions / campaigns,
    }


class ChannelEngineTests(unittest.TestCase):
    def engine(self, rows, **kwargs):
        return ChannelEngine(performance=pd.DataFrame(rows), config=config(**kwargs))

    def test_product_segment_sufficient_and_sms_wins(self):
        engine = self.engine([row('P001', 1, 'SMS', 20, 4), row('P001', 1, 'Email', 20, 2)])
        result = engine.select_channel('C1', 1, 'P001')
        self.assertEqual(result['selection_level'], 'product_segment')
        self.assertEqual(result['recommended_channel'], 'SMS')

    def test_sms_wins_when_its_conversion_rate_is_higher(self):
        engine = self.engine([row('P002', 2, 'SMS', 20, 5), row('P002', 2, 'Email', 20, 1)])
        self.assertEqual(engine.select_channel('C2', 2, 'P002')['recommended_channel'], 'SMS')

    def test_product_fallback_when_segment_is_insufficient(self):
        engine = self.engine([
            row('P001', 1, 'SMS', 10, 1), row('P001', 1, 'Email', 10, 2),
            row('P001', 2, 'SMS', 10, 1), row('P001', 2, 'Email', 10, 3),
        ], product_segment=15, product=20, overall=30)
        result = engine.select_channel('C1', 1, 'P001')
        self.assertEqual(result['selection_level'], 'product')
        self.assertEqual(result['recommended_channel'], 'Email')

    def test_overall_fallback_when_product_is_insufficient(self):
        engine = self.engine([
            row('P001', 1, 'SMS', 10, 2), row('P001', 1, 'Email', 10, 1),
            row('P002', 2, 'SMS', 10, 1), row('P002', 2, 'Email', 10, 4),
        ], product_segment=50, product=50, overall=20)
        result = engine.select_channel('C1', 1, 'P001')
        self.assertEqual(result['selection_level'], 'overall')
        self.assertEqual(result['recommended_channel'], 'Email')

    def test_email_wins(self):
        engine = self.engine([row('P001', 1, 'SMS', 20, 2), row('P001', 1, 'Email', 20, 5)])
        self.assertEqual(engine.select_channel('C1', 1, 'P001')['recommended_channel'], 'Email')

    def test_tie_uses_configured_default_after_conversion_count_tie(self):
        engine = self.engine([row('P001', 1, 'SMS', 20, 2), row('P001', 1, 'Email', 20, 2)])
        result = engine.select_channel('C1', 1, 'P001')
        self.assertTrue(result['tie_case'])
        self.assertEqual(result['recommended_channel'], 'Email')

    def test_unsupported_historical_channel_is_rejected(self):
        with self.assertRaises(ValueError):
            self.engine([row('P001', 1, 'WhatsApp', 20, 2), row('P001', 1, 'Email', 20, 2)])

    def test_enrichment_preserves_existing_step9a_fields(self):
        engine = self.engine([row('P001', 1, 'SMS', 20, 3), row('P001', 1, 'Email', 20, 1)])
        original = pd.DataFrame([{
            'customer_id': 'C1', 'recommendation_rank': 1, 'product_id': 'P001',
            'calibrated_probability': 0.2, 'threshold': 0.1, 'cluster_id': 1,
            'eligibility_status': 'ELIGIBLE', 'already_owned': False,
        }])
        enriched = engine.enrich_recommendations(original)
        self.assertTrue(original.equals(enriched[original.columns]))
        self.assertEqual(enriched.loc[0, 'recommended_channel'], 'SMS')
        self.assertEqual(engine.build_genai_context('SMS').splitlines()[0], 'Recommended Channel: SMS')
        with self.assertRaises(ValueError):
            engine.validate_engine_channel('WhatsApp')


if __name__ == '__main__':
    unittest.main()
