# Stage 10 — Customer segmentation and RFM

## Scope

Use the deployed `EnterpriseBI_Portfolio` warehouse and the validated Stage 05 all-time sales report. This stage uses all observed sales dates, not the matched January–October periods of Stage 09. It does not update the database. The source is a fictional sample business.

The expected baseline is 121,253 sales lines, 31,455 distinct channel-orders and 274,776 units across 11 channel/currency groups. The known last order date is 2014-01-28; the historical RFM reference is calculated as the maximum observed order date plus one day (expected 2014-01-29). Actual distinct buyer counts and segment results are pending a local warehouse run.

## Grain and measures

- Source: `bi.vFactSales`, `dw.DimCurrency`, `dw.DimCustomer`, `dw.DimReseller`.
- An order is identified by sales channel and order number. All its lines must agree on buyer, order date and currency key.
- The scoring grain is channel, recorded currency key and buyer surrogate key. Internet customers and resellers are distinct populations, even if numeric keys overlap. Alternate-key duplication and missingness are reported; they are not silently merged into a new identity.
- A buyer with multiple currency keys can occur in multiple RFM groups. The channel-wide behavioral table counts buyers once per channel and contains no monetary measures. Currency-group buyer counts are not additive measures of distinct people or organizations.
- Recency is calendar days since the last observed order in that group. Frequency counts distinct orders. Monetary is recorded net sales, excluding tax and freight. Gross profit is sales less recorded product cost. Gross margin is summed gross profit divided by summed net sales, undefined for nonpositive revenue.
- Monetary values are extracted as scaled integers (four decimal places), reconciled exactly to Stage 05 at the currency-group grain, and converted back to recorded amount units in the published files. No exchange rate conversion is performed.
- Master buyers with no observed orders are retained in the coverage counts, not assigned zero-value RFM scores. No names, contact details, exact birth dates or addresses are published. Buyer surrogate identifiers are used only for the fictional sample; aggregate reports are preferable for public reporting.

## Scoring and segments

Scores use the average rank of tied observations within a channel/currency group. For recency the rank is descending (lower days receive higher ranks); frequency and monetary ranks are ascending. The score is `ceil(5 * (rank - 0.5) / n)`, bounded to 1–5. All-equal values get score 3, not an arbitrary ordering. Groups with fewer than 30 observed buyers retain their measures but are labeled `Insufficient group size`. Score levels can be absent when values are tied. The threshold is an analytical choice, not a significance test.

Rules are evaluated from top to bottom, with the first matching rule winning:

| Segment | Rule | Illustrative action |
|:--|:--|:--|
| Champions | R >= 4, F >= 4, M >= 4 and more than one order | Retention and service quality |
| Loyal Customers | R >= 3, F >= 4 and more than one order | Loyalty and repeat purchase offers |
| Recent One-time Buyers | R >= 4 and exactly one order | Encourage a second purchase |
| At Risk | R <= 2, F >= 3 and more than one order | Investigate lapse and appropriate reactivation |
| High Value | M >= 4 | Assess cross-sell and retention opportunities |
| Inactive | R <= 2 | Review whether outreach is appropriate |
| Regular Customers | Remaining scored buyers | Monitor and test relevant offers |
| Insufficient group size | Fewer than 30 buyers in group | Report metrics without scoring |

These labels are relative to the group, not absolute recency cutoffs or a churn model. The same scores in different currencies or channels do not imply equal amounts or purchasing behavior. A group whose sales ended years before the reference date can have a high relative recency score; consult `10_rfm_readiness.csv` and actual recency days before interpreting a label such as Recent or Champions. DEM and FRF are historical recorded currency keys, not evidence of present-day activity. Reseller results are descriptive B2B segments and should not be used as consumer marketing segments.

## Additional analyses

- Repeat buyers and one-order buyers are identified from observed orders, not from lifetime purchase history.
- Concentration ranks buyers by recorded net sales within each group. Top 1%, 5%, 10% and 20% select `ceil(n * fraction)` buyers, with buyer key as a deterministic tie breaker. The report shows the actual fraction selected.
- Demographic profiles use master attributes as available, not verified historical attributes at each order date. Age is derived at the reference date from valid birth dates and exported only as aggregate age bands. Unknown values stay visible. Counts are by buyer/currency group and segment, not unique channel-wide buyers.
- Gross profit does not include marketing, overhead, service or acquisition costs. RFM monetary value is not customer lifetime value. Historical coverage limitations, sparse dates for Reseller and partial years remain relevant. No causal marketing recommendation or churn probability is established.

## Run in PyCharm

1. Keep the existing Stage 05 validated CSVs in `reports/tables/` and use the working SQL Server database from the previous stages.
2. Edit the connection constants in `scripts/10_analyze_customer_segmentation.py` if needed. The default uses the previously established local server and Windows Authentication. The trusted certificate option is for the local development database.
3. Run `10_analyze_customer_segmentation.py`. Check `10_summary.csv` and `10_validation.csv` for PASS. The summary is marked NOT_VALIDATED at the start; a failed check writes the validation report and stops before publishing new analytical tables. Do not rely on older analytical files after a failed run.
4. Run `10_plot_customer_segmentation.py` after PASS. It uses the CSV files only; the default chart currency is USD key 100. All groups remain in the reports.

Dependencies: pandas, numpy, matplotlib and pyodbc (already used in previous stages; no new dependencies).

## Output files

| Report | Contents |
|:--|:--|
| `10_customer_rfm.csv` | Per-buyer/currency RFM measures, scores, segment, margin and repeat flag |
| `10_buyer_behavior.csv` | Channel-wide buyer order counts, dates, recency and currency count; no monetary amounts |
| `10_buyer_coverage.csv` | Master and observed buyer counts, repeat buyers and alternate-key profile |
| `10_segment_summary.csv` | Segment counts, medians, revenue, profit and shares |
| `10_currency_group_summary.csv` | Group totals and buyer characteristics |
| `10_rfm_readiness.csv` | Date coverage, score levels, group size and scoring availability |
| `10_customer_concentration.csv` | Top buyer shares of recorded sales |
| `10_demographic_profile.csv` | Aggregate segment profiles and unknown attribute counts |
| `10_summary.csv` | Historical reference, overall counts and run status |
| `10_validation.csv` | Validation outcomes; financial controls are in scaled integer units |

Figures: `10_rfm_segments.png`, `10_rfm_score_matrix.png`, `10_customer_concentration.png`, `10_segment_profitability.png`, `10_buyer_frequency.png`, `10_customer_age_profile.png`.

## Validation and testing

The Python logic was exercised on 765 synthetic sales lines representing 383 orders, 90 distinct channel-buyers and 120 buyer/currency groups. All 144 configured checks passed, and all six plots rendered. The test included ties, repeated orders, multiple currency keys, buyers with no sales, insufficient scoring groups and negative gross profits. Deliberate profit and order-buyer inconsistencies were rejected. The SQL field names were checked against the Stage 04 view and table definitions; live SQL Server execution and actual customer results have not been verified. No synthetic results are published as project findings.
