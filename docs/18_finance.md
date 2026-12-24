### Stage 18 — Financial Performance & Profitability Analysis

**USD sales grew 9.23%, but operating profit fell 1.89%.** In the last reporting block, higher sales generated an extra $1.31 million of gross profit. Operating expenses rose by $1.43 million, leaving operating profit $118,698 lower. Salaries accounted for $722,414 of the expense increase and commissions for another $195,727.

![USD financial dashboard comparing profits, costs and margins](../assets/figures/18_dashboard.png)

#### What changed in the five USD organizations?

| USD millions except ratios | Block 1 | Block 2 | Block 3 |
|---|---:|---:|---:|
| Net sales | 16.100 | 23.193 | 25.334 |
| Cost of sales | 5.385 | 7.011 | 7.840 |
| Gross profit | 10.714 | 16.182 | 17.494 |
| Operating expenses | 6.429 | 9.901 | 11.331 |
| Operating profit | 4.285 | 6.281 | 6.162 |
| Net income | 3.250 | 4.607 | 4.753 |
| Gross margin | 66.55% | 69.77% | 69.05% |
| Operating expenses / net sales | 39.93% | 42.69% | 44.73% |
| Operating margin | 26.62% | 27.08% | 24.32% |
| Net margin | 20.19% | 19.86% | 18.76% |

The operating margin lost 2.76 percentage points between blocks 2 and 3. Gross margin fell 0.72 points and the expense ratio rose 2.04 points. Net income still grew 3.17% as recorded taxes fell by $262,917 and other income net of expenses rose by $2,000. The tax change explains why net income and operating profit moved in opposite directions.

#### Where to investigate

Department keys 1 and 6 accounted for $747,784 and $642,895 of the USD operating expense increase. Together they explain 97.26% of the net increase. Start with salary and commission postings in those groups and compare staffing and cost allocations across blocks. Departments and account categories are two views of the same spending.

Organization 7 contributed $3.15 million of operating profit, about 51% of the USD result. Organization 4 improved by $838,538, partly offsetting declines at organizations 5 and 3 of $574,435 and $557,124. Organization 6 reported a $62,960 loss in block 3. Review its seven department groups before comparing its overhead with smaller offices.

![Organization operating margins and USD expense composition](../assets/figures/18_organizations.png)

#### How did the currency groups differ?

| Block 3 | Organizations | Net sales | Operating profit | Operating margin | Block 2 margin |
|---|---:|---:|---:|---:|---:|
| USD | 5 | 25,333,751 | 6,162,229 | 24.32% | 27.08% |
| CAD | 1 | 10,504,773 | 3,514,255 | 33.45% | 37.50% |
| EUR | 2 | 6,664,646 | 1,680,557 | 25.22% | 8.94% |
| AUD | 1 | 3,377,807 | 128,883 | 3.82% | Unavailable |

CAD gross profit increased by only 7,506 while operating expenses increased by 357,632. EUR operating margin rose 16.28 percentage points. AUD has one block of history. Its first posting combined net sales of 52,336 with an operating loss of 192,551, so the very low starting margin deserves a separate check.

![Margins by regular posting sequence for each currency](../assets/figures/18_trend.png)

#### Did operating profit meet budget?

Only 4,846 rows match a budget on date, organization, department, account and currency. All fall between 29 December 2010 and 29 November 2011. Comparing the matched lines avoids treating missing budgets as zero.

| Matched lines | Rows | Actual operating profit | Budget | Gap | Margin gap |
|---|---:|---:|---:|---:|---:|
| USD | 4,034 | 4,300,199 | 5,583,900 | −1,283,701 | −4.69 pp |
| CAD | 812 | 1,792,945 | 2,713,850 | −920,905 | −11.23 pp |

USD net sales fell $1,686,038 short of budget. Lower cost of sales recovered $551,574, while additional operating expenses cost $149,237. In CAD, expenses exceeded plan by 673,339, slightly more than the sales shortfall of 653,786. No EUR or AUD budget appears in the extract.

![Operating profit differences on matched budget lines](../assets/figures/18_budget.png)

The complete first block also contains 185 USD and 37 CAD operating entries outside the matched comparison, including closing entries. These lower operating profit by 15,120.50 and 3,031.69 respectively. This reconciles the matched results with the full statement.

#### Reporting basis and checks

- The Stage 16 finance extract contains 34,563 actual rows and 4,846 corresponding budgets. It already includes the organization currency key and scenario split. DimAccount supplies the hierarchy. Organization and department labels use numeric keys. Each currency stays separate. Intercompany sales remain included, so the figures describe recorded activity before consolidation.
- The 36 dates with trade sales include multiple postings in some calendar months. Each analytical block groups 12 consecutive regular dates and the closing entries that follow. Block 1 spans 29 Dec 2010 through 28 Dec 2011, block 2 spans 29 Dec 2011 through 27 Dec 2012, and block 3 spans 28 Dec 2012 through 28 Dec 2013. These are analytical cutoffs. The trend chart shows regular dates only.
- Each posted leaf inherits the signs along its path to Net Income (47). Trade and intercompany sales less returns and discounts give net sales. Subtract standard cost and cost variances for gross profit, then operating expenses for operating profit. Add net other income and deduct taxes for net income. Ratios divide totals by positive net sales. Balance sheet and statistical entries stay outside the statement.
- Cumulative net income agreed with Current Retained Earnings (46) at all **276 organization-date checks** to four decimal places. Closing adjustments offset in net income but affect operating expenses. The budget analysis stops at operating profit because the budget does not cover the full income statement.

[Statements](../reports/tables/18_statements.csv) · [Organizations](../reports/tables/18_organizations.csv) · [Department detail](../reports/tables/18_department_detail.csv) · [Budget drivers](../reports/tables/18_budget_drivers.csv) · [Earnings reconciliation](../reports/tables/18_earnings_check.csv) · [Posting calendar](../reports/tables/18_calendar.csv)
