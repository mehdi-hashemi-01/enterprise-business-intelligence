-- Read-only order-line extraction. Do not combine money across currency keys.
SELECT
    f.SalesChannel AS sales_channel,
    CASE WHEN f.SalesChannel = N'Internet' THEN f.CustomerKey ELSE f.ResellerKey END AS buyer_key,
    f.SalesOrderNumber AS order_number,
    f.SalesOrderLineNumber AS line_number,
    CAST(f.OrderDate AS date) AS order_date,
    f.CurrencyKey AS currency_key,
    c.CurrencyAlternateKey AS currency_code,
    CAST(f.OrderQuantity AS bigint) AS units_sold
FROM bi.vFactSales AS f
LEFT JOIN dw.DimCurrency AS c ON c.CurrencyKey = f.CurrencyKey;
