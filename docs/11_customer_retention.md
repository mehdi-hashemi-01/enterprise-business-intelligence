# Stage 11 — Customer retention and cohort analysis

## Scope

This stage extends Stage 10 from static buyer segmentation to observed purchasing behavior over time. It uses the full recorded sales history, not the matched-period monetary comparisons of Stages 08–09. The SQL extraction is read-only and contains no monetary or personal contact fields.

The expected Stage 10 baseline is 121,253 sales lines, 31,455 distinct channel-orders, 274,776 units, 18,484 internet customers, 635 resellers and 19,521 buyer/currency profiles. The historical global reference date is 2014-01-29. The actual local Stage 11 run reconciles this baseline. The Stage 10 buyer summaries alone cannot reconstruct interior order dates.

## Grain and observation rules

- An order is the distinct pair (sales channel, sales order number). All lines must agree on buyer, order date and recorded currency key; conflicting metadata or duplicate lines fail validation.
- A buyer is identified by (sales channel, buyer surrogate key). Separate customer and reseller populations remain separate. Orders across currencies can be counted together because these are nonmonetary activity measures.
- The acquisition month is the month of the first **observed** order. It may be different from the first lifetime order because the available history is left-censored. Buyers without observed orders are excluded from cohort analysis.
- Each channel has its own minimum and maximum observed order date. The calendar records `OBSERVED_IN_BOUNDS` (at least one order, full calendar month inside bounds), `PARTIAL_BOUNDARY`, `UNOBSERVED` (no orders within bounds) or `OUTSIDE_BOUNDS`.
- An observed month or a date interval within the bounds does not establish that the source has complete reporting. Missing months are unknown, not zero sales. These conservative eligibility rules are descriptive, not an assertion of true exposure.
- Buyer-level exports contain surrogate identifiers for the fictional sample only; neither names nor addresses are extracted.

## Monthly retention

For a cohort of buyers whose first observed order occurred in calendar month C:

`Retention(C, M) = distinct cohort buyers with >=1 observed order in C + M / distinct buyers in C × 100`

M0 is the acquisition month; M1 through M12 are subsequent calendar months. An eligible M0 is 100% by definition, not an estimate of customer retention beyond acquisition.

A rate is published only when the acquisition and target months and all intermediate months are observed and fully inside the channel date bounds. Partial boundaries, unobserved months, gaps in follow-up and targets beyond the channel history are marked in `cell_status`. Raw observed buyer counts are retained when the target month is observed (including partial boundary months), but no comparable rate is calculated for ineligible cells. A zero in an eligible cell means that no cohort buyers have a recorded order in that observed month.

The age summary weights by cohort size and shows the eligible cohort and buyer denominators for each age. The eligible composition changes between M1 and M12; the pooled line is not a fixed-population survival curve. Monthly retention is not necessarily monotonic because buyers can skip months and return.

## Fixed-window repeat purchase

A second distinct order is identified by sorting by channel, buyer, order date and order number. Two orders on the same recorded date have a time-to-second order of zero days; the data do not contain the time-of-day order sequence.

For a fixed horizon H (30, 60, 90, 180 or 365 days), a buyer is eligible if:

1. The first observed order is in an observed, fully in-bounds acquisition month.
2. The date interval from first observed order through first order + H falls within that channel's date bounds.
3. Every calendar month touched by that interval contains observed activity in that channel.

A follow-up interval may end within a partial boundary month if its exact end date is no later than the last observed order date. The stricter full-calendar-month rule applies to monthly cohorts, not day intervals.

A second order on or before the horizon end date counts as a repeat. Otherwise the status is no repeat observed within that eligible window. Buyers with insufficient observation time or missing-month exposure have a blank outcome, even if a repeat was already observed; this avoids outcome-dependent eligibility. Repeat rates use only the eligible population and retain the excluded counts by reason.

Horizon rates can differ non-monotonically because the denominator changes. The script additionally validates nested eligibility and monotonic repeat indicators for the same eligible buyers. Time-to-second quantiles and the distribution are conditional on an observed second order, including all observed repeaters; they are not survival estimates and can be affected by gaps or right censoring.

## Monthly customer lifecycle

- First-observed buyers: buyers whose first observed order occurs in the current calendar month.
- Returning buyers: other distinct buyers active in that month. These are mutually exclusive monthly counts, not counts of repeat orders.
- Previous-month return rate: intersection of the current/previous month active buyer sets divided by prior-month active buyers, only if both months qualify as observed and in bounds.
- Reactivation event: a subsequent observed order at least 90 calendar days after the previous observed order, with all touched months observed and both endpoints inside bounds. Multiple events per buyer are possible. Gaps through unobserved months are excluded, not counted as either reactivation or non-reactivation.
- Inactivity: days since the last observed order measured at each channel's last observed date. The 90- and 180-day shares include all observed channel buyers when the corresponding trailing interval is eligible. The separate global reference recency is retained for comparison with Stage 10.

