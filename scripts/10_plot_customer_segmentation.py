from pathlib import Path
import math

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter, StrMethodFormatter

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports' / 'tables'
FIGURES = ROOT / 'assets' / 'figures'
CURRENCY_KEY = 100
TEAL = '#148587'
NAVY = '#19364D'
RED = '#B6545B'
GOLD = '#D39D48'
SEGMENTS = ['Champions', 'Loyal Customers', 'Recent One-time Buyers', 'High Value',
            'At Risk', 'Inactive', 'Regular Customers', 'Insufficient group size']


def read(name):
    return pd.read_csv(REPORTS / (name + '.csv'))


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURES / (name + '.png'), dpi=160, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('Saved:', name + '.png')


def main():
    summary = read('10_summary')
    validation = read('10_validation')
    if len(summary) != 1 or summary.iloc[0].validation_status != 'PASS' or not validation.status.eq('PASS').all() or len(validation) != int(summary.iloc[0].validation_checks):
        raise ValueError('Run Stage 10 successfully before plotting.')
    rfm = read('10_customer_rfm')
    segments = read('10_segment_summary')
    behavior = read('10_buyer_behavior')
    demographic = read('10_demographic_profile')
    rfm = rfm[rfm.currency_key == CURRENCY_KEY]
    segments = segments[segments.currency_key == CURRENCY_KEY]
    if set(rfm.sales_channel) != {'Internet', 'Reseller'}:
        raise ValueError('Select a recorded currency key available in both channels.')
    code = rfm.currency_code.iloc[0]
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 11, 'axes.titlesize': 14, 'axes.titleweight': 'bold',
                         'text.color': NAVY, 'axes.labelcolor': NAVY, 'xtick.color': NAVY, 'ytick.color': NAVY,
                         'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
                         'grid.alpha': .20, 'axes.axisbelow': True})

    fig, axes = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
    for ax, channel, color in zip(axes, ['Internet', 'Reseller'], [TEAL, NAVY]):
        data = segments[segments.sales_channel == channel].set_index('segment').reindex(SEGMENTS)
        ax.barh(SEGMENTS, data.buyer_share_pct.fillna(0), color=color)
        ax.set_title(channel, loc='left')
        ax.set_xlabel('Share of observed buyers')
        ax.xaxis.set_major_formatter(PercentFormatter(100))
        ax.set_xlim(0, 100)
    axes[0].invert_yaxis()
    fig.suptitle(f'Buyer segments | {code} key', fontsize=18, fontweight='bold')
    save(fig, '10_rfm_segments')

    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    for ax, channel in zip(axes, ['Internet', 'Reseller']):
        data = rfm[rfm.sales_channel == channel].dropna(subset=['r_score', 'f_score'])
        matrix = pd.crosstab(data.r_score, data.f_score).reindex(index=range(5, 0, -1), columns=range(1, 6), fill_value=0)
        values = matrix.to_numpy()
        ax.imshow(values, cmap='Blues', aspect='auto')
        ax.set_xticks(range(5), range(1, 6))
        ax.set_yticks(range(5), range(5, 0, -1))
        ax.set_xlabel('Frequency score')
        ax.set_title(channel, loc='left')
        ax.grid(False)
        for i in range(5):
            for j in range(5):
                ax.text(j, i, f'{values[i,j]:,}', ha='center', va='center', color='white' if values[i,j] > values.max()*.55 else NAVY, fontsize=9)
    axes[0].set_ylabel('Recency score')
    fig.suptitle(f'Recency and frequency score distribution | {code} key', fontsize=17, fontweight='bold')
    save(fig, '10_rfm_score_matrix')

    fig, ax = plt.subplots(figsize=(11, 5.5))
    for channel, color in [('Internet', TEAL), ('Reseller', NAVY)]:
        values = rfm.loc[rfm.sales_channel == channel, 'net_sales'].sort_values(ascending=False).to_numpy()
        if values.sum() > 0:
            x = np.arange(len(values)+1) / len(values) * 100
            y = np.r_[0, np.cumsum(values) / values.sum() * 100]
            ax.plot(x, y, color=color, linewidth=2.3, label=channel)
    ax.axhline(80, color=GOLD, linestyle='--', label='80% sales share')
    ax.set(xlabel='Cumulative share of observed buyers (%)', ylabel='Cumulative recorded net sales (%)', xlim=(0, 100), ylim=(0, 103))
    ax.set_title(f'Buyer sales concentration | {code} key', loc='left')
    ax.legend()
    save(fig, '10_customer_concentration')

    fig, axes = plt.subplots(1, 2, figsize=(13, 6), sharey=True)
    for ax, channel in zip(axes, ['Internet', 'Reseller']):
        data = segments[segments.sales_channel == channel].set_index('segment').reindex(SEGMENTS)
        values = data.gross_profit.fillna(0)
        ax.barh(SEGMENTS, values, color=np.where(values < 0, RED, TEAL))
        ax.axvline(0, color=NAVY, linewidth=.8)
        ax.xaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
        ax.set_title(channel, loc='left')
        ax.set_xlabel('Recorded gross profit')
    axes[0].invert_yaxis()
    fig.suptitle(f'Gross profit by buyer segment | {code} key', fontsize=17, fontweight='bold')
    save(fig, '10_segment_profitability')

    fig, ax = plt.subplots(figsize=(10, 5))
    data = behavior.copy()
    data['frequency_band'] = pd.cut(data.order_count, bins=[0, 1, 2, 5, 10, np.inf], labels=['1', '2', '3–5', '6–10', '11+'])
    table = pd.crosstab(data.frequency_band, data.sales_channel, normalize='columns').reindex(index=['1','2','3–5','6–10','11+'], columns=['Internet','Reseller'], fill_value=0) * 100
    table.plot.bar(ax=ax, color=[TEAL, NAVY], rot=0)
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set(xlabel='Distinct orders per buyer (all recorded currencies)', ylabel='Share of observed channel buyers')
    ax.set_title('Buyer order frequency distribution', loc='left')
    ax.legend(title=None)
    save(fig, '10_buyer_frequency')

    fig, ax = plt.subplots(figsize=(11, 6))
    age = demographic[(demographic.sales_channel == 'Internet') & (demographic.currency_key == CURRENCY_KEY) & (demographic.attribute == 'age_band')]
    table = age.pivot(index='segment', columns='value', values='share_within_segment_pct').reindex(SEGMENTS).dropna(how='all').fillna(0)
    age_order = ['Under 25','25–34','35–44','45–54','55–64','65+','Unknown']
    table = table.reindex(columns=[a for a in age_order if a in table], fill_value=0)
    if not table.empty:
        table.plot.barh(stacked=True, ax=ax, colormap='viridis', width=.75)
        ax.legend(title='Age band', loc='upper center', bbox_to_anchor=(.5, -.16), ncol=4, fontsize=9)
    ax.set(xlabel='Share within segment', ylabel='', xlim=(0, 100))
    ax.xaxis.set_major_formatter(PercentFormatter(100))
    ax.set_title(f'Internet buyer age profile | {code} key', loc='left')
    ax.invert_yaxis()
    save(fig, '10_customer_age_profile')


if __name__ == '__main__':
    main()
