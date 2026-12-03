"""Stage 06: read-only monthly and yearly trends. Run directly in PyCharm."""
from pathlib import Path
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
import csv
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "tables"
SQL_DIR = ROOT / "sql"
# Set these to the same settings as the successful Stage 05 run.
SERVER = r"localhost"
DATABASE = "EnterpriseBI_Portfolio"
ODBC_DRIVER = "ODBC Driver 18 for SQL Server"
TRUST_SERVER_CERTIFICATE = True  # Local development only.

COUNTS = ["sales_lines", "order_count", "units_sold"]
MONEY = ["extended_amount", "discount_amount", "net_sales", "product_cost",
         "gross_profit", "tax_amount", "freight_amount"]
ADDITIVE = COUNTS + MONEY
DATE_FIELDS = ["first_order_date", "last_order_date", "observed_order_days"]
RATIOS = ["gross_margin_pct", "avg_order_value", "avg_selling_price", "discount_rate_pct"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(name):
    path = REPORT_DIR / name
    require(path.is_file(), f"Missing prerequisite: {path}. Run Stage 05 first.")
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def day(value):
    return value.date() if isinstance(value, datetime) else date.fromisoformat(str(value))


def normalize(row):
    row = dict(row)
    for key in COUNTS + ["currency_key", "observed_order_days", "multi_currency_orders",
                         "multi_date_orders", "cross_month_orders", "recorded_currency_keys",
                         "calendar_span_days", "incomplete_orders"]:
        if key in row:
            row[key] = int(row[key])
    for key in MONEY:
        if key in row:
            row[key] = Decimal(str(row[key]))
    for key in ["period_start", "first_order_date", "last_order_date"]:
        if key in row:
            row[key] = day(row[key])
    return row


def connect():
    import pyodbc
    driver = ODBC_DRIVER
    if driver not in pyodbc.drivers() and driver == "ODBC Driver 18 for SQL Server":
        driver = "ODBC Driver 17 for SQL Server"
    require(driver in pyodbc.drivers(), "Install Microsoft ODBC Driver 18 or 17.")
    print(f"SQL Server: {SERVER} | Database: {DATABASE}")
    return pyodbc.connect(
        f"DRIVER={{{driver}}};SERVER={SERVER};DATABASE={DATABASE};"
        "Trusted_Connection=yes;Encrypt=yes;"
        f"TrustServerCertificate={'yes' if TRUST_SERVER_CERTIFICATE else 'no'};",
        autocommit=True, timeout=15,
    )


def query(cursor, name, *params):
    cursor.execute((SQL_DIR / name).read_text(encoding="utf-8-sig"), *params)
    fields = [d[0] for d in cursor.description]
    return [normalize(dict(zip(fields, r))) for r in cursor.fetchall()]


def group_key(row):
    return row["sales_channel"], row["currency_key"]


def period_key(row, monetary):
    identity = group_key(row) if monetary else (row["sales_channel"],)
    return (row["period_start"],) + identity


def index_rows(rows, key):
    result = {key(r): r for r in rows}
    require(len(result) == len(rows), "Duplicate aggregation grain detected.")
    return result


def totals(rows, fields):
    return {f: sum(r[f] for r in rows) for f in fields}


def ratio(numerator, denominator, scale, multiplier=1):
    if denominator <= 0:
        return None
    return (Decimal(numerator) * multiplier / Decimal(denominator)).quantize(
        Decimal(scale), rounding=ROUND_HALF_UP)


def add_ratios(row):
    row.update(gross_margin_pct=ratio(row["gross_profit"], row["net_sales"], "0.000001", 100),
               avg_order_value=ratio(row["net_sales"], row["order_count"], "0.0001"),
               avg_selling_price=ratio(row["net_sales"], row["units_sold"], "0.0001"),
               discount_rate_pct=ratio(row["discount_amount"], row["extended_amount"], "0.000001", 100))
    return row


def next_month(d):
    return date(d.year + (d.month == 12), d.month % 12 + 1, 1)


def month_grid(start, end):
    d = start.replace(day=1)
    while d <= end:
        yield d
        d = next_month(d)


def end_of_period(start, grain):
    return (next_month(start) if grain == "MONTH" else date(start.year + 1, 1, 1)) - timedelta(days=1)


def bounds_status(start, end, lower, upper):
    if end < lower or start > upper:
        return "OUTSIDE_BOUNDS"
    if start < lower or end > upper:
        return "PARTIAL_BOUNDARY"
    return "WITHIN_BOUNDS"


def check(checks, category, item, expected, actual, tolerance=None):
    checks.append(dict(category=category, item=item, expected=expected, actual=actual,
                       status="PASS" if (expected == actual or (tolerance is not None and abs(expected - actual) <= tolerance)) else "FAIL",
                       tolerance=tolerance))


def compare_fields(checks, category, item, expected, actual, fields):
    for f in fields:
        check(checks, category, f"{item}/{f}", expected.get(f), actual.get(f))


def reconcile_scope(months, baseline, checks, label):
    groups = index_rows(baseline, group_key)
    check(checks, label, "channel_currency_groups", set(groups), {group_key(r) for r in months})
    for identity, expected in groups.items():
        subset = sorted([r for r in months if group_key(r) == identity], key=lambda r: r["period_start"])
        actual = totals(subset, ADDITIVE)
        if subset:
            actual.update(first_order_date=min(r["first_order_date"] for r in subset),
                          last_order_date=max(r["last_order_date"] for r in subset),
                          observed_order_days=sum(r["observed_order_days"] for r in subset))
        compare_fields(checks, label, str(identity), expected, actual, ADDITIVE + DATE_FIELDS)
        for r in subset:
            check(checks, label, f"{identity}/{r['period_start']}/currency_code", expected["currency_code"], r["currency_code"])


def reconcile_years(months, years, checks, monetary):
    def year_key(r):
        k = period_key(r, monetary)
        return (k[0].replace(month=1),) + k[1:]
    annual = index_rows(years, lambda r: period_key(r, monetary))
    check(checks, "annual", f"{'currency' if monetary else 'channel'}_keys", set(annual), {year_key(r) for r in months})
    for k, expected in annual.items():
        subset = [r for r in months if year_key(r) == k]
        fields = ADDITIVE if monetary else COUNTS
        actual = totals(subset, fields)
        if subset:
            actual.update(first_order_date=min(r["first_order_date"] for r in subset),
                          last_order_date=max(r["last_order_date"] for r in subset),
                          observed_order_days=sum(r["observed_order_days"] for r in subset))
        compare_fields(checks, "annual", str(k), expected, actual, fields + DATE_FIELDS)


def reconcile_channels(groups, channels, checks, label):
    reference = index_rows(channels, lambda r: period_key(r, False))
    check(checks, label, "channel_period_keys", set(reference), {period_key(r, False) for r in groups})
    for k, expected in reference.items():
        subset = [r for r in groups if period_key(r, False) == k]
        compare_fields(checks, label, str(k), expected, totals(subset, COUNTS), COUNTS)


def calendar_report(periods, grain, actual, channel_baseline, group_baseline, shared, monthly, monetary):
    """Keep absent observations blank, not zero; bounds do not prove completeness."""
    indexed = index_rows(actual, lambda r: period_key(r, monetary))
    monthly_index = index_rows(monthly, lambda r: period_key(r, monetary))
    identities = group_baseline if monetary else {(c,): r for c, r in channel_baseline.items()}
    output = []
    for start in periods:
        end = end_of_period(start, grain)
        for identity, baseline in sorted(identities.items()):
            channel = identity[0]
            ch = channel_baseline[channel]
            row = dict(period_start=start, period_end=end, sales_channel=channel)
            if monetary:
                row.update(currency_key=identity[1], currency_code=baseline["currency_code"])
            row.update(channel_bounds_status=bounds_status(start, end, ch["first_order_date"], ch["last_order_date"]),
                       group_bounds_status=bounds_status(start, end, baseline["first_order_date"], baseline["last_order_date"]),
                       shared_bounds_status=bounds_status(start, end, *shared))
            observed = indexed.get((start,) + identity)
            row["observation_status"] = "OBSERVED" if observed else "NO_OBSERVED_SALES"
            row["observed_months"] = sum((m,) + identity in monthly_index for m in month_grid(start, end))
            row["calendar_months"] = 1 if grain == "MONTH" else 12
            row["calendar_days"] = (end - start).days + 1
            for key in COUNTS + DATE_FIELDS + (MONEY if monetary else []):
                row[key] = observed[key] if observed else None
            if monetary:
                if observed:
                    add_ratios(row)
                else:
                    row.update({f: None for f in RATIOS})
                row["amount_basis"] = "RECORDED_AMOUNT_BY_CURRENCY_KEY"
            output.append(row)
    return output


def comparable_years(monthly_groups, monthly_channels, channel_baseline, group_baseline, months, shared):
    """Use identical calendar month numbers in each adjacent-year pair and both channels."""
    channel_index = index_rows(monthly_channels, lambda r: period_key(r, False))
    group_index = index_rows(monthly_groups, lambda r: period_key(r, True))
    years = sorted({m.year for m in months if bounds_status(m, end_of_period(m, "MONTH"), *shared) == "WITHIN_BOUNDS"})
    channel_out, group_out = [], []
    for old, new in zip(years, years[1:]):
        if new != old + 1:
            continue
        matched = [m for m in range(1, 13) if all(
            bounds_status(date(y, m, 1), end_of_period(date(y, m, 1), "MONTH"), *shared) == "WITHIN_BOUNDS"
            and all((date(y, m, 1), ch) in channel_index for ch in channel_baseline)
            for y in (old, new))]
        for monetary, identities, indexed, target in [(False, {(c,): r for c, r in channel_baseline.items()}, channel_index, channel_out),
                                                       (True, group_baseline, group_index, group_out)]:
            for identity, baseline in sorted(identities.items()):
                row = dict(base_year=old, comparison_year=new, sales_channel=identity[0])
                if monetary:
                    row.update(currency_key=identity[1], currency_code=baseline["currency_code"],
                               amount_basis="RECORDED_AMOUNT_BY_CURRENCY_KEY")
                row.update(matched_month_numbers=";".join(f"{m:02d}" for m in matched), matched_month_count=len(matched))
                subsets = [[indexed[(date(y, m, 1),) + identity] for m in matched
                            if (date(y, m, 1),) + identity in indexed] for y in (old, new)]
                row.update(base_observed_months=len(subsets[0]), comparison_observed_months=len(subsets[1]))
                full_group_bounds = all(bounds_status(date(y, m, 1), end_of_period(date(y, m, 1), "MONTH"),
                                                       baseline["first_order_date"], baseline["last_order_date"]) == "WITHIN_BOUNDS"
                                        for y in (old, new) for m in matched)
                available = bool(matched) and all(len(s) == len(matched) for s in subsets) and full_group_bounds
                row["comparison_status"] = ("AVAILABLE" if available else
                                            "NO_MATCHED_MONTHS" if not matched else
                                            "INCOMPLETE_GROUP_OBSERVATIONS" if any(len(s) != len(matched) for s in subsets)
                                            else "PARTIAL_GROUP_BOUNDS")
                metrics = ADDITIVE if monetary else COUNTS
                metrics = metrics + (RATIOS if monetary else [])
                for prefix, subset in zip(("base", "comparison"), subsets):
                    values = totals(subset, ADDITIVE if monetary else COUNTS) if available else {}
                    if monetary and available:
                        add_ratios(values)
                    row.update({f"{prefix}_{f}": values.get(f) for f in metrics})
                for f in COUNTS + (["net_sales", "gross_profit"] if monetary else []):
                    a, b = row[f"base_{f}"], row[f"comparison_{f}"]
                    row[f"{f}_change_pct"] = ratio(b - a, a, "0.000001", 100) if available else None
                if monetary:
                    a, b = row["base_gross_margin_pct"], row["comparison_gross_margin_pct"]
                    row["gross_margin_change_pp"] = b - a if a is not None and b is not None else None
                target.append(row)
    return channel_out, group_out


def publish(reports):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=REPORT_DIR) as tmp:
        for name, rows in reports.items():
            require(bool(rows), f"Empty report: {name}")
            fields = list(dict.fromkeys(k for row in rows for k in row))
            with (Path(tmp) / name).open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                for row in rows:
                    writer.writerow({k: sorted(v) if isinstance(v, set) else v for k, v in row.items()})
        for name in reports:
            (Path(tmp) / name).replace(REPORT_DIR / name)
            print(f"Saved: {name}")


