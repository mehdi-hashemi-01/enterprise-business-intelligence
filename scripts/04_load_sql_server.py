from pathlib import Path
from datetime import date, datetime
from decimal import Decimal
import csv
import gzip
import math
import re
import tempfile


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports" / "tables"
DOCS_DIR = ROOT / "docs"
SQL_DIR = ROOT / "sql"

# Use the same server name that you use in SSMS or DataGrip.
SERVER = r"DESKTOP-3BQLPR5"
DATABASE = "EnterpriseBI_Portfolio"
ODBC_DRIVER = "ODBC Driver 18 for SQL Server"
TRUST_SERVER_CERTIFICATE = True  # Local development only; use False for a remote server.
BATCH_SIZE = 5_000
FAST_EXECUTEMANY = True

TEXT_TYPES = {"nvarchar", "varchar", "nchar", "char"}
INTEGER_LIMITS = {
    "tinyint": (0, 255), "smallint": (-32768, 32767),
    "int": (-2147483648, 2147483647),
}
MONEY_MIN = Decimal("-922337203685477.5808")
MONEY_MAX = Decimal("922337203685477.5807")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(path):
    if not path.is_file():
        raise FileNotFoundError(f"Missing required file: {path}")
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def report_integer(value):
    number = Decimal(value)
    require(number.is_finite() and number == number.to_integral_value(),
            f"Invalid report count: {value}")
    return int(number)


def quote(name):
    require(bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", name)),
            f"Unexpected SQL identifier: {name}")
    return f"[{name}]"


def qualified(table, schema="dw"):
    return f"{quote(schema)}.{quote(table)}"


def get_model():
    columns = read_csv(DOCS_DIR / "04_model_columns.csv")
    grains = read_csv(DOCS_DIR / "04_model_grains.csv")
    relationships = read_csv(DOCS_DIR / "04_model_relationships.csv")
    model = {row["table"]: [] for row in grains}
    for row in columns:
        model[row["table"]].append(row)
    require(len(model) == 21 and len(columns) == 279 and len(relationships) == 39,
            "The Stage 04 model catalog is incomplete.")
    require(len({(r["table"], r["column"]) for r in columns}) == len(columns),
            "Duplicate column in the model catalog.")
    require(len({r["constraint_name"] for r in relationships}) == 39,
            "Duplicate relationship name.")
    return model, grains, relationships


