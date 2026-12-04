from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / 'reports' / 'tables'
FIGURE_DIR = ROOT / 'assets' / 'figures'
CURRENCY = 100  # USD currency key
TOP_N = 10
TEAL = '#158A87'
NAVY = '#19364D'
GOLD = '#D39D48'
RED = '#B9555B'


def read(name):
    return pd.read_csv(REPORT_DIR / (name + '.csv'))


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / (name + '.png'), dpi=160, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f'Saved: {name}.png')


def style(ax):
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='x', alpha=0.2)
    ax.set_axisbelow(True)


def main():
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    summary = read('08_summary')
    if not summary.validation_status.eq('PASS').all() or not read('08_validation').status.eq('PASS').all():
        raise RuntimeError('Stage 08 validation must pass before plotting.')
    plt.rcParams.update({'font.size': 11, 'axes.titlesize': 15, 'axes.titleweight': 'bold',
                         'text.color': NAVY, 'axes.labelcolor': NAVY, 'xtick.color': NAVY,
                         'ytick.color': NAVY, 'figure.facecolor': 'white'})
    categories = read('08_category_unit_growth')
    pivot = categories.pivot(index='category', columns='sales_channel', values='units_sold_change').fillna(0)
    pivot = pivot.loc[pivot.abs().sum(axis=1).sort_values().index]
    fig, ax = plt.subplots(figsize=(11, 5))
    pivot.plot.barh(ax=ax, color=[TEAL if col == 'Internet' else NAVY for col in pivot.columns])
    ax.set_title('Category contribution to unit growth | Jan–Oct 2012–2013', loc='left')
    ax.set_xlabel('Change in observed units'); ax.set_ylabel(''); style(ax)
    save(fig, '08_category_unit_growth')

    growth = read('08_product_unit_growth')
    top = growth[growth.sales_channel.eq('Internet')].nlargest(TOP_N, 'units_sold_change').sort_values('units_sold_change')
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.barh(top['sku'] + ' · ' + top['observed_product_names'].str.split(' | ', regex=False).str[0], top.units_sold_change, color=TEAL)
    ax.set_title('Internet products contributing most to unit growth', loc='left')
    ax.set_xlabel('Change in observed units | Jan–Oct 2012–2013'); style(ax)
    save(fig, '08_internet_product_growth')

    mix = read('08_product_mix_summary')
    mix = mix[mix.currency_key.eq(CURRENCY)].set_index('sales_channel')
    effects = ['mix_effect', 'within_sku_price_effect', 'entry_effect', 'exit_effect']
    fig, ax = plt.subplots(figsize=(11, 5))
    mix[effects].rename(columns=dict(zip(effects, ['Continuing mix', 'Within-SKU price', 'Entering SKUs', 'Exiting SKUs']))).T.plot.barh(ax=ax, color=[TEAL if c == 'Internet' else NAVY for c in mix.index])
    ax.axvline(0, color=NAVY, linewidth=0.8)
    ax.set_title('Average selling price change drivers | USD key', loc='left')
    ax.set_xlabel('Contribution to recorded amount per unit'); ax.set_ylabel(''); style(ax)
    save(fig, '08_asp_change_drivers')

    losses = read('08_reseller_loss_products')
    top = losses[losses.currency_key.eq(CURRENCY) & losses.scope.eq('jan_oct_2013')].nsmallest(TOP_N, 'gross_profit').sort_values('gross_profit', ascending=False)
    fig, ax = plt.subplots(figsize=(12, 6))
    if top.empty:
        ax.text(0.5, 0.5, 'No loss-making SKUs in this group', transform=ax.transAxes, ha='center')
    else:
        ax.barh(top['sku'] + ' · ' + top['observed_product_names'].str.split(' | ', regex=False).str[0], top.gross_profit, color=RED)
    ax.set_title('Reseller products with the largest gross losses | USD key', loc='left')
    ax.set_xlabel('Recorded gross profit | Jan–Oct 2013'); style(ax)
    save(fig, '08_reseller_loss_products')

    products = read('08_product_performance')
    part = products[products.currency_key.eq(CURRENCY) & products.scope.eq('common_period')]
    fig, ax = plt.subplots(figsize=(10, 5))
    for channel, group in part.groupby('sales_channel'):
        group = group.sort_values('net_sales', ascending=False)
        x = np.arange(1, len(group)+1) / len(group) * 100
        ax.plot(np.r_[0, x], np.r_[0, group.cumulative_sales_share_pct], label=channel, color=TEAL if channel == 'Internet' else NAVY, linewidth=2)
    ax.axhline(80, color=GOLD, linestyle='--', label='80% sales share')
    ax.set_title('Product sales concentration | common period, USD key', loc='left')
    ax.set_xlabel('Cumulative share of observed SKUs (%)'); ax.set_ylabel('Cumulative net sales (%)')
    ax.legend(); style(ax)
    save(fig, '08_product_pareto')


if __name__ == '__main__':
    main()
