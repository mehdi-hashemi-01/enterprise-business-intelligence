# Stage 02 — Data preparation and type conversion

The source is the same AdventureWorksDW CSV package used in stage 01. The preparation step reads the original column names and SQL types, normalizes values, checks the results against the stage 01 profile and writes 21 compressed CSV files with named columns.

## Run in PyCharm

1. Place `scripts/02_prepare_source_tables.py` in the project.
2. Keep the original CSV files and `instawdbdw.sql` in `dataset/`.
3. Ensure `reports/tables/01_table_summary.csv` and `01_column_summary.csv` exist. If the dataset version changed, rerun `01_inspect_dataset.py`.
4. Run `02_prepare_source_tables.py` directly in PyCharm using the same interpreter as stage 01.

No database connection or additional package installation is required if the earlier requirements are installed.

## Conversion rules

| Source type | Prepared representation |
|:--|:--|
| int, smallint, tinyint | Integer text; SQL integer ranges are checked |
| bit | 0 or 1 |
| money | Exact decimal text with four fractional digits; no float conversion or rounding of extra precision |
| float | Finite floating-point numbers |
| date | ISO date, YYYY-MM-DD |
| datetime | ISO date and time, including microseconds |
| char, nchar, varchar, nvarchar | Original nonblank text, with identifiers and leading zeros preserved |
| Three binary image columns | Excluded from the reporting copies, but retained in the original dataset |

Empty or whitespace-only fields remain missing and are written as empty CSV fields. Literal text such as `NA` and `NULL` is not automatically interpreted as missing. Invalid nonblank typed values are counted as conversion errors; they are not silently accepted as ordinary missing values.

The excluded image fields are `DimProduct.LargePhoto`, `DimEmployee.EmployeePhoto` and `DimSalesTerritory.SalesTerritoryImage`. All 21 tables and other columns are retained, and no records are removed or deduplicated.

CSV does not store a physical data-type schema. The column conversion profile records the intended type of each output column, which will be used when reading the data for stage 03 and loading it into SQL Server. When inspecting CSV files in pandas, use `dtype=str, keep_default_na=False` if leading zeros, exact monetary text or literal missing-value-like strings must be preserved.

## Output files

The prepared files are saved in `data/processed/` as `DimDate.csv.gz`, `FactInternetSales.csv.gz`, and the corresponding files for the other tables. Keep this directory out of version control; the files contain source-level data.

| Report in reports/tables/ | Contents |
|:--|:--|
| `02_preparation_summary.csv` | Row and column totals before and after preparation, image exclusions, empty-field reconciliation, conversion errors and publishing status |
| `02_conversion_profile.csv` | Ordered source schema, intended output types and per-column raw/prepared counts |
| `02_conversion_issues.csv` | Conversion or structure failures, profile mismatches and the first affected source row where available |
| `02_date_coverage.csv` | Minimum and maximum valid dates, eligible row counts and missing/invalid dates for each date field |

No row-level source records are included in these four aggregate reports; date coverage contains aggregate date bounds.

The script first creates temporary candidate files. It publishes the new prepared tables only when all tables pass the row-count, schema, per-column empty-field, and conversion checks. If a data-related check fails, the issue report explains the problem and existing prepared files remain unchanged. Candidate rows and dates in a failed run are diagnostic only. The `published` column must be true for downstream analysis.

The reconciliation compares the current source against stage 01 row and empty-field counts, not a byte-level checksum. Primary-key uniqueness, foreign-key relationships, allowed text lengths, financial reconciliation, date sequences and business-value rules remain separate checks for later stages.

## Completed run

- 21 prepared tables (15 dimensions and six facts)
- 976,065 rows, with all source records retained
- 279 analytical columns after excluding three binary image attributes
- 191,656 remaining raw-empty field positions (one of the stage 01 empty fields belongs to an excluded image)
- Zero invalid conversions; all 21 tables passed and were published according to the execution summary
- 8.675 MB in prepared files compared with 83.762 MB in the original selected files

These results are recorded in the four stage 02 reports. All source and prepared profile counts were reconciled with stage 01.
