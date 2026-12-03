"""Analyze Stage 06 monthly exports with calendar-aware growth and seasonal profiles."""
from pathlib import Path
import math
import tempfile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "tables"
COUNTS = ["sales_lines", "order_count", "units_sold"]
AMOUNTS = ["extended_amount", "discount_amount", "net_sales", "product_cost",
           "gross_profit", "tax_amount", "freight_amount"]
WINDOWS = (3, 6, 12)
MIN_SEASONAL_YEARS = 3
BREAK_FACTOR = 2.0
MARGIN_DROP_PP = -5.0


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(name):
    path = REPORT_DIR / name
    require(path.is_file(), f"Missing prerequisite: {path}. Run Stage 06 first.")
    return pd.read_csv(path)


def record(checks, category, item, expected, actual, tolerance=0):
    if isinstance(expected, (float, int, np.number)) and isinstance(actual, (float, int, np.number)):
        passed = math.isclose(float(expected), float(actual), rel_tol=0, abs_tol=tolerance)
    else:
        passed = expected == actual
    checks.append(dict(category=category, item=item, expected=expected, actual=actual,
                       tolerance=tolerance, status="PASS" if passed else "FAIL"))


def pct(current, base):
    # Percentage growth is undefined for a missing or nonpositive denominator.
    return 100 * (current / base - 1) if pd.notna(current) and pd.notna(base) and base > 0 else np.nan


def eligible_status(row):
    if row.observation_status != "OBSERVED":
        return "NO_OBSERVATION"
    if row.channel_bounds_status != "WITHIN_BOUNDS" or row.group_bounds_status != "WITHIN_BOUNDS":
        return "PARTIAL_OR_OUTSIDE_BOUNDARY"
    return "AVAILABLE"


def prepare_monthly(frame, start, end, monetary, checks):
    keys = ["sales_channel"] + (["currency_key"] if monetary else [])
    label = "currency" if monetary else "channel"
    frame = frame.copy()
    frame["period_start"] = pd.to_datetime(frame.period_start).dt.to_period("M")
    require(not frame.duplicated(keys + ["period_start"]).any(), f"Duplicate {label}-month rows.")
    expected = pd.period_range(start, end, freq="M")
    for key, group in frame.groupby(keys if monetary else keys[0], sort=True):
        actual = pd.PeriodIndex(group.period_start.sort_values(), freq="M")
        record(checks, "input_grid", f"{label}/{key}/calendar_grid", True, actual.equals(expected))
        observed = group.observation_status.eq("OBSERVED")
        fields = COUNTS + (AMOUNTS if monetary else [])
        record(checks, "input_grid", f"{label}/{key}/observed_metrics_present", True,
               bool(group.loc[observed, fields].notna().all().all()))
        record(checks, "input_grid", f"{label}/{key}/unobserved_metrics_blank", True,
               bool(group.loc[~observed, fields].isna().all().all()))
        record(checks, "input_grid", f"{label}/{key}/positive_order_and_unit_counts", True,
               bool((group.loc[observed, ["order_count", "units_sold"]] > 0).all().all()))
        if monetary:
            record(checks, "input_grid", f"{label}/{key}/currency_label_stable", 1, group.currency_code.nunique())
    frame["eligibility_status"] = frame.apply(eligible_status, axis=1)
    return frame.sort_values(keys + ["period_start"]).reset_index(drop=True)


def check_baselines(groups, channels, summary, checks):
    for field in COUNTS:
        key = {"sales_lines": "sales_lines", "order_count": "order_count", "units_sold": "units_sold"}[field]
        record(checks, "input_reconciliation", f"channel/{field}", summary[key], channels[field].sum())
        record(checks, "input_reconciliation", f"currency/{field}", summary[key], groups[field].sum())
        actual = groups.groupby(["sales_channel", "period_start"])[field].sum(min_count=1)
        expected = channels.set_index(["sales_channel", "period_start"])[field]
        record(checks, "input_reconciliation", f"monthly_currency_to_channel/{field}", True,
               bool(expected.sort_index().equals(actual.sort_index())))
    observed_groups = int(groups.observation_status.eq("OBSERVED").sum())
    observed_channels = int(channels.observation_status.eq("OBSERVED").sum())
    record(checks, "input_reconciliation", "observed_group_months", summary.monthly_observed_group_rows, observed_groups)
    record(checks, "input_reconciliation", "observed_channel_months", summary.monthly_observed_channel_rows, observed_channels)


