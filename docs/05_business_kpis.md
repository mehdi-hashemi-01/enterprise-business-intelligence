# Stage 05 — SQL Analytics & Business KPI Development

## Purpose

This stage turns the deployed AdventureWorksDW reporting model into reproducible management measures. SQL Server performs the aggregation; Python orchestrates the queries, reconciles the results against the base facts and exports compact, traceable reports.

**Execution status:** Stage 05 completed on the local SQL Server database EnterpriseBI_Portfolio. All 684 configured checks passed across 976,065 warehouse records. The nine real CSV reports and four actual-data figures are available. For business findings and interpretation, see [the project README](../README.md#stage-05--sql-analytics--business-kpi-development).

## Reporting grains and periods

A sales line is identified by sales channel, sales order number and line number. An order is identified by sales channel and sales order number. Internet buyers are distinct CustomerKey values; reseller buyers are distinct ResellerKey values. ProductKey counts reflect dimension members, not necessarily distinct business products.

Each monetary result is calculated separately for one sales channel and recorded CurrencyKey. Currency codes and names are descriptive labels, not evidence that the underlying amounts are denominated in those currencies. The monetary basis and direction of exchange rates must be investigated before a cross-currency total or converted currency amounts can be published.

- **All time:** all observed order lines in both channels.
- **Common period:** the intersection of the observed minimum and maximum order dates of both channels, inclusive. The query uses a half-open datetime filter that includes the whole final day. This window alone does not establish complete daily, monthly or annual coverage.
- Distinct orders, buyers and products are non-additive across currency groups and other overlapping segments. The summary counts channel-orders independently of currency membership.
- An order can contain lines in more than one currency or be partially excluded by the period filter. Average order value is unavailable for any affected channel-currency group. No partial order value is presented as a complete order value.

## KPI dictionary

| KPI | Definition | Reporting interpretation |
|:--|:--|:--|
| Sales lines | COUNT of order-line rows | Recorded transactional activity |
| Orders | Distinct SalesOrderNumber within channel and currency group | Count only group membership; do not sum overlapping memberships |
| Units sold | SUM(OrderQuantity) | Recorded quantities on included lines |
| Active buyers | Distinct CustomerKey or ResellerKey for the relevant channel | Buyers with observed sales, not all dimension members |
| Active products | Distinct ProductKey | Product dimension members with observed sales |
| Extended amount | SUM(ExtendedAmount) | Recorded pre-discount line amount |
| Discount amount | SUM(DiscountAmount), rounded to four decimal places per line | Recorded line discounts |
| Net sales | SUM(SalesAmount) | Recorded after-discount sales, excluding separately reported tax and freight |
| Product cost | SUM(TotalProductCost) | Historical line product cost |
| Gross profit | SUM(SalesAmount - TotalProductCost) | Product-level gross profit, not operating or net income |
| Gross margin (%) | 100 × Gross profit / Net sales | Weighted ratio of totals; undefined when net sales are nonpositive |
| Average order value (AOV) | Net sales / Distinct orders | Only for groups with complete single-currency orders |
| Average selling price (ASP) | Net sales / Units sold | Undefined when units are nonpositive |
| Discount rate (%) | 100 × Discount amount / Extended amount | Weighted ratio; undefined when extended amount is nonpositive |
| Tax amount | SUM(TaxAmt) | Separately recorded tax; excluded from net sales |
| Freight amount | SUM(Freight) | Separately recorded freight; excluded from net sales |

Blank ratio fields represent unavailable or undefined measures, not zero. Monetary totals preserve four decimal places; percentages are reported to six decimal places and per-order/per-unit values to four. The validation checks the SQL output against independently recomputed ratios and base-fact aggregates.

## Additional reporting readiness

| Area | Measure / check | Interpretation |
|:--|:--|:--|
| Exchange rates | Exact CurrencyKey + OrderDateKey match, missing rate and nonpositive rate counts | Coverage of sales lines only; both rate fields must be positive for the positive-rate classification. No currency conversion or implicit rate of one. |
| Quotas | Employee + calendar year + calendar quarter groups, repeated quota records, matched reseller activity | Aggregate both sides before matching. Attainment is deferred until the repeated target semantics and compatible monetary basis are established. |
| Finance | Record coverage by scenario and organization currency, distinct accounts/departments/organizations, dates and amount signs | Not a P&L or budget variance result. Account signs, scenario comparability, rollups and currency basis remain unresolved. |
| Inventory | Latest observed inventory date across the fact, units-balance sign by product, product coverage, negative-balance history | Single-date snapshot only. Missing products are not zero balances. Unusual negative balances remain visible; no inventory valuation or stockout claim is inferred. |

## SQL files

All nine queries are read-only and use the `dw` and `bi` schemas deployed in Stage 04.

| File | Purpose |
|:--|:--|
| `05_model_status.sql` | Verify database and warehouse metadata, including trusted foreign keys |
| `05_source_counts.sql` | Recount all 21 source-backed SQL tables |
| `05_sales_order_quality.sql` | Channel-order grain, currency/date multiplicity, recorded date coverage |
| `05_sales_kpis.sql` | Sales activity, amounts and calculated measures for a parameterized date scope |
| `05_sales_reconciliation.sql` | Independent base-fact control totals for the same scope |
| `05_sales_currency_coverage.sql` | Exact sales-line exchange-rate match and usable-sign coverage |
| `05_quota_readiness.sql` | Employee-quarter grain and reseller coverage |
| `05_finance_readiness.sql` | Scenario, organization-currency and signed-amount coverage |
| `05_inventory_kpis.sql` | Latest observed snapshot and historical negative-balance records |

The KPI and reconciliation queries each accept two bound date parameters. Run the Python driver rather than executing the question-mark placeholders directly in SQL Server Management Studio. For manual exploration, use declared date variables in place of those placeholders and specify the desired dates.

## Validation and local execution

1. Complete Stage 04 with a committed technical load. The driver requires `04_sql_load_summary.csv` with `load_status=PASS` and `04_sql_table_reconciliation.csv` with 21 matching table counts in `reports/tables/`.
2. Copy the Stage 05 update into the existing repository. Keep earlier scripts, data and reports.
3. In `scripts/05_develop_business_kpis.py`, use the same SERVER and DATABASE as Stage 04. The defaults are `.\SQLEXPRESS` and `EnterpriseBI_Portfolio`, using Windows Integrated Authentication and Microsoft ODBC Driver 18 (or 17). The local-development trust-certificate setting is the same as Stage 04.
4. Run that script in PyCharm. It verifies deployed scope and row counts, queries the warehouse, checks both date scopes against direct fact totals, validates ratio calculations and reconciles coverage partitions. The discount residual tolerance is 0.0002 per line for the source rounding and floating-point discount representation; ratios use 0.0001 for amounts and 0.000001 percentage points for percentages.
5. On a successful run, inspect `05_kpi_summary.csv` and `05_kpi_validation.csv`. A technical pass does not resolve business-quality findings, authorize converting currencies, or establish that a live database has not changed since Stage 04. Run against the unchanged dedicated project warehouse with no concurrent data modifications.
6. Run `scripts/05_plot_kpi_results.py` after the successful KPI run. It checks the published validation summary before plotting.

SQL data, schemas and prepared CSV files remain unchanged. Output CSVs are staged locally before replacement. If a reconciliation fails, diagnostic checks are saved when available and new KPI exports are withheld; any previously published KPI reports or figures are from the earlier successful run and should not be mistaken for the failed attempt.

## Outputs (generated locally)

All CSV files are written to `reports/tables/`.

| Output | Contents |
|:--|:--|
| `05_kpi_summary.csv` | Overall scope, currency-rate and readiness coverage, validation summary; no cross-currency monetary total |
| `05_sales_kpis_all_time.csv` | All-history sales KPIs by channel and currency key |
| `05_sales_kpis_common_period.csv` | Same KPIs over the shared observed date bounds |
| `05_sales_order_quality.csv` | Independent order and coverage statistics by channel |
| `05_currency_rate_coverage.csv` | Rate matches, missing rates and nonpositive rates |
| `05_quota_readiness.csv` | Employee-quarter reporting grain and reseller sales coverage |
| `05_finance_readiness.csv` | Scenario- and currency-context record coverage |
| `05_inventory_kpis.csv` | Latest snapshot coverage and negative-balance history |
| `05_kpi_validation.csv` | Individual reconciliation results and tolerances |

The plotting script exports these figures to `assets/figures/`:

- `05_sales_activity.png` — sales lines and distinct channel-orders.
- `05_common_period_coverage.png` — observed date bounds and intersection.
- `05_sales_margin_common_period.png` — gross margin within each recorded currency group.
- `05_currency_rate_coverage.png` — exact rate-key coverage by channel and currency.

The reports and figures accompanying this update come from the supplied local SQL Server run. The figures were regenerated from those CSV exports.

## Implementation verification

The procedural Python pipeline and SQL query logic were exercised using a 21-table, 279-column synthetic fixture containing 50,656 records. The query logic was tested through a DuckDB translation of the SQL Server dialect, with simulated model metadata. The test passed 275 configured validation checks, including overlapping order identifiers across channels, date and currency splits, missing rates and an undefined margin/discount rate for zero sales amounts. A deliberately modified sales amount failed reconciliation as expected. All four figure exports were also exercised using the fixture.

The synthetic test was not a native SQL Server execution test. The subsequent local run supplied the actual SQL Server results: all 684 configured checks passed. An independent review of the nine CSV exports passed 186 additional consistency checks. The review did not query the live database again. A later review of the six supplied Stage 04 reports also reconciled all technical load controls; business-quality exceptions remain documented.