def analyze(summary, baseline_all, baseline_common, old_order, fetch):
    checks = []
    require(summary["validation_status"] == "PASS" and summary["database"].lower() == DATABASE.lower(),
            "Stage 05 must pass in the same database.")
    require(summary["currency_conversion"] == "NOT_APPLIED", "Unexpected Stage 05 amount basis.")
    start, end = day(summary["all_time_start"]), day(summary["all_time_end"])
    shared = day(summary["common_period_start"]), day(summary["common_period_end"])
    print("[1/5] Revalidating order grain and observed date bounds...")
    current_order = fetch("05_sales_order_quality.sql")
    channel_baseline = index_rows(current_order, lambda r: r["sales_channel"])
    old_channels = index_rows(old_order, lambda r: r["sales_channel"])
    require(set(channel_baseline) == set(old_channels) == {"Internet", "Reseller"}, "Unexpected channel scope.")
    for channel, r in channel_baseline.items():
        compare_fields(checks, "order_grain", channel, old_channels[channel], r, list(r))
        for field in ["multi_currency_orders", "multi_date_orders", "cross_month_orders"]:
            check(checks, "order_grain", f"{channel}/{field}", 0, r[field])
    check(checks, "scope", "all_time_start", start, min(r["first_order_date"] for r in current_order))
    check(checks, "scope", "all_time_end", end, max(r["last_order_date"] for r in current_order))
    check(checks, "scope", "shared_start", shared[0], max(r["first_order_date"] for r in current_order))
    check(checks, "scope", "shared_end", shared[1], min(r["last_order_date"] for r in current_order))
    if any(r["status"] == "FAIL" for r in checks):
        publish({"06_trend_validation_failed.csv": checks})
        raise ValueError("Order grain or date bounds changed; rerun Stage 05.")
    print("[2/5] Querying monthly, annual and common-period sales...")
    monthly = fetch("06_sales_periods.sql", "MONTH", start, end)
    annual = fetch("06_sales_periods.sql", "YEAR", start, end)
    common = fetch("06_sales_periods.sql", "MONTH", *shared)
    channel_month = fetch("06_channel_periods.sql", "MONTH", start, end)
    channel_year = fetch("06_channel_periods.sql", "YEAR", start, end)
    print("[3/5] Reconciling against Stage 05 and independent annual/channel SQL totals...")
    reconcile_scope(monthly, baseline_all, checks, "all_time")
    reconcile_scope(common, baseline_common, checks, "common_period")
    reconcile_years(monthly, annual, checks, True)
    reconcile_years(channel_month, channel_year, checks, False)
    reconcile_channels(monthly, channel_month, checks, "monthly_channel")
    reconcile_channels(annual, channel_year, checks, "annual_channel")
    for field, summary_field in [("sales_lines", "sales_lines"), ("order_count", "sales_orders_channel_grain"), ("units_sold", "units_sold")]:
        check(checks, "scope", field, int(summary[summary_field]), sum(r[field] for r in monthly))
    check(checks, "scope", "common_sales_lines", int(summary["common_period_sales_lines"]), sum(r["sales_lines"] for r in common))
    for label, rows in [("monthly", monthly), ("annual", annual), ("common", common)]:
        for r in rows:
            item = str(period_key(r, True))
            check(checks, label, item + "/gross_profit", r["net_sales"] - r["product_cost"], r["gross_profit"])
            check(checks, label, item + "/net_sales", r["extended_amount"] - r["discount_amount"], r["net_sales"],
                  Decimal("0.0002") * r["sales_lines"])
    failures = sum(r["status"] == "FAIL" for r in checks)
    if failures:
        # Keep previous successful result files intact; publish only failure diagnostics separately.
        publish({"06_trend_validation_failed.csv": checks})
        raise ValueError(f"{failures} validation failures. Review 06_trend_validation_failed.csv; no trend reports replaced.")
    print("[4/5] Creating calendar coverage and matched-year comparisons...")
    group_baseline = index_rows(baseline_all, group_key)
    months = list(month_grid(start, end))
    years = [date(y, 1, 1) for y in range(start.year, end.year + 1)]
    monthly_groups = calendar_report(months, "MONTH", monthly, channel_baseline, group_baseline, shared, monthly, True)
    yearly_groups = calendar_report(years, "YEAR", annual, channel_baseline, group_baseline, shared, monthly, True)
    monthly_channels = calendar_report(months, "MONTH", channel_month, channel_baseline, group_baseline, shared, channel_month, False)
    yearly_channels = calendar_report(years, "YEAR", channel_year, channel_baseline, group_baseline, shared, channel_month, False)
    compare_channels, compare_groups = comparable_years(monthly, channel_month, channel_baseline, group_baseline, months, shared)
    shared_months = [m for m in months if bounds_status(m, end_of_period(m, "MONTH"), *shared) == "WITHIN_BOUNDS"]
    require(bool(compare_channels) and bool(compare_groups), "No adjacent years within shared bounds.")
    result_summary = dict(database=DATABASE, all_time_start=start, all_time_end=end, common_period_start=shared[0],
                          common_period_end=shared[1], calendar_months=len(months), calendar_years=len(years),
                          shared_full_bound_months=len(shared_months),
                          shared_full_bound_start=shared_months[0] if shared_months else None,
                          shared_full_bound_end=end_of_period(shared_months[-1], "MONTH") if shared_months else None,
                          sales_lines=sum(r["sales_lines"] for r in monthly),
                          order_count=sum(r["order_count"] for r in monthly), units_sold=sum(r["units_sold"] for r in monthly),
                          monthly_observed_group_rows=len(monthly), yearly_observed_group_rows=len(annual),
                          monthly_observed_channel_rows=len(channel_month), yearly_observed_channel_rows=len(channel_year),
                          available_channel_comparisons=sum(r["comparison_status"] == "AVAILABLE" for r in compare_channels),
                          available_currency_comparisons=sum(r["comparison_status"] == "AVAILABLE" for r in compare_groups),
                          validation_checks=len(checks), failed_checks=0, validation_status="PASS", currency_conversion="NOT_APPLIED")
    print("[5/5] Publishing validated trend reports...")
    return {"06_monthly_sales.csv": monthly_groups, "06_yearly_sales.csv": yearly_groups,
            "06_monthly_channel_activity.csv": monthly_channels, "06_yearly_channel_activity.csv": yearly_channels,
            "06_comparable_channel_years.csv": compare_channels, "06_comparable_currency_years.csv": compare_groups,
            "06_trend_summary.csv": [result_summary], "06_trend_validation.csv": checks}


def main():
    print("Stage 06 - Monthly & Yearly Sales Trends")
    summaries = read_csv("05_kpi_summary.csv")
    require(len(summaries) == 1, "Invalid Stage 05 summary.")
    baseline_all = [normalize(r) for r in read_csv("05_sales_kpis_all_time.csv")]
    baseline_common = [normalize(r) for r in read_csv("05_sales_kpis_common_period.csv")]
    old_order = [normalize(r) for r in read_csv("05_sales_order_quality.csv")]
    connection = connect()
    try:
        reports = analyze(summaries[0], baseline_all, baseline_common, old_order,
                          lambda filename, *params: query(connection.cursor(), filename, *params))
    finally:
        connection.close()
    publish(reports)
    print(f"Overall status: PASS | {len(reports['06_trend_validation.csv']):,} checks")
    print("SQL warehouse and prepared source data were not modified.")


if __name__ == "__main__":
    main()
