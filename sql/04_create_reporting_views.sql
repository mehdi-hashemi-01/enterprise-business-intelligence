-- Product classification is flattened for reports. Retain all product versions.
CREATE VIEW [bi].[vDimProduct]
AS
SELECT
    p.ProductKey, p.ProductAlternateKey, p.EnglishProductName AS ProductName,
    p.ProductSubcategoryKey, s.EnglishProductSubcategoryName AS SubcategoryName,
    c.ProductCategoryKey, c.EnglishProductCategoryName AS CategoryName,
    COALESCE(c.EnglishProductCategoryName, N'Unclassified') AS ReportingCategory,
    p.ModelName, p.Color, p.StandardCost, p.ListPrice, p.FinishedGoodsFlag,
    p.StartDate, p.EndDate, p.Status,
    CAST(CASE WHEN p.ProductSubcategoryKey IS NULL THEN 1 ELSE 0 END AS bit) AS IsUnclassified,
    CAST(CASE WHEN p.EndDate < p.StartDate THEN 1 ELSE 0 END AS bit) AS HasInvalidEffectiveInterval
FROM [dw].[DimProduct] AS p
LEFT JOIN [dw].[DimProductSubcategory] AS s
    ON p.ProductSubcategoryKey = s.ProductSubcategoryKey
LEFT JOIN [dw].[DimProductCategory] AS c
    ON s.ProductCategoryKey = c.ProductCategoryKey;
GO

-- Keep the channel in the reporting grain. No fact-to-fact join.
-- Amount fields retain the recorded currency basis.
CREATE VIEW [bi].[vFactSales]
AS
SELECT
    CAST(N'Internet' AS nvarchar(10)) AS SalesChannel,
    SalesOrderNumber, SalesOrderLineNumber, ProductKey,
    OrderDateKey, DueDateKey, ShipDateKey,
    CustomerKey, CAST(NULL AS int) AS ResellerKey, CAST(NULL AS int) AS EmployeeKey,
    PromotionKey, CurrencyKey, SalesTerritoryKey,
    OrderDate, DueDate, ShipDate, OrderQuantity,
    UnitPrice, ExtendedAmount, UnitPriceDiscountPct, DiscountAmount,
    ProductStandardCost, TotalProductCost, SalesAmount,
    CAST(SalesAmount - TotalProductCost AS decimal(20,4)) AS GrossProfit,
    TaxAmt, Freight
FROM [dw].[FactInternetSales]
UNION ALL
SELECT
    CAST(N'Reseller' AS nvarchar(10)),
    SalesOrderNumber, SalesOrderLineNumber, ProductKey,
    OrderDateKey, DueDateKey, ShipDateKey,
    CAST(NULL AS int), ResellerKey, EmployeeKey,
    PromotionKey, CurrencyKey, SalesTerritoryKey,
    OrderDate, DueDate, ShipDate, OrderQuantity,
    UnitPrice, ExtendedAmount, UnitPriceDiscountPct, DiscountAmount,
    ProductStandardCost, TotalProductCost, SalesAmount,
    CAST(SalesAmount - TotalProductCost AS decimal(20,4)),
    TaxAmt, Freight
FROM [dw].[FactResellerSales];
GO

-- Do not infer whether repeated employee-quarter quotas are additive or revisions.
CREATE VIEW [bi].[vSalesQuota]
AS
SELECT
    SalesQuotaKey, EmployeeKey, DateKey, [Date], CalendarYear,
    CalendarQuarter, SalesAmountQuota,
    COUNT_BIG(*) OVER (
        PARTITION BY EmployeeKey, CalendarYear, CalendarQuarter
    ) AS QuotaGrainRows
FROM [dw].[FactSalesQuota];
GO

-- Inventory balances are snapshots, not additive across dates.
CREATE VIEW [bi].[vInventory]
AS
SELECT
    ProductKey, DateKey, MovementDate, UnitCost,
    UnitsIn, UnitsOut, UnitsBalance,
    CAST(CASE WHEN UnitsBalance < 0 THEN 1 ELSE 0 END AS bit) AS IsNegativeBalance
FROM [dw].[FactProductInventory];
GO

-- Preserve signed finance amounts; the organization currency gives context,
-- not a claim that Amount is already in a consolidated reporting currency.
CREATE VIEW [bi].[vFinance]
AS
SELECT
    f.FinanceKey, f.DateKey, f.[Date], f.OrganizationKey,
    f.DepartmentGroupKey, f.ScenarioKey, f.AccountKey,
    o.CurrencyKey AS OrganizationCurrencyKey, f.Amount
FROM [dw].[FactFinance] AS f
JOIN [dw].[DimOrganization] AS o
    ON f.OrganizationKey = o.OrganizationKey;
GO
