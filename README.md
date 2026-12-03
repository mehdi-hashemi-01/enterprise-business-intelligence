<div align="center">

# Enterprise Business Intelligence

**Sales, financial performance, dimensional modeling and management reporting with AdventureWorksDW**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data_Profiling-150458?logo=pandas&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL_Server-Reporting_Model-CC2927?logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-Planned-F2C811?logo=powerbi&logoColor=black)
[![Dataset](https://img.shields.io/badge/Dataset-AdventureWorksDW-087E8B)](https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure)
![Status](https://img.shields.io/badge/Analysis-Step_01_Completed-25665B)

[Overview](#overview) · [Results](#results) · [Business questions](#business-questions) · [Definitions and limitations](#definitions-and-limitations) · [Dataset](#dataset) · [Script guide](#script-guide) · [Run locally](#run-locally)

</div>

## Overview

Sales, finance and inventory reports are only useful when their numbers refer to the same business definitions. A sales report can be correct on its own and still disagree with another report if currencies, date filters or relationships are handled differently. I wanted to explore how these problems can be addressed through a dimensional reporting model rather than building a collection of unrelated charts.

This project uses Microsoft's AdventureWorksDW sample data warehouse. It covers online and reseller sales, financial accounts and scenarios, employee sales quotas, exchange rates and product inventory. Python is used for source inspection and data preparation; SQL Server and Power BI are the planned reporting and semantic-model layers.

The first stage is complete. It examined **21 tables, 282 column definitions and 976,065 source records**, with two CSV reports and three figures documenting the findings. All parsed records matched their expected field counts. The table and column reports also reconcile to each other.

Of 9,694,775 inspected fields, **191,657 (1.98%)** are empty or contain only whitespace. Nearly 96% of these occur in the internet sales and customer tables. In the internet sales table, the empty fields are confined to two reference attributes; the recorded sales amounts, quantities, costs and main date and join fields are populated. Product classification and several product attributes require more careful treatment when the reporting model is built.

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

### Business implications of the source inspection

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

The inspection defines what can be investigated. It does not yet identify the best-performing sales channel, quantify budget variance, establish stockouts or measure profitability.

## Definitions and limitations

- **Source scope:** the reports cover 21 selected AdventureWorksDW tables. They do not represent every available file in the Microsoft dataset.
- **Record counts:** totals include records from fact and dimension tables at different levels of detail. Sales line counts are not distinct orders; dimension row counts may include historical versions and records without sales.
- **Empty fields:** a blank or whitespace-only raw CSV value is counted as empty. This is not a SQL nullability inventory, nor does the inspection identify every possible missing-value marker or invalid value.
- **Completeness and validity:** populated fields can still contain invalid dates, duplicate keys, orphan references, extreme values or inconsistent amounts. Column-level SQL type names are taken from the installation script; successful parsing does not prove that the values conform to those types.
- **Sales and profit:** `SalesAmount` and `TotalProductCost` are candidate measures. Revenue definitions, discounts, monetary units and the correct currency basis must be validated before publishing totals. Gross margin is calculated from aggregate profit and aggregate sales, not from an unweighted mean of individual line margins.
- **Order grain:** use the validated sales-order and line identifiers; when unifying channels, retain the channel identifier so orders are not accidentally merged.
- **Quota grain:** compare employee-period targets with reseller sales aggregated to the same period. Do not compare all internet and reseller sales directly with employee quotas.
- **Financial data:** use the correct account, scenario, organization, reporting period and currency before comparing amounts. Finance and sales fact values are not automatically additive.
- **Inventory:** `UnitsIn` and `UnitsOut` are movement quantities, while `UnitsBalance` is a balance. Balances should not be summed across dates. Date coverage, product-date uniqueness and balance consistency require further inspection.
- **Historical coverage:** the first-stage reports contain field counts, not data ranges. They do not establish the first or last dates, whether periods overlap, or whether complete calendar years are available.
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

### Implementation status

| Stage | Activity | Status |
|:--|:--|:--|
| 01 | Source inspection and profile reporting | Complete |
| 02 | Prepare source tables and convert types | Planned |
| 03 | Check business keys, relationships and data quality | Planned |
| 04–07 | Build reporting dimensions, facts and SQL views | Planned |
| 08–13 | Sales KPIs, trends, product, customer and channel analysis | Planned |
| 14–17 | Sales targets, financial performance, inventory and KPI validation | Planned |
| 18–20 | Power BI semantic model, management dashboards and business report | Planned |

## Run locally

### 1. Download the source

Download the warehouse CSV package from the dataset section. Extract it under `dataset/` and keep `instawdbdw.sql` alongside its CSV files. The inspection script locates a single nested extraction directory.

### 2. Set up Python

Open the project in PyCharm. Select the Python interpreter and install the dependencies listed in `requirements.txt` (pandas and matplotlib), using PyCharm's package manager or the requirements-file installation prompt.

### 3. Inspect the dataset

Open `scripts/01_inspect_dataset.py` and select **Run**. The script prints progress for each of the 21 tables and saves the two summary files to `reports/tables/`. It does not need a database connection and does not change the original source files.

### 4. Generate the figures

Run `scripts/01_plot_dataset_summary.py` in PyCharm after the first-stage CSV reports are available. The plotting script reads the reports and exports three PNG figures to `assets/figures/`. It does not require the original data or a SQL Server connection.

## Repository structure

| Folder | Contents |
|:--|:--|
| `dataset/` | Original warehouse CSV files and SQL definitions, downloaded separately |
| `data/processed/` | Prepared reporting datasets |
| `scripts/` | Numbered Python inspection, preparation and plotting scripts |
| `sql/` | SQL Server reporting views and analysis queries |
| `reports/tables/` | Exported CSV summaries and analysis reports |
| `assets/figures/` | Generated figures and future dashboard screenshots |
| `docs/` | KPI definitions and data-model documentation |
| `powerbi/` | Semantic model, DAX measures and dashboard files |

The original source dataset and processed data are excluded from Git. The small aggregated CSV reports and figures are retained with the analysis code so the findings can be reviewed and reproduced.

## Maintainer

[Mehdi Hashemi](https://github.com/mehdi-hashemi-01)
