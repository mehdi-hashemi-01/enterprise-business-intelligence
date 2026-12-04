-- One row per sales order line. Product attributes are attached by surrogate key.
SELECT
    f.SalesChannel AS sales_channel,
    f.SalesOrderNumber AS order_number,
    f.SalesOrderLineNumber AS line_number,
    CAST(f.OrderDate AS date) AS order_date,
    f.CurrencyKey AS currency_key,
    c.CurrencyAlternateKey AS currency_code,
    f.ProductKey AS product_key,
    p.ProductKey AS matched_product_key,
    p.ProductAlternateKey AS product_code,
    p.ProductName AS product_name,
    p.ReportingCategory AS category,
    COALESCE(p.SubcategoryName, N'Unclassified') AS subcategory,
    CAST(f.OrderQuantity AS bigint) AS units_sold,
    CAST(CAST(f.ExtendedAmount AS decimal(20,4)) * 10000 AS bigint) AS extended_amount,
    CAST(CAST(f.DiscountAmount AS decimal(20,4)) * 10000 AS bigint) AS discount_amount,
    CAST(CAST(f.SalesAmount AS decimal(20,4)) * 10000 AS bigint) AS net_sales,
    CAST(CAST(f.TotalProductCost AS decimal(20,4)) * 10000 AS bigint) AS product_cost,
    CAST(CAST(f.GrossProfit AS decimal(20,4)) * 10000 AS bigint) AS gross_profit
FROM bi.vFactSales AS f
LEFT JOIN bi.vDimProduct AS p ON f.ProductKey = p.ProductKey
LEFT JOIN dw.DimCurrency AS c ON f.CurrencyKey = c.CurrencyKey;
