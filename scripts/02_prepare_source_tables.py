from pathlib import Path
from decimal import Decimal, InvalidOperation
import csv
import gzip
import re
import tempfile

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = ROOT / "dataset"
PROCESSED_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports" / "tables"

CHUNK_SIZE = 50_000

INTEGER_LIMITS = {
    "tinyint": (0, 255),
    "smallint": (-32768, 32767),
    "int": (-2147483648, 2147483647),
}
TEXT_TYPES = {"nvarchar", "varchar", "nchar", "char"}
DATE_TYPES = {"date", "datetime"}
IMAGE_COLUMNS = {
    ("DimProduct", "LargePhoto"),
    ("DimEmployee", "EmployeePhoto"),
    ("DimSalesTerritory", "SalesTerritoryImage"),
}
MONEY_MIN = Decimal("-922337203685477.5808")
MONEY_MAX = Decimal("922337203685477.5807")
MONEY_SCALE = Decimal("0.0001")


def money_value(value):
    if pd.isna(value) or not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", value):
        return pd.NA

    try:
        number = Decimal(value)
        if not number.is_finite() or not MONEY_MIN <= number <= MONEY_MAX:
            return pd.NA

        rounded = number.quantize(MONEY_SCALE)
        if rounded != number:
            return pd.NA

        return format(rounded, ".4f")
    except (InvalidOperation, ValueError):
        return pd.NA


def output_type(sql_type):
    if sql_type in INTEGER_LIMITS:
        return "integer"
    if sql_type == "bit":
        return "bit (0/1)"
    if sql_type == "money":
        return "decimal(19,4)"
    if sql_type == "float":
        return "float64"
    if sql_type in DATE_TYPES:
        return sql_type
    if sql_type in TEXT_TYPES:
        return "string"

    raise ValueError(f"Unsupported SQL type: {sql_type}")


def convert_column(raw, sql_type):
    stripped = raw.str.strip()
    blank = stripped.eq("")
    values = stripped.mask(blank)

    if sql_type in TEXT_TYPES:
        # Keep identifiers, leading zeros and original nonblank text.
        converted = raw.mask(blank)

    elif sql_type in INTEGER_LIMITS:
        valid_format = values.str.fullmatch(r"[+-]?[0-9]+", na=False)
        numbers = pd.to_numeric(values.where(valid_format), errors="coerce")
        low, high = INTEGER_LIMITS[sql_type]
        converted = numbers.where(numbers.between(low, high)).astype("Int64")

    elif sql_type == "bit":
        converted = values.str.lower().map({
            "0": 0, "1": 1, "false": 0, "true": 1,
        }).astype("Int8")

    elif sql_type == "money":
        # Decimal keeps the four-place SQL money precision.
        converted = values.map(money_value).astype("string")

    elif sql_type == "float":
        numbers = pd.to_numeric(values, errors="coerce")
        converted = numbers.where(np.isfinite(numbers)).astype("Float64")

    elif sql_type in DATE_TYPES:
        # The source uses ISO dates and timestamps without time zones.
        valid_format = values.str.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?:[ T][0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?)?",
            na=False,
        )
        dates = pd.to_datetime(values.where(valid_format), format="mixed", errors="coerce")

        if sql_type == "date":
            dates = dates.where(dates.eq(dates.dt.normalize()))
            converted = dates.dt.strftime("%Y-%m-%d").astype("string")
        else:
            converted = dates.dt.strftime("%Y-%m-%d %H:%M:%S.%f").astype("string")

    else:
        raise ValueError(f"Unsupported SQL type: {sql_type}")

    invalid = ~blank & converted.isna()

    return converted, blank, invalid


def read_source_schema(path):
    raw = path.read_bytes()
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    schema = {}
    current = None

    for line in raw.decode(encoding).splitlines():
        table = re.match(r"\s*CREATE TABLE\s+\[dbo\]\.\[([^\]]+)\]\s*\(", line, re.IGNORECASE)
        if table:
            current = table.group(1)
            schema[current] = []
            continue

        if line.strip().upper() == "GO":
            current = None

        if current:
            column = re.match(r"\s*\[([^\]]+)\]\s+\[([^\]]+)\]", line)
            if column:
                schema[current].append(column.groups())

    return schema


