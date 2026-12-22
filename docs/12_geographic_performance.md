# Stage 12 — Sales territory and geographic performance analysis

## Business scope

The analysis adds regional context to the earlier sales, product and customer analyses. It asks which recorded sales territories and countries contribute to volume and product gross profit, how their observed activity changes over comparable calendar periods, how concentrated their buyer base is, and how purchasing patterns and RFM segments vary by buyer geography.

This is a fictional sample warehouse, not a measure of real market size, addressable demand or geographic market share. All financial totals remain within a recorded currency key; no exchange-rate conversion is performed.

## SQL extraction and grain

`sql/12_geographic_sales.sql` reads `bi.vFactSales` and joins dimensions by their surrogate primary keys. It does not create or modify any warehouse objects. The source grain is (sales channel, sales order number, sales order line number). All lines of an order must agree on buyer, order date and recorded currency key. A sales territory need not be constant across all lines of an order; a split order is counted once in every observed market it touches.

The two geographic paths are deliberately separate:

- Transaction path: fact SalesTerritoryKey → DimSalesTerritory. The territory, country and territory group describe the recorded sales assignment.
- Buyer path: fact CustomerKey or ResellerKey → its buyer dimension → DimGeography → the geography's SalesTerritoryKey. This describes the buyer dimension's recorded geography, not a shipping address or historical as-of location.

A left join preserves source lines; missing key matches or multiplying joins fail validation. Unspecified labels (including blank and NA) are retained as a reporting group rather than discarded. Country-level agreement compares normalized English country labels; territory agreement compares surrogate keys. A mismatch is not automatically wrong and can reflect different business definitions.

The five independent reporting levels are `sales_group`, `sales_country`, `sales_territory`, `buyer_country` and `buyer_state`. Each level partitions lines independently. Do not sum data across levels. Territory rows keep the key; buyer country/state grouping includes country and state codes and labels to avoid name collisions. No address, buyer name or phone number is extracted.

## KPI definitions

For each channel, scope and geographic level:

- Sales lines: source order-line count.
- Orders: distinct order numbers in the group. Channel is part of order identity; split-market order counts are memberships, not additive totals across markets.
- Units: sum of OrderQuantity. Unit and line shares use the matching scope, channel and geographic-level denominator.
- Active buyers, active products: distinct buyer keys and product version keys, respectively; neither is additive across markets.
- Net sales: recorded SalesAmount; product cost: TotalProductCost; gross profit: net sales minus product cost. All monetary sums and comparisons retain CurrencyKey and currency code. Money is aggregated as integer units of 0.0001 and exported with four decimal places.
- Product gross margin = 100 × summed gross profit / summed positive net sales. It excludes operating expenses and is not net profit.
- Average selling price = net sales / units. Average order value = net sales / distinct orders only when no order in that market/currency group spans multiple markets at the same level. Otherwise it is left blank.
- Sales share: net sales divided by total recorded net sales for the channel, currency key, scope and geographic level. This is a share of the sample's recorded sales, not external market share.
- Observed order days and months count periods containing at least one transaction; they do not prove complete reporting.

