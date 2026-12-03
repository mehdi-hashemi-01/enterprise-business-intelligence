<div align="center">

# Enterprise Business Intelligence

**Sales, financial performance, dimensional modeling and management reporting with AdventureWorksDW**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data_Profiling-150458?logo=pandas&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL_Server-Reporting_Model-CC2927?logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-Planned-F2C811?logo=powerbi&logoColor=black)
[![Dataset](https://img.shields.io/badge/Dataset-AdventureWorksDW-087E8B)](https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure)
![Status](https://img.shields.io/badge/Analysis-Stage_03_Audit_Findings_Open-D49B48)

[Overview](#overview) · [Results](#results) · [Business questions](#business-questions) · [Definitions and limitations](#definitions-and-limitations) · [Dataset](#dataset) · [Script guide](#script-guide) · [Run locally](#run-locally)

</div>

## Overview

Sales, finance and inventory reports are only useful when their numbers refer to the same business definitions. A sales report can be correct on its own and still disagree with another report if currencies, date filters or relationships are handled differently. I wanted to explore how these problems can be addressed through a dimensional reporting model rather than building a collection of unrelated charts.

This project uses Microsoft's AdventureWorksDW sample data warehouse. It covers online and reseller sales, financial accounts and scenarios, employee sales quotas, exchange rates and product inventory. Python is used for source inspection and data preparation. The SQL Server dimensional model and first business KPI queries are implemented; their execution on the local warehouse is pending. Power BI is the planned semantic-model layer.

The first two stages are complete. Source inspection covered **21 tables, 282 column definitions and 976,065 source records**. Data preparation retained all rows, excluded three unused binary image columns and produced 21 compressed reporting tables with 279 analytical columns. All 21 tables passed the preparation checks, with zero reported conversion errors. Six CSV reports and six figures document the first two stages.

Of 9,694,775 inspected fields, **191,657 (1.98%)** are empty or contain only whitespace. Nearly 96% of these occur in the internet sales and customer tables. In the internet sales table, the empty fields are confined to two reference attributes; the recorded sales amounts, quantities, costs and main date and join fields are populated. Product classification and several product attributes require more careful treatment when the reporting model is built.

The preparation reduced the reported file volume from 83.762 MB to 8.675 MB. It also exposed a more important reporting issue: online sales, reseller sales, finance, quotas and inventory end on different dates, so unrestricted totals across business areas may describe different periods.

The initial Stage 03 audit examined every prepared record: **338 of 342 checks passed**, all 21 expected reporting keys were unique, and all 39 configured relationships had complete matches for their populated keys. Two failed checks in the product dimension and two business-review items remain open. The additional validation reports make these issues explicit rather than silently changing the data.

## Results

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
| Is the warehouse ready for all analytical uses? | Not yet. The initial audit passed 338 of 342 checks, with two product failures and two review items. | [Quality summary](reports/tables/03_quality_summary.csv) |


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

Preparation success was not evidence of business-data integrity. Stage 03 independently re-read the prepared files to check reporting keys, relationships and business rules; its initial results follow.


### Stage 03 — Data quality and referential integrity

The first quality audit examined the published Stage 02 files rather than relying solely on the conversion reports. It ran 342 checks across all 21 tables and retained every record. The result was **338 PASS, 2 FAIL and 2 REVIEW (98.83% of checks passed)**. Both failed checks concern the product dimension. The warehouse is not yet fully cleared for unrestricted reporting, despite complete reporting-key and relationship coverage.

| Validation area | Checks | Passed | Failed | Review |
|:--|--:|--:|--:|--:|
| Table profile reconciliation | 21 | 20 | 1 | 0 |
| Full-record duplicates | 21 | 21 | 0 | 0 |
| Expected reporting keys | 21 | 21 | 0 | 0 |
| Additional business grains | 2 | 1 | 0 | 1 |
| Dimension and fact relationships | 39 | 39 | 0 | 0 |
| Logical types and business rules | 238 | 236 | 1 | 1 |
| **Total** | **342** | **338** | **2** | **2** |

![Validation outcomes by category](assets/figures/03_validation_overview.png)

All result totals were independently reconciled against the five Stage 03 CSV reports and the Stage 02 baseline. The percentage describes checks, not the percentage of clean records. The overall status of the first run was FAIL; no checks were fully skipped, although individual rules may exclude rows without the relevant operands.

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

#### Findings requiring investigation

![Four focused quality findings](assets/figures/03_quality_findings.png)

| Finding | Evidence from the initial audit | Treatment |
|:--|:--|:--|
| Product field completeness — FAIL | 6,236 blank fields read vs 5,662 expected; a net difference of 574 across two columns. | Compare the actual compressed file using a text-preserving parser and reconcile to the raw source. |
| Product effective-date chronology — FAIL | All 200 records with populated start and end dates have an end date earlier than their start date; 406 records have no end date. | Compare intervals to original records by ProductKey. Do not repair dates by guessing or use unverified intervals for historical validity joins. |
| Quota grain — REVIEW | 163 unique quota IDs but 153 employee-year-quarter combinations; 20 records in 10 two-record groups. | Inspect each group and establish the target-period aggregation or versioning convention before calculating attainment. |
| Inventory balance — REVIEW | 3,319 of 776,286 inventory records (0.43%) have a negative balance. | Keep these records and investigate when and for which products they occur. Do not silently clamp balances to zero. |

The initial completeness difference increased the observed warehouse blank count from the Stage 02 reported 191,656 to 192,230. The difference is confined to DimProduct. As a follow-up, a reproducible parser experiment showed that pandas' C engine can truncate text fields at an embedded NUL character. The revised Stage 03 script reads the files with the Python engine to preserve text, and a separate diagnostic compares both parsers against the Stage 02 profile. This is a plausible explanation, not a confirmed diagnosis of the actual product file.

The date interval finding affects 33.00% of product records and every evaluated closed interval. An open-ended date is not itself a violation. If the reversed intervals are also present in the original CSV, they should be documented as a source limitation; fact-to-product reporting through ProductKey can be evaluated independently of historical effective-date joins.

The remaining review items represent different grains and measurement units. The repeated employee-quarter quota combinations are not complete duplicate records, and a negative inventory balance is not automatically proof of corruption. Their counts cannot be combined into a count of defective warehouse records.

#### Reporting readiness

The first audit confirms strong key integrity, join cardinality and consistency of recorded sales calculations across the selected tables. The quality gate remains open until the product profile and date anomaly have been traced. Sales quota and inventory review cases also need explicit analytical policies.

The repository includes the initial audit reports and figures, together with the parser-safe revision and a diagnostic script. The revised code was tested with synthetic NUL-containing descriptions and reversed date intervals: the parser-induced completeness discrepancy was eliminated while the actual date-rule failure remained visible. A new run on the original prepared files is still required; none of the initial reported findings has been silently reclassified.


### Stage 04 — Dimensional Modeling & SQL Server

The SQL Server design and loading scripts are implemented. The warehouse model keeps the 15 dimensions and six facts at their validated reporting grains. It is designed to deploy 279 typed columns, 21 enforced primary keys, 39 checked foreign keys and six supporting nonclustered indexes in a dedicated project database.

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

The first-stage audit remains open: the product completeness discrepancy must reconcile on a text-preserving re-read before the SQL transaction can commit. Reversed dates, repeated employee-quarter quota records and negative inventory balances are preserved as flagged observations, not guessed corrections. A technical load pass does not close those business-quality findings.

The [Stage 04 model guide](docs/04_dimensional_model.md) documents the SQL schema, reporting grains, local setup, reconciliation rules and deployment safety. Actual SQL Server deployment results are pending a local run; the Python code has been tested on a synthetic fixture and the SQL model has been checked statically.

### Stage 05 — SQL Analytics & Business KPI Development

The initial SQL analytical layer is implemented on top of the Stage 04 reporting views. Instead of assuming that similar sales-line counts imply similar revenue, it calculates recorded net sales, gross profit, margin, order volume, quantities, buyer coverage, average order value and discount rate separately by sales channel and recorded currency key.

Two reporting scopes are defined: each channel's full observed history and the intersection of their observed order-date bounds. The common-period analysis uses the same dates for both channels without assuming that every day or boundary year is complete. Distinct orders retain their channel identity. Average order value is withheld for groups containing orders split across currencies or cut by the selected dates.

| Analytical area | Implemented output |
|:--|:--|
| Sales activity | Distinct orders, sales lines, units, observed buyers and product dimension members |
| Sales profitability | Recorded net sales, transaction product cost, gross profit and margin by channel and currency key |
| Pricing and discounts | Average selling price, complete-order AOV, discount rate and separately recorded tax and freight |
| Currency coverage | Exact sales-line currency/date rate-key matches and missing or nonpositive rate counts |
| Quota readiness | Repeated employee-quarter grain and matched reseller activity, without premature attainment ratios |
| Finance readiness | Scenario and organization-currency coverage with signed-amount record counts, without premature P&L totals |
| Inventory readiness | Latest observed date snapshot, product coverage and negative balance history |

The queries reconcile grouped sales values against the independent base fact tables and recheck the deployed table counts and key metadata against Stage 04. No currency conversion is assumed and no amounts across currency groups are combined. Distinct buyers, orders and products must not be added across overlapping groups. The quota and finance reports describe reporting readiness, not target attainment or budget variance.

The [Stage 05 KPI guide](docs/05_business_kpis.md) defines the measures, date scopes, validation rules and output files. The query logic and Python workflow passed 275 checks on a synthetic fixture using a SQL-dialect translation, including an intentional negative reconciliation test conducted separately. Native SQL Server execution and actual KPI results remain pending. The nine CSV reports and four figures will be added only after the successful local execution.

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
| Sales channels have different last order dates. | Compare equivalent complete reporting periods rather than unrestricted channel totals. |
| Quota dates finish earlier than reseller sales dates. | Establish compatible employee-quarter coverage before reporting target attainment; do not treat unavailable targets as zero. |
| All 21 tables passed conversion, with 24 money columns preserving exact decimal representations. | Use the logical schema when loading SQL Server and reconcile financial formulas separately. |
| The calendar extends beyond the observed facts. | Distinguish dates without source coverage from genuine periods with zero business activity. |
| All checked reporting keys and in-scope relationships passed. | Build separate fact grains with shared dimensions; preserve optional classifications and hierarchy roots. |
| Product effective-date intervals are reversed in the initial audit. | Do not use these intervals for an as-of or historical dimension join until source provenance is confirmed. |
| Repeated employee-quarter quota grains affect 20 records. | Clarify retained quota versions or additive targets before reporting attainment. |
| Negative units balance affects 0.43% of inventory records. | Flag and interpret the records instead of discarding them or assigning a zero balance. |

The first three stages define what can be investigated and where additional reporting rules are needed. It does not yet identify the best-performing sales channel, quantify budget variance, establish stockouts or measure profitability.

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
- **Financial data:** use the correct account, scenario, organization, reporting period and currency before comparing amounts. Finance and sales fact values are not automatically additive.
- **Inventory:** `UnitsIn` and `UnitsOut` are movement quantities, while `UnitsBalance` is a balance. Balances should not be summed across dates. Product-date uniqueness passed the initial audit; period coverage, negative balances and stock movement conventions still require interpretation.
- **Historical coverage:** stage 02 reports valid minimum and maximum dates, but not continuous daily or monthly coverage. Different fact grains, unequal end dates, incomplete boundary years and missing periods must be accounted for before comparing performance.
- **Audit scope:** all 39 configured relationships passed, but they are reporting-model assumptions rather than a complete inventory of source SQL constraints. The initial failed product profile and effective-date checks remain open pending source-level diagnostics. A pass rate counts configured checks, not clean records.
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

These files contain the initial executed audit. See [Stage 03 validation notes](docs/03_data_quality.md) for interpretation and diagnostic instructions. The follow-up script produces four additional CSV files when run locally; those diagnostic findings are not yet available.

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

The Stage 04 load exports six reconciliation reports after a successful database commit. They are described in [the model guide](docs/04_dimensional_model.md) and will be added to the repository after the real deployment.

### Stage 05 — SQL and analytical output files

The nine read-only queries are in `sql/05_*.sql`. The [KPI guide](docs/05_business_kpis.md) lists their individual responsibilities and the report schemas. After successful local execution, the driver exports nine CSV files to `reports/tables/`: the KPI summary, all-time and common-period sales measures, order quality, exchange-rate coverage, quota readiness, finance readiness, inventory indicators and individual validation checks. The companion plotting script exports four figures under `assets/figures/`. No Stage 05 result files are listed as completed before execution.

### Implementation status

| Stage | Activity | Status |
|:--|:--|:--|
| 01 | Source inspection and profile reporting | Complete |
| 02 | Prepare source tables and convert types | Complete |
| 03 | Check business keys, relationships and data quality | Initial audit complete; findings under review |
| 04 | Dimensional model and SQL Server integration | Implemented; awaiting local load |
| 05 | SQL analytics and business KPI development | Implemented; awaiting local execution |
| 06–07 | Extend SQL reporting analyses | Planned |
| 08–13 | Sales KPIs, trends, product, customer and channel analysis | Planned |
| 14–17 | Sales targets, financial performance, inventory and KPI validation | Planned |
| 18–20 | Power BI semantic model, management dashboards and business report | Planned |

## Run locally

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

Run `scripts/03_diagnose_quality_findings.py` to investigate the product completeness discrepancy, date reversal, repeated quota grain and negative inventory balances. It compares with original source product dates if the source CSV is available. The diagnostics never modify source or prepared data. Review the four new reports before closing the stage.

### 6. Load the SQL Server warehouse

Install the SQL Server database engine, Microsoft ODBC Driver 18 or 17 and the `pyodbc` Python dependency. Open `scripts/04_load_sql_server.py` in PyCharm, set the server instance name and run it using Windows Integrated Authentication. The default database name is `EnterpriseBI_Portfolio`. Only an empty dedicated database is accepted; no existing data is dropped or replaced. Follow the [model guide](docs/04_dimensional_model.md) for detailed setup and review the six reports after the load commits.

### 7. Develop the SQL business KPIs

After Stage 04 has committed successfully, run `scripts/05_develop_business_kpis.py` with the same SQL Server instance and database settings. It requires the Stage 04 load summary and row reconciliation reports and runs nine read-only queries without changing the database. Review the nine output CSV files and check that all technical validations pass. See the [Stage 05 KPI guide](docs/05_business_kpis.md) for definitions, limitations and the report list.

### 8. Generate the figures

Run `scripts/01_plot_dataset_summary.py`, `scripts/02_plot_preparation_results.py` and `scripts/03_plot_quality_results.py` in PyCharm after their respective CSV reports are available. Each exports three PNG figures to `assets/figures/`; `scripts/04_plot_dimensional_model.py` exports the design matrix and does not require the original data or a SQL Server connection. Run `scripts/05_plot_kpi_results.py` after the successful KPI execution to generate four additional result figures.

## Repository structure

| Folder | Contents |
|:--|:--|
| `dataset/` | Original warehouse CSV files and SQL definitions, downloaded separately |
| `data/processed/` | 21 compressed prepared data tables (local only) |
| `scripts/` | Numbered Python inspection, preparation and plotting scripts |
| `sql/` | SQL Server warehouse DDL, relationships, indexes, reporting views, KPI queries and reconciliation |
| `reports/tables/` | Exported CSV summaries and analysis reports |
| `assets/figures/` | Nine stage 01–03 result figures, one Stage 04 design figure, Stage 05 figures after execution and future dashboard screenshots |
| `docs/` | KPI definitions and data-model documentation |
| `powerbi/` | Semantic model, DAX measures and dashboard files |

The original source dataset and processed data are excluded from Git. The small aggregated CSV reports and figures are retained with the analysis code so the findings can be reviewed and reproduced.

## Maintainer

[Mehdi Hashemi](https://github.com/mehdi-hashemi-01)
