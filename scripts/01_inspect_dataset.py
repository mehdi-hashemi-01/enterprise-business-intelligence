from pathlib import Path
import csv
import re

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "dataset"
REPORT_DIR = ROOT / "reports" / "tables"

REQUIRED_TABLES = [
    "DimDate",
    "DimProduct",
    "DimProductCategory",
    "DimProductSubcategory",
    "DimCustomer",
    "DimGeography",
    "DimReseller",
    "DimEmployee",
    "DimSalesTerritory",
    "DimPromotion",
    "DimCurrency",
    "DimAccount",
    "DimOrganization",
    "DimDepartmentGroup",
    "DimScenario",
    "FactInternetSales",
    "FactResellerSales",
    "FactFinance",
    "FactSalesQuota",
    "FactProductInventory",
    "FactCurrencyRate",
]

# The original CSV files have no header; use the SQL definitions.
schema_files = list(DATASET_DIR.rglob("instawdbdw.sql"))

if len(schema_files) != 1:
    raise SystemExit(
        "Extract one AdventureWorksDW install-script ZIP into dataset/. "
        "Keep instawdbdw.sql with the CSV files."
    )

schema_path = schema_files[0]
raw_dir = schema_path.parent

schema_bytes = schema_path.read_bytes()
encoding = "utf-16" if schema_bytes.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
schema_text = schema_bytes.decode(encoding)

columns = {}
current_table = None

for line in schema_text.splitlines():
    table_match = re.match(
        r"\s*CREATE TABLE\s+\[dbo\]\.\[([^\]]+)\]\s*\(",
        line,
        re.IGNORECASE,
    )

    if table_match:
        current_table = table_match.group(1)
        columns[current_table] = []
        continue

    if line.strip().upper() == "GO":
        current_table = None

    if current_table:
        field_match = re.match(r"\s*\[([^\]]+)\]\s+\[([^\]]+)\]", line)
        if field_match:
            columns[current_table].append(field_match.groups())

missing_tables = [
    table for table in REQUIRED_TABLES
    if not (raw_dir / f"{table}.csv").is_file() or not columns.get(table)
]

if missing_tables:
    raise SystemExit("Missing source files or SQL definitions: " + ", ".join(missing_tables))

REPORT_DIR.mkdir(parents=True, exist_ok=True)
csv.field_size_limit(10_000_000)

table_summary = []
column_summary = []

print(f"Dataset: {raw_dir}")
print(f"Tables to inspect: {len(REQUIRED_TABLES)}\n")

for number, table in enumerate(REQUIRED_TABLES, start=1):
    path = raw_dir / f"{table}.csv"
    fields = columns[table]
    empty_counts = [0] * len(fields)
    rows = 0

    print(f"[{number:02d}/{len(REQUIRED_TABLES)}] {table}", flush=True)

    # SQL Server bulk import uses a pipe separator and does not parse quotes.
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, delimiter="|", quoting=csv.QUOTE_NONE)

        for row in reader:
            if len(row) != len(fields):
                raise ValueError(
                    f"{path.name}, line {reader.line_num}: "
                    f"expected {len(fields)} fields, found {len(row)}."
                )

            rows += 1
            for index, value in enumerate(row):
                if not value.strip():
                    empty_counts[index] += 1

    table_summary.append({
        "table": table,
        "type": "fact" if table.startswith("Fact") else "dimension",
        "rows": rows,
        "columns": len(fields),
        "empty_fields": sum(empty_counts),
        "file_size_mb": round(path.stat().st_size / 1_000_000, 3),
    })

    for index, (column, sql_type) in enumerate(fields):
        column_summary.append({
            "table": table,
            "column": column,
            "sql_type": sql_type,
            "empty_fields": empty_counts[index],
            "empty_pct": round(100 * empty_counts[index] / rows, 2) if rows else None,
        })

    print(f"  Rows: {rows:,} | Columns: {len(fields)} | Empty fields: {sum(empty_counts):,}")

tables = pd.DataFrame(table_summary)
fields = pd.DataFrame(column_summary)

tables.to_csv(REPORT_DIR / "01_table_summary.csv", index=False)
fields.to_csv(REPORT_DIR / "01_column_summary.csv", index=False)

print("\nTable summary")
print(tables.to_string(index=False))
print("\nReports saved to:", REPORT_DIR)
