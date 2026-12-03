from pathlib import Path
from decimal import Decimal
import tempfile

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports" / "tables"

# Expected reporting grains (not a claim that SQL constraints were enforced).
KEYS = {
    "DimDate": ["DateKey"],
    "DimProduct": ["ProductKey"],
    "DimProductCategory": ["ProductCategoryKey"],
    "DimProductSubcategory": ["ProductSubcategoryKey"],
    "DimCustomer": ["CustomerKey"],
    "DimGeography": ["GeographyKey"],
    "DimReseller": ["ResellerKey"],
    "DimEmployee": ["EmployeeKey"],
    "DimSalesTerritory": ["SalesTerritoryKey"],
    "DimPromotion": ["PromotionKey"],
    "DimCurrency": ["CurrencyKey"],
    "DimAccount": ["AccountKey"],
    "DimOrganization": ["OrganizationKey"],
    "DimDepartmentGroup": ["DepartmentGroupKey"],
    "DimScenario": ["ScenarioKey"],
    "FactInternetSales": ["SalesOrderNumber", "SalesOrderLineNumber"],
    "FactResellerSales": ["SalesOrderNumber", "SalesOrderLineNumber"],
    "FactFinance": ["FinanceKey"],
    "FactSalesQuota": ["SalesQuotaKey"],
    "FactProductInventory": ["ProductKey", "DateKey"],
    "FactCurrencyRate": ["CurrencyKey", "DateKey"],
}

# Child column, parent table, parent column, blank allowed by this model.
RELATIONSHIPS = {
    "DimProduct": [
        ("ProductSubcategoryKey", "DimProductSubcategory", "ProductSubcategoryKey", True),
    ],
    "DimProductSubcategory": [
        ("ProductCategoryKey", "DimProductCategory", "ProductCategoryKey", False),
    ],
    "DimCustomer": [("GeographyKey", "DimGeography", "GeographyKey", False)],
    "DimReseller": [("GeographyKey", "DimGeography", "GeographyKey", False)],
    "DimGeography": [("SalesTerritoryKey", "DimSalesTerritory", "SalesTerritoryKey", False)],
    "DimEmployee": [
        ("ParentEmployeeKey", "DimEmployee", "EmployeeKey", True),
        ("SalesTerritoryKey", "DimSalesTerritory", "SalesTerritoryKey", False),
    ],
    "DimAccount": [("ParentAccountKey", "DimAccount", "AccountKey", True)],
    "DimOrganization": [
        ("ParentOrganizationKey", "DimOrganization", "OrganizationKey", True),
        ("CurrencyKey", "DimCurrency", "CurrencyKey", False),
    ],
    "DimDepartmentGroup": [
        ("ParentDepartmentGroupKey", "DimDepartmentGroup", "DepartmentGroupKey", True),
    ],
    "FactFinance": [
        ("DateKey", "DimDate", "DateKey", False),
        ("OrganizationKey", "DimOrganization", "OrganizationKey", False),
        ("DepartmentGroupKey", "DimDepartmentGroup", "DepartmentGroupKey", False),
        ("ScenarioKey", "DimScenario", "ScenarioKey", False),
        ("AccountKey", "DimAccount", "AccountKey", False),
    ],
    "FactSalesQuota": [
        ("EmployeeKey", "DimEmployee", "EmployeeKey", False),
        ("DateKey", "DimDate", "DateKey", False),
    ],
    "FactProductInventory": [
        ("ProductKey", "DimProduct", "ProductKey", False),
        ("DateKey", "DimDate", "DateKey", False),
    ],
    "FactCurrencyRate": [
        ("CurrencyKey", "DimCurrency", "CurrencyKey", False),
        ("DateKey", "DimDate", "DateKey", False),
    ],
}

SALES_LINKS = [
    ("ProductKey", "DimProduct", "ProductKey", False),
    ("OrderDateKey", "DimDate", "DateKey", False),
    ("DueDateKey", "DimDate", "DateKey", False),
    ("ShipDateKey", "DimDate", "DateKey", False),
    ("PromotionKey", "DimPromotion", "PromotionKey", False),
    ("CurrencyKey", "DimCurrency", "CurrencyKey", False),
    ("SalesTerritoryKey", "DimSalesTerritory", "SalesTerritoryKey", False),
]
RELATIONSHIPS["FactInternetSales"] = SALES_LINKS + [
    ("CustomerKey", "DimCustomer", "CustomerKey", False),
]
RELATIONSHIPS["FactResellerSales"] = SALES_LINKS + [
    ("ResellerKey", "DimReseller", "ResellerKey", False),
    ("EmployeeKey", "DimEmployee", "EmployeeKey", False),
]