def monthly_growth(frame, monetary, checks):
    keys = ["sales_channel"] + (["currency_key"] if monetary else [])
    metrics = COUNTS + (["net_sales", "gross_profit", "avg_order_value", "avg_selling_price"] if monetary else [])
    out = []
    for key, group in frame.groupby(keys if monetary else keys[0], sort=True):
        group = group.set_index("period_start").sort_index()
        for period, row in group.iterrows():
            entry = row.to_dict()
            entry["period_start"] = str(period.start_time.date())
            entry["units_per_order"] = row.units_sold / row.order_count if pd.notna(row.order_count) and row.order_count > 0 else np.nan
            for lag, prefix in [(1, "mom"), (12, "yoy")]:
                prior = period - lag
                entry[f"{prefix}_base_month"] = str(prior.start_time.date())
                if row.eligibility_status != "AVAILABLE":
                    status = "CURRENT_INELIGIBLE"
                elif prior not in group.index:
                    status = "BASE_OUTSIDE_GRID"
                elif group.loc[prior, "eligibility_status"] != "AVAILABLE":
                    status = "BASE_INELIGIBLE"
                else:
                    status = "AVAILABLE"
                entry[f"{prefix}_status"] = status
                for field in metrics:
                    entry[f"{prefix}_{field}_pct"] = pct(row[field], group.loc[prior, field]) if status == "AVAILABLE" else np.nan
                entry[f"{prefix}_units_per_order_pct"] = pct(entry["units_per_order"], group.loc[prior, "units_sold"] / group.loc[prior, "order_count"]) if status == "AVAILABLE" else np.nan
                if monetary:
                    entry[f"{prefix}_gross_margin_pp"] = row.gross_margin_pct - group.loc[prior, "gross_margin_pct"] if status == "AVAILABLE" else np.nan
            for window in WINDOWS:
                periods = pd.period_range(period - window + 1, period, freq="M")
                selected = group.reindex(periods)
                valid = selected.eligibility_status.eq("AVAILABLE").all()
                entry[f"rolling_{window}m_status"] = "AVAILABLE" if valid else "INCOMPLETE_WINDOW"
                for field in ["units_sold", "order_count"] + (["net_sales"] if monetary else []):
                    entry[f"rolling_{window}m_{field}_mean"] = selected[field].mean() if valid else np.nan
                if monetary:
                    net = selected.net_sales.sum() if valid else np.nan
                    entry[f"rolling_{window}m_gross_margin_pct"] = 100 * selected.gross_profit.sum() / net if pd.notna(net) and net > 0 else np.nan
            out.append(entry)
    result = pd.DataFrame(out)
    for prefix in ("mom", "yoy"):
        columns = [c for c in result.columns if c.startswith(prefix + "_") and (c.endswith("_pct") or c.endswith("_pp"))]
        record(checks, "growth_eligibility", f"{monetary}/{prefix}/unavailable_values_blank", True,
               bool(result.loc[result[f"{prefix}_status"] != "AVAILABLE", columns].isna().all().all()))
    for window in WINDOWS:
        columns = [c for c in result if c.startswith(f"rolling_{window}m_") and c != f"rolling_{window}m_status"]
        record(checks, "rolling_eligibility", f"{monetary}/{window}/incomplete_values_blank", True,
               bool(result.loc[result[f"rolling_{window}m_status"] != "AVAILABLE", columns].isna().all().all()))
    return result


