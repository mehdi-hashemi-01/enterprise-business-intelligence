### Stage 16 — Sales Target & Budget Variance Analysis

**The USD team fell short by $1.16 million in Q3 2013.** Across eight eligible sellers, sales reached 79.42% of assumed quotas. Of the same eight sellers, only employee 289 exceeded their combined Q1–Q3 quota (113.82%). The strongest Q3 result came from employee 281 (87.84%).

**Interpretation.** Sales amounts reconcile to recorded transactions. The quota table lacks a confirmed currency. Each comparison assumes the latest quota uses the seller’s sole observed sales currency that quarter and applies to reseller net sales by order date. Verify both assumptions before using these figures for compensation.

[Interactive dashboard](../reports/stage16_analysis/employee/16_dashboard.html) · [Employee comparisons](../reports/stage16_analysis/employee/16_performance.csv) · [Quarterly results](../reports/stage16_analysis/employee/16_quarters.csv) · [Budget detail](../reports/stage16_analysis/employee/16_budget.csv)

![Quarterly sales, quota, eligibility and finance coverage](../reports/stage16_analysis/employee/16_dashboard.png)

#### Actual versus target

| USD period | Eligible sellers | Actual | Assumed quota | Gap | Attainment | Met |
|---|---:|---:|---:|---:|---:|---:|
| 2013 Q1 | 8 | 5,967,194 | 6,026,000 | −58,806 | 99.02% | 4 |
| 2013 Q2 | 9 | 4,880,626 | 4,724,000 | +156,626 | 103.32% | 6 |
| 2013 Q3 | 8 | 4,479,133 | 5,640,000 | −1,160,867 | 79.42% | 0 |

Holding the team constant at eight sellers, Q2 attainment was 101.70%. Sales fell by $239,871 in Q3 while quota rose by $1 million. The larger target accounts for about 81% of the deterioration in the gap. Review how quotas were allocated alongside the sales decline. Employee 272 qualified only in Q2 during these three quarters.

![Q3 and year-to-date USD ranking](../reports/stage16_analysis/employee/16_ranking.png)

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

Of 163 quota rows, 153 employee-quarters remain after choosing the latest date and then highest quota ID. Ten have multiple versions. Nine enter the scenario. Selecting the first version changes one outcome, employee 287 in 2011 Q3, from 99.00% to 103.19%. Excluding revised targets leaves 31 successes in 97 comparisons. The [audit](../reports/stage16_analysis/employee/16_currency_audit.csv) retains exclusions. No quotas were recorded for 2011 Q2 or 2013 Q4.

![Attainment by employee and currency with unavailable cells in gray](../reports/stage16_analysis/employee/16_heatmap.png)

#### Finance budget variance

The finance window spans 29 December 2010 through 29 November 2011. It cannot explain the 2013 quota gap. Matching date, organization, department, account and currency yielded 4,846 comparisons across 28 accounts. The other 29,717 actual rows have no matching budget. AUD and EUR lack budget rows.

| Currency | Matched | Above | Below | Equal | Zero budget |
|---|---:|---:|---:|---:|---:|
| USD | 4,034 | 2,120 | 1,850 | 64 | 14 |
| CAD | 812 | 735 | 77 | 0 | 4 |

Signed variance equals actual less budget. Percentage variance uses absolute budget as denominator and stays blank for the 18 zero budgets. Above-budget expenses may indicate overspending. Account descriptions and types come from DimAccount. No automatic favorable classification is applied.

**Trade Sales (account 101, department 6)** fell short across all six organizations over twelve periods each. Organization 7 had the largest USD gap at $639,488 below budget (11.47%). Organization 3 had the largest relative USD shortfall (16.24%). Organization 8 missed its CAD budget by 651,466.32 (10.18%). Review the largest monthly gaps first, USD 205,742 for organization 7 in May 2011 and CAD 183,104.21 for organization 8 in August 2011. [Organization detail](../reports/stage16_analysis/employee/16_trade_sales.csv)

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

#### Optional policy-controlled workflow

1. Run `scripts/16_analyze_targets.py` in PyCharm for the three coverage reports and dashboard. Run `scripts/16_test.py` for synthetic checks of the comparison logic.
2. Run the updated `scripts/16_detail.py` with `USE_SQL_SERVER = False`. It uses a complete set of `targets.csv`, `sales.csv` and `finance.csv` in `data/stage16_detail` when available. Otherwise it reads the Stage 02 compressed tables in `data/processed`. The finance loader rounds each amount to four decimals before aggregation, following the SQL query's decimal scale.
3. Review the target versions and account mappings under `reports/stage16_detail`. Enter confirmed rows in the input policy files and rerun. With no approvals, the performance matrix stays empty. For SQL access, install pyodbc and ODBC Driver 18, configure CONNECTION for the Stage 04 database and set USE_SQL_SERVER to True.

#### Approval rules and outputs

- **Quota policy.** Confirm the employee key, complete calendar quarter, version ID, numeric currency key and applicability to reseller SalesAmount by order date. Verify historical employee keys before interpreting them as people. Select at most one documented version per employee-quarter. Never add revisions. Multi-currency employee-quarters stay excluded pending an agreed conversion basis. The audit may show several currencies for an excluded group.
- **Sales performance.** The pipeline aggregates sales before matching. Variance equals actual less target. Attainment equals 100 times actual divided by a positive target. The quarter table divides eligible totals, and the performance table ranks within each quarter and currency using dense ranks. The matrix CSV and PNG leave excluded cells blank. These are eligible-subset results. Check exclusions before comparing quarters.
- **Account policy.** Verify that an account is comparable across scenarios and organizational units. Set sign to 1 to preserve amounts or −1 to reverse both sides. Set favorable to 1 when higher is better or −1 when lower is better. The budget table retains the four-decimal amounts, computes normalized actual less normalized budget and divides by absolute normalized budget for percentage variance. A zero budget leaves the percentage blank. Missing sides stay visible. Avoid adding parent and child accounts or mixing currencies.

