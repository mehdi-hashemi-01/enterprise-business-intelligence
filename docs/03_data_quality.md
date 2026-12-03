# Stage 03 — Data Quality & Referential Integrity

## Objective

Validate the prepared AdventureWorksDW reporting tables before building the SQL Server reporting layer and Power BI semantic model. The script audits the published Stage 02 files; it does not repair or remove records.

## Inputs and execution

- `data/processed/{Table}.csv.gz` for all 21 tables, with headers.
- `reports/tables/02_preparation_summary.csv` and `02_conversion_profile.csv` from the successful preparation run.
- The existing project dependencies (pandas 2.0+ and NumPy, installed with pandas).

Run `scripts/03_check_data_quality.py` from PyCharm. No database connection or command-line arguments are needed. All dimensions are available for lookups, and fact tables are read one at a time.

## Validation scope

| Area | Policy |
|:--|:--|
| Profile reconciliation | Require the expected columns in order; compare record counts, field counts and per-column empty counts with the preparation reports; flag noncanonical whitespace-only text. |
| Prepared types | Check populated numeric, bit and ISO date/datetime values against the canonical Stage 02 formats and supported ranges. |
| Reporting keys | Check 21 expected reporting keys for blanks and duplicates. For both sales facts, use order number plus order-line number; for inventory use product plus date; for currency rates use currency plus date. These are reporting-grain assumptions, not SQL constraint verification. |
| Additional business grains | Review repeated employee/year/quarter quota and date/organization/department/scenario/account finance combinations. Retain all rows until their business meaning is confirmed. |
| Duplicate rows | Distinguish all rows in a duplicate group from the excess rows beyond the first. |
| Relationships | Check 39 in-scope dimension and fact relationships. Only the optional product subcategory and four parent hierarchy keys may be blank under this reporting model. A zero key is valid if a matching dimension row exists. |
| Join safety | Calculate projected inner and left join counts using parent-key multiplicity rather than materializing joins. A left join increases row count if the parent is not unique. |
| Hierarchies | Detect cycles and self-parent references in employee, account, organization and department hierarchies. Blank roots are allowed. |
| Date quality | Match date keys against date fields; check order, due and ship chronology and effective-date ranges. Late shipment is a business-review condition, not proof of invalid data. Check whether quota date conventions align with the calendar year and quarter. |
| Required analytical fields | Flag rows with blanks in selected analytical amounts, measures and dates expected to be populated. |
| Financial reconciliation | Check extended amount, net sales and total cost formulas with Decimal arithmetic and a 0.0001 absolute residual tolerance. Review the discount percentage formula using a 0.01 tolerance. |
| Business rules | Review unusual negative amounts, stock and costs, discount percentages outside 0–1, and non-positive order quantities. Currency rates must be positive. Finance Amount may be signed. |

Alternate product and employee identifiers are not presumed unique: they may represent slowly changing dimensions. Relationships to source tables outside the selected 21-table scope (e.g. unit-of-measure codes), exchange-rate direction, currency conversion, KPI definitions, and full SCD validity checks are outside this stage. Inventory balances are not summed across dates, and inventory movement reconciliation across dates is deferred until the snapshot convention is confirmed.

## Reports

All five CSVs are exported to `reports/tables/`. They contain aggregate diagnostics, not raw customer or employee records.

| Report | Contents |
|:--|:--|
| `03_quality_summary.csv` | Overall status, row and table totals, number of checks, orphan relationship occurrences, and join risks |
| `03_table_quality.csv` | Expected vs actual profile, blank count mismatches, and full-record duplicates |
| `03_key_validation.csv` | Reporting-key and additional business-grain uniqueness; incomplete and duplicate keys |
| `03_relationship_validation.csv` | Blank and unmatched child keys, matching rate for populated keys, parent duplicates, and projected join cardinality |
| `03_business_rule_validation.csv` | Type, date, monetary, range and hierarchy rules; valid operands, skipped rows, and violations |

### Status definitions

