# Stage 19 — Executive KPI & Business Performance Dashboard

## Objective

Provide one decision-oriented reporting layer over the preceding analyses without combining unmatched periods, currencies, or grains. The model uses the AdventureWorksDW source and selected validated historical reports; it does not replace the original SQL warehouse. It contains 21 import tables, 18 single-direction relationships, 74 DAX measures, and 8 native report pages (94 visual definitions).

## Executive findings

| KPI | Result | Interpretation |
|---|---:|---|
| Shared-period USD-key net sales | 71,321,352.48 | 29 Dec 2010–29 Nov 2013, both channels |
| Shared-period USD-key product gross profit | 6,140,541.27 | Product costs only |
| Weighted product gross margin | 8.61% | Total product gross profit / total net sales |
| USD-key orders / units | 15,382 / 173,288 | Distinct channel-order keys |
| Internet / reseller share of USD-key product gross profit | 91.46% / 8.54% | Internet has only about 19.06% of net sales |
| Full-history repeat rates | Internet 37.14%; reseller 95.28% | Different buyer types and observed periods |
| 180-day eligible second purchase | Internet 10.75%; reseller 88.06% | Eligibility changes by horizon |
| Latest financial USD operating margin | 24.32% | Five USD organizations, Block 3; down from 27.08% |
| Matched operating profit budget gap | USD −1,283,701; CAD −920,904.85 | Separate currencies, matched lines only |
| Conditional quota attainment | 35 of 106 groups met | Assumed compatible recorded currency; not certified |
| Inventory negative observations | 3,319 / 776,286 (0.4275%) | 115 product keys; not proof of stockouts |
| Inventory snapshot | 606 positive balances | 30 Jun 2014; no recorded outbound movements in preceding 90 days |
| Selected unit forecast holdout WAPE | Internet 6.32%; reseller 15.81% | Historical four-month evaluation per channel |

## How to read the comparison

The overview defaults to the full shared window. Select Jan–Oct 2012 and Jan–Oct 2013 in sequence for matching calendar coverage. In the USD reseller group, net sales rose 12.42% while product gross margin moved from 4.12% to −1.04%. In the latest comparison window an additional dollar of sales on the observed mix corresponded to a negative average product margin. Inspect product results before setting volume targets. In the USD pilot, 8 of 10 selected products reach break-even and the sum of minimum modeled gains is 466,218.63. This is a sensitivity exercise, with no observed uplift attributed to it.

Channel sales share divides channel net sales by all-channel net sales within the selected date and currency context. The DAX profit share measure returns blank when the total profit denominator is zero or negative. Signed contributions may exceed 100% when another channel loses money. The HTML overview switches to a loss warning when a channel has negative gross profit. The monthly chart can show sales, gross profit, orders or units. Customer metrics, posting blocks, quotas and inventory retain their independent observation windows.

## Management priorities

1. Prioritize reseller gross-margin remediation over volume-only growth, including SKU pricing and product cost. Stage 14 identified ten modeled test candidates per eligible currency; validate demand response before changing prices.
2. Protect online margin and investigate repeat-purchase opportunities using eligible windows, rather than a uniform churn rule.
3. Examine department and organization cost allocation. In the last two financial USD blocks, sales rose while operating profit declined; intercompany activity remains included.
4. Resolve quota currency and repeated-quota policy before using performance rankings for compensation or evaluation. Budget gaps are matched-line comparisons only.
5. Investigate concentrated negative inventory records and validate the final zero-movement observation window before interpreting turns or calculating replenishment needs.
6. Use channel-specific rolling forecasts and retain historical uncertainty; forecasts describe 2013/2014 cutoffs, not current sales.

## Pages and KPI grain

| Page | Scope | Filters / metrics |
|---|---|---|
| Executive overview | Shared sales order lines, USD default | Currency, channel, net sales, gross profit, margin, distinct orders, trend |
| Commercial | Shared sales order lines | Currency, channel, month, category; units, ASP, profit/order, discount rate, SKU detail |
| Customers | Full observed history | Channel; buyer and eligible repeat counts across currencies; RFM profiled within currency |
| Geography | Shared sales order lines | Currency, channel, country, territory; recorded sales territory, not destination |
| Finance | Organization reporting block | Currency; latest financial margins and operating expense; includes closing adjustments |
| Targets and budget | Matched financial lines and eligible employee-quarter groups | Currency; signed budget variance and conditional quota attainment, separate datasets |
| Inventory | Recorded product/date records and snapshot | Independent scope; 606 products, movements, exception counts and ratio |
| Planning | Historical channel forecast horizons, pricing pilots by recorded currency | Currency for pricing only; channel for forecasts, WAPE, modeled minimum gain |