def check_previous_reports(model, grains, relationships):
    summary = read_csv(REPORT_DIR / "02_preparation_summary.csv")
    conversion = read_csv(REPORT_DIR / "02_conversion_profile.csv")
    by_table = {row["table"]: row for row in summary}
    require(len(by_table) == len(summary) == len(model)
            and set(by_table) == set(model), "Stage 02 table scope differs from the model.")

    retained = [row for row in conversion if row["action"] == "retain_and_normalize"]
    require(len(retained) == 279, "Stage 02 must have 279 retained columns.")

    expected = {}
    for table, columns in model.items():
        row = by_table[table]
        require(row["published"].lower() == "true" and row["table_status"] == "PASS",
                f"Stage 02 did not publish {table} successfully.")
        require(report_integer(row["prepared_rows"]) == report_integer(row["source_rows"]),
                f"Source and prepared row counts differ: {table}")
        selected = [r for r in retained if r["table"] == table]
        pairs = [(r["column"], r["sql_type"]) for r in selected]
        require(pairs == [(c["column"], c["source_sql_type"]) for c in columns],
                f"Stage 02 schema differs from the Stage 04 model: {table}")
        require(len(columns) == report_integer(row["prepared_columns"]),
                f"Prepared column count mismatch: {table}")
        empty = {r["column"]: report_integer(r["prepared_empty_fields"]) for r in selected}
        require(sum(empty.values()) == report_integer(row["prepared_empty_fields"]),
                f"Stage 02 column and table completeness counts disagree: {table}")
        require(all(report_integer(r["invalid_values"]) == 0 for r in selected),
                f"Stage 02 conversion error: {table}")
        file = DATA_DIR / f"{table}.csv.gz"
        require(file.is_file(), f"Prepared table is missing: {file}")
        expected[table] = {"rows": report_integer(row["prepared_rows"]), "empty": empty}

    # The initial Stage 03 report has two known DimProduct exceptions.
    # Structural keys, duplicates and relationships are still mandatory.
    table_audit = read_csv(REPORT_DIR / "03_table_quality.csv")
    key_audit = read_csv(REPORT_DIR / "03_key_validation.csv")
    relation_audit = read_csv(REPORT_DIR / "03_relationship_validation.csv")
    rule_audit = read_csv(REPORT_DIR / "03_business_rule_validation.csv")

    require(len(table_audit) == 21 and {r["table"] for r in table_audit} == set(model),
            "Stage 03 table audit scope is incomplete.")
    for row in table_audit:
        table = row["table"]
        require(report_integer(row["actual_rows"]) == expected[table]["rows"]
                and report_integer(row["actual_columns"]) == len(model[table]),
                f"Stage 03 row/column scope differs: {table}")
        require(row["duplicate_status"] == "PASS", f"Duplicate records in {table}")
        require(row["profile_status"] == "PASS" or
                (table == "DimProduct" and row["profile_status"] == "FAIL"),
                f"Unresolved table profile failure: {table}")

    expected_keys = {(r["table"], r["reporting_key"]) for r in grains}
    keys = [r for r in key_audit if r["key_type"] == "REPORTING_KEY"]
    require(len(keys) == len(expected_keys) and
            {(r["table"], r["columns"]) for r in keys} == expected_keys
            and all(r["status"] == "PASS" for r in keys),
            "Stage 03 reporting-key checks must all pass.")

    def relation_key(row):
        return tuple(row[name] for name in
                     ("child_table", "child_column", "parent_table", "parent_column"))

    require(len(relation_audit) == 39
            and {relation_key(r) for r in relation_audit}
            == {relation_key(r) for r in relationships}
            and all(r["status"] == "PASS" for r in relation_audit),
            "Stage 03 relationships must all pass.")
    require(len(rule_audit) == 238 and len({(r["table"], r["rule"]) for r in rule_audit}) == len(rule_audit),
            "Stage 03 business-rule report is incomplete.")
    unexpected = [r for r in rule_audit if r["status"] == "FAIL" and
                  (r["table"], r["rule"]) != ("DimProduct", "StartDate <= EndDate")]
    require(not unexpected, "New Stage 03 integrity failures must be investigated first.")

    # The actual Stage 04 load independently checks the prepared profile, SQL keys
    # and constraints. A remaining product date issue is flagged, not repaired.
    return expected


def parse_value(value, column):
    source = column["source_sql_type"]
    if value == "":
        require(column["nullable"] == "YES", "Blank in a required column")
        return None

    if source in TEXT_TYPES:
        require(bool(value.strip()), "Whitespace-only text is not a prepared value")
        data = value.encode("utf-16-le")
        limit = column["max_utf16_units"]
        if limit:
            require(len(data) <= 2 * int(limit), "Text exceeds the model key length")
        # Transfer Unicode as bytes so an embedded NUL cannot terminate the text.
        return data

    if source in INTEGER_LIMITS:
        require(bool(re.fullmatch(r"-?(?:0|[1-9][0-9]*)", value)), "Noncanonical integer")
        number = int(value)
        low, high = INTEGER_LIMITS[source]
        require(low <= number <= high, "Integer outside source SQL range")
        return number

    if source == "bit":
        require(value in ("0", "1"), "Bit must be 0 or 1")
        return int(value)

    if source == "money":
        require(bool(re.fullmatch(r"-?[0-9]+\.[0-9]{4}", value)), "Noncanonical money")
        number = Decimal(value)
        require(MONEY_MIN <= number <= MONEY_MAX, "Money outside source SQL range")
        return number

    if source == "float":
        number = float(value)
        require(math.isfinite(number), "Nonfinite float")
        return number

    if source == "date":
        number = date.fromisoformat(value)
        require(number.isoformat() == value, "Noncanonical date")
        return number

    if source == "datetime":
        number = datetime.fromisoformat(value)
        require(number.isoformat(sep=" ", timespec="microseconds") == value
                and number.tzinfo is None, "Noncanonical datetime")
        return number

    raise ValueError(f"Unsupported source type: {source}")


