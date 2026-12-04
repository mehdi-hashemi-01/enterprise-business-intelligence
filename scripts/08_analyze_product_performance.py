from pathlib import Path
from decimal import Decimal

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / 'reports' / 'tables'
SQL_FILE = ROOT / 'sql' / '08_product_sales.sql'

SERVER = r'DESKTOP-3BQLPR5'
DATABASE = 'EnterpriseBI_Portfolio'
ODBC_DRIVER = 'ODBC Driver 18 for SQL Server'
TRUST_SERVER_CERTIFICATE = True

GROUP = ['sales_channel', 'currency_key', 'currency_code']
MONEY = ['extended_amount', 'discount_amount', 'net_sales', 'product_cost', 'gross_profit']
ADDITIVE = ['sales_lines', 'units_sold'] + MONEY
BASE_YEAR = 2012
COMPARE_YEAR = 2013
MONTHS = list(range(1, 11))


def read_report(name):
    path = REPORT_DIR / name
    if not path.exists():
        raise FileNotFoundError(f'Missing previous stage report: {path}')
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def read_sales():
    import pyodbc

    trust = 'yes' if TRUST_SERVER_CERTIFICATE else 'no'
    connection_string = (f'DRIVER={{{ODBC_DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};'
                         f'Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate={trust};')
    connection = pyodbc.connect(connection_string, timeout=15)
    try:
        cursor = connection.cursor()
        cursor.execute(SQL_FILE.read_text(encoding='utf-8'))
        columns = [column[0] for column in cursor.description]
        return pd.DataFrame.from_records([tuple(row) for row in cursor.fetchall()], columns=columns)
    finally:
        connection.close()


def check(checks, name, actual, expected):
    checks.append({'check': name, 'actual': actual, 'expected': expected,
                   'status': 'PASS' if actual == expected else 'FAIL'})


def stop_on_failure(checks):
    failed = [row for row in checks if row['status'] == 'FAIL']
    if failed:
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(checks).to_csv(REPORT_DIR / '08_validation.csv', index=False)
        raise RuntimeError(f"{len(failed)} checks failed. See 08_validation.csv. Results not published.")


def prepare_sales(sales, checks):
    sales = sales.copy()
    sales['order_date'] = pd.to_datetime(sales['order_date'], errors='raise')
    required = GROUP + ['order_number', 'line_number', 'order_date', 'product_key', 'matched_product_key', 'units_sold'] + MONEY
    check(checks, 'required null fields', int(sales[required].isna().sum().sum()), 0)
    check(checks, 'duplicate channel order lines', int(sales.duplicated(['sales_channel', 'order_number', 'line_number']).sum()), 0)
    check(checks, 'unmatched product keys', int((sales['matched_product_key'] != sales['product_key']).sum()), 0)
    stop_on_failure(checks)
    for col in ['units_sold'] + MONEY + ['currency_key', 'product_key']:
        sales[col] = pd.to_numeric(sales[col], errors='raise').astype('int64')
    check(checks, 'nonpositive quantities', int((sales['units_sold'] <= 0).sum()), 0)
    check(checks, 'negative net sales', int((sales['net_sales'] < 0).sum()), 0)
    check(checks, 'gross profit arithmetic', int((sales['net_sales'] - sales['product_cost'] != sales['gross_profit']).sum()), 0)
    # The source amounts may differ by one ten-thousandth due to rounding.
    check(checks, 'net sales arithmetic outside 0.0001 tolerance', int(((sales['extended_amount'] - sales['discount_amount'] - sales['net_sales']).abs() > 1).sum()), 0)
    stop_on_failure(checks)
    for col in ['product_name', 'category', 'subcategory']:
        sales[col] = sales[col].fillna('Unclassified').astype(str)
    code = sales['product_code'].fillna('').astype(str).str.strip()
    sales['sku'] = np.where(code.ne(''), 'SKU:' + code, 'KEY:' + sales['product_key'].astype(str))
    sales['year'] = sales['order_date'].dt.year
    sales['month'] = sales['order_date'].dt.month
    sales['sales_lines'] = 1
    return sales


