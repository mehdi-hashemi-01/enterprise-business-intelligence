-- Sales-line grain. Keep buyer identities and recorded currency keys separate.
SELECT
    f.SalesChannel AS sales_channel,
    CASE WHEN f.SalesChannel = N'Internet' THEN f.CustomerKey ELSE f.ResellerKey END AS buyer_key,
    f.SalesOrderNumber AS order_number,
    f.SalesOrderLineNumber AS line_number,
    CAST(f.OrderDate AS date) AS order_date,
    f.CurrencyKey AS currency_key,
    c.CurrencyAlternateKey AS currency_code,
    CAST(f.OrderQuantity AS bigint) AS units_sold,
    CAST(CAST(f.SalesAmount AS decimal(20,4)) * 10000 AS bigint) AS net_sales,
    CAST(CAST(f.TotalProductCost AS decimal(20,4)) * 10000 AS bigint) AS product_cost,
    CAST(CAST(f.GrossProfit AS decimal(20,4)) * 10000 AS bigint) AS gross_profit
FROM bi.vFactSales AS f
LEFT JOIN dw.DimCurrency AS c ON c.CurrencyKey = f.CurrencyKey;
