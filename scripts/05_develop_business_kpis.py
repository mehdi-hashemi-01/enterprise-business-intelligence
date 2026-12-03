from pathlib import Path
from datetime import date, datetime
from decimal import Decimal
import csv
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql"
REPORT_DIR = ROOT / "reports" / "tables"

# Match the settings used for the successful Stage 04 deployment.
SERVER = r"DESKTOP-3BQLPR5"
DATABASE = "EnterpriseBI_Portfolio"
ODBC_DRIVER = "ODBC Driver 18 for SQL Server"
TRUST_SERVER_CERTIFICATE = True  # Local development only.

MONEY_FIELDS = [
    "extended_amount", "discount_amount", "net_sales", "product_cost",
    "gross_profit", "tax_amount", "freight_amount",
]
CONTROL_FIELDS = [
    "sales_lines", "order_count", "units_sold", "active_products", "active_buyers",
    "first_order_date", "last_order_date", "observed_order_days",
] + MONEY_FIELDS
MONEY_TOLERANCE = Decimal("0.0001")
PERCENT_TOLERANCE = Decimal("0.000001")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(filename):
    path = REPORT_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(f"Run Stage 04 first. Missing report: {path}")
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def get_stage04_baseline():
    summary = read_csv("04_sql_load_summary.csv")
    require(len(summary) == 1 and summary[0]["load_status"] == "PASS",
            "Stage 04 must have a successful committed load.")
    baseline = summary[0]
    require(baseline["database"].lower() == DATABASE.lower(),
            "Stage 04 report database and configured DATABASE do not match.")
    tables = read_csv("04_sql_table_reconciliation.csv")
    expected = {r["table"]: int(r["sql_rows"]) for r in tables}
    require(len(tables) == len(expected) == 21 and all(r["status"] == "PASS" for r in tables),
            "Stage 04 table reconciliation is incomplete.")
    require(sum(expected.values()) == int(baseline["sql_rows"]),
            "Stage 04 table counts do not match its summary.")
    require(int(baseline["tables_loaded"]) == 21 and int(baseline["columns_loaded"]) == 279
            and int(baseline["primary_keys"]) == 21
            and int(baseline["trusted_foreign_keys"]) == 39
            and int(baseline["reporting_views"]) == 5,
            "Stage 04 does not describe the expected warehouse model.")
    return expected, baseline


def connect():
    try:
        import pyodbc
    except ImportError:
        raise SystemExit("Install pyodbc in the current PyCharm interpreter.")
    driver = ODBC_DRIVER
    drivers = pyodbc.drivers()
    if driver not in drivers and driver == "ODBC Driver 18 for SQL Server":
        if "ODBC Driver 17 for SQL Server" in drivers:
            driver = "ODBC Driver 17 for SQL Server"
    require(driver in drivers, "Install Microsoft ODBC Driver 18 or 17 for SQL Server.")
    print(f"Connecting to {SERVER} | {DATABASE}")
    # Stage 05 does not create, drop or modify a database or any table.
    return pyodbc.connect(
        f"DRIVER={{{driver}}};SERVER={SERVER};DATABASE={DATABASE};"
        "Trusted_Connection=yes;Encrypt=yes;"
        f"TrustServerCertificate={'yes' if TRUST_SERVER_CERTIFICATE else 'no'};",
        autocommit=True, timeout=15,
    )


def query(cursor, filename, *parameters):
    sql = (SQL_DIR / filename).read_text(encoding="utf-8-sig")
    cursor.execute(sql, *parameters)
    fields = [d[0] for d in cursor.description]
    require(len(fields) == len(set(fields)), f"Duplicate result names in {filename}")
    return [dict(zip(fields, row)) for row in cursor.fetchall()]


def as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def group_key(row):
    return row["sales_channel"], int(row["currency_key"])


def check(checks, area, metric, expected, actual, group="", tolerance=None):
    if tolerance is None:
        passed = expected == actual
    elif expected is None or actual is None:
        passed = expected is None and actual is None
    else:
        passed = abs(Decimal(str(actual)) - Decimal(str(expected))) <= tolerance
    checks.append({
        "area": area, "group": group, "metric": metric,
        "expected": expected, "actual": actual,
        "tolerance": "" if tolerance is None else tolerance,
        "status": "PASS" if passed else "FAIL",
    })
    return passed


