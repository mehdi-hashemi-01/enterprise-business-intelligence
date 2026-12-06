from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter, MaxNLocator, StrMethodFormatter
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports' / 'tables'
FIGURES = ROOT / 'assets' / 'figures'
TEAL = '#148587'
NAVY = '#19364D'
GOLD = '#D39D48'
GRAY = '#D9E1E5'
MUTED = '#577383'
CHANNELS = ['Internet', 'Reseller']
COLORS = {'Internet': TEAL, 'Reseller': NAVY}


def read(name):
    return pd.read_csv(REPORTS / (name + '.csv'))


def save(fig, name, subtitle=None, note=None):
    if subtitle:
        fig.text(.025, .94, subtitle, ha='left', va='top', color=MUTED, fontsize=11)
    if note:
        fig.text(.025, .02, note, ha='left', va='bottom', color=MUTED, fontsize=9, wrap=True)
    fig.tight_layout(rect=(0, .065 if note else .02, 1, .90 if subtitle else .94))
    fig.savefig(FIGURES / (name + '.png'), dpi=160, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('Saved:', name + '.png')


def heading(fig, title):
    fig.suptitle(title, x=.025, y=.985, ha='left', fontsize=21, fontweight='bold', color=NAVY)


def heatmap(retention, channel):
    rows = retention[retention.sales_channel.eq(channel)].copy()
    table = rows.pivot(index='cohort_month', columns='cohort_age', values='retention_pct').sort_index()
    sizes = rows.drop_duplicates('cohort_month').set_index('cohort_month').cohort_buyers
    fig, ax = plt.subplots(figsize=(13, max(6, .32 * len(table) + 2.5)))
    heading(fig, f'{channel} | Monthly cohort retention')
    cmap = LinearSegmentedColormap.from_list('retention', ['#F3F8F8', '#A3D2D1', TEAL])
    cmap.set_bad(GRAY)
    values = table.to_numpy(dtype=float)
    im = ax.imshow(np.ma.masked_invalid(values), cmap=cmap, vmin=0, vmax=100, aspect='auto')
    ax.set_xticks(np.arange(len(table.columns)), [f'M{m}' for m in table.columns])
    ax.set_yticks(np.arange(len(table.index)), [f'{m}  ({sizes.loc[m]:,})' for m in table.index])
    ax.set_xlabel('Months since first observed purchase')
    ax.set_ylabel('Acquisition month (buyers)')
    ax.grid(False)
    for i, j in np.ndindex(values.shape):
        v = values[i, j]
        if np.isfinite(v):
            ax.text(j, i, f'{v:.0f}%', ha='center', va='center', fontsize=8,
                    color='white' if v >= 65 else NAVY)
    cbar = fig.colorbar(im, ax=ax, shrink=.65, pad=.025)
    cbar.ax.yaxis.set_major_formatter(PercentFormatter(100))
    save(fig, f'11_{channel.lower()}_cohort_retention',
         'Distinct active buyers / first-observed cohort size | acquisition month = M0',
         'Gray = ineligible or unobserved follow-up. Observed months are not proof of complete reporting.')


def main():
    summary = read('11_summary')
    validation = read('11_validation')
    if (len(summary) != 1 or summary.iloc[0].validation_status != 'PASS'
            or int(summary.iloc[0].failed_checks) != 0
            or len(validation) != int(summary.iloc[0].validation_checks)
            or not validation.status.eq('PASS').all()):
        raise ValueError('Run Stage 11 successfully before plotting.')

    retention = read('11_cohort_retention')
    age = read('11_cohort_age_summary')
    windows = read('11_repeat_windows')
    monthly = read('11_monthly_lifecycle')
    buyers = read('11_buyer_lifecycle')
    lifecycle = read('11_lifecycle_summary')
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 11, 'axes.titlesize': 14, 'axes.titleweight': 'bold',
                         'text.color': NAVY, 'axes.labelcolor': NAVY, 'xtick.color': MUTED, 'ytick.color': MUTED,
                         'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
                         'grid.alpha': .20, 'axes.axisbelow': True})

    for channel in CHANNELS:
        heatmap(retention, channel)

    fig, (ax, support) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    heading(fig, 'Observed cohort retention and eligible buyers')
    for ch in CHANNELS:
        d = age[age.sales_channel.eq(ch)].sort_values('cohort_age')
        ax.plot(d.cohort_age, d.retention_pct, marker='o', color=COLORS[ch], label=ch)
        support.plot(d.cohort_age, d.eligible_buyers, marker='o', color=COLORS[ch], label=ch)
    ax.set_ylabel('Pooled retention')
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_ylim(0, 105)
    ax.legend(frameon=False)
    support.set_ylabel('Eligible buyers')
    support.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
    support.set_xlabel('Cohort age (months)')
    support.xaxis.set_major_locator(MaxNLocator(integer=True))
    save(fig, '11_cohort_age_retention', 'Weighted by eligible cohort size at each age',
         'The cohort mix and eligible denominators change by age; this is not a fixed-population survival curve.')

    fig, (ax, support) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    heading(fig, 'Repeat purchase within fixed day windows')
    whole = windows[windows.cohort_month.eq('ALL')]
    horizons = sorted(whole.horizon_days.unique())
    x = np.arange(len(horizons))
    w = .36
    for i, ch in enumerate(CHANNELS):
        d = whole[whole.sales_channel.eq(ch)].set_index('horizon_days').reindex(horizons)
        offset = (i - .5) * w
        bars = ax.bar(x + offset, d.repeat_rate_pct, w, color=COLORS[ch], label=ch)
        for bar, value in zip(bars, d.repeat_rate_pct):
            if pd.notna(value):
                ax.text(bar.get_x() + w/2, value + 1.5, f'{value:.1f}%', ha='center', fontsize=9)
        support.bar(x + offset, d.eligible_buyers, w, color=COLORS[ch])
    ax.set_ylabel('Observed repeat rate')
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_ylim(0, 115)
    ax.legend(frameon=False)
    support.set_ylabel('Eligible buyers')
    support.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
    support.set_xticks(x, [f'{h} days' for h in horizons])
    save(fig, '11_fixed_window_repeat', 'Second distinct order within each complete, eligible follow-up window',
         'Different horizons can have different eligible populations; no-repeat is not lifetime churn.')

    fig, axes = plt.subplots(2, 1, figsize=(13, 8), sharex=True)
    heading(fig, 'Monthly observed buyer activity')
    for ax, ch in zip(axes, CHANNELS):
        d = monthly[monthly.sales_channel.eq(ch)].copy()
        d['date'] = pd.to_datetime(d.month)
        for field, color, label in [('first_observed_buyers', GOLD, 'First observed'),
                                    ('returning_buyers', COLORS[ch], 'Returning')]:
            regular = d[field].where(d.coverage_status.eq('OBSERVED_IN_BOUNDS'))
            ax.plot(d.date, regular, color=color, marker='o', markersize=3, label=label)
            partial = d.coverage_status.eq('PARTIAL_BOUNDARY')
            ax.scatter(d.loc[partial, 'date'], d.loc[partial, field], facecolors='white', edgecolors=color, zorder=5)
        ax.set_title(ch, loc='left')
        ax.set_ylabel('Distinct buyers')
        ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
        ax.legend(frameon=False)
    axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    fig.autofmt_xdate(rotation=30)
    save(fig, '11_monthly_buyer_activity', 'First-observed and returning buyers are mutually exclusive within each month',
         'Open markers indicate partial boundary months. Missing observations are shown as gaps, not zeros.')

    fig, axes = plt.subplots(1, 2, figsize=(12, 5.5), sharey=True)
    heading(fig, 'Observed time to second order')
    bands = ['Same day', '1–30', '31–60', '61–90', '91–180', '181–365', '366+']
    for ax, ch in zip(axes, CHANNELS):
        days = buyers.loc[buyers.sales_channel.eq(ch), 'days_to_second_order'].dropna()
        bins = pd.cut(days, [-1, 0, 30, 60, 90, 180, 365, np.inf], labels=bands)
        shares = bins.value_counts().reindex(bands, fill_value=0) / len(days) * 100 if len(days) else pd.Series(np.nan, index=bands)
        ax.bar(bands, shares, color=COLORS[ch])
        ax.set_title(f'{ch} | {len(days):,} observed repeaters', loc='left')
        ax.tick_params(axis='x', labelrotation=35)
        ax.yaxis.set_major_formatter(PercentFormatter(100))
        ax.set_xlabel('Calendar days')
    axes[0].set_ylabel('Share of observed repeat buyers')
    save(fig, '11_time_to_second_order', 'Conditional on a second distinct order being observed',
         'Excludes buyers without an observed second order; not an unconditional time-to-event estimate.')

    fig, axes = plt.subplots(1, 2, figsize=(12, 5.8))
    heading(fig, 'Observed reactivation and inactivity indicators')
    d = lifecycle.set_index('sales_channel').reindex(CHANNELS)
    react = 100 * d.buyers_with_reactivation_event / d.observed_buyers
    axes[0].bar(CHANNELS, react, color=[TEAL, NAVY])
    axes[0].set_title('At least one qualifying return', loc='left')
    axes[0].set_ylabel('Share of observed buyers')
    axes[0].yaxis.set_major_formatter(PercentFormatter(100))
    axes[0].set_ylim(0, 105)
    for i, value in enumerate(react):
        axes[0].text(i, value + 2, f'{value:.1f}%', ha='center')
    x = np.arange(len(CHANNELS))
    for i, h in enumerate([90, 180]):
        values = d[f'inactivity_{h}d_pct']
        axes[1].bar(x + (i - .5)*.35, values, .35, color=[TEAL, GOLD][i], label=f'{h}+ days')
    axes[1].set_xticks(x, CHANNELS)
    axes[1].set_title('Days since last observed order', loc='left')
    axes[1].set_ylim(0, 105)
    axes[1].yaxis.set_major_formatter(PercentFormatter(100))
    axes[1].legend(frameon=False)
    threshold = int(summary.iloc[0].reactivation_threshold_days)
    save(fig, '11_reactivation_inactivity',
         f'Reactivation: observed order after an eligible gap of at least {threshold} days',
         'Inactivity is measured at each channel’s last observed date, not today. Neither indicator proves churn.')

    print('Stage 11 figures complete.')


if __name__ == '__main__':
    main()
