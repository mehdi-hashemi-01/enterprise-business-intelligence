# Stage 06 — Monthly & Yearly Sales Trends

## Objective

Extend the validated Stage 05 SQL KPIs into calendar-month and calendar-year trajectories. Separate order activity from monetary measures, make observation gaps and boundary periods explicit, and compare adjacent years on matched calendar-month numbers.

## Run order

1. Retain the successful Stage 05 reports and SQL queries. Stage 06 uses `05_kpi_summary.csv`, `05_sales_kpis_all_time.csv`, `05_sales_kpis_common_period.csv`, `05_sales_order_quality.csv`, and `sql/05_sales_order_quality.sql`.
2. In `scripts/06_analyze_sales_trends.py`, configure `SERVER` to match Stage 05 (default `localhost` for a local default SQL Server instance), `DATABASE = "EnterpriseBI_Portfolio"` and the ODBC driver. Windows Integrated Authentication is used. The database is read-only for this workflow; no schema or data changes are issued. Set the certificate option appropriately outside local development.
3. Run `06_analyze_sales_trends.py` directly in PyCharm. Wait for PASS before plotting.
4. Run `06_plot_sales_trends.py`; it consumes only the CSVs. The default chart currency key is 100 (USD). Dependencies are the existing `pyodbc`, `pandas`, and `matplotlib`.

## Calendar and comparison policy

- Use OrderDate, not shipping or due date. Monthly grain = first day of calendar month; yearly grain = January 1. Source fiscal periods are not used in this stage.
- Activity summaries contain lines, distinct channel-orders and units. Do not combine money across CurrencyKey values. Orders are additive across time and currencies only after the current order-grain audit confirms no cross-date or multi-currency orders. SQL independently aggregates channel/month and channel/year counts.
- From the validated sales date bounds, the calendar grid spans December 2010–January 2014 (38 months, 5 calendar years). The shared interval is December 29, 2010–November 29, 2013. The 34 whole calendar months within that shared interval are January 2011–October 2013. These bounds are not proof of reporting completeness: Reseller had only 40 observed order dates across its entire historical range.
- Each channel or recorded currency group gets a calendar scaffold, including periods with no observations. `channel_bounds_status`, `group_bounds_status` and `shared_bounds_status` independently describe whether a period is `OUTSIDE_BOUNDS`, `PARTIAL_BOUNDARY` or `WITHIN_BOUNDS`. `observation_status` records `OBSERVED` or `NO_OBSERVED_SALES`. Absent metrics are blank, not zero. `observed_months`, `observed_order_days`, and `calendar_days` expose observation frequency; they are not completeness scores.
- Full-history annual amounts include partial boundary years and are not directly comparable growth rates. For each adjacent-year pair, select identical calendar month numbers that are fully inside common observed date bounds and have observations in both channels in both years. Use the same month set for all channel/currency comparisons in that pair. Currency-group comparisons additionally require observations in every selected month of both years within the group's own bounds. Otherwise mark `INCOMPLETE_GROUP_OBSERVATIONS` or `PARTIAL_GROUP_BOUNDS`; do not fill missing amounts. If no matched months exist, mark `NO_MATCHED_MONTHS`.
- The comparison is a matched observed-calendar-window analysis, not a proof of operational completeness, underlying demand growth or full-year performance. Different pairs may use different month sets.

## Measures

| Measure | Definition |
|:--|:--|
| Order lines | Count of source sales rows |
| Order count | Distinct SalesOrderNumber within channel and period |
| Units | Sum of OrderQuantity |
| Net sales | Sum of recorded SalesAmount |
| Product cost | Sum of TotalProductCost |
| Gross profit | Sum of SalesAmount minus TotalProductCost |
| Gross margin % | 100 × sum(gross profit) / sum(net sales), only for a positive denominator |
| Average order value | Sum(net sales) / distinct channel-orders; valid after order-grain audit |
| Average selling price | Sum(net sales) / units |
| Discount rate % | 100 × sum(discount amount) / sum(extended amount) |
| Change % | (comparison − base) / base × 100, only with a positive base and matched observations |
| Gross margin change | Difference in percentage points, not an ordinary percent change |

Monetary fields are fixed-decimal recorded amounts grouped by currency key (not asserted converted local currency). Ratios are calculated from aggregated numerators and denominators, never averaged across months. Exchange-rate direction and monetary basis remain unresolved. Do not treat positive rate-key coverage as approval for currency conversion.

## Outputs

| CSV | Grain or contents |
|:--|:--|
| `06_monthly_sales.csv` | Calendar month × channel × recorded currency key; activity, amounts, ratios, observation and boundary flags |
| `06_yearly_sales.csv` | Calendar year × channel × recorded currency key; independently aggregated annual measures and coverage |
| `06_monthly_channel_activity.csv` | Calendar month × channel; nonmonetary activity and coverage |
| `06_yearly_channel_activity.csv` | Calendar year × channel; nonmonetary activity and coverage |
| `06_comparable_channel_years.csv` | Adjacent-year pair × channel; matched months and activity changes |
| `06_comparable_currency_years.csv` | Adjacent-year pair × channel × recorded currency key; comparable amounts, ratios and changes or explicit unavailable status |
| `06_trend_summary.csv` | Scope, observed counts, eligible comparison counts and technical status |
| `06_trend_validation.csv` | Reconciliation detail |

The extraction runs SQL monthly and yearly aggregates separately, re-runs monthly currency aggregates over the exact Stage 05 common interval (including its partial final month), reconciles both scopes to Stage 05, reconciles annual totals to monthly totals, checks independently aggregated channel activity, and validates gross-profit identities and discount residuals. The latter uses the Stage 05 tolerance of 0.0002 per line for source rounding. A failed check writes `06_trend_validation_failed.csv` and does not replace previous successful trend reports; do not treat older outputs as a new successful run.

## Figures

- `06_monthly_channel_activity.png` — orders and units by channel, gaps retained.
- `06_monthly_coverage.png` — month status by channel.
- `06_monthly_recorded_currency.png` — same recorded currency key net sales and margin trends.
- `06_yearly_channel_activity.png` — volume by year with observed-month labels and hatched boundary years.
- `06_matched_year_unit_change.png` — matched-calendar-month unit changes.

## Executed results

The local SQL Server execution passed all **2,853 validation checks**. The output reconciles 121,253 sales lines, 31,455 distinct channel-orders and 274,776 units to Stage 05. The monthly grid contains 284 observed channel-currency rows (out of 418) and 71 observed channel rows (out of 76). Four channel-year comparisons and 13 of 22 channel-currency-year comparisons are available. The remaining nine currency comparisons are marked INCOMPLETE_GROUP_OBSERVATIONS.

A separate exact-decimal review of the exported CSVs confirmed the additive monthly, annual, channel, all-time Stage 05 and available matched-pair totals. This is an independent reconciliation of the reports, not a second query of SQL Server. See the [README](../README.md#stage-06--monthly--yearly-sales-trends) for the analytical findings, including the 2013 internet volume increase, lower USD-key selling price, and reseller margin deterioration.

Stage 07 can extend these observations into growth and seasonality analysis. The data are short, heterogeneous and sparse in the reseller channel; seasonality estimates should not be presented as reliable forecasts, or as proof of recurring demand patterns.
