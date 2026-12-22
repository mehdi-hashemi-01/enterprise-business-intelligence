-- Read-only extraction at the original channel/order/line grain.
-- The fact territory and the buyer's dimension geography are different concepts.
SELECT
    f.SalesChannel AS sales_channel,
    f.SalesOrderNumber AS order_number,
    f.SalesOrderLineNumber AS line_number,
    CAST(f.OrderDate AS date) AS order_date,
    CASE WHEN f.SalesChannel = N'Internet' THEN f.CustomerKey ELSE f.ResellerKey END AS buyer_key,
    CASE WHEN f.SalesChannel = N'Internet' THEN cu.CustomerKey ELSE re.ResellerKey END AS buyer_match_key,
    f.ProductKey AS product_key,
    f.CurrencyKey AS currency_key,
    c.CurrencyKey AS currency_match_key,
    c.CurrencyAlternateKey AS currency_code,
    f.SalesTerritoryKey AS territory_key,
    st.SalesTerritoryKey AS territory_match_key,
    st.SalesTerritoryRegion AS sales_region,
    st.SalesTerritoryCountry AS sales_country,
    st.SalesTerritoryGroup AS sales_group,
    CASE WHEN f.SalesChannel = N'Internet' THEN cu.GeographyKey ELSE re.GeographyKey END AS buyer_geography_key,
    g.GeographyKey AS geography_match_key,
    g.SalesTerritoryKey AS buyer_territory_key,
    bt.SalesTerritoryKey AS buyer_territory_match_key,
    g.CountryRegionCode AS buyer_country_code,
    g.EnglishCountryRegionName AS buyer_country,
    g.StateProvinceCode AS buyer_state_code,
    g.StateProvinceName AS buyer_state,
    CAST(f.OrderQuantity AS bigint) AS units_sold,
    CAST(f.ExtendedAmount AS decimal(19,4)) AS extended_amount,
    CAST(f.DiscountAmount AS decimal(19,4)) AS discount_amount,
    CAST(f.SalesAmount AS decimal(19,4)) AS net_sales,
    CAST(f.TotalProductCost AS decimal(19,4)) AS product_cost,
    CAST(f.GrossProfit AS decimal(20,4)) AS gross_profit,
    CAST(f.TaxAmt AS decimal(19,4)) AS tax_amount,
    CAST(f.Freight AS decimal(19,4)) AS freight_amount
FROM bi.vFactSales AS f
LEFT JOIN dw.DimCustomer AS cu
    ON f.SalesChannel = N'Internet' AND cu.CustomerKey = f.CustomerKey
LEFT JOIN dw.DimReseller AS re
    ON f.SalesChannel = N'Reseller' AND re.ResellerKey = f.ResellerKey
LEFT JOIN dw.DimGeography AS g
    ON g.GeographyKey = CASE WHEN f.SalesChannel = N'Internet' THEN cu.GeographyKey ELSE re.GeographyKey END
LEFT JOIN dw.DimSalesTerritory AS st ON st.SalesTerritoryKey = f.SalesTerritoryKey
LEFT JOIN dw.DimSalesTerritory AS bt ON bt.SalesTerritoryKey = g.SalesTerritoryKey
LEFT JOIN dw.DimCurrency AS c ON c.CurrencyKey = f.CurrencyKey;