def aggregate(data, keys):
    result = data.groupby(keys, dropna=False, as_index=False).agg(
        sales_lines=('sales_lines', 'sum'), order_count=('order_number', 'nunique'),
        units_sold=('units_sold', 'sum'), product_versions=('product_key', 'nunique'),
        distinct_skus=('sku', 'nunique'), extended_amount=('extended_amount', 'sum'),
        discount_amount=('discount_amount', 'sum'), net_sales=('net_sales', 'sum'),
        product_cost=('product_cost', 'sum'), gross_profit=('gross_profit', 'sum'))
    result['gross_margin_pct'] = 100 * result['gross_profit'] / result['net_sales'].replace(0, np.nan)
    result['avg_selling_price'] = result['net_sales'] / result['units_sold'].replace(0, np.nan) / 10000
    return result


def scaled(value):
    return int(Decimal(str(value)) * 10000)


def reconcile(actual, expected, keys, label, checks, prefix=''):
    actual = actual.set_index(keys)
    expected = expected.copy()
    if 'currency_key' in keys:
        expected['currency_key'] = expected['currency_key'].astype(int)
    expected = expected.set_index(keys)
    check(checks, f'{label}: group coverage', set(actual.index) == set(expected.index), True)
    if not actual.index.is_unique or not expected.index.is_unique:
        check(checks, f'{label}: unique groups', False, True)
        return
    for key in actual.index.intersection(expected.index):
        for col in ADDITIVE + ['order_count']:
            value = expected.loc[key, prefix + col]
            target = scaled(value) if col in MONEY else int(value)
            check(checks, f'{label}: {key} {col}', int(actual.loc[key, col]), target)


def add_concentration(products):
    products = products.sort_values(GROUP + ['net_sales', 'sku'], ascending=[True, True, True, False, True]).copy()
    groups = products.groupby(GROUP, dropna=False)
    total = groups['net_sales'].transform('sum').replace(0, np.nan)
    products['sales_share_pct'] = 100 * products['net_sales'] / total
    products['cumulative_sales_share_pct'] = 100 * groups['net_sales'].cumsum() / total
    prior = products['cumulative_sales_share_pct'] - products['sales_share_pct']
    products['abc_class'] = np.select([prior < 80, prior < 95], ['A', 'B'], default='C')
    products.loc[products['net_sales'].eq(0), 'abc_class'] = 'C'
    products.loc[total.isna(), 'abc_class'] = 'UNDEFINED'
    return products


def compare_products(base, current, keys):
    cols = ['units_sold', 'net_sales', 'gross_profit', 'extended_amount', 'discount_amount', 'product_cost']
    a = aggregate(base, keys)[keys + cols]
    b = aggregate(current, keys)[keys + cols]
    result = a.merge(b, on=keys, how='outer', suffixes=('_base', '_comparison'))
    for col in cols:
        for suffix in ['_base', '_comparison']:
            name = col + suffix
            result[name] = result[name].fillna(0).astype('int64')
        result[col + '_change'] = result[col + '_comparison'] - result[col + '_base']
    u0, u1 = result['units_sold_base'], result['units_sold_comparison']
    result['observation_status'] = np.select([u0.eq(0), u1.eq(0)], ['COMPARISON_ONLY', 'BASE_ONLY'], default='BOTH')
    result['avg_selling_price_base'] = result['net_sales_base'] / u0.replace(0, np.nan) / 10000
    result['avg_selling_price_comparison'] = result['net_sales_comparison'] / u1.replace(0, np.nan) / 10000
    return result


def compare_units(pair, keys):
    result = pair.groupby(keys + ['year'])['units_sold'].sum().unstack('year', fill_value=0)
    result = result.reindex(columns=[BASE_YEAR, COMPARE_YEAR], fill_value=0).reset_index()
    result = result.rename(columns={BASE_YEAR: 'units_sold_base', COMPARE_YEAR: 'units_sold_comparison'})
    result['units_sold_change'] = result['units_sold_comparison'] - result['units_sold_base']
    result['observation_status'] = np.select([result.units_sold_base.eq(0), result.units_sold_comparison.eq(0)], ['COMPARISON_ONLY', 'BASE_ONLY'], default='BOTH')
    return result


