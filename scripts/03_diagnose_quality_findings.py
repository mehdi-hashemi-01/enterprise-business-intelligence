from pathlib import Path
import csv

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
DATASET_DIR = ROOT / "dataset"
REPORT_DIR = ROOT / "reports" / "tables"


def read_prepared(table, engine="python"):
    return pd.read_csv(
        DATA_DIR / f"{table}.csv.gz", dtype=str, keep_default_na=False,
        na_filter=False, engine=engine, skip_blank_lines=False,
    )


def parse_date(values):
    return pd.to_datetime(values.str.strip(), errors="coerce", format="mixed")


def check_product_profile():
    print("[1/3] Comparing DimProduct source and prepared representations...")
    profile = pd.read_csv(REPORT_DIR / "02_conversion_profile.csv")
    profile = profile[
        profile["table"].eq("DimProduct")
        & profile["action"].eq("retain_and_normalize")
    ].set_index("column")

    # Compare identical files using two parser engines.
    product = read_prepared("DimProduct")
    product_c = read_prepared("DimProduct", engine="c")
    if list(product.columns) != profile.index.tolist() or product.shape != product_c.shape:
        raise ValueError("DimProduct headers or parser row counts disagree.")

    source_files = list(DATASET_DIR.rglob("DimProduct.csv"))
    raw_product = None
    if len(source_files) == 1:
        source_columns = pd.read_csv(REPORT_DIR / "01_column_summary.csv")
        names = source_columns.loc[source_columns["table"].eq("DimProduct"), "column"].tolist()
        csv.field_size_limit(10_000_000)
        with source_files[0].open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.reader(file, delimiter="|", quoting=csv.QUOTE_NONE))
        if any(len(row) != len(names) for row in rows):
            raise ValueError("Original DimProduct.csv contains an unexpected field count.")
        raw_product = pd.DataFrame(rows, columns=names, dtype=str)
    else:
        print("    Original DimProduct.csv not uniquely located; source comparison unavailable.")

    records = []
    for column in product.columns:
        expected = int(profile.loc[column, "prepared_empty_fields"])
        c_empty = int(product_c[column].eq("").sum())
        python_empty = int(product[column].eq("").sum())
        same = product[column].eq(product_c[column])
        nul = product[column].str.contains("\x00", regex=False)
        records.append({
            "column": column,
            "stage02_prepared_empty_fields": expected,
            "raw_source_empty_fields": int(raw_product[column].str.strip().eq("").sum())
            if raw_product is not None else "",
            "c_parser_empty_fields": c_empty,
            "python_parser_empty_fields": python_empty,
            "c_parser_empty_difference": c_empty - expected,
            "python_parser_empty_difference": python_empty - expected,
            "parser_value_differences": int((~same).sum()),
            "prepared_fields_with_nul": int(nul.sum()),
            "parser_differences_with_nul": int((~same & nul).sum()),
        })
    diagnostics = pd.DataFrame(records)
    diagnostics.to_csv(REPORT_DIR / "03_product_profile_diagnostics.csv", index=False)
    print("    Columns with parser or Stage 02 differences:")
    print(diagnostics[
        diagnostics["parser_value_differences"].gt(0)
        | diagnostics["python_parser_empty_difference"].ne(0)
        | diagnostics["c_parser_empty_difference"].ne(0)
    ].to_string(index=False))
    return product, raw_product


def check_product_dates(product, raw):
    print("[2/3] Tracing product date intervals to the original source...")
    detail = product[["ProductKey", "ProductAlternateKey", "StartDate", "EndDate"]].copy()
    detail = detail.rename(columns={"StartDate": "prepared_start_date", "EndDate": "prepared_end_date"})
    start = parse_date(detail["prepared_start_date"])
    end = parse_date(detail["prepared_end_date"])
    flagged = start.notna() & end.notna() & start.gt(end)
    detail["prepared_reversed_interval"] = flagged
    detail["source_comparison"] = "SOURCE_UNAVAILABLE"
    if raw is not None:
        source = raw[["ProductKey", "StartDate", "EndDate"]].copy()
        source["ProductKey"] = source["ProductKey"].str.strip().map(int).astype(str)
        source = source.rename(columns={"StartDate": "source_start_date", "EndDate": "source_end_date"})
        detail = detail.merge(source, on="ProductKey", how="outer", validate="one_to_one", indicator=True)
        a = parse_date(detail["prepared_start_date"].fillna(""))
        b = parse_date(detail["prepared_end_date"].fillna(""))
        c = parse_date(detail["source_start_date"].fillna(""))
        d = parse_date(detail["source_end_date"].fillna(""))
        detail["source_reversed_interval"] = c.notna() & d.notna() & c.gt(d)
        same_start = a.eq(c) | (a.isna() & c.isna())
        same_end = b.eq(d) | (b.isna() & d.isna())
        matched = same_start & same_end & detail["_merge"].eq("both")
        detail["source_comparison"] = "DIFFERENT_OR_UNMATCHED"
        detail.loc[matched, "source_comparison"] = "MATCH"
        flagged = (
            detail["prepared_reversed_interval"].eq(True)
            | detail["source_reversed_interval"]
            | ~matched
        )
        print(f"    Original source reversed intervals: {int(detail['source_reversed_interval'].sum()):,}")
        print(f"    Prepared vs source date mismatches or unmatched keys: {int((~matched).sum()):,}")
        detail = detail.drop(columns="_merge")
    print(f"    Prepared reversed intervals: {int(detail['prepared_reversed_interval'].eq(True).sum()):,}")
    # Only output affected product keys, not descriptions or binary data.
    detail.loc[flagged].to_csv(REPORT_DIR / "03_product_date_diagnostics.csv", index=False)


def check_quota_and_inventory():
    print("[3/3] Summarizing quota and inventory review cases...")
    quota = read_prepared("FactSalesQuota")
    group = ["EmployeeKey", "CalendarYear", "CalendarQuarter"]
    repeat = quota[quota.duplicated(group, keep=False)]
    # Retain source records for the affected grain; do not infer a deduplication rule.
    fields = group + ["SalesQuotaKey", "DateKey", "Date", "SalesAmountQuota"]
    repeat[fields].sort_values(group + ["DateKey", "SalesQuotaKey"]).to_csv(
        REPORT_DIR / "03_quota_grain_diagnostics.csv", index=False
    )
    print(f"    Quota rows in repeated employee-quarter groups: {len(repeat):,}")

    inventory = read_prepared("FactProductInventory")
    inventory["UnitsBalance"] = pd.to_numeric(inventory["UnitsBalance"], errors="raise")
    negative = inventory[inventory["UnitsBalance"].lt(0)]
    summary = negative.groupby("ProductKey", as_index=False).agg(
        negative_balance_records=("UnitsBalance", "size"),
        minimum_units_balance=("UnitsBalance", "min"),
        first_negative_date=("MovementDate", "min"),
        last_negative_date=("MovementDate", "max"),
    )
    summary.sort_values("negative_balance_records", ascending=False).to_csv(
        REPORT_DIR / "03_inventory_balance_diagnostics.csv", index=False
    )
    print(f"    Negative inventory records: {len(negative):,} across {len(summary):,} product keys")


if __name__ == "__main__":
    print("Stage 03 - Diagnose Data Quality Findings")
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    product, raw = check_product_profile()
    check_product_dates(product, raw)
    check_quota_and_inventory()
    print("Saved four diagnostic reports. No data was modified.")
