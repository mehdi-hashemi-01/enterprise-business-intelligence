from pathlib import Path
from decimal import Decimal
import math

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / 'reports' / 'tables'
SQL = ROOT / 'sql'
SERVER = r'DESKTOP-3BQLPR5'
DATABASE = 'EnterpriseBI_Portfolio'
ODBC_DRIVER = 'ODBC Driver 18 for SQL Server'
TRUST_SERVER_CERTIFICATE = True
MIN_SCORE_GROUP = 30
GROUP = ['sales_channel', 'currency_key', 'currency_code']
BUYER = ['sales_channel', 'buyer_key']
AMOUNTS = ['net_sales', 'product_cost', 'gross_profit']
METRICS = ['sales_lines', 'order_count', 'units_sold'] + AMOUNTS


def query(connection, filename):
    cursor = connection.cursor()
    try:
        cursor.execute((SQL / filename).read_text(encoding='utf-8'))
        columns = [column[0] for column in cursor.description]
        return pd.DataFrame.from_records([tuple(row) for row in cursor.fetchall()], columns=columns)
    finally:
        cursor.close()


def load_data():
    import pyodbc
    trust = 'yes' if TRUST_SERVER_CERTIFICATE else 'no'
    connection_string = (f'DRIVER={{{ODBC_DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};'
                         f'Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate={trust};')
    connection = pyodbc.connect(connection_string, timeout=15, autocommit=True)
    try:
        print('Reading sales lines...')
        sales = query(connection, '10_customer_sales.sql')
        print('Reading buyer dimensions...')
        buyers = query(connection, '10_buyer_dimensions.sql')
    finally:
        connection.close()
    return sales, buyers


def score(values, higher_is_better=True):
    # Midranks keep ties together, even when many customers have one order.
    ranks = values.rank(method='average', ascending=higher_is_better)
    return np.ceil(5 * (ranks - 0.5) / len(values)).clip(1, 5).astype(int)


def classify(frame):
    r, f, m = (frame[column].astype(int) for column in ['r_score', 'f_score', 'm_score'])
    repeat = frame['order_count'] > 1
    return np.select([
        (r >= 4) & (f >= 4) & (m >= 4) & repeat,
        (r >= 3) & (f >= 4) & repeat,
        (r >= 4) & ~repeat,
        (r <= 2) & (f >= 3) & repeat,
        m >= 4,
        r <= 2,
    ], ['Champions', 'Loyal Customers', 'Recent One-time Buyers', 'At Risk',
        'High Value', 'Inactive'], default='Regular Customers')


def ratio(numerator, denominator):
    return numerator.div(denominator.where(denominator > 0))


def to_scaled(value):
    return int(Decimal(str(value)) * 10000)