def read_batches(path, column_count):
    batch = []
    csv.field_size_limit(10_000_000)

    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, delimiter="|", quoting=csv.QUOTE_NONE)

        for row in reader:
            if len(row) != column_count:
                raise ValueError(
                    f"{path.name}, line {reader.line_num}: "
                    f"expected {column_count} fields, found {len(row)}."
                )

            batch.append(row)
            if len(batch) == CHUNK_SIZE:
                yield batch
                batch = []

    if batch:
        yield batch


def prepare_table(path, fields, target):
    names = fields["column"].tolist()
    sql_types = dict(zip(names, fields["sql_type"]))
    kept = [name for name in names if (path.stem, name) not in IMAGE_COLUMNS]

    # Validate the type mapping before writing the candidate file.
    for name in kept:
        output_type(sql_types[name])

    counts = {
        name: {
            "raw_empty_fields": 0,
            "invalid_values": 0,
            "prepared_empty_fields": 0,
            "first_invalid_row": None,
            "min_date": None,
            "max_date": None,
        }
        for name in names
    }

    rows = 0

    with gzip.open(target, "wt", encoding="utf-8", newline="") as file:
        # Write the header once, including for a source table with no rows.
        pd.DataFrame(columns=kept).to_csv(file, index=False)

        for batch in read_batches(path, len(names)):
            raw = pd.DataFrame(batch, columns=names, dtype="string")
            prepared = {}

            for name in names:
                stats = counts[name]
                values = raw[name]

                if name not in kept:
                    stats["raw_empty_fields"] += int(values.str.strip().eq("").sum())
                    continue

                converted, blank, invalid = convert_column(values, sql_types[name])
                prepared[name] = converted
                stats["raw_empty_fields"] += int(blank.sum())
                stats["invalid_values"] += int(invalid.sum())
                stats["prepared_empty_fields"] += int(converted.isna().sum())

                if invalid.any() and stats["first_invalid_row"] is None:
                    stats["first_invalid_row"] = rows + int(invalid[invalid].index[0]) + 1

                if sql_types[name] in DATE_TYPES and converted.notna().any():
                    low = converted.min()
                    high = converted.max()
                    stats["min_date"] = low if stats["min_date"] is None else min(stats["min_date"], low)
                    stats["max_date"] = high if stats["max_date"] is None else max(stats["max_date"], high)

            pd.DataFrame(prepared, columns=kept).to_csv(
                file, header=False, index=False, na_rep=""
            )
            rows += len(batch)

            if rows >= CHUNK_SIZE:
                print(f"    Rows processed: {rows:,}", flush=True)

    return rows, kept, counts


# Use the ordered column definitions already extracted in Stage 01.
table_file = REPORT_DIR / "01_table_summary.csv"
column_file = REPORT_DIR / "01_column_summary.csv"

if not table_file.is_file() or not column_file.is_file():
    raise SystemExit("Run scripts/01_inspect_dataset.py before Stage 02.")

tables = pd.read_csv(table_file)
columns = pd.read_csv(column_file, dtype={"table": "string", "column": "string", "sql_type": "string"})

if len(tables) != 21 or not tables["table"].is_unique:
    raise SystemExit("The Stage 01 table report must contain 21 unique tables.")

if columns.duplicated(["table", "column"]).any():
    raise SystemExit("Duplicate table-column definitions in the Stage 01 report.")

if set(tables["table"]) != set(columns["table"]):
    raise SystemExit("The Stage 01 table and column reports do not cover the same tables.")

schema_files = list(DATASET_DIR.rglob("instawdbdw.sql"))
if len(schema_files) != 1:
    raise SystemExit("Extract one AdventureWorksDW CSV package into dataset/.")