DATE_PAIRS = {
    "DimDate": [("DateKey", "FullDateAlternateKey")],
    "FactInternetSales": [
        ("OrderDateKey", "OrderDate"), ("DueDateKey", "DueDate"),
        ("ShipDateKey", "ShipDate"),
    ],
    "FactResellerSales": [
        ("OrderDateKey", "OrderDate"), ("DueDateKey", "DueDate"),
        ("ShipDateKey", "ShipDate"),
    ],
    "FactFinance": [("DateKey", "Date")],
    "FactSalesQuota": [("DateKey", "Date")],
    "FactProductInventory": [("DateKey", "MovementDate")],
    "FactCurrencyRate": [("DateKey", "Date")],
}

INTEGER_LIMITS = {
    "tinyint": (0, 255), "smallint": (-32768, 32767),
    "int": (-2147483648, 2147483647),
}
MONEY_TOLERANCE = Decimal("0.0001")
DISCOUNT_TOLERANCE = Decimal("0.01")

table_report = []
key_report = []
relationship_report = []
rule_report = []
dimensions = {}


def status(issues, severity="ERROR", checked=1):
    if issues:
        return "FAIL" if severity == "ERROR" else "REVIEW"
    return "PASS" if checked else "SKIP"


def add_rule(table, rule, severity, rows, checked, violations, detail):
    rule_report.append({
        "table": table,
        "rule": rule,
        "severity": severity,
        "rows": int(rows),
        "checked_rows": int(checked),
        "skipped_rows": int(rows - checked),
        "violations": int(violations),
        "status": status(violations, severity, checked),
        "description": detail,
    })


def numeric(series):
    return pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan)


def dates(series):
    return pd.to_datetime(series, format="mixed", errors="coerce")