Two scopes are published: `all_time` and `common_period` (intersection of the channels' observed date bounds). The currently validated common bounds are 2010-12-29 through 2013-11-29. A date intersection does not establish complete temporal coverage.

## Matched-year growth

The exact calendar-month sets from Stage 06 are reused and independently reconstructed from the common date bounds and both channels' observed months. The expected pairs for the current dataset are:

- 2011 → 2012: January, March, May, July–December (9 matched months).
- 2012 → 2013: January–October (10 matched months).

Every geographic group uses the same matched months in a pair. Numeric growth rates require the parent channel or channel/currency comparison to be eligible and the market to have observed activity and full in-bounds calendar months in both years. The market bounds are calculated from its own all-time first and last observed orders. The output shows both observed-month counts and in-bounds month counts. Unavailable rates are blank.

Observed base and comparison sums are still published for groups observed on either side, with a zero *recorded aggregate* on a side containing no lines, explicitly marked as no observation. This supports an additive decomposition of the **recorded** change, not imputed demand or proof of market entry/exit. For eligible parent groups, the unit contribution is market unit difference / parent unit difference × 100 when the parent change is nonzero. Positive and negative contributions can offset; they are accounting contributions, not causes. The order difference counts order memberships at the market level and is not additive across split markets.

Currency-level changes are calculated within a single recorded currency key; gross-margin change is in percentage points, not percent. Parent statuses such as partial group bounds make percentage changes unavailable regardless of market activity.

## Buyer concentration and geographic RFM

The concentration report aggregates recorded net sales by buyer within transaction territory/channel/currency/scope. Buyers are sorted by descending recorded sales. Top-1, top-5 and top-20%-of-buyers shares use the respective buyer totals divided by territory net sales. The top-20 count is rounded up. HHI is the sum of squared decimal buyer-sales shares multiplied by 10,000. Negative net sales are rejected under this concentration definition; zero net sales have no share/HHI. Tiny groups can have high concentration mechanically; the configurable minimum support is 30 buyers.

Stage 11 supplies the historical buyer-level lifecycle indicators. The country profile aggregates these once per channel-buyer using recorded home country, including historical repeat buyers and eligible 180- and 365-day window numerators and denominators. This is not a new country-specific churn model. Inactivity is measured at each channel's historical end date.

Stage 10 supplies channel/buyer/currency RFM profiles. Country segmentation retains the original scores and segment labels (not re-ranked locally). Buyer profile and monetary measures are grouped by country, channel and currency key. Counts across currencies need not be distinct buyers.

## Market review rules

The common-period territory/currency report flags negative gross profit, margin below a configurable 5% threshold (when positive net sales permit a margin), and top-five buyer concentration of at least 50% for groups with at least 30 observed buyers. Small groups receive a low-support flag. These are Screening rules, not a weighted score, target or prediction. The cutoffs are illustrative portfolio settings and are recorded in the report. Investigate actual prices, discounts, product mix, account economics and observation coverage before recommending a commercial action.

## Local execution

Dependencies: pandas, numpy, matplotlib and pyodbc. No new packages are required.

1. Extract the ZIP into the existing repository. Keep the existing validated reports and all prior figures; Stage 12 adds files and updates README rather than replacing earlier reports.
2. Keep the following reports in `reports/tables/`:
   - Stage 05: `05_kpi_summary.csv`, `05_kpi_validation.csv`, `05_sales_kpis_all_time.csv`, `05_sales_kpis_common_period.csv`.
   - Stage 06: `06_trend_summary.csv`, `06_trend_validation.csv`, `06_monthly_channel_activity.csv`, `06_monthly_sales.csv`, `06_comparable_channel_years.csv`, `06_comparable_currency_years.csv`.
   - Stage 10: `10_summary.csv`, `10_validation.csv`, `10_customer_rfm.csv`.
   - Stage 11: `11_summary.csv`, `11_validation.csv`, `11_buyer_lifecycle.csv`.
3. Open `scripts/12_analyze_geographic_performance.py` in PyCharm; use the same successful connection settings from Stage 11 (default Windows Authentication, DESKTOP-3BQLPR5, EnterpriseBI_Portfolio, ODBC Driver 18).
4. Run the file directly. Confirm `12_summary.csv` says PASS, zero failed checks, and `12_validation.csv` contains only PASS. The summary is reset before any extraction, and PASS is written last. Validation failure writes diagnostics; stale outputs must not be used.
5. Run `scripts/12_plot_geographic_performance.py`. The financial figures use the USD recorded key [100] by default, configurable at the top. No live SQL connection is needed for plotting.

## Output files

| Output | Contents |
|:--|:--|
| `12_market_activity.csv` | Activity, shares, buyer/product counts and split-order support across five geographic levels |
| `12_market_profitability.csv` | Recorded currency-grouped sales, costs, gross profit, margin and AOV/ASP |
| `12_geography_alignment.csv` | Territory-key and country-label agreement across the two geographic paths |
| `12_market_growth.csv` | Matched-year observed volume change, coverage status, contribution |
| `12_market_currency_growth.csv` | Matched-year count and monetary changes by recorded currency key |
| `12_territory_concentration.csv` | Top-buyer concentration, HHI and sample support |
| `12_buyer_country_profile.csv` | Country-specific observed repeat and fixed-window lifecycle summaries |
| `12_buyer_country_segments.csv` | Stage 10 RFM segment composition and profitability by home country |
| `12_market_review.csv` | Common-period territory/currency loss, margin and concentration screening |
| `12_summary.csv` | Scope and validation status |
| `12_validation.csv` | Configured reconciliation and analytical checks |

Figures: `12_territory_unit_activity.png`, `12_country_recorded_sales.png`, `12_territory_gross_margin.png`, `12_territory_unit_growth.png`, `12_geography_alignment.png`, `12_buyer_country_repeat.png`, `12_territory_concentration.png`, `12_buyer_country_segments.png`.

## Validation and testing

The analysis reconciles exact sales line, order and unit counts to Stages 05, 06, 10 and 11. Stage 05 scope totals and Stage 06 monthly currency amounts, dates and ordering-day counts are verified; Stage 10 buyer/currency monetary totals and Stage 11 buyer order counts and dates are checked individually. Geographic rollups, exact matched-month sets, coverage statuses, additive changes, segment totals, concentration denominators and output grains are then checked.

An offline synthetic fixture (38 lines, 34 distinct channel-orders, 10 buyers, 5 territory keys, 3 recorded currency keys) passed all 1,183 configured checks. It exercised split-market orders, mismatches between transaction and buyer geography, unspecified labels, absent market observations, currency coverage gaps and negative gross profit. Duplicate lines, an invalid territory join and a modified monetary baseline were correctly rejected. All eight figures rendered from the synthetic reports.

The actual Stage 05, 06, 10 and 11 prerequisite reports were successfully read and validated; monetary fields preserved four-decimal precision and all actual Stage 06 parent month sets and eligibility statuses reconciled. The SQL field names were checked against this project's Stage 04 schema and reporting view. The Windows SQL Server is not accessible here, so the actual Stage 12 result rows and configured validation count remain pending local execution. Synthetic outputs are deliberately excluded from the project package.