def matched_drivers(comparisons, frame, monetary, checks):
    out = []
    fields = COUNTS + (AMOUNTS if monetary else [])
    for row in comparisons.itertuples(index=False):
        identity = f"{row.base_year}-{row.comparison_year}/{row.sales_channel}" + (f"/{row.currency_key}" if monetary else "")
        months = [int(x) for x in str(row.matched_month_numbers).split(";") if x.isdigit()]
        entry = dict(analysis_scope="CURRENCY_VALUE" if monetary else "CHANNEL_VOLUME",
                     sales_channel=row.sales_channel, currency_key=row.currency_key if monetary else None,
                     currency_code=row.currency_code if monetary else None, base_year=row.base_year,
                     comparison_year=row.comparison_year, matched_month_numbers=row.matched_month_numbers,
                     matched_month_count=row.matched_month_count, comparison_status=row.comparison_status,
                     driver_1="UNIT_VOLUME" if monetary else "ORDER_COUNT",
                     driver_2="AVG_SELLING_PRICE" if monetary else "UNITS_PER_ORDER")
        record(checks, "matched_drivers", identity + "/month_count", row.matched_month_count, len(months))
        if row.comparison_status != "AVAILABLE":
            out.append(entry)
            continue
        for y, prefix in [(row.base_year, "base"), (row.comparison_year, "comparison")]:
            subset = frame[(frame.sales_channel == row.sales_channel) & (frame.period_start.dt.year == y) & frame.period_start.dt.month.isin(months)]
            if monetary:
                subset = subset[subset.currency_key == row.currency_key]
            record(checks, "matched_drivers", identity + f"/{prefix}/eligible_months", len(months), int(subset.eligibility_status.eq("AVAILABLE").sum()))
            for field in fields:
                record(checks, "matched_drivers", identity + f"/{prefix}/{field}", getattr(row, prefix + "_" + field), subset[field].sum(), 0.0001 if field in AMOUNTS else 0)
        a0, a1 = (row.base_units_sold, row.comparison_units_sold) if monetary else (row.base_order_count, row.comparison_order_count)
        total0, total1 = (row.base_net_sales, row.comparison_net_sales) if monetary else (row.base_units_sold, row.comparison_units_sold)
        require(a0 > 0 and a1 > 0, f"Nonpositive driver denominator: {identity}")
        b0, b1 = total0 / a0, total1 / a1
        # Midpoint allocation splits the interaction equally between both factors.
        impact1 = (a1 - a0) * (b0 + b1) / 2
        impact2 = (b1 - b0) * (a0 + a1) / 2
        change = total1 - total0
        entry.update(base_total=total0, comparison_total=total1, absolute_change=change,
                     change_pct=pct(total1, total0), driver_1_base=a0, driver_1_comparison=a1,
                     driver_2_base=b0, driver_2_comparison=b1, driver_1_effect=impact1, driver_2_effect=impact2,
                     driver_1_share_pct=100 * impact1 / change if change else np.nan,
                     driver_2_share_pct=100 * impact2 / change if change else np.nan)
        record(checks, "driver_identity", identity + "/delta", change, impact1 + impact2, 0.00001)
        out.append(entry)
    return pd.DataFrame(out)


def seasonal_profiles(frame, monetary, checks):
    keys = ["sales_channel"] + (["currency_key"] if monetary else [])
    metrics = ["net_sales"] if monetary else ["units_sold", "order_count"]
    detail, readiness = [], []
    for key, group in frame.groupby(keys if monetary else keys[0], sort=True):
        identity = dict(analysis_scope="CURRENCY_VALUE" if monetary else "CHANNEL_ACTIVITY",
                        sales_channel=group.sales_channel.iloc[0], currency_key=group.currency_key.iloc[0] if monetary else None,
                        currency_code=group.currency_code.iloc[0] if monetary else None)
        for metric in metrics:
            eligible = []
            for year, rows in group.groupby(group.period_start.dt.year):
                if len(rows) == 12 and rows.eligibility_status.eq("AVAILABLE").all() and rows[metric].notna().all() and (rows[metric] >= 0).all() and rows[metric].sum() > 0:
                    year_values = rows.set_index(rows.period_start.dt.month)[metric].sort_index()
                    indices = 100 * year_values / year_values.mean()
                    eligible.append((year, indices))
                    record(checks, "seasonality_identity", f"{key}/{metric}/{year}/mean_index", 100, indices.mean(), 1e-8)
            n = len(eligible)
            status = "EXPLORATORY_ONLY" if n >= MIN_SEASONAL_YEARS else "INSUFFICIENT_YEARS"
            year_text = ";".join(str(y) for y, _ in eligible)
            readiness.append(dict(**identity, metric=metric, full_observed_years=n, eligible_years=year_text,
                                  minimum_years=MIN_SEASONAL_YEARS, seasonality_status=status))
            for month in range(1, 13):
                values = [float(index.loc[month]) for _, index in eligible]
                # Display per-year normalized values even when formal evidence is insufficient.
                for (year, _), value in zip(eligible, values):
                    detail.append(dict(**identity, metric=metric, month_number=month, year=year, normalized_index=value,
                                       profile_type="YEAR_DETAIL", full_observed_years=n, seasonality_status=status))
                if n >= MIN_SEASONAL_YEARS:
                    detail.append(dict(**identity, metric=metric, month_number=month, year=None, normalized_index=float(np.median(values)),
                                       profile_type="MEDIAN_PROFILE", full_observed_years=n, seasonality_status=status))
    return pd.DataFrame(detail), pd.DataFrame(readiness)


