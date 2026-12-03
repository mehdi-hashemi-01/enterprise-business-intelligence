-- Channel-only activity. Never sum monetary values across currency keys.
WITH scope AS (
    SELECT CAST(? AS varchar(5)) AS period_grain,
           CAST(? AS date) AS start_date, CAST(? AS date) AS end_date
), period_lines AS (
    SELECT s.*, CASE WHEN p.period_grain = 'YEAR'
        THEN DATEFROMPARTS(YEAR(s.OrderDate), 1, 1)
        ELSE DATEFROMPARTS(YEAR(s.OrderDate), MONTH(s.OrderDate), 1) END AS period_start
    FROM [bi].[vFactSales] AS s CROSS JOIN scope AS p
    WHERE s.OrderDate >= p.start_date AND s.OrderDate < DATEADD(day, 1, p.end_date)
)
SELECT period_start, SalesChannel AS sales_channel,
       COUNT_BIG(*) AS sales_lines, COUNT_BIG(DISTINCT SalesOrderNumber) AS order_count,
       SUM(CONVERT(bigint, OrderQuantity)) AS units_sold,
       MIN(CONVERT(date, OrderDate)) AS first_order_date,
       MAX(CONVERT(date, OrderDate)) AS last_order_date,
       COUNT_BIG(DISTINCT CONVERT(date, OrderDate)) AS observed_order_days
FROM period_lines
GROUP BY period_start, SalesChannel
ORDER BY period_start, sales_channel;