def check_types(table, df, columns):
    # CSVs contain text, so re-check the logical types from the preparation profile.
    for row in columns.itertuples(index=False):
        col = row.column
        sql_type = row.sql_type
        series = df[col]
        populated = series.ne("")
        if sql_type in INTEGER_LIMITS:
            low, high = INTEGER_LIMITS[sql_type]
            good = series.str.fullmatch(r"-?(?:0|[1-9][0-9]*)") & numeric(series).between(low, high)
        elif sql_type == "bit":
            good = series.isin(["0", "1"])
        elif sql_type == "money":
            good = series.str.fullmatch(r"-?[0-9]+\.[0-9]{4}")
            # Decimal avoids a floating-point boundary check on SQL money.
            limits = series[good].map(
                lambda value: Decimal("-922337203685477.5808") <= Decimal(value)
                <= Decimal("922337203685477.5807")
            )
            good.loc[good] = limits
        elif sql_type == "float":
            good = numeric(series).notna()
        elif sql_type in ("date", "datetime"):
            pattern = (r"[0-9]{4}-[0-9]{2}-[0-9]{2}" if sql_type == "date" else
                       r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{6}")
            good = series.str.fullmatch(pattern) & dates(series).notna()
        else:
            continue
        add_rule(table, f"TYPE:{col}", "ERROR", len(df), populated.sum(),
                 (populated & ~good).sum(), f"Canonical prepared {sql_type} values")


def check_table(table, df, expected, columns):
    blanks = df.eq("").sum()
    text_columns = columns.loc[
        columns["sql_type"].isin(["nvarchar", "varchar", "nchar", "char"]), "column"
    ]
    whitespace_only = sum(
        int((df[col].ne("") & df[col].str.strip().eq("")).sum())
        for col in text_columns
    )
    expected_blanks = pd.to_numeric(
        columns.set_index("column")["prepared_empty_fields"]
    ).astype(int)
    blank_differences = int(blanks.ne(expected_blanks.reindex(df.columns)).sum())
    duplicates = int(df.duplicated(keep=False).sum())
    extra_duplicates = int(df.duplicated().sum())
    mismatch = (
        len(df) != int(expected.prepared_rows)
        or len(df.columns) != int(expected.prepared_columns)
        or int(blanks.sum()) != int(expected.prepared_empty_fields)
        or blank_differences > 0
        or whitespace_only > 0
    )
    table_report.append({
        "table": table, "type": expected.type,
        "expected_rows": int(expected.prepared_rows), "actual_rows": len(df),
        "expected_columns": int(expected.prepared_columns), "actual_columns": len(df.columns),
        "expected_empty_fields": int(expected.prepared_empty_fields),
        "actual_empty_fields": int(blanks.sum()),
        "columns_with_empty_count_mismatch": blank_differences,
        "whitespace_only_fields": whitespace_only,
        "duplicate_record_rows": duplicates, "extra_duplicate_records": extra_duplicates,
        "profile_status": "FAIL" if mismatch else "PASS",
        "duplicate_status": status(duplicates, checked=len(df)),
    })


def check_key(table, df, columns, key_type="REPORTING_KEY", severity="ERROR"):
    blank = df[columns].eq("").any(axis=1)
    complete = df.loc[~blank, columns]
    duplicate_rows = int(complete.duplicated(keep=False).sum())
    duplicate_excess = int(complete.duplicated().sum())
    missing = int(blank.sum())
    key_report.append({
        "table": table, "key_type": key_type, "columns": " + ".join(columns),
        "severity": severity, "rows": len(df), "blank_key_rows": missing,
        "complete_key_rows": len(complete),
        "distinct_complete_keys": len(complete) - duplicate_excess,
        "duplicate_key_rows": duplicate_rows,
        "extra_duplicate_key_rows": duplicate_excess,
        "status": status(missing + duplicate_rows, severity, len(df)),
    })


def check_relationship(table, df, child_col, parent, parent_col, optional):
    # Count matches rather than materializing a potentially multiplying JOIN.
    parent_keys = dimensions[parent][parent_col]
    parent_counts = parent_keys[parent_keys.ne("")].value_counts()
    child = df[child_col]
    blank = child.eq("")
    matches = child.map(parent_counts).fillna(0).astype("int64")
    orphan = (~blank & matches.eq(0))
    matched = (~blank & matches.gt(0))
    multiple = (~blank & matches.gt(1))
    missing = 0 if optional else int(blank.sum())
    extra_rows = int((matches - 1).clip(lower=0).sum())
    relationship_report.append({
        "child_table": table, "child_column": child_col,
        "parent_table": parent, "parent_column": parent_col,
        "blank_allowed": optional, "child_rows": len(df),
        "blank_child_keys": int(blank.sum()), "required_blank_keys": missing,
        "nonblank_child_keys": int((~blank).sum()),
        "matched_child_rows": int(matched.sum()), "orphan_rows": int(orphan.sum()),
        "match_rate_pct": round(100 * matched.sum() / (~blank).sum(), 4)
        if (~blank).any() else "",
        "parent_blank_keys": int(parent_keys.eq("").sum()),
        "parent_duplicate_key_values": int(parent_counts.gt(1).sum()),
        "child_rows_with_multiple_matches": int(multiple.sum()),
        "projected_inner_join_rows": int(matches.sum()),
        "projected_left_join_rows": len(df) + extra_rows,
        "extra_left_join_rows": extra_rows,
        "status": status(missing + int(orphan.sum()) + int(multiple.sum())
                         + int(parent_keys.eq("").sum()) + int(parent_counts.gt(1).sum()),
                         checked=len(df)),
    })


def compare_dates(table, df, first, second, severity):
    left, right = dates(df[first]), dates(df[second])
    eligible = left.notna() & right.notna()
    add_rule(table, f"{first} <= {second}", severity, len(df), eligible.sum(),
             (eligible & left.gt(right)).sum(), "Calendar/chronological ordering")


def check_range(table, df, col, low=None, high=None, strict_low=False, severity="REVIEW"):
    values = numeric(df[col])
    eligible = values.notna()
    bad = pd.Series(False, index=df.index)
    if low is not None:
        bad |= values.le(low) if strict_low else values.lt(low)
    if high is not None:
        bad |= values.gt(high)
    lower = "" if low is None else f"{'>' if strict_low else '>='} {low}"
    upper = "" if high is None else f"<= {high}"
    add_rule(table, f"RANGE:{col}", severity, len(df), eligible.sum(),
             (eligible & bad).sum(), f"Expected range {lower} {upper}".strip())


def check_formula(table, df, name, columns, formula, tolerance, severity):
    # Parse only finite numeric values; do arithmetic in Decimal, not binary floats.
    eligible = pd.Series(True, index=df.index)
    for col in columns:
        eligible &= numeric(df[col]).notna()
    violations = 0
    for row in df.loc[eligible, columns].itertuples(index=False, name=None):
        values = [Decimal(value) for value in row]
        if abs(formula(*values)) > tolerance:
            violations += 1
    add_rule(table, name, severity, len(df), eligible.sum(), violations,
             f"Absolute residual must be <= {tolerance}")


def check_hierarchy(table, df, parent_col):
    key = KEYS[table][0]
    if df[key].eq("").any() or df[key].duplicated().any():
        add_rule(table, "HIERARCHY_CYCLE", "ERROR", len(df), 0, 0,
                 "Skipped because hierarchy keys are not complete and unique")
        return
    parents = dict(zip(df[key], df[parent_col]))
    cycle_nodes = set()
    processed = set()
    for node in parents:
        path = {}
        current = node
        while current and current in parents and current not in processed:
            if current in path:
                cycle_nodes.update(list(path)[path[current]:])
                break
            path[current] = len(path)
            current = parents[current]
        processed.update(path)
    add_rule(table, "HIERARCHY_CYCLE", "ERROR", len(df), len(df), len(cycle_nodes),
             "Rows belonging to a cycle, including self-parent links; blank roots allowed")


def check_business_rules(table, df):
    required = {col for _, col in DATE_PAIRS.get(table, [])}
    if table in ("FactInternetSales", "FactResellerSales"):
        required.update(["OrderQuantity", "UnitPrice", "ExtendedAmount",
                         "UnitPriceDiscountPct", "DiscountAmount", "ProductStandardCost",
                         "TotalProductCost", "SalesAmount", "TaxAmt", "Freight"])
    elif table == "FactFinance":
        required.add("Amount")
    elif table == "FactSalesQuota":
        required.update(["SalesAmountQuota", "CalendarYear", "CalendarQuarter"])
    elif table == "FactProductInventory":
        required.update(["UnitCost", "UnitsIn", "UnitsOut", "UnitsBalance"])
    elif table == "FactCurrencyRate":
        required.update(["AverageRate", "EndOfDayRate"])
    if required:
        missing = df[sorted(required)].eq("").any(axis=1)
        add_rule(table, "REQUIRED_ANALYTICAL_FIELDS", "ERROR", len(df), len(df),
                 missing.sum(), "Rows with blank required dates or analytical values: "
                 + ", ".join(sorted(required)))

    for key, col in DATE_PAIRS.get(table, []):
        parsed = dates(df[col])
        eligible = parsed.notna() & df[key].ne("")
        same = df[key].eq(parsed.dt.strftime("%Y%m%d"))
        add_rule(table, f"DATE_KEY:{key}={col}", "ERROR", len(df), eligible.sum(),
                 (eligible & ~same).sum(), "Date key agrees with the calendar date")

    if table in ("DimProduct", "DimEmployee", "DimPromotion"):
        compare_dates(table, df, "StartDate", "EndDate", "ERROR")

    for child, parent, _, _ in RELATIONSHIPS.get(table, []):
        if parent == table:
            check_hierarchy(table, df, child)

    if table == "DimProduct":
        for col in ("StandardCost", "ListPrice", "DealerPrice", "SafetyStockLevel",
                    "ReorderPoint", "Weight", "DaysToManufacture"):
            check_range(table, df, col, low=0)

    elif table == "DimPromotion":
        check_range(table, df, "DiscountPct", low=0, high=1)

    elif table == "DimEmployee":
        compare_dates(table, df, "BirthDate", "HireDate", "REVIEW")

    elif table == "DimCustomer":
        compare_dates(table, df, "BirthDate", "DateFirstPurchase", "REVIEW")

    if table in ("FactInternetSales", "FactResellerSales"):
        compare_dates(table, df, "OrderDate", "DueDate", "ERROR")
        compare_dates(table, df, "OrderDate", "ShipDate", "ERROR")
        # Shipping after the due date may be a genuine operational event.
        compare_dates(table, df, "ShipDate", "DueDate", "REVIEW")
        check_range(table, df, "OrderQuantity", low=0, strict_low=True)
        check_range(table, df, "UnitPriceDiscountPct", low=0, high=1)
        for col in ("UnitPrice", "ExtendedAmount", "DiscountAmount", "ProductStandardCost",
                    "TotalProductCost", "SalesAmount", "TaxAmt", "Freight"):
            check_range(table, df, col, low=0)
        check_formula(table, df, "ExtendedAmount = OrderQuantity * UnitPrice",
                      ["ExtendedAmount", "OrderQuantity", "UnitPrice"],
                      lambda amount, qty, price: amount - qty * price,
                      MONEY_TOLERANCE, "ERROR")
        check_formula(table, df, "SalesAmount = ExtendedAmount - DiscountAmount",
                      ["SalesAmount", "ExtendedAmount", "DiscountAmount"],
                      lambda sales, extended, discount: sales - extended + discount,
                      MONEY_TOLERANCE, "ERROR")
        check_formula(table, df, "TotalProductCost = OrderQuantity * ProductStandardCost",
                      ["TotalProductCost", "OrderQuantity", "ProductStandardCost"],
                      lambda total, qty, cost: total - qty * cost,
                      MONEY_TOLERANCE, "ERROR")
        check_formula(table, df, "DiscountAmount = ExtendedAmount * UnitPriceDiscountPct",
                      ["DiscountAmount", "ExtendedAmount", "UnitPriceDiscountPct"],
                      lambda discount, extended, pct: discount - extended * pct,
                      DISCOUNT_TOLERANCE, "REVIEW")

    elif table == "FactSalesQuota":
        check_range(table, df, "SalesAmountQuota", low=0)
        parsed = dates(df["Date"])
        year = numeric(df["CalendarYear"])
        quarter = numeric(df["CalendarQuarter"])
        eligible = parsed.notna() & year.notna() & quarter.notna()
        inconsistent = year.ne(parsed.dt.year) | quarter.ne(parsed.dt.quarter)
        add_rule(table, "QUOTA_CALENDAR_PERIOD", "REVIEW", len(df), eligible.sum(),
                 (eligible & inconsistent).sum(), "Review whether calendar year and quarter agree with the quota date convention")
        check_key(table, df, ["EmployeeKey", "CalendarYear", "CalendarQuarter"],
                  "BUSINESS_GRAIN", "REVIEW")

    elif table == "FactFinance":
        # Finance Amount can legitimately be signed. Repeated business grain
        # requires investigation, not automatic deletion.
        check_key(table, df, ["DateKey", "OrganizationKey", "DepartmentGroupKey",
                              "ScenarioKey", "AccountKey"], "BUSINESS_GRAIN", "REVIEW")

    elif table == "FactProductInventory":
        for col in ("UnitCost", "UnitsIn", "UnitsOut", "UnitsBalance"):
            check_range(table, df, col, low=0)

    elif table == "FactCurrencyRate":
        for col in ("AverageRate", "EndOfDayRate"):
            check_range(table, df, col, low=0, strict_low=True, severity="ERROR")


def load_preparation_reports():
    summary = pd.read_csv(REPORT_DIR / "02_preparation_summary.csv",
                          dtype=str, keep_default_na=False)
    profile = pd.read_csv(REPORT_DIR / "02_conversion_profile.csv",
                          dtype=str, keep_default_na=False)
    if summary["table"].duplicated().any() or set(summary["table"]) != set(KEYS):
        raise ValueError("Stage 02 must contain exactly the expected 21 tables.")
    if not (summary["published"].str.lower().eq("true") &
            summary["table_status"].eq("PASS")).all():
        raise ValueError("Stage 02 did not publish all tables successfully.")
    retained = profile[profile["action"].eq("retain_and_normalize")].copy()
    if set(retained["table"]) != set(KEYS) or retained.duplicated(["table", "column"]).any():
        raise ValueError("The Stage 02 retained column profile is inconsistent.")
    for row in summary.itertuples(index=False):
        columns = retained[retained["table"].eq(row.table)]
        if (len(columns) != int(row.prepared_columns)
                or not pd.to_numeric(columns["source_rows"]).eq(int(row.prepared_rows)).all()
                or int(pd.to_numeric(columns["prepared_empty_fields"]).sum()) != int(row.prepared_empty_fields)):
            raise ValueError(f"Stage 02 metadata is inconsistent for {row.table}.")
        file = DATA_DIR / f"{row.table}.csv.gz"
        if not file.is_file():
            raise FileNotFoundError(f"Prepared table is missing: {file}")
    return summary.set_index("table"), retained


def load_table(table, columns):
    path = DATA_DIR / f"{table}.csv.gz"
    # The C parser can truncate fields at embedded NUL characters.
    # Preserve the prepared text exactly when auditing field completeness.
    df = pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False,
                     compression="gzip", encoding="utf-8", engine="python",
                     skip_blank_lines=False)
    if (list(df.columns) != columns["column"].tolist()
            or not isinstance(df.index, pd.RangeIndex) or df.isna().any().any()):
        raise ValueError(f"Prepared file header or CSV structure mismatch: {path.name}")
    return df


