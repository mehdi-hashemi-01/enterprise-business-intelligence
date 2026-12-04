# Stage 09 — Product Profitability Analysis

## Scope and inputs

The analysis uses the validated Stage 08 exports and Stage 06 matched-period baseline. It compares January–October 2012 with January–October 2013 in the seven eligible channel/currency groups. Internet AUD, CAD, GBP and USD and Reseller CAD, GBP and USD are included. Reseller AUD and EUR and Internet DEM and FRF lack the required matched observation coverage and are not included. No exchange-rate conversion or cross-currency monetary aggregation is applied. The comparison does not establish complete reporting within each month.

Required files in `reports/tables/`: `08_summary.csv`, `08_validation.csv`, `08_product_currency_growth.csv`, `08_product_version_performance.csv`, `08_category_growth.csv`, `08_reseller_loss_products.csv`, and `06_comparable_currency_years.csv`.

## Method

- Gross profit = recorded net sales less recorded product cost. Gross margin = gross profit / net sales. Neither measure includes operating expenses.
- For a continuing SKU, write gross profit as quantity times (pre-discount recorded amount per unit minus discount per unit minus cost per unit plus the recorded rounding residual per unit). Midpoint decomposition allocates the change to volume, pre-discount price, discount, cost and rounding. Each rate effect uses the mean quantity, and the volume effect uses mean unit profit. Entry and exit effects use the full signed profit of the observed period. These are accounting contributions, not causal estimates. Historical versions within a SKU can affect its average unit amounts.
- Break-even net price equals recorded cost per unit; target price equals cost per unit divided by (1 - target margin). Required increases and reductions are floored at zero. Zero denominators are undefined and exported blank.
- Comparison-period SKU/channel/currency groups are classified by sales and positive gross profit separately. Classes A and B include the item crossing cumulative 80% and 95% thresholds; non-positive values are separated. Ties follow SKU order. The matrix retains losses independently of sales rank.
- Cross-channel comparison matches SKU and currency key in the comparison period; it does not control for order size, customer mix, dates within the period, or historical version mix.
- Scenarios target only comparison-period loss-making SKU groups. Removal of discounts adds the recorded discount back to net sales, preserving source rounding. Price +5% increases net price; cost -5% reduces recorded product cost; combined applies both. Other SKUs and all quantities remain unchanged. No demand response, implementation cost or operational feasibility is modeled. These are illustrative assumptions, not recommendations or forecasts.

## Execution

Run `09_analyze_product_profitability.py`, then `09_plot_product_profitability.py` directly in PyCharm. Both use local CSV files; there is no SQL connection or source data modification. Existing dependencies (pandas, numpy, matplotlib) suffice. Validation compares previous group totals in 0.0001 amount units, loss records and category totals, verifies identities and scenario arithmetic. A failed gate writes the validation report and stops before publishing new results; do not use stale reports following a failed run.

The scripts produce twelve Stage 09 CSV reports and five PNG figures. All charts default to recorded currency key 100 (USD). Results are grouped by currency key; they are not consolidated financial statements.