def validate_warehouse(cursor, expected, checks):
    rows = query(cursor, "05_model_status.sql")
    require(len(rows) == 1, "Could not read SQL Server model metadata.")
    model = rows[0]
    check(checks, "model", "database_name", DATABASE.lower(), model["database_name"].lower())
    for col, value in {
        "warehouse_tables": 21, "warehouse_columns": 279,
        "primary_keys": 21, "foreign_keys": 39,
        "trusted_foreign_keys": 39, "reporting_views": 5,
    }.items():
        check(checks, "model", col, value, int(model[col]))
    actual = query(cursor, "05_source_counts.sql")
    counts = {r["table_name"]: int(r["row_count"]) for r in actual}
    check(checks, "model", "table_scope", sorted(expected), sorted(counts))
    for table, count in expected.items():
        check(checks, "source_counts", "rows", count, counts.get(table), table)
    require(all(r["status"] == "PASS" for r in checks),
            "SQL Server deployment no longer matches Stage 04. Inspect the validation report.")
    return counts


def validate_ratio(checks, area, group, metric, numerator, denominator, actual,
                   tolerance, factor=Decimal(1), allowed=True):
    expected = (Decimal(str(numerator)) * factor / Decimal(str(denominator))
                if allowed and denominator > 0 else None)
    check(checks, area, metric, expected, actual, group, tolerance)


def validate_sales_scope(checks, scope_name, result, source, start, end):
    area = f"sales_{scope_name}"
    a = {group_key(r): r for r in result}
    b = {group_key(r): r for r in source}
    check(checks, area, "unique_kpi_groups", len(result), len(a))
    check(checks, area, "unique_source_groups", len(source), len(b))
    check(checks, area, "channel_currency_scope", sorted(b), sorted(a))
    for key in sorted(set(a) & set(b)):
        r, s = a[key], b[key]
        group = f"{key[0]} | CurrencyKey {key[1]}"
        for metric in CONTROL_FIELDS:
            check(checks, area, metric, s[metric], r[metric], group)
        check(checks, area, "gross_profit_identity",
              r["net_sales"] - r["product_cost"], r["gross_profit"], group)
        # DiscountAmount was a float in the source and is rounded to four
        # decimals per line here. Bound the observed aggregate residual.
        residual = r["extended_amount"] - r["discount_amount"] - r["net_sales"]
        check(checks, area, "discount_reconciliation_residual", Decimal(0), residual,
              group, Decimal("0.0002") * r["sales_lines"])
        check(checks, area, "order_completeness_range", True,
              0 <= r["incomplete_orders"] <= r["order_count"] <= r["sales_lines"], group)
        check(checks, area, "date_scope", True,
              start <= as_date(r["first_order_date"]) <= as_date(r["last_order_date"]) <= end, group)
        validate_ratio(checks, area, group, "gross_margin_pct", r["gross_profit"],
                       r["net_sales"], r["gross_margin_pct"], PERCENT_TOLERANCE, Decimal(100))
        validate_ratio(checks, area, group, "avg_order_value", r["net_sales"],
                       r["order_count"], r["avg_order_value"], MONEY_TOLERANCE,
                       allowed=r["incomplete_orders"] == 0)
        validate_ratio(checks, area, group, "avg_selling_price", r["net_sales"],
                       r["units_sold"], r["avg_selling_price"], MONEY_TOLERANCE)
        validate_ratio(checks, area, group, "discount_rate_pct", r["discount_amount"],
                       r["extended_amount"], r["discount_rate_pct"], PERCENT_TOLERANCE, Decimal(100))


def sales_scope(cursor, checks, name, start, end):
    print(f"    {name}: {start} to {end}", flush=True)
    results = query(cursor, "05_sales_kpis.sql", start, end)
    source = query(cursor, "05_sales_reconciliation.sql", start, end)
    require(bool(results) and bool(source), f"No sales available for {name}.")
    validate_sales_scope(checks, name, results, source, start, end)
    for row in results:
        row["scope"] = name
        row["scope_start"] = start
        row["scope_end"] = end
        row["buyer_type"] = "Customer" if row["sales_channel"] == "Internet" else "Reseller"
        row["aov_status"] = ("INCOMPLETE_ORDER_GROUP" if row["incomplete_orders"] > 0
                             else "AVAILABLE" if row["avg_order_value"] is not None
                             else "UNDEFINED")
        row["amount_basis"] = "RECORDED_AMOUNT_BY_CURRENCY_KEY"
    return results


