# Stage 08 — Product & Category Performance Analysis

Stage 06 identified a rise in internet unit sales and a fall in the recorded average selling price in 2013. Stage 07 showed that both orders and basket size contributed to this growth. Stage 08 returns to individual sales lines to examine which products account for those changes and which reseller products contribute to gross losses.

## Run in PyCharm

Keep the existing warehouse and previous reports. Extract the package into the repository root. Set `SERVER`, `DATABASE` and `ODBC_DRIVER` at the top of `scripts/08_analyze_product_performance.py` to the same working settings as Stage 06. Run that file, check `08_summary.csv` and `08_validation.csv`, and then run `scripts/08_plot_product_performance.py`. The SQL query only reads `bi.vFactSales`, `bi.vDimProduct` and `dw.DimCurrency`. It does not create, drop or update tables.

Dependencies: pandas, NumPy, matplotlib and pyodbc. Install any missing packages in the PyCharm interpreter. SQL Server and the local ODBC driver must be available.

The script needs the existing Stage 05–07 summary reports, both Stage 05 sales KPI reports, `06_monthly_sales.csv`, `06_comparable_channel_years.csv` and `06_comparable_currency_years.csv`. No new dataset is required.

## Analysis rules

- The sales line key is channel, order number and line number. Product attributes are joined by `ProductKey` with left joins to preserve the source population. Product performance is also summarized by `ProductAlternateKey` (SKU), using the surrogate key as a fallback if the business key is missing. All observed names are retained; historical product versions are available in a separate report.
- Product and category reporting uses all observed dates and the shared date bounds of the two channels. Category attributes come from the product version on each transaction, with unclassified rows preserved. A product version is not a distinct business SKU.
- Growth analysis uses January–October 2012 and 2013, the matched months in Stage 06. Unit growth is independent of currency. Monetary comparisons are restricted to channel/currency groups marked AVAILABLE in the matching Stage 06 report. No currency conversion is applied.
- A SKU not observed in one comparison period contributes zero recorded units and sales to that comparison only. COMPARISON_ONLY and BASE_ONLY do not establish launch or discontinuation dates. Unobserved months are not imputed as zero demand.
- Gross profit = recorded net sales less recorded product cost. Gross margin = gross profit / net sales. Average selling price (ASP) = net sales / units. Ratios are computed from group totals. Product or category order counts overlap when an order contains multiple products; do not sum these counts across groups.
- Monetary source fields are carried as integer units of 0.0001 inside Python for reconciliation and exported as four-decimal amounts. Ratio and decomposition calculations use floating point; they are descriptive accounting identities rather than causal estimates.
- Pareto and ABC are based on recorded net sales within each channel/currency/scope. Products are ordered by descending sales, with SKU as a deterministic tie-breaker. A contains products with a cumulative share before the product below 80%; B contains those with prior share from 80% to below 95%; C contains the rest. The threshold-crossing product is retained in the earlier class. Zero-sales products are C; groups with zero total sales are undefined. These are sales-based classes, not stock or profit classes.
- Loss products are reseller SKUs with negative aggregated gross profit in the common period, Jan–Oct 2013 or November 2011. Pre-discount gross profit = extended amount less product cost. A negative pre-discount figure indicates that removing recorded discounts alone would not have eliminated the recorded gross loss. The analysis does not measure overhead or net profit.

## ASP decomposition

For each eligible channel/currency group, let `w0`, `w1` be the SKU shares of unit volume and `p0`, `p1` the recorded SKU ASPs. Overall ASP is the sum of share times SKU ASP. Let `r` be the midpoint of the two overall ASPs.

For SKUs observed in both periods:

- Mix contribution = `(w1 - w0) * ((p0 + p1) / 2 - r)`.
- Within-SKU price contribution = `(p1 - p0) * (w0 + w1) / 2`.

For SKUs observed in the comparison period only, entry contribution = `w1 * (p1 - r)`. For SKUs observed in the base period only, exit contribution = `-w0 * (p0 - r)`.

The four signed contributions sum to the overall change in ASP, since the total unit shares in each period are one. Centering on the same reference ASP makes entry/exit contributions relative to a stated benchmark. The within-SKU term may include differences in discounts, sales territory, customer mix or transaction terms, not just list price changes. SKU identity is based on the recorded alternate key; it does not depend on the unreliable product effective intervals.

## Outputs

All reports are CSVs in `reports/tables/` and figures are PNGs in `assets/figures/`. A successful run publishes 12 reports; five figures are generated separately.

| Report | Contents |
|---|---|
| `08_product_performance.csv` | SKU-level sales, costs, margins, order counts, shares and ABC classes |
| `08_product_version_performance.csv` | ProductKey-level attributes and measures |
| `08_category_performance.csv` | Category and subcategory metrics by scope and currency |
| `08_product_unit_growth.csv` | Unit change by SKU and channel, across currency keys |
| `08_category_unit_growth.csv` | Unit change by category and channel, across currency keys |
| `08_product_currency_growth.csv` | Matched-period monetary and volume changes by SKU |
| `08_category_growth.csv` | Matched-period monetary and volume changes by category |
| `08_product_mix_detail.csv` | SKU-level ASP contributions and unit shares |
| `08_product_mix_summary.csv` | ASP bridge totals and SKU observation counts |
| `08_reseller_loss_products.csv` | Loss-making SKUs and pre-discount loss flags |
| `08_summary.csv` | Population, period, validation status and group count |
| `08_validation.csv` | Reconciliation results and the ASP decomposition identity |

Figures: category unit growth, internet product growth, USD-key ASP drivers, reseller loss products and USD-key sales concentration. Currency key 100 is used for the monetary figures; the CSV reports cover all eligible keys.

## Validation and status

The query is aligned with the actual Stage 04 reporting view definitions. The Python calculation and plotting pipeline was tested on 80 synthetic lines with continuing, entering and exiting SKUs, a SKU represented by different product keys, and loss-making products. All 555 fixture checks passed and all five plots rendered. An intentional amount corruption was rejected. The actual warehouse execution returned 3,234 successful checks and no failures. The 555 count refers only to the earlier synthetic fixture. The exported reports were independently reconciled against Stage 05 and Stage 06 with 819 further comparisons, including 35 ASP bridge checks. See the README for the actual findings.

If a check fails, inspect `08_validation.csv` before using any reports. Previously published result files may still exist after a failed rerun; the plot script checks both validation and summary status.