raw_dir = schema_files[0].parent
source_schema = read_source_schema(schema_files[0])

for item in tables.itertuples(index=False):
    fields = columns[columns["table"] == item.table]

    if len(fields) != item.columns or fields["empty_fields"].sum() != item.empty_fields:
        raise SystemExit(f"Stage 01 reports do not reconcile for {item.table}.")

    expected_fields = list(zip(fields["column"], fields["sql_type"]))
    if source_schema.get(item.table) != expected_fields:
        raise SystemExit(f"Column definitions changed for {item.table}. Rerun Stage 01.")

    if not (raw_dir / f"{item.table}.csv").is_file():
        raise SystemExit(f"Missing source file: {item.table}.csv")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

summary_rows = []
profile_rows = []
issue_rows = []
date_rows = []

print("Stage 02 - Prepare source tables")
print(f"Source: {raw_dir}")
print(f"Tables: {len(tables)}\n")

# Publish new prepared tables only after all conversions and checks pass.
with tempfile.TemporaryDirectory(prefix="stage02_", dir=PROCESSED_DIR) as temp:
    temp_dir = Path(temp)

    for number, item in enumerate(tables.itertuples(index=False), start=1):
        table = item.table
        fields = columns[columns["table"] == table]
        source = raw_dir / f"{table}.csv"
        target = temp_dir / f"{table}.csv.gz"

        print(f"[{number:02d}/{len(tables)}] {table}", flush=True)

        try:
            rows, kept, counts = prepare_table(source, fields, target)
        except (ValueError, UnicodeError, csv.Error) as error:
            issue_rows.append({
                "table": table, "column": "", "issue": "source_structure_or_encoding",
                "count": 1, "first_source_row": "", "detail": str(error),
            })
            print(f"  FAILED: {error}")
            continue

        invalid_total = 0
        source_empty_total = 0
        prepared_empty_total = 0
        excluded_empty_total = 0
        baseline_match = rows == item.rows

        if not baseline_match:
            issue_rows.append({
                "table": table, "column": "", "issue": "row_count_mismatch",
                "count": abs(rows - item.rows), "first_source_row": "",
                "detail": f"Stage 01: {item.rows}; current: {rows}",
            })

        for field in fields.itertuples(index=False):
            name = field.column
            stats = counts[name]
            excluded = name not in kept
            raw_empty = stats["raw_empty_fields"]
            invalid = stats["invalid_values"]
            prepared_empty = stats["prepared_empty_fields"]
            matches = raw_empty == field.empty_fields

            source_empty_total += raw_empty
            invalid_total += invalid
            if excluded:
                excluded_empty_total += raw_empty
            else:
                prepared_empty_total += prepared_empty

            if not matches:
                baseline_match = False
                issue_rows.append({
                    "table": table, "column": name, "issue": "empty_count_mismatch",
                    "count": abs(raw_empty - field.empty_fields), "first_source_row": "",
                    "detail": f"Stage 01: {field.empty_fields}; current: {raw_empty}",
                })

            if invalid:
                issue_rows.append({
                    "table": table, "column": name, "issue": "invalid_conversion",
                    "count": invalid, "first_source_row": stats["first_invalid_row"],
                    "detail": f"Nonblank value cannot be converted to {field.sql_type}",
                })

            profile_rows.append({
                "table": table,
                "column": name,
                "sql_type": field.sql_type,
                "prepared_type": "excluded" if excluded else output_type(field.sql_type),
                "action": "exclude_image" if excluded else "retain_and_normalize",
                "source_rows": rows,
                "stage01_empty_fields": field.empty_fields,
                "raw_empty_fields": raw_empty,
                "stage01_empty_match": matches,
                "invalid_values": invalid,
                "prepared_empty_fields": None if excluded else prepared_empty,
                "prepared_nonempty_fields": None if excluded else rows - prepared_empty,
                "first_invalid_source_row": stats["first_invalid_row"],
            })

            if field.sql_type in DATE_TYPES and not excluded:
                date_rows.append({
                    "table": table, "column": name, "sql_type": field.sql_type,
                    "valid_date_rows": rows - prepared_empty,
                    "empty_rows": raw_empty, "invalid_rows": invalid,
                    "first_date": stats["min_date"], "last_date": stats["max_date"],
                })

        expected_empty = source_empty_total - excluded_empty_total + invalid_total
        empty_reconciles = prepared_empty_total == expected_empty

        if not empty_reconciles:
            issue_rows.append({
                "table": table, "column": "", "issue": "prepared_empty_count_mismatch",
                "count": abs(prepared_empty_total - expected_empty), "first_source_row": "",
                "detail": f"Expected: {expected_empty}; prepared: {prepared_empty_total}",
            })

        passed = baseline_match and invalid_total == 0 and empty_reconciles

        summary_rows.append({
            "table": table,
            "type": item.type,
            "stage01_rows": item.rows,
            "source_rows": rows,
            "prepared_rows": rows,
            "source_columns": len(fields),
            "prepared_columns": len(kept),
            "excluded_columns": len(fields) - len(kept),
            "source_empty_fields": source_empty_total,
            "excluded_empty_fields": excluded_empty_total,
            "prepared_empty_fields": prepared_empty_total,
            "invalid_values": invalid_total,
            "stage01_profile_match": baseline_match,
            "empty_fields_reconcile": empty_reconciles,
            "candidate_size_mb": round(target.stat().st_size / 1_000_000, 3),
            "table_status": "PASS" if passed else "FAIL",
        })

        print(
            f"  Rows: {rows:,} | Columns: {len(fields)} -> {len(kept)} "
            f"| Invalid: {invalid_total:,} | {'PASS' if passed else 'FAIL'}",
            flush=True,
        )

    success = len(summary_rows) == len(tables) and not issue_rows

    if success:
        for item in tables.itertuples(index=False):
            filename = f"{item.table}.csv.gz"
            (temp_dir / filename).replace(PROCESSED_DIR / filename)

    for row in summary_rows:
        row["published"] = success

    # These reports contain counts and schema details, not source values.
    pd.DataFrame(summary_rows, columns=[
        "table", "type", "stage01_rows", "source_rows", "prepared_rows",
        "source_columns", "prepared_columns", "excluded_columns",
        "source_empty_fields", "excluded_empty_fields", "prepared_empty_fields",
        "invalid_values", "stage01_profile_match", "empty_fields_reconcile",
        "candidate_size_mb", "table_status", "published",
    ]).to_csv(REPORT_DIR / "02_preparation_summary.csv", index=False)

    pd.DataFrame(profile_rows, columns=[
        "table", "column", "sql_type", "prepared_type", "action", "source_rows",
        "stage01_empty_fields", "raw_empty_fields", "stage01_empty_match",
        "invalid_values", "prepared_empty_fields", "prepared_nonempty_fields",
        "first_invalid_source_row",
    ]).to_csv(REPORT_DIR / "02_conversion_profile.csv", index=False)

    pd.DataFrame(issue_rows, columns=[
        "table", "column", "issue", "count", "first_source_row", "detail",
    ]).to_csv(REPORT_DIR / "02_conversion_issues.csv", index=False)

    pd.DataFrame(date_rows, columns=[
        "table", "column", "sql_type", "valid_date_rows", "empty_rows",
        "invalid_rows", "first_date", "last_date",
    ]).to_csv(REPORT_DIR / "02_date_coverage.csv", index=False)

print("\nReports saved to:", REPORT_DIR)

if not success:
    raise SystemExit(
        "Stage 02 failed. Check 02_conversion_issues.csv. "
        "No new prepared tables were published."
    )

print(f"Prepared tables: {len(summary_rows)}")
print(f"Total rows: {sum(row['prepared_rows'] for row in summary_rows):,}")
print("Prepared data:", PROCESSED_DIR)
print("Stage 02 complete.")