def run_sql_file(cursor, filename):
    # GO separates SSMS batches; it is not part of SQL sent through ODBC.
    content = (SQL_DIR / filename).read_text(encoding="utf-8-sig")
    for batch in re.split(r"(?im)^\s*GO\s*$", content):
        if batch.strip():
            cursor.execute(batch)


def insert_statement(table, columns):
    names = ", ".join(quote(c["column"]) for c in columns)
    params = []
    for c in columns:
        if c["source_sql_type"] in TEXT_TYPES:
            params.append(f"CONVERT({c['target_sql_type']}, CONVERT(varbinary(max), ?))")
        else:
            params.append("?")
    return f"INSERT INTO {qualified(table)} ({names}) VALUES ({', '.join(params)})"


def load_table(cursor, table, columns, expected):
    names = [c["column"] for c in columns]
    text_indices = [i for i, c in enumerate(columns) if c["source_sql_type"] in TEXT_TYPES]
    date_indices = [i for i, c in enumerate(columns) if c["source_sql_type"] in ("date", "datetime")]
    controls = {i: c["control_total"] for i, c in enumerate(columns) if c["control_total"]}
    nulls = [0] * len(columns)
    byte_counts = {i: 0 for i in text_indices}
    date_bounds = {i: [None, None] for i in date_indices}
    totals = {i: Decimal(0) if kind == "decimal" else 0
              for i, kind in controls.items()}
    float_values = {i: [] for i, kind in controls.items() if kind == "float"}
    product_text = {}

    count = 0
    batch = []
    statement = insert_statement(table, columns)
    # Large numeric facts benefit from parameter arrays. Text tables use
    # ordinary parameterized inserts to avoid variable-length buffer issues.
    cursor.fast_executemany = FAST_EXECUTEMANY and not text_indices
    csv.field_size_limit(10_000_000)

    with gzip.open(DATA_DIR / f"{table}.csv.gz", "rt", encoding="utf-8", newline="") as file:
        reader = csv.reader(file, strict=True)
        require(next(reader, None) == names, f"Prepared header mismatch: {table}")
        for raw in reader:
            count += 1
            require(len(raw) == len(columns), f"Field count mismatch in {table}, record {count}")
            parsed = []
            for i, (value, column) in enumerate(zip(raw, columns)):
                try:
                    parsed.append(parse_value(value, column))
                except (ValueError, ArithmeticError, UnicodeError) as error:
                    raise ValueError(f"{table}, record {count}, {column['column']}: {error}") from None

            for i, value in enumerate(parsed):
                if value is None:
                    nulls[i] += 1
                    continue
                if i in byte_counts:
                    byte_counts[i] += len(value)
                if i in date_bounds:
                    low, high = date_bounds[i]
                    date_bounds[i] = [value if low is None else min(low, value),
                                      value if high is None else max(high, value)]
                if i in controls:
                    if controls[i] == "float":
                        float_values[i].append(value)
                    else:
                        totals[i] += value
            if table == "DimProduct":
                product_text[parsed[names.index("ProductKey")]] = tuple(parsed[i] for i in text_indices)

            batch.append(tuple(parsed))
            if len(batch) == BATCH_SIZE:
                cursor.executemany(statement, batch)
                batch.clear()
                if count % 50_000 == 0:
                    print(f"    Inserted {count:,} / {expected['rows']:,}", flush=True)

        if batch:
            cursor.executemany(statement, batch)

    cursor.fast_executemany = False
    require(count == expected["rows"], f"Stage 02 row count mismatch: {table}")
    for i, col in enumerate(names):
        require(nulls[i] == expected["empty"][col],
                f"Stage 02 blank-count mismatch in {table}.{col}: "
                f"expected {expected['empty'][col]}, reread {nulls[i]}. Run the Stage 03 diagnostics.")

    # One SQL query reconciles NULL counts, text byte lengths, date ranges
    # and technical numeric control totals for the whole table.
    expressions = ["COUNT_BIG(*)"]
    expressions += [f"COUNT_BIG({quote(name)})" for name in names]
    expressions += [f"COALESCE(SUM(CONVERT(bigint, DATALENGTH({quote(names[i])}))), 0)"
                    for i in text_indices]
    for i in date_indices:
        expressions.extend([f"MIN({quote(names[i])})", f"MAX({quote(names[i])})"])
    for i, kind in controls.items():
        sql_type = {"decimal": "decimal(38,4)", "integer": "bigint", "float": "float"}[kind]
        expressions.append(f"COALESCE(SUM(CONVERT({sql_type}, {quote(names[i])})), 0)")
    values = list(cursor.execute(
        f"SELECT {', '.join(expressions)} FROM {qualified(table)}"
    ).fetchone())

    sql_rows = int(values[0])
    require(sql_rows == count, f"SQL row count mismatch: {table}")
    sql_nulls = [sql_rows - int(v) for v in values[1:1 + len(columns)]]
    offset = 1 + len(columns)
    sql_bytes = dict(zip(text_indices, values[offset:offset + len(text_indices)]))
    offset += len(text_indices)
    sql_dates = {}
    for i in date_indices:
        sql_dates[i] = values[offset:offset + 2]
        offset += 2
    sql_totals = dict(zip(controls, values[offset:]))
    column_rows = []
    total_rows = []

    for i, name in enumerate(names):
        require(sql_nulls[i] == nulls[i], f"SQL NULL count mismatch: {table}.{name}")
        require(i not in byte_counts or int(sql_bytes[i]) == byte_counts[i],
                f"SQL text byte count mismatch: {table}.{name}")
        require(i not in date_bounds or sql_dates[i] == date_bounds[i],
                f"SQL date range mismatch: {table}.{name}")
        column_rows.append({
            "table": table, "column": name, "sql_type": columns[i]["target_sql_type"],
            "stage02_empty_fields": expected["empty"][name],
            "prepared_empty_fields": nulls[i], "sql_null_fields": sql_nulls[i],
            "prepared_utf16_bytes": byte_counts.get(i, ""),
            "sql_text_bytes": sql_bytes.get(i, ""),
            "prepared_min_date": date_bounds.get(i, ["", ""])[0],
            "sql_min_date": sql_dates.get(i, ["", ""])[0],
            "prepared_max_date": date_bounds.get(i, ["", ""])[1],
            "sql_max_date": sql_dates.get(i, ["", ""])[1], "status": "PASS",
        })

    for i, kind in controls.items():
        actual = sql_totals[i]
        if kind == "float":
            source = math.fsum(float_values[i])
            tolerance = max(1e-7, 1e-10 * math.fsum(abs(v) for v in float_values[i]))
            difference = float(actual) - source
            passed = abs(difference) <= tolerance
        else:
            source = totals[i]
            actual = Decimal(str(actual)) if kind == "decimal" else int(actual)
            difference = actual - source
            tolerance = 0
            passed = difference == 0
        require(passed, f"SQL control total mismatch: {table}.{names[i]}")
        total_rows.append({
            "table": table, "column": names[i], "control_type": kind,
            "prepared_total": source, "sql_total": actual, "difference": difference,
            "tolerance": tolerance, "status": "PASS",
        })

    if table == "DimProduct":
        # Verify every product text value byte-for-byte, not just its length.
        fields = ", ".join(f"CONVERT(varbinary(max), {quote(names[i])})" for i in text_indices)
        actual = {
            int(row[0]): tuple(None if v is None else bytes(v) for v in row[1:])
            for row in cursor.execute(f"SELECT [ProductKey], {fields} FROM {qualified(table)}").fetchall()
        }
        require(actual == product_text, "DimProduct text did not round-trip exactly.")

    table_row = {
        "table": table, "stage02_rows": expected["rows"], "prepared_rows": count,
        "sql_rows": sql_rows, "columns": len(columns),
        "stage02_empty_fields": sum(expected["empty"].values()),
        "prepared_empty_fields": sum(nulls), "sql_null_fields": sum(sql_nulls),
        "text_bytes_verified": sum(byte_counts.values()),
        "product_text_fields_verified": len(product_text) * len(text_indices),
        "status": "PASS",
    }
    print(f"    Verified {sql_rows:,} rows and {len(columns)} columns", flush=True)
    return table_row, column_rows, total_rows


