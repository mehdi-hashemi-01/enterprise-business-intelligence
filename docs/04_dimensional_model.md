# Stage 04 — Dimensional Modeling & SQL Server

## Purpose

Build a separate, typed reporting warehouse from the exact 21 prepared AdventureWorksDW files. The model preserves the six fact grains and 15 dimensions, rather than combining different-grain facts in a single large table. The original source tables and prepared gzip files are not changed.

The model is derived from the Stage 02 conversion profile and the 21 reporting keys and 39 relationships tested in Stage 03. It is an analytical schema, not a byte-for-byte recreation of Microsoft's original SQL definitions.

![Dimensional bus matrix](../assets/figures/04_dimensional_bus_matrix.png)

## Model contents

| Schema | Contents |
|:--|:--|
| `dw` | 21 typed tables (15 dimensions, 6 facts), 279 retained columns, 21 primary keys, 39 validated foreign keys, six nonclustered indexes |
| `bi` | Five reporting views for product, sales, quotas, inventory and finance |

Read the [column catalog](04_model_columns.csv), [grain catalog](04_model_grains.csv) and [relationship catalog](04_model_relationships.csv) for the exact design. The 39 relationships include 28 direct fact-to-dimension links and 11 dimension/hierarchy links. The order, due and ship date keys reference the same date dimension, but represent distinct date roles.

### Grain and keys

| Fact | Reporting key | Interpretation |
|:--|:--|:--|
| FactInternetSales | SalesOrderNumber + SalesOrderLineNumber | One internet order line |
| FactResellerSales | SalesOrderNumber + SalesOrderLineNumber | One reseller order line |
| FactFinance | FinanceKey | One finance record |
| FactSalesQuota | SalesQuotaKey | One recorded sales quota |
| FactProductInventory | ProductKey + DateKey | One product-date inventory record |
| FactCurrencyRate | CurrencyKey + DateKey | One currency-date exchange rate |

Dimensions preserve their source surrogate keys. Product and employee alternate identifiers are not presumed unique across historical versions. The warehouse does not create direct fact-to-fact relationships.

### Target types

| Prepared type | SQL Server |
|:--|:--|
| Integer | Source-width int, smallint or tinyint |
| Bit | bit |
| Money | decimal(19,4) |
| Float | float(53) |
| Date | date |
| Datetime | datetime2(6) |
| Text | nvarchar(max); the sales-order key uses nvarchar(128) with a binary collation |

The source SQL profile provides types but not all declared text lengths. Non-key string columns therefore use Unicode max-length types to avoid arbitrary truncation; the indexed order identifier is bounded to 128 UTF-16 code units and checked before insertion. Empty prepared fields become SQL NULL. Keys, required foreign keys and selected required analytical fields are NOT NULL. Optional product classification and parent-hierarchy references retain nullable relationships.

Unicode text is transferred as UTF-16 little-endian bytes and converted to nvarchar inside SQL Server. This avoids string termination at embedded NUL characters. Byte totals are reconciled for every text column, and DimProduct text values are also compared byte-for-byte by ProductKey. This preserves unusual source content for audit; a later reporting layer can choose appropriate display-safe labels.

## Execution

1. Install the SQL Server Database Engine. SSMS or DataGrip is a client for that engine, not a replacement for it.
2. Connect to the local SQL Server instance in SSMS or DataGrip. Note its exact server/instance name and ensure your Windows login has permission to create the project database.
3. Install Microsoft [ODBC Driver for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server). The loader prefers Driver 18 and falls back to Driver 17 when available.
4. In PyCharm's **Python Interpreter** package settings, install `pyodbc` in the same interpreter used in Stages 01–03. The updated requirements file includes it.
5. Extract this Stage 04 package into the existing project. Keep the 21 files `data/processed/{Table}.csv.gz` and the Stage 02 and 03 reports in `reports/tables/`.
6. Open `scripts/04_load_sql_server.py`. Set `SERVER` to the actual SQL Server name. The default `r".\SQLEXPRESS"` is only an example for a local Express named instance. A local default instance may use `localhost`. The database name defaults to `EnterpriseBI_Portfolio`; change it if that name is already in use.
7. Run the Python script directly in PyCharm. It uses Windows Integrated Authentication and creates the dedicated database if needed. No passwords, argparse, command-line tools, or manual SQL execution are required. TrustServerCertificate is enabled for local development; for a remote connection use a trusted certificate and set it to False.
8. On success, connect to the target database in your SQL client and refresh its object explorer. Open `sql/04_validate_warehouse.sql` and run the read-only inspection queries. The other SQL files are executed by the loader; do not run them manually before it.

### Loader behavior

- Checks the Stage 02 model and report scope and verifies Stage 03 keys, duplicates and relationships.
- Allows the two known initial DimProduct exceptions to proceed only to independent validation. Every actual prepared column's blank count must reconcile exactly with Stage 02. If the original mismatch persists with the text-preserving CSV reader, the load stops.
- Creates tables from the SQL files, verifies their catalog types, then streams gzip files into SQL in batches of 5,000. Uses native parameters and exact Decimal money. Numeric-only tables use optional fast_executemany; text tables use ordinary parameterized inserts to protect variable-length values.
- Reconciles each table against actual SQL queries, not catalog row estimates. Checks all 279 per-column NULL counts, text byte totals, date bounds and 38 numeric control totals (24 money, nine float, five quantity/balance checks). Float sums use an explicit tolerance; money and integer totals must match exactly.
- Adds all foreign keys using WITH CHECK, verifies exact column endpoints and checks that all constraints are enabled and trusted.
- Creates six nonclustered indexes on useful date/filter columns and five views, checking their row counts and sales channel counts.
- Commits only after all technical checks succeed. The six status reports are published after commit. If a data/SQL check fails before commit, the entire warehouse transaction is rolled back; the newly created empty database may remain.

