-- Run after all tables have been loaded. Existing rows must satisfy every foreign key.

ALTER TABLE [dw].[DimProduct] WITH CHECK ADD CONSTRAINT [FK_DimProduct_ProductSubcategoryKey]
    FOREIGN KEY ([ProductSubcategoryKey]) REFERENCES [dw].[DimProductSubcategory] ([ProductSubcategoryKey]);
GO

ALTER TABLE [dw].[DimProductSubcategory] WITH CHECK ADD CONSTRAINT [FK_DimProductSubcategory_ProductCategoryKey]
    FOREIGN KEY ([ProductCategoryKey]) REFERENCES [dw].[DimProductCategory] ([ProductCategoryKey]);
GO

ALTER TABLE [dw].[DimCustomer] WITH CHECK ADD CONSTRAINT [FK_DimCustomer_GeographyKey]
    FOREIGN KEY ([GeographyKey]) REFERENCES [dw].[DimGeography] ([GeographyKey]);
GO

ALTER TABLE [dw].[DimGeography] WITH CHECK ADD CONSTRAINT [FK_DimGeography_SalesTerritoryKey]
    FOREIGN KEY ([SalesTerritoryKey]) REFERENCES [dw].[DimSalesTerritory] ([SalesTerritoryKey]);
GO

ALTER TABLE [dw].[DimReseller] WITH CHECK ADD CONSTRAINT [FK_DimReseller_GeographyKey]
    FOREIGN KEY ([GeographyKey]) REFERENCES [dw].[DimGeography] ([GeographyKey]);
GO

ALTER TABLE [dw].[DimEmployee] WITH CHECK ADD CONSTRAINT [FK_DimEmployee_ParentEmployeeKey]
    FOREIGN KEY ([ParentEmployeeKey]) REFERENCES [dw].[DimEmployee] ([EmployeeKey]);
GO

ALTER TABLE [dw].[DimEmployee] WITH CHECK ADD CONSTRAINT [FK_DimEmployee_SalesTerritoryKey]
    FOREIGN KEY ([SalesTerritoryKey]) REFERENCES [dw].[DimSalesTerritory] ([SalesTerritoryKey]);
GO

ALTER TABLE [dw].[DimAccount] WITH CHECK ADD CONSTRAINT [FK_DimAccount_ParentAccountKey]
    FOREIGN KEY ([ParentAccountKey]) REFERENCES [dw].[DimAccount] ([AccountKey]);
GO

ALTER TABLE [dw].[DimOrganization] WITH CHECK ADD CONSTRAINT [FK_DimOrganization_ParentOrganizationKey]
    FOREIGN KEY ([ParentOrganizationKey]) REFERENCES [dw].[DimOrganization] ([OrganizationKey]);
GO

ALTER TABLE [dw].[DimOrganization] WITH CHECK ADD CONSTRAINT [FK_DimOrganization_CurrencyKey]
    FOREIGN KEY ([CurrencyKey]) REFERENCES [dw].[DimCurrency] ([CurrencyKey]);
GO

ALTER TABLE [dw].[DimDepartmentGroup] WITH CHECK ADD CONSTRAINT [FK_DimDepartmentGroup_ParentDepartmentGroupKey]
    FOREIGN KEY ([ParentDepartmentGroupKey]) REFERENCES [dw].[DimDepartmentGroup] ([DepartmentGroupKey]);
GO

ALTER TABLE [dw].[FactInternetSales] WITH CHECK ADD CONSTRAINT [FK_FactInternetSales_ProductKey]
    FOREIGN KEY ([ProductKey]) REFERENCES [dw].[DimProduct] ([ProductKey]);
GO

