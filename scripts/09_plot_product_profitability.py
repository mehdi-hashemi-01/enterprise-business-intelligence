from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter, FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / 'reports' / 'tables'
FIGURE_DIR = ROOT / 'assets' / 'figures'
CURRENCY_KEY = 100
TEAL = '#148587'
NAVY = '#19364D'
GOLD = '#D39D48'
RED = '#B6545B'


def read(name):
    return pd.read_csv(REPORT_DIR / name)


def save(fig, ax, name, title, xlabel='', ylabel=''):
    ax.set_title(title, loc='left', fontweight='bold', color=NAVY, fontsize=15, pad=15)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='x', alpha=.18)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(FIGURE_DIR / name, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f'Saved: {name}')


def main():
    summary = read('09_summary.csv').iloc[0]
    validation = read('09_validation.csv')
    if summary.validation_status != 'PASS' or len(validation) != summary.validation_checks or not validation.status.eq('PASS').all():
        raise RuntimeError('Run Stage 09 analysis successfully before plotting.')
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 11, 'text.color': NAVY, 'axes.labelcolor': NAVY, 'xtick.color': NAVY, 'ytick.color': NAVY})
    bridge = read('09_profit_decomposition_summary.csv')
    bridge = bridge[(bridge.currency_key == CURRENCY_KEY) & (bridge.sales_channel == 'Reseller')].iloc[0]
    code = bridge.currency_code
    effects = ['volume_effect', 'price_effect', 'cost_effect', 'discount_effect', 'entry_effect', 'exit_effect', 'rounding_effect']
    labels = ['Volume', 'Pre-discount price', 'Unit cost', 'Discount', 'Entering SKUs', 'Exiting SKUs', 'Rounding residual']
    values = bridge[effects].astype(float).values / 1e6
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.barh(labels, values, color=[TEAL if v >= 0 else RED for v in values])
    ax.axvline(0, color=NAVY, linewidth=.8)
    ax.invert_yaxis()
    save(fig, ax, '09_reseller_profit_bridge.png', f'Reseller gross profit change drivers | {code} key', 'Contribution (million recorded amount units), Jan–Oct 2012–2013')

    cross = read('09_cross_channel_profitability.csv').query('currency_key == @CURRENCY_KEY')
    fig, ax = plt.subplots(figsize=(8, 6))
    risk = cross.internet_profit_reseller_loss
    ax.scatter(cross.gross_margin_pct_reseller[~risk], cross.gross_margin_pct_internet[~risk], color=TEAL, alpha=.75, label='Other shared SKUs')
    ax.scatter(cross.gross_margin_pct_reseller[risk], cross.gross_margin_pct_internet[risk], color=RED, alpha=.75, label='Internet profit / reseller loss')
    ax.axvline(0, color=NAVY, linewidth=.8)
    ax.axhline(0, color=NAVY, linewidth=.8)
    ax.legend(frameon=False)
    ax.xaxis.set_major_formatter(PercentFormatter(100))
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    save(fig, ax, '09_cross_channel_margin.png', f'Shared SKU gross margins | {code} key', 'Reseller gross margin', 'Internet gross margin')

    loss = read('09_loss_product_actions.csv').query('currency_key == @CURRENCY_KEY and sales_channel == "Reseller"').nsmallest(10, 'gross_profit')
    fig, ax = plt.subplots(figsize=(11, 6))
    y = np.arange(len(loss))
    ax.barh(y-.18, loss.net_price_per_unit, height=.34, color=NAVY, label='Recorded net price')
    ax.barh(y+.18, loss.break_even_net_price, height=.34, color=GOLD, label='Break-even net price')
    ax.set_yticks(y, loss.observed_product_names)
    ax.invert_yaxis()
    ax.legend(frameon=False)
    save(fig, ax, '09_break_even_prices.png', f'Break-even prices for ten largest reseller losses | {code} key', 'Recorded amount per unit, Jan–Oct 2013')

    sc = read('09_margin_scenarios.csv').query('currency_key == @CURRENCY_KEY and sales_channel == "Reseller"')
    fig, ax = plt.subplots(figsize=(10, 5))
    names = ['Baseline', 'Remove discounts', 'Price +5%', 'Cost −5%', 'Combined']
    values = sc.gross_margin_pct.values
    ax.barh(names, values, color=[RED if v < 0 else TEAL for v in values])
    ax.axvline(0, color=NAVY, linewidth=.8)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(PercentFormatter(100))
    save(fig, ax, '09_margin_scenarios.png', f'Reseller margin scenarios | {code} key', 'Gross margin, fixed volume; changes target loss-making SKUs only')

    products = read('09_product_profitability.csv').query('currency_key == @CURRENCY_KEY and sales_channel == "Reseller"')
    table = pd.crosstab(products.sales_abc, products.profit_abc).reindex(index=['A','B','C'], columns=['A','B','C','NON_POSITIVE'], fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.imshow(table.values, cmap='Blues', aspect='auto')
    for i in range(len(table)):
        for j in range(len(table.columns)):
            val = table.iloc[i, j]
            ax.text(j, i, str(val), ha='center', va='center', color='white' if val > table.values.max()*.55 else NAVY, fontweight='bold')
    ax.set_xticks(range(len(table.columns)), ['A', 'B', 'C', 'Non-positive'])
    ax.set_yticks(range(len(table)), table.index)
    save(fig, ax, '09_sales_profit_abc_matrix.png', f'Sales ABC versus positive-profit ABC | {code} reseller', 'Profit ABC class', 'Sales ABC class')


if __name__ == '__main__':
    main()
