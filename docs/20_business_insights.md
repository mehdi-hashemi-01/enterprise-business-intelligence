# Stage 20 | Reproduce the strategic review

[Executive report](../reports/20_executive_report.md) · [گزارش فارسی](20_strategy_fa.md) · [Offline scenario calculator](../reports/20_strategy.html)

## Run in PyCharm

1. Extract the archive into a new directory or merge its folders into the root of the Enterprise BI project. Compare the included README with any newer local changes before replacing it. The package carries the complete Stage 20 materials. Earlier README links rely on the existing repository.
2. Select your Python interpreter. In the project terminal run `python -m pip install -r requirements-stage20.txt` if dependencies are missing.
3. Run [20_run.py](../scripts/20_run.py) from PyCharm or execute `python scripts/20_run.py`. The script rebuilds 25 analysis tables, nine PNG figures and one validation table. Check for **PASS: 84 of 84 checks**.
4. Open the downloaded HTML file locally to explore the scenarios. It contains the charts and data for both languages. Changing a slider only affects its panel. The rest of the report preserves the historical analysis.

The main workflow needs neither SQL Server nor Power BI. It reads all 16 required CSV tables from `powerbi/data/` when available. With none of those inputs present it reads the equivalent compressed snapshot in `data/stage20_inputs/`. A partial Stage 19 folder raises a list of missing tables to prevent a mixed historical extract. Restore those tables or run the standalone package in its own directory.

The Markdown reports and README are reviewed historical narratives. New data, different thresholds or new scores require editorial review before publication. With Pandoc available on PATH, `python scripts/20_build_html.py` optionally rebuilds the offline page from the two reviewed Markdown reports, PNGs and scenario tables. The included page is ready to open without Pandoc.

## Evidence map

The inputs are Stage 19 AdventureWorksDW exports. The pricing shortlist came from Stage 14, the forecast assessment from Stage 15 and the finance and inventory summaries from Stages 16–18. Results link to the CSVs behind each decision.

| Decision | Evidence | Scope |
|:--|:--|:--|
| Grow profitably | [Scorecard](../reports/tables/20_scorecard.csv), [channel growth](../reports/tables/20_growth.csv), [categories](../reports/tables/20_categories.csv) | January–October 2012 and 2013, USD 100 |
| Compare channels | [Shared sales](../reports/tables/20_channel.csv), [portfolio](../reports/tables/20_portfolio.csv) | 29 Dec 2010 to 29 Nov 2013, USD 100 |
| Choose markets | [Territory detail](../reports/tables/20_territory.csv), [opportunity matrix](../reports/tables/20_opportunity.csv) | Recorded sales territory, one row per channel and territory |
| Set price tests | [Losses](../reports/tables/20_losses.csv), [pilot](../reports/tables/20_pilot.csv), [cases](../reports/tables/20_pricing_cases.csv) | Shared-period reseller USD, product versions grouped by business SKU |
| Test accessory offers | [Basket counts](../reports/tables/20_attachment.csv), [cases](../reports/tables/20_attachment_cases.csv) | Online USD bike orders, Jan–Oct 2013 |
| Retain buyers | [History](../reports/tables/20_buyers.csv), [second purchase](../reports/tables/20_retention.csv), [segments](../reports/tables/20_segments.csv) | First two tables across currencies, RFM profiles in USD |
| Control operating costs | [Finance](../reports/tables/20_finance.csv), [departments](../reports/tables/20_costs.csv), [cases](../reports/tables/20_cost_cases.csv) | USD organizations, posting blocks and closing entries |
| Check performance targets | [Budget](../reports/tables/20_budget.csv), [quotas](../reports/tables/20_quota.csv) | Matched finance only. Conditional quota totals by currency |
| Audit supply data | [Inventory](../reports/tables/20_inventory.csv), [review list](../reports/tables/20_inventory_review.csv), [forecast errors](../reports/tables/20_forecast.csv) | Product keys by negative observation count. Forecast history is independent |
| Assign responsibility | [Risks](../reports/tables/20_risks.csv), [action plan](../reports/tables/20_actions.csv), [checks](../reports/tables/20_validation.csv) | Proposed roles, ratings and decision criteria |

## Calculation rules

- Use recorded net sales and product gross profit. Reconcile all 70,147 USD lines at four-decimal precision. On 234 lines the recorded sales amount exceeds extended amount less discount by one ten-thousandth of a dollar. The total difference of USD 0.0234 remains in recorded sales.
- Calculate margin as total gross profit divided by total sales. Count distinct channel orders for the requested slice. Counts across product categories overlap. Missing months stay missing. A territory or category comparison requires activity in all ten calendar months in both years.
- Product profit changes sum to the reseller channel change. A category contribution to decline equals its change divided by the net channel change. An improving category offsets a decline. This is an accounting decomposition.
- Basket attachment counts bike orders with at least one accessories line. The lift in percentage points divided by 100 times eligible orders times historical accessory profit per attached order estimates the added gross profit. Subtract the offer cost on **every** eligible order. The break-even lift is 100 times cost per order divided by historical profit per attached order.
- For each pilot SKU, modeled unit price is the smaller of current net unit price times 1.05 and unit cost divided by 0.95. At a decline of d, modeled profit equals (new unit price minus unit cost) times original units times (1 − d). The lowest gain across tested shocks per SKU is summed separately from uniform volume shocks. The price candidates were selected using the same history. Real demand responses remain unknown.
- For cost sensitivity, multiply the two largest expense-growth departments' Block 3 costs by the assumed cut. Divide baseline operating profit plus savings by Block 3 sales. The prior-margin gap equals Block 2 margin times Block 3 sales minus modeled operating profit. Intercompany entries remain in the accounts.
- Quota keys 6, 19, 36, 98 and 100 denote AUD, CAD, EUR, GBP and USD. Compare only within a key. Sum counts across keys without adding money. Conditional employee-quarter results require verified quota currencies before operational use.
- Rank historical negative records by frequency. Include the first key that crosses 80%. Negative observations may recur on successive dates. They do not measure separate stockout events.
- Impact and severity range from limited local effect (1) to material channel-wide or financial effect (5). Effort ranges from one data review (1) to a major multi-team rollout (5). Exposure ranges from isolated (1) to widespread (5). Scores in the strategy script are proposed planning judgments. Risk equals exposure × severity. Action priority equals 2 × impact − effort. Ties use the action ID. Owners should revise ratings based on staffing, cost and timing.

## Verification

The historical reference run used both source modes and produced identical CSVs and PNGs. The 84 checks include input scope, sales identities, margin reconciliation, coverage exclusions, scenario arithmetic, action evidence and image dimensions. They do not test causal effects, a live database or native Power BI execution. The HTML controls were checked separately at desktop and mobile widths.
