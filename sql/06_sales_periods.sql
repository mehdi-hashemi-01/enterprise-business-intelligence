-- Parameters: period grain ('MONTH' or 'YEAR'), inclusive start/end dates.
-- Monetary values remain grouped by recorded CurrencyKey; no FX conversion.
WITH scope AS (
    SELECT CAST(? AS varchar(5)) AS period_grain,
           CAST(? AS date) AS start_date, CAST(? AS date) AS end_date
), period_lines AS (
    SELECT s.*, CASE WHEN p.period_grain = 'YEAR'
        THEN DATEFROMPARTS(YEAR(s.OrderDate), 1, 1)
        ELSE DATEFROMPARTS(YEAR(s.OrderDate), MONTH(s.OrderDate), 1) END AS period_start
    FROM [bi].[vFactSales] AS s CROSS JOIN scope AS p
    WHERE s.OrderDate >= p.start_date AND s.OrderDate < DATEADD(day, 1, p.end_date)
), totals AS (
    SELECT period_start, SalesChannel AS sales_channel, CurrencyKey AS currency_key,
        COUNT_BIG(*) AS sales_lines,
        COUNT_BIG(DISTINCT SalesOrderNumber) AS order_count,
        SUM(CONVERT(bigint, OrderQuantity)) AS units_sold,
        MIN(CONVERT(date, OrderDate)) AS first_order_date,
        MAX(CONVERT(date, OrderDate)) AS last_order_date,
        COUNT_BIG(DISTINCT CONVERT(date, OrderDate)) AS observed_order_days,
        SUM(CONVERT(decimal(38,4), ExtendedAmount)) AS extended_amount,
        SUM(CONVERT(decimal(38,4), DiscountAmount)) AS discount_amount,
        SUM(CONVERT(decimal(38,4), SalesAmount)) AS net_sales,
        SUM(CONVERT(decimal(38,4), TotalProductCost)) AS product_cost,
        SUM(CONVERT(decimal(38,4), GrossProfit)) AS gross_profit,
        SUM(CONVERT(decimal(38,4), TaxAmt)) AS tax_amount,
        SUM(CONVERT(decimal(38,4), Freight)) AS freight_amount
    FROM period_lines
    GROUP BY period_start, SalesChannel, CurrencyKey
)
SELECT t.*, c.CurrencyAlternateKey AS currency_code
FROM totals AS t JOIN [dw].[DimCurrency] AS c ON c.CurrencyKey = t.currency_key
ORDER BY period_start, sales_channel, currency_key;
