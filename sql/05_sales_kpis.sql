-- Bound parameters: inclusive start and end dates.
-- No currency conversion is assumed. The reporting grain is channel + currency key.
WITH scope AS (
    SELECT CAST(? AS date) AS start_date, CAST(? AS date) AS end_date
),
whole_orders AS (
    SELECT SalesChannel, SalesOrderNumber,
        COUNT_BIG(DISTINCT CurrencyKey) AS currency_keys,
        MIN(CONVERT(date, OrderDate)) AS first_order_date,
        MAX(CONVERT(date, OrderDate)) AS last_order_date
    FROM [bi].[vFactSales]
    GROUP BY SalesChannel, SalesOrderNumber
),
totals AS (
    SELECT s.SalesChannel AS sales_channel, s.CurrencyKey AS currency_key,
        COUNT_BIG(*) AS sales_lines,
        COUNT_BIG(DISTINCT s.SalesOrderNumber) AS order_count,
        COUNT_BIG(DISTINCT CASE WHEN w.currency_keys > 1
            OR w.first_order_date < p.start_date OR w.last_order_date > p.end_date
            THEN s.SalesOrderNumber END) AS incomplete_orders,
        SUM(CONVERT(bigint, s.OrderQuantity)) AS units_sold,
        COUNT_BIG(DISTINCT s.ProductKey) AS active_products,
        COUNT_BIG(DISTINCT CASE WHEN s.SalesChannel = N'Internet'
            THEN s.CustomerKey ELSE s.ResellerKey END) AS active_buyers,
        MIN(CONVERT(date, s.OrderDate)) AS first_order_date,
        MAX(CONVERT(date, s.OrderDate)) AS last_order_date,
        COUNT_BIG(DISTINCT CONVERT(date, s.OrderDate)) AS observed_order_days,
        SUM(CONVERT(decimal(38,4), s.ExtendedAmount)) AS extended_amount,
        SUM(CONVERT(decimal(38,4), s.DiscountAmount)) AS discount_amount,
        SUM(CONVERT(decimal(38,4), s.SalesAmount)) AS net_sales,
        SUM(CONVERT(decimal(38,4), s.TotalProductCost)) AS product_cost,
        SUM(CONVERT(decimal(38,4), s.GrossProfit)) AS gross_profit,
        SUM(CONVERT(decimal(38,4), s.TaxAmt)) AS tax_amount,
        SUM(CONVERT(decimal(38,4), s.Freight)) AS freight_amount
    FROM [bi].[vFactSales] AS s
    JOIN whole_orders AS w
        ON s.SalesChannel = w.SalesChannel AND s.SalesOrderNumber = w.SalesOrderNumber
    CROSS JOIN scope AS p
    WHERE s.OrderDate >= p.start_date AND s.OrderDate < DATEADD(day, 1, p.end_date)
    GROUP BY s.SalesChannel, s.CurrencyKey
)
SELECT t.sales_channel, t.currency_key,
    c.CurrencyAlternateKey AS currency_code, c.CurrencyName AS currency_name,
    t.sales_lines, t.order_count, t.incomplete_orders, t.units_sold,
    t.active_products, t.active_buyers, t.first_order_date, t.last_order_date, t.observed_order_days,
    t.extended_amount, t.discount_amount, t.net_sales, t.product_cost,
    t.gross_profit, t.tax_amount, t.freight_amount,
    CASE WHEN t.net_sales > 0 THEN
        CAST(CAST(t.gross_profit AS decimal(24,4)) * CAST(100 AS decimal(3,0))
            / NULLIF(CAST(t.net_sales AS decimal(24,4)), 0) AS decimal(24,6))
    END AS gross_margin_pct,
    CASE WHEN t.incomplete_orders = 0 AND t.order_count > 0 THEN
        CAST(CAST(t.net_sales AS decimal(24,4)) / NULLIF(CAST(t.order_count AS decimal(19,0)), 0)
            AS decimal(24,4))
    END AS avg_order_value,
    CASE WHEN t.units_sold > 0 THEN
        CAST(CAST(t.net_sales AS decimal(24,4)) / NULLIF(CAST(t.units_sold AS decimal(19,0)), 0)
            AS decimal(24,4))
    END AS avg_selling_price,
    CASE WHEN t.extended_amount > 0 THEN
        CAST(CAST(t.discount_amount AS decimal(24,4)) * CAST(100 AS decimal(3,0))
            / NULLIF(CAST(t.extended_amount AS decimal(24,4)), 0) AS decimal(24,6))
    END AS discount_rate_pct
FROM totals AS t
JOIN [dw].[DimCurrency] AS c ON t.currency_key = c.CurrencyKey
ORDER BY t.sales_channel, t.currency_key;