def validate_order_quality(checks, orders, groups, counts):
    by_channel = {r["sales_channel"]: r for r in orders}
    check(checks, "orders", "channel_scope", ["Internet", "Reseller"], sorted(by_channel))
    for channel, table in [("Internet", "FactInternetSales"), ("Reseller", "FactResellerSales")]:
        r = by_channel[channel]
        subset = [g for g in groups if g["sales_channel"] == channel]
        check(checks, "orders", "sales_lines_vs_fact", counts[table], r["sales_lines"], channel)
        check(checks, "orders", "sales_lines_vs_groups", r["sales_lines"],
              sum(g["sales_lines"] for g in subset), channel)
        check(checks, "orders", "units_vs_groups", r["units_sold"],
              sum(g["units_sold"] for g in subset), channel)
        check(checks, "orders", "currency_groups", r["recorded_currency_keys"], len(subset), channel)
        segmented = sum(g["order_count"] for g in subset)
        check(checks, "orders", "order_membership", True,
              segmented >= r["order_count"] and
              (r["multi_currency_orders"] > 0 or segmented == r["order_count"]), channel)
        check(checks, "orders", "order_quality_counts", True,
              0 <= r["multi_currency_orders"] <= r["order_count"] <= r["sales_lines"]
              and 0 <= r["cross_month_orders"] <= r["multi_date_orders"] <= r["order_count"],
              channel)
        check(checks, "orders", "observed_days_within_span", True,
              0 < r["observed_order_days"] <= r["calendar_span_days"], channel)
        r["gap_days_without_observed_orders"] = r["calendar_span_days"] - r["observed_order_days"]


def validate_rate_coverage(checks, coverage, sales):
    expected = {group_key(r): r["sales_lines"] for r in sales}
    actual = {group_key(r): r for r in coverage}
    check(checks, "rate_coverage", "channel_currency_scope", sorted(expected), sorted(actual))
    check(checks, "rate_coverage", "unique_groups", len(coverage), len(actual))
    for key in sorted(set(expected) & set(actual)):
        r = actual[key]
        group = f"{key[0]} | CurrencyKey {key[1]}"
        check(checks, "rate_coverage", "sales_lines", expected[key], r["sales_lines"], group)
        check(checks, "rate_coverage", "line_partition", r["sales_lines"],
              r["matched_rate_lines"] + r["missing_rate_lines"], group)
        check(checks, "rate_coverage", "matched_partition", r["matched_rate_lines"],
              r["positive_rate_lines"] + r["nonpositive_rate_lines"], group)
        check(checks, "rate_coverage", "counts_nonnegative", True,
              min(r["matched_rate_lines"], r["missing_rate_lines"],
                  r["positive_rate_lines"], r["nonpositive_rate_lines"]) >= 0, group)
        validate_ratio(checks, "rate_coverage", group, "matched_rate_pct",
                       r["matched_rate_lines"], r["sales_lines"],
                       r["matched_rate_pct"], PERCENT_TOLERANCE, Decimal(100))
        r["conversion_status"] = "NOT_APPLIED"


