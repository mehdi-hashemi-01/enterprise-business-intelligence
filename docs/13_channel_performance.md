# Stage 13 — Sales channel performance

## Run in PyCharm

Open the project root. Select a Python environment with pandas, NumPy and Matplotlib. Run `scripts/13_analyze_channel_performance.py` and then `scripts/13_plot_channel_performance.py`. File discovery starts from the script location. No terminal arguments are required.

The default run uses eight exports and writes 14 CSV files in `reports/tables/` and 12 PNGs in `assets/figures/`. The analysis checks the existing reports first. If none of the eight inputs is present there, it uses the packaged `data/stage13_inputs/` snapshot. A partial input set raises a message identifying the missing files so that two different runs cannot silently mix. Only the existing Stage 13 outputs are regenerated.

| Stage | Input files | Use |
|:--|:--|:--|
| 05 | `05_sales_kpis_common_period.csv`, `05_sales_kpis_all_time.csv` | Shared and full-period controls |
| 06 | `06_monthly_channel_activity.csv`, `06_monthly_sales.csv`, `06_comparable_channel_years.csv` | Calendar coverage, monthly growth and matched years |
| 08 | `08_product_version_performance.csv` | Product version to business SKU and category |
| 10 | `10_customer_rfm.csv` | Recorded amounts per channel, currency and buyer |
| 11 | `11_buyer_lifecycle.csv` | Distinct channel buyers and eligible follow-up windows |

The bundled files are earlier exports of the fictional AdventureWorksDW project. The scripts check this specific dataset, including its date range and control totals. To use a different warehouse, review those controls, dates and key 100 before running.

## SQL Server extension

Set `USE_SQL_SERVER = True` at the top of the analysis script. Check the server and database against your working Stage 12 configuration. Windows authentication, pyodbc and the SQL Server ODBC driver are required. The certificate setting mirrors the local development setup. Use a trusted certificate and disable the trust override on a managed server.

Run both scripts again. The read-only query uses `bi.vFactSales`, `bi.vDimProduct` and the Stage 12 currency, territory and buyer dimensions. It compares orders, buyers, amounts and product versions with the exports before publishing the additional table and heatmap. The full run produces 15 tables and 13 figures. The shipped snapshot has no live SQL output. Consult `sql_geography` in `13_summary.csv` before using any older local geography file.

Filter `13_geographic_comparison.csv` by **grain** before aggregating.

| Grain | Interpretation |
|:--|:--|
| territory | Common-period channel and currency totals by assigned sales territory |
| account_tier | Top five buyers by sales versus other buyers within each territory, channel and key. Buyer key breaks ties. Filter France, Reseller, 100 to compare gross profit. |
| territory_change | January–October 2013 minus 2012 units across keys. The chart flags groups with fewer than ten observed months on either side. |
| sku_change | Same unit comparison by business SKU. The opposing-change flag requires both channels and years, with internet units rising and reseller units falling. Filter Southwest and inspect coverage before interpretation. |
| matched_sku_month | Same territory, key, SKU, year and calendar month with both channels present. Each matched unit earns the observed profit per unit in the corresponding channel. |
| country_cohort | Buyer home country and first observed month. Compare Canada and Australia only in shared eligible cohorts. Pool repeats and eligible counts before dividing. |

Missing activity can reflect data coverage. A unit difference uses the observed contribution on each side, preserving blanks in the original year columns. Opposing movements cannot identify individual customers moving across channels.

## Measurement rules

The shared reporting window runs from December 29, 2010 through November 29, 2013. Sales, profit and discount totals stay in their recorded currency groups. No currency translation is applied. Gross profit equals net sales less recorded product costs. Costs for acquisition, support, fulfillment and channel operations would be needed for a net return comparison.

- Channel shares use the total for one currency key. A signed profit share can exceed 100% when the other channel loses money. A nonpositive denominator produces an empty rate. Check the number of observed channels.
- Average order value divides net sales by distinct channel orders. The analysis requires complete single-currency orders. Product and territory memberships can overlap.
- The growth file separates channel months, currency months and matched-year totals. Monthly rates require an observed, fully in-bounds current and comparison month with a positive base. Matched years use Stage 06 month sets. The 2012–2013 comparison uses January–October.
- SKU concentration uses common-period sales. Buyer concentration and lifecycle measures use full histories. HHI equals 10,000 times the sum of squared member shares. The top fifth rounds the number of members up.
- The buyer table distinguishes eligible channel windows from financial profiles by historical order frequency. Buyer type is assigned across all recorded keys within each channel. Compare the same horizon and retain the eligible count. Repeat behavior does not measure acquisition cost or lifetime value.

## Reconciling gross profit

The comparison runs from Reseller to Internet for each shared currency. Removing reseller-only profit and then adding internet-only profit isolates the two assortments. For shared SKUs, use q for quantity, p for product gross profit per unit, Q for total common units and s for each SKU’s share of Q. A bar denotes the midpoint of the channel values and each difference is Internet minus Reseller.

- Volume contribution equals ΔQ × Σ(s̄ × p̄).
- Mix contribution equals Q̄ × Σ(Δs × p̄).
- Price contribution equals Σ(q̄ × Δ extended amount per unit).
- Discount and unit cost changes use the same midpoint quantities with a negative sign.
- A residual preserves differences between recorded net sales and extended amount less discount. Each complete bridge must close within 0.00001 recorded units before export.

The separate equal-volume comparison assigns each common SKU the smaller observed quantity. Multiplying that quantity by its unit profit difference gives a standardized gap. This comparison holds product weights fixed. Adding it to the bridge would double-count the same products. Underlying sale dates, territories and product versions can still differ.

## Sensitivity and checks

The price case raises realized reseller net prices by 5%. The cost case reduces product cost by 5%. The combined case applies both. The discount case recovers one quarter of the recorded discount amount. All four hold volume fixed. The internet case scales units, sales and product costs by 1.10 at fixed mix, so gross margin remains unchanged. Fractional units represent a proportional scenario. Demand response and operating expenses are outside the model.

`13_summary.csv` records the current run, input source, validation status and report digest. A failed run blocks plotting. Re-run the analysis after changing a report or moving between platforms with different line endings. The results reflect the supplied exports. The optional SQL transformation was tested on synthetic sales lines, and the live Windows SQL Server execution remains outstanding.
