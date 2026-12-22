### Stage 14 — Pricing & Discount Optimization Analysis

**Eliminating every recorded discount would leave 84 of 86 loss-making reseller SKUs below cost.** Stage 13 identified 77 losses among products sold in both channels. Including reseller-only items adds nine. The analysis below uses recorded USD [100] amounts from December 29, 2010 through November 29, 2013. Each currency stays separate.

#### How much could a discount review recover?

Across 249 reseller SKUs, the 86 negative results totaled **1,719,965.82** before gains on profitable items. Adding back discounts on those items closes at most **258,772.07** of their deficits at fixed volume and cost. The remaining **1,461,193.75** requires a review of base prices, costs or contract terms. This calculation caps recovery at each SKU’s loss. Stage 13’s channel-wide discount add-back also includes profitable items and gains above break-even.

![Negative reseller SKUs that remain below cost without discounts](../assets/figures/14_discount_impact.png)

Bikes accounted for 75 loss-making SKUs and 95.2% of gross losses. The first 37 SKUs across categories account for **80.05%** of losses. Reviewing only business SKU totals also hides 35,500.10 of losses on individual product versions because profitable versions offset them.

![Cumulative share of USD reseller losses](../assets/figures/14_loss_pareto.png)

#### What price covers product costs?

For BK-T79Y-46, the weighted net price was 1,194.85 and unit cost was 1,481.94. Reaching break-even would require a **24.03%** net price increase at the same unit cost. The SKU incurred the largest loss, yet a small price adjustment would still leave it well below cost.

![Weighted unit prices, costs and target prices](../assets/figures/14_price_floors.png)

For each channel, currency and SKU, divide product cost by units to obtain break-even price. Divide that price by one minus the target gross margin to obtain the minimum net price. The maximum discount rate equals one minus the minimum price divided by the recorded pre-discount unit amount. We reconstruct this amount from net sales plus discounts to preserve rounding. A blank cap means the target is infeasible even at zero discount. Use unrounded values and round price floors upward to the applicable currency increment before testing.

#### What changes under a targeted pricing policy?

Only items below the illustrative 5% margin target receive an increase, limited to the amount needed. Unlike the uniform increase in Stage 13, this rule leaves 133 SKUs unchanged. The table holds quantities and unit costs fixed.

| Maximum net price increase | Gross profit | Channel margin | SKUs below 5% |
|:--|--:|--:|--:|
| Current terms | 524,151 | 0.91% | 116 |
| 2% | 1,297,345 | 2.22% | 106 |
| 5% | 2,399,462 | 4.03% | 100 |
| 10% | 3,605,488 | 5.93% | 38 |
| No limit | 4,302,129 | 7.00% | 0 |

Under the 5% price limit, a 20% volume decline on changed items reduces modeled profit from 2.40 million to 2.35 million while raising the channel margin to 4.57%. Those items represent a smaller share of sales. Track profit and volume alongside the margin.

![Channel margin under price limits and volume shocks](../assets/figures/14_scenarios.png)

#### Which ten products should enter a pilot?

Assume ten equal-effort test slots, no substitution and independent SKU volume declines of 0%, 5%, 10% or 20%. For each loss-making SKU, rank the smallest gross profit improvement across those cases under the 5% target and 5% increase limit. Selecting the ten largest positive minimum gains maximizes their sum under these assumptions.

![Minimum modeled improvement by candidate](../assets/figures/14_pilot.png)

The ten selections improve combined gross profit by **503,775** at unchanged volume. Summing their individual worst cases yields **466,219** within this grid. Eight cover cost after repricing. BK-R79Y-48 and BK-R79Y-40 remain below cost and need a contract review. For these two, lower volume reduces losses, so the worst case can occur at unchanged volume.

Before testing, verify [invoice lines](../sql/14_pricing_review.sql), compare similar accounts and retain a control group. Monitor realized price, units, gross profit and repeat orders through a full reorder cycle. The exports do not measure demand elasticity, substitution or operating expenses. The scenarios cannot establish an optimal market price.

#### Data and validation

The CSV run reconciled 1,586 channel–currency–SKU groups against Stage 13 with [26 checks](../reports/tables/14_validation.csv). The optional SQL Server query is separate from the CSV run.

[SKU prices](../reports/tables/14_sku_pricing.csv) · [Product versions](../reports/tables/14_version_pricing.csv) · [Channels](../reports/tables/14_channel_summary.csv) · [Categories](../reports/tables/14_category_summary.csv) · [Loss ranking](../reports/tables/14_loss_priority.csv) · [Scenario grid](../reports/tables/14_scenarios.csv) · [Pilot ranking](../reports/tables/14_pilot.csv)