ALTER TABLE [dw].[FactInternetSales] WITH CHECK ADD CONSTRAINT [FK_FactInternetSales_OrderDateKey]
    FOREIGN KEY ([OrderDateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO

ALTER TABLE [dw].[FactInternetSales] WITH CHECK ADD CONSTRAINT [FK_FactInternetSales_DueDateKey]
    FOREIGN KEY ([DueDateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO

ALTER TABLE [dw].[FactInternetSales] WITH CHECK ADD CONSTRAINT [FK_FactInternetSales_ShipDateKey]
    FOREIGN KEY ([ShipDateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO

ALTER TABLE [dw].[FactInternetSales] WITH CHECK ADD CONSTRAINT [FK_FactInternetSales_PromotionKey]
    FOREIGN KEY ([PromotionKey]) REFERENCES [dw].[DimPromotion] ([PromotionKey]);
GO

ALTER TABLE [dw].[FactInternetSales] WITH CHECK ADD CONSTRAINT [FK_FactInternetSales_CurrencyKey]
    FOREIGN KEY ([CurrencyKey]) REFERENCES [dw].[DimCurrency] ([CurrencyKey]);
GO

ALTER TABLE [dw].[FactInternetSales] WITH CHECK ADD CONSTRAINT [FK_FactInternetSales_SalesTerritoryKey]
    FOREIGN KEY ([SalesTerritoryKey]) REFERENCES [dw].[DimSalesTerritory] ([SalesTerritoryKey]);
GO

ALTER TABLE [dw].[FactInternetSales] WITH CHECK ADD CONSTRAINT [FK_FactInternetSales_CustomerKey]
    FOREIGN KEY ([CustomerKey]) REFERENCES [dw].[DimCustomer] ([CustomerKey]);
GO

ALTER TABLE [dw].[FactResellerSales] WITH CHECK ADD CONSTRAINT [FK_FactResellerSales_ProductKey]
    FOREIGN KEY ([ProductKey]) REFERENCES [dw].[DimProduct] ([ProductKey]);
GO

ALTER TABLE [dw].[FactResellerSales] WITH CHECK ADD CONSTRAINT [FK_FactResellerSales_OrderDateKey]
    FOREIGN KEY ([OrderDateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO

ALTER TABLE [dw].[FactResellerSales] WITH CHECK ADD CONSTRAINT [FK_FactResellerSales_DueDateKey]
    FOREIGN KEY ([DueDateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO

ALTER TABLE [dw].[FactResellerSales] WITH CHECK ADD CONSTRAINT [FK_FactResellerSales_ShipDateKey]
    FOREIGN KEY ([ShipDateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO

ALTER TABLE [dw].[FactResellerSales] WITH CHECK ADD CONSTRAINT [FK_FactResellerSales_PromotionKey]
    FOREIGN KEY ([PromotionKey]) REFERENCES [dw].[DimPromotion] ([PromotionKey]);
GO

ALTER TABLE [dw].[FactResellerSales] WITH CHECK ADD CONSTRAINT [FK_FactResellerSales_CurrencyKey]
    FOREIGN KEY ([CurrencyKey]) REFERENCES [dw].[DimCurrency] ([CurrencyKey]);
GO

ALTER TABLE [dw].[FactResellerSales] WITH CHECK ADD CONSTRAINT [FK_FactResellerSales_SalesTerritoryKey]
    FOREIGN KEY ([SalesTerritoryKey]) REFERENCES [dw].[DimSalesTerritory] ([SalesTerritoryKey]);
GO

ALTER TABLE [dw].[FactResellerSales] WITH CHECK ADD CONSTRAINT [FK_FactResellerSales_ResellerKey]
    FOREIGN KEY ([ResellerKey]) REFERENCES [dw].[DimReseller] ([ResellerKey]);
GO

ALTER TABLE [dw].[FactResellerSales] WITH CHECK ADD CONSTRAINT [FK_FactResellerSales_EmployeeKey]
    FOREIGN KEY ([EmployeeKey]) REFERENCES [dw].[DimEmployee] ([EmployeeKey]);
GO

ALTER TABLE [dw].[FactFinance] WITH CHECK ADD CONSTRAINT [FK_FactFinance_DateKey]
    FOREIGN KEY ([DateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO

ALTER TABLE [dw].[FactFinance] WITH CHECK ADD CONSTRAINT [FK_FactFinance_OrganizationKey]
    FOREIGN KEY ([OrganizationKey]) REFERENCES [dw].[DimOrganization] ([OrganizationKey]);
GO

ALTER TABLE [dw].[FactFinance] WITH CHECK ADD CONSTRAINT [FK_FactFinance_DepartmentGroupKey]
    FOREIGN KEY ([DepartmentGroupKey]) REFERENCES [dw].[DimDepartmentGroup] ([DepartmentGroupKey]);
GO

ALTER TABLE [dw].[FactFinance] WITH CHECK ADD CONSTRAINT [FK_FactFinance_ScenarioKey]
    FOREIGN KEY ([ScenarioKey]) REFERENCES [dw].[DimScenario] ([ScenarioKey]);
GO

ALTER TABLE [dw].[FactFinance] WITH CHECK ADD CONSTRAINT [FK_FactFinance_AccountKey]
    FOREIGN KEY ([AccountKey]) REFERENCES [dw].[DimAccount] ([AccountKey]);
GO

ALTER TABLE [dw].[FactSalesQuota] WITH CHECK ADD CONSTRAINT [FK_FactSalesQuota_EmployeeKey]
    FOREIGN KEY ([EmployeeKey]) REFERENCES [dw].[DimEmployee] ([EmployeeKey]);
GO

ALTER TABLE [dw].[FactSalesQuota] WITH CHECK ADD CONSTRAINT [FK_FactSalesQuota_DateKey]
    FOREIGN KEY ([DateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO

ALTER TABLE [dw].[FactProductInventory] WITH CHECK ADD CONSTRAINT [FK_FactProductInventory_ProductKey]
    FOREIGN KEY ([ProductKey]) REFERENCES [dw].[DimProduct] ([ProductKey]);
GO

ALTER TABLE [dw].[FactProductInventory] WITH CHECK ADD CONSTRAINT [FK_FactProductInventory_DateKey]
    FOREIGN KEY ([DateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO

ALTER TABLE [dw].[FactCurrencyRate] WITH CHECK ADD CONSTRAINT [FK_FactCurrencyRate_CurrencyKey]
    FOREIGN KEY ([CurrencyKey]) REFERENCES [dw].[DimCurrency] ([CurrencyKey]);
GO

ALTER TABLE [dw].[FactCurrencyRate] WITH CHECK ADD CONSTRAINT [FK_FactCurrencyRate_DateKey]
    FOREIGN KEY ([DateKey]) REFERENCES [dw].[DimDate] ([DateKey]);
GO
