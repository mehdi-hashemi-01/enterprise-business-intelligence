"""Stage 12: sales territory and buyer geography."""
from pathlib import Path
from decimal import Decimal
import math

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports' / 'tables'
SQL = ROOT / 'sql'

# Match the working SQL Server configuration from Stage 11.
SERVER = r'DESKTOP-3BQLPR5'
DATABASE = 'EnterpriseBI_Portfolio'
ODBC_DRIVER = 'ODBC Driver 18 for SQL Server'
TRUST_SERVER_CERTIFICATE = True

LOW_MARGIN_PCT = 5.0
CONCENTRATION_TOP5_PCT = 50.0
MIN_CONCENTRATION_BUYERS = 30

CHANNEL = ['sales_channel']
BUYER = CHANNEL + ['buyer_key']
CURRENCY = ['currency_key', 'currency_code']
ORDER = CHANNEL + ['order_number']
COUNTS = ['sales_lines', 'order_count', 'units_sold']
MONEY = ['extended_amount', 'discount_amount', 'net_sales', 'product_cost',
         'gross_profit', 'tax_amount', 'freight_amount']
ADDITIVE = ['sales_lines', 'units_sold'] + MONEY
LEVELS = ['sales_group', 'sales_country', 'sales_territory', 'buyer_country', 'buyer_state']
SCOPE = 'scope'
MARKET = ['market_level', 'market_key', 'market_name']
BASIS = 'RECORDED_AMOUNT_BY_CURRENCY_KEY'
UNKNOWN = 'Unspecified'
UNKNOWN_LABELS = {'', 'na', 'n/a', 'unknown', 'unspecified', 'not applicable', 'none', '-'}


def read_report(name):
    path = REPORTS / (name + '.csv')
    if not path.is_file():
        raise FileNotFoundError(f'Missing prerequisite: {path}')
    return pd.read_csv(path, encoding='utf-8-sig')


def validated(summary_name, validation_name):
    s, v = read_report(summary_name), read_report(validation_name)
    if (len(s) != 1 or s.iloc[0].validation_status != 'PASS'
            or int(s.iloc[0].failed_checks) != 0
            or len(v) != int(s.iloc[0].validation_checks)
            or not v.status.eq('PASS').all()):
        raise ValueError(f'Prerequisite failed: {summary_name}. Rerun its stage.')
    return s.iloc[0]


def load_baselines():
    return {
        'kpi_summary': validated('05_kpi_summary', '05_kpi_validation'),
        'trend_summary': validated('06_trend_summary', '06_trend_validation'),
        'rfm_summary': validated('10_summary', '10_validation'),
        'lifecycle_summary': validated('11_summary', '11_validation'),
        'kpi_all': read_report('05_sales_kpis_all_time'),
        'kpi_common': read_report('05_sales_kpis_common_period'),
        'monthly_channel': read_report('06_monthly_channel_activity'),
        'monthly_currency': read_report('06_monthly_sales'),
        'matched_channel': read_report('06_comparable_channel_years'),
        'matched_currency': read_report('06_comparable_currency_years'),
        'rfm': read_report('10_customer_rfm'),
        'lifecycle': read_report('11_buyer_lifecycle'),
    }


def load_sales():
    import pyodbc

    trust = 'yes' if TRUST_SERVER_CERTIFICATE else 'no'
    connection = pyodbc.connect(
        f'DRIVER={{{ODBC_DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};'
        f'Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate={trust};',
        timeout=15, autocommit=True)
    try:
        cursor = connection.cursor()
        try:
            cursor.execute((SQL / '12_geographic_sales.sql').read_text(encoding='utf-8'))
            columns = [c[0] for c in cursor.description]
            return pd.DataFrame.from_records([tuple(r) for r in cursor.fetchall()], columns=columns)
        finally:
            cursor.close()
    finally:
        connection.close()


def ticks(value):
    """Integer units of 0.0001, preserving SQL decimal amounts exactly."""
    d = Decimal(str(value)) * 10000
    if not d.is_finite() or d != d.to_integral_value():
        raise ValueError(f'Non-four-decimal monetary amount: {value}')
    return int(d)


def percentage(n, d):
    return 100 * n / d if d > 0 else np.nan


def divide(n, d):
    return n / d if d > 0 else np.nan


def ratio_columns(frame):
    result = frame.copy()
    result['gross_margin_pct'] = 100 * result.gross_profit.div(result.net_sales.where(result.net_sales.gt(0)))
    result['avg_selling_price'] = result.net_sales.div(result.units_sold.where(result.units_sold.gt(0))) / 10000
    result['avg_order_value'] = result.net_sales.div(
        result.order_count.where(result.order_count.gt(0) & result.split_market_orders.eq(0))) / 10000
    return result


def normalized_label(value):
    if pd.isna(value):
        return UNKNOWN
    val = str(value).strip()
    return UNKNOWN if val.casefold() in UNKNOWN_LABELS else val


