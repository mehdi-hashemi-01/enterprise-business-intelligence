from pathlib import Path
from decimal import Decimal

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / 'reports' / 'tables'
GROUP = ['sales_channel', 'currency_key', 'currency_code']
KEY = GROUP + ['sku']
METRICS = ['units_sold', 'extended_amount', 'discount_amount', 'net_sales', 'product_cost', 'gross_profit']
PRICE_INCREASE = 0.05
COST_REDUCTION = 0.05
TARGET_MARGINS = [0.05, 0.10]
TOL = 0.00001


def read_report(name):
    path = REPORT_DIR / name
    if not path.exists():
        raise FileNotFoundError(f'Missing previous stage report: {path}')
    return pd.read_csv(path, keep_default_na=False)


def ratio(a, b):
    return a / b.replace(0, np.nan)


def ticks(values):
    return sum(int(Decimal(str(v)) * 10000) for v in values)


def check(checks, name, actual, expected, tolerance=0):
    passed = abs(actual - expected) <= tolerance if tolerance else actual == expected
    checks.append({'check': name, 'actual': actual, 'expected': expected,
                   'status': 'PASS' if passed else 'FAIL'})


def save_checks(checks):
    df = pd.DataFrame(checks)
    df.to_csv(REPORT_DIR / '09_validation.csv', index=False)
    failed = (df.status == 'FAIL').sum()
    if failed:
        raise RuntimeError(f'{failed} checks failed. See 09_validation.csv. Results not published.')


def abc_classes(values):
    # Include the item that crosses each cumulative threshold.
    positive = values[values > 0].sort_values(ascending=False, kind='stable')
    result = pd.Series('NON_POSITIVE', index=values.index)
    if len(positive):
        prior_share = (positive.cumsum() - positive) / positive.sum()
        result.loc[positive.index] = np.select([prior_share < .8, prior_share < .95], ['A', 'B'], default='C')
    return result