def mix_analysis(growth, checks):
    rows = []
    summaries = []
    for key, part in growth.groupby(GROUP, sort=True):
        part = part.copy()
        u0, u1 = part['units_sold_base'].sum(), part['units_sold_comparison'].sum()
        p0 = part['avg_selling_price_base']
        p1 = part['avg_selling_price_comparison']
        w0 = part['units_sold_base'] / u0
        w1 = part['units_sold_comparison'] / u1
        asp0 = part['net_sales_base'].sum() / u0 / 10000
        asp1 = part['net_sales_comparison'].sum() / u1 / 10000
        ref = (asp0 + asp1) / 2
        both = part['observation_status'].eq('BOTH')
        entered = part['observation_status'].eq('COMPARISON_ONLY')
        exited = part['observation_status'].eq('BASE_ONLY')
        part['share_base_pct'] = w0 * 100
        part['share_comparison_pct'] = w1 * 100
        # Center the share effects on the midpoint overall ASP.
        part['mix_effect'] = np.where(both, (w1 - w0) * ((p0 + p1) / 2 - ref), 0)
        part['within_sku_price_effect'] = np.where(both, (p1 - p0) * (w0 + w1) / 2, 0)
        part['entry_effect'] = np.where(entered, w1 * (p1 - ref), 0)
        part['exit_effect'] = np.where(exited, -w0 * (p0 - ref), 0)
        effects = ['mix_effect', 'within_sku_price_effect', 'entry_effect', 'exit_effect']
        part['total_asp_effect'] = part[effects].sum(axis=1)
        totals = part[effects].sum()
        check(checks, f'ASP decomposition {key}', abs(float(totals.sum() - (asp1 - asp0))) < 1e-8, True)
        row = dict(zip(GROUP, key))
        row.update({'base_asp': asp0, 'comparison_asp': asp1, 'asp_change': asp1 - asp0,
                    'base_units': int(u0), 'comparison_units': int(u1),
                    'both_skus': int(both.sum()), 'comparison_only_skus': int(entered.sum()), 'base_only_skus': int(exited.sum()),
                    'comparison_only_units': int(part.loc[entered, 'units_sold_comparison'].sum()),
                    'base_only_units': int(part.loc[exited, 'units_sold_base'].sum())})
        row.update(totals.to_dict())
        summaries.append(row)
        rows.append(part)
    return pd.concat(rows, ignore_index=True), pd.DataFrame(summaries)


def output_money(data):
    data = data.copy()
    for col in data.columns:
        if any(col == m or col in [m + '_base', m + '_comparison', m + '_change'] for m in MONEY):
            data[col] = data[col].map(lambda v: f'{Decimal(int(v)) / 10000:.4f}' if pd.notna(v) else '')
    return data