def market_columns(frame, level):
    """Create one mutually exclusive line classification for each reporting level."""
    x = frame.copy()
    x['market_level'] = level
    if level == 'sales_territory':
        x['market_key'] = x.territory_key.astype(str)
        x['market_name'] = x.sales_country + ' | ' + x.sales_region
    elif level == 'buyer_country':
        x['market_key'] = x.buyer_country_code + ' | ' + x.buyer_country
        x['market_name'] = x.buyer_country
    elif level == 'buyer_state':
        x['market_key'] = (x.buyer_country_code + ' | ' + x.buyer_country + ' | '
                           + x.buyer_state_code + ' | ' + x.buyer_state)
        x['market_name'] = x.buyer_country + ' | ' + x.buyer_state
    else:
        x['market_key'] = x[level]
        x['market_name'] = x[level]
    return x


def summarize(frame, keys, monetary=False, market=False):
    """Counts are distinct within each group; never add buyer/product memberships."""
    agg = dict(sales_lines=('line_number', 'size'),
               order_count=('order_number', 'nunique'),
               units_sold=('units_sold', 'sum'),
               active_buyers=('buyer_key', 'nunique'),
               active_products=('product_key', 'nunique'),
               first_order_date=('order_date', 'min'),
               last_order_date=('order_date', 'max'),
               observed_order_days=('order_date', 'nunique'),
               observed_months=('month', 'nunique'))
    if monetary:
        agg.update({c: (c, 'sum') for c in MONEY})
    out = frame.groupby(keys, as_index=False, dropna=False).agg(**agg)
    if market:
        identity = [k for k in keys if k not in MARKET]
        membership = frame[identity + ['order_number'] + MARKET].drop_duplicates()
        membership['split'] = membership.duplicated(identity + ['order_number'], keep=False)
        split = membership.groupby(keys, as_index=False).split.sum().rename(columns={'split': 'split_market_orders'})
        out = out.merge(split, on=keys, validate='one_to_one')
    return out


def money_export(frame):
    """Only monetary integer-tick fields are converted for CSV publication."""
    out = frame.copy()
    for c in out.columns:
        if c in MONEY or any(c == prefix + m for prefix in ('base_', 'comparison_', 'change_') for m in MONEY):
            out[c] = out[c].map(lambda x: format(Decimal(int(x)) / 10000, '.4f') if pd.notna(x) else '')
    return out