def publish_reports():
    tables = pd.DataFrame(table_report)
    keys = pd.DataFrame(key_report)
    relationships = pd.DataFrame(relationship_report)
    rules = pd.DataFrame(rule_report)
    checks = pd.concat([
        tables["profile_status"], tables["duplicate_status"],
        keys["status"], relationships["status"], rules["status"],
    ], ignore_index=True)
    failed = int(checks.eq("FAIL").sum())
    review = int(checks.eq("REVIEW").sum())
    skipped = int(checks.eq("SKIP").sum())
    overall = "FAIL" if failed else ("REVIEW" if review or skipped else "PASS")
    summary = pd.DataFrame([{
        "tables_checked": len(tables),
        "rows_checked": int(tables["actual_rows"].sum()),
        "columns_checked": int(tables["actual_columns"].sum()),
        "empty_fields": int(tables["actual_empty_fields"].sum()),
        "extra_duplicate_records": int(tables["extra_duplicate_records"].sum()),
        "reporting_keys_checked": int(keys["key_type"].eq("REPORTING_KEY").sum()),
        "business_grains_checked": int(keys["key_type"].eq("BUSINESS_GRAIN").sum()),
        "relationships_checked": len(relationships),
        "orphan_relationship_occurrences": int(relationships["orphan_rows"].sum()),
        "required_blank_relationship_occurrences": int(relationships["required_blank_keys"].sum()),
        "relationships_with_fanout": int(relationships["extra_left_join_rows"].gt(0).sum()),
        "rules_checked": len(rules),
        "checks_total": len(checks), "checks_passed": int(checks.eq("PASS").sum()),
        "checks_failed": failed, "checks_for_review": review, "checks_skipped": skipped,
        "overall_status": overall,
    }])
    reports = {
        "03_table_quality.csv": tables,
        "03_key_validation.csv": keys,
        "03_relationship_validation.csv": relationships,
        "03_business_rule_validation.csv": rules,
        "03_quality_summary.csv": summary,
    }
    # Publish only after every table has been read and every check has run.
    with tempfile.TemporaryDirectory(dir=REPORT_DIR) as temporary:
        temp_dir = Path(temporary)
        for name, report in reports.items():
            report.to_csv(temp_dir / name, index=False)
        for name in reports:
            (temp_dir / name).replace(REPORT_DIR / name)
            print(f"Saved: {name}")
    print(f"\nOverall status: {overall} | FAIL: {failed} | REVIEW: {review} | SKIP: {skipped}")
    return overall