def structural_candidates(frame):
    rows = []
    for channel, group in frame.groupby("sales_channel", sort=True):
        group = group.set_index("period_start").sort_index()
        for period in group.index:
            before = group.reindex(pd.period_range(period - 3, period - 1, freq="M"))
            after = group.reindex(pd.period_range(period, period + 2, freq="M"))
            valid = before.eligibility_status.eq("AVAILABLE").all() and after.eligibility_status.eq("AVAILABLE").all()
            for metric in ("units_sold", "order_count"):
                b = before[metric].median() if valid else np.nan
                a = after[metric].median() if valid else np.nan
                ratio = a / b if valid and b > 0 else np.nan
                status = "INSUFFICIENT_WINDOW"
                if pd.notna(ratio):
                    status = "BELOW_THRESHOLD"
                    if ratio >= BREAK_FACTOR and (after[metric] >= b * BREAK_FACTOR).all():
                        status = "UPWARD_CANDIDATE"
                    elif ratio <= 1 / BREAK_FACTOR and (after[metric] <= b / BREAK_FACTOR).all():
                        status = "DOWNWARD_CANDIDATE"
                rows.append(dict(sales_channel=channel, candidate_month=str(period.start_time.date()), metric=metric,
                                 previous_3m_median=b, next_3m_median=a, post_to_pre_ratio=ratio,
                                 factor_threshold=BREAK_FACTOR, candidate_status=status))
    return pd.DataFrame(rows)


def margin_alerts(currency_growth):
    rows = []
    for r in currency_growth.itertuples(index=False):
        if r.observation_status != "OBSERVED" or pd.isna(r.gross_margin_pct):
            continue
        reasons = []
        if r.gross_margin_pct < 0:
            reasons.append("NEGATIVE_MARGIN")
        if pd.notna(r.mom_gross_margin_pp) and r.mom_gross_margin_pp <= MARGIN_DROP_PP:
            reasons.append("MOM_MARGIN_DROP")
        if pd.notna(r.yoy_gross_margin_pp) and r.yoy_gross_margin_pp <= MARGIN_DROP_PP:
            reasons.append("YOY_MARGIN_DROP")
        if reasons:
            rows.append(dict(period_start=r.period_start, sales_channel=r.sales_channel, currency_key=r.currency_key,
                             currency_code=r.currency_code, eligibility_status=r.eligibility_status,
                             alert_reasons=";".join(reasons), net_sales=r.net_sales, product_cost=r.product_cost,
                             gross_profit=r.gross_profit, gross_margin_pct=r.gross_margin_pct,
                             extended_amount=r.extended_amount, discount_amount=r.discount_amount,
                             pre_discount_gross_profit=r.extended_amount - r.product_cost,
                             discount_rate_pct=r.discount_rate_pct, mom_gross_margin_pp=r.mom_gross_margin_pp,
                             yoy_gross_margin_pp=r.yoy_gross_margin_pp, observed_order_days=r.observed_order_days,
                             amount_basis=r.amount_basis))
    return pd.DataFrame(rows)


def publish(reports):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=REPORT_DIR) as tmp:
        for name, df in reports.items():
            df.to_csv(Path(tmp) / name, index=False, encoding="utf-8-sig", float_format="%.8f")
        for name in reports:
            (Path(tmp) / name).replace(REPORT_DIR / name)
            print(f"Saved: {name}")