def validate_readiness(checks, counts, baseline, quota, finance, inventory):
    check(checks, "quota", "quota_record_count", counts["FactSalesQuota"],
          sum(r["quota_records"] for r in quota))
    check(checks, "quota", "repeated_quota_records", int(baseline["repeated_quota_grain_rows"]),
          sum(r["repeated_quota_records"] for r in quota))
    for r in quota:
        group = f"{r['calendar_year']} Q{r['calendar_quarter']}"
        check(checks, "quota", "grain_partition", r["employee_quarter_groups"],
              r["repeated_groups"] + r["unique_quota_groups"], group)
        check(checks, "quota", "quota_record_partition", r["quota_records"],
              r["repeated_quota_records"] + r["unique_quota_groups"], group)
        check(checks, "quota", "sales_coverage_partition", r["employee_quarter_groups"],
              r["groups_with_sales"] + r["groups_without_observed_sales"], group)
        check(checks, "quota", "unique_sales_groups", True,
              0 <= r["unique_groups_with_sales"] <= min(r["unique_quota_groups"], r["groups_with_sales"]),
              group)
        r["attainment_status"] = "DEFERRED_CURRENCY_AND_QUOTA_POLICY"
    check(checks, "finance", "finance_record_count", counts["FactFinance"],
          sum(r["finance_records"] for r in finance))
    for r in finance:
        group = f"Scenario {r['scenario_key']} | CurrencyKey {r['organization_currency_key']}"
        check(checks, "finance", "signed_amount_partition", r["finance_records"],
              r["negative_amount_records"] + r["zero_amount_records"] + r["positive_amount_records"], group)
        r["variance_status"] = "DEFERRED_ACCOUNT_AND_CURRENCY_POLICY"
    check(checks, "inventory", "inventory_record_count", counts["FactProductInventory"],
          inventory["inventory_records"])
    check(checks, "inventory", "negative_balance_records", int(baseline["negative_inventory_rows"]),
          inventory["negative_balance_records"])
    check(checks, "inventory", "snapshot_key_uniqueness", inventory["snapshot_products"],
          inventory["snapshot_records"])
    check(checks, "inventory", "snapshot_balance_partition", inventory["snapshot_products"],
          inventory["negative_products"] + inventory["zero_balance_products"] + inventory["positive_balance_products"])
    check(checks, "inventory", "product_coverage", inventory["observed_products"],
          inventory["snapshot_products"] + inventory["products_not_observed_on_latest_date"])
    check(checks, "inventory", "snapshot_coverage_nonnegative", True,
          inventory["products_not_observed_on_latest_date"] >= 0)
    inventory["snapshot_product_coverage_pct"] = (
        Decimal(100) * Decimal(inventory["snapshot_products"]) / Decimal(inventory["observed_products"])
    ).quantize(Decimal("0.000001"))
    inventory["negative_balance_record_pct"] = (
        Decimal(100) * Decimal(inventory["negative_balance_records"]) / Decimal(inventory["inventory_records"])
    ).quantize(Decimal("0.000001"))


def write_csv(path, rows):
    require(bool(rows), f"No rows available for {path.name}")
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def publish(reports):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="stage05_", dir=REPORT_DIR) as temporary:
        temp = Path(temporary)
        for name, rows in reports.items():
            write_csv(temp / name, rows)
        for name in reports:
            (temp / name).replace(REPORT_DIR / name)
            print("Saved:", name)


