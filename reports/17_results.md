# Inventory review through 2014-06-30

Of 606 product keys, 606 had a closing observation. 0 had less than 14 days of cover under both the 30-day and 90-day issue rates.

| Days | Measurable cover | Below 7 | Below 14 | Below 30 | No issues | Median unit turns |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | 0 | 0 | 0 | 0 | 606 | 0.00 |
| 90 | 0 | 0 | 0 | 0 | 606 | 0.00 |
| 365 | 166 | 30 | 32 | 32 | 440 | 0.00 |

Threshold counts overlap. Turns refer to each window and are not annualized.

![Coverage](../assets/figures/17_coverage.png)

## Balance checks

0 of 775,680 consecutive-day checks failed the closing-balance equation. There were 0 gaps and 1,532 runs of negative balances. Review exceptions and posting conventions before using the issue rates to set purchase quantities.

![Flows](../assets/figures/17_flows.png)

## Priority for review

Check nonpositive balances and missing snapshots separately. The table shows positive balances with low cover under both issue rates.

| Product key | Closing units | Cover at 30-day rate | Cover at 90-day rate |
|---|---:|---:|---:|

[All product keys](tables/17_review.csv) · [Balance exceptions](tables/17_exceptions.csv)