def main():
    print("Stage 07 - Growth & Seasonality Analysis")
    print("[1/6] Reading validated Stage 06 exports...")
    summaries = load("06_trend_summary.csv")
    validation = load("06_trend_validation.csv")
    require(len(summaries) == 1, "Expected one Stage 06 summary row.")
    s = summaries.iloc[0]
    require(s.validation_status == "PASS" and s.failed_checks == 0 and len(validation) == s.validation_checks and validation.status.eq("PASS").all(), "Stage 06 validation did not pass.")
    require(s.currency_conversion == "NOT_APPLIED", "Unexpected currency basis.")
    checks = []
    start, end = pd.Period(s.all_time_start, freq="M"), pd.Period(s.all_time_end, freq="M")
    monthly_channel = prepare_monthly(load("06_monthly_channel_activity.csv"), start, end, False, checks)
    monthly_currency = prepare_monthly(load("06_monthly_sales.csv"), start, end, True, checks)
    check_baselines(monthly_currency, monthly_channel, s, checks)
    require(not any(c["status"] == "FAIL" for c in checks), "Stage 06 export reconciliation failed.")
    print("[2/6] Calculating calendar-aware MoM, YoY and rolling measures...")
    channel_growth = monthly_growth(monthly_channel, False, checks)
    currency_growth = monthly_growth(monthly_currency, True, checks)
    print("[3/6] Decomposing matched-year volume and recorded sales value changes...")
    drivers = pd.concat([matched_drivers(load("06_comparable_channel_years.csv"), monthly_channel, False, checks),
                         matched_drivers(load("06_comparable_currency_years.csv"), monthly_currency, True, checks)], ignore_index=True)
    print("[4/6] Building year-normalized month profiles and readiness flags...")
    a, b = seasonal_profiles(monthly_channel, False, checks)
    c, d = seasonal_profiles(monthly_currency, True, checks)
    profiles, readiness = pd.concat([a, c], ignore_index=True), pd.concat([b, d], ignore_index=True)
    print("[5/6] Screening sustained level changes and margin alerts...")
    structural = structural_candidates(monthly_channel)
    alerts = margin_alerts(currency_growth)
    result = pd.DataFrame(checks)
    failures = int(result.status.eq("FAIL").sum())
    if failures:
        publish({"07_growth_validation_failed.csv": result})
        raise ValueError(f"{failures} validation failures. Prior successful outputs were not replaced.")
    summary = pd.DataFrame([dict(calendar_months=int(s.calendar_months), channels=monthly_channel.sales_channel.nunique(),
                                 channel_currency_groups=monthly_currency.groupby(["sales_channel", "currency_key"]).ngroups,
                                 sales_lines=int(s.sales_lines), order_count=int(s.order_count), units_sold=int(s.units_sold),
                                 available_channel_mom=int(channel_growth.mom_status.eq("AVAILABLE").sum()),
                                 available_channel_yoy=int(channel_growth.yoy_status.eq("AVAILABLE").sum()),
                                 available_currency_mom=int(currency_growth.mom_status.eq("AVAILABLE").sum()),
                                 available_currency_yoy=int(currency_growth.yoy_status.eq("AVAILABLE").sum()),
                                 available_driver_comparisons=int(drivers.comparison_status.eq("AVAILABLE").sum()),
                                 exploratory_seasonal_series=int(readiness.seasonality_status.eq("EXPLORATORY_ONLY").sum()),
                                 insufficient_seasonal_series=int(readiness.seasonality_status.eq("INSUFFICIENT_YEARS").sum()),
                                 structural_candidate_rows=int(structural.candidate_status.isin(["UPWARD_CANDIDATE", "DOWNWARD_CANDIDATE"]).sum()),
                                 margin_alert_rows=len(alerts), negative_margin_rows=int(alerts.alert_reasons.str.contains("NEGATIVE_MARGIN").sum()) if not alerts.empty else 0,
                                 validation_checks=len(result), failed_checks=0, validation_status="PASS", currency_conversion="NOT_APPLIED")])
    print("[6/6] Publishing growth and seasonality reports...")
    publish({"07_monthly_channel_growth.csv": channel_growth, "07_monthly_currency_growth.csv": currency_growth,
             "07_growth_drivers.csv": drivers, "07_seasonality_profile.csv": profiles,
             "07_seasonality_readiness.csv": readiness, "07_structural_change_candidates.csv": structural,
             "07_margin_alerts.csv": alerts, "07_growth_summary.csv": summary, "07_growth_validation.csv": result})
    print(f"Overall status: PASS | {len(result):,} checks")
    print("Stage 06 reports, SQL Server and source data were not modified.")


if __name__ == "__main__":
    main()
