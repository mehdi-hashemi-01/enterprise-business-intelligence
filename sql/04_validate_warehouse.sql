-- Run in EnterpriseBI_Portfolio (or the configured project database).
-- These queries inspect the committed warehouse without changing data.

SELECT DB_NAME() AS DatabaseName, SERVERPROPERTY('ProductVersion') AS ProductVersion;

-- Expected: 21 tables, 279 retained source columns and 21 primary keys.
SELECT COUNT_BIG(*) AS WarehouseTables
FROM sys.tables WHERE schema_id = SCHEMA_ID(N'dw');

SELECT COUNT_BIG(*) AS WarehouseColumns
FROM sys.columns AS col
JOIN sys.tables AS t ON col.object_id = t.object_id
WHERE t.schema_id = SCHEMA_ID(N'dw');

SELECT COUNT_BIG(*) AS PrimaryKeys
FROM sys.key_constraints AS k
JOIN sys.tables AS t ON k.parent_object_id = t.object_id
WHERE t.schema_id = SCHEMA_ID(N'dw') AND k.type = 'PK';

-- Expected: 39 foreign keys; none disabled or untrusted.
SELECT t.name AS ChildTable, fk.name AS ForeignKey,
       fk.is_disabled, fk.is_not_trusted
FROM sys.foreign_keys AS fk
JOIN sys.tables AS t ON fk.parent_object_id = t.object_id
WHERE t.schema_id = SCHEMA_ID(N'dw')
ORDER BY t.name, fk.name;

-- Actual counts, not catalog row estimates.
SELECT N'DimDate' AS TableName, COUNT_BIG(*) AS RowsLoaded FROM [dw].[DimDate]
UNION ALL SELECT N'DimProduct', COUNT_BIG(*) FROM [dw].[DimProduct]
UNION ALL SELECT N'DimProductCategory', COUNT_BIG(*) FROM [dw].[DimProductCategory]
UNION ALL SELECT N'DimProductSubcategory', COUNT_BIG(*) FROM [dw].[DimProductSubcategory]
UNION ALL SELECT N'DimCustomer', COUNT_BIG(*) FROM [dw].[DimCustomer]
UNION ALL SELECT N'DimGeography', COUNT_BIG(*) FROM [dw].[DimGeography]
UNION ALL SELECT N'DimReseller', COUNT_BIG(*) FROM [dw].[DimReseller]
UNION ALL SELECT N'DimEmployee', COUNT_BIG(*) FROM [dw].[DimEmployee]
UNION ALL SELECT N'DimSalesTerritory', COUNT_BIG(*) FROM [dw].[DimSalesTerritory]
UNION ALL SELECT N'DimPromotion', COUNT_BIG(*) FROM [dw].[DimPromotion]
UNION ALL SELECT N'DimCurrency', COUNT_BIG(*) FROM [dw].[DimCurrency]
UNION ALL SELECT N'DimAccount', COUNT_BIG(*) FROM [dw].[DimAccount]
UNION ALL SELECT N'DimOrganization', COUNT_BIG(*) FROM [dw].[DimOrganization]
UNION ALL SELECT N'DimDepartmentGroup', COUNT_BIG(*) FROM [dw].[DimDepartmentGroup]
UNION ALL SELECT N'DimScenario', COUNT_BIG(*) FROM [dw].[DimScenario]
UNION ALL SELECT N'FactInternetSales', COUNT_BIG(*) FROM [dw].[FactInternetSales]
UNION ALL SELECT N'FactResellerSales', COUNT_BIG(*) FROM [dw].[FactResellerSales]
UNION ALL SELECT N'FactFinance', COUNT_BIG(*) FROM [dw].[FactFinance]
UNION ALL SELECT N'FactSalesQuota', COUNT_BIG(*) FROM [dw].[FactSalesQuota]
UNION ALL SELECT N'FactProductInventory', COUNT_BIG(*) FROM [dw].[FactProductInventory]
UNION ALL SELECT N'FactCurrencyRate', COUNT_BIG(*) FROM [dw].[FactCurrencyRate];

-- Combined sales view has exactly the source order-line count per channel.
SELECT SalesChannel, COUNT_BIG(*) AS SalesLines
FROM [bi].[vFactSales] GROUP BY SalesChannel;

-- Technical inspection by recorded currency, not a consolidated currency KPI.
SELECT SalesChannel, CurrencyKey,
       COUNT_BIG(*) AS SalesLines,
       SUM(CONVERT(decimal(38,4), SalesAmount)) AS RecordedSalesAmount,
       SUM(CONVERT(decimal(38,4), TotalProductCost)) AS RecordedProductCost
FROM [bi].[vFactSales]
GROUP BY SalesChannel, CurrencyKey
ORDER BY SalesChannel, CurrencyKey;

-- Open Stage 03 issues remain visible in reporting views.
SELECT COUNT_BIG(*) AS InvalidProductIntervals
FROM [bi].[vDimProduct] WHERE HasInvalidEffectiveInterval = 1;

SELECT EmployeeKey, CalendarYear, CalendarQuarter, COUNT_BIG(*) AS QuotaRows
FROM [bi].[vSalesQuota]
GROUP BY EmployeeKey, CalendarYear, CalendarQuarter
HAVING COUNT_BIG(*) > 1;

SELECT COUNT_BIG(*) AS NegativeInventoryRows
FROM [bi].[vInventory] WHERE IsNegativeBalance = 1;

-- Finance view retains the source record grain and currency context.
SELECT COUNT_BIG(*) AS FinanceRows
FROM [bi].[vFinance];
