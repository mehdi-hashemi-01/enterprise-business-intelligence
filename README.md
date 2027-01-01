<div align="center">

# Enterprise Business Intelligence

**Sales, financial performance, dimensional modeling and management reporting with AdventureWorksDW**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data_Profiling-150458?logo=pandas&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL_Server-Reporting_Model-CC2927?logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-PBIP_Source_Ready-F2C811?logo=powerbi&logoColor=black)
[![Dataset](https://img.shields.io/badge/Dataset-AdventureWorksDW-087E8B)](https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure)
![Status](https://img.shields.io/badge/Analysis-Stage_20_Validated-158A87)

[Overview](#overview) · [Strategy review](#stage-20--business-insights--strategic-recommendations) · [Executive report](reports/20_executive_report.md) · [Executive dashboard](#stage-19--executive-kpi--business-performance-dashboard) · [Financial results](docs/18_finance.md) · [Inventory](#stage-17--inventory--supply-chain-performance-analysis) · [Targets and budget](docs/16_targets.md) · [Results](#results) · [Channel analysis](#stage-13--sales-channel-performance-analysis) · [Geographic analysis](#stage-12--sales-territory-and-geographic-performance-analysis) · [Business questions](#business-questions) · [Definitions and limitations](#definitions-and-limitations) · [Dataset](#dataset) · [Script guide](#script-guide) · [Run locally](#run-locally)

</div>

## Overview

**Where should the next sales dollar come from?** From January–October 2012 to the same months of 2013, recorded USD sales grew **33.97%** and product gross profit grew **60.31%**. Online sales added $1.92M in gross profit. The decline in reseller profit absorbed 48.88% of that gain. The [executive report](reports/20_executive_report.md) connects these results to a two-SKU price test, a regional growth experiment and an inventory audit. Download the [bilingual scenario report](reports/20_strategy.html) and open it locally to change the assumptions.

Sales, finance and inventory reports are only useful when their numbers refer to the same business definitions. A sales report can be correct on its own and still disagree with another report if currencies, date filters or relationships are handled differently. I wanted to explore how these problems can be addressed through a dimensional reporting model rather than building a collection of unrelated charts.

This project uses Microsoft's AdventureWorksDW sample data warehouse. It covers online and reseller sales, financial accounts and scenarios, employee sales quotas, exchange rates and product inventory. Python is used for source inspection and data preparation. The SQL Server dimensional model and first business KPI queries have been executed and validated against the local warehouse. Stage 19 provides a Power BI project and an offline dashboard. Native Desktop validation remains open.

Source inspection covered **21 tables, 282 column definitions and 976,065 source records**. Data preparation retained all rows, excluded three unused binary image columns and produced 21 compressed reporting tables with 279 analytical columns. All 21 tables passed the preparation checks, with zero reported conversion errors. Six CSV reports and six figures document the first two stages.

Of 9,694,775 inspected fields, **191,657 (1.98%)** are empty or contain only whitespace. Nearly 96% of these occur in the internet sales and customer tables. In the internet sales table, the empty fields are confined to two reference attributes; the recorded sales amounts, quantities, costs and main date and join fields are populated. Product classification and several product attributes require more careful treatment when the reporting model is built.

The preparation reduced the reported file volume from 83.762 MB to 8.675 MB. It also exposed a more important reporting issue: online sales, reseller sales, finance, quotas and inventory end on different dates, so unrestricted totals across business areas may describe different periods.

The initial Stage 03 audit passed 338 of 342 checks. The follow-up resolved the 574-field parser discrepancy and confirmed that the 200 reversed product date intervals already exist in the source. The latest result is **339 of 342 checks passed**, with one source-related FAIL and two documented REVIEW observations. All 21 expected reporting keys and 39 relationships pass. The Stage 04 load has independently reconciled all 976,065 rows, 279 columns and 191,656 empty fields.

The first SQL-based analysis reconciled all 976,065 warehouse records and passed **684 of 684 validation checks**. Across the two channels, 121,253 sales lines represent 31,455 distinct channel-orders and 274,776 units. Resellers account for 78.02% of the units despite only 12.07% of the orders. In the shared reporting window, internet gross margins exceed 40% in every recorded currency group, while reseller margins range from -6.82% to 1.24%.

The monthly and yearly analysis passed **2,853 of 2,853 validation checks**. In matched January–October periods from 2012 to 2013, internet units increased by 1,523.82%, alongside a 556.76% increase in orders and a rise from 1.00 to 2.47 units per order. The reseller channel continued to grow in volume, but recorded USD-key gross margin fell below zero in the same comparison. These changes establish the main business questions for the subsequent product and profitability analysis.

The Stage 07 growth analysis passed **465 of 465 configured checks**. In the matched 2012–2013 internet comparison, the increase in orders accounts for 63.44% of the recorded unit-volume change under midpoint allocation; increased units per order accounts for the remaining 36.56%. The short, uneven calendar history supports exploratory profiles, but not a reliable seasonal forecast. Across observed reseller currency-month groups, 46 have negative gross margins, and 40 of those are already negative before discounts.

Stage 08 reconciled **121,253 sales lines, 274,776 units and 31,455 channel-orders**, representing 350 sold product versions and 266 business SKUs. All 3,234 configured checks passed. In the matched January–October comparison, accessories and clothing contributed 87.57% of internet unit growth. The USD-key ASP decline is primarily associated with a changing SKU mix and products observed only in one period, rather than a negative within-SKU price effect. Reseller bicycle gross profit fell by 777,636.04 recorded amount units, accounting for 82.92% of the net USD-key gross profit decline.

Stage 09 uses the actual Stage 08 reports to investigate gross profitability within matched January–October 2012 and 2013 periods. All 180 configured checks passed. In the eligible USD-key reseller group, 68 of 166 observed SKU groups had negative gross profit; 36 sales class A loss-makers accounted for 86.26% of their combined losses. Removing recorded discounts from these products alone leaves the channel group with a gross loss of 83,844.94. A fixed-volume sensitivity scenario combining a 5% increase in net price and a 5% reduction in product cost produces a 5.32% gross margin, with 21 SKU groups still loss-making. These are illustrative accounting scenarios, not forecasts.

Stage 10 passed **383 of 383 validation checks**, covering 18,484 internet customers, 635 resellers and 19,521 scored buyer/currency profiles. Repeat purchase rates are 37.14% and 95.28%, respectively, across observed channel history. In the USD-key group, 857 internet At Risk buyers account for 22.33% of recorded gross profit, while the reseller High Value segment generates a gross loss of 380,879.24 despite representing 20.89% of recorded net sales. Scores are relative to channel and recorded currency; neither currency conversion nor churn prediction is applied.

Stage 11 passed **130 of 130 configured checks**, reconciling 19,119 observed channel-buyers and 31,455 orders to Stage 10. The 65 first-observed acquisition cohorts contain 632 eligible monthly retention cells. Reseller repeat purchasing is strongly concentrated around a 91–92-day interval: 88.06% of buyers with an eligible 180-day window placed a second order, compared with 10.75% of internet buyers. Internet first-observed acquisition increased from 3,225 in 2012 to 12,523 in 2013. Different purchase cadences and observation windows make a common churn threshold inappropriate.

Stage 12 shows where the channels diverged. Between January–October 2012 and the same months in 2013, the U.S. Southwest gained about **8,300 internet units** and lost about **1,000 reseller units**. France added about 5,400 reseller units. Over the shared reporting period, its five largest USD-key resellers accounted for roughly 60% of sales in that group, while the group's product gross margin was about −0.46%.

Stage 13 compared order economics and product margins across both sales channels. In the common USD group, internet sales accounted for **19.06% of net sales and 91.46% of product gross profit**. The analysis identified 77 loss-making shared SKUs in the reseller channel and traced the largest equal-volume profit difference to bikes.

Stage 14 found that 84 of 86 loss-making USD reseller SKUs would remain below cost without discounts. The [pricing review](docs/14_pricing.md) ranks ten candidates for a controlled test.

Stage 18 reconstructed financial statements from the account hierarchy and reconciled **276 of 276 organization-date earnings balances**. Across the five USD organizations, net sales increased 9.23% between the last two reporting blocks, but operating expenses grew 14.44% and operating profit fell 1.89%. Operating margin declined from 27.08% to 24.32%. On matched budget lines, operating profit was 22.99% below budget in USD and 33.93% below budget in CAD. [Financial dashboard](assets/figures/18_dashboard.png) · [Financial analysis](#stage-18--financial-performance--profitability-analysis)

Stage 17 found no recorded outbound units across 606 product keys in the final 90 days. Median unit turns were zero and days of cover could not be calculated. [Inventory findings](docs/17_inventory.md)

Stage 16 found that reseller USD sales rose 13.90% year over year across Q1–Q3 2013, even as units fell 45.38% from Q1 to Q3. The [dashboard](reports/stage16_analysis/employee/16_dashboard.html) covers 106 conditional quota comparisons and 4,846 matched finance records.

Stage 15 tested six forecasting methods. The selected models recorded one-month unit WAPE of 6.32% online and 15.81% through resellers over four test months each. See the [forecast review](docs/15_forecasting.md).

The [Stage 19 executive dashboard](#stage-19--executive-kpi--business-performance-dashboard) brings together eight views. On USD 71.32M in shared-period sales, internet orders contributed **19.06% of sales and 91.46% of product gross profit**. Reseller bikes lost USD 505,848, making them the first priority for pricing review. [Offline preview](powerbi/preview/ExecutiveDashboard.html) · [Power BI guide](docs/19_executive_dashboard.md)

## Results

| Stage 20 decision | Evidence | Review |
|:--|:--|:--|
| Where should margin recovery start? | Bikes accounted for 82.92% of the reseller gross profit decline. | [Category changes](reports/tables/20_categories.csv) |
| Could a checkout offer pay for itself? | At an assumed cost of USD 0.50 per bike order, attachment needs to rise by 2.11 percentage points. | [Offer scenarios](reports/tables/20_attachment_cases.csv) |
| What could a price trial recover? | The ten-bike scenario improves gross profit by $466,219 to $85,121 under the least favorable tested volume for each SKU. | [Price scenarios](reports/tables/20_pricing_cases.csv) |
| Where should inventory control begin? | 23 product keys account for 2,658 negative observations. | [Review list](reports/tables/20_inventory_review.csv) |

| Business question | Result | Detail |
|:--|:--|:--|
| How much source data is available? | **976,065 rows** across 21 selected tables and 282 column definitions. | [Table summary](reports/tables/01_table_summary.csv) |
| What is the scope of the dimensional warehouse? | **6 fact tables** (951,375 rows) and **15 dimension tables** (24,690 rows). | [Table summary](reports/tables/01_table_summary.csv) |
| How much sales activity is recorded? | **121,253 sales lines**: 60,398 internet and 60,855 reseller records. | [Table summary](reports/tables/01_table_summary.csv) |
| Can sales targets be analyzed? | 163 sales quota records; employee, date, quarter and target fields have no empty values. | [Column summary](reports/tables/01_column_summary.csv) |
| Is financial analysis supported? | 39,409 finance records, with account, department, organization and scenario dimensions. | [Table summary](reports/tables/01_table_summary.csv) |
| Is inventory history available? | 776,286 product-inventory records with date, units in, units out, balance and unit cost fields. | [Column summary](reports/tables/01_column_summary.csv) |
| How complete are the raw fields? | **191,657 empty fields (1.98%)**; 233 of 282 columns contain no empty fields. | [Column summary](reports/tables/01_column_summary.csv) |
| Where are empty fields concentrated? | Internet sales and customer records account for **95.83%** of all empty fields. | [Table summary](reports/tables/01_table_summary.csv) |
| Is product classification complete? | 397 of 606 product-dimension records have a populated subcategory key; **209 (34.49%)** do not. | [Column summary](reports/tables/01_column_summary.csv) |
| Do the summary reports agree? | Table-level column counts and aggregate empty-field counts reconcile with the column-level report for all 21 tables. | [Table summary](reports/tables/01_table_summary.csv) · [Column summary](reports/tables/01_column_summary.csv) |
| Were the source records retained during preparation? | **All 976,065 rows** retained; 279 analytical columns after excluding three binary images. | [Preparation summary](reports/tables/02_preparation_summary.csv) |
| Were any invalid conversions reported? | Zero; all 21 tables passed and were published according to the execution report. | [Conversion issues](reports/tables/02_conversion_issues.csv) · [Conversion profile](reports/tables/02_conversion_profile.csv) |
| How much smaller are the prepared files? | **89.64% reduction**, from 83.762 MB to 8.675 MB. | [Preparation summary](reports/tables/02_preparation_summary.csv) |
| Can both sales channels be compared over their full history? | No; their observed order-date bounds overlap from 2010-12-29 to 2013-11-29, and their last recorded dates differ. | [Date coverage](reports/tables/02_date_coverage.csv) |
| Are the reporting keys valid? | All **21 of 21** expected keys were complete and unique; no complete duplicate records. | [Key validation](reports/tables/03_key_validation.csv) · [Table quality](reports/tables/03_table_quality.csv) |
| Are the configured dimension relationships safe to join? | **39 of 39** passed; 2,830,344 populated references matched with zero orphans and zero projected left-join fan-out. | [Relationship validation](reports/tables/03_relationship_validation.csv) |
| Do the sales calculations reconcile? | All eight sales formula checks pass over 121,253 order lines across both channels. | [Business rules](reports/tables/03_business_rule_validation.csv) |
| Is the warehouse ready for all analytical uses? | The revised audit passed **339 of 342** checks. The parser discrepancy is resolved; one source chronology failure and two documented review findings remain. | [Quality summary](reports/tables/03_quality_summary.csv) |
| Did the warehouse load reconcile? | **PASS**: all 21 tables, 279 columns, 38 numeric controls, 60 constraints and five views; business-quality findings remain open. | [SQL load summary](reports/tables/04_sql_load_summary.csv) |
| Did the SQL model and KPI checks pass? | **684 of 684** configured checks passed, covering 976,065 SQL records and the deployed model. | [KPI validation](reports/tables/05_kpi_validation.csv) |
| How many distinct orders and units were recorded? | **31,455 orders and 274,776 units**; reseller orders contain about 26 times as many units. | [Order quality](reports/tables/05_sales_order_quality.csv) |
| Which channel has higher gross margins in the shared date window? | Internet: 40.13–42.18%; reseller: -6.82–1.24%, by recorded currency group. | [Common-period KPIs](reports/tables/05_sales_kpis_common_period.csv) |
| Are exchange-rate keys complete? | All **121,253** sales lines matched a positive rate pair; no conversion applied. | [Rate coverage](reports/tables/05_currency_rate_coverage.csv) |
| Are targets ready for attainment reporting? | 149 of 153 employee-quarter groups match reseller activity; 10 repeated groups remain under review. | [Quota readiness](reports/tables/05_quota_readiness.csv) |
| Is the latest inventory snapshot complete? | 606 of 606 observed product dimension members have positive recorded balances on 2014-06-30; 3,319 historical negative balances remain. | [Inventory KPIs](reports/tables/05_inventory_kpis.csv) |
| Did the monthly and annual trend queries reconcile? | **2,853 of 2,853** checks passed; all Stage 05 sales activity totals retained. | [Trend summary](reports/tables/06_trend_summary.csv) |
| What changed in the internet channel during 2013? | In matched January–October periods, units rose **1,523.82%** and orders rose 556.76%. | [Matched-year activity](reports/tables/06_comparable_channel_years.csv) |
| Did higher reseller sales improve profitability? | In the matched USD-key comparison, recorded sales rose 12.42% while gross margin fell from 4.12% to -1.04%. | [Matched currency comparisons](reports/tables/06_comparable_currency_years.csv) |
| Can the drivers of internet unit growth be separated? | The 2012–2013 matched increase of 39,467 units comprises an estimated accounting contribution of 25,037 units from order count and 14,430 from units per order. | [Growth drivers](reports/tables/07_growth_drivers.csv) |
| Can recurring seasonality be established? | Only three of 15 series meet the exploratory three-year coverage threshold; structural trend and sparse dates limit interpretation. | [Seasonality readiness](reports/tables/07_seasonality_readiness.csv) |
| Are reseller losses attributable only to discounts? | No; 40 of 46 negative recorded currency-month margins are already negative before discounts. | [Margin alerts](reports/tables/07_margin_alerts.csv) |
| What drove the 2013 internet unit increase? | Accessories and clothing explain **87.57%** of net growth in matched months. | [Category growth](reports/tables/08_category_unit_growth.csv) |
| Why did the USD-key internet ASP decline? | The within-SKU effect is positive (+82.42); mix and entry/exit contributions explain the decline. | [ASP decomposition](reports/tables/08_product_mix_summary.csv) |
| What drove reseller gross profit deterioration? | Bicycles account for **82.92%** of the net USD-key decline. | [Category comparison](reports/tables/08_category_growth.csv) |
| Did the buyer-level RFM analysis reconcile? | **383 of 383** checks passed; 19,521 scored profiles, with all 11 channel/currency groups reconciled to Stage 05. | [RFM summary](reports/tables/10_summary.csv) |
| How does repeat purchase behavior differ? | **37.14%** of internet customers and **95.28%** of resellers placed more than one observed order. | [Buyer coverage](reports/tables/10_buyer_coverage.csv) |
| Which customer segments deserve further investigation? | USD-key internet At Risk buyers contribute 22.33% of gross profit; reseller High Value buyers contribute 20.89% of net sales but lose 380,879.24 in recorded gross profit. | [Segment summary](reports/tables/10_segment_summary.csv) |
| How concentrated are recorded sales? | Approximately the top 20% of USD-key buyers account for 69.78% of internet sales and 65.38% of reseller sales. | [Buyer concentration](reports/tables/10_customer_concentration.csv) |
| Did the longitudinal buyer analysis reconcile? | **130 of 130** configured checks passed; 65 cohorts and 632 eligible retention cells. | [Retention summary](reports/tables/11_summary.csv) |
| How quickly do buyers make a second purchase? | Among observed repeaters, median elapsed time is **369 days** for internet buyers and **92 days** for resellers. | [Lifecycle summary](reports/tables/11_lifecycle_summary.csv) |
| How different are eligible 180-day repeat rates? | **10.75%** Internet versus **88.06%** Reseller; different purchase cadences and eligible populations. | [Repeat windows](reports/tables/11_repeat_windows.csv) |
| Can absence of purchase be treated as churn? | No; 1,955 of the 2,216 internet buyers first observed in 2011 eventually repeat despite no recorded activity during M1–M12. | [Cohort retention](reports/tables/11_cohort_retention.csv) · [Buyer lifecycle](reports/tables/11_buyer_lifecycle.csv) |
| Where did channel volumes move in opposite directions? | The U.S. Southwest recorded the largest internet increase and the largest reseller decline in matched January–October periods. | [Territory changes](assets/figures/12_territory_unit_growth.png) |
| Where do reseller losses coincide with high concentration? | In France the five largest buyers accounted for about 60% of USD-key sales, and the territory margin was approximately −0.46%. | [Margin](assets/figures/12_territory_gross_margin.png) · [Concentration](assets/figures/12_territory_concentration.png) |
| Which internet buyers returned most often? | Australia led over all observed history (about 72%). Canada led within eligible 180-day windows (about 36%). | [Repeat by country](assets/figures/12_buyer_country_repeat.png) |
| How much gross profit did each order earn? | In the shared USD group, internet orders earned 440.36 each and reseller orders earned 199.45. | [Order economics](reports/tables/13_order_economics.csv) |
| Where should the margin review start? | Reseller bikes generated 83.21% of USD net sales and lost 505,848.19. | [Category mix](reports/tables/13_product_mix.csv) |
| Did higher financial net sales improve operating profit? | No. USD net sales grew **9.23%**, operating expenses grew 14.44%, and operating profit fell 1.89% from block 2 to block 3. | [Statements](reports/tables/18_statements.csv) |
| Which costs drove the USD operating expense increase? | Department keys 1 and 6 explain **97.26%** of the net increase; salaries alone rose by 722,414 USD. | [Departments](reports/tables/18_departments.csv) · [Cost drivers](reports/tables/18_cost_drivers.csv) |
| Did recorded financial operating profit meet budget? | Matched USD and CAD operating profit achieved **77.01%** and **66.07%** of budget, respectively. | [Matched budget](reports/tables/18_budget.csv) |
| Did the financial statements reconcile? | **276/276** organization-date earnings balances matched to four decimal places; organization, department and budget reconciliations also passed on the supplied extract. | [Earnings check](reports/tables/18_earnings_check.csv) |
| Which category masks a channel loss? | Online bikes earned USD 5.35M in product gross profit. Reseller bikes lost USD 505,848. | [Commercial performance](#2-commercial-performance) |
| Is the highest territory margin scalable? | The 53.03% UK margin covers just three USD orders worth 206.93 in total. | [Geographic performance](#4-geographic-performance) |
| Where should the inventory review start? | 23 product keys account for 80.08% of all negative records. | [Inventory performance](#7-inventory-performance) |

### Source warehouse coverage

The inspection reads the original pipe-delimited files using the column definitions in `instawdbdw.sql`. Each parsed row is checked against the number of fields declared in the corresponding table definition. The 21 source files have a combined reported size of approximately 83.76 MB, based on the rounded file sizes in the table report.

| Table type | Tables | Rows | Column definitions |
|:--|--:|--:|--:|
| Fact | 6 | 951,375 | 80 |
| Dimension | 15 | 24,690 | 202 |
| **Total** | **21** | **976,065** | **282** |

Fact records account for 97.47% of all selected rows. The total is a measure of dataset volume; it is not a count of distinct orders, customers or business events.

### Fact table coverage

| Fact table | Rows | Columns | Reporting purpose |
|:--|--:|--:|:--|
| FactInternetSales | 60,398 | 26 | Online sales and order-line profitability |
| FactResellerSales | 60,855 | 27 | Reseller sales and employee performance |
| FactFinance | 39,409 | 8 | Financial results by account, organization and scenario |
| FactSalesQuota | 163 | 7 | Sales target attainment by employee and period |
| FactProductInventory | 776,286 | 7 | Product inventory balances and movements |
| FactCurrencyRate | 14,264 | 5 | Historical currency rates |
| **Total** | **951,375** | **80** | |

![Number of source records in each fact table](assets/figures/01_fact_table_coverage.png)

The inventory table contains 79.53% of all inspected records and 81.60% of the fact records. Its relative size reflects the volume and expected product-date grain of inventory data, not its relative financial importance.

The online and reseller sales tables are similar in row count. Internet sales account for 49.81% and reseller sales for 50.19% of the combined sales lines. Those shares describe order-line volume only; neither revenue share nor order count can be determined from the table summary.

The 163 quota records have a different grain from reseller sales. To measure sales target attainment, reseller sales must first be aggregated to the appropriate employee and quota period after the date and employee relationships have been validated. Joining targets directly to individual order lines would repeat quota values.

### Dimension table coverage

| Dimension | Rows | Columns |
|:--|--:|--:|
| DimDate | 3,652 | 19 |
| DimProduct | 606 | 36 |
| DimProductCategory | 4 | 5 |
| DimProductSubcategory | 37 | 6 |
| DimCustomer | 18,484 | 29 |
| DimGeography | 655 | 11 |
| DimReseller | 701 | 20 |
| DimEmployee | 296 | 31 |
| DimSalesTerritory | 11 | 6 |
| DimPromotion | 16 | 16 |
| DimCurrency | 105 | 3 |
| DimAccount | 99 | 10 |
| DimOrganization | 14 | 5 |
| DimDepartmentGroup | 7 | 3 |
| DimScenario | 3 | 2 |
| **Total** | **24,690** | **202** |

The 15 dimensions provide the foundation for a reporting model based on shared analytical attributes. For example, product and date dimensions can be used to filter both sales channels, while account, department and scenario dimensions describe the finance records.

There are 18,484 customer-dimension records and 701 reseller-dimension records. The counts do not establish how many made purchases or which records are active. Likewise, the 606 product records should not be interpreted as 606 unique business products without checking the product's alternate key and history. The product and employee dimensions contain effective-date fields, which make historical dimension handling an important modeling consideration.

[Complete table inventory](reports/tables/01_table_summary.csv)

### Raw-field completeness

The first stage counts empty or whitespace-only fields rather than assuming that every such field is a data-quality failure. Out of 9,694,775 inspected cells, 191,657 are empty; 9,503,118 are populated.

| Measure | Result |
|:--|--:|
| Inspected column definitions | 282 |
| Columns with no empty fields | 233 |
| Partially empty columns | 45 |
| Completely empty columns | 4 |
| Tables containing empty fields | 10 |
| Tables without empty fields | 11 |
| Overall empty-field share | 1.98% |

| Table | Empty fields | Share of fields within table |
|:--|--:|--:|
| FactInternetSales | 120,796 | 7.69% |
| DimCustomer | 62,866 | 11.73% |
| DimProduct | 5,662 | 25.95% |
| DimReseller | 1,508 | 10.76% |
| DimEmployee | 606 | 6.60% |
| DimAccount | 204 | 20.61% |
| DimPromotion | 12 | 4.69% |
| DimSalesTerritory | 1 | 1.52% |
| DimOrganization | 1 | 1.43% |
| DimDepartmentGroup | 1 | 4.76% |
| **Total** | **191,657** | **1.98% overall** |

![Concentration of empty fields across the warehouse](assets/figures/01_empty_field_concentration.png)

Internet sales and customer records contain 183,662 empty fields, or 95.83% of the observed total. The overall 1.98% rate is also influenced by the large, fully populated inventory table. A low aggregate rate can therefore conceal important gaps in a smaller dimension or a specific business field.

[Table summary](reports/tables/01_table_summary.csv) · [Full column profile](reports/tables/01_column_summary.csv)

### Sales, finance and inventory fields

The two sales tables contain the expected order, product, quantity, price, cost, order date and territory fields. Neither table has an empty value in the following shared fields:

| Field | Role |
|:--|:--|
| SalesOrderNumber, SalesOrderLineNumber | Candidate order-line identifiers |
| ProductKey, OrderDateKey, SalesTerritoryKey | Dimensional join fields |
| CurrencyKey, PromotionKey | Currency and promotion context |
| OrderQuantity | Quantity sold |
| SalesAmount, TotalProductCost | Candidate sales and gross-profit calculations |
| UnitPrice, ExtendedAmount, DiscountAmount | Unit pricing, line value and discount reconciliation |
| TaxAmt, Freight | Additional transaction components |
| OrderDate, DueDate, ShipDate | Date-based analysis |

All 120,796 empty fields in `FactInternetSales` are attributable to two columns:

| Column | Empty fields | Empty share |
|:--|--:|--:|
| CarrierTrackingNumber | 60,398 | 100.00% |
| CustomerPONumber | 60,398 | 100.00% |

These attributes are fully populated in the reseller sales table but are absent from every online sales record. The pattern is consistent with a channel-specific difference in reference information; its business meaning should be confirmed before treating it as an error. It does not, on its own, prevent sales, quantity or gross-profit reporting. Filling these values with fabricated identifiers would introduce information the source did not provide.

No empty fields were detected in `FactResellerSales`, `FactFinance`, `FactSalesQuota`, `FactProductInventory` or `FactCurrencyRate`. Their completeness is encouraging for reporting, but it does not demonstrate valid numerical ranges, unique keys, matching dimension values or accurate financial calculations.

The finance fact contains `AccountKey`, `ScenarioKey`, `OrganizationKey`, `DepartmentGroupKey`, `DateKey` and `Amount`. This structure will support a scenario-based financial model once the scenario labels, currency basis, account signs and reporting periods have been inspected. The 39,409 finance rows should not be added to sales amounts merely because both tables contain monetary measures.

[Full column profile](reports/tables/01_column_summary.csv)

### Product classification and attribute completeness

The product dimension has 606 records and 36 columns. Its 5,662 empty fields represent 25.95% of the table's cells.

| Selected field | Empty records | Share | Reporting consideration |
|:--|--:|--:|:--|
| EndDate | 406 | 67.00% | Preserve possible open-ended history; verify effective dates |
| SizeUnitMeasureCode | 353 | 58.25% | Keep unavailable measurement units distinct from valid codes |
| Weight | 324 | 53.47% | Do not substitute zero weight |
| Size | 307 | 50.66% | Retain unavailable or inapplicable values |
| StandardCost | 211 | 34.82% | Use validated sales-line cost for historical margin |
| ListPrice | 211 | 34.82% | Do not treat missing prices as zero |
| DealerPrice | 211 | 34.82% | Retain missing dealer prices |
| ProductSubcategoryKey | 209 | 34.49% | Preserve unclassified product records |
| ModelName | 209 | 34.49% | Keep products without a recorded model |

![Selected empty attributes in the product dimension](assets/figures/01_product_attribute_completeness.png)

There are 397 product-dimension records with a populated subcategory key and 209 without one. A category report built with an inner join would discard the records with blank subcategory keys. The reporting model should preserve them with a left join or a documented unknown/unclassified member. The key integrity and sales coverage of those records still need to be tested before estimating the financial impact.

The recorded standard cost, list price and dealer price are each missing in 211 product records. This does not establish that the same 211 records are missing all three attributes. Historical sales profitability should rely on the validated transaction-level `TotalProductCost` rather than joining a current or incomplete product price to historical sales.

The 406 blank end dates may describe dimension records with no closing date. They should not be replaced with an arbitrary date before inspecting the start/end intervals and product alternate keys.

[Product column profile](reports/tables/01_column_summary.csv)

### Customer, reseller and organizational attributes

The customer dimension accounts for 62,866 empty fields. Much of this is concentrated in attributes that may be optional in a business report.

| Field | Empty records | Share |
|:--|--:|--:|
| Suffix | 18,481 / 18,484 | 99.98% |
| Title | 18,383 / 18,484 | 99.45% |
| AddressLine2 | 18,172 / 18,484 | 98.31% |
| MiddleName | 7,830 / 18,484 | 42.36% |
| DimReseller.AddressLine2 | 668 / 701 | 95.29% |
| DimReseller.MinPaymentAmount | 510 / 701 | 72.75% |
| DimEmployee.EndDate | 290 / 296 | 97.97% |

All 62,866 customer empty fields are accounted for by the four listed customer attributes. They do not justify removing customer records. A reporting model does not need to carry optional names and addresses when those fields are unrelated to the business questions. Customer-level reporting should use relevant keys and analytical attributes without exporting unnecessary personal details.

Four fields are completely empty across their respective source tables: `FactInternetSales.CarrierTrackingNumber`, `FactInternetSales.CustomerPONumber`, `DimEmployee.ParentEmployeeNationalIDAlternateKey` and `DimAccount.CustomMemberOptions`. Their absence is documented as part of the source profile.

The organization and department dimensions each have one blank parent key, and the account dimension has three blank parent account keys. These may represent root members of a hierarchy rather than orphan relationships. The hierarchical keys should be checked when finance and organizational rollups are developed.

[Column summary](reports/tables/01_column_summary.csv)

### Report consistency

The exported reports were checked against one another before interpreting the results.

| Check | Result |
|:--|:--|
| Distinct table names in table report | 21 of 21 |
| Distinct table-column pairs in column report | 282 of 282 |
| Column count by table | Matches for all 21 tables |
| Empty-field count by table | Matches summed column counts for all 21 tables |
| Column-level empty-field counts | Within the range from zero to the corresponding table row count |
| Reported empty percentages | Agree with the row-count denominators to two decimal places |

These checks establish internal consistency between the two summary files. They are separate from data-quality tests on the original business keys, values and relationships. No deduplication, imputation or deletion was performed during this stage.

### Stage 02 — Data preparation and type conversion

The second stage turns the original headerless source files into named, compressed reporting tables. It checks the source definitions against stage 01, normalizes values according to their SQL types, and verifies that the prepared counts reconcile before publishing the new files.

All 21 tables passed their preparation checks. Each table's row count, source column count and empty-field counts agree with the first-stage reports. The conversion issue report contains only its header; no invalid nonblank conversions or structural errors were reported.

| Measure | Raw source | Prepared data |
|:--|--:|--:|
| Tables | 21 | 21 |
| Rows | 976,065 | 976,065 |
| Column definitions | 282 | 279 |
| Field positions | 9,694,775 | 9,693,862 |
| Empty fields | 191,657 | 191,656 |
| Populated fields | 9,503,118 | 9,502,206 |
| Binary image columns | 3 | 0 |
| Approximate file size (MB) | 83.762 | 8.675 |

The 913 removed field positions belong to three excluded image columns across 606 product, 296 employee and 11 sales-territory dimension records. Of those positions, 912 were populated and one was empty. All 976,065 records and all other source columns are retained. The change in the empty-field count is therefore explained entirely by the image-column exclusion, not by filling missing commercial values.

| Excluded column | Source records | Empty fields |
|:--|--:|--:|
| DimProduct.LargePhoto | 606 | 0 |
| DimEmployee.EmployeePhoto | 296 | 0 |
| DimSalesTerritory.SalesTerritoryImage | 11 | 1 |

The original CSV files are unchanged. The prepared copies omit the three image columns and retain other source attributes, including fields that should not be exposed in management reports. The row-level files remain local to the project.

[Preparation summary](reports/tables/02_preparation_summary.csv) · [Conversion profile](reports/tables/02_conversion_profile.csv) · [Conversion issues](reports/tables/02_conversion_issues.csv)

#### Storage reduction

![Comparison of original and prepared file sizes](assets/figures/02_storage_reduction.png)

The total reported file size fell from 83.762 MB to 8.675 MB, a reduction of **89.64%**. The resulting copies require approximately one tenth of the source file volume.

| Selected table | Raw CSV (MB) | Prepared CSV.GZ (MB) |
|:--|--:|--:|
| FactProductInventory | 30.301 | 5.047 |
| FactResellerSales | 13.953 | 1.418 |
| FactInternetSales | 11.727 | 0.622 |
| DimProduct | 9.304 | 0.080 |
| DimEmployee | 9.283 | 0.019 |
| DimCustomer | 4.462 | 0.880 |
| FactFinance | 2.266 | 0.314 |

The large reduction in the product and employee dimensions is consistent with the decision to omit binary images. Inventory remains the largest prepared table, at 5.047 MB. These figures reflect the combined effect of column selection, value normalization and gzip compression; they do not isolate the effect of compression alone. File sizes are approximate because the source reports round each file to three decimal places in MB.

#### Logical data types and conversion results

| Prepared type | Columns | Populated fields | Empty fields |
|:--|--:|--:|--:|
| String | 118 | 598,142 | 188,933 |
| Integer | 101 | 5,690,038 | 560 |
| Decimal (19,4) | 24 | 1,646,778 | 1,143 |
| Datetime | 13 | 418,433 | 406 |
| Float64 | 9 | 310,741 | 324 |
| Date | 8 | 817,800 | 290 |
| Bit (0/1) | 6 | 20,274 | 0 |
| **Total** | **279** | **9,502,206** | **191,656** |

![Logical data-type distribution after preparation](assets/figures/02_prepared_data_types.png)

The 24 money columns contain 1,646,778 populated fields. They are converted with decimal arithmetic and written with four fractional digits. No conversion errors were reported in these columns. The preparation does not establish that the recorded financial amounts reconcile with prices, quantities, discounts or costs; those are business-value checks rather than type checks.

Integer values are checked against the declared SQL integer ranges, bit values are normalized to 0 or 1, and dates are stored in a consistent ISO representation. Nonblank text is retained without interpreting identifiers as numbers. Blank and whitespace-only source fields remain missing.

CSV is a text format rather than a physically typed database. The conversion profile therefore acts as the schema manifest for the prepared files. Downstream reads and SQL loading must apply the recorded types explicitly, especially for decimal money and identifiers with leading zeros.

#### Historical coverage and comparable periods

Date conversion produced **1,236,233 populated date or timestamp fields** across 21 date columns, with 696 empty fields and no reported date-conversion errors. The empty dates consist of 406 product end dates and 290 employee end dates. Possible open-ended dimension histories remain intact.

| Table and date field | First observed date | Last observed date | Populated fields |
|:--|:--|:--|--:|
| DimDate.FullDateAlternateKey | 2005-01-01 | 2014-12-31 | 3,652 |
| FactInternetSales.OrderDate | 2010-12-29 | 2014-01-28 | 60,398 |
| FactResellerSales.OrderDate | 2010-12-29 | 2013-11-29 | 60,855 |
| FactFinance.Date | 2010-12-29 | 2013-12-28 | 39,409 |
| FactSalesQuota.Date | 2010-12-29 | 2013-09-29 | 163 |
| FactProductInventory.MovementDate | 2010-12-28 | 2014-06-30 | 776,286 |
| FactCurrencyRate.Date | 2010-12-29 | 2014-02-28 | 14,264 |

![Historical date coverage of the six fact tables](assets/figures/02_fact_date_coverage.png)

The calendar dimension extends from 2005 through 2014, but the fact tables begin in late December 2010 and finish at different dates. A calendar date in DimDate does not imply the existence of a transaction or inventory record on that date.

The two order-date ranges overlap from **2010-12-29 to 2013-11-29**. Internet sales continue until January 2014, whereas reseller sales end in November 2013. Comparing unrestricted channel totals would therefore compare different observation windows. Calendar years 2011 and 2012 are reasonable candidates for like-for-like annual comparisons, subject to checking monthly coverage and date-key integrity. Neither the completeness of those years nor the absence of gaps can be established from minimum and maximum dates alone.

The common intersection of all six fact-table date bounds is **2010-12-29 to 2013-09-29**. This is a useful diagnostic boundary, not a universal reporting filter: sales quotas are period-based, finance has its own reporting periods, and inventory contains dated balances and movements. Actual-to-target comparisons will require confirming the employee and quarter keys and checking which periods are available on both sides.

Shipping and due-date ranges also differ from the order-date ranges:

| Sales channel | First due date | Last due date | First ship date | Last ship date |
|:--|:--|:--|:--|:--|
| Internet | 2011-01-10 | 2014-02-09 | 2011-01-05 | 2014-02-04 |
| Reseller | 2011-01-10 | 2013-12-11 | 2011-01-05 | 2013-12-06 |

These aggregate ranges do not establish that individual records follow a valid order–ship–due date sequence. Date-based KPIs should use the appropriate date role and validate row-level relationships.

[Date coverage for all 21 date fields](reports/tables/02_date_coverage.csv)

#### Preparation quality and reporting readiness

| Validation | Result |
|:--|:--|
| Table preparation status | 21 of 21 PASS |
| Source and prepared row counts | Equal for all 21 tables |
| Original field profiles | Match stage 01 for all 282 source columns |
| Retained field completeness | All 279 columns reconcile |
| Date coverage counts | Agree with the conversion profile for all 21 date fields |
| Invalid conversions | 0 |
| Recorded conversion or structure issues | 0 |
| Prepared-file publishing status | 21 of 21 published |

The four stage 02 reports were cross-checked against the two stage 01 reports. Every source table and column matched its previous profile, and the reported prepared field counts reconcile exactly after excluding the three images. The prepared-file publication status is taken from the execution report; the aggregate reports do not independently verify every byte of the generated files.

Preparation success was not evidence of business-data integrity. Stage 03 independently re-read the prepared files to check reporting keys, relationships and business rules; its revised results and follow-up diagnostics follow.


### Stage 03 — Data quality and referential integrity

The quality audit independently checked all 21 prepared tables, including 976,065 rows and 279 retained columns. The initial run reported 338 PASS, 2 FAIL and 2 REVIEW. After correcting the text-reading issue and running the source diagnostics, the revised audit reports **339 PASS, 1 FAIL and 2 REVIEW (99.12% of checks passed)**. No records were changed or removed. The single remaining failure concerns source product date intervals; its provenance is confirmed.

| Validation area | Checks | Passed | Failed | Review |
|:--|--:|--:|--:|--:|
| Table profile reconciliation | 21 | 21 | 0 | 0 |
| Full-record duplicates | 21 | 21 | 0 | 0 |
| Expected reporting keys | 21 | 21 | 0 | 0 |
| Additional business grains | 2 | 1 | 0 | 1 |
| Dimension and fact relationships | 39 | 39 | 0 | 0 |
| Logical types and business rules | 238 | 236 | 1 | 1 |
| **Total** | **342** | **339** | **1** | **2** |

![Validation outcomes by category](assets/figures/03_validation_overview.png)

All result totals were independently reconciled against the five Stage 03 CSV reports and the Stage 02 baseline. The percentage describes checks, not the percentage of clean records. The revised overall audit remains FAIL under the strict configured rule; no checks were fully skipped, although individual rules may exclude rows without the relevant operands.

#### Key uniqueness and join safety

All 21 expected reporting keys are populated and unique. Both sales tables contain one record per order-number and line-number combination within their respective channels. Inventory is unique by product and date, exchange rates by currency and date, and finance records by FinanceKey. No complete duplicate records were found.

| Area | Relationships | Populated references matched |
|:--|--:|--:|
| Dimension relationships | 11 | 20,994 |
| Internet sales | 8 | 483,184 |
| Reseller sales | 9 | 547,695 |
| Finance | 5 | 197,045 |
| Sales quota | 2 | 326 |
| Inventory | 2 | 1,552,572 |
| Currency rates | 2 | 28,528 |
| **Total** | **39** | **2,830,344** |

![Relationship coverage and matched references](assets/figures/03_referential_integrity.png)

Every populated child key matched its configured parent, and every parent key was complete and unique. None of the 39 individual left joins was projected to increase the child record count. The 215 empty relationship occurrences consist of 209 unclassified product records and six permitted root references across the employee, account, organization and department hierarchies. All four hierarchies passed the cycle checks. The matching totals count references, not distinct records.

This is strong evidence for the proposed dimensional model, not a guarantee that every possible query is safe. A direct fact-to-fact join or a join on repeated alternate identifiers can still duplicate totals. Each fact should retain its own grain, with shared dimensions used for filtering and aggregation.

#### Monetary and date consistency

All eight sales arithmetic checks passed: extended amount, net sales amount, total product cost and discount amount were validated separately in the internet and reseller facts. Each formula was evaluated across all 121,253 sales lines (485,012 row-formula evaluations in total). The first three use four-decimal monetary tolerance; the discount percentage calculation allows a cent-level residual.

The 161 logical-type checks reported zero invalid populated values across 8,904,064 numeric, bit and temporal field evaluations. All 11 date-key checks also passed, covering 1,197,533 date-field/key pairs. These results validate internal arithmetic and date-key representations, but do not determine the exchange-rate convention or which sales and finance totals are comparable.

#### Findings and resolution

![Four focused quality findings](assets/figures/03_quality_findings.png)

| Finding | Initial audit | Latest evidence | Reporting decision |
|:--|:--|:--|:--|
| Product field completeness | FAIL: 574 extra blanks | PASS: both affected columns reconcile to the raw source and Stage 02 | Use the text-preserving Python parser; do not strip source characters. |
| Product effective-date chronology | FAIL: 200 reversed intervals | FAIL: all 200 match the original CSV | Retain and flag the intervals; do not use them in historical validity joins. |
| Quota grain | REVIEW: 20 records in 10 repeated groups | REVIEW: two dated targets per employee in 2011 Q3 | Do not sum target versions or calculate attainment without a documented policy. |
| Inventory balance | REVIEW: 3,319 negative records | REVIEW: 115 ProductKey values affected | Preserve balances; investigate movement and snapshot conventions in the inventory analysis. |

**Product text.** The actual parser comparison confirms the original cause of the completeness discrepancy. The C parser reads 287 extra blanks in SpanishProductName and 287 in FrenchProductName. All 574 differing fields contain an embedded NUL character. The Python parser reports no empty-count difference for any retained product column, and all 21 table profiles now reconcile. DimProduct has 5,662 empty fields, not the earlier erroneous count of 6,236. Warehouse-wide blanks reconcile to 191,656.

**Effective-date intervals.** The diagnostic matches all 200 reversed intervals to their original source records. They represent 33.00% of the 606 product dimension rows and all 200 evaluated closed intervals; the remaining 406 rows have no end date. The start dates run from 2011-07-01 to 2012-07-01, while the corresponding end dates are in 2007–2008. The issue therefore predates the preparation process. Do not silently swap or impute dates. Historical sales can still join to the validated ProductKey, but as-of joins and historical dimension validity checks must exclude or explicitly flag invalid intervals.

**Quota grain.** The repeated groups are not duplicate full records. Each of the 10 employees has two unique quota IDs, recorded on 2011-07-01 and 2011-09-29. Seven later targets are higher, two lower, and one unchanged. This is consistent with possible target revisions, not proof of their intended meaning. The employee-quarter target policy remains open for the quota analysis.

**Inventory balance.** There are 3,319 negative balance records (0.4275%) across 115 of the 606 observed ProductKey values. The minimum recorded balance is -494 and negative records occur between 2010-12-29 and 2014-01-28. Five ProductKey values account for 43.87% of the negative records. This is a concentrated historical exception, not evidence that every affected record is incorrect or that a stockout occurred.

[Product profile diagnostics](reports/tables/03_product_profile_diagnostics.csv) · [Product date diagnostics](reports/tables/03_product_date_diagnostics.csv) · [Quota grain diagnostics](reports/tables/03_quota_grain_diagnostics.csv) · [Inventory balance diagnostics](reports/tables/03_inventory_balance_diagnostics.csv)

#### Reporting readiness

The Stage 03 investigation is complete: the parser-induced issue is resolved and the remaining FAIL and two REVIEW findings are traced and documented. The strict audit still returns FAIL (339 passed, one failed, two to review); it has not been reclassified merely to obtain a pass. All reporting keys and in-scope relationships pass. The Stage 04 transfer checks show that the loaded model meets the defined reconciliation controls. Analyses using the validated grains can proceed under the documented restrictions, while the remaining source limitations are carried to product-history, quota and inventory reporting.

The latest charts were regenerated from the latest Stage 03 CSVs; the initial 338/342 result is retained in the before/after narrative rather than being presented as the current audit.


### Stage 04 — Dimensional Modeling & SQL Server

The SQL Server design and loading scripts were executed on the local warehouse. The warehouse model keeps the 15 dimensions and six facts at their validated reporting grains. The committed deployment reports 279 typed columns, 21 primary keys, 39 enabled and trusted foreign keys, six supporting indexes and five reporting views in the dedicated project database.

![Enterprise BI dimensional bus matrix](assets/figures/04_dimensional_bus_matrix.png)

The matrix shows 28 direct fact-to-dimension relationships. Product categories and subcategories, geography and the hierarchical dimension links account for the remaining 11 constraints. DateKey plays separate order, due and ship date roles in the sales tables.

The loader streams the prepared gzip CSV files into SQL Server in batches, reconciles each actual table with the Stage 02 profile, validates SQL NULL counts, Unicode byte lengths, date bounds and technical numeric control totals, and checks that every foreign key is enabled and trusted. It preserves the binary-excluded 279-column scope and never modifies the prepared inputs.

| Reporting view | Grain | Design purpose |
|:--|:--|:--|
| `bi.vDimProduct` | ProductKey | Flattened classification; unclassified products and invalid effective intervals remain visible |
| `bi.vFactSales` | Channel + order number + order-line number | Separate channel order lines combined using UNION ALL, with recorded currency context and gross profit |
| `bi.vSalesQuota` | SalesQuotaKey | Recorded targets and repeated employee-quarter grain flag |
| `bi.vInventory` | ProductKey + DateKey | Movements, balance and negative balance flag |
| `bi.vFinance` | FinanceKey | Signed finance amounts with organization-currency context |

#### Executed load reconciliation

| Load control | Result |
|:--|:--|
| Tables reconciled | 21 / 21 |
| Rows: Stage 02, prepared, SQL | 976,065 each |
| Columns reconciled | 279 / 279 |
| Blank fields / SQL NULLs | 191,656 each |
| Product text fields verified | 13,938 |
| Technical numeric controls | 38 / 38 |
| Primary keys / trusted foreign keys | 21 / 39 |
| Supporting indexes reported | 6 |
| Reporting views | 5 / 5 |
| Technical load status | PASS |
| Business quality status | OPEN_FINDINGS |

The six supplied Stage 04 reports were independently cross-checked. All 403 detail rows in the table, column, constraint, numeric-control and view reports passed. The two product name columns have zero SQL NULLs and their prepared and SQL UTF-16 byte totals agree. All five view row counts reconcile, including the 200 flagged reversed intervals, 20 quota records in repeated grains and 3,319 negative inventory records. The load pass confirms faithful transfer rather than correction of those source observations.

[Load summary](reports/tables/04_sql_load_summary.csv) · [Model guide](docs/04_dimensional_model.md)

### Stage 05 — SQL Analytics & Business KPI Development

The first SQL analysis is complete. The queries ran against the dedicated `EnterpriseBI_Portfolio` database and checked the results against the base fact tables. All **684 configured validations passed**, covering the deployed model, row counts, order grain, sales calculations, currency-rate matches and reporting readiness.

#### Sales activity and order size

![Recorded sales activity by channel](assets/figures/05_sales_activity.png)

The two channels generate almost the same number of sales lines, but they serve very different order patterns.

| Metric (full observed history) | Internet | Reseller | Total |
|:--|--:|--:|--:|
| Sales lines | 60,398 | 60,855 | 121,253 |
| Distinct channel-orders | 27,659 | 3,796 | 31,455 |
| Units sold | 60,398 | 214,378 | 274,776 |
| Lines per order | 2.18 | 16.03 | 3.85 |
| Units per order | 2.18 | 56.47 | 8.74 |
| Share of orders | 87.93% | 12.07% | 100% |
| Share of units | 21.98% | 78.02% | 100% |

Internet sales account for most orders, whereas resellers account for most units. A reseller order contains approximately 26 times as many units as an internet order. Counting sales lines alone would conceal that difference. These full-history totals describe the recorded dataset, not an equal-length comparison.

All orders have a single recorded currency key and a single order date. None is split across dates or currencies, and no incomplete order groups were detected in either reporting scope. Average order value is therefore available for all 11 channel-currency groups in both exports.

[Order quality report](reports/tables/05_sales_order_quality.csv) · [All-time KPIs](reports/tables/05_sales_kpis_all_time.csv)

#### Comparable sales periods

![Comparable sales date bounds](assets/figures/05_common_period_coverage.png)

The shared observed date bounds are **2010-12-29 to 2013-11-29**, covering 113,623 sales lines (93.71% of the full history). All reseller records are included; 7,630 later internet lines fall outside the shared window.

| Metric (common period) | Internet | Reseller | Total |
|:--|--:|--:|--:|
| Sales lines | 52,768 | 60,855 | 113,623 |
| Distinct channel-orders | 24,536 | 3,796 | 28,332 |
| Units sold | 52,768 | 214,378 | 267,146 |
| Units per order | 2.15 | 56.47 | 9.43 |
| Share of units | 19.75% | 80.25% | 100% |

The difference in order size persists within the shared window. Another important distinction is date granularity: the internet fact has 1,124 observed order dates across 1,127 calendar days, whereas reseller orders are concentrated on 40 dates across 1,067 days. This may reflect periodic order recording or aggregation, but its cause has not been established. A daily comparison would risk mistaking recording frequency for business activity. Monthly aggregation and matched-month coverage checks are better starting points; even these require validation before calculating growth.

[Common-period KPIs](reports/tables/05_sales_kpis_common_period.csv)

#### Gross margin and profitability

![Gross margin by recorded currency group](assets/figures/05_sales_margin_common_period.png)

| Recorded currency key label | Internet margin | Reseller margin |
|:--|--:|--:|
| AUD | 40.70% | -6.82% |
| CAD | 42.18% | 1.24% |
| DEM | 40.19% | — |
| EUR | — | -5.24% |
| FRF | 40.13% | — |
| GBP | 40.89% | 0.15% |
| USD | 41.31% | 0.91% |

All six internet groups have gross margins above 40%, while none of the five reseller groups exceeds 1.24%. In the AUD and EUR reseller groups, recorded product costs exceed net sales. The small DEM and FRF internet groups have only 76 and 59 sales lines respectively, so their margins should not be given the same commercial weight as larger groups. A dash indicates no observed group, not a zero margin.

The USD-labeled group illustrates the trade-off particularly clearly. The reseller group records 57.72 million in net sales and approximately 0.52 million in gross profit, compared with 13.60 million and 5.62 million for internet sales. Its average order value (21,965.29) is about 20.60 times the internet figure (1,066.06), yet its margin is only 0.91% versus 41.31%. These are recorded amounts within the same currency-key group; the underlying monetary denomination has not been confirmed.

Discounts are zero in all internet groups. Reseller discount rates range from 0.59% to 1.76%. However, discounts alone do not account for the losses. Comparing recorded extended amount with product cost before discount, the AUD and EUR reseller groups already have margins of -4.94% and -3.70%, respectively. Discounts deepen those losses. Product mix, pricing and transaction-level cost should therefore be examined together rather than treating discounts as the sole cause. This is gross product profit, not operating or net income.

No monetary values are summed across currency keys, and no exchange-rate conversion has been applied.

[Common-period profitability and pricing](reports/tables/05_sales_kpis_common_period.csv)

#### Exchange-rate coverage

![Exchange-rate key coverage](assets/figures/05_currency_rate_coverage.png)

All **121,253 sales lines** match a rate record on the recorded currency key and order-date key. There are no unmatched lines, and both recorded rate fields are positive for every matched line. Coverage is 100% in all 11 groups. The presence of 135 internet lines associated with legacy DEM and FRF currency labels also warrants checking the source currency conventions before any conversion is applied.

Complete rate-key coverage is not proof of a correct exchange-rate conversion. The direction of each rate, monetary basis of sales and costs, and handling of historical currency labels still need to be established.

[Exchange-rate coverage](reports/tables/05_currency_rate_coverage.csv)

#### Sales quota readiness

There are 163 quota records covering 153 employee-quarter groups. Reseller sales activity matches 149 groups (97.39%), while four have no observed sales. Of 143 groups containing a single quota record, 139 have matched reseller activity.

All 10 repeated groups occur in 2011 Q3, accounting for 20 quota records. No quota records are present for 2011 Q2 in the exported coverage. These patterns must be checked before interpreting the targets: the repeated rows are not automatically additive, and a missing quota is not a zero target. The analysis deliberately does not publish attainment percentages until the period definitions, repeated target semantics and compatible monetary basis are confirmed.

[Quota readiness](reports/tables/05_quota_readiness.csv)

#### Financial reporting readiness

| Recorded scenario | Records | Organization currency groups | Observed date bounds |
|:--|--:|:--|:--|
| Actual | 34,563 | AUD, CAD, EUR, USD | 2010-12-29 to 2013-12-28 (overall) |
| Budget | 4,846 | CAD, USD | 2010-12-29 to 2011-11-29 |

All 39,409 finance records reconcile. Actuals account for 87.70% of the records. The budget covers only two organization currency groups and ends more than two years before the last actual entry. A full-history actual-versus-budget comparison would be misleading. A future variance report must align the available account, organization, department and period combinations and establish the account sign and currency policies. The 1,039 negative and 18 zero finance records are retained; their signs are not interpreted as errors or losses without account context.

[Finance readiness](reports/tables/05_finance_readiness.csv)

#### Inventory snapshot and historical exceptions

The latest observed inventory date is 2014-06-30. All 606 observed product dimension members have a balance on that date, giving 100% snapshot coverage. Each of the 606 recorded balances is positive; none is zero or negative.

Across the full history, 3,319 of 776,286 inventory records have negative balances (0.4275%). The positive latest snapshot does not erase those historical exceptions, and neither a zero balance nor a negative balance alone establishes a stockout event. Inventory balances are not summed across dates, and the snapshot is separate from movement quantities and inventory valuation.

[Inventory KPIs](reports/tables/05_inventory_kpis.csv)

#### SQL validation and remaining decisions

| Validation area | Passed checks |
|:--|--:|
| SQL model metadata | 8 |
| Source table counts | 21 |
| Channel-order statistics | 15 |
| Full-history sales | 256 |
| Common-period sales | 268 |
| Exchange-rate coverage | 57 |
| Quota readiness | 46 |
| Finance readiness | 7 |
| Inventory readiness | 6 |
| **Total** | **684 / 684** |

The SQL results reconcile with the source-backed warehouse counts and the sales fact control totals. A further review of the exported CSVs recomputed ratios, gross-profit identities, discount residuals, row totals, coverage partitions and summary checks: all 186 additional consistency checks passed. This review verifies agreement among exports, not a second direct audit of the SQL database. The largest observed absolute discount reconciliation residual within a group is 0.0234, below its configured 8.3766 tolerance.

The earlier product history findings, monetary basis, quota policy and historical inventory exceptions remain business-quality considerations. Stage 05 establishes a reproducible measurement layer rather than resolving all those decisions. The strongest business finding is the difference between high-volume, thin-margin reseller orders and smaller, higher-margin internet orders. Product/category mix, net sales and costs within matched reporting periods are the next priorities.

[Stage 05 summary](reports/tables/05_kpi_summary.csv) · [Complete validation](reports/tables/05_kpi_validation.csv) · [KPI guide](docs/05_business_kpis.md)

### Stage 06 — Monthly & Yearly Sales Trends

The SQL-based trend analysis was executed against the same warehouse used in Stage 05. It separately aggregates calendar months and years by sales channel and recorded currency key, then reconciles the results against the previously validated KPIs. All **2,853 technical checks passed**, with no changes to the warehouse or prepared source data.

| Scope and validation | Result |
|:--|--:|
| Sales lines | 121,253 |
| Distinct channel-orders | 31,455 |
| Units sold | 274,776 |
| Calendar months in the reporting grid | 38 |
| Calendar years in the reporting grid | 5 |
| Observed channel-month rows | 71 / 76 |
| Observed channel-currency-month rows | 284 / 418 |
| Observed channel-currency-year rows | 36 / 55 |
| Available matched channel-year comparisons | 4 / 4 |
| Available matched channel-currency-year comparisons | 13 / 22 |
| Technical validations passed | 2,853 / 2,853 |

A separate review of the exported reports reproduced the monthly-to-yearly aggregates, reconciled all additive group metrics to Stage 05 all-time controls, and reproduced the available matched-period comparisons using exact decimal arithmetic. This checks consistency between the exports rather than independently re-querying SQL Server.

#### Observed calendar coverage

The grid spans December 2010–January 2014; the channels overlap from December 29, 2010 to November 29, 2013. There are 34 whole calendar months within those shared date bounds (January 2011–October 2013). Internet sales appear in all 38 months, covering 1,124 observed order dates. Reseller sales appear in 33 months, covering only 40 observed order dates. February, April and June 2011 have no observed reseller orders; December 2013 and January 2014 are outside the reseller date bounds. These periods remain blank rather than being interpreted as zero sales.

![Observed monthly sales coverage](assets/figures/06_monthly_coverage.png)

The reseller records are concentrated on relatively few dates. An observed month or a month that lies inside a channel's date bounds is not evidence that every sales transaction was captured during that period. Partial boundary periods are flagged in the exports and charts.

#### Annual sales activity

| Calendar year | Internet orders | Internet units | Reseller orders | Reseller units | Reseller observed months |
|:--|--:|--:|--:|--:|--:|
| 2010 (partial) | 14 | 14 | 38 | 820 | 1 |
| 2011 | 2,216 | 2,216 | 773 | 28,572 | 9 |
| 2012 | 3,269 | 3,397 | 1,277 | 81,328 | 12 |
| 2013 | 21,289 | 52,801 | 1,708 | 103,658 | 11 |
| 2014 (partial) | 871 | 1,970 | — | — | 0 |

![Annual sales volume by channel](assets/figures/06_yearly_channel_activity.png)

Internet sales changed substantially in 2013, which accounts for **87.42%** of the channel's entire recorded unit volume. The monthly series places the beginning of the change in December 2012, when internet units first exceed orders in that year's calendar series. Orders and units increase further in January and February 2013. December 2013 records the largest internet monthly volume (5,520 units across 2,192 orders), while January 2013 has the highest reseller monthly volume (15,139 units across 185 orders, all recorded on one date). January 2014 is a partial boundary and should not be used to claim an ensuing collapse.

![Monthly sales activity](assets/figures/06_monthly_channel_activity.png)

#### Matched calendar-month comparisons

Instead of comparing unrestricted annual totals, each adjacent-year pair uses the same calendar-month numbers in both years with observations in both channels and within their shared date bounds. The 2011–2012 comparison includes January, March, May and July–December (nine months). The 2012–2013 comparison includes January–October (ten months).

| Year pair | Channel | Base units | Comparison units | Unit change | Order change | Units/order, base → comparison |
|:--|:--|--:|--:|--:|--:|:--|
| 2011 → 2012 | Internet | 1,685 | 2,600 | +54.30% | +46.71% | 1.00 → 1.05 |
| 2011 → 2012 | Reseller | 28,572 | 61,097 | +113.84% | +25.23% | 36.96 → 63.12 |
| 2012 → 2013 | Internet | 2,590 | 42,057 | +1,523.82% | +556.76% | 1.00 → 2.47 |
| 2012 → 2013 | Reseller | 65,334 | 93,394 | +42.95% | +41.35% | 60.44 → 61.12 |

![Matched year-to-year unit change](assets/figures/06_matched_year_unit_change.png)

Internet order counts rise from 2,590 to 17,010 in the January–October comparison, while units per order rise by 147.25%. Both more orders and more units per order contribute to the 16.24-fold change in recorded unit volume. Reseller growth in this pair is mainly associated with order counts rather than basket size, which increases by only 1.13%. These are matched observed activity changes; the different month sets and sparse reseller dates preclude a claim about complete annual demand growth.

#### Recorded sales value and gross profitability

Monetary comparisons remain within recorded currency keys. Nine of the 22 potential year-pair and channel-currency comparisons lack observations in at least one of the selected periods, so their monetary change fields remain unavailable.

The January–October 2012–2013 comparison illustrates an important difference between volume and value in the USD-key group. Amounts below are recorded figures, not converted consolidated currency totals.

| USD-key measure | Internet 2012 | Internet 2013 | Reseller 2012 | Reseller 2013 |
|:--|--:|--:|--:|--:|
| Units | 1,241 | 22,729 | 47,653 | 58,793 |
| Net sales | 2,174,150.06 | 6,735,911.23 | 17,735,804.74 | 19,938,305.94 |
| Gross profit | 895,433.15 | 2,814,002.39 | 730,674.84 | -207,173.80 |
| Gross margin | 41.19% | 41.78% | 4.12% | -1.04% |
| Average selling price | 1,751.93 | 296.36 | 372.19 | 339.13 |
| Average order value | 1,751.93 | 744.46 | 22,393.69 | 20,812.43 |

Internet recorded net sales grow by 209.82%, much less than the growth in units within this currency group. Recorded average selling price falls by 83.08%, even though gross margin remains above 41%. That is consistent with a shift toward lower-value items or a change in selling prices; the aggregate data cannot distinguish the two explanations. The internet discount measure is zero in both USD-key periods, so recorded discounts do not explain this difference.

In contrast, reseller recorded net sales rise by 12.42% while gross margin decreases by 5.16 percentage points. The group moves from a recorded gross profit of 730,674.84 to a loss of 207,173.80. Comparable CAD and GBP reseller groups also move into negative gross margins (4.20% to -0.64% and 5.89% to -2.53%, respectively). Increasing volume alone is therefore not a sufficient measure of success.

![Recorded USD-key sales and margin trends](assets/figures/06_monthly_recorded_currency.png)

#### A concentrated reseller loss

The deepest monthly USD-key reseller margin is **-57.76% in November 2011**. The report contains 657 sales lines, 57 orders and 1,784 units, all dated November 29.

| Recorded measure | November 2011 |
|:--|--:|
| Extended amount | 930,507.67 |
| Discount amount | 106,685.44 |
| Net sales | 823,822.24 |
| Product cost | 1,299,636.46 |
| Gross profit | -475,814.21 |
| Discount rate | 11.47% |
| Gross margin | -57.76% |

Even before recorded discounts, product costs exceed extended amounts by 369,128.78. Discounts deepen the loss, but do not explain the entire negative margin. Transaction-level product costs, prices, quantities and product concentration need further investigation. Eight of the 33 observed USD-key reseller months have negative gross margins; six occur in 2013.

The next analytical priorities are to distinguish changes in product mix from changes in selling prices, identify the products and customers behind the rapid internet growth, and establish whether the reseller losses are concentrated in a small set of transactions or reflect broader margin pressure. Strong growth and sparse ordering dates should also be distinguished from repeatable seasonality before drawing operational conclusions.

[Stage 06 summary](reports/tables/06_trend_summary.csv) · [Complete validation](reports/tables/06_trend_validation.csv) · [Trend guide](docs/06_sales_trends.md)

### Stage 07 — Growth & Seasonality Analysis

This stage uses the validated Stage 06 monthly exports to examine changes in recorded activity, not just the level of sales. It calculates exact calendar-lag growth rates, trailing means, matched-period growth contributions, descriptive month-of-year profiles and gross margin alerts. The 121,253 lines, 31,455 orders and 274,776 units reconcile with the preceding stage. **All 465 configured validation checks passed.** A separate recalculation of the output growth rates, rolling unit means, normalized year profiles and available driver identities passed 10,297 assertions.

| Measure | Result |
|:--|--:|
| Channel-month rows | 76 |
| Recorded-currency-month rows | 418 |
| Available channel MoM comparisons | 62 |
| Available channel YoY comparisons | 43 |
| Available currency-group MoM comparisons | 243 |
| Available currency-group YoY comparisons | 148 |
| Available matched-period driver comparisons | 17 / 26 |
| Exploratory month-of-year series | 3 / 15 |
| Level-change candidate windows | 6 |
| Gross margin alert rows | 49 |
| Negative gross margin rows | 46 |
| Configured checks passed | 465 / 465 |

#### Calendar-aware growth and rolling trends

A monthly growth rate is available only when both the current month and the exact preceding calendar month (MoM) or same month one year earlier (YoY) are observed and within their own channel and group date bounds. Percentage growth also requires a positive base. The trailing 3-, 6- and 12-month means require consecutive eligible months; empty months or partial boundary months are not substituted with zero.

![Monthly unit growth](assets/figures/07_monthly_unit_growth.png)

Internet units rise from 324 in November 2012 to 483 in December, 1,662 in January 2013, and 3,453 in February 2013. The January and February MoM increases are 244.10% and 107.76%, respectively. The three-month moving mean rises from 373.33 units in December to 1,866.00 in February and 3,067.33 in March. The pattern indicates a sustained upward change in recorded activity rather than only a single unusually high month.

![Rolling trends and level changes](assets/figures/07_rolling_unit_trends.png)

#### Sustained level-change candidates

The screening rule compares the median of the previous three months with the median of the current and next two months. Every month must be eligible. A candidate is flagged if all three following values are at least twice the preceding median (or at most half for a downward candidate).

| Channel | Metric | Candidate month | Previous 3-month median | Following 3-month median | Ratio |
|:--|:--|:--|--:|--:|--:|
| Internet | Units | Jan 2013 | 324 | 3,453 | 10.66× |
| Internet | Orders | Feb 2013 | 355 | 1,612 | 4.54× |
| Reseller | Units | Dec 2011 | 2,204 | 8,868 | 4.02× |

These are the strongest flagged upward windows for the displayed series. Six individual candidate rows were produced, five for internet activity and one for reseller units. Adjacent windows can describe the same underlying shift, not six separate events. The rule is a retrospective screen; the timing and cause of the shift require more detailed product and customer analysis.

#### Drivers of unit and sales value growth

Channel unit volume equals distinct orders multiplied by units per order. The midpoint method splits the interaction equally between the two factors, so their signed contributions reconcile to the total observed change. Results use the matched calendar-month pairs from Stage 06; the first pair uses nine months and the second uses January–October.

| Matched year pair | Channel | Unit increase | Order count effect | Units/order effect | Order contribution |
|:--|:--|--:|--:|--:|--:|
| 2011 → 2012 | Internet | 915 | 807 | 108 | 88.24% |
| 2011 → 2012 | Reseller | 32,525 | 9,758 | 22,767 | 30.00% |
| 2012 → 2013 | Internet | 39,467 | 25,037 | 14,430 | 63.44% |
| 2012 → 2013 | Reseller | 28,060 | 27,169 | 891 | 96.82% |

![Drivers of matched-period unit growth](assets/figures/07_unit_growth_drivers.png)

The 2013 internet increase is primarily associated with more orders, with a substantial additional contribution from larger baskets. By contrast, the matched reseller unit increase in 2012–2013 is overwhelmingly associated with more orders. The earlier reseller increase (2011–2012) was mostly associated with larger baskets. These allocations describe the observed arithmetic rather than proving causality.

Recorded net sales can similarly be decomposed into sold units and average selling price within a currency key. For the January–October USD-key comparison, the volume and price/mix effects move in opposite directions.

| Channel | Recorded net sales change | Unit volume effect | Average selling price effect |
|:--|--:|--:|--:|
| Internet | +4,561,761.17 | +22,006,844.38 | -17,445,083.22 |
| Reseller | +2,202,501.19 | +3,962,017.52 | -1,759,516.33 |

![USD-key recorded sales value drivers](assets/figures/07_usd_value_drivers.png)

The internet volume contribution greatly exceeds the net recorded sales increase because the average selling price effect offsets much of it. Average selling price is a mix-sensitive measure; these aggregate results do not establish that the same products became cheaper. A product-grain review will be needed to distinguish price changes from the expansion of sales into lower-value items.

#### Exploratory month-of-year profiles

A valid descriptive profile uses only calendar years with all 12 months observed and inside the channel/group bounds. Each month's value is divided by its own year's monthly mean and multiplied by 100. A median profile is reported only when at least three eligible years are available. This is a reporting threshold, not a significance test.

| Series | Eligible years | Readiness |
|:--|:--|:--|
| Internet units | 2011, 2012, 2013 | Exploratory only |
| Internet orders | 2011, 2012, 2013 | Exploratory only |
| Internet USD-key recorded net sales | 2011, 2012, 2013 | Exploratory only |
| Reseller units and orders | 2012 | Insufficient years |
| Other recorded-currency sales series | 0–2 years | Insufficient years |

![Year-normalized monthly unit profiles](assets/figures/07_seasonal_unit_profiles.png)

The internet month-of-year profiles generally show higher relative unit activity toward the end of each year. However, the 2013 level transition and within-year trend remain even after annual normalization. Only one reseller year has 12 eligible months, and its transactions are concentrated on relatively few dates. Neither series establishes reliable recurring seasonality or supports a seasonal demand forecast based on these records alone.

#### Gross margin alerts

The rule flags a negative observed gross margin or a decrease of at least five percentage points in an eligible MoM or YoY comparison. There are 49 alerted currency-month rows, all from Reseller. Of these, 46 have negative gross margins; 36 of the negative rows occur in 2013.

| Recorded currency key | Negative-margin month rows |
|:--|--:|
| AUD | 11 |
| CAD | 5 |
| EUR | 12 |
| GBP | 10 |
| USD | 8 |
| **Total** | **46** |

![Reseller monthly gross margins by recorded currency key](assets/figures/07_reseller_monthly_margin.png)

For 40 of the 46 negative-margin observations, product cost already exceeds extended amount before recorded discounts; six are nonnegative before discounts. Seven negative rows are ineligible because of group or channel boundary coverage, but their observed losses remain visible. November 2011 has particularly severe losses in the CAD-key (-72.70%) and USD-key (-57.76%) groups. These findings prioritize transaction-level product cost, selling price, discounts and concentration analysis rather than treating discounts or currency conversion as a proven sole explanation.

The combination of sustained internet activity growth, sharply lower average selling prices and persistent reseller margin pressure defines the business questions for product and category performance analysis.

[Stage 07 summary](reports/tables/07_growth_summary.csv) · [Growth validation](reports/tables/07_growth_validation.csv) · [Methodology](docs/07_growth_seasonality.md)

### Stage 08 — Product & Category Performance Analysis

The sales trends point to a change in the products being sold, but the aggregated data cannot distinguish a shift in the product mix from lower recorded prices for the same products. This stage examines the underlying sales lines and groups product versions by their recorded business SKU. It keeps category attributes at the recorded product-version level and retains unclassified products.

The comparison uses January–October 2012 and 2013, with the same eligible currency groups as Stage 06 for monetary measures. Unit counts can be compared across currency keys. The analysis separates continuing-product mix, within-SKU price, entry and exit contributions to average selling price, and identifies reseller SKUs with negative gross profit. Sales-based Pareto and ABC classes are calculated within a channel, currency group and reporting scope.

#### Warehouse execution and reconciliation

The actual execution passed **3,234 of 3,234 configured checks**, with no failures. The output contains 12 CSV reports and five figures. A separate review of the exported reports checked 784 exact grouped reconciliations against Stage 05 and Stage 06 (including sales, units, discounts and costs), plus 35 ASP bridge checks within a tolerance of 0.00001. All 819 additional comparisons passed. These checks cover exported aggregates, not an independent rerun of the source SQL.

| Measure | Result |
|:--|--:|
| Sales lines | 121,253 |
| Distinct channel-orders | 31,455 |
| Units sold | 274,776 |
| Sold ProductKeys | 350 |
| Sold business SKUs | 266 |
| Comparable monetary channel/currency groups | 7 |

#### Category contributions to unit growth

The comparison covers January–October of 2012 and 2013. Unit counts are comparable across recorded currency keys; monetary measures remain separated.

| Category | Internet 2012 | Internet 2013 | Internet change | Reseller change |
|:--|--:|--:|--:|--:|
| Accessories | 0 | 27,632 | +27,632 | +7,968 |
| Clothing | 0 | 6,929 | +6,929 | +8,971 |
| Bikes | 2,590 | 7,496 | +4,906 | +4,931 |
| Components | — | — | — | +6,190 |
| **Total** | **2,590** | **42,057** | **+39,467** | **+28,060** |

Accessories account for 70.01% of internet unit growth; clothing adds 17.56%. The zero values indicate no recorded sales in the base comparison, not zero underlying demand. Reseller growth is distributed across four categories.

![Category contribution to unit growth](assets/figures/08_category_unit_growth.png)

| SKU observation status | Internet SKUs | Base units | Comparison units | Unit change |
|:--|--:|--:|--:|--:|
| Comparison only | 86 | 0 | 38,798 | +38,798 |
| Both periods | 16 | 1,745 | 3,259 | +1,514 |
| Base only | 15 | 845 | 0 | -845 |
| Total | 117 | 2,590 | 42,057 | +39,467 |

Comparison-only SKUs contributed 98.30% of net unit growth and 92.25% of 2013 comparison-period units. This describes changes in observed assortment, not verified product launch dates. The ten largest positive SKU contributions sum to 19,638 units (49.76% of net growth), led by Water Bottle – 30 oz. (3,281), Patch Kit/8 Patches (2,474) and Mountain Tire Tube (2,381).

![Internet product growth contributions](assets/figures/08_internet_product_growth.png)

[Category growth](reports/tables/08_category_unit_growth.csv) · [SKU growth](reports/tables/08_product_unit_growth.csv)

#### Why did the average selling price fall?

For the internet USD-key group, the recorded ASP fell from 1,751.93 to 296.36. The 2013 comparison includes 14,968 accessory units at an average recorded amount of 19.40, 3,711 clothing units at 37.66 and 4,050 bicycle units at 1,556.99. Only bicycles were observed in the base period for this group.

| ASP contribution (recorded amount per unit) | Internet USD key | Reseller USD key |
|:--|--:|--:|
| Continuing SKU mix | -579.41 | -32.96 |
| Within-SKU price | +82.42 | +19.70 |
| Comparison-only SKU entry | -803.24 | -64.31 |
| Base-only SKU exit | -155.35 | +44.51 |
| **Overall ASP change** | **-1,455.58** | **-33.06** |

Rounded contributions may differ from the total by 0.01. The positive within-SKU effect offsets part of the decline; the largest negative contribution comes from comparison-only SKUs. All four comparable internet currency groups show a positive within-SKU contribution. This is a descriptive, midpoint-centered decomposition, not a causal estimate or evidence that every continuing SKU increased in price. Entry and exit are defined relative to these two observed periods.

![Average selling price change drivers](assets/figures/08_asp_change_drivers.png)

[ASP bridge](reports/tables/08_product_mix_summary.csv) · [SKU contributions](reports/tables/08_product_mix_detail.csv) · [Category monetary comparison](reports/tables/08_category_growth.csv)

#### Reseller profitability and loss concentration

In the USD-key group, bicycle gross profit fell from 257,031.15 to -520,604.90, a decline of 777,636.04 (82.92% of the net decline across categories). Accessories partly offset losses elsewhere. The bicycle category's comparison-period gross margin was -3.23%.

| Category | Gross profit change, USD key |
|:--|--:|
| Accessories | +46,700.13 |
| Bikes | -777,636.04 |
| Clothing | -59,870.16 |
| Components | -147,042.57 |
| **Net change** | **-937,848.64** |

In Jan–Oct 2013, 68 USD-key reseller SKUs had negative aggregated gross profit, with combined losses of 1,003,332.26 before offsetting positive-profit SKUs. Of these, 65 were loss-making even before recorded discounts. For the entire group of 68 loss-making SKUs, the pre-discount deficit was 880,003.41 and discounts added 123,328.86 to the loss. The ten largest loss-making SKUs account for 532,799.49 (53.10%) of those losses. Touring-1000 Yellow, 60 led with a gross loss of 104,488.78 and a margin of -20.00%. Road-250 Black, 44 lost 36,642.41 with no recorded discount. These are product gross losses, not net business losses or estimates of savings.

![Largest reseller SKU gross losses](assets/figures/08_reseller_loss_products.png)

[Reseller loss products](reports/tables/08_reseller_loss_products.csv)

#### Sales concentration and ABC classification

Within the common date bounds and USD-key group, 34 of 130 internet SKUs (26.15%) generate 80.22% of recorded net sales. For resellers, 66 of 249 SKUs (26.51%) generate 80.12%. The ABC rule includes the SKU that crosses each threshold.

| Channel | Class A SKUs | Class B SKUs | Class C SKUs | A sales share |
|:--|--:|--:|--:|--:|
| Internet | 34 | 39 | 57 | 80.22% |
| Reseller | 66 | 66 | 117 | 80.12% |

![Product sales concentration](assets/figures/08_product_pareto.png)

[SKU performance](reports/tables/08_product_performance.csv) · [Product version performance](reports/tables/08_product_version_performance.csv) · [Stage 08 summary](reports/tables/08_summary.csv) · [Validation](reports/tables/08_validation.csv) · [Methodology](docs/08_product_performance.md)

Stage 09 extends this analysis by comparing shared-SKU profitability across channels and investigating cost, discount and price contributions to changes in gross profit. It will retain the recorded monetary basis until the exchange-rate convention is established. Sales-based ABC classes should not be interpreted as profitability or inventory priorities.

### Stage 09 — Product profitability analysis

The analysis compares the seven eligible channel/currency groups from Stage 08 across the matched January–October 2012 and 2013 periods. It uses 1,131 SKU-group comparisons, 898 observed comparison-period SKU groups and 255 shared channel pairs. All 180 validation checks passed on the actual exported reports. No SQL Server connection is required. Internet DEM and FRF and reseller AUD and EUR are outside this matched-period scope; no currencies are aggregated monetarily.

#### Local execution and profitability coverage

The local Stage 09 run was checked against the previously generated results. All 12 CSV reports agree in their analytical values, including all 180 validation outcomes. Some validation labels differ only in the printed representation of NumPy integer keys. Independent checks of SKU-level gross profit, group totals, the detailed profit bridge and scenario arithmetic also reconcile within floating-point tolerance.

| Recorded currency group | Internet margin | Reseller margin | Reseller loss-making SKU groups |
|:--|--:|--:|--:|
| AUD | 40.16% | Not in scope | Not in scope |
| CAD | 43.40% | -0.64% | 61 |
| GBP | 41.08% | -2.53% | 64 |
| USD | 41.78% | -1.04% | 68 |

Across the eligible groups, 193 of 493 reseller SKU/currency combinations (39.15%) have negative gross profit, compared with none of the 405 internet combinations. Of those 193 loss-making combinations, 189 (97.93%) were already loss-making before recorded discounts. Counts across currency groups are not counts of unique products. These results concern product gross profit, not operating profit.

#### Gross profit change drivers

| USD-key effect | Internet | Reseller |
|:--|--:|--:|
| Continuing SKU volume | 737,135.98 | -67,434.13 |
| Pre-discount price | 275,602.96 | 1,035,948.62 |
| Unit cost | -192,712.18 | -1,330,108.77 |
| Discount | 0.00 | -8,654.37 |
| Entering SKUs | 1,339,295.36 | -443,636.65 |
| Exiting SKUs | -240,752.87 | -123,963.34 |
| Net gross profit change | **1,918,569.24** | **-937,848.64** |

A small recorded rounding residual is retained in the detailed bridge. The midpoint method assigns the interaction equally for continuing SKUs. In the reseller group, rising average recorded pre-discount prices partly offset rising costs, but the cost contribution and entering-SKU losses dominate. The effects are accounting allocations, not causal estimates.

![Reseller gross profit bridge](assets/figures/09_reseller_profit_bridge.png)

#### Shared SKU profitability

| Recorded currency key | Shared SKUs | Internet profit / reseller loss | Median margin gap (pp) |
|:--|--:|--:|--:|
| CAD | 83 | 44 | 41.44 |
| GBP | 86 | 48 | 42.43 |
| USD | 86 | 52 | 42.43 |

For Touring-1000 Yellow, 60 in the USD-key group, the recorded cost per unit is 1,481.94 in both channels. The internet net price is 2,384.07, versus 1,234.92 for resellers; margins are 37.84% and -20.00%, respectively. This is a matched-SKU descriptive comparison, not a controlled estimate of the channel effect.

![Cross-channel margins](assets/figures/09_cross_channel_margin.png)

#### Break-even prices and loss concentration

The 68 USD-key reseller loss-makers have combined gross losses of 1,003,332.26. The median required net-price increase to break even is 6.07%; reaching a 5% gross margin requires a median increase of 11.65%, assuming recorded unit cost is unchanged. For Touring-1000 Yellow, 60, the corresponding required increases are 20.00% and 26.32%.

![Break-even prices](assets/figures/09_break_even_prices.png)

#### Fixed-volume margin scenarios

| USD-key reseller scenario | Gross profit | Gross margin | Remaining loss SKUs |
|:--|--:|--:|--:|
| Baseline | -207,173.80 | -1.04% | 68 |
| Remove discounts | -83,844.94 | -0.42% | 65 |
| Net price +5% | 418,606.98 | 2.04% | 41 |
| Product cost -5% | 468,773.59 | 2.35% | 39 |
| Combined | 1,094,554.36 | 5.32% | 21 |

The changes apply only to loss-making SKUs. All quantities, other products and recorded currency keys remain unchanged. The results are sensitivity calculations; they do not model customer response or establish whether a cost reduction is achievable.

![Margin sensitivity](assets/figures/09_margin_scenarios.png)

The same scenarios were also evaluated separately for the CAD and GBP keys.

| Scenario | CAD reseller margin | GBP reseller margin | USD reseller margin |
|:--|--:|--:|--:|
| Baseline | -0.64% | -2.53% | -1.04% |
| Remove discounts | 0.07% | -1.56% | -0.42% |
| Net price +5% | 2.14% | 0.67% | 2.04% |
| Product cost -5% | 2.47% | 1.01% | 2.35% |
| Combined | 5.17% | 4.10% | 5.32% |

Under the combined scenario, 131 of 193 initially loss-making SKU/currency combinations reach non-negative gross profit, leaving 62 loss-making combinations (21 CAD, 20 GBP and 21 USD). Removing discounts alone leaves 189 loss-makers. The GBP group remains below a 5% aggregate margin even under the combined scenario. None of these scenarios is a demand forecast or a recommendation to implement a uniform price change.


#### Sales and profit classification

In the USD-key reseller group, 36 of the 48 comparison-period sales class A SKUs are loss-making. They account for 865,469.64 of combined gross losses (86.26%). Profit ABC uses positive gross profit only; losses are reported separately. The classes are recalculated for this period, so they differ from Stage 08 common-period classes.

![Sales and profit ABC matrix](assets/figures/09_sales_profit_abc_matrix.png)

[Group summary](reports/tables/09_group_summary.csv) · [Profit bridge](reports/tables/09_profit_decomposition_summary.csv) · [Scenarios](reports/tables/09_margin_scenarios.csv) · [Validation](reports/tables/09_validation.csv) · [Methodology](docs/09_product_profitability.md)

### Stage 10 — Customer segmentation and RFM analysis

The local execution passed all **383 configured checks**. The all-time scope retains all 121,253 sales lines, 31,455 distinct channel-orders and 274,776 units. The historical reference date is January 29, 2014, one day after the last recorded sale. Unlike Stage 09, this stage uses the full observed history of each channel, not matched January–October periods. Monetary measures remain separate by recorded currency key.

Independent checks of the exported reports reproduced all 19,521 RFM score triples and segment assignments, reconciled buyer and segment rollups to all 11 Stage 05 groups at four-decimal amount precision, and verified the channel-wide behavior, 44 top-buyer concentration rows and demographic-count coverage. These are export-level checks, not a second live SQL Server execution.

#### Buyer coverage and repeat purchase behavior

| Metric | Internet | Reseller |
|:--|--:|--:|
| Master buyers | 18,484 | 701 |
| Observed buyers | 18,484 | 635 |
| No observed orders | 0 | 66 |
| Distinct orders | 27,659 | 3,796 |
| One-order buyers | 11,619 | 30 |
| Repeat buyers | 6,865 | 605 |
| Repeat buyer rate | 37.14% | 95.28% |
| Orders per observed buyer | 1.50 | 5.98 |
| Buyers with multiple recorded currency keys | 400 | 2 |

There are 19,119 distinct channel-buyers and 19,521 buyer/currency profiles. The 402 additional profiles reflect buyers with multiple recorded keys. No missing or repeated alternate buyer-key rows were reported. Buyers without recorded orders are excluded from RFM scoring, not treated as churned customers. Internet customers are more often one-order buyers, while the reseller population has more repeat orders. These are observed purchase frequencies, not cohort retention rates, and the channel populations and historical coverage differ.

![Buyer order frequency](assets/figures/10_buyer_frequency.png)

#### RFM segment distribution

RFM uses calendar days since the last observed order, distinct order count and recorded net sales. Scores are calculated using tied midranks within a channel/currency group; lower recency days receive higher recency scores. All 11 groups meet the minimum size of 30 buyers, and all 19,521 profiles receive scores.

| USD-key segment | Internet buyers | Internet share | Reseller buyers | Reseller share |
|:--|--:|--:|--:|--:|
| Champions | 841 | 7.12% | 72 | 17.10% |
| Loyal Customers | 947 | 8.01% | 86 | 20.43% |
| Recent One-time Buyers | 3,590 | 30.38% | 0 | 0.00% |
| High Value | 1,618 | 13.69% | 61 | 14.49% |
| At Risk | 857 | 7.25% | 37 | 8.79% |
| Inactive | 2,641 | 22.35% | 82 | 19.48% |
| Regular Customers | 1,324 | 11.20% | 83 | 19.71% |
| Total | **11,818** | **100%** | **421** | **100%** |

![Buyer segments by channel](assets/figures/10_rfm_segments.png)

The USD-key internet group has only two observed frequency-score levels: score 2 for 9,173 profiles and score 5 for 2,645. This is the intended effect of tie-aware ranking, not a scoring failure. The DEM and FRF internet groups have only one distinct order frequency and last recorded orders 944 and 947 days before the reference date. Although they meet the population threshold for scoring, relative recency labels in those groups should not be read as genuinely recent activity. The shared historical reference also places the reseller last order 61 days before the reference date.

![Recency and frequency score matrix](assets/figures/10_rfm_score_matrix.png)

#### Sales concentration

| USD-key top-buyer group | Internet sales share | Reseller sales share |
|:--|--:|--:|
| Top 1% | 6.86% | 6.99% |
| Top 5% | 26.26% | 25.56% |
| Top 10% | 44.79% | 41.78% |
| Top 20% | 69.78% | 65.38% |
| Buyer share required for at least 80% of sales | 25.44% | 30.64% |

The cumulative curves reach 80% of recorded sales at 3,007 of 11,818 internet buyers and 129 of 421 resellers. Concentration is substantial in both channels, but the observed distribution does not follow a literal 80/20 split. Top-buyer percentages use a ceiling count, so actual buyer shares are slightly above nominal thresholds; the 80% threshold is derived from the sorted buyer-level report.

![Buyer sales concentration](assets/figures/10_customer_concentration.png)

#### Buyer profitability

| USD-key segment | Internet gross profit | Reseller gross profit |
|:--|--:|--:|
| Champions | 1,502,369.26 | 618,603.85 |
| Loyal Customers | 1,039,214.63 | 288,625.42 |
| Recent One-time Buyers | 781,212.06 | No profiles |
| High Value | 1,216,742.52 | -380,879.24 |
| At Risk | 1,358,311.04 | 75,104.52 |
| Inactive | 122,856.94 | -15,656.73 |
| Regular Customers | 61,490.50 | -61,646.34 |
| Total | **6,082,196.93** | **524,151.48** |

All amounts are recorded values under USD key 100; no currency conversion is applied. Internet Champions account for 24.70% of gross profit, and At Risk buyers account for 22.33%, making both segments useful candidates for further retention analysis. Reseller High Value buyers represent 14.49% of buyers and 20.89% of sales, but have a -3.16% gross margin. Forty of its 61 profiles are loss-making. Across the USD-key reseller group, 217 of 421 profiles (51.54%) have negative gross profit. Across all keys, 336 reseller buyer/currency profiles are loss-making, versus zero internet profiles. These counts are not distinct organizations across currencies. High monetary RFM value does not imply high profitability, and gross profit is not net customer contribution after service and marketing costs.

![Gross profit by buyer segment](assets/figures/10_segment_profitability.png)

#### Demographic profile

The age range 35–44 represents 41.97% of USD-key internet Champions, 41.47% of High Value profiles and 41.19% of At Risk profiles. Demographics are descriptive master attributes, with age calculated at the historical reference date; they do not establish an age-related cause of purchasing behavior or a person's age when each purchase occurred.

![Internet buyer age profile](assets/figures/10_customer_age_profile.png)

#### Business implications and next analytical step

| Observation | Follow-up |
|:--|:--|
| 62.86% of observed internet buyers have one recorded order. | Examine acquisition cohorts and eligible second-purchase windows. |
| At Risk internet profiles contributed substantial gross profit. | Investigate lapse through comparable recency and retention measures, not a present-day churn label. |
| High Value reseller profiles include major gross losses. | Review product mix, prices, discounts and recorded costs by account. |
| Tied frequencies and old currency groups limit RFM discrimination. | Retain actual order counts and recency days alongside scores; avoid treating ranks as absolute activity. |

Stage 11 extends buyer-level analysis to cohort retention and repeat-purchase behavior, distinguishing eligible observation windows from right-censored follow-up. No churn probability or customer lifetime value is inferred from this RFM analysis.

[Buyer coverage](reports/tables/10_buyer_coverage.csv) · [Segment summary](reports/tables/10_segment_summary.csv) · [RFM readiness](reports/tables/10_rfm_readiness.csv) · [Concentration](reports/tables/10_customer_concentration.csv) · [Validation](reports/tables/10_validation.csv) · [Methodology](docs/10_customer_segmentation.md)

### Stage 11 — Customer retention and cohort analysis

This stage extends Stage 10 from static RFM segmentation to longitudinal buyer behavior. Acquisition cohorts are defined by the month of the first **observed** order, separately by Internet and Reseller. Monetary amounts and currency conversions are not used; the same channel-buyer is counted once across recorded currencies.

The actual local execution passed **130 of 130 configured checks** and reconciled 121,253 lines, 31,455 distinct channel-orders, 274,776 units, 19,119 observed buyers and 19,521 buyer/currency profiles. Of 845 cohort-age cells (65 cohorts × 13 ages), 632 are eligible for published retention rates. The historical global reference date is 2014-01-29.

| Observed lifecycle measure | Internet | Reseller |
|:--|--:|--:|
| Channel-buyers | 18,484 | 635 |
| Distinct orders | 27,659 | 3,796 |
| First-observed acquisition cohorts | 38 | 27 |
| Buyers with multiple recorded orders | 6,865 | 605 |
| One-order buyers | 11,619 | 30 |
| Historical observed repeat rate | 37.14% | 95.28% |
| Median days to second order (conditional on repeat) | 369 | 92 |
| Eligible cohort-age cells | 390 | 242 |
| Last observed order date | 2014-01-28 | 2013-11-29 |

#### Monthly cohort retention

The cohort rate equals distinct active buyers at age M divided by the original first-observed cohort size. M0 is 100% by definition for eligible acquisition months. Rates are withheld for partial acquisition/target months, unobserved follow-up months, intervals crossing gaps and targets beyond available history. Gray cells represent unavailable rates rather than zero activity.

![Internet monthly cohort retention](assets/figures/11_internet_cohort_retention.png)

![Reseller monthly cohort retention](assets/figures/11_reseller_cohort_retention.png)

| Cohort age | Internet active / eligible | Internet rate | Reseller active / eligible | Reseller rate |
|:--|--:|--:|--:|--:|
| M1 | 337 / 16,822 | 2.00% | 0 / 429 | 0.00% |
| M3 | 350 / 14,555 | 2.40% | 377 / 428 | 88.08% |
| M6 | 323 / 11,400 | 2.83% | 359 / 425 | 84.47% |
| M9 | 264 / 8,017 | 3.29% | 278 / 332 | 83.73% |
| M12 | 418 / 5,441 | 7.68% | 155 / 223 | 69.51% |

![Observed cohort retention and eligible buyers](assets/figures/11_cohort_age_retention.png)

Reseller activity is concentrated at M3, M6, M9 and M12. This is consistent with periodic ordering, not a repeated loss and recovery of the entire customer base. The pooled rate weights by eligible cohort size; the cohort composition and denominators change by age. It is not a fixed-population survival curve.

#### Fixed-window second-purchase rates

| Follow-up horizon | Internet repeats / eligible | Internet rate | Reseller repeats / eligible | Reseller rate |
|:--|--:|--:|--:|--:|
| 30 days | 366 / 17,925 | 2.04% | 5 / 506 | 0.99% |
| 60 days | 630 / 16,788 | 3.75% | 5 / 429 | 1.17% |
| 90 days | 891 / 15,654 | 5.69% | 14 / 429 | 3.26% |
| 180 days | 1,342 / 12,489 | 10.75% | 376 / 427 | 88.06% |
| 365 days | 1,480 / 5,657 | 26.16% | 211 / 225 | 93.78% |

![Observed repeat purchase within fixed windows](assets/figures/11_fixed_window_repeat.png)

Eligibility requires an in-bounds first-observed acquisition month, enough recorded follow-up time and no unobserved calendar months in the interval. A buyer with insufficient observation is excluded regardless of the known repeat outcome. Horizon-specific denominators differ, so these rates are not a single cumulative time-to-event curve.

![Observed time to second distinct order](assets/figures/11_time_to_second_order.png)

Among the 605 observed repeat resellers, 537 (88.76%) place the second distinct order exactly 91 or 92 days after the first. Among the 6,865 internet repeaters, 3,472 (50.58%) make their second observed purchase more than 365 days later. These distributions are conditional on finding an observed second order and do not estimate the timing of purchases for all buyers.

#### First-observed and returning buyer activity

![Monthly first-observed and returning buyers](assets/figures/11_monthly_buyer_activity.png)

Internet first-observed buyers rise from 2,216 in 2011 and 3,225 in 2012 to 12,523 in 2013 (+288.31% versus 2012). February 2013 alone has 1,087 first-observed buyers, compared with 325 in January. December 2013 has 1,142 first-observed and 991 returning buyers, with returning buyers representing 46.46% of that month's 2,133 active buyers.

All 2,216 buyers in 2011 internet acquisition cohorts have no recorded repurchase activity in M1–M12. However, 1,955 of them (88.22%) eventually place another observed order. The first recorded internet second order occurs on 2012-12-28. This unusual change in behavior during late 2012 and 2013 is consistent with the activity level change identified in Stages 06–08, but the cause is not established by this sample. First-observed buyers need not be first-ever customers.

#### Reactivation and inactivity

| Indicator | Internet | Reseller |
|:--|--:|--:|
| Buyers with ≥1 qualifying return after a gap of ≥90 days | 6,072 (32.85%) | 577 (90.87%) |
| Qualifying reactivation events | 6,772 | 2,580 |
| Buyers with ≥90 days since last order at channel end | 13,604 (73.60%) | 187 (29.45%) |
| Buyers with ≥180 days since last order at channel end | 8,637 (46.73%) | 169 (26.61%) |

![Observed reactivation and inactivity indicators](assets/figures/11_reactivation_inactivity.png)

Reactivation refers to an observed order after an eligible gap, not the result of a campaign. Reseller reactivation can reflect its ordinary ordering cadence. Inactivity is calculated at each channel's historical end date, not today. These indicators do not establish true churn.

#### Observation coverage and validation

The Internet calendar contains 36 observed in-bounds months and two partial boundaries. Reseller has 31 observed in-bounds months, two partial boundaries and three unobserved interior months (February, April and June 2011); its observed months contain only one or two distinct order dates each. Calendar observation is not proof of complete reporting. Across the two channels, 632 of 845 cohort cells qualify; unavailable cells are preserved separately.

A separate review of the exported CSVs reconciles Stage 10 buyer counts and per-buyer order measures, and Stage 06 monthly order counts, observation status and observed ordering days. It recalculates all 95,595 buyer/horizon eligibility statuses and repeat flags, checks 335 aggregated repeat-window rows, all 845 cohort cells for denominator, status and retention arithmetic (plus known-date lower bounds), 26 pooled age summaries and lifecycle rollups. The review does not rerun SQL Server or reconstruct every intermediate transaction date from buyer summaries.

#### Business implications

| Observation | Follow-up |
|:--|:--|
| Internet second purchase is infrequent in the first 90 days. | Test repeat-purchase initiatives with eligible acquisition cohorts and track subsequent purchases over longer horizons. |
| Reseller ordering is concentrated around quarterly intervals. | Establish expected-order cadence by account before flagging inactivity; monitor missed expected orders rather than applying a universal 90-day churn rule. |
| 2013 internet acquisition and returning activity change sharply. | Investigate cohort mix, product mix and source-history coverage before attributing growth to a particular intervention. |
| RFM High Value reseller profiles include gross losses. | Combine lifecycle and profitability context when prioritizing account follow-up. |

No predictive churn model, survival estimate, consolidated currency amount or customer lifetime value is inferred.

[Cohort retention](reports/tables/11_cohort_retention.csv) · [Pooled retention](reports/tables/11_cohort_age_summary.csv) · [Repeat windows](reports/tables/11_repeat_windows.csv) · [Lifecycle summary](reports/tables/11_lifecycle_summary.csv) · [Validation](reports/tables/11_validation.csv) · [Methodology](docs/11_customer_retention.md)

### Stage 12 — Sales territory and geographic performance analysis

**The U.S. Southwest led internet unit growth and had the largest reseller decline.** France and the U.S. Northwest each added about 5,000 reseller units in the matched months. Their margins tell different stories. Over the full shared period, the Northwest earned about 1.77% on USD-key reseller sales, while France lost about 0.46% of sales at the product level.

The territory figures cover the shared period from **December 29, 2010 through November 29, 2013**. The growth comparison covers January–October 2012 and January–October 2013. Unit counts include all currency keys. Sales, margins, concentration and the RFM chart use only records labeled **USD [100]**, without currency conversion. Values estimated from bar lengths are rounded.

#### Where did unit growth come from?

Australia led internet unit volume over the shared period with about 11,800 units, ahead of the U.S. Southwest at 10,800. Resellers sold the most units in the Southwest (about 46,900), followed by Canada (41,800). Together, these two territories accounted for roughly 41% of the 214,378 reseller units recorded in Stage 05.

![Units sold by transaction territory in the shared period](assets/figures/12_territory_unit_activity.png)

The ranking changes when we compare the same ten months of 2012 and 2013. Stage 06 recorded an increase of **39,467 internet units** and **28,060 reseller units**. The table highlights seven territories that help explain those changes.

| Territory | Internet unit change | Reseller unit change |
|:--|--:|--:|
| U.S. Southwest | +8,300 | −1,000 |
| Australia | +7,900 | +3,900† |
| U.S. Northwest | +6,000 | +5,000 |
| Canada | +5,400 | +2,400 |
| United Kingdom | +4,600 | +3,700 |
| France | +3,700 | +5,400 |
| Germany | +3,600 | +6,200† |

*Selected territories, rounded to hundreds of units. † marks incomplete market or parent coverage.*

![Territory contributions to January–October unit changes from 2012 to 2013](assets/figures/12_territory_unit_growth.png)

The Southwest and Australia accounted for about **41% of the internet increase**. In the Southwest, the opposing channel trends raise a question about product mix. Stage 08 attributed 87.57% of internet unit growth across all territories to accessories and clothing. Comparing the same products in both channels would help establish whether the Southwest gains and losses involved overlapping products. The totals alone cannot establish that customers switched channels.

Germany had the largest recorded reseller increase, but its coverage was incomplete, as was Australia's. France and the U.S. Northwest had the largest increases among territories without that warning. Missing observations can affect the size of the change, so the chart retains observed unit differences and flags gaps before any growth-rate comparison.

#### Which markets generated sales and gross profit?

Within the USD group, the United States accounted for about **8.7 million** in recorded internet net sales and **53.6 million** in reseller net sales. Stage 05 reported channel totals of 13.60 million and 57.72 million respectively for the same currency key and dates. That puts the U.S. share near **64% for internet sales and 93% for resellers**. Germany and France contributed about 2.4 million and 2.3 million respectively to internet sales. Australia led internet unit volume across currencies, so its absence from this sales chart illustrates how much the currency filter matters.

![Recorded net sales by sales country for USD key 100](assets/figures/12_country_recorded_sales.png)

Internet margins clustered near 41–42% in the U.S. Northwest, Southwest, France and Germany. The United Kingdom's roughly 53% margin came from just **three** internet buyers in this currency group. It provides little basis for setting a margin target for larger markets.

![Weighted product gross margin by territory for USD key 100](assets/figures/12_territory_gross_margin.png)

The reseller channel earned a **0.91%** product gross margin in the USD group overall. U.S. Central and Northwest each earned about 1.8%, while the Southwest and France recorded losses. Comparing margin with the share of sales from the five largest buyers helps narrow the investigation.

| Reseller territory | Buyers | Top five share of net sales | Product gross margin |
|:--|--:|--:|--:|
| France | 30 | ≈60% | ≈−0.46% |
| U.S. Central | 61 | ≈36% | ≈1.77% |
| U.S. Northeast | 49 | ≈35% | ≈1.11% |
| U.S. Southeast | 79 | ≈33% | ≈1.52% |
| U.S. Northwest | 87 | ≈29% | ≈1.77% |
| U.S. Southwest | 115 | ≈19% | ≈−0.08% |

![Share of recorded net sales from each territory's five largest buyers](assets/figures/12_territory_concentration.png)

**France.** Five of 30 accounts generated roughly 60% of sales. That works out to about 12% of sales per account in the top five, versus 1.6% for each of the other 25 on average. Average sales per account were therefore about **7.5 times as high** in the top five as in the remaining group. Compare gross profit, unit prices, discounts and product costs across these two groups before attributing the loss to either one.

**U.S. Southwest.** The five largest accounts represented only 19% of sales, the lowest share among the six reseller territories shown. Start with a broader review of margins by product and order size, then check whether losses cluster in particular accounts. On the internet side, the five largest buyers accounted for less than 1% in both the Southwest and Northwest. Gray bars mark groups below the minimum buyer count. With just three internet buyers in the U.K. group, the top five cover 100% of sales by definition.

#### How does repeat purchasing vary by buyer country?

Australia led internet repeat purchasing over the full observed history. **Canada led within 180 days** among buyers with sufficient follow-up. The U.S. had the largest internet buyer population, yet only about 5% of eligible buyers placed a second order within that window.

| Internet buyer country | Observed buyers | Historical repeat | Repeat within 180 days, eligible buyers |
|:--|--:|--:|--:|
| United States | 7,819 | ≈22% | ≈5% |
| Australia | 3,591 | ≈72% | ≈14% |
| United Kingdom | 1,913 | ≈45% | ≈13% |
| France | 1,810 | ≈25% | ≈7% |
| Germany | 1,780 | ≈28% | ≈3% |
| Canada | 1,571 | ≈46% | ≈36% |

![Historical and eligible 180-day repeat purchasing by buyer country and channel](assets/figures/12_buyer_country_repeat.png)

The historical rate includes all observed buyers in each country. The 180-day rate includes only those meeting the Stage 11 follow-up rules. Subtracting these rates would give a misleading estimate of late repeat purchases. Canada’s 180-day rate was about **22 percentage points** above Australia’s. To see whether that gap persists across cohorts, compare buyers first observed in the same months and report the eligible buyer counts alongside each rate.

Reseller 180-day rates were much closer together, at roughly 86–91%. All 34 observed French resellers placed another order at some point. That history can coexist with a negative margin in the French USD group, which covers 30 accounts. Account reviews should consider both ordering frequency and gross profit.

#### Why do the RFM and repeat charts look different?

Nearly 98% of Australian internet profiles and about 93% of U.K. internet profiles in the USD group were **Recent One-time Buyers**. The repeat chart counts orders across all currency keys for each buyer. Stage 10 scores each buyer separately within a channel and currency group, then Stage 12 groups the existing labels by country. An Australian buyer can therefore have several orders overall and just one recorded under USD.

![Country mix of Stage 10 RFM segments within the USD group](assets/figures/12_buyer_country_segments.png)

The U.S. and French internet profiles had a broader mix of segments, with roughly a quarter classified as Inactive in each country. Among resellers, Regular Customers represented about 43% of French profiles and 18% of U.S. profiles. These percentages describe the mix of profiles. Sales shares and gross profit require separate measures.

#### Priorities for the channel analysis in Stage 13

| Question | Comparison | Decision it supports |
|:--|:--|:--|
| Did the same products gain online and decline through resellers in the Southwest? | Compare matched SKUs by channel, separating order counts from units per order. | Decide whether to investigate individual products or a broader change in the assortment. |
| Where did French reseller losses arise? | Calculate gross profit for the largest five accounts and the remaining 25 by SKU, keeping the USD filter fixed. | Decide whether to review account terms or product pricing first. |
| Does Canada retain its lead in early repeat purchasing? | Compare eligible 180-day rates within common acquisition months and report sample sizes. | Decide whether to test an earlier follow-up campaign in another market. |

#### Geographic definitions and checks

Both channels show **100.0% agreement** at the displayed precision for territory keys and country labels across recorded order lines. Transaction territory identifies the sales assignment. Buyer geography comes from the customer or reseller record. Neither field establishes the shipping destination.

![Agreement between transaction and buyer geography by order line](assets/figures/12_geography_alignment.png)

The six country counts in the repeat chart sum to **18,484 internet buyers** and **635 resellers**, matching Stage 11. The analysis supports sales territory group, sales country, territory, buyer country and state/province. Orders and buyers can appear in more than one market, so distinct counts generally need to be recalculated at each reporting level.

The scripts check monetary totals against Stage 05, matched months against Stage 06, buyer profiles against Stage 10 and order histories against Stage 11. The concentration report also includes the largest buyer’s share, the top 20% share and the Herfindahl–Hirschman Index (HHI).

All **1,183 development checks** passed on a synthetic dataset of 38 lines and 34 channel-orders. The warehouse run requires a separate check of `12_summary.csv` and `12_validation.csv` before reporting a pass count.

[Stage 12 methodology](docs/12_geographic_performance.md) · [Shared-period KPIs](reports/tables/05_sales_kpis_common_period.csv) · [Matched years](reports/tables/06_comparable_channel_years.csv) · [Repeat windows](reports/tables/11_repeat_windows.csv)

### Stage 13 — Sales Channel Performance Analysis

**Internet sales generated 91.46% of product gross profit on 19.06% of net sales in the USD group.** The difference comes into focus at the order level. A reseller order was worth about 20.6 internet orders in sales, yet it earned less than half as much gross profit.

The comparison covers December 29, 2010 through November 29, 2013. Across all keys, this window contains 113,623 lines, 28,332 orders and 267,146 units. The figures below use recorded currency key 100 (USD) unless otherwise stated. The CSV run passed [129 checks](reports/tables/13_validation.csv) against exports from Stages 05, 06, 08, 10 and 11.

![Channel share of orders, units, net sales and product gross profit](assets/figures/13_channel_contribution.png)

| Shared-period measure, USD [100] | Internet | Reseller |
|:--|--:|--:|
| Net sales | 13,596,561.01 | 57,724,791.47 |
| Product gross profit | 5,616,389.78 | 524,151.48 |
| Gross margin | 41.31% | 0.91% |
| Orders | 12,754 | 2,628 |
| Units per order | 2.22 | 55.18 |
| Net sales per order | 1,066.06 | 21,965.29 |
| Gross profit per order | 440.36 | 199.45 |
| Gross profit per unit | 198.71 | 3.61 |
| Gross profit per active buyer | 554.43 | 1,245.02 |

The **40.40 percentage point** margin gap explains why the sales and profit rankings reverse. For every 100 USD in net sales, Internet retained 41.31 after product costs and Reseller retained 0.91. Operating expenses such as marketing and account support would be needed to compare operating profit.

![Net sales, gross profit and margin for the two channels](assets/figures/13_channel_kpis.png)

#### What changes when we compare orders and buyers?

Resellers ordered more frequently, averaging 6.24 orders per account against 1.26 online. That reverses the ranking when the denominator changes from orders to buyers. The channel decision depends on which resource is scarce. A team constrained by order processing should examine profit per order. An account manager also needs profit per buyer and the cost of serving each account.

![Average order size, sales and profit](assets/figures/13_order_economics.png)

#### Which channel added more units?

Across **all currency keys**, Internet accounted for **58.4% of the combined unit increase** in the matched January–October periods. Its smaller starting volume makes the absolute change especially useful.

| Channel | Jan–Oct 2012 units | Jan–Oct 2013 units | Change |
|:--|--:|--:|--:|
| Internet | 2,590 | 42,057 | +39,467 |
| Reseller | 65,334 | 93,394 | +28,060 |

Reseller still sold more than twice as many units in the 2013 comparison. June 2013 was the only complete month with observations for both channels in which Internet led (5,025 against 4,637 units). Reseller regained the lead in July. Gaps in the [monthly series](reports/tables/13_channel_growth.csv) indicate missing sales observations. The series alone cannot establish whether buyers switched channels.

![Monthly units across currencies from January 2011 through October 2013](assets/figures/13_monthly_growth.png)

#### Which products explain the gap?

Bikes accounted for **83.21% of reseller net sales** but lost **505,848.19** in gross profit. Components contributed 750,406.96 and kept the channel profitable alongside clothing and accessories. Online, accessories made up 59.65% of units and just 2.42% of recorded sales. Bikes produced 96.43% of online sales. A unit target alone gives little indication of profitability.

![Product categories by unit and sales share](assets/figures/13_product_mix.png)

The two channels shared **114 business SKUs** in the USD group. Internet net price per unit was higher for all 114. Resellers recorded a negative product margin on 77. Together the shared SKUs lost 444,895.67 through resellers, while reseller-only products earned 969,047.15.

Matching each shared SKU to the smaller of its two sales quantities leaves 16,697 comparable units per channel. The internet profit advantage at those quantities was **5.42 million**, of which bikes contributed **5.31 million**. This comparison controls for SKU quantities. Differences in product versions, customer terms, territories and dates can still affect realized prices.

![Comparison of shared SKU margins](assets/figures/13_shared_products.png)

**Where to start the pricing review.** Of the 88 shared bike SKUs, 70 recorded reseller losses. Five bikes accounted for **515,845.60**, or **30.3%** of the 1,700,814.72 in losses across all 77 loss-making shared SKUs before gains on other products.

| Shared bike SKU | Reseller gross profit (USD) |
|:--|--:|
| BK-T79Y-46 | −129,476.93 |
| BK-T79Y-60 | −127,095.48 |
| BK-R79Y-48 | −97,977.33 |
| BK-R50R-44 | −87,412.58 |
| BK-T79Y-50 | −73,883.28 |

For these five SKUs, compare invoice prices, discounts and unit costs by account and month. Check whether losses persist across accounts or cluster around individual contracts before changing terms.

#### How does the profit difference reconcile?

The actual gap was **5,092,238.30**. At midpoint quantities, the difference in pre-discount prices contributed +19.44 million. Lower internet volume offset 12.13 million, and the change in product mix offset another 1.29 million. Discounts added 0.19 million to the gap, while unit costs reduced it by 0.26 million. Removing reseller-only profit and adding internet-only profit together reduced the gap by a further 0.86 million. The [full calculation](reports/tables/13_profit_decomposition.csv) retains the small rounding differences.

![Gross profit bridge from reseller to internet sales](assets/figures/13_profit_bridge.png)

This calculation explains the recorded difference under a specific allocation rule. Selling the same quantities at another channel’s prices would require assumptions about demand and contract terms.

#### What would a change in reseller terms achieve?

Internet gross margins ranged from 40.1% to 42.2% across observed currency groups. Reseller margins ranged from −6.82% in AUD to 1.24% in CAD. Each margin divides total gross profit by total net sales within its own currency key. Missing bars indicate an unobserved group. No exchange rates were applied.

![Weighted product gross margins by channel and recorded currency](assets/figures/13_gross_margin.png)

**Removing discounts alone leaves losses.** Adding back all 324,484.37 of recorded USD reseller bike discounts at unchanged costs and quantities still leaves a gross loss of **181,363.82** on bikes. Across all reseller categories, the AUD and EUR groups would also remain negative at −4.94% and −3.70%, respectively.

![Recorded reseller gross profit compared with a zero-discount scenario by currency](assets/figures/13_discount_impact.png)

| USD reseller scenario | Gross profit | Gross margin |
|:--|--:|--:|
| Recorded | 524,151 | 0.91% |
| Reduce the discount amount by 25% | 610,367 | 1.06% |
| Raise realized net price by 5% | 3,410,391 | 5.63% |
| Reduce product costs by 5% | 3,384,183 | 5.86% |
| Combine the price and cost changes | 6,270,423 | 10.35% |

Even removing all recorded USD reseller discounts raises margin to only **1.50%**. A 5% cost reduction alone brings EUR just above break-even (0.03%) but leaves AUD at −1.48%. Only the combined price and cost scenario brings all five observed reseller groups above zero. These scenarios hold volume fixed. In the separate internet scenario, 10% more units at unchanged mix would add 561,639 in gross profit without changing margin.

![Reseller margin sensitivity by recorded currency key](assets/figures/13_sensitivity.png)

#### Buyer behavior and concentration

Full-history repeat buyers had average USD gross profit of 1,331.93 online and 1,304.18 through resellers. Only 20 USD reseller accounts fell in the one-order group, so its average is sensitive to a few accounts. Buyer type uses each channel’s entire order history across keys. The eligible 180-day second-order rate was 10.75% online and 88.06% for resellers.

The ranking changes with the observation window. Among eligible buyers, Internet led at 90 days (5.69% versus 3.26%), while Reseller led at 365 days (93.78% versus 26.16%). A 90-day review would miss much of the observed reseller repeat activity. Each window has its own eligible population, so subtracting these rates cannot identify the share returning between two dates.

![Eligible second orders and gross profit by buyer history](assets/figures/13_customer_behavior.png)

The five largest USD buyers generated 0.40% of online sales and 6.99% of reseller sales over full history. Product concentration was similar across channels in the common window. The top fifth of SKUs accounted for 71.12% of internet and 71.20% of reseller sales.

The fixed-count comparison tells a different story. The top five SKUs generated **24.83%** of online sales and **15.27%** of reseller sales. Internet had 130 SKUs and Reseller had 249, so the top fifth covers 26 and 50 products respectively. Track the five leading online products for availability risk and the five largest reseller accounts for revenue exposure.

![Net sales shares of leading buyers and SKUs within each channel](assets/figures/13_concentration.png)

#### Regional follow-up

Stage 12 identified two regional questions that require order lines. The optional SQL extension compares the five largest French accounts with the remaining accounts and flags Southwest SKUs with opposing unit changes. It also matches products within the same territory, month and currency and reports eligible repeat purchases by country and cohort. These regional outputs await a local SQL Server run. The channel results alone cannot establish switching or the net return on a channel investment.

[Method and scope](docs/13_channel_performance.md) · [Order economics](reports/tables/13_order_economics.csv) · [Shared products](reports/tables/13_shared_products.csv) · [Run summary](reports/tables/13_summary.csv)

### Stage 14 — Pricing & Discount Optimization Analysis

**Eliminating every recorded discount would leave 84 of 86 loss-making reseller SKUs below cost.** Stage 13 identified 77 losses among products sold in both channels. Including reseller-only items adds nine. The analysis below uses recorded USD [100] amounts from December 29, 2010 through November 29, 2013. Each currency stays separate.

#### How much could a discount review recover?

Only **BK-M82S-38** and **BK-M82S-42** would cover product costs by removing recorded discounts alone in USD. In CAD, three of 85 loss-making SKUs would reach break-even. In GBP, EUR and AUD, all 71, 67 and 34 respectively would still lose money. These counts refer to SKU and currency combinations. The same product can appear in several groups.

Across 249 reseller SKUs, the 86 negative results totaled **1,719,965.82** before gains on profitable items. Adding back discounts on those items closes at most **258,772.07** of their deficits at fixed volume and cost. The remaining **1,461,193.75** requires a review of base prices, costs or contract terms. This calculation caps recovery at each SKU’s loss. Stage 13’s channel-wide discount add-back also includes profitable items and gains above break-even.

![Negative reseller SKUs that remain below cost without discounts](assets/figures/14_discount_impact.png)

#### Where should the review start?

The USD reseller channel earned **524,151.48** in product gross profit overall. Profitable SKUs contributed 2,244,117.31, offsetting the losses on the other 86. Removing discounts would close **15.05%** of the combined deficit on the loss-making items.

Bikes accounted for 75 loss-making SKUs and 95.2% of gross losses. The 37 largest losses totaled **1,376,790.90**. That puts 80.05% of losses in 14.86% of the 249-SKU assortment. Reviewing only business SKU totals also hides 35,500.10 of losses on individual product versions because profitable versions offset them.

![Cumulative share of USD reseller losses](assets/figures/14_loss_pareto.png)

#### What price covers product costs?

For BK-T79Y-46, the weighted net price was 1,194.85 and unit cost was 1,481.94. Reaching break-even would require a **24.03%** net price increase at the same unit cost. The SKU incurred the largest loss, yet a small price adjustment would still leave it well below cost.

A 5% price increase would cover costs on **50 of the 86** loss-making SKUs. The remaining 36 accounted for **61.65%** of the original deficit. Those products deserve a separate review of purchasing costs and reseller terms.

| SKU | Net price per unit | Break-even price | Increase to break even | Price after a 5% increase |
|:--|--:|--:|--:|--:|
| BK-T79Y-46 | 1,194.85 | 1,481.94 | 24.03% | 1,254.59 |
| BK-R79Y-48 | 987.48 | 1,082.51 | 9.62% | 1,036.85 |
| BK-R89B-44 | 1,378.73 | 1,429.28 | 3.67% | 1,447.67 |

![Weighted unit prices, costs and target prices](assets/figures/14_price_floors.png)

For each channel, currency and SKU, divide product cost by units to obtain break-even price. Divide that price by one minus the target gross margin to obtain the minimum net price. The maximum discount rate equals one minus the minimum price divided by the recorded pre-discount unit amount. We reconstruct this amount from net sales plus discounts to preserve rounding. A blank cap means the target is infeasible even at zero discount. Use unrounded values and round price floors upward to the applicable currency increment before testing.

#### What changes under a targeted pricing policy?

Only items below the illustrative 5% margin target receive an increase, limited to the amount needed. Unlike the uniform increase in Stage 13, this rule leaves 133 SKUs unchanged. The table holds quantities and unit costs fixed.

| Maximum net price increase | Gross profit | Channel margin | SKUs below 5% |
|:--|--:|--:|--:|
| Current terms | 524,151 | 0.91% | 116 |
| 2% | 1,297,345 | 2.22% | 106 |
| 5% | 2,399,462 | 4.03% | 100 |
| 10% | 3,605,488 | 5.93% | 38 |
| No limit | 4,302,129 | 7.00% | 0 |

A channel average can conceal individual shortfalls. With a 10% cap, the channel clears the 5% margin target while 38 SKUs still miss it.

Under the 5% price limit, a 20% volume decline on changed items reduces modeled profit from 2.40 million to 2.35 million while raising the channel margin to 4.57%. Those items represent a smaller share of sales. Track profit and volume alongside the margin.

![Channel margin under price limits and volume shocks](assets/figures/14_scenarios.png)

#### Which ten products should enter a pilot?

Only five of the ten largest losses also appear in the pilot. **BK-R89B-44** ranked seventh by loss and first by minimum modeled gain (67,151). A 5% price increase would leave about 18.39 per unit after product costs. **BK-T79Y-46** ranked first by loss and 27th by minimum gain. It would still lose about 227.35 per unit. Start a price test with the former and review contract terms for the latter.

Assume ten equal-effort test slots, no substitution and independent SKU volume declines of 0%, 5%, 10% or 20%. For each loss-making SKU, rank the smallest gross profit improvement across those cases under the 5% target and 5% increase limit. Selecting the ten largest positive minimum gains maximizes their sum under these assumptions.

![Minimum modeled improvement by candidate](assets/figures/14_pilot.png)

The ten selected bikes recorded a combined gross loss of **381,098**. At unchanged volume, the modeled increase of **503,775** turns that loss into **122,677** of gross profit.

| Volume change on selected products | Modeled gain vs. recorded | Resulting gross profit on ten products |
|:--|--:|--:|
| No change | 503,775 | 122,677 |
| All ten down 20% | 479,240 | 98,142 |
| Least favorable tested outcome for each SKU | 466,219 | 85,121 |

The last row allows different volume changes by SKU. Eight cover cost after repricing. BK-R79Y-48 and BK-R79Y-40 remain below cost and need a contract review. For these two, lower volume reduces losses, so the worst case can occur at unchanged volume.

Before testing, verify [invoice lines](sql/14_pricing_review.sql), compare similar accounts and retain a control group. Monitor realized price, units, gross profit and repeat orders through a full reorder cycle. The exports do not measure demand elasticity, substitution or operating expenses. The scenarios cannot establish an optimal market price.

#### Data and validation

The CSV run reconciled 1,586 channel–currency–SKU groups against Stage 13 with [26 checks](reports/tables/14_validation.csv). The optional SQL Server invoice query has not been run against a live database.

[SKU prices](reports/tables/14_sku_pricing.csv) · [Product versions](reports/tables/14_version_pricing.csv) · [Channels](reports/tables/14_channel_summary.csv) · [Categories](reports/tables/14_category_summary.csv) · [Loss ranking](reports/tables/14_loss_priority.csv) · [Scenario grid](reports/tables/14_scenarios.csv) · [Pilot ranking](reports/tables/14_pilot.csv)

### Stage 15 — Sales Forecasting & Demand Analysis

**The previous month was a useful benchmark for online sales. Reseller orders required more caution.** On four held-out months, the selected reseller unit model improved mean absolute error by 13% over the previous month, yet overestimated volume in all four months. Across the four monthly forecasts, that added up to 4,778 units above recorded sales. For replenishment, review open reseller orders before committing stock.

#### What can be forecast?

Units include all recorded currencies. Net sales use USD key 100 only, without conversion. The two series cover different baskets, so dividing the sales forecast by the unit forecast would give a misleading price. Sales reflect orders recorded in the warehouse. Inventory constraints, lost sales and underlying demand are unobserved.

| Channel | Consecutive whole months | Model selection | Final evaluation |
|:--|:--|:--|:--|
| Internet | Jan 2011–Dec 2013 (36) | Mar–Aug 2013 | Sep–Dec 2013 |
| Reseller | Jul 2011–Oct 2013 (28) | Jan–Jun 2013 | Jul–Oct 2013 |

February, April and June 2011 have no reseller observations. The model starts after the final gap and leaves those months unfilled. Each channel uses its own historical cutoff. Differences in test periods limit comparisons between channels.

![Observed monthly sales and trailing averages](assets/figures/15_history.png)

Internet volume rose from 483 units in December 2012 to 4,087 in March 2013. Repeating the prior year's month missed that change and produced 93.28% WAPE in the final four months. Reseller orders occurred on just one or two dates in each test month. Check batch timing before interpreting a monthly swing as a shift in demand.

The estimated January effect for resellers was about 6,160 units above trend. Online, December shows a negative effect of about 648 units even though December 2013 recorded 5,520 units, the highest complete month in the series. The centered trend ends before that final December, so its sales cannot contribute to the December seasonal estimate. An automatic year-end stock reduction would be hard to justify from this chart.

![Exploratory monthly seasonal effects](assets/figures/15_seasonality.png)

The additive decomposition uses a centered 12-month moving average, then averages deviations by calendar month and centers the twelve effects. Endpoints lack a full window. Only one or two observations support each monthly effect. This retrospective chart is excluded from model training.

#### How reliable were the forecasts?

At each origin, the training window expands by one month. Six one-step selection errors determine the lowest-MAE method for each series. Its identity stays fixed during evaluation, while estimates update after each new observation. The alternatives are the previous month, trailing three- and six-month means, the same month last year, simple exponential smoothing and seasonal autoregression. Smoothing selects alpha from 0.05 to 0.95 in steps of 0.05 by training squared error. Seasonal AR uses a restricted SARIMA(0,0,0)(1,0,0)₁₂ with intercept, conditional least squares, slope bounded at ±0.98 and nonnegative forecasts.

| Target | Selected method | MAE | RMSE | WAPE | Previous month WAPE |
|:--|:--|--:|--:|--:|--:|
| Internet units | Previous month | 326 | 395 | 6.32% | 6.32% |
| Internet USD sales | Three-month mean | 120,945 | 134,840 | 12.83% | 6.89% |
| Reseller units | Seasonal AR | 1,195 | 1,351 | 15.81% | 18.17% |
| Reseller USD sales | Same month last year | 196,609 | 293,719 | 10.63% | 29.38% |

MAE averages absolute errors. RMSE puts more weight on large errors. WAPE divides total absolute error by total actual sales for the same series. Positive bias means overprediction.

![Held-out WAPE for all six methods](assets/figures/15_comparison.png)

#### Did the selected methods keep their lead?

Each teal bar identifies the method chosen before the final four months. A different method achieved the lowest one-month WAPE on each series during those months. The size of the difference matters more than the rank.

| Series | Selected WAPE | Lowest holdout WAPE | Method with lowest holdout WAPE |
|:--|--:|--:|:--|
| Internet units | 6.32% | 6.04% | Exponential smoothing |
| Internet USD sales | 12.83% | 6.89% | Previous month |
| Reseller units | 15.81% | 13.30% | Exponential smoothing |
| Reseller USD sales | 10.63% | 7.75% | Seasonal AR |

**Online sales.** Smoothing cut the average unit error by only 14 units relative to carrying the previous month forward. The larger issue was the revenue forecast. The three-month average lagged rising sales from October through December and missed November by 194,520. Carrying the previous month forward reduced monthly MAE from 120,945 to 64,943. Use that benchmark alongside the budget forecast at the next close.

**Reseller sales.** Smoothing delivered the lowest unit MAE, but it missed October by 3,175 units on the low side. Seasonal AR overshot October by 801 units. Its lower RMSE (1,351 versus 1,620) reflects the smaller extreme error. The choice depends on the cost of a large shortfall relative to holding extra stock. Track both error direction and size before changing the replenishment rule.

These alternatives merit a new evaluation window. The projections below retain the original selections so the same four months do not determine both model choice and reported accuracy.

![Rolling one-step forecasts and actuals](assets/figures/15_holdout.png)

#### How far ahead should the team plan?

| Selected method by series | One month (4 forecasts) | Two months (3) | Three months (2) |
|:--|--:|--:|--:|
| Internet units | 6.32% | 7.87% | 11.76% |
| Internet USD sales | 12.83% | 18.32% | 22.90% |
| Reseller units | 15.81% | 12.35% | 14.59% |
| Reseller USD sales | 10.63% | 13.39% | 4.06% |

Online sales WAPE rose by about ten percentage points between one and three months. Refresh the budget monthly and treat months two and three as provisional.

For reseller USD sales, the same-month-last-year rule produces the same prediction for a given target month at every horizon. The three-month result covers only September and October. August alone contributed 573,439 of the four-month absolute error of 786,437. Excluding that miss helps explain the apparent improvement to 4.06%. Restricting the one-month score to September and October also gives 4.06%.

![Errors by forecast horizon](assets/figures/15_horizons.png)

#### Three-month projections at the historical cutoffs

The selected methods were refitted on all eligible observations. Flat projections reflect the level-only methods. Months below are historical projections from the sample, with units rounded to the nearest unit.

| Month | Internet units | Internet USD sales | Reseller units | Reseller USD sales |
|:--|--:|--:|--:|--:|
| Nov 2013 | — | — | 9,097 | 1,413,849 |
| Dec 2013 | — | — | 12,770 | 1,758,688 |
| Jan 2014 | 5,520 | 992,382 | 17,932 | 2,953,114 |
| Feb 2014 | 5,520 | 992,382 | — | — |
| Mar 2014 | 5,520 | 992,382 | — | — |

![Historical projections with descriptive error ranges](assets/figures/15_forecast.png)

The Internet projection repeats December’s 5,520 units and the October–December average of 992,382 in net sales. Flat lines reflect the forecast rules. The reseller January projection of 17,932 units exceeds the observed monthly peak of 15,139 by about 18%. Confirm scheduled orders before allocating that volume.

**A boundary check matters.** November 2013 was incomplete for Reseller, but the available records already show 10,264 units and 2,037,059 in USD sales. Both exceed the October-origin point forecasts. Recorded revenue even exceeds the plotted upper range. Keep the partial month outside scoring and reconcile the available invoices before using the projections.

Bands use the upper empirical 80th percentile of absolute rolling errors at each horizon, clipped at zero on the lower side. They pool selection and evaluation windows (10, 8 and 6 errors). Model selection and overlapping targets limit their interpretation. They provide a historical stress range without a calibrated probability of coverage.

#### Reproduction and checks

Run the analysis, plots and optional leakage test in PyCharm. The scripts read both Stage 06 monthly files from the reports folder or the supplied snapshot. All 35 checks passed. Tripling holdout observations in a temporary copy left model selection and forecasts made before the holdout unchanged. The [optional SQL query](sql/15_monthly_sales.sql) is available for a separate source check and has not been run on a live server.

[Month eligibility](reports/tables/15_coverage.csv) · [Decomposition](reports/tables/15_decomposition.csv) · [Rolling forecasts](reports/tables/15_backtest.csv) · [Metrics](reports/tables/15_metrics.csv) · [Selection](reports/tables/15_selection.csv) · [Projections](reports/tables/15_forecast.csv) · [Validation](reports/tables/15_validation.csv)

### Stage 16 — Sales Target & Budget Variance Analysis

**The USD team fell short by $1.16 million in Q3 2013.** Across eight eligible sellers, sales reached 79.42% of assumed quotas. Of the same eight sellers, only employee 289 exceeded their combined Q1–Q3 quota (113.82%). The strongest Q3 result came from employee 281 (87.84%).

**Interpretation.** Sales amounts reconcile to recorded transactions. The quota table lacks a confirmed currency. Each comparison assumes the latest quota uses the seller’s sole observed sales currency that quarter and applies to reseller net sales by order date. Verify both assumptions before using these figures for compensation.

[Interactive dashboard](reports/stage16_analysis/employee/16_dashboard.html) · [Employee comparisons](reports/stage16_analysis/employee/16_performance.csv) · [Quarterly results](reports/stage16_analysis/employee/16_quarters.csv) · [Budget detail](reports/stage16_analysis/employee/16_budget.csv)

![Quarterly sales, quota, eligibility and finance coverage](reports/stage16_analysis/employee/16_dashboard.png)

#### Actual versus target

| USD period | Eligible sellers | Actual | Assumed quota | Gap | Attainment | Met |
|---|---:|---:|---:|---:|---:|---:|
| 2013 Q1 | 8 | 5,967,194 | 6,026,000 | −58,806 | 99.02% | 4 |
| 2013 Q2 | 9 | 4,880,626 | 4,724,000 | +156,626 | 103.32% | 6 |
| 2013 Q3 | 8 | 4,479,133 | 5,640,000 | −1,160,867 | 79.42% | 0 |

Holding the team constant at eight sellers, Q2 attainment was 101.70%. Sales fell by $239,871 in Q3 while quota rose by $1 million. The larger target accounts for about 81% of the deterioration in the gap. Review how quotas were allocated alongside the sales decline. Employee 272 qualified only in Q2 during these three quarters.

![Q3 and year-to-date USD ranking](reports/stage16_analysis/employee/16_ranking.png)

#### Coverage and sensitivity

Aggregating 60,855 lines produced 204 employee-quarter-currency records. Line counts and sales reconcile to the channel by quarter and currency. Across 180 employee-quarters, 27 lacked a quota and four lacked observed sales. Of 149 matches, 23 had multiple currencies and 20 more lacked three months of recorded activity in the currency-quarter. This activity test applies to the currency group. It cannot establish continuous activity for individual sellers.

| Currency | Eligible employee-quarters | Met quota | Quarterly groups | Groups at or above quota |
|---|---:|---:|---:|---:|
| AUD | 6 | 2 | 3 | 1 |
| CAD | 18 | 7 | 9 | 4 |
| EUR | 3 | 1 | 3 | 1 |
| GBP | 7 | 3 | 7 | 3 |
| USD | 72 | 22 | 9 | 2 |

**35 of 106 comparisons (33.02%)** reached quota across 15 employee keys. This counts outcomes without summing monetary amounts across currencies. Quarter attainment divides total eligible sales by total eligible quota. Gap equals sales less quota. Dense ranks compare attainment within currency and quarter. Ten single-seller groups have no peer rank, leaving 96 ranked observations.

Of 163 quota rows, 153 employee-quarters remain after choosing the latest date and then highest quota ID. Ten have multiple versions. Nine enter the scenario. Selecting the first version changes one outcome, employee 287 in 2011 Q3, from 99.00% to 103.19%. Excluding revised targets leaves 31 successes in 97 comparisons. The [audit](reports/stage16_analysis/employee/16_currency_audit.csv) retains exclusions. No quotas were recorded for 2011 Q2 or 2013 Q4.

![Attainment by employee and currency with unavailable cells in gray](reports/stage16_analysis/employee/16_heatmap.png)

#### Finance budget variance

The finance window spans 29 December 2010 through 29 November 2011. It cannot explain the 2013 quota gap. Matching date, organization, department, account and currency yielded 4,846 comparisons across 28 accounts. The other 29,717 actual rows have no matching budget. AUD and EUR lack budget rows.

| Currency | Matched | Above | Below | Equal | Zero budget |
|---|---:|---:|---:|---:|---:|
| USD | 4,034 | 2,120 | 1,850 | 64 | 14 |
| CAD | 812 | 735 | 77 | 0 | 4 |

Signed variance equals actual less budget. Percentage variance uses absolute budget as denominator and stays blank for the 18 zero budgets. Above-budget expenses may indicate overspending. Account descriptions and types come from DimAccount. No automatic favorable classification is applied.

**Trade Sales (account 101, department 6)** fell short across all six organizations over twelve periods each. Organization 7 had the largest USD gap at $639,488 below budget (11.47%). Organization 3 had the largest relative USD shortfall (16.24%). Organization 8 missed its CAD budget by 651,466.32 (10.18%). Review the largest monthly gaps first, USD 205,742 for organization 7 in May 2011 and CAD 183,104.21 for organization 8 in August 2011. [Organization detail](reports/stage16_analysis/employee/16_trade_sales.csv)

#### Sales volume and revenue per unit

| Quarter | 2012 net sales | 2013 net sales | Year-over-year change | 2013 units | 2013 sales per unit |
|:--|--:|--:|--:|--:|--:|
| Q1 | $6,186,244 | $6,939,730 | +12.18% | 23,235 | $298.68 |
| Q2 | $4,939,582 | $5,602,160 | +13.41% | 16,051 | $349.02 |
| Q3 | $4,319,448 | $5,049,661 | +16.91% | 12,692 | $397.86 |

From Q1 to Q3 2013, sellers recorded **10,543 fewer units** (−45.38%) and **$1.89 million less revenue** (−27.24%). Average net sales per unit rose 33.21%, partly offsetting the volume decline. A shift toward more expensive products could raise this average even if individual prices stayed flat. Compare quantities and net prices for the same SKUs before changing prices or assigning responsibility to sellers.

Both years show a decline from Q1 to Q3. Two years provide limited evidence for a recurring seasonal pattern. The table covers all reseller lines recorded under USD key 100 without currency conversion. The partial fourth quarter of 2013 contains only two months of activity and has no recorded quota.

#### Reproduction

Run `scripts/16_complete.py` from PyCharm, then `scripts/16_check_complete.py`. Open the generated HTML locally. The script prefers Stage 02 FactResellerSales.csv.gz and DimAccount.csv.gz, with a detailed sales CSV as the second sales option. The bundled snapshot supports an offline run. Quotas, audit keys, budget and reconciliation totals are tied to this dataset. Refresh all inputs together for a different period and update the snapshot checks.

### Stage 17 — Inventory & Supply Chain Performance Analysis

**All 606 product keys had positive balances on 30 June 2014, but none recorded an outbound unit in the preceding 90 days through that date.** This makes the last quarter a poor basis for replenishment decisions. The first step is to check when movement reporting stopped and whether the closing balances continued to update.

#### What the 90-day figures mean

| Measure | Result | Interpretation |
|---|---:|---|
| Positive balances on 30 June | 606 of 606 | Every observed key had stock on the books. |
| Keys with recorded outbound units | 0 of 606 | “No issues” in the chart means no units issued from inventory. |
| Median unit turns | 0.00 | Outbound units were zero for all 606 eligible keys. |
| Keys with measurable days of cover | 0 of 606 | The daily issue rate was zero, so the 7-, 14- and 30-day thresholds cannot classify any key. |

![Days of cover and unit turnover for the 90 days ending 30 June 2014](assets/figures/17_coverage.png)

Unit turns divide units issued during the window by the mean daily closing balance for each product key. Days of cover divide closing units by average daily issues, including days with no issues. A zero numerator gives zero turns. A zero denominator leaves coverage undefined. The results cannot establish whether replenishment was adequate or whether customer demand disappeared.

#### When did activity change?

![Monthly inventory receipts, issues and the share of negative product records](assets/figures/17_flows.png)

Receipts fluctuated more than issues in early 2013. Both series fell sharply after November, when each was near 15,500 units. They reached roughly 5,500 units in December and 2,000 in January 2014, then stayed at zero from February through June. The share of negative product records peaked near 1.5% in November 2013 and fell to zero by February 2014.

The two changes coincided. Fewer negative balances alone cannot demonstrate better service when movement records have also gone quiet. The chart checks for observations on each calendar date across the dataset. It cannot verify that every movement was captured.

#### Which products warrant review?

Across 776,286 product-date records from 28 December 2010 to 30 June 2014, 3,319 balances were negative (0.4275%). They affected 115 of 606 product keys (18.98%). The first 23 keys ranked by frequency accounted for 2,658 records (80.08%). The first nine alone accounted for 70.92%.

![Frequency and cumulative share of negative inventory records by product key](assets/figures/17_negative_history.png)

| Product key | Negative records | Lowest balance in units | Review priority |
|---|---:|---:|---|
| 477 | 360 | −346 | Most frequent negative balance |
| 480 | 340 | −104 | Second most frequent |
| 471 | 13 | −494 | Deepest deficit, outside the first 23 |

Start with keys 477 and 480, which together account for 21.09% of negative observations. Include key 471 in the same review because a frequency ranking understates the size of its deficit. A run of negative days can reflect one unresolved discrepancy. These counts do not measure separate stockouts or lost orders. Multiple keys may also represent different versions of one SKU.

#### Checks before setting replenishment levels

1. Compare the last nonzero receipt and issue dates in the source system with the warehouse extract. Check whether balances were carried forward after January 2014.
2. For consecutive dates, reconcile the previous balance plus receipts less issues to the closing balance. Inspect adjustments and posting dates for the priority keys. Keep gaps separate.
3. Recalculate 30- and 90-day cover at the last verified active cutoff and disclose that date. Check lead times, open orders and backorders before using the results to set replenishment thresholds.

[Review priorities](reports/tables/17_negative_priority.csv) · [Daily analysis](scripts/17_inventory.py) · [SQL Server cross-check](sql/17_inventory.sql)

### Stage 18 — Financial Performance & Profitability Analysis

**USD sales grew 9.23%, but operating profit fell 1.89%.** In the last reporting block, higher sales generated an extra $1.31 million of gross profit. Operating expenses rose by $1.43 million, leaving operating profit $118,698 lower. Salaries accounted for $722,414 of the expense increase and commissions for another $195,727.

![USD financial dashboard comparing profits, costs and margins](assets/figures/18_dashboard.png)

#### What changed in the five USD organizations?

The income statement is reconstructed for nine observed organizations across four recorded currency groups. The following comparison keeps the same five USD organizations and separates reporting blocks from calendar years.

| USD millions except ratios | Block 1 | Block 2 | Block 3 | Change, block 2 → 3 |
|---|---:|---:|---:|---:|
| Net sales | 16.100 | 23.193 | 25.334 | +9.23% |
| Cost of sales | 5.385 | 7.011 | 7.840 | +11.83% |
| Gross profit | 10.714 | 16.182 | 17.494 | +8.10% |
| Operating expenses | 6.429 | 9.901 | 11.331 | +14.44% |
| Operating profit | 4.285 | 6.281 | 6.162 | −1.89% |
| Net income | 3.250 | 4.607 | 4.753 | +3.17% |
| Gross margin | 66.55% | 69.77% | 69.05% | −0.72 pp |
| Operating expenses / net sales | 39.93% | 42.69% | 44.73% | +2.04 pp |
| Operating margin | 26.62% | 27.08% | 24.32% | −2.76 pp |
| Net margin | 20.19% | 19.86% | 18.76% | −1.10 pp |

The operating margin lost 2.76 percentage points between blocks 2 and 3. Gross margin fell 0.72 points and the expense ratio rose 2.04 points. Net income still grew 3.17% as recorded taxes fell by $262,917 and other income net of expenses rose by $2,000. The tax change explains why net income and operating profit moved in opposite directions.

The operating profit bridge is particularly useful: +2,140,646 in net sales less 829,479 in additional cost of sales produces +1,311,167 in gross profit. Subtract the 1,429,865.20 increase in operating expenses and the result is **−118,698.20 USD**. The principal issue is therefore expense growth relative to sales growth, compounded by lower gross margin. Higher net income does not establish improved operating efficiency, and the income statement alone cannot establish cash-flow performance.

#### Where to investigate

Department keys 1 and 6 accounted for $747,784 and $642,895 of the USD operating expense increase. Together they explain 97.26% of the net increase. Start with salary and commission postings in those groups and compare staffing and cost allocations across blocks. Departments and account categories are two views of the same spending.

Salaries accounted for 67.35% of block 3 USD operating expenses (7.631 million). Commissions (7.64%), payroll taxes (6.98%) and employee benefits (5.18%) are the next large cost groups; telephone represents 2.26%. The salary and commission increases together account for about 64.2% of the net expense increase. These figures support a focused cost review rather than indiscriminate reductions.

| USD organization key | Block 3 operating profit | Block 3 operating margin | Profit change vs. block 2 |
|---|---:|---:|---:|
| 7 | 3,150,537 | 38.5% | +182,585 |
| 4 | 1,584,441 | 27.9% | +838,538 |
| 5 | 1,343,568 | 28.4% | −574,435 |
| 3 | 146,643 | 3.8% | −557,124 |
| 6 | −62,960 | −2.2% | −8,262 |

Organization 7 contributed about 51% of USD operating profit. Organization 4 made the largest positive contribution to the change, partly offsetting deterioration at organizations 5 and 3. Organization 6 had a second consecutive operating loss. Check its functional responsibilities and department-level allocations before interpreting the result as local management performance.

![Organization operating margins and USD expense composition](assets/figures/18_organizations.png)

#### How did the currency groups differ?

| Block 3 | Organizations | Net sales | Operating profit | Operating margin | Block 2 margin |
|---|---:|---:|---:|---:|---:|
| USD | 5 | 25,333,751 | 6,162,229 | 24.32% | 27.08% |
| CAD | 1 | 10,504,773 | 3,514,255 | 33.45% | 37.50% |
| EUR | 2 | 6,664,646 | 1,680,557 | 25.22% | 8.94% |
| AUD | 1 | 3,377,807 | 128,883 | 3.82% | Unavailable |

CAD gross profit increased by only 7,506 while operating expenses increased by 357,632. Its operating margin fell 4.05 percentage points. EUR operating margin rose 16.28 percentage points from a much smaller earlier revenue base. AUD has one block of history. Its first posting combined net sales of 52,336 with an operating loss of 192,551 (−367.91% operating margin), so the very low starting margin deserves a separate check. USD and CAD show 36 regular postings, EUR 24 and AUD 12. The absence of earlier EUR or AUD postings is a coverage limitation, not zero revenue.

The trend chart shows that gross margins are generally more stable than operating and net margins. EUR and AUD display pronounced loss-making postings; these can reflect cost timing and small sales denominators. Review large expense entries and the posting calendar before interpreting recurring seasonality. Margin ratios are calculated within each currency group; amounts are never added across currencies.

![Margins by regular posting sequence for each currency](assets/figures/18_trend.png)

#### Did operating profit meet budget?

Only 4,846 rows match a budget on date, organization, department, account and currency. All fall between 29 December 2010 and 29 November 2011. Comparing the matched lines avoids treating missing budgets as zero.

| Matched lines | Rows | Actual operating profit | Budget | Actual − budget | Attainment | Margin gap |
|---|---:|---:|---:|---:|---:|---:|
| USD | 4,034 | 4,300,199 | 5,583,900 | −1,283,701 | 77.01% | −4.69 pp |
| CAD | 812 | 1,792,945 | 2,713,850 | −920,905 | 66.07% | −11.23 pp |

The signed operating profit variance decomposes as follows (amounts in the currency of each row):

| Currency | Net sales impact | Cost of sales impact | Operating expense impact | Total profit gap |
|---|---:|---:|---:|---:|
| USD | −1,686,038.00 | +551,574.00 | −149,237.00 | −1,283,701.00 |
| CAD | −653,785.57 | +406,219.42 | −673,338.70 | −920,904.85 |

The USD shortfall is primarily associated with lower-than-budget net sales. Its matched operating margin was 26.71% versus a 31.40% budget. CAD's expense overrun slightly exceeded its sales shortfall; matched operating margin was 31.33% against a 42.56% budget. Lower cost of sales offsets part of each shortfall arithmetically, but does not establish procurement savings independently of sales volume or mix. No EUR or AUD budget appears in the extract. These comparisons concern the first budget-covered period only, not the latest block.

![Operating profit differences on matched budget lines](assets/figures/18_budget.png)

The complete first block also contains 185 USD and 37 CAD operating entries outside the matched comparison, including closing entries. These lower operating profit by 15,120.50 and 3,031.69 respectively. This reconciles the matched results with the full statement.

#### Reporting basis and checks

- The supplied finance extract contains 34,563 grouped actual rows and 4,846 corresponding budget values, covering nine organizations and four currency keys. It has one row per posting date, organization, department, account and organization currency; the SQL extract pivots Actual and Budget into separate columns. DimAccount supplies the hierarchy. Organization and department labels use numeric keys. Each currency stays separate. Intercompany sales remain included, so the figures describe recorded activity before consolidation.
- The 36 dates with trade sales include multiple postings in some calendar months. Each analytical block groups 12 consecutive regular dates and the closing entries that follow. Block 1 spans 29 Dec 2010 through 28 Dec 2011, block 2 spans 29 Dec 2011 through 27 Dec 2012, and block 3 spans 28 Dec 2012 through 28 Dec 2013. These are analytical cutoffs. The trend chart shows regular dates only.
- Each posted leaf inherits the signs along its path to Net Income (47). Trade and intercompany sales less returns and discounts give net sales. Subtract standard cost and cost variances for gross profit, then operating expenses for operating profit. Add net other income and deduct taxes for net income. Ratios divide totals by positive net sales. Balance sheet and statistical entries stay outside the statement.
- Cumulative net income agreed with Current Retained Earnings (46) at all **276 organization-date checks** to four decimal places. Closing adjustments offset in net income but affect operating expenses. The budget analysis stops at operating profit because the budget does not cover the full income statement.
- The supplied gzip files were reprocessed using the Stage 18 Python scripts; the 14 regenerated CSV outputs match the previously generated reports, and the reconciliation check passes. The four figures agree with the reported results. The submitted SQL query was inspected but was not rerun against the live SQL Server in this review.
- The calculated financial gross profit is distinct from product gross profit in the sales facts. Do not combine these measures without a reconciliation of definitions, periods, intercompany activity and currency. No ROA, ROE, liquidity or cash-flow ratios are inferred from the operating statement.

#### Management recommendations

| Priority | Investigation or action | KPI to monitor |
|:--|:--|:--|
| 1 | Review departments 1 and 6, starting with salary, commission and staffing allocations. Separate recurring expenses from closing entries and confirm the business drivers before changing spending. | Operating expenses / net sales; expense change by department |
| 2 | Investigate the profit declines at USD organizations 3 and 5, and the recurring operating loss at organization 6. Compare account-level cost allocations with organizations 4 and 7. | Operating profit; operating margin by organization |
| 3 | Investigate USD sales shortfalls and CAD expense overruns separately. Extend budget coverage before comparing later blocks or additional currency groups. | Actual vs. budget profit; signed variance; matched-line coverage |
| 4 | Monitor EUR and AUD posting-level margins, validate small revenue denominators and separate closing adjustments from regular activity. | Gross, operating and net margins by posting date; coverage |
| 5 | Establish an executive KPI layer that preserves currency, fact-table grain and reporting-period filters. Validate semantic-model measures against the Python and SQL reference outputs. | Reconciliation status; comparable period and budget coverage |

**Management conclusion:** the USD group is expanding recorded sales, but operating expenses are absorbing the additional gross profit. Prioritize sustainable operating profitability and coverage-aware budget control rather than evaluating success by sales growth or net income alone.

[Statements](reports/tables/18_statements.csv) · [Organizations](reports/tables/18_organizations.csv) · [Department detail](reports/tables/18_department_detail.csv) · [Budget drivers](reports/tables/18_budget_drivers.csv) · [Earnings reconciliation](reports/tables/18_earnings_check.csv) · [Posting calendar](reports/tables/18_calendar.csv)

### Stage 19 — Executive KPI & Business Performance Dashboard

**The first pricing review should focus on reseller bikes.** Resellers generated 80.94% of recorded USD net sales but only 8.54% of product gross profit. Within that channel, bikes lost **USD 505,848** on USD 48.03M in sales. The combined bike total hides this loss because online bikes earned USD 5.35M in product gross profit.

[Power BI project](powerbi/EnterpriseBI.pbip) · [Offline dashboard](powerbi/preview/ExecutiveDashboard.html) · [Setup and definitions](docs/19_executive_dashboard.md) · [تحلیل فارسی](docs/19_executive_analysis_fa.md) · [DAX measures](powerbi/19_measures.dax)

#### 1. Executive overview

The shared window runs from **29 December 2010 to 29 November 2013**. The first, second and fourth pages use transactions recorded under USD key 100 without currency conversion. The trend chart uses only complete months from January 2011 through October 2013. The cards include the partial endpoints.

| Channel | Net sales (USD) | Sales share | Product gross profit (USD) | Profit share | Gross margin | Orders | Units |
|:--|--:|--:|--:|--:|--:|--:|--:|
| Internet | 13,596,561.01 | 19.06% | 5,616,389.78 | 91.46% | 41.31% | 12,754 | 28,264 |
| Reseller | 57,724,791.47 | 80.94% | 524,151.48 | 8.54% | 0.91% | 2,628 | 145,024 |
| **Total** | **71,321,352.48** | **100%** | **6,140,541.27** | **100%** | **8.61%** | **15,382** | **173,288** |

Totals use unrounded amounts, so displayed components can differ by one cent. Product gross profit deducts product costs only. Dividing total gross profit by total net sales gives the weighted margin. An online order earned **USD 440.36** on average, compared with **USD 199.45** for a reseller order.

![Executive overview with monthly net sales and product gross profit by channel](assets/figures/19_overview.png)

To check whether reseller growth improved profitability, select **Reseller** and compare **January–October 2012** with **January–October 2013** in the [offline dashboard](powerbi/preview/ExecutiveDashboard.html). Net sales rose 12.42%, from USD 17.74M to USD 19.94M. Product gross profit fell from USD 730,675 to a loss of USD 207,174. Margin moved from 4.12% to −1.04%. A sales target alone would have rewarded growth through a loss-making period.

#### 2. Commercial performance

Across both channels, each unit generated **USD 411.58** in net sales and each distinct channel order earned **USD 399.20** in product gross profit. Discounts represented 0.48% of sales before discounts.

| Category | Net sales (USD M) | Product gross profit (USD M) | Gross margin |
|:--|--:|--:|--:|
| Bikes | 61.14 | 4.84 | 7.92% |
| Components | 8.21 | 0.75 | 9.14% |
| Clothing | 1.30 | 0.23 | 17.45% |
| Accessories | 0.67 | 0.32 | 48.03% |

Bikes supplied **85.73% of net sales**. Accessories earned more gross profit than clothing on roughly half the sales. Test accessory offers with online bike orders and measure incremental profit per order after the offer cost. The category margin alone cannot predict customer response.

<details>
<summary>View sales and product profit by category</summary>

![Commercial dashboard comparing category sales and product gross profit](assets/figures/19_commercial.png)

</details>

#### 3. Customer performance

Across all recorded currencies and the full history of each channel, **7,470 of 19,119 channel buyers** ordered more than once. The geographic page counts 10,551 active buyers because it uses the shorter shared window and USD transactions only.

| Channel | Observed buyers | Repeat buyers | Full-history repeat rate | Second order within 180 days |
|:--|--:|--:|--:|--:|
| Internet | 18,484 | 6,865 | 37.14% | 1,342 of 12,489 (10.75%) |
| Reseller | 635 | 605 | 95.28% | 376 of 427 (88.06%) |

Only buyers with enough follow-up time enter each purchase window. For online customers, test a post-purchase offer against a control group and track 180-day repeat purchasing and profit per eligible buyer. For resellers, review account margins alongside reorders. In the USD recency, frequency and monetary value (RFM) analysis, the **High Value** reseller group lost USD 380,879 in product gross profit despite USD 12.06M in sales. The combined segment chart hides that loss behind profitable online profiles.

<details>
<summary>View eligible repeat rates and USD profit by RFM segment</summary>

![Customer dashboard with second-purchase windows and RFM product gross profit](assets/figures/19_customers.png)

</details>

#### 4. Geographic performance

The United States accounted for **USD 62.33M (87.39%)** of shared-period USD sales and 67.77% of gross profit. Its Southwest territory led sales at USD 23.78M with a 9.19% margin. The Northeast earned a 1.15% margin on USD 6.94M. Check channel mix and product costs before attributing the difference to local performance.

The United Kingdom led the displayed margin ranking at **53.03%**, based on only **three orders totaling USD 206.93**. Review order count and profit dollars beside the percentage. Geography follows the recorded transaction territory. Sales under other currency keys fall outside this view.

<details>
<summary>View country sales and territory margins</summary>

![Geographic dashboard showing USD sales by country alongside territory margins](assets/figures/19_geo.png)

</details>

#### 5. Financial performance

The five USD organizations reported **USD 25.33M in financial net sales**, **USD 6.16M in operating profit** and **USD 4.75M in net income** in Block 3 (28 December 2012 to 28 December 2013). These accounts include intercompany postings and closing adjustments. Keep them separate from transaction sales and product gross profit.

| USD financial measure | Block 2 | Block 3 | Change |
|:--|--:|--:|--:|
| Net sales | 23.19M | 25.33M | +9.23% |
| Gross profit | 16.18M | 17.49M | +1.31M |
| Operating expenses | 9.90M | 11.33M | +1.43M |
| Operating profit | 6.28M | 6.16M | −1.89% |
| Operating margin | 27.08% | 24.32% | −2.76 percentage points |
| Net margin | 19.86% | 18.76% | −1.10 percentage points |

Operating expenses grew **USD 118,698** more than gross profit. Corporate and Research and Development together accounted for 97.26% of the expense increase. Review these departments' allocations first. Southwest earned USD 3.15M in operating profit, while Southeast recorded a USD 62,960 operating loss. Check the overhead each division carries before comparing managers.

<details>
<summary>View posting-block margins and divisional operating profit</summary>

![Financial dashboard showing the operating margin decline and Southeast operating loss](assets/figures/19_finance.png)

</details>

#### 6. Budget and targets

**Budget.** On matched finance lines from 29 December 2010 to 29 November 2011, actual USD operating profit of **4,300,199** reached **77.01%** of the **5,583,900** budget. This comparison covers an earlier period than Block 3.

| Source of variance | Effect on operating profit (USD) |
|:--|--:|
| Lower net sales | −1,686,038 |
| Lower cost of sales | +551,574 |
| Higher operating expenses | −149,237 |
| **Actual less budget** | **−1,283,701** |

Lower cost of sales offset about one-third of the revenue shortfall. Investigate the sales gap before assigning the entire variance to spending. The separate CAD gap was −920,904.85 CAD. AUD and EUR had no comparable budget lines.

**Reseller quotas.** Under the same-currency assumption, 22 of 72 eligible USD employee-quarter groups met their targets. Across currency groups, 35 of 106 did so. The quarterly chart divides summed actual sales by summed quotas within USD. That ratio fell from 103.32% in 2013 Q2 to 79.42% in Q3. The count of groups meeting quota answers a different question. Confirm the currency and treatment of repeated quotas before using either measure in employee evaluation.

<details>
<summary>View the budget variance and quarterly quota scenario</summary>

![Budget dashboard separating signed profit effects from conditional quota attainment](assets/figures/19_budget.png)

</details>

#### 7. Inventory performance

All **606** product keys had positive balances on 30 June 2014. The full history contains **3,319 negative records** across 115 keys, or 0.4275% of 776,286 observations. The first 23 keys account for **80.08%** of those negative records. Start with keys 477 and 480, which account for 700 records together. Reconcile receipt dates, issue dates and adjustments before classifying any event as a stockout.

The final 90 days show no recorded outbound units. Median unit turns were **0.00** and days of cover were **undefined** because the outbound rate was zero. Confirm the movement feed is complete before setting replenishment levels.

<details>
<summary>View inventory movements and recurring negative balances</summary>

![Inventory dashboard showing the final period without movements and the ten most frequent exceptions](assets/figures/19_inventory.png)

</details>

#### 8. Forecasting and pricing

The historical backtest measured one-month unit forecast error over four held-out months per channel. Weighted absolute percentage error (WAPE) divides the sum of absolute errors by the sum of actual units. Lower values indicate smaller errors.

| Channel | Selected method | Test months | Unit WAPE | Three-month planning window |
|:--|:--|:--|--:|:--|
| Internet | Previous month | Sep–Dec 2013 | 6.32% | Jan–Mar 2014 |
| Reseller | Seasonal autoregression | Jul–Oct 2013 | 15.81% | Nov 2013–Jan 2014 |

The higher reseller error warrants a wider range of volume assumptions. The two forecast paths share only January 2014. Recheck accuracy as new observations arrive before relying on the point estimates.

For the ten USD reseller candidates, **eight reach break-even** under the tested price limits. The sum of the minimum modeled gains per SKU is **USD 466,218.63** with net price increases up to 5% and volume declines from 0% to 20%. The model assumes independent volume changes and no substitution. The projected gain is separate from recorded earnings. Start a controlled test with `BK-R89B-44` and `BK-R89B-48`. Review costs separately for `BK-R79Y-48` and `BK-R79Y-40`, which remain below break-even.

<details>
<summary>View historical unit forecasts and modeled pricing gains</summary>

![Planning dashboard with channel-specific forecast dates and ten USD price test candidates](assets/figures/19_planning.png)

</details>

#### Management priorities

| Priority | Owner | Decision and measure |
|:--|:--|:--|
| 1 | Commercial and pricing | Test the two leading bike SKUs with comparable accounts. Expand only if gross profit rises after accounting for lost units and changes to other purchases. |
| 2 | Customer marketing | Compare incremental 180-day profit per eligible buyer against a holdout group before expanding the online offer. |
| 3 | Finance | Reconcile Corporate and R&D costs to headcount and allocations. Track operating expense growth alongside gross profit growth. |
| 4 | Sales operations and inventory control | Resolve quota currency and review the 23 recurring inventory keys. Track unresolved records before using these figures for compensation or replenishment. |

#### Model and verification

The Power BI project contains **8 pages, 94 visual definitions, 21 import tables, 74 DAX measures and 18 single-direction relationships**. Sales retains one row per order line. Each other fact table keeps its own reporting period and level of detail. Currency filters apply to compatible measures. The figures above are independent Python exports.

The saved reports show all [29 data checks](powerbi/data/Validation.csv), [165 offline model checks](reports/tables/19_model_quality.csv), [108 schema checks](reports/tables/19_schema_validation.json) and [85 browser checks](reports/tables/19_browser_checks.csv) passed. Browser checks included 63 currency, channel and period combinations at desktop and mobile widths. **Native Power BI Desktop refresh and DAX execution remain unverified.** Open the project, select **Refresh**, then run the [15 acceptance checks](powerbi/19_acceptance.dax) in DAX query view.

### Stage 20 — Business Insights & Strategic Recommendations

[Executive report](reports/20_executive_report.md) · [تحلیل فارسی](docs/20_strategy_fa.md) · [Interactive scenarios](reports/20_strategy.html) · [Methods and sources](docs/20_business_insights.md) · [Validation](reports/tables/20_validation.csv)

**Resellers generated 74.75% of recorded USD sales in January–October 2013 and lost $207,174 on the products they sold.** The first pricing test should focus on two bike SKUs. In parallel, Inventory Control should verify the movement history before changing replenishment rules.

#### 01 · Where did the extra profit come from?

The comparison covers January through October in both years. It includes sales recorded in USD under currency key 100, with no currency conversion. Product gross profit deducts product costs and excludes operating expenses.

![Sales rose 33.97% and product gross profit rose 60.31% across the two channels](assets/figures/20_scorecard.png)

| [Performance measure](reports/tables/20_scorecard.csv) | Jan–Oct 2012 | Jan–Oct 2013 | Change |
|:--|--:|--:|--:|
| Net sales | $19.91M | $26.67M | +33.97% |
| Product gross profit | $1,626,108 | $2,606,829 | +$980,721 |
| Gross margin | 8.17% | 9.77% | +1.61 pp |
| Internet product gross profit | $895,433 | $2,814,002 | +$1,918,569 |
| Reseller product gross profit | $730,675 | −$207,174 | −$937,849 |

Changes use unrounded values. Rounding each row separately can cause a one-dollar difference in the totals. Margin changes are in percentage points (pp).

The reseller decline absorbed **48.88% of the online profit gain**. Reseller sales grew by $2.20M while product costs rose by $3.14M. That pushed the channel margin from 4.12% to −1.04% despite 12.42% sales growth.

Online orders rose from 1,241 to 9,048, while average gross profit per order fell from $721.54 to $311.01. The [channel comparison](reports/tables/20_growth.csv) shows why a campaign that wins more orders can still disappoint. Check how much profit remains per acquired buyer after marketing and delivery costs before increasing spend.

#### 02 · Where should the next sales test run?

The US Northwest illustrates the risk of allocating budget by revenue growth alone. Online sales increased by **$1.05M** and product gross profit rose **$448,518**. Resellers added **$1.91M** in sales in the same territory, yet their gross profit fell **$201,437**. France showed a similar split, with reseller sales up $1.49M and gross profit down $105,406.

![Sales and gross profit changes by territory and channel, with opposite profit trends in the Northwest](assets/figures/20_opportunity.png)

The **US Southwest** had the largest online profit gain among the [eligible territories](reports/tables/20_territory.csv), up $809,065 on $1.93M of additional sales. Test a limited increase in acquisition spend there against comparable areas. Measure the change in contribution across both channels to catch purchases that merely shifted online. The chart includes only channel and territory combinations with sales in all ten months of both periods. It shows historical performance and cannot establish untapped demand.

#### 03 · Which products took resellers below break-even?

Bike sales grew by $1.68M, but their product costs rose by $2.45M. Bikes went from **$257,031 in gross profit to a $520,605 loss**. The resulting $777,636 decline explains **82.92%** of the reseller channel's net deterioration.

![Reseller gross profit moves from a $730,675 profit to a $207,174 loss as bike costs outpace sales](assets/figures/20_profit_bridge.png)

[Components and clothing](reports/tables/20_categories.csv) remained profitable, although their gross profit fell by $147,043 and $59,870 respectively. Accessories offset $46,700 of the decline. Start with bike prices and unit costs. Review the product mix and supplier terms for components separately.

Across the longer shared period from 29 December 2010 to 29 November 2013, [84 of 86 loss-making USD reseller SKUs](reports/tables/20_losses.csv) would still have lost money if all recorded discounts had been removed at unchanged quantities and costs. A blanket discount cut would leave most of the problem unresolved.

#### 04 · When should a second purchase be expected?

Among buyers with at least 180 days of follow-up, **1,342 of 12,489 online customers (10.75%)** and **376 of 427 reseller accounts (88.06%)** placed a second order. The [purchase histories](reports/tables/20_retention.csv) cover all recorded currencies. Each window has its own eligible buyers.

![Second purchases at 30, 60, 90, 180 and 365 days for eligible internet customers and reseller accounts](assets/figures/20_retention.png)

Only 3.26% of eligible resellers reordered within 90 days. A 90-day inactivity rule could flag many accounts before their usual reorder date. Subtracting the 90-day rate from the 180-day rate would mix different populations. For online customers, randomize follow-up after the first order and compare profit per eligible buyer after contact costs. Keep the control group intact through day 180.

**A separate checkout test** could address smaller online baskets. Of 4,050 online USD bike orders in January–October 2013, 971 had no accessories. At an assumed cost of $0.50 on every bike order, the share with accessories would need to rise from 76.02% to about **78.13%** to cover the cost. A one-point increase would lose $1,064 and a three-point increase would add $857. The [calculation](reports/tables/20_attachment_cases.csv) assumes that additional accessory baskets earn the historical average. Track checkout completion alongside basket profit.

#### 05 · Why did operating margin fall?

The finance comparison covers five USD organizations. Block 2 ran from 29 December 2011 to 27 December 2012 and Block 3 from 28 December 2012 to 28 December 2013. These totals include closing adjustments and intercompany activity. They cover different dates and accounts from the sales scorecard.

[Financial gross profit](reports/tables/20_finance.csv) rose $1.31M and operating expenses rose $1.43M. The difference reduced operating profit by **$118,698**. Operating margin fell from **27.08% to 24.32%**.

![Corporate expenses rose $747,784 and Research and Development expenses rose $642,895](assets/figures/20_costs.png)

[Corporate and R&D](reports/tables/20_costs.csv) accounted for **97.26% of the net expense increase**. Finance should separate changes in staffing and project activity from reallocations and one-time entries. A [2% reduction](reports/tables/20_cost_cases.csv) in their combined Block 3 expense base would save about $199,829 at unchanged sales and gross profit. Operating margin would reach 25.11%, still below Block 2. Verify which costs are controllable and what the change would mean for service and delivery.

#### 06 · Which risks need management attention?

Losses on bikes and growth that erodes profit both score **20 out of 25**. The [risk register](reports/tables/20_risks.csv) multiplies proposed severity and exposure ratings on a 1–5 scale. Exposure describes how widely an issue affects the business. The scores do not estimate loss probabilities.

![Risk ratings for eight issues, led by bike losses and growth that reduces profit](assets/figures/20_risk_heatmap.png)

- **Inventory movements (16).** Just [23 product keys](reports/tables/20_inventory_review.csv) account for 2,658 of 3,319 negative balance records (80.08%). Start with keys 477 and 480. All 606 balances were positive on 30 June 2014, but the preceding 90 days had no recorded outbound units. Verify the feed before estimating days of cover. A recurring negative balance alone cannot establish a stockout.
- **Sales quotas (12).** Confirm currency, duplicate targets and eligible employee-quarters before using [conditional attainment](reports/tables/20_quota.csv) to rank employees or award incentives.
- **Forecast error (9).** One-month unit forecast WAPE was 6.32% online and 15.81% for resellers across four held-out months per channel. Repeat the [backtests](reports/tables/20_forecast.csv) against a previous-month baseline and monitor systematic overestimation before making purchasing commitments.

#### 07 · How much could a price change recover?

The pricing exercise uses ten loss-making reseller bikes over the longer shared USD period. For each SKU, the model raises the net unit price toward a 5% gross margin and caps the increase at 5%. Unit costs stay fixed. Eight bikes cover cost under the modeled prices.

![Ten-bike price simulation comparing the least favorable case for each bike with uniform volume declines](assets/figures/20_pricing_scenarios.png)

| [Volume assumption for the ten bikes](reports/tables/20_pricing_cases.csv) | Resulting gross profit | Change from recorded profit |
|:--|--:|--:|
| Recorded prices and quantities | −$381,098 | — |
| New prices, unchanged volume | $122,677 | +$503,775 |
| 5% decline on every bike | $116,543 | +$497,641 |
| 10% decline on every bike | $110,409 | +$491,507 |
| 20% decline on every bike | $98,142 | +$479,240 |
| Least favorable tested volume for each bike | **$85,121** | **+$466,219** |

The last row produces a lower profit than a uniform 20% decline because selling fewer units reduces losses on the two bikes still below cost. The model assigns those two bikes unchanged volume and the eight profitable bikes a 20% decline. **$466,219 is the improvement from the recorded loss. The resulting profit is $85,121.**

Start with [BK-R89B-44 and BK-R89B-48](reports/tables/20_pilot.csv). Together they account for $126,675 of the modeled improvement in the last row. Review costs and contract terms for BK-R79Y-48 and BK-R79Y-40, which remain below cost. The scenarios exclude product substitution and pilot expenses. The pricing, checkout and finance scenarios use different populations and periods, so their gains should be evaluated separately.

#### 08 · What should start first?

The proposed priority score gives twice the weight to impact and then subtracts effort. The [eight actions](reports/tables/20_actions.csv) use 1–5 ratings for both inputs. Pricing and the inventory audit tie at **7** for different reasons. Pricing has greater potential impact, while the inventory check needs less effort and can prevent decisions based on incomplete records.

![Proposed impact and effort scores for all eight initiatives](assets/figures/20_impact_effort.png)

Start both in parallel. Finance and Sales Operations can then review costs and quota controls (6 each). Territory tests (5), repeat purchase and checkout experiments (4 each) and forecast review (3) follow. Confirm staffing and contract constraints with each owner before committing resources.

#### 09 · What decision should each team make by day 90?

![Eight teams and their proposed milestones for days 30, 60 and 90](assets/figures/20_roadmap.png)

| Milestone | Work and decision |
|:--|:--|
| Day 30 | Pricing verifies product versions, costs and account terms. Inventory checks the movement feed. Finance and Sales Operations reconcile allocations and quota units. Agree on comparison groups and success measures before launch. |
| Day 60 | Test both bike prices against comparable reseller accounts. Review all 23 inventory keys. Track regional offers, checkout completion and customer outreach separately to avoid overlapping tests. |
| Day 90 | Expand pricing only if total account profit improves after pilot costs and substitution. Expand regional and checkout offers only if incremental contribution is positive and service holds up. Keep rankings on hold if quota units remain unresolved. |
| Day 180 | Complete the retention comparison. Use incremental profit per eligible buyer and the second-order rate to decide whether to continue outreach. |

**Recommendation.** Approve the two-bike trial and the inventory audit. Revisit broader price changes and acquisition spending when the pilots show how much profit remains after costs.

The Stage 20 workflow produced 26 CSVs and nine PNGs from both the Stage 19 tables and the packaged snapshot. [All 84 historical checks passed](reports/tables/20_validation.csv). These checks cover the calculations and outputs. The proposed interventions still require field tests.

## Business questions

| Reporting area | Question |
|:--|:--|
| Executive reporting | How are sales, gross profit and margin changing over comparable reporting periods? |
| Sales performance | Which territories, channels and products contribute to revenue and gross profit? |
| Customer analysis | Which customer segments and markets contribute most to internet sales? |
| Sales targets | Which employees and periods fall short of the recorded quota? |
| Financial reporting | How do actual amounts compare with the available budget or forecast scenarios? |
| Inventory | How do stock balances, receipts and issues vary across products and dates? |
| Currency | Can monetary amounts be reported on a consistent currency basis? |
| KPI governance | Do SQL results and Power BI measures reconcile under equivalent filters? |

### Business implications of inspection, preparation and validation

| Observation | Reporting implication |
|:--|:--|
| Two sales facts contain 121,253 lines in total. | Compare channels at the same grain; count orders separately from lines and confirm the currency basis. |
| Quota records are much fewer than reseller sales lines. | Aggregate actual sales to the employee-period grain before comparing targets. |
| FactFinance contains accounts, organizations, departments and scenarios. | Establish account hierarchy and scenario definitions before calculating budget variance. |
| Inventory dominates the number of records. | Keep an inventory snapshot or movement model separate from transaction-level sales. |
| 209 product records have blank subcategory keys. | Preserve unclassified records in product rollups and measure their sales coverage. |
| Product dimension prices and costs can be incomplete. | Prefer validated transaction-level sales and cost fields for historical margin calculations. |
| The internet sales references are entirely blank. | Treat these as unavailable channel-specific fields rather than discarding sales records. |
| Customer name and address attributes account for many empty values. | Retain source records while limiting the reporting model to useful analytical attributes. |
| Currency rate records are populated. | Check exchange-rate coverage, currency direction and whether reported amounts already use a common currency before conversion. |
| Sales channels have different last order dates. | Compare equivalent observed calendar periods and explicitly disclose coverage limits rather than unrestricted channel totals. |
| Quota dates finish earlier than reseller sales dates. | Establish compatible employee-quarter coverage before reporting target attainment; do not treat unavailable targets as zero. |
| All 21 tables passed conversion, with 24 money columns preserving exact decimal representations. | Use the logical schema when loading SQL Server and reconcile financial formulas separately. |
| The calendar extends beyond the observed facts. | Distinguish dates without source coverage from genuine periods with zero business activity. |
| All checked reporting keys and in-scope relationships passed. | Build separate fact grains with shared dimensions; preserve optional classifications and hierarchy roots. |
| Product effective-date intervals are reversed in the initial audit. | Do not use these intervals for an as-of or historical dimension join unless the invalid source intervals are resolved or excluded by a documented policy. |
| Repeated employee-quarter quota grains affect 20 records. | Clarify retained quota versions or additive targets before reporting attainment. |
| Negative units balance affects 0.43% of inventory records. | Flag and interpret the records instead of discarding them or assigning a zero balance. |

Stages 01–11 establish the baseline for sales, profitability, segmentation and repeat purchasing. Stage 12 compares these measures across sales territories and buyer locations. Stage 13 separates the effects of volume, mix, price, discounts and product cost across channels. Stage 16 adds conditional quota comparisons and signed budget gaps. Consolidated currency totals and stockout events remain outside these results.

## Definitions and limitations

- **Source scope:** the reports cover 21 selected AdventureWorksDW tables. They do not represent every available file in the Microsoft dataset.
- **Record counts:** totals include records from fact and dimension tables at different levels of detail. Sales line counts are not distinct orders; dimension row counts may include historical versions and records without sales.
- **Empty fields:** a blank or whitespace-only raw CSV value is counted as empty. This is not a SQL nullability inventory, nor does the inspection identify every possible missing-value marker or invalid value.
- **Completeness and validity:** stage 02 found no invalid nonblank conversions under the implemented rules. Populated values can still contain duplicate keys, orphan references, out-of-range business values or inconsistent amounts and date sequences. The conversion check does not validate every SQL constraint, text length or numerical business rule.
- **Prepared representations:** money is written as exact four-decimal text and identifiers retain their text form. Gzip CSV files have no intrinsic type schema; the conversion profile must guide downstream parsing. Three binary image columns are excluded, not source records.
- **Preparation reconciliation:** the reports match row and empty-field counts with stage 01; this is profile-level reconciliation rather than an independent byte-level or value-by-value audit of the published files.
- **Sales and profit:** `SalesAmount` and `TotalProductCost` are candidate measures. Revenue definitions, discounts, monetary units and the correct currency basis must be validated before publishing totals. Gross margin is calculated from aggregate profit and aggregate sales, not from an unweighted mean of individual line margins.
- **Order grain:** use the validated sales-order and line identifiers; when unifying channels, retain the channel identifier so orders are not accidentally merged. Stage 05 additionally withholds AOV for a group with partially included or multi-currency orders and reports monetary values by recorded currency key without conversion.
- **Quota grain:** compare employee-period targets with reseller sales aggregated to the same period only after resolving the repeated employee-quarter target combinations. Do not compare all internet and reseller sales directly with employee quotas.
- **Financial data:** use the correct account, scenario, organization, reporting period and currency before comparing amounts. Finance and sales fact values are not automatically additive. Stage 18 uses signed account leaves, keeps organization currencies separate, and includes intercompany activity before consolidation. Financial blocks contain 12 regular postings plus closing adjustments, not necessarily calendar years. Actual versus budget compares only matched eligible lines; unavailable budget values are not treated as zero.
- **Inventory:** `UnitsIn` and `UnitsOut` are movement quantities, while `UnitsBalance` is a balance. Balances should not be summed across dates. Product-date uniqueness passed the initial audit; period coverage, negative balances and stock movement conventions still require interpretation.
- **Historical coverage:** stage 02 reports valid minimum and maximum dates, but not continuous daily or monthly coverage. Different fact grains, unequal end dates, incomplete boundary years and missing periods must be accounted for before comparing performance.
- **Audit scope:** all 39 configured relationships passed, but they are reporting-model assumptions rather than a complete inventory of source SQL constraints. The product profile discrepancy is resolved. The reversed source date intervals remain a configured FAIL and the quota and inventory findings remain REVIEW. The technical load and KPI pass do not change the business-quality status. A pass rate counts configured checks, not clean records.
- **Buyer segmentation:** RFM is relative to each channel/currency population. Repeat purchase rates describe observed history, not cohort retention; relative At Risk and Inactive labels are not verified churn. Buyer-level monetary value is not customer lifetime value. Buyers with multiple recorded keys are counted once per channel for non-monetary behavior, and scored separately by key.
- **Retention:** cohort acquisition means the first observed purchase, not necessarily a customer’s first lifetime purchase. Monthly and fixed-day rates are restricted to eligible observation windows, and denominators may change with follow-up age. Missing months and censored windows are not zero activity. Historical inactivity and reactivation indicators do not establish churn.
- **Geography** — Use transaction territory for sales performance and buyer geography for customer profiles. Match dates and currency filters before comparing markets. A country missing from a currency group may have sales under other keys.
- **Sample data:** AdventureWorks is a fictional business. This project demonstrates a reporting and analysis workflow rather than making claims about a real company's performance.

## Dataset

The source is Microsoft's **AdventureWorksDW** sample data warehouse. This project uses the warehouse CSV package rather than the AdventureWorks OLTP database used in the separate Supply Chain & Inventory Analytics project.

[Download AdventureWorksDW CSV and SQL definitions (ZIP)](https://github.com/Microsoft/sql-server-samples/releases/download/adventureworks/AdventureWorksDW-data-warehouse-install-script.zip) · [Microsoft documentation](https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure) · [Optional SQL Server 2022 warehouse backup](https://github.com/microsoft/sql-server-samples/releases/download/adventureworks/AdventureWorksDW2022.bak)

The CSV package is the source of the reported results. A separately restored backup may have version-dependent differences; it should not be combined with these reports without matching the source population.

| Table group | Expected grain or role |
|:--|:--|
| FactInternetSales, FactResellerSales | Sales order line, separated by channel |
| FactSalesQuota | Employee and quota period |
| FactFinance | Financial entry by period, organization, department, account and scenario |
| FactProductInventory | Product and date |
| FactCurrencyRate | Currency and date |
| DimDate | Calendar date |
| DimProduct, DimProductCategory, DimProductSubcategory | Product attributes and classification hierarchy |
| DimCustomer, DimReseller, DimGeography | Customer, reseller and geographic attributes |
| DimEmployee, DimSalesTerritory | Employee and sales territory attributes |
| DimPromotion, DimCurrency | Sales promotion and currency context |
| DimAccount, DimOrganization, DimDepartmentGroup, DimScenario | Finance reporting hierarchy and scenario context |

### Reporting model

The source is already a dimensional warehouse. The project adapts that warehouse for reporting, checks its relationships, and creates a documented semantic model. The diagram below shows the intended high-level reporting flow, not a validated physical relationship diagram.

```mermaid
flowchart TD
    A["AdventureWorksDW CSV + SQL definitions"] --> B["Source inspection and preparation"]
    B --> C["Dimension and fact reporting tables"]
    C --> D["SQL Server analytics and KPI verification"]
    D --> E["Power BI semantic model · DAX"]
    E --> F["Executive and sales reporting"]
    E --> G["Finance and target reporting"]
    E --> H["Inventory reporting"]
```

The fact tables keep their own grain and share compatible dimensions. Relationship cardinality, referential integrity, the exact date paths and history handling need to be verified before the model is finalized.

## Script guide

| Stage 20 script | Purpose |
|:--|:--|
| [20_run.py](scripts/20_run.py) | Run the four analytical steps in order |
| [20_business_insights.py](scripts/20_business_insights.py) | Build matched comparisons and reconcile product, buyer, expense and stock records |
| [20_strategic_recommendations.py](scripts/20_strategic_recommendations.py) | Calculate decision scenarios, owner plans and risk scores |
| [20_plot_business_insights.py](scripts/20_plot_business_insights.py) | Export nine management figures |
| [20_validate_results.py](scripts/20_validate_results.py) | Check historical controls and decision outputs |
| [20_build_html.py](scripts/20_build_html.py) | Optional publishing step for the bilingual report with Pandoc |

| Stage 19 script | Purpose |
|:--|:--|
| scripts/19_prepare_dashboard.py | Prepare and reconcile 21 model tables |
| scripts/19_build_powerbi.py | Build PBIP, report pages, semantic model, M and DAX files |
| scripts/19_build_preview.py | Build self-contained offline HTML |
| scripts/19_export_figures.py | Render 8 independent executive figures |
| scripts/19_check_dashboard.py | Validate model, payloads, relationships and report bindings |


| Script | What to learn | Input | Result to inspect |
|:--|:--|:--|:--|
| `scripts/01_inspect_dataset.py` | CSV structure, declared column types, row counts, raw-field completeness | CSV source files and `instawdbdw.sql` | Two CSV summaries |
| `scripts/01_plot_dataset_summary.py` | Reading profile reports and presenting coverage and completeness | Stage 01 CSV summaries | Three PNG figures |
| `scripts/02_prepare_source_tables.py` | Data types, date parsing, precise decimal conversion, chunk processing and profile reconciliation | Raw source and stage 01 reports | 21 compressed tables and four CSV reports |
| `scripts/02_plot_preparation_results.py` | Schema profiling, storage comparison and temporal coverage | Stage 01 and stage 02 reports | Three PNG figures |
| `scripts/03_check_data_quality.py` | Reporting keys, relationships, join cardinality, dates and financial rules | Prepared tables and stage 02 reports | Five CSV audit reports |
| `scripts/03_diagnose_quality_findings.py` | Parser comparison, source date tracing, repeated quotas and negative balances | Prepared files and original product CSV (if available) | Four targeted diagnostic CSVs |
| `scripts/03_plot_quality_results.py` | Validation outcomes and exceptions | Stage 03 audit reports | Three PNG figures |
| `scripts/04_load_sql_server.py` | Typed warehouse loading, SQL constraints, indexes, reporting views and source-to-SQL reconciliation | Prepared tables, Stage 02–03 reports, Stage 04 model catalog and SQL files | Six SQL load validation reports |
| `scripts/04_plot_dimensional_model.py` | Dimensional bus matrix | Stage 04 grain and relationship catalogs | Model PNG |
| `scripts/05_develop_business_kpis.py` | SQL aggregation, business measures, comparable date scopes and reconciliation | Deployed warehouse, Stage 04 reports and Stage 05 SQL queries | Nine CSV KPI and readiness reports |
| `scripts/05_plot_kpi_results.py` | Business KPI and coverage visualization | Validated Stage 05 CSV reports | Four PNG figures |
| `scripts/06_analyze_sales_trends.py` | Monthly and yearly SQL aggregation, matched periods, coverage and reconciliation | Stage 05 baseline reports and read-only SQL queries | Eight trend CSV reports |
| `scripts/06_plot_sales_trends.py` | Time-series, annual volume and coverage visualization | Validated Stage 06 reports | Five PNG figures |
| `scripts/07_analyze_growth_seasonality.py` | MoM/YoY, rolling trends, growth drivers, seasonality readiness and margin alerts | Validated Stage 06 CSV reports | Nine analytical CSV reports |
| `scripts/07_plot_growth_seasonality.py` | Growth, trend, seasonal-profile, decomposition and margin visualizations | Validated Stage 07 CSV reports | Six PNG figures |

| `sql/08_product_sales.sql` | Read-only sales-line extraction, surrogate-key joins and exact amount scaling | Deployed SQL warehouse | Product-enriched sales lines |
| `scripts/08_analyze_product_performance.py` | Product grouping, SKU matching, category KPIs, Pareto, ASP decomposition and reconciliation | SQL query and validated Stage 05–07 reports | Twelve CSV reports |
| `scripts/08_plot_product_performance.py` | Product growth, loss analysis and concentration visualization | Validated Stage 08 reports | Five PNG figures |
| `scripts/09_analyze_product_profitability.py` | Profit bridges, cross-channel comparisons, break-even, ABC and scenarios | Stage 06 and 08 CSV reports | Twelve CSV reports |
| `scripts/09_plot_product_profitability.py` | Profit bridge, comparisons and scenario visualization | Validated Stage 09 reports | Five PNG figures |
| `sql/10_customer_sales.sql` and `sql/10_buyer_dimensions.sql` | Read-only extraction, order and buyer grain | Deployed SQL warehouse | Sales lines and buyer master attributes |
| `scripts/10_analyze_customer_segmentation.py` | RFM scoring, segmentation, buyer economics, concentration and reconciliation | SQL queries and Stage 05 reports | Ten CSV reports |
| `scripts/10_plot_customer_segmentation.py` | Buyer segments, score matrix, concentration and demographic profiles | Validated Stage 10 reports | Six PNG figures |
| `sql/11_customer_orders.sql` | Read-only sales-line extraction for activity analysis | Deployed SQL warehouse | Order lines and buyer keys |
| `scripts/11_analyze_customer_retention.py` | Cohorts, fixed-day repeat purchase, lifecycle and reconciliation | SQL query and validated Stage 10 reports | Nine CSV reports |
| `scripts/11_plot_customer_retention.py` | Retention heatmaps, repeat rates and lifecycle figures | Validated Stage 11 reports | Seven PNG figures |
| `sql/12_geographic_sales.sql` | Read-only geographic dimension joins retaining the sales fact grain | Deployed SQL warehouse | Geographic sales lines |
| `scripts/12_analyze_geographic_performance.py` | Regional KPIs, coverage-aware growth, geographic alignment, concentration and buyer profiles | SQL query and validated Stage 05, 06, 10 and 11 reports | Eleven CSV reports |
| `scripts/12_plot_geographic_performance.py` | Geographic activity, profitability, growth, alignment and customer visualizations | Validated Stage 12 reports | Eight PNG figures |
| `scripts/13_analyze_channel_performance.py` | Channel profitability, matched products and scenarios | Eight prior exports and optional warehouse query | 14 CSV files plus one with SQL |
| `scripts/13_plot_channel_performance.py` | Channel comparisons and sensitivity | Validated Stage 13 reports | 12 PNGs plus one with SQL |
| `scripts/14_analyze_pricing.py` | Pricing, discount limits and pilot ranking | Stage 08 and 13 exports | 8 CSV reports |
| `scripts/14_plot_pricing.py` | Price floors and scenario comparisons | Stage 14 reports | 5 PNG figures |
| `scripts/15_sales_forecasting.py` | Expanding-window forecasts | Stage 06 monthly exports | Seven reports |
| `scripts/15_plot_forecasting.py` | Model evaluation and projections | Stage 15 tables | Six PNG figures |
| `scripts/15_test_forecasting.py` | Holdout isolation | Temporary input copies | PASS or assertion |
| `scripts/16_analyze_targets.py` | Reseller activity and budget coverage | Stage 05 and 06 exports | Three CSVs and a dashboard |
| `scripts/16_detail.py` | Employee and finance comparisons | Stage 02, detailed CSVs or SQL Server and policy files | Audit, eligible results and matrix |
| `scripts/16_complete.py` | Sales and budget analysis | Snapshot or matched extracts | CSVs, PNGs and offline dashboard |
| `scripts/16_check_complete.py` | Regression tests | Generated reports | PASS or assertion |
| `scripts/17_inventory.py` | Inventory movement and coverage | Stage 02 or historical summaries | PNGs, tables and daily report when available |
| `scripts/18_finance.py` | Operating statements, ratios, budgets and dashboard | Stage 16 snapshot and DimAccount | 14 tables and four figures |
| `scripts/18_check_finance.py` | Earnings and variance reconciliation | Stage 18 outputs | PASS or assertion |
| `scripts/16_test.py` | Eligibility and variance tests | Temporary synthetic data | PASS or assertion |
| `sql/15_monthly_sales.sql` | Optional source check | Stage 04 sales view | Monthly observations |
| `sql/14_pricing_review.sql` | Optional invoice review | Stage 04 reporting views | Reseller order lines |
| `sql/13_channel_performance.sql` | Read-only transaction and buyer geography query | Stage 04 model | Order lines for geographic analysis |

### Stage 01 — Data understanding output files

| Output | Contents |
|:--|:--|
| [01_table_summary.csv](reports/tables/01_table_summary.csv) | Table names, fact/dimension types, record counts, column counts, empty fields and approximate file sizes |
| [01_column_summary.csv](reports/tables/01_column_summary.csv) | Table and column names, declared SQL type, empty count and empty percentage |

### Stage 01 — Figures

| Figure | Purpose |
|:--|:--|
| [01_fact_table_coverage.png](assets/figures/01_fact_table_coverage.png) | Compare source record volume by fact table |
| [01_empty_field_concentration.png](assets/figures/01_empty_field_concentration.png) | Identify where empty fields are concentrated |
| [01_product_attribute_completeness.png](assets/figures/01_product_attribute_completeness.png) | Compare selected missing product attributes |

### Stage 02 — Data preparation output files

| Output | Contents |
|:--|:--|
| [02_preparation_summary.csv](reports/tables/02_preparation_summary.csv) | Source and prepared counts, image exclusions, file size, validation and publication status |
| [02_conversion_profile.csv](reports/tables/02_conversion_profile.csv) | Source and logical prepared types, per-column missing and populated counts, conversion results |
| [02_conversion_issues.csv](reports/tables/02_conversion_issues.csv) | Conversion, structural and reconciliation issues; header-only in the completed run |
| [02_date_coverage.csv](reports/tables/02_date_coverage.csv) | Minimum and maximum valid dates and field coverage for 21 date attributes |

The 21 prepared `*.csv.gz` files are written to `data/processed/` but are not committed. See [Stage 02 preparation notes](docs/02_data_preparation.md) for conversion policies.

### Stage 02 — Figures

| Figure | Purpose |
|:--|:--|
| [02_storage_reduction.png](assets/figures/02_storage_reduction.png) | Compare source and prepared file volume |
| [02_prepared_data_types.png](assets/figures/02_prepared_data_types.png) | Show the logical type distribution of the 279 retained columns |
| [02_fact_date_coverage.png](assets/figures/02_fact_date_coverage.png) | Compare the six fact-table date bounds and show their common intersection |

### Stage 03 — Data quality output files

| Output | Contents |
|:--|:--|
| [03_quality_summary.csv](reports/tables/03_quality_summary.csv) | Overall status, check totals and relationship risks |
| [03_table_quality.csv](reports/tables/03_table_quality.csv) | Expected vs actual profile, blank count mismatches and duplicate rows |
| [03_key_validation.csv](reports/tables/03_key_validation.csv) | Reporting-key and business-grain uniqueness |
| [03_relationship_validation.csv](reports/tables/03_relationship_validation.csv) | Referential integrity, parent key uniqueness and projected joins |
| [03_business_rule_validation.csv](reports/tables/03_business_rule_validation.csv) | Type, date, monetary, range and hierarchy rules |

These files contain the revised executed audit. See [Stage 03 validation notes](docs/03_data_quality.md) for interpretation.

| Follow-up report | Contents |
|:--|:--|
| [03_product_profile_diagnostics.csv](reports/tables/03_product_profile_diagnostics.csv) | Parser comparison and source completeness |
| [03_product_date_diagnostics.csv](reports/tables/03_product_date_diagnostics.csv) | Original and prepared reversed intervals |
| [03_quota_grain_diagnostics.csv](reports/tables/03_quota_grain_diagnostics.csv) | Repeated employee-quarter quota records |
| [03_inventory_balance_diagnostics.csv](reports/tables/03_inventory_balance_diagnostics.csv) | Historical negative balances by ProductKey |

### Stage 03 — Figures

| Figure | Purpose |
|:--|:--|
| [03_validation_overview.png](assets/figures/03_validation_overview.png) | Audit outcome and success rate by check category |
| [03_referential_integrity.png](assets/figures/03_referential_integrity.png) | Relationship coverage and matched reference counts |
| [03_quality_findings.png](assets/figures/03_quality_findings.png) | Evidence for the four initial exceptions |

### Stage 04 — Model and SQL files

| Output | Purpose |
|:--|:--|
| [04_model_columns.csv](docs/04_model_columns.csv) | SQL target types, columns and nullability |
| [04_model_grains.csv](docs/04_model_grains.csv) | Fact and dimension reporting keys and grain |
| [04_model_relationships.csv](docs/04_model_relationships.csv) | The 39 foreign-key definitions |
| [04_create_tables.sql](sql/04_create_tables.sql) | Create the dw and bi schemas and typed tables |
| [04_create_relationships.sql](sql/04_create_relationships.sql) | Add and validate foreign keys |
| [04_create_indexes.sql](sql/04_create_indexes.sql) | Supporting indexes |
| [04_create_reporting_views.sql](sql/04_create_reporting_views.sql) | Five reporting views |
| [04_validate_warehouse.sql](sql/04_validate_warehouse.sql) | Read-only SQL Client inspection |
| [04_dimensional_bus_matrix.png](assets/figures/04_dimensional_bus_matrix.png) | Designed fact-to-dimension coverage |

The six actual Stage 04 reconciliation reports are available:

| Output | Contents |
|:--|:--|
| [04_sql_load_summary.csv](reports/tables/04_sql_load_summary.csv) | Committed deployment and open findings |
| [04_sql_table_reconciliation.csv](reports/tables/04_sql_table_reconciliation.csv) | Source, prepared and SQL row/NULL counts |
| [04_sql_column_reconciliation.csv](reports/tables/04_sql_column_reconciliation.csv) | Column profile, text-byte and date bounds |
| [04_sql_control_totals.csv](reports/tables/04_sql_control_totals.csv) | Technical numeric reconciliation |
| [04_sql_constraints.csv](reports/tables/04_sql_constraints.csv) | Primary and trusted foreign keys |
| [04_sql_view_validation.csv](reports/tables/04_sql_view_validation.csv) | Reporting-view counts and flagged rows |

### Stage 05 — SQL and analytical output files

The nine read-only queries are in `sql/05_*.sql`. The [KPI guide](docs/05_business_kpis.md) defines their responsibilities and the report schemas.

| Output | Contents |
|:--|:--|
| [05_kpi_summary.csv](reports/tables/05_kpi_summary.csv) | Warehouse scope, totals, readiness and validation status |
| [05_sales_kpis_all_time.csv](reports/tables/05_sales_kpis_all_time.csv) | Full-history channel-currency measures |
| [05_sales_kpis_common_period.csv](reports/tables/05_sales_kpis_common_period.csv) | Comparable-period channel-currency measures |
| [05_sales_order_quality.csv](reports/tables/05_sales_order_quality.csv) | Distinct channel-orders, dates and currency grain |
| [05_currency_rate_coverage.csv](reports/tables/05_currency_rate_coverage.csv) | Rate-key matching and rate signs |
| [05_quota_readiness.csv](reports/tables/05_quota_readiness.csv) | Employee-quarter grain and matched sales activity |
| [05_finance_readiness.csv](reports/tables/05_finance_readiness.csv) | Scenario and organization-currency coverage |
| [05_inventory_kpis.csv](reports/tables/05_inventory_kpis.csv) | Latest snapshot and historical negative balances |
| [05_kpi_validation.csv](reports/tables/05_kpi_validation.csv) | 684 individual SQL and KPI checks |

### Stage 05 — Figures

| Figure | Purpose |
|:--|:--|
| [05_sales_activity.png](assets/figures/05_sales_activity.png) | Compare transaction lines and orders |
| [05_common_period_coverage.png](assets/figures/05_common_period_coverage.png) | Show the shared reporting window |
| [05_sales_margin_common_period.png](assets/figures/05_sales_margin_common_period.png) | Compare recorded product gross margins |
| [05_currency_rate_coverage.png](assets/figures/05_currency_rate_coverage.png) | Document the rate-key coverage |

### Stage 06 — Analytical output files

| Output | Contents |
|:--|:--|
| [06_monthly_sales.csv](reports/tables/06_monthly_sales.csv) | Monthly measures by channel and recorded currency key |
| [06_yearly_sales.csv](reports/tables/06_yearly_sales.csv) | Independently aggregated annual measures by channel and currency key |
| [06_monthly_channel_activity.csv](reports/tables/06_monthly_channel_activity.csv) | Monthly nonmonetary activity and calendar flags |
| [06_yearly_channel_activity.csv](reports/tables/06_yearly_channel_activity.csv) | Annual channel volume and observation coverage |
| [06_comparable_channel_years.csv](reports/tables/06_comparable_channel_years.csv) | Matched-period channel comparisons |
| [06_comparable_currency_years.csv](reports/tables/06_comparable_currency_years.csv) | Matched-period currency-group comparisons and unavailable groups |
| [06_trend_summary.csv](reports/tables/06_trend_summary.csv) | Scope, observed counts and technical status |
| [06_trend_validation.csv](reports/tables/06_trend_validation.csv) | 2,853 individual validation checks |

### Stage 06 — Figures

| Figure | Purpose |
|:--|:--|
| [06_monthly_channel_activity.png](assets/figures/06_monthly_channel_activity.png) | Monthly orders and units by channel |
| [06_monthly_coverage.png](assets/figures/06_monthly_coverage.png) | Observed, unobserved, partial and outside-bound months |
| [06_monthly_recorded_currency.png](assets/figures/06_monthly_recorded_currency.png) | USD-key sales and gross margin |
| [06_yearly_channel_activity.png](assets/figures/06_yearly_channel_activity.png) | Annual units and observed-month counts |
| [06_matched_year_unit_change.png](assets/figures/06_matched_year_unit_change.png) | Unit change within matched calendar periods |

### Stage 07 — Analytical output files

| Output | Contents |
|:--|:--|
| [07_monthly_channel_growth.csv](reports/tables/07_monthly_channel_growth.csv) | Calendar-aware growth and rolling channel activity |
| [07_monthly_currency_growth.csv](reports/tables/07_monthly_currency_growth.csv) | Recorded currency growth, rolling metrics and margin changes |
| [07_growth_drivers.csv](reports/tables/07_growth_drivers.csv) | Matched-period midpoint growth contributions |
| [07_seasonality_profile.csv](reports/tables/07_seasonality_profile.csv) | Year-normalized indices and exploratory median profiles |
| [07_seasonality_readiness.csv](reports/tables/07_seasonality_readiness.csv) | Eligible calendar years and seasonality flags |
| [07_structural_change_candidates.csv](reports/tables/07_structural_change_candidates.csv) | Level-change screening windows and candidate flags |
| [07_margin_alerts.csv](reports/tables/07_margin_alerts.csv) | Negative margin and margin-drop alerts |
| [07_growth_summary.csv](reports/tables/07_growth_summary.csv) | Analysis scope and validation status |
| [07_growth_validation.csv](reports/tables/07_growth_validation.csv) | 465 configured validation checks |

### Stage 07 — Figures

| Figure | Purpose |
|:--|:--|
| [07_monthly_unit_growth.png](assets/figures/07_monthly_unit_growth.png) | Calendar MoM and YoY unit growth |
| [07_rolling_unit_trends.png](assets/figures/07_rolling_unit_trends.png) | Rolling unit activity and strongest upward candidates |
| [07_seasonal_unit_profiles.png](assets/figures/07_seasonal_unit_profiles.png) | Year-normalized monthly unit profiles |
| [07_unit_growth_drivers.png](assets/figures/07_unit_growth_drivers.png) | Order count and basket-size contribution |
| [07_usd_value_drivers.png](assets/figures/07_usd_value_drivers.png) | Unit-volume and average selling price contribution |
| [07_reseller_monthly_margin.png](assets/figures/07_reseller_monthly_margin.png) | Currency-month reseller gross margin heatmap |

### Stage 08 — Analytical output files

| Report | Contents |
|:--|:--|
| [08_product_performance.csv](reports/tables/08_product_performance.csv) | SKU-level sales, costs, margins and ABC classes |
| [08_product_version_performance.csv](reports/tables/08_product_version_performance.csv) | ProductKey-level measures and classifications |
| [08_category_performance.csv](reports/tables/08_category_performance.csv) | Category and subcategory performance |
| [08_product_unit_growth.csv](reports/tables/08_product_unit_growth.csv) | Matched unit changes by SKU |
| [08_category_unit_growth.csv](reports/tables/08_category_unit_growth.csv) | Matched unit changes by category |
| [08_product_currency_growth.csv](reports/tables/08_product_currency_growth.csv) | Matched monetary and unit changes by SKU and currency key |
| [08_category_growth.csv](reports/tables/08_category_growth.csv) | Matched category-level changes by currency key |
| [08_product_mix_detail.csv](reports/tables/08_product_mix_detail.csv) | SKU-level ASP bridge contributions |
| [08_product_mix_summary.csv](reports/tables/08_product_mix_summary.csv) | ASP bridge summary |
| [08_reseller_loss_products.csv](reports/tables/08_reseller_loss_products.csv) | Negative gross profit and pre-discount diagnostics |
| [08_summary.csv](reports/tables/08_summary.csv) | Scope and execution status |
| [08_validation.csv](reports/tables/08_validation.csv) | Configured reconciliation checks |

### Stage 08 — Figures

| Figure | Purpose |
|:--|:--|
| [08_asp_change_drivers.png](assets/figures/08_asp_change_drivers.png) | Asp change drivers |
| [08_category_unit_growth.png](assets/figures/08_category_unit_growth.png) | Category unit growth |
| [08_internet_product_growth.png](assets/figures/08_internet_product_growth.png) | Internet product growth |
| [08_product_pareto.png](assets/figures/08_product_pareto.png) | Product pareto |
| [08_reseller_loss_products.png](assets/figures/08_reseller_loss_products.png) | Reseller loss products |

### Stage 09 — Analytical output files

| Report | Contents |
|:--|:--|
| [09_profit_decomposition_detail.csv](reports/tables/09_profit_decomposition_detail.csv) | SKU-level midpoint decomposition |
| [09_profit_decomposition_summary.csv](reports/tables/09_profit_decomposition_summary.csv) | Channel/currency profit bridges |
| [09_category_profit_bridge.csv](reports/tables/09_category_profit_bridge.csv) | Category profit bridges |
| [09_product_profitability.csv](reports/tables/09_product_profitability.csv) | Comparison-period margins, break-even prices and ABC classes |
| [09_loss_product_actions.csv](reports/tables/09_loss_product_actions.csv) | Loss-making SKU groups and pricing/cost thresholds |
| [09_cross_channel_profitability.csv](reports/tables/09_cross_channel_profitability.csv) | Shared SKU comparisons |
| [09_cross_channel_summary.csv](reports/tables/09_cross_channel_summary.csv) | Matched channel statistics |
| [09_margin_scenarios.csv](reports/tables/09_margin_scenarios.csv) | Fixed-volume scenarios |
| [09_profitability_matrix.csv](reports/tables/09_profitability_matrix.csv) | Sales and positive-profit classification |
| [09_group_summary.csv](reports/tables/09_group_summary.csv) | Profit and loss group totals |
| [09_summary.csv](reports/tables/09_summary.csv) | Scope and status |
| [09_validation.csv](reports/tables/09_validation.csv) | Validation checks |

### Stage 10 — Analytical output files

| Output | Contents |
|:--|:--|
| [10_customer_rfm.csv](reports/tables/10_customer_rfm.csv) | Buyer/currency RFM scores and gross profitability |
| [10_buyer_behavior.csv](reports/tables/10_buyer_behavior.csv) | Channel-wide behavioral measures without monetary aggregation |
| [10_buyer_coverage.csv](reports/tables/10_buyer_coverage.csv) | Buyer master and observed coverage |
| [10_segment_summary.csv](reports/tables/10_segment_summary.csv) | Segment-level measures and shares |
| [10_currency_group_summary.csv](reports/tables/10_currency_group_summary.csv) | Group-level totals |
| [10_rfm_readiness.csv](reports/tables/10_rfm_readiness.csv) | Date coverage, ties and scoring eligibility |
| [10_customer_concentration.csv](reports/tables/10_customer_concentration.csv) | Top buyer sales concentration |
| [10_demographic_profile.csv](reports/tables/10_demographic_profile.csv) | Aggregated buyer attributes |
| [10_summary.csv](reports/tables/10_summary.csv) | Run summary and status |
| [10_validation.csv](reports/tables/10_validation.csv) | Reconciliation and quality checks |

The ten exported CSVs are from the actual local run. The six PNG figures are reproducible from these validated reports.

### Stage 11 — Analytical output files

| Output | Contents |
|:--|:--|
| [11_calendar_coverage.csv](reports/tables/11_calendar_coverage.csv) | Calendar eligibility and observed buyer/order coverage |
| [11_buyer_lifecycle.csv](reports/tables/11_buyer_lifecycle.csv) | Per-buyer observed dates, order counts and repeat-window flags |
| [11_cohort_retention.csv](reports/tables/11_cohort_retention.csv) | Monthly retention cells including eligible denominators |
| [11_cohort_age_summary.csv](reports/tables/11_cohort_age_summary.csv) | Weighted retention and eligible buyers by cohort age |
| [11_repeat_windows.csv](reports/tables/11_repeat_windows.csv) | Fixed-day repeat rates and excluded buyers |
| [11_monthly_lifecycle.csv](reports/tables/11_monthly_lifecycle.csv) | First-observed, returning and reactivated buyer activity |
| [11_lifecycle_summary.csv](reports/tables/11_lifecycle_summary.csv) | Repeat timing, gap and inactivity indicators |
| [11_summary.csv](reports/tables/11_summary.csv) | Scope, reference date and validation status |
| [11_validation.csv](reports/tables/11_validation.csv) | Reconciliation and analytical checks |

The nine exported CSV reports are from the actual local run. The seven PNG figures are reproducible from these validated reports.

### Stage 11 — Figures

| Figure | Purpose |
|:--|:--|
| [11_internet_cohort_retention.png](assets/figures/11_internet_cohort_retention.png) | Internet monthly cohort retention |
| [11_reseller_cohort_retention.png](assets/figures/11_reseller_cohort_retention.png) | Reseller monthly cohort retention |
| [11_cohort_age_retention.png](assets/figures/11_cohort_age_retention.png) | Pooled retention and eligible denominators |
| [11_fixed_window_repeat.png](assets/figures/11_fixed_window_repeat.png) | Fixed-window second-purchase rates |
| [11_monthly_buyer_activity.png](assets/figures/11_monthly_buyer_activity.png) | First-observed and returning buyer activity |
| [11_time_to_second_order.png](assets/figures/11_time_to_second_order.png) | Conditional second-order time distribution |
| [11_reactivation_inactivity.png](assets/figures/11_reactivation_inactivity.png) | Observed reactivation and historical inactivity |

### Stage 12 — Analytical output files

| Output | Contents |
|:--|:--|
| `12_market_activity.csv` | Observed market activity and unit/line shares |
| `12_market_profitability.csv` | Recorded currency-grouped sales, costs, profit and margin |
| `12_geography_alignment.csv` | Territory-key and country-label alignment |
| `12_market_growth.csv` | Matched-year regional unit and order changes |
| `12_market_currency_growth.csv` | Matched-year regional monetary changes by currency key |
| `12_territory_concentration.csv` | Top-buyer sales shares and HHI |
| `12_buyer_country_profile.csv` | Historical repeat, eligible follow-up and lifecycle indicators |
| `12_buyer_country_segments.csv` | RFM segment and profitability profile by recorded buyer geography |
| `12_market_review.csv` | Configured margin, loss and concentration screening |
| `12_summary.csv` | Analysis scope, coverage and validation status |
| `12_validation.csv` | Configured reconciliation and analytical checks |

### Stage 12 — Figures

| Figure | Purpose |
|:--|:--|
| [12_territory_unit_activity.png](assets/figures/12_territory_unit_activity.png) | Units sold by transaction territory in the shared period |
| [12_territory_unit_growth.png](assets/figures/12_territory_unit_growth.png) | Territory contributions to January–October unit changes from 2012 to 2013 |
| [12_country_recorded_sales.png](assets/figures/12_country_recorded_sales.png) | Recorded net sales by sales country for USD key 100 |
| [12_territory_gross_margin.png](assets/figures/12_territory_gross_margin.png) | Weighted product gross margin by territory for USD key 100 |
| [12_territory_concentration.png](assets/figures/12_territory_concentration.png) | Share of recorded net sales from each territory's five largest buyers |
| [12_buyer_country_repeat.png](assets/figures/12_buyer_country_repeat.png) | Historical and eligible 180-day repeat purchasing by buyer country and channel |
| [12_buyer_country_segments.png](assets/figures/12_buyer_country_segments.png) | Country mix of Stage 10 RFM segments within the USD group |
| [12_geography_alignment.png](assets/figures/12_geography_alignment.png) | Agreement between transaction and buyer geography by order line |

### Stage 13 — Reports and figures

| Report | Related figure |
|:--|:--|
| [13_channel_kpis.csv](reports/tables/13_channel_kpis.csv) | [13_channel_kpis.png](assets/figures/13_channel_kpis.png) |
| [13_channel_contribution.csv](reports/tables/13_channel_contribution.csv) | [13_channel_contribution.png](assets/figures/13_channel_contribution.png) |
| [13_channel_profitability.csv](reports/tables/13_channel_profitability.csv) | [13_gross_margin.png](assets/figures/13_gross_margin.png) |
| [13_order_economics.csv](reports/tables/13_order_economics.csv) | [13_order_economics.png](assets/figures/13_order_economics.png) |
| [13_channel_growth.csv](reports/tables/13_channel_growth.csv) | [13_monthly_growth.png](assets/figures/13_monthly_growth.png) |
| [13_product_mix.csv](reports/tables/13_product_mix.csv) | [13_product_mix.png](assets/figures/13_product_mix.png) |
| [13_shared_products.csv](reports/tables/13_shared_products.csv) | [13_shared_products.png](assets/figures/13_shared_products.png) |
| [13_profit_decomposition.csv](reports/tables/13_profit_decomposition.csv) | [13_profit_bridge.png](assets/figures/13_profit_bridge.png) |
| [13_discount_impact.csv](reports/tables/13_discount_impact.csv) | [13_discount_impact.png](assets/figures/13_discount_impact.png) |
| [13_customer_behavior.csv](reports/tables/13_customer_behavior.csv) | [13_customer_behavior.png](assets/figures/13_customer_behavior.png) |
| [13_channel_concentration.csv](reports/tables/13_channel_concentration.csv) | [13_concentration.png](assets/figures/13_concentration.png) |
| [13_sensitivity_analysis.csv](reports/tables/13_sensitivity_analysis.csv) | [13_sensitivity.png](assets/figures/13_sensitivity.png) |
| [13_summary.csv](reports/tables/13_summary.csv) | — |
| [13_validation.csv](reports/tables/13_validation.csv) | — |

The optional warehouse run adds `13_geographic_comparison.csv` and `13_geographic_comparison.png`.

### Stage 14 — Reports and figures

| Report | Figure |
|:--|:--|
| [14_category_summary.csv](reports/tables/14_category_summary.csv) | — |
| [14_channel_summary.csv](reports/tables/14_channel_summary.csv) | [14_discount_impact.png](assets/figures/14_discount_impact.png) |
| [14_loss_priority.csv](reports/tables/14_loss_priority.csv) | [14_loss_pareto.png](assets/figures/14_loss_pareto.png) |
| [14_pilot.csv](reports/tables/14_pilot.csv) | [14_pilot.png](assets/figures/14_pilot.png) |
| [14_scenarios.csv](reports/tables/14_scenarios.csv) | [14_scenarios.png](assets/figures/14_scenarios.png) |
| [14_sku_pricing.csv](reports/tables/14_sku_pricing.csv) | [14_price_floors.png](assets/figures/14_price_floors.png) |
| [14_validation.csv](reports/tables/14_validation.csv) | — |
| [14_version_pricing.csv](reports/tables/14_version_pricing.csv) | — |

### Stage 15 — Forecast reports and figures

| Report | Figure |
|:--|:--|
| [15_coverage.csv](reports/tables/15_coverage.csv) | [15_history.png](assets/figures/15_history.png) |
| [15_decomposition.csv](reports/tables/15_decomposition.csv) | [15_seasonality.png](assets/figures/15_seasonality.png) |
| [15_metrics.csv](reports/tables/15_metrics.csv) | [15_comparison.png](assets/figures/15_comparison.png) |
| [15_backtest.csv](reports/tables/15_backtest.csv) | [15_holdout.png](assets/figures/15_holdout.png) |
| [15_metrics.csv](reports/tables/15_metrics.csv) | [15_horizons.png](assets/figures/15_horizons.png) |
| [15_selection.csv](reports/tables/15_selection.csv) | — |
| [15_forecast.csv](reports/tables/15_forecast.csv) | [15_forecast.png](assets/figures/15_forecast.png) |
| [15_validation.csv](reports/tables/15_validation.csv) | — |

### Stage 16 — Coverage and performance reports

[Rankings](reports/stage16_analysis/employee/16_ranking.csv) · [Matrix](reports/stage16_analysis/employee/16_matrix.csv) · [Account review](reports/stage16_analysis/employee/16_account_review.csv)

[Employee-quarter matches](reports/tables/16_quota_coverage.csv) · [Quarterly sales by currency](reports/tables/16_reseller_quarters.csv) · [Finance coverage](reports/tables/16_budget_coverage.csv) · [Dashboard](assets/figures/16_coverage.png)

### Stage 17 — Inventory reports

[Inventory guide](docs/17_inventory.md) · [Negative balance priorities](reports/tables/17_negative_priority.csv)

### Stage 18 — Financial reports

[Financial review](docs/18_finance.md) · [Dashboard](assets/figures/18_dashboard.png) · [Budget](reports/tables/18_budget.csv) · [Account mapping](reports/tables/18_account_map.csv)

### Stage 19 — Executive reports

[Eight-page analysis](#stage-19--executive-kpi--business-performance-dashboard) · [Executive dashboard guide](docs/19_executive_dashboard.md) · [Offline HTML](powerbi/preview/ExecutiveDashboard.html) · [Power BI project](powerbi/EnterpriseBI.pbip) · [DAX measures](powerbi/19_measures.dax) · [Model checks](reports/tables/19_model_quality.csv)

### Stage 20 — Management decisions

[Executive report](reports/20_executive_report.md) · [Opportunity matrix](reports/tables/20_opportunity.csv) · [Scenario assumptions](docs/20_business_insights.md) · [Owner plan](reports/tables/20_actions.csv)

### Implementation status

| Stage | Activity | Status |
|:--|:--|:--|
| 01 | Source inspection and profile reporting | Complete |
| 02 | Prepare source tables and convert types | Complete |
| 03 | Check business keys, relationships and data quality | Investigation complete; 339/342 passed, source exceptions documented |
| 04 | Dimensional model and SQL Server integration | Complete; actual load reports reconciled |
| 05 | SQL analytics and business KPI development | Complete; 684 / 684 validations passed |
| 06 | Monthly & yearly sales trends | Complete; 2,853 / 2,853 validations passed |
| 07 | Growth and seasonality analysis | Complete; 465 / 465 configured validations passed |
| 08 | Product & category performance analysis | Complete; 3,234 / 3,234 validations passed |
| 09 | Product profitability analysis | Complete; 180 / 180 validations passed on exported reports |
| 10 | Customer segmentation and RFM | Complete; 383 / 383 validations passed |
| 11 | Customer retention and cohort analysis | Complete; 130 / 130 validations passed |
| 12 | Sales territory and geographic performance | Eight figures analyzed. Warehouse validation count unconfirmed. |
| 13 | Sales channel performance analysis | CSV analysis complete, 129 checks passed. Live territory query outstanding. |
| 14 | Pricing and discount optimization | CSV analysis complete, 26 checks passed. Invoice review pending. |
| 15 | Sales forecasting and demand analysis | 35 checks and holdout isolation test passed. Live SQL check pending. |
| 16 | Sales target and budget variance analysis | Scenario rankings, quarterly attainment and signed budget variances complete. Quota currency unconfirmed. |
| 17 | Inventory and supply chain performance | Completed. Movement trends and turnover reviewed. Days of cover undefined at the final cutoff. |
| 18 | Financial performance and profitability | Complete on supplied extracts; 276 / 276 earnings balances reconciled, 14 CSV reports and four figures reproduced. Live SQL cross-check not rerun in this review. |
| 19 | Executive KPI and business performance dashboard | Eight pages analyzed. All 29 source, 165 model, 108 schema and 85 browser checks passed. Desktop refresh and DAX checks pending. |
| 20 | Business insights and strategic recommendations | Complete on the historical snapshot. All 84 checks passed. Includes nine figures, three scenario analyses and a 90-day action plan. |
| Future work | Additional coverage checks, consolidation and management reporting | Planned |

## Run locally

### Stage 20 — Reproduce the review

Open the downloaded [offline report](reports/20_strategy.html) in a browser. To regenerate the CSV and PNG outputs, install [Stage 20 dependencies](requirements-stage20.txt) and run `python scripts/20_run.py`. The loader accepts the full set of required Stage 19 tables or the bundled snapshot. See the [run guide](docs/20_business_insights.md).

### Stage 19 — Open the dashboard

Open `powerbi/EnterpriseBI.pbip` with Power BI Desktop and select **Refresh**. Keep its Report and SemanticModel folders together. The model contains embedded prepared data, so no SQL Server connection is needed. Run [15 Desktop checks](powerbi/19_acceptance.dax) in DAX query view after refresh. For the offline version, open the local file `powerbi/preview/ExecutiveDashboard.html` in a browser. The PNG figures are independent analytical summaries. To regenerate, run the five scripts listed in the [Stage 19 guide](docs/19_executive_dashboard.md).


### 1. Download the source

Download the warehouse CSV package from the dataset section. Extract it under `dataset/` and keep `instawdbdw.sql` alongside its CSV files. The inspection script locates a single nested extraction directory.

### 2. Set up Python

Open the project in PyCharm. Select the Python interpreter and install the dependencies listed in `requirements.txt` (pandas, matplotlib and pyodbc), using PyCharm's package manager or the requirements-file installation prompt.

### 3. Inspect the dataset

Open `scripts/01_inspect_dataset.py` and select **Run**. The script prints progress for each of the 21 tables and saves the two summary files to `reports/tables/`. It does not need a database connection and does not change the original source files.

### 4. Prepare the source tables

Run `scripts/02_prepare_source_tables.py` in PyCharm. This reads the original source files and stage 01 reports, validates schema and field counts, prepares the output in chunks and publishes all 21 compressed tables only after the preparation checks succeed. Check the four stage 02 reports in `reports/tables/`. The `published` flag must be true before using the prepared data.

### 5. Validate and diagnose data quality

Run `scripts/03_check_data_quality.py` in PyCharm. This exports five quality reports even if the configured integrity gate returns FAIL (exit code 1). The revised reader preserves text that may contain embedded NUL characters.

Run `scripts/03_diagnose_quality_findings.py` to investigate the product completeness discrepancy, date reversal, repeated quota grain and negative inventory balances. It compares with original source product dates if the source CSV is available. The diagnostics never modify source or prepared data. Review the four reports and retain the documented source exceptions in downstream reporting.

### 6. Load the SQL Server warehouse

Install the SQL Server database engine, Microsoft ODBC Driver 18 or 17 and the `pyodbc` Python dependency. Open `scripts/04_load_sql_server.py` in PyCharm, set the server instance name and run it using Windows Integrated Authentication. The default database name is `EnterpriseBI_Portfolio`. Only an empty dedicated database is accepted; no existing data is dropped or replaced. Follow the [model guide](docs/04_dimensional_model.md) for detailed setup and review the six reports after the load commits.

### 7. Develop the SQL business KPIs

After Stage 04 has committed successfully, run `scripts/05_develop_business_kpis.py` with the same SQL Server instance and database settings. It requires the Stage 04 load summary and row reconciliation reports and runs nine read-only queries without changing the database. Review the nine output CSV files and check that all technical validations pass. See the [Stage 05 KPI guide](docs/05_business_kpis.md) for definitions, limitations and the report list.

### 8. Analyze monthly and yearly sales trends

Run `scripts/06_analyze_sales_trends.py` with the same SQL Server configuration as Stage 05. The default `localhost` targets the local default instance; change the setting to your successful server name if needed. Review `06_trend_summary.csv` and `06_trend_validation.csv` before rendering the figures. Stage 06 reads but does not modify the warehouse. See [Stage 06 trend guide](docs/06_sales_trends.md).

### 9. Analyze growth and seasonality

Run `scripts/07_analyze_growth_seasonality.py` directly in PyCharm after the successful Stage 06 execution. It uses the exported CSVs only, with no SQL Server connection or warehouse changes. Review `07_growth_summary.csv` and `07_growth_validation.csv`. See the [growth and seasonality guide](docs/07_growth_seasonality.md).

### 10. Analyze product and category performance

Run `scripts/08_analyze_product_performance.py` using the working SQL Server settings from Stage 06. The script reads individual sales lines without modifying the warehouse, reconciles the results against earlier reports and exports twelve tables. Run `scripts/08_plot_product_performance.py` only after a successful validation. See [Stage 08 methodology](docs/08_product_performance.md).

### 11. Analyze product profitability

Run `scripts/09_analyze_product_profitability.py` after Stage 08, then `scripts/09_plot_product_profitability.py`. This stage uses local CSV reports only. See [Stage 09 methodology](docs/09_product_profitability.md).

### 12. Analyze customer segmentation and RFM

Run `scripts/10_analyze_customer_segmentation.py` using the working Stage 05 SQL Server settings. Keep the validated Stage 05 all-time KPI and summary reports in `reports/tables/`. After PASS, run `scripts/10_plot_customer_segmentation.py`. See [Stage 10 methodology](docs/10_customer_segmentation.md).

### 13. Analyze customer retention and cohorts

Run `scripts/11_analyze_customer_retention.py` with the working Stage 10 SQL settings. Keep the Stage 10 summary, validation, buyer behavior and customer RFM reports in `reports/tables/`. After Stage 11 passes, run `scripts/11_plot_customer_retention.py`. See [Stage 11 methodology](docs/11_customer_retention.md).

### 14. Analyze sales territory and geographic performance

Keep the validated Stage 05, 06, 10 and 11 reports listed in the [Stage 12 execution guide](docs/12_geographic_performance.md). Run `scripts/12_analyze_geographic_performance.py` using the working Stage 11 SQL Server settings. Confirm PASS in the summary and validation files, then run `scripts/12_plot_geographic_performance.py`. The latter uses recorded USD key [100] by default for financial figures; the setting can be changed without rerunning SQL.

### 15. Compare sales channels

Run `scripts/13_analyze_channel_performance.py` and then `scripts/13_plot_channel_performance.py`. CSV mode uses the project exports or the standalone input snapshot. For the territory extension set `USE_SQL_SERVER = True` and check the Stage 12 connection settings. See the [execution guide](docs/13_channel_performance.md).

### 16. Review pricing and discounts

Run `scripts/14_analyze_pricing.py` followed by `scripts/14_plot_pricing.py` in PyCharm. The scripts use Stage 08 product versions and Stage 13 channel KPIs or the bundled snapshot. See the [pricing guide](docs/14_pricing.md) for eight reports and five figures.

### 17. Backtest and forecast sales

Run `scripts/15_sales_forecasting.py`, then `scripts/15_plot_forecasting.py`. Run `scripts/15_test_forecasting.py` to verify holdout isolation. See the [method and reports](docs/15_forecasting.md).

### 18. Review sales targets and finance budgets

Run `scripts/16_complete.py` then `scripts/16_check_complete.py`. The optional [detail workflow](docs/16_targets.md) uses the warehouse or equivalent extracts.

### 19. Review inventory movements

Run `scripts/17_inventory.py` and `scripts/17_check_inventory.py`. With `data/processed/FactProductInventory.csv.gz`, the analysis generates `reports/17_results.md`, daily diagnostics and all three charts. With only the Stage 03 and 05 extracts, it reproduces the historical ranking and its chart.

### 20. Rebuild financial reports

Run `scripts/18_finance.py`, followed by `scripts/18_check_finance.py`, in PyCharm. For offline reproduction, place the finance extract at `data/stage18_inputs/finance.csv.gz` and the account hierarchy at `data/stage18_inputs/DimAccount.csv.gz` (or use the prepared account table under `data/processed/`). The script prefers an uncompressed `finance.csv` in the same folder when present. It writes 14 reports to `reports/tables/` and four PNG figures to `assets/figures/`. The [optional SQL extract](sql/18_finance.sql) supplies a fresh export and a separate operating profit calculation for source verification. Retain blank budget values to distinguish missing coverage from a recorded zero.

### 21. Generate the figures

Run `scripts/01_plot_dataset_summary.py`, `scripts/02_plot_preparation_results.py` and `scripts/03_plot_quality_results.py` in PyCharm after their respective CSV reports are available. Each exports three PNG figures to `assets/figures/`; `scripts/04_plot_dimensional_model.py` exports the design matrix and does not require the original data or a SQL Server connection. Run `scripts/05_plot_kpi_results.py` after the successful KPI execution to generate four additional result figures. After Stage 06 passes, run `scripts/06_plot_sales_trends.py` to generate five additional trend figures. Run `scripts/07_plot_growth_seasonality.py` after Stage 07 passes to generate six more growth and seasonality figures. After Stage 08 passes, run `scripts/08_plot_product_performance.py` to generate five additional product figures. After Stage 09 and Stage 10 pass, run their corresponding plot scripts to generate five profitability figures and six buyer-analysis figures. After Stage 11 passes, run its plot script to generate seven retention and lifecycle figures. After Stage 12 passes, run its plot script to generate eight geographic performance figures. The Stage 13 plot script checks the current report set before drawing the channel comparisons.

## Repository structure

| Folder | Contents |
|:--|:--|
| `dataset/` | Original warehouse CSV files and SQL definitions, downloaded separately |
| `data/stage20_inputs/` | Sixteen compressed historical input tables for offline Stage 20 reproduction |
| `data/processed/` | 21 compressed prepared data tables (local only) |
| `scripts/` | Numbered Python inspection, preparation and plotting scripts |
| `sql/` | SQL Server warehouse DDL, relationships, indexes, reporting views, KPI queries and reconciliation |
| `reports/tables/` | Exported CSV summaries and analysis reports |
| `assets/figures/` | Nine stage 01–03 result figures, one Stage 04 design figure, four Stage 05 result figures, five Stage 06 result figures, six Stage 07 result figures, five Stage 08 result figures, five Stage 09 result figures, six Stage 10 result figures, seven Stage 11 result figures, eight Stage 12 figures, twelve Stage 13 figures, five Stage 14 figures, six Stage 15 figures, Stage 16 dashboards, three Stage 17 inventory figures, four Stage 18 financial figures, an optional territory heatmap, eight Stage 19 analytical figures and nine Stage 20 decision figures |
| `docs/` | KPI definitions and data-model documentation |
| `powerbi/` | Semantic model, DAX measures and dashboard files |

The original source dataset and processed data are excluded from Git. Analytical CSV reports and figures are retained with the analysis code so the findings can be reviewed and reproduced. Stages 10–11 include buyer-level reports using only surrogate keys for the fictional sample; no names, contact details or exact birth dates are exported.

## Maintainer

[Mehdi Hashemi](https://github.com/mehdi-hashemi-01)
