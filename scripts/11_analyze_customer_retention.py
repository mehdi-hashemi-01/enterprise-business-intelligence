from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports' / 'tables'
SQL = ROOT / 'sql'

SERVER = r'DESKTOP-3BQLPR5'
DATABASE = 'EnterpriseBI_Portfolio'
ODBC_DRIVER = 'ODBC Driver 18 for SQL Server'
TRUST_SERVER_CERTIFICATE = True

MAX_COHORT_AGE = 12
REPEAT_WINDOWS = (30, 60, 90, 180, 365)
REACTIVATION_DAYS = 90
INACTIVITY_WINDOWS = (90, 180)

CHANNELS = ['Internet', 'Reseller']
BUYER = ['sales_channel', 'buyer_key']
CURRENCY = ['currency_key', 'currency_code']
ORDER = ['sales_channel', 'order_number']
COUNTS = ['sales_lines', 'order_count', 'units_sold']
DATE_FIELDS = ['first_order_date', 'last_order_date']


def read_report(name):
    path = REPORTS / (name + '.csv')
    if not path.exists():
        raise FileNotFoundError(f'Run Stage 10 successfully first. Missing: {path}')
    return pd.read_csv(path)


def load_baseline():
    summary = read_report('10_summary')
    validation = read_report('10_validation')
    if (len(summary) != 1 or summary.iloc[0].validation_status != 'PASS'
            or int(summary.iloc[0].failed_checks) != 0
            or len(validation) != int(summary.iloc[0].validation_checks)
            or not validation.status.eq('PASS').all()):
        raise ValueError('Stage 10 is not validated. Do not use stale reports.')
    return summary.iloc[0], read_report('10_buyer_behavior'), read_report('10_customer_rfm')


def load_sales():
    import pyodbc

    trust = 'yes' if TRUST_SERVER_CERTIFICATE else 'no'
    connection_string = (f'DRIVER={{{ODBC_DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};'
                         f'Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate={trust};')
    conn = pyodbc.connect(connection_string, timeout=15, autocommit=True)
    try:
        cursor = conn.cursor()
        try:
            cursor.execute((SQL / '11_customer_orders.sql').read_text(encoding='utf-8'))
            columns = [column[0] for column in cursor.description]
            return pd.DataFrame.from_records([tuple(row) for row in cursor.fetchall()], columns=columns)
        finally:
            cursor.close()
    finally:
        conn.close()


def pct(n, d):
    return 100 * n / d if d else np.nan


def state(calendar, channel, month):
    return calendar.get((channel, month), 'OUTSIDE_BOUNDS')


def exact_window_status(calendar, bounds, channel, start, end):
    # A day interval must fit within channel bounds; missing months are unknown.
    lo, hi = bounds[channel]
    if start < lo or end > hi:
        return 'OUTSIDE_BOUNDS'
    months = pd.period_range(start, end, freq='M')
    if any(state(calendar, channel, m) in ('UNOBSERVED', 'OUTSIDE_BOUNDS') for m in months):
        return 'UNOBSERVED_MONTH'
    return 'ELIGIBLE'


def cohort_cell_status(calendar, channel, cohort, target):
    if state(calendar, channel, cohort) != 'OBSERVED_IN_BOUNDS':
        return 'INELIGIBLE_ACQUISITION'
    status = state(calendar, channel, target)
    if status != 'OBSERVED_IN_BOUNDS':
        return status
    if any(state(calendar, channel, m) != 'OBSERVED_IN_BOUNDS'
           for m in pd.period_range(cohort, target, freq='M')):
        return 'FOLLOWUP_GAP'
    return 'ELIGIBLE'