def analyze(sales, buyers, baseline):
    checks = []

    def check(label, actual, expected, group=''):
        checks.append({'group': group, 'check': label, 'expected': expected,
                       'actual': actual, 'status': 'PASS' if actual == expected else 'FAIL'})

    def gate():
        failures = [row for row in checks if row['status'] == 'FAIL']
        if failures:
            REPORTS.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(checks).to_csv(REPORTS / '10_validation.csv', index=False)
            raise ValueError(f"Validation failed: {failures[0]}. See 10_validation.csv; do not use old results.")

    sales = sales.copy()
    buyers = buyers.copy()
    sales['order_date'] = pd.to_datetime(sales['order_date'], errors='coerce').dt.normalize()
    required = GROUP + ['buyer_key', 'order_number', 'line_number', 'order_date', 'units_sold'] + AMOUNTS
    check('required sales nulls', int(sales[required].isna().sum().sum()), 0)
    check('duplicate sales line keys', int(sales.duplicated(['sales_channel', 'order_number', 'line_number']).sum()), 0)
    check('unexpected channels', int((~sales.sales_channel.isin(['Internet', 'Reseller'])).sum()), 0)
    check('nonpositive quantities', int((sales.units_sold <= 0).sum()), 0)
    check('negative sales or cost', int(((sales.net_sales < 0) | (sales.product_cost < 0)).sum()), 0)
    check('line gross profit identity', int((sales.net_sales - sales.product_cost != sales.gross_profit).sum()), 0)
    check('missing master keys', int(buyers[BUYER].isna().sum().sum()), 0)
    check('duplicate master keys', int(buyers.duplicated(BUYER).sum()), 0)
    check('sales rows present', int(len(sales) > 0), 1)
    gate()
    sales['buyer_key'] = sales.buyer_key.astype('int64')
    buyers['buyer_key'] = buyers.buyer_key.astype('int64')
    # Verify an order belongs to exactly one buyer, date and recorded currency.
    order_keys = ['sales_channel', 'order_number']
    order_meta = sales.groupby(order_keys)[['buyer_key', 'currency_key', 'currency_code', 'order_date']].nunique()
    check('orders with conflicting identity or date', int((order_meta > 1).any(axis=1).sum()), 0)
    check('currency keys with conflicting codes', int((sales.groupby('currency_key').currency_code.nunique() != 1).sum()), 0)
    matched = sales[BUYER].merge(buyers[BUYER], on=BUYER, how='left', indicator=True, validate='many_to_one')
    check('unmatched sales buyer keys', int((matched._merge != 'both').sum()), 0)
    gate()
    reference = sales.order_date.max() + pd.Timedelta(days=1)
    print('Historical reference date:', reference.date())
    # Reconcile both recorded currency groups and unique channel-order counts.
    orders = sales.groupby(GROUP + ['buyer_key', 'order_number', 'order_date'], as_index=False).agg(
        sales_lines=('line_number', 'size'), units_sold=('units_sold', 'sum'),
        net_sales=('net_sales', 'sum'), product_cost=('product_cost', 'sum'), gross_profit=('gross_profit', 'sum'))
    orders['order_count'] = 1
    actual = orders.groupby(GROUP, as_index=False).agg(**{m: (m, 'sum') for m in METRICS},
                                                         active_buyers=('buyer_key', 'nunique'),
                                                         first_order_date=('order_date', 'min'), last_order_date=('order_date', 'max'))
    check('duplicate baseline groups', int(baseline.duplicated(GROUP).sum()), 0)
    gate()
    combined = baseline.merge(actual, on=GROUP, how='outer', suffixes=('_expected', '_actual'), indicator=True)
    check('baseline group coverage', int((combined._merge != 'both').sum()), 0)
    gate()
    for _, row in combined.iterrows():
        group = f"{row.sales_channel}/{row.currency_code}[{row.currency_key}]"
        for metric in METRICS + ['active_buyers']:
            expected = row[metric + '_expected']
            expected = to_scaled(expected) if metric in AMOUNTS else int(expected)
            check('baseline ' + metric, int(row[metric + '_actual']), expected, group)
        for metric in ['first_order_date', 'last_order_date']:
            check('baseline ' + metric, str(pd.Timestamp(row[metric + '_actual']).date()),
                  str(pd.Timestamp(row[metric + '_expected']).date()), group)
    gate()

    def buyer_metrics(keys, metrics=METRICS):
        result = orders.groupby(keys, as_index=False).agg(
            **{m: (m, 'sum') for m in metrics},
            first_order_date=('order_date', 'min'), last_order_date=('order_date', 'max'))
        result['recency_days'] = (reference - result.last_order_date).dt.days
        result['repeat_buyer'] = result.order_count > 1
        return result

    rfm = buyer_metrics(GROUP + ['buyer_key'])
    rfm['reference_date'] = reference.date().isoformat()
    rfm['gross_margin_pct'] = 100 * ratio(rfm.gross_profit, rfm.net_sales)
    rfm['avg_order_value'] = ratio(rfm.net_sales, rfm.order_count) / 10000
    rfm['loss_making'] = rfm.gross_profit < 0
    rfm['r_score'] = pd.Series(pd.NA, index=rfm.index, dtype='Int64')
    rfm['f_score'] = rfm.r_score.copy()
    rfm['m_score'] = rfm.r_score.copy()
    rfm['segment'] = 'Insufficient group size'
    for keys, group in rfm.groupby(GROUP):
        if len(group) < MIN_SCORE_GROUP:
            continue
        for column, metric, higher in [('r_score', 'recency_days', False), ('f_score', 'order_count', True), ('m_score', 'net_sales', True)]:
            rfm.loc[group.index, column] = score(group[metric], higher)
        rfm.loc[group.index, 'segment'] = classify(rfm.loc[group.index])
    rfm['rfm_score'] = (rfm.r_score.astype('string') + rfm.f_score.astype('string') + rfm.m_score.astype('string'))
    rfm['score_status'] = np.where(rfm.r_score.isna(), 'INSUFFICIENT_GROUP', 'AVAILABLE')
    # Channel-wide behavior is safe to combine across currency keys; money is not.
    behavior = buyer_metrics(BUYER, ['sales_lines', 'order_count', 'units_sold'])
    currency_counts = orders.groupby(BUYER).currency_key.nunique().rename('recorded_currency_count').reset_index()
    behavior = behavior.merge(currency_counts, on=BUYER, validate='one_to_one')
    behavior['reference_date'] = reference.date().isoformat()
    coverage = buyers.merge(behavior[BUYER + ['order_count', 'recorded_currency_count']], on=BUYER, how='left', validate='one_to_one')
    coverage['has_observed_orders'] = coverage.order_count.notna()
    coverage['repeat_buyer'] = coverage.order_count.fillna(0) > 1
    coverage['multiple_currency_keys'] = coverage.recorded_currency_count.fillna(0) > 1
    coverage_rows = []
    for channel, group in coverage.groupby('sales_channel'):
        ids = group.alternate_key.astype('string').str.strip()
        ids = ids[ids.notna() & ids.ne('')]
        active = int(group.has_observed_orders.sum())
        coverage_rows.append({'sales_channel': channel, 'master_buyers': len(group), 'observed_buyers': active,
                              'buyers_without_observed_orders': len(group) - active,
                              'repeat_buyers': int(group.repeat_buyer.sum()), 'one_order_buyers': active - int(group.repeat_buyer.sum()),
                              'multi_currency_buyers': int(group.multiple_currency_keys.sum()),
                              'missing_alternate_keys': len(group) - len(ids), 'repeated_alternate_key_rows': int(ids.duplicated(keep=False).sum())})
    coverage_report = pd.DataFrame(coverage_rows)

    def summarize(keys):
        out = rfm.groupby(keys, as_index=False).agg(
            buyer_count=('buyer_key', 'size'), repeat_buyers=('repeat_buyer', 'sum'),
            loss_buyers=('loss_making', 'sum'), median_recency_days=('recency_days', 'median'),
            median_frequency=('order_count', 'median'), median_monetary=('net_sales', 'median'),
            **{m: (m, 'sum') for m in METRICS})
        out['gross_margin_pct'] = 100 * ratio(out.gross_profit, out.net_sales)
        out['repeat_buyer_pct'] = 100 * ratio(out.repeat_buyers, out.buyer_count)
        return out

    groups = summarize(GROUP)
    segments = summarize(GROUP + ['segment'])
    segments = segments.merge(groups[GROUP + ['buyer_count', 'net_sales']].rename(columns={'buyer_count': 'group_buyers', 'net_sales': 'group_sales'}), on=GROUP, validate='many_to_one')
    segments['buyer_share_pct'] = 100 * ratio(segments.buyer_count, segments.group_buyers)
    segments['sales_share_pct'] = 100 * ratio(segments.net_sales, segments.group_sales)
    segments = segments.drop(columns=['group_sales', 'group_buyers'])
    readiness = rfm.groupby(GROUP, as_index=False).agg(buyers=('buyer_key', 'size'), first_order_date=('first_order_date', 'min'),
                                                       last_order_date=('last_order_date', 'max'), unique_recency=('recency_days', 'nunique'),
                                                       unique_frequency=('order_count', 'nunique'), unique_monetary=('net_sales', 'nunique'),
                                                       r_levels=('r_score', 'nunique'), f_levels=('f_score', 'nunique'), m_levels=('m_score', 'nunique'))
    readiness['days_since_group_last_order'] = (reference - readiness.last_order_date).dt.days
    readiness['score_status'] = np.where(readiness.buyers >= MIN_SCORE_GROUP, 'AVAILABLE', 'INSUFFICIENT_GROUP')
    concentration = []
    for keys, group in rfm.groupby(GROUP):
        ranked = group.sort_values(['net_sales', 'buyer_key'], ascending=[False, True])
        for fraction in [0.01, 0.05, 0.10, 0.20]:
            count = math.ceil(len(ranked) * fraction)
            top = ranked.head(count)
            total_sales = ranked.net_sales.sum()
            concentration.append(dict(zip(GROUP, keys)) | {'top_buyer_pct': 100 * fraction, 'selected_buyers': count,
                'total_buyers': len(ranked), 'actual_buyer_share_pct': 100 * count / len(ranked),
                'top_net_sales': int(top.net_sales.sum()), 'total_net_sales': int(total_sales),
                'top_sales_share_pct': 100 * top.net_sales.sum() / total_sales if total_sales > 0 else np.nan})
    concentration = pd.DataFrame(concentration)

    # Demographic counts describe master attributes, not customer history at purchase.
    demographics = rfm[GROUP + ['buyer_key', 'segment']].merge(buyers, on=BUYER, validate='many_to_one')
    birth = pd.to_datetime(demographics.birth_date, errors='coerce')
    age = reference.year - birth.dt.year - ((birth.dt.month > reference.month) | ((birth.dt.month == reference.month) & (birth.dt.day > reference.day))).astype(int)
    age = age.where(age.between(0, 120))
    demographics['age_band'] = pd.cut(age, bins=[0, 25, 35, 45, 55, 65, 121], right=False,
                                      labels=['Under 25', '25–34', '35–44', '45–54', '55–64', '65+']).astype('string')
    demographic_reports = []
    for channel, attributes in [('Internet', ['age_band', 'gender', 'marital_status', 'education', 'occupation']), ('Reseller', ['business_type'])]:
        subset = demographics[demographics.sales_channel == channel]
        for attribute in attributes:
            values = subset[attribute].astype('string').str.strip().replace('', pd.NA).fillna('Unknown')
            counts = subset.assign(value=values).groupby(GROUP + ['segment', 'value'], as_index=False).size().rename(columns={'size': 'buyer_count'})
            counts['attribute'] = attribute
            counts['share_within_segment_pct'] = 100 * counts.buyer_count / counts.groupby(GROUP + ['segment']).buyer_count.transform('sum')
            demographic_reports.append(counts)
    demographic_report = pd.concat(demographic_reports, ignore_index=True)
    # Reconcile buyer and segment rollups to the validated source groups.
    for keys, group in rfm.groupby(GROUP):
        mask = (actual[GROUP] == pd.Series(keys, index=GROUP)).all(axis=1)
        source = actual.loc[mask].iloc[0]
        seg = segments.loc[(segments[GROUP] == pd.Series(keys, index=GROUP)).all(axis=1)]
        label = f'{keys[0]}/{keys[2]}[{keys[1]}]'
        check('buyer grain unique', int(group.buyer_key.nunique()), len(group), label)
        check('active buyer count', len(group), int(source.active_buyers), label)
        check('segment buyer count', int(seg.buyer_count.sum()), len(group), label)
        for metric in METRICS:
            check('buyer total ' + metric, int(group[metric].sum()), int(source[metric]), label)
            check('segment total ' + metric, int(seg[metric].sum()), int(source[metric]), label)
        for column, metric in [('r_score', 'recency_days'), ('f_score', 'order_count'), ('m_score', 'net_sales')]:
            if len(group) >= MIN_SCORE_GROUP:
                check(column + ' range', int(group[column].between(1, 5).sum()), len(group), label)
                check(column + ' tied values', int((group.groupby(metric)[column].nunique() > 1).sum()), 0, label)
            else:
                check(column + ' withheld', int(group[column].notna().sum()), 0, label)
        demo = demographic_report.loc[(demographic_report[GROUP] == pd.Series(keys, index=GROUP)).all(axis=1)]
        for attribute, counts in demo.groupby('attribute'):
            check('demographic coverage ' + attribute, int(counts.buyer_count.sum()), len(group), label)
    for channel, group in behavior.groupby('sales_channel'):
        check('channel orders', int(group.order_count.sum()), int(orders.loc[orders.sales_channel == channel, 'order_count'].sum()), channel)
        check('channel units', int(group.units_sold.sum()), int(orders.loc[orders.sales_channel == channel, 'units_sold'].sum()), channel)
    gate()
    summary = pd.DataFrame([{'reference_date': reference.date().isoformat(), 'sales_lines': len(sales),
                            'channel_orders': len(orders), 'units_sold': int(sales.units_sold.sum()),
                            'observed_internet_buyers': int((behavior.sales_channel == 'Internet').sum()),
                            'observed_resellers': int((behavior.sales_channel == 'Reseller').sum()),
                            'buyer_currency_groups': len(rfm), 'scored_buyer_currency_groups': int(rfm.r_score.notna().sum()),
                            'currency_channel_groups': len(groups), 'minimum_score_group': MIN_SCORE_GROUP,
                            'validation_checks': len(checks), 'failed_checks': 0, 'validation_status': 'PASS', 'currency_conversion': 'NOT_APPLIED'}])
    # Restore the recorded four-decimal amount scale only for published reports.
    reports = {'10_customer_rfm': rfm, '10_buyer_behavior': behavior, '10_buyer_coverage': coverage_report,
               '10_segment_summary': segments, '10_currency_group_summary': groups, '10_rfm_readiness': readiness,
               '10_customer_concentration': concentration, '10_demographic_profile': demographic_report,
               '10_summary': summary, '10_validation': pd.DataFrame(checks)}
    for frame in reports.values():
        for column in AMOUNTS + ['median_monetary', 'top_net_sales', 'total_net_sales']:
            if column in frame:
                frame[column] = frame[column] / 10000
    return reports


def main():
    print('Stage 10 - Customer Segmentation & RFM Analysis')
    REPORTS.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{'validation_status': 'NOT_VALIDATED'}]).to_csv(REPORTS / '10_summary.csv', index=False)
    baseline = pd.read_csv(REPORTS / '05_sales_kpis_all_time.csv', dtype={m: 'string' for m in AMOUNTS})
    status = pd.read_csv(REPORTS / '05_kpi_summary.csv')
    if len(status) != 1 or status.iloc[0].validation_status != 'PASS':
        raise ValueError('Stage 05 must pass before Stage 10.')
    if str(status.iloc[0].database).casefold() != DATABASE.casefold():
        raise ValueError('Database differs from the validated Stage 05 database.')
    sales, buyers = load_data()
    reports = analyze(sales, buyers, baseline)
    for name in [n for n in reports if n != '10_summary'] + ['10_summary']:
        reports[name].to_csv(REPORTS / (name + '.csv'), index=False, float_format='%.6f')
        print('Saved:', name + '.csv')
    print(reports['10_summary'].to_string(index=False))
    print('Overall status: PASS')


if __name__ == '__main__':
    main()