def main():
    print("Stage 03 - Data Quality & Referential Integrity")
    print("Reading Stage 02 preparation reports...")
    summary, profile = load_preparation_reports()

    # Load dimensions first for relationship lookup. Keep only the current fact
    # table in memory; no large fact-to-dimension joins are materialized.
    for table in KEYS:
        if table.startswith("Dim"):
            columns = profile[profile["table"].eq(table)]
            dimensions[table] = load_table(table, columns)

    for index, (table, key_columns) in enumerate(KEYS.items(), start=1):
        print(f"[{index:02d}/{len(KEYS)}] Checking {table}...", flush=True)
        columns = profile[profile["table"].eq(table)]
        df = dimensions[table] if table in dimensions else load_table(table, columns)
        check_table(table, df, summary.loc[table], columns)
        check_types(table, df, columns)
        check_key(table, df, key_columns)
        for child, parent, parent_col, optional in RELATIONSHIPS.get(table, []):
            check_relationship(table, df, child, parent, parent_col, optional)
        check_business_rules(table, df)
        del df

    overall = publish_reports()
    print("Prepared source tables were not modified.")
    return overall


if __name__ == "__main__":
    try:
        result = main()
    except Exception as error:
        print(f"Stage 03 could not complete: {error}")
        print("Do not treat any previous Stage 03 reports as results of this attempt.")
        raise
    if result == "FAIL":
        raise SystemExit(1)