def analyze(sales, baseline, common_baseline, monthly, comparable, channel_comparable, checks):
    sales = prepare_sales(sales, checks)
    print('Reconciling sales against Stage 05 and Stage 06...')
    reconcile(aggregate(sales, GROUP), baseline, GROUP, 'all-time', checks)
    sales['period_start'] = sales['order_date'].dt.to_period('M').dt.start_time.dt.strftime('%Y-%m-%d')
    monthly = monthly[monthly['observation_status'].eq('OBSERVED')]
    reconcile(aggregate(sales, GROUP + ['period_start']), monthly, GROUP + ['period_start'], 'monthly', checks)
    stop_on_failure(checks)

    start = max(sales.groupby('sales_channel')['order_date'].min())
    end = min(sales.groupby('sales_channel')['order_date'].max())
    common = sales[sales['order_date'].between(start, end)]
    reconcile(aggregate(common, GROUP), common_baseline, GROUP, 'common period', checks)
    stop_on_failure(checks)
    products, categories, versions = [], [], []
    for scope, part in [('all_time', sales), ('common_period', common)]:
        print(f'Building product and category reports: {scope}')
        product = add_concentration(aggregate(part, GROUP + ['sku']))
        # A SKU can have more than one historical name or category. Keep version detail separately.
        product['scope'] = scope
        products.append(product)
        version = aggregate(part, GROUP + ['sku', 'product_key', 'product_name', 'category', 'subcategory'])
        version['scope'] = scope
        versions.append(version)
        for level, keys in [('category', ['category']), ('subcategory', ['category', 'subcategory'])]:
            cat = aggregate(part, GROUP + keys)
            cat['classification_level'] = level
            cat['scope'] = scope
            categories.append(cat)
            for col in ADDITIVE:
                for key, totals in cat.groupby(GROUP)[col].sum().items():
                    expected = part.groupby(GROUP)[col].sum().loc[key]
                    check(checks, f'{scope} {level} {key} {col}', int(totals), int(expected))
        for col in ADDITIVE:
            expected = part.groupby(GROUP)[col].sum()
            for key, value in product.groupby(GROUP)[col].sum().items():
                check(checks, f'{scope} SKU {key} {col}', int(value), int(expected.loc[key]))
    products = pd.concat(products, ignore_index=True)
    versions = pd.concat(versions, ignore_index=True)
    categories = pd.concat(categories, ignore_index=True)

    pair = sales[sales['year'].isin([BASE_YEAR, COMPARE_YEAR]) & sales['month'].isin(MONTHS)].copy()
    # Verify exactly the same matched month population as Stage 06.
    ch = channel_comparable[(channel_comparable['base_year'] == str(BASE_YEAR)) & (channel_comparable['comparison_year'] == str(COMPARE_YEAR)) & (channel_comparable['comparison_status'] == 'AVAILABLE')]
    check(checks, 'matched channel month sets', len(ch) == 2 and ch['matched_month_numbers'].eq('01;02;03;04;05;06;07;08;09;10').all(), True)
    for year, prefix in [(BASE_YEAR, 'base_'), (COMPARE_YEAR, 'comparison_')]:
        a = pair[pair['year'].eq(year)].groupby('sales_channel').agg(units_sold=('units_sold','sum'), sales_lines=('sales_lines','sum'), order_count=('order_number','nunique'))
        check(checks, f'{year} matched channels', set(a.index) == set(ch['sales_channel']), True)
        stop_on_failure(checks)
        for _, row in ch.iterrows():
            for col in ['units_sold','sales_lines','order_count']:
                check(checks, f'{year} {row.sales_channel} {col}', int(a.loc[row.sales_channel, col]), int(row[prefix+col]))
    eligible = comparable[(comparable['base_year'] == str(BASE_YEAR)) & (comparable['comparison_year'] == str(COMPARE_YEAR)) & (comparable['comparison_status'] == 'AVAILABLE')].copy()
    eligible['currency_key'] = eligible['currency_key'].astype(int)
    check(checks, 'eligible currency groups exist', len(eligible) > 0, True)
    check(checks, 'eligible currency matched months', bool(eligible['matched_month_numbers'].eq('01;02;03;04;05;06;07;08;09;10').all()), True)
    matched = pair.merge(eligible[GROUP], on=GROUP, how='inner', validate='many_to_one')
    for year, prefix in [(BASE_YEAR,'base_'),(COMPARE_YEAR,'comparison_')]:
        reconcile(aggregate(matched[matched['year'].eq(year)], GROUP), eligible, GROUP, f'{year} matched currency', checks, prefix)
    stop_on_failure(checks)

    # Unit growth can be aggregated across recorded currency keys; monetary growth cannot.
    unit_growth = compare_units(pair, ['sales_channel', 'sku'])
    category_unit_growth = compare_units(pair, ['sales_channel', 'category'])
    for channel, part in unit_growth.groupby('sales_channel'):
        for year, suffix in [(BASE_YEAR,'base'),(COMPARE_YEAR,'comparison')]:
            check(checks, f'unit growth {channel} {year}', int(part['units_sold_'+suffix].sum()), int(pair.loc[(pair.sales_channel == channel) & (pair.year == year),'units_sold'].sum()))
    base, current = matched[matched.year.eq(BASE_YEAR)], matched[matched.year.eq(COMPARE_YEAR)]
    growth = compare_products(base, current, GROUP + ['sku'])
    category_growth = compare_products(base, current, GROUP + ['category'])
    for name, result in [('SKU', growth), ('category', category_growth)]:
        for year, suffix, source in [(BASE_YEAR,'base',base),(COMPARE_YEAR,'comparison',current)]:
            for col in ['units_sold'] + MONEY:
                for key, value in result.groupby(GROUP)[col+'_'+suffix].sum().items():
                    check(checks, f'{name} growth {key} {year} {col}', int(value), int(source.groupby(GROUP)[col].sum().loc[key]))
    mix, mix_summary = mix_analysis(growth, checks)
    for channel, part in category_unit_growth.groupby('sales_channel'):
        for year, suffix in [(BASE_YEAR, 'base'), (COMPARE_YEAR, 'comparison')]:
            check(checks, f'category unit growth {channel} {year}', int(part['units_sold_'+suffix].sum()), int(pair.loc[(pair.sales_channel == channel) & (pair.year == year), 'units_sold'].sum()))

    loss_frames = []
    for scope, part in [('common_period', common), ('jan_oct_2013', pair[pair.year.eq(COMPARE_YEAR)]),
                        ('nov_2011', sales[(sales.year == 2011) & (sales.month == 11)])]:
        loss = aggregate(part[part.sales_channel.eq('Reseller')], GROUP + ['sku'])
        loss = loss[loss.gross_profit < 0].copy()
        loss['pre_discount_gross_profit'] = (loss.extended_amount - loss.product_cost) / 10000
        loss['loss_before_discount'] = loss['pre_discount_gross_profit'] < 0
        loss['scope'] = scope
        loss_frames.append(loss)
    losses = pd.concat(loss_frames, ignore_index=True).sort_values(['scope']+GROUP+['gross_profit'])
    # List all observed names for each SKU rather than choosing an arbitrary historical name.
    labels = sales.groupby('sku')['product_name'].agg(lambda values: ' | '.join(sorted(set(values)))).rename('observed_product_names')
    products = products.join(labels, on='sku')
    unit_growth = unit_growth.join(labels, on='sku')
    growth = growth.join(labels, on='sku')
    mix = mix.join(labels, on='sku')
    losses = losses.join(labels, on='sku')
    stop_on_failure(checks)
    return {
        '08_product_performance': products,
        '08_product_version_performance': versions,
        '08_category_performance': categories,
        '08_product_unit_growth': unit_growth,
        '08_category_unit_growth': category_unit_growth,
        '08_product_currency_growth': growth,
        '08_category_growth': category_growth,
        '08_product_mix_detail': mix,
        '08_product_mix_summary': mix_summary,
        '08_reseller_loss_products': losses,
        '08_summary': pd.DataFrame([{'sales_lines': len(sales), 'units_sold': int(sales.units_sold.sum()),
            'channel_orders': int(sales.groupby('sales_channel').order_number.nunique().sum()),
            'sold_product_versions': sales.product_key.nunique(), 'sold_skus': sales.sku.nunique(),
            'common_start': start.date(), 'common_end': end.date(), 'base_year': BASE_YEAR,
            'comparison_year': COMPARE_YEAR, 'matched_months': '01;02;03;04;05;06;07;08;09;10',
            'eligible_currency_groups': len(eligible), 'validation_checks': len(checks),
            'failed_checks': 0, 'validation_status': 'PASS', 'currency_conversion': 'NOT_APPLIED'}]),
        '08_validation': pd.DataFrame(checks)
    }


