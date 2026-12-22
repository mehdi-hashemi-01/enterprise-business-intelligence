"""Stage 12 figures. Uses validated CSV outputs only; no SQL connection."""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, StrMethodFormatter
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports' / 'tables'
FIGURES = ROOT / 'assets' / 'figures'

CURRENCY_KEY = 100  # USD key in AdventureWorksDW; change to inspect another recorded currency.
TEAL, NAVY, GOLD, RED, MUTED, GRAY = '#148587', '#19364D', '#D39D48', '#BA555B', '#577383', '#D9E1E5'
COLORS = {'Internet': TEAL, 'Reseller': NAVY}
CHANNELS = ['Internet', 'Reseller']


def read(name):
    return pd.read_csv(REPORTS / (name + '.csv'))


def heading(fig, title, subtitle):
    fig.suptitle(title, x=.025, y=.985, ha='left', fontsize=20, fontweight='bold', color=NAVY)
    fig.text(.025, .925, subtitle, ha='left', va='top', color=MUTED, fontsize=11)


def save(fig, name, note, bottom=.07):
    fig.text(.025, .018, note, ha='left', va='bottom', color=MUTED, fontsize=9, wrap=True)
    fig.tight_layout(rect=(0, bottom, 1, .88))
    fig.savefig(FIGURES / (name + '.png'), dpi=160, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('Saved:', name + '.png')


def no_rows(ax, message='No observed groups for this selection'):
    ax.text(.5, .5, message, transform=ax.transAxes, ha='center', va='center', color=MUTED, wrap=True)
    ax.set_xticks([])
    ax.set_yticks([])


def clean(frame, channel, field):
    return frame[frame.sales_channel.eq(channel)].sort_values(field, ascending=True)


def panels(title, sub, rows, width=13):
    fig, axes = plt.subplots(1, 2, figsize=(width, max(5.5, .35 * rows + 2.4)))
    heading(fig, title, sub)
    for ax, ch in zip(axes, CHANNELS):
        ax.set_title(ch, loc='left')
    return fig, axes


def barh(ax, values, names, color, fmt=None):
    ax.barh(names, values, color=color)
    if fmt:
        ax.xaxis.set_major_formatter(fmt)


def main():
    s, v = read('12_summary'), read('12_validation')
    if (len(s) != 1 or s.iloc[0].validation_status != 'PASS'
            or int(s.iloc[0].failed_checks) != 0
            or len(v) != int(s.iloc[0].validation_checks) or not v.status.eq('PASS').all()):
        raise ValueError('Run Stage 12 successfully before plotting.')
    summary = s.iloc[0]
    activity = read('12_market_activity')
    profit = read('12_market_profitability')
    growth = read('12_market_growth')
    alignment = read('12_geography_alignment')
    profile = read('12_buyer_country_profile')
    concentration = read('12_territory_concentration')
    segments = read('12_buyer_country_segments')
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 11, 'axes.titlesize': 14, 'axes.titleweight': 'bold',
                         'text.color': NAVY, 'axes.labelcolor': NAVY, 'xtick.color': MUTED, 'ytick.color': MUTED,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.grid': True, 'grid.alpha': .20, 'axes.axisbelow': True})
    scope = f"Shared date bounds: {summary.common_period_start} to {summary.common_period_end}"
    currency_rows = profit[profit.currency_key.eq(CURRENCY_KEY)]
    code = str(currency_rows.currency_code.iloc[0]) if not currency_rows.empty else 'Selected currency'
    currency_label = f'{code} [{CURRENCY_KEY}]'

    d = activity[activity.scope.eq('common_period') & activity.market_level.eq('sales_territory')]
    fig, axes = panels('Recorded sales units by territory', scope, d.market_name.nunique())
    for ax, ch in zip(axes, CHANNELS):
        g = clean(d, ch, 'units_sold')
        if g.empty:
            no_rows(ax)
            continue
        barh(ax, g.units_sold, g.market_name, COLORS[ch], StrMethodFormatter('{x:,.0f}'))
        ax.set_xlabel('Units sold')
    save(fig, '12_territory_unit_activity',
         'Transaction territory, not shipping destination. Each panel has its own unit scale; no monetary aggregation.')

    d = currency_rows[currency_rows.scope.eq('common_period') & currency_rows.market_level.eq('sales_country')]
    largest = d.net_sales.max() if not d.empty else 0
    divisor = 1e6 if largest >= 1e6 else 1e3 if largest >= 1e3 else 1
    scale = 'Million ' if divisor == 1e6 else 'Thousand ' if divisor == 1e3 else ''
    fig, axes = panels(f'Recorded net sales by sales country | {currency_label}', scope, d.market_name.nunique())
    for ax, ch in zip(axes, CHANNELS):
        g = clean(d, ch, 'net_sales')
        if g.empty:
            no_rows(ax)
            continue
        barh(ax, g.net_sales / divisor, g.market_name, COLORS[ch], StrMethodFormatter('{x:,.1f}'))
        ax.set_xlabel((scale + 'recorded amount units').strip().capitalize())
    save(fig, '12_country_recorded_sales',
         'One recorded currency key; no exchange-rate conversion. Panels have separate scales.')

    d = currency_rows[currency_rows.scope.eq('common_period') & currency_rows.market_level.eq('sales_territory')]
    fig, axes = panels(f'Product gross margin by territory | {currency_label}', scope, d.market_name.nunique())
    for ax, ch in zip(axes, CHANNELS):
        g = clean(d, ch, 'gross_margin_pct').dropna(subset=['gross_margin_pct'])
        if g.empty:
            no_rows(ax, 'No positive net sales for this selection')
            continue
        ax.barh(g.market_name, g.gross_margin_pct,
                color=np.where(g.gross_margin_pct.lt(0), RED, COLORS[ch]))
        ax.axvline(0, color=MUTED, lw=.8)
        ax.xaxis.set_major_formatter(PercentFormatter(100))
        ax.set_xlabel('Gross profit / recorded net sales')
    save(fig, '12_territory_gross_margin',
         'Weighted margin within each recorded currency group. Product gross profit is not operating profit.')

    d = growth[growth.market_level.eq('sales_territory')].copy()
    if not d.empty:
        latest = d.sort_values(['comparison_year', 'base_year'])[['base_year', 'comparison_year']].iloc[-1]
        d = d[d.base_year.eq(latest.base_year) & d.comparison_year.eq(latest.comparison_year)]
        period = f"{int(latest.base_year)} to {int(latest.comparison_year)} | Stage 06 matched calendar months"
    else:
        period = 'No matched-year observations'
    fig, axes = panels('Territory contribution to recorded unit change', period, d.market_name.nunique())
    for ax, ch in zip(axes, CHANNELS):
        g = clean(d, ch, 'change_units_sold')
        if g.empty:
            no_rows(ax)
            continue
        bars = ax.barh(g.market_name, g.change_units_sold,
                       color=np.where(g.change_units_sold.lt(0), RED, COLORS[ch]))
        for bar, status in zip(bars, g.comparison_status):
            if status != 'AVAILABLE':
                bar.set_hatch('//')
                bar.set_alpha(.6)
        ax.axvline(0, color=MUTED, lw=.8)
        ax.xaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
        ax.set_xlabel('Difference in observed units')
    fig.legend(handles=[Patch(facecolor=GRAY, hatch='//', label='Incomplete market or parent coverage')],
               loc='lower center', bbox_to_anchor=(.5, .052), frameon=False)
    save(fig, '12_territory_unit_growth',
         'Differences sum to recorded channel change; missing market observations are not proof of zero demand.', bottom=.16)

    d = alignment[alignment.scope.eq('all_time')]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.7))
    heading(fig, 'Transaction territory and buyer geography alignment',
            'Share of all recorded order lines, by channel')
    for ax, field, title, choices in [
        (axes[0], 'territory_alignment', 'Territory key comparison', ['SAME_KEY', 'DIFFERENT_KEY']),
        (axes[1], 'country_alignment', 'Country label comparison', ['SAME_NAME', 'DIFFERENT_NAME', 'UNSPECIFIED'])]:
        total = d.groupby('sales_channel').sales_lines.sum().reindex(CHANNELS)
        left = np.zeros(len(CHANNELS))
        for status, color in zip(choices, [TEAL, GOLD, GRAY]):
            n = d[d[field].eq(status)].groupby('sales_channel').sales_lines.sum().reindex(CHANNELS, fill_value=0)
            rates = (100 * n / total).to_numpy()
            ax.barh(CHANNELS, rates, left=left, color=color, label=status.replace('_', ' ').title())
            for y, (l, r) in enumerate(zip(left, rates)):
                if r > 8:
                    ax.text(l+r/2, y, f'{r:.1f}%', va='center', ha='center', color=NAVY if color != TEAL else 'white')
            left += rates
        ax.set_title(title, loc='left')
        ax.set_xlim(0, 100)
        ax.xaxis.set_major_formatter(PercentFormatter(100))
    fig.legend(handles=[Patch(facecolor=TEAL, label='Same key or name'),
                        Patch(facecolor=GOLD, label='Different key or name'),
                        Patch(facecolor=GRAY, label='Unspecified country')],
               loc='lower center', bbox_to_anchor=(.5, .05), ncol=3, frameon=False, fontsize=9)
    save(fig, '12_geography_alignment',
         'A difference can reflect distinct geographic definitions; it is not automatically a data error.', bottom=.15)

    fig, axes = panels('Observed repeat purchasing by buyer country',
                       'Full observed history and eligible 180-day windows | Stage 11 indicators', profile.market_name.nunique())
    for ax, ch in zip(axes, CHANNELS):
        g = clean(profile, ch, 'observed_buyers')
        if g.empty:
            no_rows(ax)
            continue
        y = np.arange(len(g))
        ax.barh(y-.18, g.repeat_rate_pct, .34, color=COLORS[ch], label='Historical observed repeat')
        ax.barh(y+.18, g.repeat_180d_rate_pct, .34, color=GOLD, label='Eligible 180-day repeat')
        ax.set_yticks(y, [f'{n} (n={b:,})' for n, b in zip(g.market_name, g.observed_buyers)])
        for i, count in enumerate(g.eligible_180d_buyers):
            if count == 0:
                ax.text(2, y[i]+.18, 'No eligible buyers', color=MUTED, fontsize=8, va='center')
        ax.set_xlim(0, 105)
        ax.xaxis.set_major_formatter(PercentFormatter(100))
    fig.legend(handles=[Patch(facecolor=TEAL, label='Internet historical repeat'),
                        Patch(facecolor=NAVY, label='Reseller historical repeat'),
                        Patch(facecolor=GOLD, label='Eligible 180-day repeat')],
               loc='lower center', bbox_to_anchor=(.5, .05), ncol=3, frameon=False, fontsize=9)
    save(fig, '12_buyer_country_repeat',
         'Historical and fixed-window rates use different denominators. Buyer geography is not transaction territory.', bottom=.15)

    d = concentration[concentration.scope.eq('common_period') & concentration.currency_key.eq(CURRENCY_KEY)]
    fig, axes = panels(f'Territory buyer concentration | {currency_label}', scope, d.market_name.nunique())
    for ax, ch in zip(axes, CHANNELS):
        g = clean(d, ch, 'top5_share_pct').dropna(subset=['top5_share_pct'])
        if g.empty:
            no_rows(ax)
            continue
        colors = np.where(g.minimum_buyer_support, COLORS[ch], GRAY)
        ax.barh([f'{name} (n={n:,})' for name, n in zip(g.market_name, g.active_buyers)], g.top5_share_pct, color=colors)
        ax.set_xlim(0, 105)
        ax.xaxis.set_major_formatter(PercentFormatter(100))
        ax.set_xlabel('Top five buyers / recorded net sales')
    save(fig, '12_territory_concentration',
         'Gray: fewer than the configured minimum buyers. Shares use one recorded currency key within each territory.')

    d = segments[segments.currency_key.eq(CURRENCY_KEY)]
    fig, axes = panels(f'Buyer-country RFM composition | {currency_label}',
                       'Stage 10 scores retained (not re-ranked within country)', d.market_name.nunique(), width=15)
    segment_order = list(dict.fromkeys(d.segment.astype(str)))
    palette = plt.get_cmap('tab20').colors
    for ax, ch in zip(axes, CHANNELS):
        g = d[d.sales_channel.eq(ch)]
        if g.empty:
            no_rows(ax)
            continue
        table = g.pivot_table(index='market_name', columns='segment', values='buyer_profiles', aggfunc='sum', fill_value=0)
        table = table.reindex(columns=segment_order, fill_value=0)
        table = table.div(table.sum(axis=1), axis=0)*100
        left = np.zeros(len(table))
        for i, seg in enumerate(segment_order):
            vals = table[seg].to_numpy()
            ax.barh(table.index, vals, left=left, color=palette[i % len(palette)])
            left += vals
        ax.set_xlim(0, 100)
        ax.xaxis.set_major_formatter(PercentFormatter(100))
    if segment_order:
        fig.legend(handles=[Patch(facecolor=palette[i % len(palette)], label=seg) for i, seg in enumerate(segment_order)],
                   loc='lower center', bbox_to_anchor=(.5, .07), ncol=min(4, len(segment_order)), frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, .18, 1, .88))
    fig.text(.025, .018, 'Profiles are channel/buyer/currency groups; figures use one currency key without conversion.',
             color=MUTED, fontsize=9)
    fig.savefig(FIGURES / '12_buyer_country_segments.png', dpi=160, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('Saved: 12_buyer_country_segments.png')


if __name__ == '__main__':
    main()
