"""Build the SMS/Email historical-performance lookup used by the Channel Engine."""

from pathlib import Path

import pandas as pd


ALLOWED_CHANNELS = ('SMS', 'Email')
REQUIRED_CAMPAIGN_COLUMNS = {
    'customer_id', 'product_id', 'converted', 'channel_SMS', 'channel_Email'
}
REQUIRED_KMEANS_COLUMNS = {'customer_id', 'segment'}


def load_allowed_channel_history(campaign_path: Path, kmeans_path: Path) -> pd.DataFrame:
    """Load valid SMS/Email campaign history and attach the existing K-Means segment."""
    campaign = pd.read_csv(campaign_path)
    kmeans = pd.read_csv(kmeans_path, usecols=list(REQUIRED_KMEANS_COLUMNS))

    missing_campaign = REQUIRED_CAMPAIGN_COLUMNS - set(campaign.columns)
    missing_kmeans = REQUIRED_KMEANS_COLUMNS - set(kmeans.columns)
    if missing_campaign or missing_kmeans:
        raise ValueError(
            f"Missing campaign columns: {sorted(missing_campaign)}; "
            f"missing K-Means columns: {sorted(missing_kmeans)}"
        )
    if campaign['converted'].isna().any() or not set(campaign['converted'].unique()).issubset({0, 1}):
        raise ValueError('converted must be a complete binary 0/1 field')
    if kmeans['customer_id'].duplicated().any():
        raise ValueError('K-Means customer_id values must be unique')

    channel_columns = [column for column in campaign.columns if column.startswith('channel_')]
    if not {'channel_SMS', 'channel_Email'}.issubset(channel_columns):
        raise ValueError('SMS and Email one-hot channel columns are required')
    channel_count = campaign[channel_columns].sum(axis=1)
    if not channel_count.eq(1).all():
        raise ValueError('Each campaign row must have exactly one active channel one-hot flag')
    if (campaign[['channel_SMS', 'channel_Email']].sum(axis=1) > 1).any():
        raise ValueError('A campaign cannot be both SMS and Email')

    selected = campaign.loc[
        (campaign['channel_SMS'] == 1) | (campaign['channel_Email'] == 1),
        ['customer_id', 'product_id', 'channel_SMS', 'channel_Email', 'converted']
    ].copy()
    selected['channel'] = selected['channel_SMS'].map({1: 'SMS'}).fillna('Email')
    selected = selected.merge(kmeans, on='customer_id', how='left', validate='many_to_one')
    if selected['segment'].isna().any():
        raise ValueError('SMS/Email history contains customers without a K-Means segment')
    selected = selected.rename(columns={'segment': 'customer_segment'})
    selected['customer_segment'] = selected['customer_segment'].astype(int)
    return selected[['customer_id', 'product_id', 'customer_segment', 'channel', 'converted']]


def build_channel_performance(base_dir: str | Path = r'D:\Cognizant-NPN\ML-Model') -> pd.DataFrame:
    """Aggregate SMS/Email campaign performance by product and K-Means segment."""
    base = Path(base_dir)
    history = load_allowed_channel_history(
        base / 'ML/data/input/campaign_history_training_ready.csv',
        base / 'ML/data/input/customer_kmeans_output.csv',
    )
    performance = (
        history.groupby(['product_id', 'customer_segment', 'channel'], as_index=False)
        .agg(campaign_count=('converted', 'size'), conversion_count=('converted', 'sum'))
    )
    performance['conversion_rate'] = performance['conversion_count'] / performance['campaign_count']
    performance = performance.sort_values(['product_id', 'customer_segment', 'channel']).reset_index(drop=True)
    output_path = base / 'ML/data/output/channel_performance.csv'
    performance.to_csv(output_path, index=False)
    return performance


if __name__ == '__main__':
    result = build_channel_performance()
    print(f'Created channel performance lookup with {len(result):,} rows')