def main():
    print('Stage 09 - Product Profitability Analysis')
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    checks = []
    summary = read_report('08_summary.csv').iloc[0]
    prior_checks = read_report('08_validation.csv')
    check(checks, 'Stage 08 summary status', summary.validation_status, 'PASS')
    check(checks, 'Stage 08 failed checks', int((prior_checks.status != 'PASS').sum()), 0)
    check(checks, 'Stage 08 validation count', len(prior_checks), int(summary.validation_checks))
    check(checks, 'base year', int(summary.base_year), 2012)
    check(checks, 'comparison year', int(summary.comparison_year), 2013)
    check(checks, 'matched months', summary.matched_months, '01;02;03;04;05;06;07;08;09;10')
    data = read_report('08_product_currency_growth.csv')
    baseline = read_report('06_comparable_currency_years.csv')
    baseline = baseline[(baseline.base_year == 2012) & (baseline.comparison_year == 2013) &
                        (baseline.comparison_status == 'AVAILABLE')].copy()
    versions = read_report('08_product_version_performance.csv')
    category = versions.groupby('sku')['category'].agg(lambda s: s.iloc[0] if s.nunique() == 1 else 'Multiple categories')
    check(checks, 'duplicate SKU groups', int(data.duplicated(KEY).sum()), 0)
    check(checks, 'missing SKU category mapping', int((~data.sku.isin(category.index)).sum()), 0)
    check(checks, 'eligible group count', len(data[GROUP].drop_duplicates()), int(summary.eligible_currency_groups))
    check(checks, 'Stage 06 group coverage', set(map(tuple, data[GROUP].drop_duplicates().values)) == set(map(tuple, baseline[GROUP].values)), True)
    check(checks, 'Stage 06 matched months', int((baseline.matched_month_numbers != summary.matched_months).sum()), 0)
    check(checks, 'Stage 06 duplicate groups', int(baseline.duplicated(GROUP).sum()), 0)
    for period in ['base', 'comparison']:
        for field in METRICS:
            col = f'{field}_{period}'
            data[col] = pd.to_numeric(data[col], errors='raise')
        q = data[f'units_sold_{period}']
        check(checks, f'{period}: invalid unit counts', int(((q < 0) | (q % 1 != 0)).sum()), 0)
        check(checks, f'{period}: negative sales or costs', int((data[[f'net_sales_{period}', f'product_cost_{period}', f'discount_amount_{period}', f'extended_amount_{period}']] < 0).sum().sum()), 0)
        check(checks, f'{period}: zero-unit nonzero amount', int((data.loc[q == 0, [f'{m}_{period}' for m in METRICS[1:]]] != 0).sum().sum()), 0)
        error = data[f'net_sales_{period}'] - data[f'product_cost_{period}'] - data[f'gross_profit_{period}']
        check(checks, f'{period}: gross profit identity exceptions', int((error.abs() > TOL).sum()), 0)
    for group, part in data.groupby(GROUP):
        match = baseline[(baseline[GROUP] == pd.Series(group, index=GROUP)).all(axis=1)]
        if len(match) != 1:
            continue
        for period in ['base', 'comparison']:
            for field in METRICS:
                expected = match.iloc[0][f'{period}_{field}']
                actual = part[f'{field}_{period}']
                if field == 'units_sold':
                    check(checks, f'{group} {period} {field}', int(actual.sum()), int(float(expected)))
                else:
                    check(checks, f'{group} {period} {field} (0.0001 ticks)', ticks(actual), ticks([expected]))
    save_checks(checks)
    print('Previous stage totals reconciled.')

    data['category'] = data.sku.map(category)
    data = data.sort_values(KEY).reset_index(drop=True)
    q0, q1 = data.units_sold_base, data.units_sold_comparison
    both = (q0 > 0) & (q1 > 0)
    entry = (q0 == 0) & (q1 > 0)
    exit_ = (q0 > 0) & (q1 == 0)
    check(checks, 'SKU observation states', int((~(both | entry | exit_)).sum()), 0)
    expected_status = np.select([both, entry, exit_], ['BOTH', 'COMPARISON_ONLY', 'BASE_ONLY'], default='INVALID')
    check(checks, 'SKU observation status agreement', int((data.observation_status != expected_status).sum()), 0)
    # Use recorded extended amounts; preserve any source rounding residual.
    for period, qty in [('base', q0), ('comparison', q1)]:
        for amount, name in [('extended_amount', 'extended_price_per_unit'), ('discount_amount', 'discount_per_unit'), ('product_cost', 'cost_per_unit'), ('net_sales', 'net_price_per_unit'), ('gross_profit', 'profit_per_unit')]:
            data[f'{name}_{period}'] = ratio(data[f'{amount}_{period}'], qty)
        residual = data[f'net_sales_{period}'] - data[f'extended_amount_{period}'] + data[f'discount_amount_{period}']
        data[f'rounding_residual_per_unit_{period}'] = ratio(residual, qty)
        data[f'margin_pct_{period}'] = 100 * ratio(data[f'gross_profit_{period}'], data[f'net_sales_{period}'])
    data['profit_change'] = data.gross_profit_comparison - data.gross_profit_base
    data['volume_effect'] = np.where(both, (q1 - q0) * (data.profit_per_unit_base + data.profit_per_unit_comparison) / 2, 0)
    avg_q = (q0 + q1) / 2
    for name, effect, sign in [('extended_price_per_unit', 'price_effect', 1), ('cost_per_unit', 'cost_effect', -1), ('discount_per_unit', 'discount_effect', -1), ('rounding_residual_per_unit', 'rounding_effect', 1)]:
        data[effect] = np.where(both, sign * avg_q * (data[f'{name}_comparison'] - data[f'{name}_base']), 0)
    data['entry_effect'] = np.where(entry, data.gross_profit_comparison, 0)
    data['exit_effect'] = np.where(exit_, -data.gross_profit_base, 0)
    effects = ['volume_effect', 'price_effect', 'cost_effect', 'discount_effect', 'rounding_effect', 'entry_effect', 'exit_effect']
    data['decomposition_residual'] = data.profit_change - data[effects].sum(axis=1)
    check(checks, 'SKU profit bridge exceptions', int((data.decomposition_residual.abs() > TOL).sum()), 0)
    bridge = data.groupby(GROUP, as_index=False)[['gross_profit_base', 'gross_profit_comparison', 'profit_change'] + effects].sum()
    category_bridge = data.groupby(GROUP + ['category'], as_index=False)[['gross_profit_base', 'gross_profit_comparison', 'profit_change'] + effects].sum()
    for group, part in data.groupby(GROUP):
        check(checks, f'{group} bridge reconciliation', float(part[effects].sum().sum()), float(part.profit_change.sum()), TOL)

    category_source = read_report('08_category_growth.csv')
    cat_keys = GROUP + ['category']
    check(checks, 'category group coverage', set(map(tuple, category_bridge[cat_keys].values)) == set(map(tuple, category_source[cat_keys].values)), True)
    category_compare = category_bridge.merge(category_source[cat_keys + ['gross_profit_base', 'gross_profit_comparison']], on=cat_keys, suffixes=('', '_source'), validate='one_to_one')
    for period in ['base', 'comparison']:
        col = f'gross_profit_{period}'
        check(checks, f'category {period} gross profit exceptions', int(((category_compare[col] - category_compare[col + '_source']).abs() > TOL).sum()), 0)

    # Rank only SKUs observed in the comparison period.
    current = data.loc[q1 > 0, KEY + ['observed_product_names', 'category'] + [f'{m}_comparison' for m in METRICS]].copy()
    current = current.rename(columns={f'{m}_comparison': m for m in METRICS})
    current['gross_margin_pct'] = 100 * ratio(current.gross_profit, current.net_sales)
    current['net_price_per_unit'] = ratio(current.net_sales, current.units_sold)
    current['break_even_net_price'] = ratio(current.product_cost, current.units_sold)
    current['break_even_price_increase_pct'] = 100 * ratio((current.break_even_net_price - current.net_price_per_unit).clip(lower=0), current.net_price_per_unit)
    current['pre_discount_profit'] = current.gross_profit + current.discount_amount
    current['loss_before_discount'] = current.pre_discount_profit < 0
    for target in TARGET_MARGINS:
        suffix = str(round(target * 100))
        current[f'net_price_for_{suffix}pct_margin'] = current.break_even_net_price / (1 - target)
        current[f'price_increase_for_{suffix}pct_margin_pct'] = 100 * ratio((current[f'net_price_for_{suffix}pct_margin'] - current.net_price_per_unit).clip(lower=0), current.net_price_per_unit)
        current[f'cost_reduction_for_{suffix}pct_margin_pct'] = 100 * ratio((current.product_cost - current.net_sales * (1 - target)).clip(lower=0), current.product_cost)
    current['sales_abc'] = ''
    current['profit_abc'] = ''
    for _, part in current.groupby(GROUP):
        current.loc[part.index, 'sales_abc'] = abc_classes(part.net_sales)
        current.loc[part.index, 'profit_abc'] = abc_classes(part.gross_profit)
    current['profitability_segment'] = np.select(
        [current.gross_profit < 0, current.gross_profit == 0, current.gross_margin_pct < 5],
        ['LOSS', 'BREAK_EVEN', 'LOW_MARGIN'], default='MARGIN_AT_LEAST_5_PCT')
    current['priority'] = np.where((current.sales_abc == 'A') & (current.gross_profit < 0), 'HIGH_SALES_LOSS', current.profitability_segment)
    check(checks, 'loss SKUs excluded from positive profit ABC', int(((current.gross_profit <= 0) & (current.profit_abc != 'NON_POSITIVE')).sum()), 0)
    check(checks, 'break-even price identity exceptions', int(((current.break_even_net_price * current.units_sold - current.product_cost).abs() > TOL).sum()), 0)
    for target in TARGET_MARGINS:
        suffix = str(round(target * 100))
        target_price = current[f'net_price_for_{suffix}pct_margin']
        eligible = target_price > 0
        target_margin = (target_price[eligible] - current.loc[eligible, 'break_even_net_price']) / target_price[eligible]
        check(checks, f'{suffix}% target price identity exceptions', int(((target_margin - target).abs() > TOL).sum()), 0)
    loss = current[current.gross_profit < 0].copy()
    # Match the independently exported loss report for eligible reseller groups.
    source_loss = read_report('08_reseller_loss_products.csv')
    source_loss = source_loss[source_loss.scope == 'jan_oct_2013']
    source_loss = source_loss.merge(bridge[GROUP], on=GROUP, how='inner')
    actual_loss = loss[loss.sales_channel == 'Reseller']
    check(checks, 'reseller loss SKU keys match Stage 08', set(map(tuple, actual_loss[KEY].values)) == set(map(tuple, source_loss[KEY].values)), True)
    loss_compare = actual_loss.merge(source_loss[KEY + ['gross_profit']], on=KEY, suffixes=('', '_source'))
    check(checks, 'reseller loss amounts match Stage 08', int(((loss_compare.gross_profit - loss_compare.gross_profit_source).abs() > TOL).sum()), 0)

    cols = ['currency_key', 'currency_code', 'sku', 'category', 'observed_product_names', 'units_sold', 'net_sales', 'product_cost', 'gross_profit', 'gross_margin_pct', 'net_price_per_unit', 'break_even_net_price']
    cross = current[current.sales_channel == 'Internet'][cols].merge(current[current.sales_channel == 'Reseller'][cols].drop(columns=['category', 'observed_product_names']), on=['currency_key', 'currency_code', 'sku'], suffixes=('_internet', '_reseller'), validate='one_to_one')
    cross['margin_gap_pp'] = cross.gross_margin_pct_internet - cross.gross_margin_pct_reseller
    cross['net_price_gap_per_unit'] = cross.net_price_per_unit_internet - cross.net_price_per_unit_reseller
    cross['cost_gap_per_unit'] = cross.break_even_net_price_internet - cross.break_even_net_price_reseller
    cross['internet_profit_reseller_loss'] = (cross.gross_profit_internet > 0) & (cross.gross_profit_reseller < 0)
    cross_summary = cross.groupby(['currency_key', 'currency_code'], as_index=False).agg(shared_skus=('sku', 'size'), internet_profit_reseller_loss=('internet_profit_reseller_loss', 'sum'), median_margin_gap_pp=('margin_gap_pp', 'median'))

    scenario_rows = []
    for group, part in current.groupby(GROUP):
        mask = part.gross_profit < 0
        for scenario, price, cost, remove in [('BASELINE', 0, 0, False), ('REMOVE_DISCOUNTS', 0, 0, True), ('PRICE_PLUS_5_PCT', PRICE_INCREASE, 0, False), ('COST_MINUS_5_PCT', 0, COST_REDUCTION, False), ('COMBINED', PRICE_INCREASE, COST_REDUCTION, False)]:
            revenue = part.net_sales.copy()
            product_cost = part.product_cost.copy()
            revenue.loc[mask] *= 1 + price
            product_cost.loc[mask] *= 1 - cost
            if remove:
                revenue.loc[mask] += part.loc[mask, 'discount_amount']
            profit = revenue - product_cost
            scenario_rows.append(dict(zip(GROUP, group), scenario=scenario, targeted_loss_skus=int(mask.sum()), units_sold=int(part.units_sold.sum()), net_sales=revenue.sum(), product_cost=product_cost.sum(), gross_profit=profit.sum(), gross_margin_pct=100 * profit.sum()/revenue.sum() if revenue.sum() else np.nan, profit_improvement=profit.sum()-part.gross_profit.sum(), remaining_loss_skus=int((profit < -TOL).sum()), recovered_skus=int((mask & (profit >= -TOL)).sum())))
    scenarios = pd.DataFrame(scenario_rows)
    for group, part in current.groupby(GROUP):
        sample = scenarios[(scenarios[GROUP] == pd.Series(group, index=GROUP)).all(axis=1)]
        base = sample[sample.scenario == 'BASELINE'].iloc[0]
        check(checks, f'{group} scenario baseline profit', base.gross_profit, part.gross_profit.sum(), TOL)
        check(checks, f'{group} scenario fixed units', int((sample.units_sold != part.units_sold.sum()).sum()), 0)
        check(checks, f'{group} nonnegative scenario improvement', int((sample.profit_improvement < -TOL).sum()), 0)
        targeted = part[part.gross_profit < 0]
        expected = {'REMOVE_DISCOUNTS': targeted.discount_amount.sum(), 'PRICE_PLUS_5_PCT': PRICE_INCREASE * targeted.net_sales.sum(), 'COST_MINUS_5_PCT': COST_REDUCTION * targeted.product_cost.sum(), 'COMBINED': PRICE_INCREASE * targeted.net_sales.sum() + COST_REDUCTION * targeted.product_cost.sum()}
        for name, amount in expected.items():
            check(checks, f'{group} {name} improvement', float(sample.loc[sample.scenario == name, 'profit_improvement'].iloc[0]), float(amount), TOL)
    group_summary = current.groupby(GROUP, as_index=False).agg(skus=('sku', 'size'), units_sold=('units_sold', 'sum'), net_sales=('net_sales', 'sum'), product_cost=('product_cost', 'sum'), gross_profit=('gross_profit', 'sum'))
    loss_summary = loss.groupby(GROUP, as_index=False).agg(loss_skus=('sku', 'size'), total_gross_losses=('gross_profit', 'sum'), pre_discount_loss_skus=('loss_before_discount', 'sum'))
    group_summary = group_summary.merge(loss_summary, on=GROUP, how='left')
    for col in ['loss_skus', 'total_gross_losses', 'pre_discount_loss_skus']:
        group_summary[col] = group_summary[col].fillna(0)
    group_summary['gross_margin_pct'] = 100 * ratio(group_summary.gross_profit, group_summary.net_sales)
    matrix = current.groupby(GROUP + ['sales_abc', 'profit_abc', 'profitability_segment'], as_index=False).agg(skus=('sku', 'size'), net_sales=('net_sales', 'sum'), gross_profit=('gross_profit', 'sum'))
    check(checks, 'matrix SKU count', int(matrix.skus.sum()), len(current))
    for group, part in current.groupby(GROUP):
        check(checks, f'{group} matrix profit total', float(matrix.loc[(matrix[GROUP] == pd.Series(group, index=GROUP)).all(axis=1), 'gross_profit'].sum()), float(part.gross_profit.sum()), TOL)
    save_checks(checks)
    outputs = {'09_profit_decomposition_detail.csv': data, '09_profit_decomposition_summary.csv': bridge, '09_category_profit_bridge.csv': category_bridge, '09_product_profitability.csv': current, '09_loss_product_actions.csv': loss, '09_cross_channel_profitability.csv': cross, '09_cross_channel_summary.csv': cross_summary, '09_margin_scenarios.csv': scenarios, '09_profitability_matrix.csv': matrix, '09_group_summary.csv': group_summary}
    for name, frame in outputs.items():
        frame.to_csv(REPORT_DIR / name, index=False, float_format='%.10f')
        print(f'Saved: {name} ({len(frame):,} rows)')
    pd.DataFrame([{'base_year': 2012, 'comparison_year': 2013, 'matched_months': summary.matched_months, 'eligible_groups': len(bridge), 'sku_comparisons': len(data), 'observed_comparison_sku_groups': len(current), 'cross_channel_pairs': len(cross), 'loss_sku_groups': len(loss), 'validation_checks': len(checks), 'failed_checks': 0, 'validation_status': 'PASS', 'currency_conversion': 'NOT_APPLIED'}]).to_csv(REPORT_DIR / '09_summary.csv', index=False)
    print(f'Overall status: PASS | {len(checks)} checks')


if __name__ == '__main__':
    main()