def analyze(sales, baseline_summary, baseline_buyers, baseline_rfm):
    checks = []

    def check(label, actual, expected, group=''):
        checks.append({'group': group, 'check': label, 'expected': expected,
                       'actual': actual, 'status': 'PASS' if actual == expected else 'FAIL'})

    def gate():
        failures = [row for row in checks if row['status'] == 'FAIL']
        if failures:
            REPORTS.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(checks).to_csv(REPORTS / '11_validation.csv', index=False)
            pd.DataFrame([{'validation_status': 'FAIL', 'validation_checks': len(checks),
                           'failed_checks': len(failures)}]).to_csv(REPORTS / '11_summary.csv', index=False)
            raise ValueError(f'Validation failed: {failures[0]}. See 11_validation.csv.')

    def reconcile(actual, expected, keys, columns, label):
        check('duplicate actual keys', int(actual.duplicated(keys).sum()), 0, label)
        check('duplicate baseline keys', int(expected.duplicated(keys).sum()), 0, label)
        gate()
        compared = actual[keys + columns].merge(expected[keys + columns], on=keys,
                                                how='outer', suffixes=('_actual', '_expected'),
                                                indicator=True)
        check('key coverage', int(compared._merge.ne('both').sum()), 0, label)
        gate()
        for col in columns:
            x, y = compared[col + '_actual'], compared[col + '_expected']
            if col in DATE_FIELDS:
                x, y = pd.to_datetime(x), pd.to_datetime(y)
            check(f'{col} mismatches', int(x.ne(y).sum()), 0, label)
        gate()

    sales = sales.copy()
    sales['order_date'] = pd.to_datetime(sales.order_date, errors='coerce').dt.normalize()
    required = BUYER + CURRENCY + ['order_number', 'line_number', 'order_date', 'units_sold']
    check('required field nulls', int(sales[required].isna().sum().sum()), 0)
    check('duplicate line keys', int(sales.duplicated(ORDER + ['line_number']).sum()), 0)
    check('both expected channels present', set(sales.sales_channel) == set(CHANNELS), True)
    check('nonpositive units', int(sales.units_sold.le(0).sum()), 0)
    gate()
    order_meta = sales.groupby(ORDER)[['buyer_key', 'currency_key', 'currency_code', 'order_date']].nunique()
    check('conflicting order metadata', int(order_meta.gt(1).any(axis=1).sum()), 0)
    check('conflicting currency labels', int(sales.groupby('currency_key').currency_code.nunique().gt(1).sum()), 0)
    gate()

    print('Aggregating distinct channel-orders...')
    orders = sales.groupby(BUYER + CURRENCY + ['order_number', 'order_date'], as_index=False).agg(
        sales_lines=('line_number', 'size'), units_sold=('units_sold', 'sum'))
    orders['order_count'] = 1
    orders = orders.sort_values(BUYER + ['order_date', 'order_number']).reset_index(drop=True)
    reference = orders.order_date.max() + pd.Timedelta(days=1)

    def totals(keys):
        return orders.groupby(keys, as_index=False).agg(
            **{c: (c, 'sum') for c in COUNTS},
            first_order_date=('order_date', 'min'), last_order_date=('order_date', 'max'))

    buyers = totals(BUYER)
    currency_buyers = totals(BUYER + CURRENCY)
    currency_count = orders.groupby(BUYER, as_index=False).currency_key.nunique().rename(
        columns={'currency_key': 'recorded_currency_count'})
    buyers = buyers.merge(currency_count, on=BUYER, validate='one_to_one')
    reconcile(buyers, baseline_buyers, BUYER, COUNTS + DATE_FIELDS + ['recorded_currency_count'], 'Stage 10 buyer')
    reconcile(currency_buyers, baseline_rfm, BUYER + CURRENCY, COUNTS + DATE_FIELDS, 'Stage 10 buyer/currency')
    for col, value in [('sales_lines', len(sales)), ('channel_orders', len(orders)),
                       ('units_sold', int(orders.units_sold.sum())),
                       ('buyer_currency_groups', len(currency_buyers)),
                       ('currency_channel_groups', len(currency_buyers[['sales_channel'] + CURRENCY].drop_duplicates())),
                       ('observed_internet_buyers', int(buyers.sales_channel.eq('Internet').sum())),
                       ('observed_resellers', int(buyers.sales_channel.eq('Reseller').sum()))]:
        check('Stage 10 ' + col, value, int(baseline_summary[col]))
    check('Stage 10 reference date', str(reference.date()), str(baseline_summary.reference_date))
    gate()

    print('Building channel calendar and first-observed purchase cohorts...')
    orders['order_month'] = orders.order_date.dt.to_period('M')
    bounds = {ch: (g.order_date.min(), g.order_date.max()) for ch, g in orders.groupby('sales_channel')}
    months = pd.period_range(orders.order_date.min(), orders.order_date.max(), freq='M')
    month_stats = orders.groupby(['sales_channel', 'order_month']).agg(
        order_count=('order_number', 'size'), active_buyers=('buyer_key', 'nunique'),
        observed_order_days=('order_date', 'nunique'))
    calendar = {}
    calendar_rows = []
    for channel in CHANNELS:
        lo, hi = bounds[channel]
        for month in months:
            key = (channel, month)
            observed = key in month_stats.index
            if month < lo.to_period('M') or month > hi.to_period('M'):
                coverage = 'OUTSIDE_BOUNDS'
            elif not observed:
                coverage = 'UNOBSERVED'
            elif month.start_time < lo or month.end_time.normalize() > hi:
                coverage = 'PARTIAL_BOUNDARY'
            else:
                coverage = 'OBSERVED_IN_BOUNDS'
            calendar[key] = coverage
            stats = month_stats.loc[key] if observed else {}
            calendar_rows.append({'sales_channel': channel, 'month': month,
                                  'coverage_status': coverage, 'channel_first_date': lo,
                                  'channel_last_date': hi, 'calendar_days': month.days_in_month,
                                  'observed_order_days': stats.get('observed_order_days', np.nan),
                                  'order_count': stats.get('order_count', np.nan),
                                  'active_buyers': stats.get('active_buyers', np.nan)})
    coverage = pd.DataFrame(calendar_rows)

    orders['order_sequence'] = orders.groupby(BUYER).cumcount() + 1
    orders['previous_order_date'] = orders.groupby(BUYER).order_date.shift()
    orders['gap_days'] = (orders.order_date - orders.previous_order_date).dt.days
    orders['gap_status'] = [
        'FIRST_ORDER' if pd.isna(previous) else exact_window_status(calendar, bounds, channel, previous, current)
        for channel, previous, current in orders[['sales_channel', 'previous_order_date', 'order_date']].itertuples(index=False, name=None)]
    orders['reactivation_event'] = orders.gap_status.eq('ELIGIBLE') & orders.gap_days.ge(REACTIVATION_DAYS)

    buyers['cohort_month'] = buyers.first_order_date.dt.to_period('M')
    second = orders[orders.order_sequence.eq(2)][BUYER + ['order_date']].rename(columns={'order_date': 'second_order_date'})
    buyers = buyers.merge(second, on=BUYER, how='left', validate='one_to_one')
    buyers['days_to_second_order'] = (buyers.second_order_date - buyers.first_order_date).dt.days
    buyers['repeat_buyer'] = buyers.order_count.gt(1)
    buyers['acquisition_status'] = [state(calendar, c, m) for c, m in buyers[['sales_channel', 'cohort_month']].itertuples(index=False, name=None)]
    buyers['reference_date'] = reference
    buyers['channel_last_date'] = buyers.sales_channel.map({c: b[1] for c, b in bounds.items()})
    buyers['days_since_last_at_channel_end'] = (buyers.channel_last_date - buyers.last_order_date).dt.days
    buyers['recency_days_global_reference'] = (reference - buyers.last_order_date).dt.days
    events = orders.groupby(BUYER, as_index=False).reactivation_event.sum().rename(columns={'reactivation_event': 'observed_reactivation_events'})
    buyers = buyers.merge(events, on=BUYER, validate='one_to_one')
    for horizon in REPEAT_WINDOWS:
        status = [
            'INELIGIBLE_ACQUISITION' if acq != 'OBSERVED_IN_BOUNDS' else
            exact_window_status(calendar, bounds, channel, first, first + pd.Timedelta(days=horizon))
            for channel, first, acq in buyers[['sales_channel', 'first_order_date', 'acquisition_status']].itertuples(index=False, name=None)]
        buyers[f'repeat_{horizon}d_status'] = status
        buyers[f'repeat_{horizon}d'] = pd.array(
            [int(pd.notna(days) and days <= horizon) if st == 'ELIGIBLE' else pd.NA
             for days, st in zip(buyers.days_to_second_order, status)], dtype='Int64')

    # Use one row per buyer and calendar month; multiple orders do not inflate retention.
    active = orders[BUYER + ['order_month']].drop_duplicates().merge(
        buyers[BUYER + ['cohort_month']], on=BUYER, validate='many_to_one')
    active['cohort_age'] = (active.order_month.astype('int64') - active.cohort_month.astype('int64'))
    activity_counts = active.groupby(['sales_channel', 'cohort_month', 'cohort_age']).size().to_dict()
    cohorts = buyers.groupby(['sales_channel', 'cohort_month']).size().to_dict()
    cohort_rows = []
    for (channel, cohort), n in cohorts.items():
        for age in range(MAX_COHORT_AGE + 1):
            target = cohort + age
            cell = cohort_cell_status(calendar, channel, cohort, target)
            observed = state(calendar, channel, target) in ('OBSERVED_IN_BOUNDS', 'PARTIAL_BOUNDARY')
            raw = activity_counts.get((channel, cohort, age), 0) if observed else np.nan
            cohort_rows.append({'sales_channel': channel, 'cohort_month': cohort, 'target_month': target,
                                'cohort_age': age, 'cohort_buyers': n, 'observed_active_buyers': raw,
                                'cell_status': cell, 'eligible_buyers': n if cell == 'ELIGIBLE' else 0,
                                'retention_pct': pct(raw, n) if cell == 'ELIGIBLE' else np.nan})
    retention = pd.DataFrame(cohort_rows)

    age_rows = []
    for (channel, age), group in retention.groupby(['sales_channel', 'cohort_age']):
        eligible = group[group.cell_status.eq('ELIGIBLE')]
        n = int(eligible.cohort_buyers.sum())
        returned = int(eligible.observed_active_buyers.sum())
        age_rows.append({'sales_channel': channel, 'cohort_age': age, 'total_cohorts': len(group),
                         'eligible_cohorts': len(eligible), 'eligible_buyers': n,
                         'active_buyers': returned, 'retention_pct': pct(returned, n)})
    ages = pd.DataFrame(age_rows)

    window_rows = []
    for channel, group in buyers.groupby('sales_channel'):
        slices = [('ALL', group)] + list(group.groupby('cohort_month'))
        for cohort, subset in slices:
            for horizon in REPEAT_WINDOWS:
                result = subset[f'repeat_{horizon}d']
                statuses = subset[f'repeat_{horizon}d_status']
                n = int(result.notna().sum())
                repeated = int(result.sum())
                window_rows.append({'sales_channel': channel, 'cohort_month': str(cohort), 'horizon_days': horizon,
                                    'observed_buyers': len(subset), 'eligible_buyers': n,
                                    'ineligible_acquisition_buyers': int(statuses.eq('INELIGIBLE_ACQUISITION').sum()),
                                    'outside_bounds_buyers': int(statuses.eq('OUTSIDE_BOUNDS').sum()),
                                    'unobserved_month_buyers': int(statuses.eq('UNOBSERVED_MONTH').sum()),
                                    'repeat_buyers': repeated, 'no_repeat_within_window': n - repeated,
                                    'repeat_rate_pct': pct(repeated, n)})
    windows = pd.DataFrame(window_rows)

    print('Summarizing monthly buyer activity and observed order gaps...')
    monthly_rows = []
    active_sets = {k: set(g.buyer_key) for k, g in active.groupby(['sales_channel', 'order_month'])}
    monthly_events = orders.groupby(['sales_channel', 'order_month']).reactivation_event.sum().to_dict()
    for row in calendar_rows:
        channel, month = row['sales_channel'], row['month']
        key = (channel, month)
        observed = row['coverage_status'] in ('OBSERVED_IN_BOUNDS', 'PARTIAL_BOUNDARY')
        current = active_sets.get(key, set())
        acquired = cohorts.get(key, 0)
        previous_ok = (row['coverage_status'] == 'OBSERVED_IN_BOUNDS' and
                       state(calendar, channel, month - 1) == 'OBSERVED_IN_BOUNDS')
        previous = active_sets.get((channel, month - 1), set())
        retained = len(current & previous) if previous_ok else np.nan
        monthly_rows.append({'sales_channel': channel, 'month': month, 'coverage_status': row['coverage_status'],
                             'active_buyers': len(current) if observed else np.nan,
                             'first_observed_buyers': acquired if observed else np.nan,
                             'returning_buyers': len(current) - acquired if observed else np.nan,
                             'order_count': row['order_count'],
                             'previous_month_active_buyers': len(previous) if previous_ok else np.nan,
                             'consecutive_month_buyers': retained,
                             'previous_month_return_pct': pct(retained, len(previous)) if previous_ok else np.nan,
                             'observed_reactivation_events': monthly_events.get(key, 0) if observed else np.nan})
    monthly = pd.DataFrame(monthly_rows)

    lifecycle_rows = []
    for channel, group in buyers.groupby('sales_channel'):
        channel_orders = orders[orders.sales_channel.eq(channel)]
        repeat = group.days_to_second_order.dropna()
        evaluated = channel_orders.gap_status.eq('ELIGIBLE')
        n = len(group)
        row = {'sales_channel': channel, 'observed_buyers': n, 'repeat_buyers': int(group.repeat_buyer.sum()),
               'observed_repeat_rate_pct': pct(int(group.repeat_buyer.sum()), n),
               'one_order_buyers': int(group.order_count.eq(1).sum()),
               'observed_second_order_buyers': len(repeat),
               'same_day_second_order_buyers': int(repeat.eq(0).sum()),
               'median_days_to_second_observed': repeat.median(),
               'p25_days_to_second_observed': repeat.quantile(.25),
               'p75_days_to_second_observed': repeat.quantile(.75),
               'repeat_order_gaps': int(channel_orders.previous_order_date.notna().sum()),
               'eligible_order_gaps': int(evaluated.sum()),
               'unobserved_month_gaps': int(channel_orders.gap_status.eq('UNOBSERVED_MONTH').sum()),
               'reactivation_threshold_days': REACTIVATION_DAYS,
               'observed_reactivation_events': int(group.observed_reactivation_events.sum()),
               'buyers_with_reactivation_event': int(group.observed_reactivation_events.gt(0).sum()),
               'channel_last_date': bounds[channel][1]}
        for horizon in INACTIVITY_WINDOWS:
            end = bounds[channel][1]
            status = exact_window_status(calendar, bounds, channel, end - pd.Timedelta(days=horizon), end)
            inactive = int(group.days_since_last_at_channel_end.ge(horizon).sum())
            row[f'inactivity_{horizon}d_status'] = status
            row[f'inactivity_{horizon}d_buyers'] = inactive if status == 'ELIGIBLE' else np.nan
            row[f'inactivity_{horizon}d_pct'] = pct(inactive, n) if status == 'ELIGIBLE' else np.nan
        lifecycle_rows.append(row)
    lifecycle = pd.DataFrame(lifecycle_rows)

    print('Validating cohort, horizon and lifecycle rollups...')
    check('cohort population total', sum(cohorts.values()), len(buyers))
    check('second orders agree with repeat flags', int(buyers.second_order_date.notna().sum()), int(buyers.repeat_buyer.sum()))
    check('negative time to second', int(buyers.days_to_second_order.lt(0).sum()), 0)
    check('negative cohort ages', int(active.cohort_age.lt(0).sum()), 0)
    check('duplicate cohort cells', int(retention.duplicated(['sales_channel', 'cohort_month', 'cohort_age']).sum()), 0)
    check('cohort cell count', len(retention), len(cohorts) * (MAX_COHORT_AGE + 1))
    check('eligible M0 equals cohort', int(retention.loc[retention.cohort_age.eq(0) & retention.cell_status.eq('ELIGIBLE'), 'retention_pct'].ne(100).sum()), 0)
    check('retention numerator exceeds denominator', int(retention.observed_active_buyers.gt(retention.cohort_buyers).sum()), 0)
    check('ineligible retention values', int(retention.loc[retention.cell_status.ne('ELIGIBLE'), 'retention_pct'].notna().sum()), 0)
    check('eligible retention missing', int(retention.loc[retention.cell_status.eq('ELIGIBLE'), 'retention_pct'].isna().sum()), 0)
    check('cohort rates out of range', int((retention.retention_pct.lt(0) | retention.retention_pct.gt(100)).sum()), 0)
    check('monthly active partition', int((monthly.active_buyers.dropna() != (monthly.first_observed_buyers + monthly.returning_buyers).dropna()).sum()), 0)
    check('monthly acquisitions', int(monthly.first_observed_buyers.sum()), len(buyers))
    check('monthly order totals', int(monthly.order_count.sum()), len(orders))
    check('calendar order totals', int(coverage.order_count.sum()), len(orders))
    check('all buyer-month activity', int(monthly.active_buyers.sum()), len(active))
    check('reactivation event totals', int(lifecycle.observed_reactivation_events.sum()), int(orders.reactivation_event.sum()))
    check('reactivation gap threshold', int(orders.loc[orders.reactivation_event, 'gap_days'].lt(REACTIVATION_DAYS).sum()), 0)
    check('reactivation gap eligibility', int(orders.loc[orders.reactivation_event, 'gap_status'].ne('ELIGIBLE').sum()), 0)
    check('repeat window population partition', int(windows.observed_buyers.ne(windows.eligible_buyers + windows.ineligible_acquisition_buyers + windows.outside_bounds_buyers + windows.unobserved_month_buyers).sum()), 0)
    check('repeat window outcome partition', int(windows.eligible_buyers.ne(windows.repeat_buyers + windows.no_repeat_within_window).sum()), 0)
    check('repeat window rates missing for eligible', int(windows.loc[windows.eligible_buyers.gt(0), 'repeat_rate_pct'].isna().sum()), 0)
    check('repeat window rates present without eligible', int(windows.loc[windows.eligible_buyers.eq(0), 'repeat_rate_pct'].notna().sum()), 0)
    for channel in CHANNELS:
        g = buyers[buyers.sales_channel.eq(channel)]
        for horizon in REPEAT_WINDOWS:
            w = windows[(windows.sales_channel.eq(channel)) & windows.horizon_days.eq(horizon)]
            all_row = w[w.cohort_month.eq('ALL')].iloc[0]
            cohort_rows = w[w.cohort_month.ne('ALL')]
            for metric in ['observed_buyers', 'eligible_buyers', 'repeat_buyers', 'no_repeat_within_window']:
                check(f'{horizon}d {metric} rollup', int(cohort_rows[metric].sum()), int(all_row[metric]), channel)
            check(f'{horizon}d repeat numerator', int(g[f'repeat_{horizon}d'].sum()), int(all_row.repeat_buyers), channel)
            check(f'{horizon}d denominator', int(g[f'repeat_{horizon}d'].notna().sum()), int(all_row.eligible_buyers), channel)
        for short, long in zip(REPEAT_WINDOWS, REPEAT_WINDOWS[1:]):
            a, b = g[f'repeat_{short}d'], g[f'repeat_{long}d']
            check(f'{short}/{long}d eligibility nesting', int((b.notna() & a.isna()).sum()), 0, channel)
            check(f'{short}/{long}d repeat outcome monotonicity on shared buyers',
                  int((a.notna() & b.notna() & a.gt(b)).sum()), 0, channel)
    gate()

    summary = pd.DataFrame([{'reference_date': reference, 'sales_lines': len(sales),
                            'channel_orders': len(orders), 'units_sold': int(orders.units_sold.sum()),
                            'observed_buyers': len(buyers), 'observed_internet_buyers': int(buyers.sales_channel.eq('Internet').sum()),
                            'observed_resellers': int(buyers.sales_channel.eq('Reseller').sum()),
                            'buyer_currency_groups': len(currency_buyers), 'acquisition_cohorts': len(cohorts),
                            'eligible_cohort_cells': int(retention.cell_status.eq('ELIGIBLE').sum()),
                            'max_cohort_age': MAX_COHORT_AGE, 'reactivation_threshold_days': REACTIVATION_DAYS,
                            'validation_checks': len(checks), 'failed_checks': 0, 'validation_status': 'PASS'}])
    return {'11_calendar_coverage': coverage, '11_buyer_lifecycle': buyers,
            '11_cohort_retention': retention, '11_cohort_age_summary': ages,
            '11_repeat_windows': windows, '11_monthly_lifecycle': monthly,
            '11_lifecycle_summary': lifecycle, '11_summary': summary,
            '11_validation': pd.DataFrame(checks)}


def main():
    print('Stage 11 - Customer Retention & Cohort Analysis')
    REPORTS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{'validation_status': 'NOT_VALIDATED'}]).to_csv(REPORTS / '11_summary.csv', index=False)
    summary, buyers, rfm = load_baseline()
    print('Reading SQL Server sales lines...')
    sales = load_sales()
    reports = analyze(sales, summary, buyers, rfm)
    # Publish the PASS marker last so a partial write never appears complete.
    for name, frame in reports.items():
        if name != '11_summary':
            frame.to_csv(REPORTS / (name + '.csv'), index=False, float_format='%.6f')
            print('Saved:', name + '.csv')
    reports['11_summary'].to_csv(REPORTS / '11_summary.csv', index=False)
    print('Saved: 11_summary.csv')
    print('Overall status: PASS |', len(reports['11_validation']), 'checks')
    print('No source data or SQL Server tables modified.')


if __name__ == '__main__':
    main()
