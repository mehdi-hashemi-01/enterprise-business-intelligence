"""Run directly in PyCharm. Inputs and outputs are relative to the project root."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/tables'
FIG = ROOT / 'assets/figures'
K = 'ProductKey'
D = 'MovementDate'
NAVY, TEAL, RED, GOLD, GRAY = '#18354b', '#09827e', '#b64850', '#d09034', '#647985'


def source(name):
    for base in ['data/processed', 'data/stage17_inputs']:
        for ext in ['.csv.gz', '.csv']:
            file = ROOT / base / (name + ext)
            if file.exists():
                return file


def save(x, name):
    x.to_csv(OUT / ('17_' + name + '.csv'), index=False, float_format='%.6f')


def figure(title, subtitle, n=2):
    fig, axes = plt.subplots(1, n, figsize=(14, 6), squeeze=False)
    fig.subplots_adjust(left=.085, right=.965, bottom=.19, top=.73, wspace=.34)
    fig.text(.045, .89, title, size=21, weight='bold', color=NAVY)
    fig.text(.045, .81, subtitle, size=12, color=GRAY)
    for ax in axes.flat:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=GRAY, labelsize=10)
        ax.grid(axis='y', alpha=.18)
        ax.set_axisbelow(True)
    return fig, axes[0]


def finish(fig, name, note):
    fig.text(.045, .045, note, size=10, color=GRAY)
    fig.savefig(FIG / ('17_' + name + '.png'), dpi=160)
    plt.close(fig)


def history(h, total, positive, end):
    h = h.sort_values(['negative_balance_records', K], ascending=[False, True]).reset_index(drop=True)
    count = h.negative_balance_records
    h['rank'] = h.index + 1
    h['cumulative_pct'] = 100 * count.cumsum() / count.sum()
    h['review_80'] = h.cumulative_pct.shift(fill_value=0).lt(80)
    save(h, 'negative_priority')
    n = h.review_80.sum()
    fig, (a,b) = figure('Where did negative balances recur?',
        f'{count.sum():,} negative records across {len(h)} product keys   /   {positive} positive balances on {end}')
    top = h.head(10).iloc[::-1]
    a.barh(top[K].astype(str), top.negative_balance_records, color=RED, height=.65)
    a.bar_label(a.containers[0], padding=5, color=NAVY)
    a.set_xlim(0, top.negative_balance_records.max()*1.19)
    a.set_title('Negative records by product key', loc='left', color=NAVY)
    b.plot(h['rank'], h.cumulative_pct, color=TEAL, lw=3)
    b.axhline(80, color=GRAY, ls='--')
    b.vlines(n, 0, 80, color=GRAY, ls='--')
    b.text(n+1, 68, f'First {n} keys', color=NAVY, weight='bold')
    b.set(xlim=(0,len(h)), ylim=(0,105), xlabel='Product rank')
    b.set_title('Cumulative share of negative records (%)', loc='left', color=NAVY)
    finish(fig, 'negative_history', f'Negative records account for {100*count.sum()/total:.4f}% of observations. A negative balance alone cannot establish a stockout.')


def prepare(df):
    x = df.copy()
    if D not in x:
        x[D] = pd.to_datetime(x.DateKey.astype(str), format='%Y%m%d')
    x[D] = pd.to_datetime(x[D]).dt.normalize()
    if 'DateKey' in x and not x.DateKey.astype(int).eq(x[D].dt.strftime('%Y%m%d').astype(int)).all():
        raise ValueError('MovementDate and DateKey disagree')
    for col in [K,'UnitsBalance','UnitsIn','UnitsOut']:
        values = pd.to_numeric(x[col], errors='raise')
        if not np.isfinite(values).all() or (values % 1 != 0).any():
            raise ValueError('Invalid ' + col)
        x[col] = values.astype('int64')
    if x.empty or x[D].isna().any() or x.duplicated([K,D]).any():
        raise ValueError('Expected one row per valid product and date')
    if (x[['UnitsIn','UnitsOut']] < 0).any().any():
        raise ValueError('Review negative movements before estimating issue rates')
    x = x.sort_values([K,D]).reset_index(drop=True)
    g = x.groupby(K)
    x['gap'] = g[D].diff().dt.days
    x['residual'] = (g.UnitsBalance.diff()-x.UnitsIn+x.UnitsOut).where(x.gap.eq(1))
    x['negative'] = x.UnitsBalance.lt(0)
    x['start'] = x.negative & (~g.negative.shift(fill_value=False) | x.gap.ne(1))
    x['episode'] = x.groupby(K).start.cumsum()
    return x


def window(x, days):
    end = x[D].max()
    w = x[x[D] > end-pd.Timedelta(days=days)]
    a = w.groupby(K).agg(observed=(D,'size'),inbound=('UnitsIn','sum'),outbound=('UnitsOut','sum'),
                         avg_balance=('UnitsBalance','mean'),minimum=('UnitsBalance','min'),
                         outbound_days=('UnitsOut',lambda s:s.gt(0).sum()),
                         receipt_days=('UnitsIn',lambda s:s.gt(0).sum()),
                         last_date=(D,'max'),closing=('UnitsBalance','last'))
    a = a.reindex(x[K].unique())
    a['closing'] = a.closing.where(a.last_date.eq(end))
    valid = a.observed.eq(days)
    a['daily_out'] = (a.outbound/days).where(valid)
    a['cover_days'] = a.closing / a.daily_out.where(a.daily_out.gt(0) & a.closing.ge(0))
    a['turns'] = a.outbound / a.avg_balance.where(valid & a.minimum.ge(0) & a.avg_balance.gt(0))
    a['status'] = np.select([a.closing.isna(),a.closing.lt(0),a.closing.eq(0),~valid,a.outbound.eq(0),
        a.cover_days.lt(7),a.cover_days.lt(14),a.cover_days.lt(30)],
        ['No snapshot','Negative','Zero','Incomplete','No issues','Under 7','7 to <14','14 to <30'],default='30+')
    a['days'] = days
    a['end'] = end
    return a.reset_index()


def detail(df):
    x = prepare(df)
    end = x[D].max()
    h = x[x.negative].groupby(K,as_index=False).agg(negative_balance_records=(D,'size'),
        minimum_units_balance=('UnitsBalance','min'),first_negative_date=(D,'min'),last_negative_date=(D,'max'))
    if len(h):
        history(h,len(x),int((x[D].eq(end)&x.UnitsBalance.gt(0)).sum()),end.date())
    else:
        save(h,'negative_priority')
        (FIG/'17_negative_history.png').unlink(missing_ok=True)
    episodes = x[x.negative].groupby([K,'episode'],as_index=False).agg(first=(D,'min'),last=(D,'max'),
        consecutive_days=(D,'size'),lowest=('UnitsBalance','min'))
    save(episodes.sort_values('consecutive_days',ascending=False),'episodes')
    audit = x.groupby(K,as_index=False).agg(first=(D,'min'),last=(D,'max'),rows=(D,'size'),
        gaps=('gap',lambda z:z.gt(1).sum()),tested=('residual','count'),
        mismatches=('residual',lambda z:z.abs().gt(0).sum()),negative_days=('negative','sum'))
    save(audit,'audit')
    save(x[x.residual.abs().gt(0)|x.gap.gt(1)][[K,D,'gap','UnitsBalance','UnitsIn','UnitsOut','residual']],'exceptions')
    windows = pd.concat([window(x,n) for n in (30,90,365)],ignore_index=True)
    dim = source('DimProduct')
    if dim:
        p = pd.read_csv(dim)
        windows = windows.merge(p[[c for c in [K,'ProductAlternateKey','EnglishProductName'] if c in p]],
                                how='left',on=K,validate='m:1')
    save(windows,'windows')
    base = windows[windows.days.eq(90)].copy()
    base = base.merge(windows[windows.days.eq(30)][[K,'cover_days']].rename(columns={'cover_days':'cover_30'}),on=K)
    base = base.merge(audit[[K,'mismatches','negative_days']],on=K)
    base['under_14_both'] = base.cover_days.lt(14)&base.cover_30.lt(14)
    save(base.sort_values(['under_14_both','cover_days'],ascending=[False,True]),'review')
    sensitivity = []
    for days, a in windows.groupby('days'):
        for limit in [7,14,30]:
            sensitivity.append(dict(days=days,threshold=limit,measurable=a.cover_days.count(),
                                    below=a.cover_days.lt(limit).sum(),no_issues=a.status.eq('No issues').sum()))
    save(pd.DataFrame(sensitivity),'sensitivity')
    monthly = x.groupby(x[D].dt.to_period('M')).agg(inbound=('UnitsIn','sum'),outbound=('UnitsOut','sum'),
        dates=(D,'nunique'),products=(K,'nunique'),negative=('negative','sum'),rows=(K,'size'))
    monthly['full_dates'] = monthly.dates.eq(monthly.index.days_in_month)
    monthly['net_flow'] = monthly.inbound-monthly.outbound
    save(monthly.reset_index(),'monthly')
    plots(base,monthly,end)
    write_report(windows,base,audit,episodes,end)
    print('Rows, keys, negative rows, affected keys, episodes:',len(x),len(base),x.negative.sum(),len(h),len(episodes))
    print('Reconciliation checks and differences:',audit.tested.sum(),audit.mismatches.sum())
    print(base.status.value_counts(), '\nUnder 14 in both:',base.under_14_both.sum())
    print(windows.groupby('days').turns.agg(['count','median']))


def write_report(windows, base, audit, episodes, end):
    lines = ['# Inventory review through ' + str(end.date()), '',
             f'Of {len(base):,} product keys, {base.closing.count():,} had a closing observation. '
             f'{base.under_14_both.sum():,} had less than 14 days of cover under both the 30-day and 90-day issue rates.',
             '', '| Days | Measurable cover | Below 7 | Below 14 | Below 30 | No issues | Median unit turns |',
             '|---:|---:|---:|---:|---:|---:|---:|']
    for n,z in windows.groupby('days'):
        v=z.cover_days
        median=f'{z.turns.median():.2f}' if z.turns.notna().any() else 'Unavailable'
        lines.append(f"| {n} | {v.count()} | {v.lt(7).sum()} | {v.lt(14).sum()} | {v.lt(30).sum()} | {z.status.eq('No issues').sum()} | {median} |")
    lines += ['', 'Threshold counts overlap. Turns refer to each window and are not annualized.',
              '', '![Coverage](../assets/figures/17_coverage.png)', '',
              '## Balance checks', '',
              f'{audit.mismatches.sum():,} of {audit.tested.sum():,} consecutive-day checks failed the closing-balance equation. '
              f'There were {audit.gaps.sum():,} gaps and {len(episodes):,} runs of negative balances. '
              'Review exceptions and posting conventions before using the issue rates to set purchase quantities.',
              '', '![Flows](../assets/figures/17_flows.png)', '',
              '## Priority for review', '',
              'Check nonpositive balances and missing snapshots separately. The table shows positive balances with low cover under both issue rates.',
              '', '| Product key | Closing units | Cover at 30-day rate | Cover at 90-day rate |',
              '|---|---:|---:|---:|']
    for r in base[base.under_14_both & base.closing.gt(0)].nsmallest(10,'cover_days').itertuples():
        lines.append(f'| {r.ProductKey} | {r.closing:.0f} | {r.cover_30:.2f} | {r.cover_days:.2f} |')
    lines += ['', '[All product keys](tables/17_review.csv) · [Balance exceptions](tables/17_exceptions.csv)']
    (OUT.parent/'17_results.md' if OUT.name=='tables' else OUT/'17_results.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def plots(base,monthly,end):
    fig,(a,b)=figure('Stock coverage and throughput',f'Product keys   /   90 calendar days ending {end.date()}')
    counts=base.status.value_counts().sort_values()
    a.barh(counts.index,counts,color=[RED if k in ['Negative','Zero','Under 7'] else GOLD if k=='7 to <14' else TEAL for k in counts.index])
    a.bar_label(a.containers[0],padding=4)
    a.set_xlim(0,counts.max()*1.2)
    a.set_title('Days of cover by product count',loc='left')
    turns=base.turns.dropna()
    if len(turns):
        b.hist(turns,bins=20,color=NAVY,edgecolor='white')
        b.axvline(turns.median(),color=GOLD,ls='--',label=f'Median {turns.median():.2f}')
        b.legend(frameon=False)
    b.set_title(f'90-day unit turns   /   {len(turns)} eligible keys',loc='left')
    b.set_xlabel('Units out / average daily balance')
    finish(fig,'coverage','Thresholds are screening assumptions. No issues means no recorded outbound units. Historical flows cannot confirm lost demand.')
    m=monthly[monthly.full_dates].tail(24)
    fig,(a,b)=figure('Inventory movements and exceptions','Up to 24 recent months with observations on every calendar date')
    pos=np.arange(len(m))
    a.plot(pos,m.inbound,color=TEAL,label='Units in',lw=2)
    a.plot(pos,m.outbound,color=NAVY,label='Units out',lw=2)
    a.legend(frameon=False)
    a.set_title('Recorded monthly flows',loc='left')
    b.bar(pos,100*m.negative/m.rows,color=RED)
    b.set_title('Negative product records (%)',loc='left')
    for ax in (a,b):
        ax.set_xticks(pos[::4],m.index.astype(str)[::4],rotation=25)
    finish(fig,'flows','Calendar coverage is checked across all products. Product counts may change. Movements can include transactions unrelated to customer sales.')


def run():
    OUT.mkdir(exist_ok=True,parents=True)
    FIG.mkdir(exist_ok=True,parents=True)
    file=source('FactProductInventory')
    if file:
        detail(pd.read_csv(file))
        print('Daily analysis complete:',OUT)
    else:
        folder=ROOT/'data/stage17_inputs'
        h=pd.read_csv(folder/'03_inventory_balance_diagnostics.csv')
        s=pd.read_csv(folder/'05_inventory_kpis.csv').iloc[0]
        if h.negative_balance_records.sum()!=s.negative_balance_records:
            raise ValueError('Historical reports disagree')
        history(h,s.inventory_records,s.positive_balance_products,s.latest_observed_date)
        print('Historical review only. For daily metrics add data/processed/FactProductInventory.csv.gz. Other outputs were not refreshed.')


if __name__=='__main__':
    run()