def analyze(raw, baseline):
    checks = []

    def check(group, name, actual, expected):
        checks.append(dict(group=group, check=name, actual=actual, expected=expected,
                           status='PASS' if actual == expected else 'FAIL'))

    def gate():
        bad = [c for c in checks if c['status'] == 'FAIL']
        if bad:
            REPORTS.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(checks).to_csv(REPORTS / '12_validation.csv', index=False)
            pd.DataFrame([{'validation_status': 'FAIL', 'validation_checks': len(checks),
                           'failed_checks': len(bad)}]).to_csv(REPORTS / '12_summary.csv', index=False)
            raise ValueError(f"Validation failed: {bad[0]}. See 12_validation.csv.")

    def reconcile(actual, expected, keys, cols, name, money=(), dates=()):
        check(name, 'actual duplicate keys', int(actual.duplicated(keys).sum()), 0)
        check(name, 'baseline duplicate keys', int(expected.duplicated(keys).sum()), 0)
        gate()
        joined = actual[keys + cols].merge(expected[keys + cols], on=keys, how='outer',
                                            suffixes=('_actual', '_expected'), indicator=True)
        check(name, 'unmatched groups', int(joined._merge.ne('both').sum()), 0)
        gate()
        for c in cols:
            a, b = joined[c + '_actual'], joined[c + '_expected']
            if c in money:
                b = b.map(ticks)
            if c in dates:
                a, b = pd.to_datetime(a), pd.to_datetime(b)
            check(name, c + ' mismatched groups', int(a.ne(b).sum()), 0)
        gate()

    s = raw.copy()
    s['order_date'] = pd.to_datetime(s.order_date, errors='coerce').dt.normalize()
    key_pairs = [('buyer_key', 'buyer_match_key'), ('currency_key', 'currency_match_key'),
                 ('territory_key', 'territory_match_key'), ('buyer_geography_key', 'geography_match_key'),
                 ('buyer_territory_key', 'buyer_territory_match_key')]
    required = ORDER + ['line_number', 'order_date', 'product_key', 'currency_code', 'units_sold'] + MONEY
    required += [name for pair in key_pairs for name in pair]
    check('source', 'nonempty extraction', len(s) > 0, True)
    check('source', 'required fields missing', int(s[required].isna().sum().sum()), 0)
    check('source', 'duplicate order lines', int(s.duplicated(ORDER + ['line_number']).sum()), 0)
    check('source', 'channels', set(s.sales_channel), {'Internet', 'Reseller'})
    check('source', 'positive integer order quantities', int((s.units_sold.le(0) | s.units_sold.mod(1).ne(0)).sum()), 0)
    for left, right in key_pairs:
        check('joins', left + ' unmatched or wrong', int(s[left].ne(s[right]).sum()), 0)
    gate()
    for c in MONEY:
        s[c] = s[c].map(ticks).astype('int64')
    check('source', 'gross profit arithmetic', int(s.gross_profit.ne(s.net_sales - s.product_cost).sum()), 0)
    check('source', 'negative recorded net sales', int(s.net_sales.lt(0).sum()), 0)
    check('source', 'order metadata conflicts', int(s.groupby(ORDER)[['buyer_key', 'currency_key', 'order_date']]
                                                   .nunique().gt(1).any(axis=1).sum()), 0)
    check('source', 'currency label conflicts', int(s.groupby('currency_key').currency_code.nunique().gt(1).sum()), 0)
    for col in ['sales_region', 'sales_country', 'sales_group', 'buyer_country_code',
                'buyer_country', 'buyer_state_code', 'buyer_state']:
        s[col] = s[col].map(normalized_label)
    check('joins', 'territory label conflicts', int(s.groupby('territory_key')[['sales_region', 'sales_country', 'sales_group']]
                                                   .nunique().gt(1).any(axis=1).sum()), 0)
    home_cols = ['buyer_geography_key', 'buyer_territory_key', 'buyer_country_code', 'buyer_country',
                 'buyer_state_code', 'buyer_state']
    check('joins', 'buyer dimension conflicts', int(s.groupby(BUYER)[home_cols].nunique().gt(1).any(axis=1).sum()), 0)
    check('joins', 'country code/name conflicts', int(s[s.buyer_country_code.ne(UNKNOWN) & s.buyer_country.ne(UNKNOWN)]
                                                     .groupby('buyer_country_code').buyer_country.nunique().gt(1).sum()), 0)
    gate()
    s['units_sold'] = s.units_sold.astype('int64')
    s['month'] = s.order_date.dt.to_period('M').astype(str)
    s['year'] = s.order_date.dt.year
    s['month_number'] = s.order_date.dt.month
    bounds = s.groupby('sales_channel').order_date.agg(['min', 'max'])
    lo, hi = bounds['min'].max(), bounds['max'].min()
    scopes = {'all_time': s, 'common_period': s[s.order_date.between(lo, hi)]}
    print('Reconciling Stage 05, 06, 10 and 11 baselines...')
    kpi, trend = baseline['kpi_summary'], baseline['trend_summary']
    lsum, rsum = baseline['lifecycle_summary'], baseline['rfm_summary']
    totals = {'sales_lines': len(s), 'units_sold': int(s.units_sold.sum())}
    unique_orders = len(s[ORDER].drop_duplicates())
    for name, summary, order_col in [('05', kpi, 'sales_orders_channel_grain'), ('06', trend, 'order_count'),
                                     ('10', rsum, 'channel_orders'), ('11', lsum, 'channel_orders')]:
        for c, val in totals.items():
            check('baseline ' + name, c, val, int(summary[c]))
        check('baseline ' + name, 'orders', unique_orders, int(summary[order_col]))
    check('baseline 05', 'common period lines', len(scopes['common_period']), int(kpi.common_period_sales_lines))
    for name, summary in [('05', kpi), ('06', trend)]:
        check('baseline ' + name, 'common start', lo.strftime('%Y-%m-%d'), str(summary.common_period_start))
        check('baseline ' + name, 'common end', hi.strftime('%Y-%m-%d'), str(summary.common_period_end))
        check('baseline ' + name, 'all-time start', s.order_date.min().strftime('%Y-%m-%d'), str(summary.all_time_start))
        check('baseline ' + name, 'all-time end', s.order_date.max().strftime('%Y-%m-%d'), str(summary.all_time_end))
    reference = (s.order_date.max() + pd.Timedelta(days=1)).strftime('%Y-%m-%d')
    for name, summary in [('10', rsum), ('11', lsum)]:
        check('baseline ' + name, 'reference date', reference, str(summary.reference_date))
    gate()
    rec_cols = COUNTS + MONEY + ['active_buyers', 'active_products', 'first_order_date', 'last_order_date', 'observed_order_days']
    for scope, data in scopes.items():
        reconcile(summarize(data, CHANNEL + CURRENCY, True),
                  baseline['kpi_all' if scope == 'all_time' else 'kpi_common'], CHANNEL + CURRENCY,
                  rec_cols, 'Stage 05 ' + scope, MONEY, ['first_order_date', 'last_order_date'])
    monthly_cols = COUNTS + ['first_order_date', 'last_order_date', 'observed_order_days']
    for monetary in (False, True):
        group = CHANNEL + (CURRENCY if monetary else [])
        actual = summarize(s, group + ['month'], monetary)
        expected = baseline['monthly_currency' if monetary else 'monthly_channel'].copy()
        expected = expected[expected.observation_status.eq('OBSERVED')].copy()
        expected['month'] = pd.to_datetime(expected.period_start).dt.to_period('M').astype(str)
        reconcile(actual, expected, group + ['month'], monthly_cols + (MONEY if monetary else []),
                  'Stage 06 monthly ' + ('currency' if monetary else 'channel'), MONEY if monetary else [],
                  ['first_order_date', 'last_order_date'])
    buyer_counts = summarize(s, BUYER)
    buyer_currency = summarize(s, BUYER + CURRENCY, True)
    buyer_date = ['first_order_date', 'last_order_date']
    reconcile(buyer_counts, baseline['lifecycle'], BUYER, COUNTS + buyer_date,
              'Stage 11 buyers', dates=buyer_date)
    reconcile(buyer_currency, baseline['rfm'], BUYER + CURRENCY,
              COUNTS + ['net_sales', 'product_cost', 'gross_profit'] + buyer_date,
              'Stage 10 buyer currency', ['net_sales', 'product_cost', 'gross_profit'], buyer_date)
    check('baseline 11', 'observed buyers', len(buyer_counts), int(lsum.observed_buyers))
    check('baseline 11', 'buyer currency groups', len(buyer_currency), int(lsum.buyer_currency_groups))
    check('baseline 10', 'buyer currency groups', len(buyer_currency), int(rsum.buyer_currency_groups))
    gate()

    print('Building geographic activity, profitability and attribution...')
    activity_list, profit_list, align_list, concentration_list = [], [], [], []
    for scope, data in scopes.items():
        for level in LEVELS:
            x = market_columns(data, level)
            a = summarize(x, CHANNEL + MARKET, market=True)
            a['unit_share_pct'] = 100 * a.units_sold / a.groupby(CHANNEL).units_sold.transform('sum')
            a['line_share_pct'] = 100 * a.sales_lines / a.groupby(CHANNEL).sales_lines.transform('sum')
            a['scope'] = scope
            activity_list.append(a)
            p = summarize(x, CHANNEL + CURRENCY + MARKET, monetary=True, market=True)
            p = ratio_columns(p)
            denom = p.groupby(CHANNEL + CURRENCY).net_sales.transform('sum')
            p['sales_share_pct'] = 100 * p.net_sales.div(denom.where(denom.gt(0)))
            p['amount_basis'] = BASIS
            p['scope'] = scope
            profit_list.append(p)
            for channel, g in a.groupby('sales_channel'):
                original = data[data.sales_channel.eq(channel)]
                check('activity rollup', f'{scope}/{level}/{channel} lines', int(g.sales_lines.sum()), len(original))
                check('activity rollup', f'{scope}/{level}/{channel} units', int(g.units_sold.sum()), int(original.units_sold.sum()))
                expected_orders = len(x.loc[x.sales_channel.eq(channel), ['order_number', 'market_key']].drop_duplicates())
                check('activity rollup', f'{scope}/{level}/{channel} order memberships', int(g.order_count.sum()), expected_orders)
            for identity, g in p.groupby(CHANNEL + CURRENCY):
                original = data[(data.sales_channel.eq(identity[0])) & data.currency_key.eq(identity[1])]
                for c in ADDITIVE:
                    expected = len(original) if c == 'sales_lines' else int(original[c].sum())
                    check('monetary rollup', f'{scope}/{level}/{identity}/{c}', int(g[c].sum()), expected)
        x = market_columns(data, 'sales_territory')
        x['territory_alignment'] = np.where(x.territory_key.eq(x.buyer_territory_key), 'SAME_KEY', 'DIFFERENT_KEY')
        known = x.sales_country.ne(UNKNOWN) & x.buyer_country.ne(UNKNOWN)
        x['country_alignment'] = np.where(~known, 'UNSPECIFIED',
            np.where(x.sales_country.str.casefold().eq(x.buyer_country.str.casefold()), 'SAME_NAME', 'DIFFERENT_NAME'))
        a = summarize(x, CHANNEL + ['territory_alignment', 'country_alignment'])
        a['scope'] = scope
        align_list.append(a)
        for channel, g in a.groupby('sales_channel'):
            check('alignment', f'{scope}/{channel} lines', int(g.sales_lines.sum()), int(data.sales_channel.eq(channel).sum()))
        # Concentration uses buyer totals within territory and recorded currency, not RFM scores.
        buyer_sales = x.groupby(CHANNEL + CURRENCY + MARKET + ['buyer_key'], as_index=False).net_sales.sum()
        for key, g in buyer_sales.groupby(CHANNEL + CURRENCY + MARKET):
            values = g.net_sales.sort_values(ascending=False).to_numpy()
            n, total = len(values), int(values.sum())
            top20 = max(1, math.ceil(n * .2))
            row = dict(zip(CHANNEL + CURRENCY + MARKET, key))
            row.update(scope=scope, active_buyers=n, net_sales=total,
                       top20_buyer_count=top20, top1_share_pct=percentage(int(values[:1].sum()), total),
                       top5_share_pct=percentage(int(values[:5].sum()), total),
                       top20_share_pct=percentage(int(values[:top20].sum()), total),
                       hhi=(float(np.square(values / total).sum() * 10000) if total > 0 else np.nan),
                       concentration_status='AVAILABLE' if total > 0 else 'ZERO_NET_SALES',
                       minimum_buyer_support=n >= MIN_CONCENTRATION_BUYERS, amount_basis=BASIS)
            concentration_list.append(row)
    activity = pd.concat(activity_list, ignore_index=True)
    profitability = pd.concat(profit_list, ignore_index=True)
    alignment = pd.concat(align_list, ignore_index=True)
    concentration = pd.DataFrame(concentration_list)
    territory_profit = profitability[profitability.market_level.eq('sales_territory')]
    reconcile(concentration, money_export(territory_profit), ['scope'] + CHANNEL + CURRENCY + MARKET,
              ['active_buyers', 'net_sales'], 'concentration reconciliation', ['net_sales'])
    check('concentration', 'share ordering violations', int((concentration.top1_share_pct.gt(concentration.top5_share_pct) |
           concentration.top1_share_pct.gt(concentration.top20_share_pct) | concentration.top5_share_pct.gt(100 + 1e-8) |
           concentration.top20_share_pct.gt(100 + 1e-8)).sum()), 0)
    gate()

    print('Analyzing matched-year geographic changes...')
    growth_frames = {}
    # Reuse the exact Stage 06 month sets; never select different months for different markets.
    for monetary in (False, True):
        key_columns = CHANNEL + (CURRENCY if monetary else [])
        previous = baseline['matched_currency' if monetary else 'matched_channel']
        # Reconstruct the parent month sets and full-bound rules from observed activity.
        observed_channel_months = set(zip(s.sales_channel, s.month))
        all_calendar = pd.period_range(lo, hi, freq='M')
        full_calendar = [m for m in all_calendar if m.start_time >= lo and m.end_time.normalize() <= hi]
        years_in_bounds = sorted({m.year for m in full_calendar})
        pairs = [(old, new) for old, new in zip(years_in_bounds, years_in_bounds[1:]) if new == old + 1]
        expected_groups = set(s[key_columns].itertuples(index=False, name=None))
        expected_rows = {(old, new) + group for old, new in pairs for group in expected_groups}
        actual_rows = set(previous[['base_year', 'comparison_year'] + key_columns].itertuples(index=False, name=None))
        check('matched scope', 'parent comparison group keys', actual_rows == expected_rows, True)
        check('matched scope', 'duplicate parent rows', len(previous), len(actual_rows))
        gate()
        all_market_bounds = {}
        for level in LEVELS:
            market_data = market_columns(s, level)
            market_keys = key_columns + MARKET
            all_market_bounds[level] = market_data.groupby(market_keys).order_date.agg(['min', 'max'])
        del market_data
        rows = []
        fields = COUNTS + (MONEY if monetary else [])
        for _, parent in previous.iterrows():
            channel = parent.sales_channel
            years = [int(parent.base_year), int(parent.comparison_year)]
            months = {int(m) for m in str(parent.matched_month_numbers).split(';') if m and m != 'nan'}
            check('matched scope', 'valid month numbers', months.issubset(set(range(1, 13))), True)
            check('matched scope', f'{channel}/{years}/{parent.get("currency_key", "ALL")} month count',
                  len(months), int(parent.matched_month_count))
            expected_months = {month for month in range(1, 13) if all(
                pd.Period(year=y, month=month, freq='M') in full_calendar
                and all((ch, f'{y}-{month:02d}') in observed_channel_months for ch in ('Internet', 'Reseller'))
                for y in years)}
            check('matched scope', 'exact calendar-month numbers', months == expected_months, True)
            parent_history = s[s.sales_channel.eq(channel)]
            if monetary:
                parent_history = parent_history[parent_history.currency_key.eq(parent.currency_key)]
            subset = parent_history[parent_history.month_number.isin(months) & parent_history.year.isin(years)]
            parent_month_counts = [subset[subset.year.eq(y)].month.nunique() for y in years]
            parent_lo, parent_hi = parent_history.order_date.min(), parent_history.order_date.max()
            full_parent_bounds = all(
                pd.Period(year=y, month=mo, freq='M').start_time >= parent_lo
                and pd.Period(year=y, month=mo, freq='M').end_time.normalize() <= parent_hi
                for y in years for mo in months)
            expected_status = ('NO_MATCHED_MONTHS' if not months else
                               'INCOMPLETE_GROUP_OBSERVATIONS' if any(n != len(months) for n in parent_month_counts) else
                               'PARTIAL_GROUP_BOUNDS' if not full_parent_bounds else 'AVAILABLE')
            check('matched scope', 'parent eligibility status', parent.comparison_status, expected_status)
            check('matched scope', 'base observed months', parent_month_counts[0], int(parent.base_observed_months))
            check('matched scope', 'comparison observed months', parent_month_counts[1], int(parent.comparison_observed_months))
            valid_parent = parent.comparison_status == 'AVAILABLE'
            if not months:
                continue
            for year, prefix in zip(years, ['base_', 'comparison_']):
                y = subset[subset.year.eq(year)]
                if valid_parent:
                    for col in fields:
                        val = len(y) if col == 'sales_lines' else y.order_number.nunique() if col == 'order_count' else int(y[col].sum())
                        exp = ticks(parent[prefix + col]) if col in MONEY else int(parent[prefix + col])
                        check('matched baseline', f'{channel}/{years}/{parent.get("currency_key", "ALL")}/{prefix}{col}', val, exp)
            if subset.empty:
                continue
            for level in LEVELS:
                x = market_columns(subset, level)
                a = summarize(x, key_columns + MARKET + ['year'], monetary, market=True)
                first = a[a.year.eq(years[0])].drop(columns='year')
                second = a[a.year.eq(years[1])].drop(columns='year')
                matched = first.merge(second, on=key_columns + MARKET, how='outer',
                                      suffixes=('_base', '_comparison'), indicator=True, validate='one_to_one')
                level_rows = []
                for _, r in matched.iterrows():
                    row = {k: r[k] for k in key_columns + MARKET}
                    bmonths = int(r.observed_months_base) if pd.notna(r.observed_months_base) else 0
                    cmonths = int(r.observed_months_comparison) if pd.notna(r.observed_months_comparison) else 0
                    market_bound = all_market_bounds[level].loc[tuple(row[k] for k in key_columns + MARKET)]
                    full_bound_counts = [
                        sum(pd.Period(year=y, month=mo, freq='M').start_time >= market_bound['min']
                            and pd.Period(year=y, month=mo, freq='M').end_time.normalize() <= market_bound['max']
                            for mo in months) for y in years]
                    full_bounds = all(n == len(months) for n in full_bound_counts)
                    eligible = valid_parent and bmonths == cmonths == len(months) and full_bounds
                    status = ('AVAILABLE' if eligible else 'PARENT_NOT_COMPARABLE' if not valid_parent
                              else 'NO_BASE_OBSERVATION' if bmonths == 0 else 'NO_COMPARISON_OBSERVATION' if cmonths == 0
                              else 'INCOMPLETE_MARKET_OBSERVATIONS' if bmonths != len(months) or cmonths != len(months)
                              else 'PARTIAL_MARKET_BOUNDS')
                    row.update(base_year=years[0], comparison_year=years[1],
                               matched_month_numbers=';'.join(f'{m:02d}' for m in sorted(months)),
                               matched_month_count=len(months), base_observed_months=bmonths,
                               comparison_observed_months=cmonths,
                               base_full_bound_months=full_bound_counts[0],
                               comparison_full_bound_months=full_bound_counts[1],
                               base_split_market_orders=int(r.split_market_orders_base) if pd.notna(r.split_market_orders_base) else 0,
                               comparison_split_market_orders=int(r.split_market_orders_comparison) if pd.notna(r.split_market_orders_comparison) else 0,
                               comparison_status=status,
                               parent_comparison_status=parent.comparison_status)
                    for c in fields:
                        b = int(r[c + '_base']) if pd.notna(r[c + '_base']) else 0
                        a2 = int(r[c + '_comparison']) if pd.notna(r[c + '_comparison']) else 0
                        row['base_' + c], row['comparison_' + c], row['change_' + c] = b, a2, a2 - b
                    for c in ('units_sold', 'order_count') + (('net_sales',) if monetary else ()):
                        row[c + '_change_pct'] = percentage(row['change_' + c], row['base_' + c]) if eligible else np.nan
                    if monetary:
                        bm = percentage(row['base_gross_profit'], row['base_net_sales']) if bmonths else np.nan
                        cm = percentage(row['comparison_gross_profit'], row['comparison_net_sales']) if cmonths else np.nan
                        row.update(base_gross_margin_pct=bm, comparison_gross_margin_pct=cm,
                                   gross_margin_change_pp=cm-bm if eligible else np.nan, amount_basis=BASIS)
                    level_rows.append(row)
                for c in ['sales_lines', 'units_sold'] + (MONEY if monetary else []):
                    z = sum(r['change_' + c] for r in level_rows)
                    b, a2 = subset[subset.year.eq(years[0])], subset[subset.year.eq(years[1])]
                    expected = len(a2)-len(b) if c == 'sales_lines' else int(a2[c].sum()) - int(b[c].sum())
                    check('matched rollup', f'{channel}/{years}/{parent.get("currency_key", "ALL")}/{level}/{c}', z, expected)
                total_change = sum(r['change_units_sold'] for r in level_rows)
                for row in level_rows:
                    row['unit_change_contribution_pct'] = 100 * row['change_units_sold'] / total_change if valid_parent and total_change != 0 else np.nan
                rows.extend(level_rows)
        growth = pd.DataFrame(rows)
        if not growth.empty:
            check('matched output', 'growth rates on ineligible rows',
                  int(growth.loc[growth.comparison_status.ne('AVAILABLE'), 'units_sold_change_pct'].notna().sum()), 0)
        growth_frames[monetary] = growth
    gate()

    print('Profiling buyer geography and Stage 10 segments...')
    home = market_columns(s.drop_duplicates(BUYER), 'buyer_country')[BUYER + MARKET]
    lifecycle = baseline['lifecycle'].merge(home, on=BUYER, validate='one_to_one')
    profiles = []
    for identity, g in lifecycle.groupby(CHANNEL + MARKET):
        n = len(g)
        row = dict(zip(CHANNEL + MARKET, identity))
        repeat = int(g.order_count.gt(1).sum())
        eligible180 = int(g.repeat_180d.notna().sum())
        repeats180 = int(g.repeat_180d.sum())
        eligible365 = int(g.repeat_365d.notna().sum())
        repeats365 = int(g.repeat_365d.sum())
        row.update(observed_buyers=n, sales_lines=int(g.sales_lines.sum()), order_count=int(g.order_count.sum()),
                   units_sold=int(g.units_sold.sum()), repeat_buyers=repeat, repeat_rate_pct=percentage(repeat,n),
                   median_days_to_second_observed=g.days_to_second_order.median(),
                   eligible_180d_buyers=eligible180, repeat_180d_buyers=repeats180,
                   repeat_180d_rate_pct=percentage(repeats180,eligible180),
                   eligible_365d_buyers=eligible365, repeat_365d_buyers=repeats365,
                   repeat_365d_rate_pct=percentage(repeats365,eligible365),
                   buyers_inactive_90d=int(g.days_since_last_at_channel_end.ge(90).sum()),
                   inactivity_90d_pct=percentage(int(g.days_since_last_at_channel_end.ge(90).sum()),n),
                   buyers_with_reactivation=int(g.observed_reactivation_events.gt(0).sum()))
        profiles.append(row)
    profile = pd.DataFrame(profiles)
    for channel, g in profile.groupby('sales_channel'):
        b = lifecycle[lifecycle.sales_channel.eq(channel)]
        for col, expected in {
            'observed_buyers': len(b), 'order_count': int(b.order_count.sum()),
            'repeat_buyers': int(b.order_count.gt(1).sum()), 'eligible_180d_buyers': int(b.repeat_180d.notna().sum()),
            'repeat_180d_buyers': int(b.repeat_180d.sum()), 'eligible_365d_buyers': int(b.repeat_365d.notna().sum()),
            'repeat_365d_buyers': int(b.repeat_365d.sum())}.items():
            check('buyer profile', f'{channel}/{col}', int(g[col].sum()), expected)
    rfm = baseline['rfm'].merge(home, on=BUYER, validate='many_to_one')
    for c in ['net_sales', 'product_cost', 'gross_profit']:
        rfm[c] = rfm[c].map(ticks)
    segments = rfm.groupby(CHANNEL + CURRENCY + MARKET + ['segment', 'score_status'], dropna=False, as_index=False).agg(
        buyer_profiles=('buyer_key', 'size'), order_count=('order_count', 'sum'), units_sold=('units_sold', 'sum'),
        net_sales=('net_sales', 'sum'), product_cost=('product_cost', 'sum'), gross_profit=('gross_profit', 'sum'))
    segments['buyer_share_pct'] = 100 * segments.buyer_profiles / segments.groupby(CHANNEL + CURRENCY + MARKET).buyer_profiles.transform('sum')
    segments['gross_margin_pct'] = 100 * segments.gross_profit.div(segments.net_sales.where(segments.net_sales.gt(0)))
    segments['amount_basis'] = BASIS
    check('geographic segments', 'profile count', int(segments.buyer_profiles.sum()), len(rfm))
    for ident, g in segments.groupby(CHANNEL + CURRENCY):
        b = rfm[rfm.sales_channel.eq(ident[0]) & rfm.currency_key.eq(ident[1])]
        for c in ['order_count', 'units_sold', 'net_sales', 'product_cost', 'gross_profit']:
            check('geographic segments', f'{ident}/{c}', int(g[c].sum()), int(b[c].sum()))
    # Transparent review flags, not predictions or a market opportunity score.
    review = territory_profit[territory_profit.scope.eq('common_period')].merge(
        concentration[['scope'] + CHANNEL + CURRENCY + MARKET + ['top5_share_pct', 'minimum_buyer_support']],
        on=['scope'] + CHANNEL + CURRENCY + MARKET, validate='one_to_one')
    review = review[['scope'] + CHANNEL + CURRENCY + MARKET + ['sales_lines', 'order_count', 'units_sold',
        'active_buyers', 'net_sales', 'gross_profit', 'gross_margin_pct', 'top5_share_pct', 'minimum_buyer_support']].copy()
    review['profit_review'] = np.select([review.gross_profit.lt(0), review.net_sales.le(0),
        review.gross_margin_pct.lt(LOW_MARGIN_PCT)], ['NEGATIVE_GROSS_PROFIT', 'NO_POSITIVE_NET_SALES', 'LOW_MARGIN'],
        default='NO_MARGIN_FLAG')
    review['concentration_review'] = np.select([~review.minimum_buyer_support, review.top5_share_pct.isna(),
        review.top5_share_pct.ge(CONCENTRATION_TOP5_PCT)], ['LOW_BUYER_SUPPORT', 'UNAVAILABLE', 'HIGH_TOP5_SHARE'],
        default='NO_CONCENTRATION_FLAG')
    review['low_margin_threshold_pct'] = LOW_MARGIN_PCT
    review['top5_threshold_pct'] = CONCENTRATION_TOP5_PCT
    review['minimum_concentration_buyers'] = MIN_CONCENTRATION_BUYERS
    review['amount_basis'] = BASIS
    check('review', 'territory currency rows', len(review), int(territory_profit.scope.eq('common_period').sum()))
    for name, frame, grain in [
        ('activity', activity, ['scope'] + CHANNEL + MARKET),
        ('profitability', profitability, ['scope'] + CHANNEL + CURRENCY + MARKET),
        ('alignment', alignment, ['scope'] + CHANNEL + ['territory_alignment', 'country_alignment']),
        ('concentration', concentration, ['scope'] + CHANNEL + CURRENCY + MARKET),
        ('buyer country', profile, CHANNEL + MARKET),
        ('segments', segments, CHANNEL + CURRENCY + MARKET + ['segment', 'score_status']),
    ]:
        check('report grain', name + ' duplicate rows', int(frame.duplicated(grain).sum()), 0)
    for monetary, frame in growth_frames.items():
        if not frame.empty:
            check('report grain', f'growth {monetary} duplicate rows', int(frame.duplicated(
                  ['base_year', 'comparison_year'] + CHANNEL + (CURRENCY if monetary else []) + MARKET).sum()), 0)
    gate()
    summary = pd.DataFrame([dict(
        database=DATABASE, reference_date=reference, sales_lines=len(s), channel_orders=unique_orders,
        units_sold=int(s.units_sold.sum()), observed_buyers=len(buyer_counts), buyer_currency_groups=len(buyer_currency),
        observed_sales_territories=s.territory_key.nunique(), observed_sales_country_groups=s.sales_country.nunique(),
        observed_known_sales_countries=s.loc[s.sales_country.ne(UNKNOWN), 'sales_country'].nunique(),
        observed_buyer_country_groups=len(home[MARKET].drop_duplicates()),
        common_period_start=lo.strftime('%Y-%m-%d'), common_period_end=hi.strftime('%Y-%m-%d'),
        common_period_sales_lines=len(scopes['common_period']),
        multi_territory_orders=int(s.groupby(ORDER).territory_key.nunique().gt(1).sum()),
        multi_territory_buyers=int(s.groupby(BUYER).territory_key.nunique().gt(1).sum()),
        territory_mismatch_lines=int(s.territory_key.ne(s.buyer_territory_key).sum()),
        validation_checks=len(checks), failed_checks=0, validation_status='PASS', currency_conversion='NOT_APPLIED')])
    return {
        '12_market_activity': activity,
        '12_market_profitability': money_export(profitability),
        '12_geography_alignment': alignment,
        '12_market_growth': growth_frames[False],
        '12_market_currency_growth': money_export(growth_frames[True]),
        '12_territory_concentration': money_export(concentration),
        '12_buyer_country_profile': profile,
        '12_buyer_country_segments': money_export(segments),
        '12_market_review': money_export(review),
        '12_validation': pd.DataFrame(checks),
        '12_summary': summary,
    }


def main():
    print('Stage 12 - Sales Territory & Geographic Performance Analysis')
    REPORTS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{'validation_status': 'NOT_VALIDATED'}]).to_csv(REPORTS / '12_summary.csv', index=False)
    baseline = load_baselines()
    print('Reading SQL Server sales and geography dimensions...')
    reports = analyze(load_sales(), baseline)
    for name, frame in reports.items():
        if name != '12_summary':
            frame.to_csv(REPORTS / (name + '.csv'), index=False, float_format='%.6f')
            print('Saved:', name + '.csv')
    reports['12_summary'].to_csv(REPORTS / '12_summary.csv', index=False)
    print('Saved: 12_summary.csv')
    print(f"Overall status: PASS | {len(reports['12_validation']):,} checks")
    print('No source data or SQL Server tables modified.')


if __name__ == '__main__':
    main()