def build_reports(cursor, expected, baseline, checks):
    print("[1/5] Verifying the deployed warehouse...", flush=True)
    counts = validate_warehouse(cursor, expected, checks)

    print("[2/5] Calculating order grain and observed date coverage...", flush=True)
    orders = query(cursor, "05_sales_order_quality.sql")
    require(len(orders) == 2 and {r["sales_channel"] for r in orders} == {"Internet", "Reseller"},
            "Both sales channels must be present.")
    starts = [as_date(r["first_order_date"]) for r in orders]
    ends = [as_date(r["last_order_date"]) for r in orders]
    all_start, all_end = min(starts), max(ends)
    common_start, common_end = max(starts), min(ends)
    require(common_start <= common_end, "No common recorded date bounds for the two channels.")

    print("[3/5] Calculating and reconciling sales KPIs...", flush=True)
    all_time = sales_scope(cursor, checks, "all_time", all_start, all_end)
    common = sales_scope(cursor, checks, "common_period", common_start, common_end)
    validate_order_quality(checks, orders, all_time, counts)
    check(checks, "sales_common_period", "both_channels_present", ["Internet", "Reseller"],
          sorted({r["sales_channel"] for r in common}))
    all_counts = {group_key(r): r["sales_lines"] for r in all_time}
    for r in common:
        key = group_key(r)
        check(checks, "sales_common_period", "subset_of_all_time", True,
              key in all_counts and r["sales_lines"] <= all_counts[key],
              f"{key[0]} | CurrencyKey {key[1]}")

    print("[4/5] Auditing exchange-rate coverage...", flush=True)
    coverage = query(cursor, "05_sales_currency_coverage.sql")
    validate_rate_coverage(checks, coverage, all_time)

    print("[5/5] Calculating reporting readiness for quota, finance and inventory...", flush=True)
    quota = query(cursor, "05_quota_readiness.sql")
    finance = query(cursor, "05_finance_readiness.sql")
    inv = query(cursor, "05_inventory_kpis.sql")
    require(bool(quota) and bool(finance) and len(inv) == 1, "Readiness reports are incomplete.")
    inventory = inv[0]
    validate_readiness(checks, counts, baseline, quota, finance, inventory)

    failed = sum(r["status"] == "FAIL" for r in checks)
    summary = [{
        "database": DATABASE,
        "warehouse_rows": sum(counts.values()),
        "sales_lines": sum(r["sales_lines"] for r in orders),
        "sales_orders_channel_grain": sum(r["order_count"] for r in orders),
        "units_sold": sum(r["units_sold"] for r in orders),
        "all_time_start": all_start, "all_time_end": all_end,
        "common_period_start": common_start, "common_period_end": common_end,
        "common_period_sales_lines": sum(r["sales_lines"] for r in common),
        "all_time_channel_currency_groups": len(all_time),
        "common_period_channel_currency_groups": len(common),
        "multi_currency_orders": sum(r["multi_currency_orders"] for r in orders),
        "multi_date_orders": sum(r["multi_date_orders"] for r in orders),
        "all_time_aov_unavailable_groups": sum(r["avg_order_value"] is None for r in all_time),
        "common_period_aov_unavailable_groups": sum(r["avg_order_value"] is None for r in common),
        "matched_currency_rate_lines": sum(r["matched_rate_lines"] for r in coverage),
        "missing_currency_rate_lines": sum(r["missing_rate_lines"] for r in coverage),
        "nonpositive_matched_rate_lines": sum(r["nonpositive_rate_lines"] for r in coverage),
        "quota_records": sum(r["quota_records"] for r in quota),
        "quota_employee_quarter_groups": sum(r["employee_quarter_groups"] for r in quota),
        "repeated_quota_groups": sum(r["repeated_groups"] for r in quota),
        "quota_groups_with_observed_sales": sum(r["groups_with_sales"] for r in quota),
        "finance_records": sum(r["finance_records"] for r in finance),
        "inventory_records": inventory["inventory_records"],
        "negative_inventory_records": inventory["negative_balance_records"],
        "latest_inventory_snapshot_date": inventory["latest_observed_date"],
        "latest_inventory_snapshot_products": inventory["snapshot_products"],
        "validation_checks": len(checks), "failed_checks": failed,
        "validation_status": "PASS" if failed == 0 else "FAIL",
        "currency_conversion": "NOT_APPLIED",
    }]
    reports = {
        "05_kpi_summary.csv": summary,
        "05_sales_kpis_all_time.csv": all_time,
        "05_sales_kpis_common_period.csv": common,
        "05_sales_order_quality.csv": orders,
        "05_currency_rate_coverage.csv": coverage,
        "05_quota_readiness.csv": quota,
        "05_finance_readiness.csv": finance,
        "05_inventory_kpis.csv": [inventory],
        "05_kpi_validation.csv": checks,
    }
    return reports, failed


def main():
    print("Stage 05 - SQL Analytics & Business KPI Development")
    expected, baseline = get_stage04_baseline()
    checks = []
    connection = connect()
    try:
        reports, failed = build_reports(connection.cursor(), expected, baseline, checks)
        if failed:
            # The exception handler publishes diagnostics, not unverified KPIs.
            raise ValueError(f"{failed} reconciliation checks failed. KPI reports were not published.")
        publish(reports)
        s = reports["05_kpi_summary.csv"][0]
        print(f"\nPASS | {s['validation_checks']:,} checks | {s['sales_lines']:,} sales lines")
        print(f"Common date bounds: {s['common_period_start']} to {s['common_period_end']}")
        print("No currency conversion or database changes were performed.")
    except Exception:
        if checks and any(r["status"] == "FAIL" for r in checks):
            publish({"05_kpi_validation.csv": checks})
        print("Any older KPI reports do not represent this unsuccessful attempt.")
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    main()
