-- Order identity includes channel; never count order numbers across channels alone.
WITH order_grains AS (
    SELECT SalesChannel, SalesOrderNumber,
        COUNT_BIG(*) AS sales_lines,
        SUM(CONVERT(bigint, OrderQuantity)) AS units_sold,
        COUNT_BIG(DISTINCT CurrencyKey) AS currency_keys,
        MIN(CONVERT(date, OrderDate)) AS first_order_date,
        MAX(CONVERT(date, OrderDate)) AS last_order_date
    FROM [bi].[vFactSales]
    GROUP BY SalesChannel, SalesOrderNumber
),
order_stats AS (
    SELECT SalesChannel,
        COUNT_BIG(*) AS order_count,
        SUM(sales_lines) AS sales_lines,
        SUM(units_sold) AS units_sold,
        SUM(CONVERT(bigint, CASE WHEN currency_keys > 1 THEN 1 ELSE 0 END)) AS multi_currency_orders,
        SUM(CONVERT(bigint, CASE WHEN first_order_date <> last_order_date THEN 1 ELSE 0 END)) AS multi_date_orders,
        SUM(CONVERT(bigint, CASE WHEN DATEDIFF(month, first_order_date, last_order_date) <> 0 THEN 1 ELSE 0 END)) AS cross_month_orders
    FROM order_grains
    GROUP BY SalesChannel
),
date_stats AS (
    SELECT SalesChannel,
        MIN(CONVERT(date, OrderDate)) AS first_order_date,
        MAX(CONVERT(date, OrderDate)) AS last_order_date,
        COUNT_BIG(DISTINCT CONVERT(date, OrderDate)) AS observed_order_days,
        COUNT_BIG(DISTINCT CurrencyKey) AS recorded_currency_keys
    FROM [bi].[vFactSales]
    GROUP BY SalesChannel
)
SELECT s.SalesChannel AS sales_channel, s.sales_lines, s.order_count, s.units_sold,
       s.multi_currency_orders, s.multi_date_orders, s.cross_month_orders,
       d.first_order_date, d.last_order_date, d.observed_order_days, d.recorded_currency_keys,
       DATEDIFF(day, d.first_order_date, d.last_order_date) + 1 AS calendar_span_days
FROM order_stats AS s
JOIN date_stats AS d ON s.SalesChannel = d.SalesChannel
ORDER BY s.SalesChannel;