Reactivation and inactivity are descriptive historical indicators, not verified churn, customer status today or causal outcomes of a marketing campaign. The channels have different buyer types and historical coverage.

## Run locally

Dependencies: pandas, numpy, matplotlib and pyodbc; no new dependencies beyond the earlier project stages.

1. Copy the files into the existing repository. Keep the four validated Stage 10 files in `reports/tables/`: `10_summary.csv`, `10_validation.csv`, `10_buyer_behavior.csv` and `10_customer_rfm.csv`.
2. Run `scripts/11_analyze_customer_retention.py` in PyCharm. The server, database, driver and Windows Authentication settings match Stage 10. Change the connection constants only if your working SQL Server settings differ.
3. Check `11_summary.csv` and `11_validation.csv` for PASS. The summary is reset to NOT_VALIDATED before any extraction, and PASS is published only after all reports are written. A failing validation writes its diagnostic and stops. Do not rely on older analytical files after a failed run.
4. Run `scripts/11_plot_customer_retention.py` after PASS; the plotting script needs no SQL Server connection.

## Output files

| Report | Contents |
|:--|:--|
| `11_calendar_coverage.csv` | Channel calendar, observation status, distinct ordering days and activity |
| `11_buyer_lifecycle.csv` | Buyer first, second and last dates, order counts, recency, horizon eligibility and repeat flags |
| `11_cohort_retention.csv` | Acquisition-month × age grid, raw counts, eligibility and retention rate |
| `11_cohort_age_summary.csv` | Pooled weighted retention with eligible cohort and buyer denominators |
| `11_repeat_windows.csv` | Channel-wide and acquisition-cohort fixed-day repeat measures and exclusions |
| `11_monthly_lifecycle.csv` | First-observed, returning, prior-month returning and reactivation activity |
| `11_lifecycle_summary.csv` | Observed repeat timing, qualifying order gaps, reactivation and inactivity |
| `11_summary.csv` | Run scope, reference date and validation status |
| `11_validation.csv` | Baseline reconciliation and analytical checks |

Figures: `11_internet_cohort_retention.png`, `11_reseller_cohort_retention.png`, `11_cohort_age_retention.png`, `11_fixed_window_repeat.png`, `11_monthly_buyer_activity.png`, `11_time_to_second_order.png`, `11_reactivation_inactivity.png`.

## Validation and testing

The analysis checks line and order grain, matches each channel-buyer and buyer/currency profile to Stage 10 counts and first/last dates, checks reference date and transaction totals, then checks monthly acquisitions, cohort sizes, active-buyer partitions, unavailable-cell handling, window numerator/denominator rollups, shared-buyer monotonicity and reactivation eligibility.

Offline testing on 72 synthetic lines representing 36 orders, 15 channel-buyers and 29 buyer/currency profiles passed all 130 configured checks. Explicit edge cases included same-day orders, multiple currency keys, partial boundary months, an unobserved interior month, reactivation eligibility and a censored follow-up interval. A duplicate order line and a modified Stage 10 buyer order count were correctly rejected. All seven PNG figures rendered from the synthetic reports. The SQL query uses the fields already used in the Stage 10 extraction. The actual local execution subsequently passed all 130 configured checks. All seven result PNGs were regenerated from the nine submitted CSV reports. No synthetic results are published as project findings.


## Actual execution results

| Scope | Result |
|:--|--:|
| Observed channel-buyers | 19,119 |
| Distinct channel-orders | 31,455 |
| Acquisition cohorts | 65 |
| Eligible retention cells | 632 / 845 |
| Configured checks passed | 130 / 130 |

Internet repeaters have a conditional median second-order interval of 369 days, versus 92 days for resellers. For 537 of the 605 observed repeat resellers, the interval is exactly 91 or 92 days. The eligible 180-day repeat rates are 1,342 / 12,489 (10.75%) and 376 / 427 (88.06%), respectively. Annual first-observed internet acquisition rises from 3,225 in 2012 to 12,523 in 2013. A 90-day reactivation indicator cannot distinguish normal quarterly reseller replenishment from actual recovery of a previously lost customer.

The uploaded outputs were also independently reconciled against Stage 10 buyer reports and Stage 06 calendar/order metrics. The review recalculates 95,595 individual horizon statuses and flags, 335 grouped window rows, verifies all 845 cohort-cell denominators, statuses and rates (and known-date lower bounds), and checks the 26 pooled age summaries and reconstructible lifecycle and inactivity measures. The review is based on exported reports and cannot reproduce every intervening order date from the buyer-level summary; the SQL extraction was not independently rerun. See the [README results](../README.md#stage-11--customer-retention-and-cohort-analysis).
