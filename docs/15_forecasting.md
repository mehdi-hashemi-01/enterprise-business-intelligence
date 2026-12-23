### Stage 15 — Sales Forecasting & Demand Analysis

**The previous month was a useful benchmark for online sales. Reseller orders required more caution.** On four held-out months, the selected reseller unit model improved mean absolute error by 13% over the previous month, yet overestimated volume in all four months. Across the four monthly forecasts, that added up to 4,778 units above recorded sales. For replenishment, review open reseller orders before committing stock.

#### What can be forecast?

Units include all recorded currencies. Net sales use USD key 100 only, without conversion. The two series cover different baskets, so dividing the sales forecast by the unit forecast would give a misleading price. Sales reflect orders recorded in the warehouse. Inventory constraints, lost sales and underlying demand are unobserved.

| Channel | Consecutive whole months | Model selection | Final evaluation |
|:--|:--|:--|:--|
| Internet | Jan 2011–Dec 2013 (36) | Mar–Aug 2013 | Sep–Dec 2013 |
| Reseller | Jul 2011–Oct 2013 (28) | Jan–Jun 2013 | Jul–Oct 2013 |

February, April and June 2011 have no reseller observations. The model starts after the final gap and leaves those months unfilled. Each channel uses its own historical cutoff. Differences in test periods limit comparisons between channels.

![Observed monthly sales and trailing averages](../assets/figures/15_history.png)

Internet volume rose from 483 units in December 2012 to 4,087 in March 2013. Repeating the prior year's month missed that change and produced 93.28% WAPE in the final four months. Reseller orders occurred on just one or two dates in each test month. Check batch timing before interpreting a monthly swing as a shift in demand.

The estimated January effect for resellers was about 6,160 units above trend. Online, December shows a negative effect of about 648 units even though December 2013 recorded 5,520 units, the highest complete month in the series. The centered trend ends before that final December, so its sales cannot contribute to the December seasonal estimate. An automatic year-end stock reduction would be hard to justify from this chart.

![Exploratory monthly seasonal effects](../assets/figures/15_seasonality.png)

The additive decomposition uses a centered 12-month moving average, then averages deviations by calendar month and centers the twelve effects. Endpoints lack a full window. Only one or two observations support each monthly effect. This retrospective chart is excluded from model training.

#### How reliable were the forecasts?

At each origin, the training window expands by one month. Six one-step selection errors determine the lowest-MAE method for each series. Its identity stays fixed during evaluation, while estimates update after each new observation. The alternatives are the previous month, trailing three- and six-month means, the same month last year, simple exponential smoothing and seasonal autoregression. Smoothing selects alpha from 0.05 to 0.95 in steps of 0.05 by training squared error. Seasonal AR uses a restricted SARIMA(0,0,0)(1,0,0)₁₂ with intercept, conditional least squares, slope bounded at ±0.98 and nonnegative forecasts.

| Target | Selected method | MAE | RMSE | WAPE | Previous month WAPE |
|:--|:--|--:|--:|--:|--:|
| Internet units | Previous month | 326 | 395 | 6.32% | 6.32% |
| Internet USD sales | Three-month mean | 120,945 | 134,840 | 12.83% | 6.89% |
| Reseller units | Seasonal AR | 1,195 | 1,351 | 15.81% | 18.17% |
| Reseller USD sales | Same month last year | 196,609 | 293,719 | 10.63% | 29.38% |

MAE averages absolute errors. RMSE puts more weight on large errors. WAPE divides total absolute error by total actual sales for the same series. Positive bias means overprediction.

![Held-out WAPE for all six methods](../assets/figures/15_comparison.png)

#### Did the selected methods keep their lead?

Each teal bar identifies the method chosen before the final four months. A different method achieved the lowest one-month WAPE on each series during those months. The size of the difference matters more than the rank.

| Series | Selected WAPE | Lowest holdout WAPE | Method with lowest holdout WAPE |
|:--|--:|--:|:--|
| Internet units | 6.32% | 6.04% | Exponential smoothing |
| Internet USD sales | 12.83% | 6.89% | Previous month |
| Reseller units | 15.81% | 13.30% | Exponential smoothing |
| Reseller USD sales | 10.63% | 7.75% | Seasonal AR |

