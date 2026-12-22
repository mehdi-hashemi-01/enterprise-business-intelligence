-- SQL Server. Run against the Stage 04 reporting database.
-- Keep all order lines for reconciliation before the shared date filter.
SELECT
    f.SalesChannel AS sales_channel,
    f.SalesOrderNumber AS order_number,
    f.SalesOrderLineNumber AS line_number,
    CAST(f.OrderDate AS date) AS order_date,
    CASE WHEN f.SalesChannel = N'Internet' THEN f.CustomerKey ELSE f.ResellerKey END AS buyer_key,
    g.EnglishCountryRegionName AS buyer_country,
    f.CurrencyKey AS currency_key,
    c.CurrencyAlternateKey AS currency_code,
    f.ProductKey AS product_key,
    p.ProductAlternateKey AS product_code,
    f.SalesTerritoryKey AS territory_key,
    st.SalesTerritoryCountry AS sales_country,
    st.SalesTerritoryRegion AS sales_region,
    CAST(f.OrderQuantity AS bigint) AS units_sold,
    CAST(f.ExtendedAmount AS decimal(19,4)) AS extended_amount,
    CAST(f.DiscountAmount AS decimal(19,4)) AS discount_amount,
    CAST(f.SalesAmount AS decimal(19,4)) AS net_sales,
    CAST(f.TotalProductCost AS decimal(19,4)) AS product_cost,
    CAST(f.GrossProfit AS decimal(20,4)) AS gross_profit
FROM bi.vFactSales AS f
LEFT JOIN dw.DimCustomer AS cu ON f.SalesChannel = N'Internet' AND cu.CustomerKey = f.CustomerKey
LEFT JOIN dw.DimReseller AS re ON f.SalesChannel = N'Reseller' AND re.ResellerKey = f.ResellerKey
LEFT JOIN dw.DimGeography AS g ON g.GeographyKey =
    CASE WHEN f.SalesChannel = N'Internet' THEN cu.GeographyKey ELSE re.GeographyKey END
LEFT JOIN bi.vDimProduct AS p ON p.ProductKey = f.ProductKey
LEFT JOIN dw.DimCurrency AS c ON c.CurrencyKey = f.CurrencyKey
LEFT JOIN dw.DimSalesTerritory AS st ON st.SalesTerritoryKey = f.SalesTerritoryKey;