def validate_columns(cursor, model):
    rows = cursor.execute("""
        SELECT t.name, c.name, ty.name, c.max_length, c.precision, c.scale, c.is_nullable
        FROM sys.tables AS t
        JOIN sys.columns AS c ON c.object_id = t.object_id
        JOIN sys.types AS ty ON ty.user_type_id = c.user_type_id
        WHERE t.schema_id = SCHEMA_ID(N'dw')
        ORDER BY t.name, c.column_id;
    """).fetchall()
    actual = {}
    for table, field, kind, length, precision, scale, nullable in rows:
        if kind == "nvarchar":
            kind = f"nvarchar({'max' if length == -1 else length // 2})"
        elif kind == "decimal":
            kind = f"decimal({precision},{scale})"
        elif kind == "datetime2":
            kind = f"datetime2({scale})"
        elif kind == "float":
            kind = f"float({precision})"
        actual.setdefault(table, []).append((field, kind, bool(nullable)))
    expected = {
        table: [(c["column"], c["target_sql_type"], c["nullable"] == "YES")
                for c in columns]
        for table, columns in model.items()
    }
    require(actual == expected, "SQL column types, order or nullability differ from the model.")


def validate_constraints(cursor, grains, relationships):
    pk = cursor.execute("""
        SELECT t.name, k.name, c.name, ic.key_ordinal
        FROM sys.key_constraints AS k
        JOIN sys.tables AS t ON k.parent_object_id = t.object_id
        JOIN sys.index_columns AS ic ON ic.object_id = t.object_id
             AND ic.index_id = k.unique_index_id
        JOIN sys.columns AS c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
        WHERE t.schema_id = SCHEMA_ID(N'dw') AND k.type = 'PK' AND ic.key_ordinal > 0
        ORDER BY t.name, ic.key_ordinal;
    """).fetchall()
    actual = {}
    for table, name, column, _ in pk:
        actual.setdefault((table, name), []).append(column)
    expected = {(r["table"], f"PK_{r['table']}"): r["reporting_key"].split(" + ") for r in grains}
    require(actual == expected, "SQL primary-key definitions do not match the model.")
    report = [{
        "constraint_type": "PRIMARY KEY", "constraint_name": name,
        "child_table": table, "child_columns": " + ".join(cols),
        "parent_table": "", "parent_columns": "", "disabled": "", "untrusted": "",
        "status": "PASS",
    } for (table, name), cols in actual.items()]

    fk = cursor.execute("""
        SELECT fk.name, ct.name, cc.name, pt.name, pc.name,
               fk.is_disabled, fk.is_not_trusted
        FROM sys.foreign_keys AS fk
        JOIN sys.foreign_key_columns AS fkc ON fk.object_id = fkc.constraint_object_id
        JOIN sys.tables AS ct ON ct.object_id = fkc.parent_object_id
        JOIN sys.tables AS pt ON pt.object_id = fkc.referenced_object_id
        JOIN sys.columns AS cc ON cc.object_id = ct.object_id AND cc.column_id = fkc.parent_column_id
        JOIN sys.columns AS pc ON pc.object_id = pt.object_id AND pc.column_id = fkc.referenced_column_id
        WHERE ct.schema_id = SCHEMA_ID(N'dw') AND pt.schema_id = SCHEMA_ID(N'dw');
    """).fetchall()
    actual_fk = {tuple(row[:5]) for row in fk}
    expected_fk = {tuple(r[k] for k in ("constraint_name", "child_table", "child_column",
                                        "parent_table", "parent_column")) for r in relationships}
    require(len(fk) == len(relationships) and actual_fk == expected_fk,
            "SQL foreign-key definitions do not match the model.")
    for name, child, child_col, parent, parent_col, disabled, untrusted in fk:
        require(not disabled and not untrusted, f"Foreign key is disabled or not trusted: {name}")
        report.append({
            "constraint_type": "FOREIGN KEY", "constraint_name": name,
            "child_table": child, "child_columns": child_col,
            "parent_table": parent, "parent_columns": parent_col,
            "disabled": int(disabled), "untrusted": int(untrusted), "status": "PASS",
        })
    return report