- **PASS** — No violation among the evaluated rows.
- **FAIL** — A structural, reporting-key, relationship, required-value, logical-type or other configured integrity rule failed. Investigate before loading the reporting layer.
- **REVIEW** — An observation needs business interpretation; the row is not automatically considered invalid.
- **SKIP** — No eligible rows were available for the check. Individual rules also report how many rows were not evaluated because required operands were unavailable.

If any integrity check fails, the overall status is FAIL and the script returns exit code 1 after exporting the reports. Otherwise the overall result is REVIEW if any check requires review or was skipped, and PASS if all checks pass. An incomplete run (missing file, inconsistent metadata or bad header) aborts before publishing new results; previous reports do not represent that attempt.

Orphan and required-blank totals are relationship occurrences, not unique source records. Likewise, violation counts from different rules must not be added as a number of defective records, since one record may violate multiple rules. A high nonblank match rate alone does not establish a safe relationship: parent uniqueness and required-key completeness also matter.

## Implementation verification

The script was tested with synthetic data matching all 21 tables and 279 retained columns. The clean fixture had 50,654 rows, including 50,000 inventory records, and completed 342 checks with PASS. A deliberately corrupted fixture confirmed detection of duplicate keys and rows, missing required keys and values, orphan keys, join fan-out, hierarchy cycles, inconsistent dates, incorrect sales arithmetic, invalid rates and inventory review conditions.

The synthetic checks are implementation tests, not findings about the original AdventureWorksDW data. Run the script against the actual prepared dataset and review the exported reports before recording Stage 03 findings in the project README.

## First executed audit and targeted follow-up

The initial real-data execution audited 976,065 rows and produced 338 PASS, 2 FAIL, 2 REVIEW and no fully skipped checks. All 21 expected reporting keys and all 39 configured relationships passed; zero complete duplicate records, required blank references, orphan references or projected left-join fan-out were reported. The four findings and original reports are described in the README.

| Diagnostic file (generated locally) | Use |
|:--|:--|
| `03_product_profile_diagnostics.csv` | Compare counts from the C and Python parsers for each retained DimProduct column; identify fields containing NUL and compare with the original profile. |
| `03_product_date_diagnostics.csv` | Trace reversed product intervals or mismatched dates/keys against the original raw CSV when available. |
| `03_quota_grain_diagnostics.csv` | Show date, surrogate key and quota amount for records in repeated employee-quarter groups. |
| `03_inventory_balance_diagnostics.csv` | Group negative stock balances by ProductKey, with count, minimum balance and observed date range. |

The parser-safe revision of the main checker uses pandas' Python parser rather than the C parser, which can truncate embedded NUL characters. A synthetic regression test verified the difference and confirmed that the revised checker retains a genuine date chronology failure and the two business-review conditions. The subsequent actual-data run and diagnostic comparison confirmed the same cause: 287 NUL-containing values in each of SpanishProductName and FrenchProductName. All 574 extra blanks disappear when the text-preserving Python parser is used. All 21 table profiles reconcile to Stage 02. Preserve the initial audit snapshot separately if required for a before/after comparison. No source dates, quota values, inventory values or product text are changed.

## Latest executed results and downstream policy

The revised run reports 339 PASS, 1 FAIL, 2 REVIEW and 0 SKIP across 342 checks. All 21 reporting keys and 39 relationships pass, with no orphan, required blank or fan-out occurrences.

- Completeness: resolved. Warehouse-wide empty fields reconcile to 191,656.
- Product dates: all 200 reversed intervals match the original CSV; every evaluated closed interval is invalid. Keep the chronology rule as FAIL, preserve source values and avoid as-of joins on these intervals.
- Quota: 20 unique records within ten repeated employee-quarter groups, all in 2011 Q3. The two dates are July 1 and September 29; seven later targets increase, two decrease and one is unchanged. Target versioning remains unconfirmed.
- Inventory: 3,319 negative balances, 115 ProductKey values, minimum -494. The five largest affected groups account for 43.87% of negative record occurrences.

The investigative stage is complete, but the strict audit remains FAIL. The committed Stage 04 load has status PASS and explicitly retains business_quality_status OPEN_FINDINGS. Do not treat this as a quality waiver for historical product intervals, quota attainment or inventory interpretation. Use validated reporting keys and carry the restrictions into the appropriate analytical stages.