## Data model and limitations

Sales retains order-line grain to support distinct counts after product, territory, month and channel filtering. Date, Product, Territory, Currency and Channel connect to compatible facts through one-to-many, single-direction relationships. Finance, quotas, budget, inventory and forecasts have their own reporting grains and dates. Buyers and Repeat deliberately ignore currency; Segment uses buyer/currency profiles. Currency and channel slicers are page-local, not globally synced.

Financial blocks are not calendar years. The latest USD financial block is 28 Dec 2012–28 Dec 2013; matched budget period is 29 Dec 2010–29 Nov 2011. Do not add FactFinance and sales transaction amounts. Finance includes intercompany amounts; no consolidation/elimination or currency conversion is asserted. No budget comparison is present for AUD/EUR. Missing groups should remain blank. Sales trend months January 2011–October 2013 exclude partial endpoints.

The model defaults to USD if the currency dimension is unfiltered; multiple currencies suppress currency-scoped measures. Currency key 100 is the recorded USD group, not a converted worldwide total. Gross margin uses a weighted ratio. No observed issue movement is not a demonstration of sufficient inventory coverage.

## Open the dashboard

1. Extract the full ZIP into the existing repository root, keeping relative folders. Check local README changes before replacing the old README.
2. Open powerbi/EnterpriseBI.pbip in Power BI Desktop. Keep EnterpriseBI.Report and EnterpriseBI.SemanticModel next to it. If needed, open powerbi/EnterpriseBI.Report/definition.pbir directly.
3. On first open, select Home → Refresh. The model embeds prepared CSV content in compressed M expressions; no source credentials, SQL Server connection, or machine-specific path are required.
4. Verify the default USD overview against the table above. Use currency and channel slicers and page navigation. Save from Desktop if the application opens successfully.
5. If Desktop cannot open the project, use [ExecutiveDashboard.html](../powerbi/preview/ExecutiveDashboard.html) in a browser (no server or internet required). For manual PBIX setup, load the CSVs in powerbi/data or use supplied power_query/*.m (apply column types as in these M queries), define relationships from 19_relationships.csv, and add measures from 19_measures.dax under their listed home tables. 19_visual_catalog.csv shows report structure. Import EnterpriseBI-theme.json optionally. HTML is a separate implementation, not a native report screenshot; it supports currency, channel, period and trend selections. Power BI visual interactions are independent.

## Reproduce

The generated project is ready to inspect without running Python. To rebuild in PyCharm, install requirements-stage19.txt and run scripts in order:

- scripts/19_prepare_dashboard.py — reads Stage 02 .csv.gz files or the official warehouse ZIP at dataset/AdventureWorksDW-data-warehouse-install-script.zip, then reads previous reports from reports/tables, falling back to packaged data/stage19_inputs excerpts.
- scripts/19_build_powerbi.py — reconstructs report project and semantic model, DAX, Power Query and relationships.
- scripts/19_build_preview.py — rebuilds offline HTML.
- scripts/19_export_figures.py — builds separately rendered PNG summaries from prepared tables.
- scripts/19_check_dashboard.py — audits model payloads, relationships, visual references, geometry, manifest and data checks.

The raw warehouse ZIP is not included. Prepared dashboard data and source-report excerpts are included. If regenerating against changed source versions, reconcile the results rather than assuming historical checks should match.

## Desktop acceptance and browser QA

Open [19_acceptance.dax](../powerbi/19_acceptance.dax) in DAX query view after refresh. The 15 tests compare native results with explicit reference values. Review any CHECK row and inspect model relationships, types and currency scope. The query is supplied for local execution and has not been executed here. The plain-text measure listing is a reference for individual measures.

The optional scripts/19_browser_test.py needs Playwright with Chromium installed. The CHROMIUM_PATH environment variable can point to a local browser executable. It recomputes sales aggregates independently in pandas. See [browser results](../reports/tables/19_browser_checks.csv) and [field bindings](../powerbi/19_visual_catalog.csv).

## Validation status

29 historical source-reconciliation checks passed. An additional 165 offline structural/data checks passed, including 21 embedded M payload round-trips, matching CSV manifests, referential integrity, model field references and visual bounds. 108 report/project configuration documents passed the published Microsoft JSON schemas. 85 Chromium checks passed, including page rendering at 1440 and 390 pixels, sales and profit checks for 63 selector combinations, trend switching, reset and missing-budget handling. The PNGs are independently generated from data.

**Native Power BI Desktop execution, refresh, DAX evaluation, and visual rendering were not tested on Windows.** No PBIX file is included. Model/source and report definitions are supplied in PBIP format; runtime acceptance remains a local Desktop check. A live SQL Server rerun was not performed.