def validate_views(cursor, expected):
    specs = [
        ("vDimProduct", expected["DimProduct"]["rows"],
         "HasInvalidEffectiveInterval = 1", "Reversed effective-date intervals"),
        ("vFactSales", expected["FactInternetSales"]["rows"] + expected["FactResellerSales"]["rows"],
         "", ""),
        ("vSalesQuota", expected["FactSalesQuota"]["rows"],
         "QuotaGrainRows > 1", "Rows in repeated employee-quarter target groups"),
        ("vInventory", expected["FactProductInventory"]["rows"],
         "IsNegativeBalance = 1", "Rows with negative stock balance"),
        ("vFinance", expected["FactFinance"]["rows"], "", ""),
    ]
    report = []
    for name, expected_rows, condition, note in specs:
        table = qualified(name, "bi")
        rows = int(cursor.execute(f"SELECT COUNT_BIG(*) FROM {table}").fetchone()[0])
        require(rows == expected_rows, f"Reporting view changed the row count: {name}")
        flagged = (int(cursor.execute(f"SELECT COUNT_BIG(*) FROM {table} WHERE {condition}").fetchone()[0])
                   if condition else "")
        report.append({
            "view": f"bi.{name}", "expected_rows": expected_rows, "sql_rows": rows,
            "flagged_rows": flagged, "flag_definition": note, "status": "PASS",
        })
    channel_counts = dict(cursor.execute(
        "SELECT SalesChannel, COUNT_BIG(*) FROM [bi].[vFactSales] GROUP BY SalesChannel"
    ).fetchall())
    require(channel_counts == {"Internet": expected["FactInternetSales"]["rows"],
                               "Reseller": expected["FactResellerSales"]["rows"]},
            "Combined sales view channel counts do not reconcile.")
    return report


