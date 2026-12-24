### Stage 17 — Inventory & Supply Chain Performance Analysis

**All 606 product keys had positive balances on 30 June 2014, but none recorded an outbound unit in the preceding 90 days through that date.** This makes the last quarter a poor basis for replenishment decisions. The first step is to check when movement reporting stopped and whether the closing balances continued to update.

#### What the 90-day figures mean

| Measure | Result | Interpretation |
|---|---:|---|
| Positive balances on 30 June | 606 of 606 | Every observed key had stock on the books. |
| Keys with recorded outbound units | 0 of 606 | “No issues” in the chart means no units issued from inventory. |
| Median unit turns | 0.00 | Outbound units were zero for all 606 eligible keys. |
| Keys with measurable days of cover | 0 of 606 | The daily issue rate was zero, so the 7-, 14- and 30-day thresholds cannot classify any key. |

![Days of cover and unit turnover for the 90 days ending 30 June 2014](../assets/figures/17_coverage.png)

Unit turns divide units issued during the window by the mean daily closing balance for each product key. Days of cover divide closing units by average daily issues, including days with no issues. A zero numerator gives zero turns. A zero denominator leaves coverage undefined. The results cannot establish whether replenishment was adequate or whether customer demand disappeared.

#### When did activity change?

![Monthly inventory receipts, issues and the share of negative product records](../assets/figures/17_flows.png)

Receipts fluctuated more than issues in early 2013. Both series fell sharply after November, when each was near 15,500 units. They reached roughly 5,500 units in December and 2,000 in January 2014, then stayed at zero from February through June. The share of negative product records peaked near 1.5% in November 2013 and fell to zero by February 2014.

The two changes coincided. Fewer negative balances alone cannot demonstrate better service when movement records have also gone quiet. The chart checks for observations on each calendar date across the dataset. It cannot verify that every movement was captured.

#### Which products warrant review?

Across 776,286 product-date records from 28 December 2010 to 30 June 2014, 3,319 balances were negative (0.4275%). They affected 115 of 606 product keys (18.98%). The first 23 keys ranked by frequency accounted for 2,658 records (80.08%). The first nine alone accounted for 70.92%.

![Frequency and cumulative share of negative inventory records by product key](../assets/figures/17_negative_history.png)

| Product key | Negative records | Lowest balance in units | Review priority |
|---|---:|---:|---|
| 477 | 360 | −346 | Most frequent negative balance |
| 480 | 340 | −104 | Second most frequent |
| 471 | 13 | −494 | Deepest deficit, outside the first 23 |

Start with keys 477 and 480, which together account for 21.09% of negative observations. Include key 471 in the same review because a frequency ranking understates the size of its deficit. A run of negative days can reflect one unresolved discrepancy. These counts do not measure separate stockouts or lost orders. Multiple keys may also represent different versions of one SKU.

#### Checks before setting replenishment levels

1. Compare the last nonzero receipt and issue dates in the source system with the warehouse extract. Check whether balances were carried forward after January 2014.
2. For consecutive dates, reconcile the previous balance plus receipts less issues to the closing balance. Inspect adjustments and posting dates for the priority keys. Keep gaps separate.
3. Recalculate 30- and 90-day cover at the last verified active cutoff and disclose that date. Check lead times, open orders and backorders before using the results to set replenishment thresholds.

[Review priorities](../reports/tables/17_negative_priority.csv) · [Daily analysis](../scripts/17_inventory.py) · [SQL Server cross-check](../sql/17_inventory.sql)