**Online sales.** Smoothing cut the average unit error by only 14 units relative to carrying the previous month forward. The larger issue was the revenue forecast. The three-month average lagged rising sales from October through December and missed November by 194,520. Carrying the previous month forward reduced monthly MAE from 120,945 to 64,943. Use that benchmark alongside the budget forecast at the next close.

**Reseller sales.** Smoothing delivered the lowest unit MAE, but it missed October by 3,175 units on the low side. Seasonal AR overshot October by 801 units. Its lower RMSE (1,351 versus 1,620) reflects the smaller extreme error. The choice depends on the cost of a large shortfall relative to holding extra stock. Track both error direction and size before changing the replenishment rule.

These alternatives merit a new evaluation window. The projections below retain the original selections so the same four months do not determine both model choice and reported accuracy.

![Rolling one-step forecasts and actuals](../assets/figures/15_holdout.png)

#### How far ahead should the team plan?

| Selected method by series | One month (4 forecasts) | Two months (3) | Three months (2) |
|:--|--:|--:|--:|
| Internet units | 6.32% | 7.87% | 11.76% |
| Internet USD sales | 12.83% | 18.32% | 22.90% |
| Reseller units | 15.81% | 12.35% | 14.59% |
| Reseller USD sales | 10.63% | 13.39% | 4.06% |

Online sales WAPE rose by about ten percentage points between one and three months. Refresh the budget monthly and treat months two and three as provisional.

For reseller USD sales, the same-month-last-year rule produces the same prediction for a given target month at every horizon. The three-month result covers only September and October. August alone contributed 573,439 of the four-month absolute error of 786,437. Excluding that miss helps explain the apparent improvement to 4.06%. Restricting the one-month score to September and October also gives 4.06%.

![Errors by forecast horizon](../assets/figures/15_horizons.png)

#### Three-month projections at the historical cutoffs

The selected methods were refitted on all eligible observations. Flat projections reflect the level-only methods. Months below are historical projections from the sample, with units rounded to the nearest unit.

| Month | Internet units | Internet USD sales | Reseller units | Reseller USD sales |
|:--|--:|--:|--:|--:|
| Nov 2013 | — | — | 9,097 | 1,413,849 |
| Dec 2013 | — | — | 12,770 | 1,758,688 |
| Jan 2014 | 5,520 | 992,382 | 17,932 | 2,953,114 |
| Feb 2014 | 5,520 | 992,382 | — | — |
| Mar 2014 | 5,520 | 992,382 | — | — |

![Historical projections with descriptive error ranges](../assets/figures/15_forecast.png)

The Internet projection repeats December’s 5,520 units and the October–December average of 992,382 in net sales. Flat lines reflect the forecast rules. The reseller January projection of 17,932 units exceeds the observed monthly peak of 15,139 by about 18%. Confirm scheduled orders before allocating that volume.

**A boundary check matters.** November 2013 was incomplete for Reseller, but the available records already show 10,264 units and 2,037,059 in USD sales. Both exceed the October-origin point forecasts. Recorded revenue even exceeds the plotted upper range. Keep the partial month outside scoring and reconcile the available invoices before using the projections.

Bands use the upper empirical 80th percentile of absolute rolling errors at each horizon, clipped at zero on the lower side. They pool selection and evaluation windows (10, 8 and 6 errors). Model selection and overlapping targets limit their interpretation. They provide a historical stress range without a calibrated probability of coverage.

#### Reproduction and checks

Run the analysis, plots and optional leakage test in PyCharm. The scripts read both Stage 06 monthly files from the reports folder or the supplied snapshot. All 35 checks passed. Tripling holdout observations in a temporary copy left model selection and forecasts made before the holdout unchanged. The [optional SQL query](../sql/15_monthly_sales.sql) is available for a separate source check and has not been run on a live server.

[Month eligibility](../reports/tables/15_coverage.csv) · [Decomposition](../reports/tables/15_decomposition.csv) · [Rolling forecasts](../reports/tables/15_backtest.csv) · [Metrics](../reports/tables/15_metrics.csv) · [Selection](../reports/tables/15_selection.csv) · [Projections](../reports/tables/15_forecast.csv) · [Validation](../reports/tables/15_validation.csv)