def connect_string(driver, database):
    return (
        f"DRIVER={{{driver}}};SERVER={SERVER};DATABASE={database};"
        "Trusted_Connection=yes;Encrypt=yes;"
        f"TrustServerCertificate={'yes' if TRUST_SERVER_CERTIFICATE else 'no'};"
    )


def open_database(pyodbc):
    drivers = pyodbc.drivers()
    driver = ODBC_DRIVER
    if driver not in drivers and driver == "ODBC Driver 18 for SQL Server":
        if "ODBC Driver 17 for SQL Server" in drivers:
            driver = "ODBC Driver 17 for SQL Server"
    require(driver in drivers, "Install Microsoft ODBC Driver 18 (or 17) for SQL Server.")
    require(DATABASE.lower() not in {"master", "model", "msdb", "tempdb"},
            "Do not use a system database.")
    db_name = quote(DATABASE)
    print(f"SQL Server: {SERVER} | Driver: {driver} | Database: {DATABASE}")
    master = pyodbc.connect(connect_string(driver, "master"), autocommit=True, timeout=15)
    try:
        cursor = master.cursor()
        if cursor.execute("SELECT DB_ID(?)", DATABASE).fetchone()[0] is None:
            print("Creating the project database...")
            cursor.execute(f"CREATE DATABASE {db_name} COLLATE Latin1_General_100_CI_AS_SC")
    finally:
        master.close()
    return pyodbc.connect(connect_string(driver, DATABASE), autocommit=False, timeout=15)