def main():
    print('Stage 08 - Product & Category Performance Analysis')
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    for name, status in [('05_kpi_summary.csv', 'validation_status'), ('06_trend_summary.csv', 'validation_status'), ('07_growth_summary.csv', 'validation_status')]:
        report = read_report(name)
        if status not in report or not report[status].eq('PASS').all():
            raise RuntimeError(f'Previous stage is not validated: {name}')
    baseline = read_report('05_sales_kpis_all_time.csv')
    common_baseline = read_report('05_sales_kpis_common_period.csv')
    monthly = read_report('06_monthly_sales.csv')
    comparable = read_report('06_comparable_currency_years.csv')
    channel = read_report('06_comparable_channel_years.csv')
    print(f'Reading sales from {SERVER} / {DATABASE}...')
    sales = read_sales()
    print(f'Loaded {len(sales):,} sales lines.')
    reports = analyze(sales, baseline, common_baseline, monthly, comparable, channel, [])
    for name, report in reports.items():
        output_money(report).to_csv(REPORT_DIR / (name + '.csv'), index=False, encoding='utf-8-sig')
        print(f'Saved: {name}.csv ({len(report):,} rows)')
    print(reports['08_summary'].to_string(index=False))
    print('Stage 08: PASS')


if __name__ == '__main__':
    main()
