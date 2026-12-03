-- Supporting indexes for common date filters and dimension joins.

CREATE NONCLUSTERED INDEX [IX_FactInternetSales_OrderDateKey] ON [dw].[FactInternetSales] ([OrderDateKey], [ProductKey]);
GO

CREATE NONCLUSTERED INDEX [IX_FactResellerSales_OrderDateKey] ON [dw].[FactResellerSales] ([OrderDateKey], [EmployeeKey]);
GO

CREATE NONCLUSTERED INDEX [IX_FactFinance_DateKey] ON [dw].[FactFinance] ([DateKey], [AccountKey]);
GO

CREATE NONCLUSTERED INDEX [IX_FactSalesQuota_EmployeeKey] ON [dw].[FactSalesQuota] ([EmployeeKey], [CalendarYear], [CalendarQuarter]);
GO

CREATE NONCLUSTERED INDEX [IX_FactProductInventory_DateKey] ON [dw].[FactProductInventory] ([DateKey], [ProductKey]);
GO

CREATE NONCLUSTERED INDEX [IX_FactCurrencyRate_DateKey] ON [dw].[FactCurrencyRate] ([DateKey], [CurrencyKey]);
GO
