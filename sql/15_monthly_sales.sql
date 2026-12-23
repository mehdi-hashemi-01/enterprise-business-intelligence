-- Optional SQL Server cross-check of observed months against Stage 06.
-- Missing sales do not establish zero demand. Retain the Stage 06 calendar flags.
SELECT f.SalesChannel AS sales_channel,
       DATEFROMPARTS(YEAR(f.OrderDate),MONTH(f.OrderDate),1) AS period_start,
       COUNT(DISTINCT CAST(f.OrderDate AS date)) AS observed_order_days,
       SUM(CAST(f.OrderQuantity AS bigint)) AS units_sold,
       SUM(CASE WHEN f.CurrencyKey=100 THEN CAST(f.SalesAmount AS decimal(19,4)) END) AS usd_net_sales
FROM bi.vFactSales AS f
GROUP BY f.SalesChannel, DATEFROMPARTS(YEAR(f.OrderDate),MONTH(f.OrderDate),1)
ORDER BY sales_channel, period_start;
