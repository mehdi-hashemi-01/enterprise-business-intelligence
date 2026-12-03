-- Independent totals from the base fact tables, not from bi.vFactSales.
-- The two dates are inclusive. Count orders and buyers within channel-currency.
WITH scope AS (
    SELECT CAST(? AS date) AS start_date, CAST(? AS date) AS end_date
),
source_sales AS (
    SELECT CAST(N'Internet' AS nvarchar(10)) AS sales_channel, CurrencyKey,
        SalesOrderNumber, ProductKey, CustomerKey AS BuyerKey, OrderDate,
        OrderQuantity, ExtendedAmount, DiscountAmount, SalesAmount, TotalProductCost,
        TaxAmt, Freight
    FROM [dw].[FactInternetSales]
    UNION ALL
    SELECT CAST(N'Reseller' AS nvarchar(10)), CurrencyKey,
        SalesOrderNumber, ProductKey, ResellerKey, OrderDate,
        OrderQuantity, ExtendedAmount, DiscountAmount, SalesAmount, TotalProductCost,
        TaxAmt, Freight
    FROM [dw].[FactResellerSales]
)
SELECT s.sales_channel, s.CurrencyKey AS currency_key,
    COUNT_BIG(*) AS sales_lines,
    COUNT_BIG(DISTINCT s.SalesOrderNumber) AS order_count,
    SUM(CONVERT(bigint, s.OrderQuantity)) AS units_sold,
    COUNT_BIG(DISTINCT s.ProductKey) AS active_products,
    COUNT_BIG(DISTINCT s.BuyerKey) AS active_buyers,
    MIN(CONVERT(date, s.OrderDate)) AS first_order_date,
    MAX(CONVERT(date, s.OrderDate)) AS last_order_date,
    COUNT_BIG(DISTINCT CONVERT(date, s.OrderDate)) AS observed_order_days,
    SUM(CONVERT(decimal(38,4), s.ExtendedAmount)) AS extended_amount,
    SUM(CONVERT(decimal(38,4), s.DiscountAmount)) AS discount_amount,
    SUM(CONVERT(decimal(38,4), s.SalesAmount)) AS net_sales,
    SUM(CONVERT(decimal(38,4), s.TotalProductCost)) AS product_cost,
    SUM(CONVERT(decimal(20,4), s.SalesAmount - s.TotalProductCost)) AS gross_profit,
    SUM(CONVERT(decimal(38,4), s.TaxAmt)) AS tax_amount,
    SUM(CONVERT(decimal(38,4), s.Freight)) AS freight_amount
FROM source_sales AS s
CROSS JOIN scope AS p
WHERE s.OrderDate >= p.start_date AND s.OrderDate < DATEADD(day, 1, p.end_date)
GROUP BY s.sales_channel, s.CurrencyKey
ORDER BY s.sales_channel, s.CurrencyKey;