def write_reports(directory, reports):
    for name, rows in reports.items():
        with (directory / name).open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def main():
    print("Stage 04 - Dimensional Modeling & SQL Server")
    model, grains, relationships = get_model()
    expected = check_previous_reports(model, grains, relationships)
    print(f"Preflight passed: {len(model)} tables, {sum(x['rows'] for x in expected.values()):,} expected rows")
    try:
        import pyodbc
    except ImportError:
        raise SystemExit("Install pyodbc in the current PyCharm interpreter, then rerun.")
    connection = open_database(pyodbc)
    table_report, column_report, controls_report = [], [], []
    committed = False

    try:
        cursor = connection.cursor()
        cursor.execute("SET XACT_ABORT ON; SET NOCOUNT ON;")
        # Do not overwrite or append to an existing warehouse or other user objects.
        existing = cursor.execute("""
            SELECT COUNT_BIG(*) FROM sys.objects
            WHERE is_ms_shipped = 0 AND type IN ('U', 'V', 'P', 'FN', 'IF', 'TF', 'SN')
        """).fetchone()[0]
        schemas = cursor.execute("SELECT COUNT_BIG(*) FROM sys.schemas WHERE name IN (N'dw', N'bi')").fetchone()[0]
        require(existing == 0 and schemas == 0,
                "The target database is not empty. Choose a new DATABASE name. Nothing was overwritten.")

        print("Creating warehouse tables...")
        run_sql_file(cursor, "04_create_tables.sql")
        validate_columns(cursor, model)
        for number, (table, columns) in enumerate(model.items(), 1):
            print(f"[{number:02d}/{len(model)}] Loading {table}...", flush=True)
            a, b, c = load_table(cursor, table, columns, expected[table])
            table_report.append(a)
            column_report.extend(b)
            controls_report.extend(c)

        print("Enforcing and validating 39 foreign keys...")
        run_sql_file(cursor, "04_create_relationships.sql")
        constraints = validate_constraints(cursor, grains, relationships)
        print("Creating date and dimension indexes...")
        run_sql_file(cursor, "04_create_indexes.sql")
        print("Creating and checking the reporting views...")
        run_sql_file(cursor, "04_create_reporting_views.sql")
        views = validate_views(cursor, expected)

        table_count, column_count = cursor.execute("""
            SELECT COUNT(DISTINCT t.object_id), COUNT_BIG(*)
            FROM sys.tables AS t
            JOIN sys.columns AS c ON c.object_id = t.object_id
            WHERE t.schema_id = SCHEMA_ID(N'dw');
        """).fetchone()
        require(table_count == len(model) and column_count == len(column_report),
                "SQL warehouse table/column counts differ from the model.")
        indexes = cursor.execute("""
            SELECT COUNT_BIG(*) FROM sys.indexes AS ix
            JOIN sys.tables AS t ON t.object_id = ix.object_id
            WHERE t.schema_id = SCHEMA_ID(N'dw') AND ix.type = 2 AND ix.is_primary_key = 0;
        """).fetchone()[0]
        require(indexes == 6, "Expected six supporting nonclustered indexes.")

        findings = {r["view"]: r["flagged_rows"] for r in views}
        summary = [{
            "database": DATABASE, "tables_loaded": len(table_report),
            "dimensions": sum(r["table_type"] == "dimension" for r in grains),
            "facts": sum(r["table_type"] == "fact" for r in grains),
            "columns_loaded": len(column_report),
            "prepared_rows": sum(r["prepared_rows"] for r in table_report),
            "sql_rows": sum(r["sql_rows"] for r in table_report),
            "sql_null_fields": sum(r["sql_null_fields"] for r in table_report),
            "primary_keys": sum(r["constraint_type"] == "PRIMARY KEY" for r in constraints),
            "trusted_foreign_keys": sum(r["constraint_type"] == "FOREIGN KEY" for r in constraints),
            "supporting_indexes": indexes, "reporting_views": len(views),
            "controls_passed": len(controls_report),
            "product_text_fields_verified": sum(r["product_text_fields_verified"] for r in table_report),
            "invalid_product_intervals": findings["bi.vDimProduct"],
            "repeated_quota_grain_rows": findings["bi.vSalesQuota"],
            "negative_inventory_rows": findings["bi.vInventory"],
            "load_status": "PASS",
            "business_quality_status": "OPEN_FINDINGS" if any(findings.values()) else "NO_FLAGGED_ROWS_IN_VIEWS",
        }]
        reports = {
            "04_sql_load_summary.csv": summary,
            "04_sql_table_reconciliation.csv": table_report,
            "04_sql_column_reconciliation.csv": column_report,
            "04_sql_control_totals.csv": controls_report,
            "04_sql_constraints.csv": constraints,
            "04_sql_view_validation.csv": views,
        }

        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        # Prepare report files before committing the database transaction.
        with tempfile.TemporaryDirectory(prefix="stage04_", dir=REPORT_DIR) as temporary:
            temp = Path(temporary)
            write_reports(temp, reports)
            connection.commit()
            committed = True
            for name in reports:
                (temp / name).replace(REPORT_DIR / name)
                print("Saved:", name)
        print(f"\nLOAD PASS | {summary[0]['sql_rows']:,} SQL rows | 39 trusted foreign keys")
        print(f"Business quality: {summary[0]['business_quality_status']}")
        print("Prepared files were not modified.")
    except Exception:
        if not committed:
            connection.rollback()
            print("Warehouse transaction rolled back. No partial load was committed.")
        else:
            print("Database commit succeeded, but report publishing was incomplete.")
        print("Any older Stage 04 reports do not represent this attempt.")
        raise
    finally:
        connection.close()


if __name__ == "__main__":
    main()