The loader deliberately refuses to populate a database that already contains user tables, views, procedures or the dw/bi schemas. It never uses DROP, TRUNCATE, or DELETE. An existing successful deployment can be inspected with the read-only SQL file. For a separate new load, select a new database name instead of rerunning into the existing warehouse.

### Reporting views

| View | Expected row count based on Stage 02 | Purpose |
|:--|--:|:--|
| bi.vDimProduct | 606 | Product classification with category and subcategory; unclassified and reversed effective-date flags |
| bi.vFactSales | 121,253 | UNION ALL of internet and reseller lines, explicit SalesChannel, recorded currency key and line-level gross profit |
| bi.vSalesQuota | 163 | Exposes repeated employee-calendar-quarter grain using QuotaGrainRows |
| bi.vInventory | 776,286 | Product-date inventory records with IsNegativeBalance |
| bi.vFinance | 39,409 | Finance records with organization-currency context, without aggregation |

These are expected counts, not executed SQL outcomes. The sales view's grain includes channel, order number and line number. It does not convert currency or combine channel totals into a reporting-currency KPI. The finance view exposes organization currency context but does not infer a finance Amount conversion convention. Inventory balances are not summed across reporting dates.

### Stage 03 findings carry forward

The initial real-data audit reported two failures and two review items. Stage 04 distinguishes technical load success from open business-quality findings:

- The product blank-count anomaly must reconcile against the original Stage 02 profile when the gzip file is read without a truncating parser; this is a hard load gate.
- Any reversed product effective-date intervals remain stored and flagged. Do not use the affected dates for historical as-of joins until the source-data issue has been resolved.
- Repeated employee-quarter quotas retain every SalesQuotaKey. Their aggregation policy must be decided before calculating attainment.
- Negative inventory balances remain stored and flagged, not replaced with zeros.

Technical `load_status=PASS` therefore does not imply a flawless source dataset. `business_quality_status=OPEN_FINDINGS` means at least one of the three reporting-view exception counts is nonzero. The original Stage 03 audit remains documented independently.

## Generated reports

| Output in reports/tables/ | Contents |
|:--|:--|
| `04_sql_load_summary.csv` | Deployment totals, table/column counts, SQL keys, indexes, views, open issue counts |
| `04_sql_table_reconciliation.csv` | Expected and observed prepared rows, SQL rows, NULLs and text byte verification |
| `04_sql_column_reconciliation.csv` | All 279 column completeness checks, byte totals for text and date bounds |
| `04_sql_control_totals.csv` | Technical source-to-SQL numeric totals, difference and tolerance |
| `04_sql_constraints.csv` | Actual primary keys and trusted foreign keys from SQL Server metadata |
| `04_sql_view_validation.csv` | View row counts and the three business-quality exception counts |

Technical numeric totals are transfer controls, not business KPIs. For example, a sum of inventory balances across dates or recorded amounts across mixed currencies is not a valid management measure. The totals are used only to detect changes during loading.

## Troubleshooting

| Symptom | Action |
|:--|:--|
| No module named pyodbc | Install pyodbc in the current PyCharm interpreter. |
| ODBC driver unavailable | Install the Microsoft Windows ODBC Driver 18 or 17, not only the Python package. |
| Server or login error | Use the exact instance name from SSMS/DataGrip, ensure the SQL Server service is running, and verify Windows permissions. |
| Target database is not empty | Inspect the existing warehouse or choose a new project database name. No objects are dropped by the script. |
| DimProduct blank-count mismatch | Run the Stage 03 diagnostics and check the prepared file against the conversion profile before proceeding. |
| Fast parameter-array error | Set FAST_EXECUTEMANY = False and rerun after the rolled-back attempt. Loading will take longer. |

Do not publish the raw or prepared customer/employee tables or database backups to GitHub. Keep scripts, model metadata, aggregated reports and figures.

## Verification so far

The static SQL model has been checked against the actual Stage 02 column catalog and Stage 03 key/relationship definitions. The Python loader's conversion and reconciliation logic has been exercised using a synthetic fixture of 50,654 rows across the same 21 tables and 279 columns, with a test double representing SQL aggregate responses. The fixture includes NUL-containing Unicode text, reversed product dates, a repeated quota grain and negative inventory. Negative tests reject invalid prepared values, row/blank-profile mismatch and SQL NULL discrepancies.

The subsequent local SQL Server run completed successfully. The supplied reports reconcile 21 tables, 976,065 records, 279 columns, 191,656 null fields, 13,938 product text fields, 38 numeric controls, 21 primary keys, 39 trusted foreign keys, six reported supporting indexes and five views. All 403 detail rows in the five detailed reports pass. The load summary reports PASS and OPEN_FINDINGS. The three flagged business exceptions match the Stage 03 diagnostics exactly (200 invalid product intervals, 20 quota rows in repeated groups, 3,319 negative inventory records). The local run validates observed deployment behavior; transaction rollback under a real SQL Server failure and performance have not been independently tested.
