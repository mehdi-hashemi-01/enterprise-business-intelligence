-- Dedicated warehouse and reporting schemas. Run in the empty project database.
CREATE SCHEMA [dw] AUTHORIZATION dbo;
GO
CREATE SCHEMA [bi] AUTHORIZATION dbo;
GO

-- Core tables preserve the 279 prepared columns. Reporting keys are enforced.

CREATE TABLE [dw].[DimDate] (
    [DateKey] int NOT NULL,
    [FullDateAlternateKey] date NOT NULL,
    [DayNumberOfWeek] tinyint NULL,
    [EnglishDayNameOfWeek] nvarchar(max) NULL,
    [SpanishDayNameOfWeek] nvarchar(max) NULL,
    [FrenchDayNameOfWeek] nvarchar(max) NULL,
    [DayNumberOfMonth] tinyint NULL,
    [DayNumberOfYear] smallint NULL,
    [WeekNumberOfYear] tinyint NULL,
    [EnglishMonthName] nvarchar(max) NULL,
    [SpanishMonthName] nvarchar(max) NULL,
    [FrenchMonthName] nvarchar(max) NULL,
    [MonthNumberOfYear] tinyint NULL,
    [CalendarQuarter] tinyint NULL,
    [CalendarYear] smallint NULL,
    [CalendarSemester] tinyint NULL,
    [FiscalQuarter] tinyint NULL,
    [FiscalYear] smallint NULL,
    [FiscalSemester] tinyint NULL,
    CONSTRAINT [PK_DimDate] PRIMARY KEY CLUSTERED ([DateKey])
);
GO

CREATE TABLE [dw].[DimProduct] (
    [ProductKey] int NOT NULL,
    [ProductAlternateKey] nvarchar(max) NULL,
    [ProductSubcategoryKey] int NULL,
    [WeightUnitMeasureCode] nvarchar(max) NULL,
    [SizeUnitMeasureCode] nvarchar(max) NULL,
    [EnglishProductName] nvarchar(max) NULL,
    [SpanishProductName] nvarchar(max) NULL,
    [FrenchProductName] nvarchar(max) NULL,
    [StandardCost] decimal(19,4) NULL,
    [FinishedGoodsFlag] bit NULL,
    [Color] nvarchar(max) NULL,
    [SafetyStockLevel] smallint NULL,
    [ReorderPoint] smallint NULL,
    [ListPrice] decimal(19,4) NULL,
    [Size] nvarchar(max) NULL,
    [SizeRange] nvarchar(max) NULL,
    [Weight] float(53) NULL,
    [DaysToManufacture] int NULL,
    [ProductLine] nvarchar(max) NULL,
    [DealerPrice] decimal(19,4) NULL,
    [Class] nvarchar(max) NULL,
    [Style] nvarchar(max) NULL,
    [ModelName] nvarchar(max) NULL,
    [EnglishDescription] nvarchar(max) NULL,
    [FrenchDescription] nvarchar(max) NULL,
    [ChineseDescription] nvarchar(max) NULL,
    [ArabicDescription] nvarchar(max) NULL,
    [HebrewDescription] nvarchar(max) NULL,
    [ThaiDescription] nvarchar(max) NULL,
    [GermanDescription] nvarchar(max) NULL,
    [JapaneseDescription] nvarchar(max) NULL,
    [TurkishDescription] nvarchar(max) NULL,
    [StartDate] datetime2(6) NULL,
    [EndDate] datetime2(6) NULL,
    [Status] nvarchar(max) NULL,
    CONSTRAINT [PK_DimProduct] PRIMARY KEY CLUSTERED ([ProductKey])
);
GO

CREATE TABLE [dw].[DimProductCategory] (
    [ProductCategoryKey] int NOT NULL,
    [ProductCategoryAlternateKey] int NULL,
    [EnglishProductCategoryName] nvarchar(max) NULL,
    [SpanishProductCategoryName] nvarchar(max) NULL,
    [FrenchProductCategoryName] nvarchar(max) NULL,
    CONSTRAINT [PK_DimProductCategory] PRIMARY KEY CLUSTERED ([ProductCategoryKey])
);
GO

CREATE TABLE [dw].[DimProductSubcategory] (
    [ProductSubcategoryKey] int NOT NULL,
    [ProductSubcategoryAlternateKey] int NULL,
    [EnglishProductSubcategoryName] nvarchar(max) NULL,
    [SpanishProductSubcategoryName] nvarchar(max) NULL,
    [FrenchProductSubcategoryName] nvarchar(max) NULL,
    [ProductCategoryKey] int NOT NULL,
    CONSTRAINT [PK_DimProductSubcategory] PRIMARY KEY CLUSTERED ([ProductSubcategoryKey])
);
GO

CREATE TABLE [dw].[DimCustomer] (
    [CustomerKey] int NOT NULL,
    [GeographyKey] int NOT NULL,
    [CustomerAlternateKey] nvarchar(max) NULL,
    [Title] nvarchar(max) NULL,
    [FirstName] nvarchar(max) NULL,
    [MiddleName] nvarchar(max) NULL,
    [LastName] nvarchar(max) NULL,
    [NameStyle] bit NULL,
    [BirthDate] date NULL,
    [MaritalStatus] nvarchar(max) NULL,
    [Suffix] nvarchar(max) NULL,
    [Gender] nvarchar(max) NULL,
    [EmailAddress] nvarchar(max) NULL,
    [YearlyIncome] decimal(19,4) NULL,
    [TotalChildren] tinyint NULL,
    [NumberChildrenAtHome] tinyint NULL,
    [EnglishEducation] nvarchar(max) NULL,
    [SpanishEducation] nvarchar(max) NULL,
    [FrenchEducation] nvarchar(max) NULL,
    [EnglishOccupation] nvarchar(max) NULL,
    [SpanishOccupation] nvarchar(max) NULL,
    [FrenchOccupation] nvarchar(max) NULL,
    [HouseOwnerFlag] nvarchar(max) NULL,
    [NumberCarsOwned] tinyint NULL,
    [AddressLine1] nvarchar(max) NULL,
    [AddressLine2] nvarchar(max) NULL,
    [Phone] nvarchar(max) NULL,
    [DateFirstPurchase] date NULL,
    [CommuteDistance] nvarchar(max) NULL,
    CONSTRAINT [PK_DimCustomer] PRIMARY KEY CLUSTERED ([CustomerKey])
);
GO

CREATE TABLE [dw].[DimGeography] (
    [GeographyKey] int NOT NULL,
    [City] nvarchar(max) NULL,
    [StateProvinceCode] nvarchar(max) NULL,
    [StateProvinceName] nvarchar(max) NULL,
    [CountryRegionCode] nvarchar(max) NULL,
    [EnglishCountryRegionName] nvarchar(max) NULL,
    [SpanishCountryRegionName] nvarchar(max) NULL,
    [FrenchCountryRegionName] nvarchar(max) NULL,
    [PostalCode] nvarchar(max) NULL,
    [SalesTerritoryKey] int NOT NULL,
    [IpAddressLocator] nvarchar(max) NULL,
    CONSTRAINT [PK_DimGeography] PRIMARY KEY CLUSTERED ([GeographyKey])
);
GO

CREATE TABLE [dw].[DimReseller] (
    [ResellerKey] int NOT NULL,
    [GeographyKey] int NOT NULL,
    [ResellerAlternateKey] nvarchar(max) NULL,
    [Phone] nvarchar(max) NULL,
    [BusinessType] nvarchar(max) NULL,
    [ResellerName] nvarchar(max) NULL,
    [NumberEmployees] int NULL,
    [OrderFrequency] nvarchar(max) NULL,
    [OrderMonth] tinyint NULL,
    [FirstOrderYear] int NULL,
    [LastOrderYear] int NULL,
    [ProductLine] nvarchar(max) NULL,
    [AddressLine1] nvarchar(max) NULL,
    [AddressLine2] nvarchar(max) NULL,
    [AnnualSales] decimal(19,4) NULL,
    [BankName] nvarchar(max) NULL,
    [MinPaymentType] tinyint NULL,
    [MinPaymentAmount] decimal(19,4) NULL,
    [AnnualRevenue] decimal(19,4) NULL,
    [YearOpened] int NULL,
    CONSTRAINT [PK_DimReseller] PRIMARY KEY CLUSTERED ([ResellerKey])
);
GO

CREATE TABLE [dw].[DimEmployee] (
    [EmployeeKey] int NOT NULL,
    [ParentEmployeeKey] int NULL,
    [EmployeeNationalIDAlternateKey] nvarchar(max) NULL,
    [ParentEmployeeNationalIDAlternateKey] nvarchar(max) NULL,
    [SalesTerritoryKey] int NOT NULL,
    [FirstName] nvarchar(max) NULL,
    [LastName] nvarchar(max) NULL,
    [MiddleName] nvarchar(max) NULL,
    [NameStyle] bit NULL,
    [Title] nvarchar(max) NULL,
    [HireDate] date NULL,
    [BirthDate] date NULL,
    [LoginID] nvarchar(max) NULL,
    [EmailAddress] nvarchar(max) NULL,
    [Phone] nvarchar(max) NULL,
    [MaritalStatus] nvarchar(max) NULL,
    [EmergencyContactName] nvarchar(max) NULL,
    [EmergencyContactPhone] nvarchar(max) NULL,
    [SalariedFlag] bit NULL,
    [Gender] nvarchar(max) NULL,
    [PayFrequency] tinyint NULL,
    [BaseRate] decimal(19,4) NULL,
    [VacationHours] smallint NULL,
    [SickLeaveHours] smallint NULL,
    [CurrentFlag] bit NULL,
    [SalesPersonFlag] bit NULL,
    [DepartmentName] nvarchar(max) NULL,
    [StartDate] date NULL,
    [EndDate] date NULL,
    [Status] nvarchar(max) NULL,
    CONSTRAINT [PK_DimEmployee] PRIMARY KEY CLUSTERED ([EmployeeKey])
);
GO

CREATE TABLE [dw].[DimSalesTerritory] (
    [SalesTerritoryKey] int NOT NULL,
    [SalesTerritoryAlternateKey] int NULL,
    [SalesTerritoryRegion] nvarchar(max) NULL,
    [SalesTerritoryCountry] nvarchar(max) NULL,
    [SalesTerritoryGroup] nvarchar(max) NULL,
    CONSTRAINT [PK_DimSalesTerritory] PRIMARY KEY CLUSTERED ([SalesTerritoryKey])
);
GO

CREATE TABLE [dw].[DimPromotion] (
    [PromotionKey] int NOT NULL,
    [PromotionAlternateKey] int NULL,
    [EnglishPromotionName] nvarchar(max) NULL,
    [SpanishPromotionName] nvarchar(max) NULL,
    [FrenchPromotionName] nvarchar(max) NULL,
    [DiscountPct] float(53) NULL,
    [EnglishPromotionType] nvarchar(max) NULL,
    [SpanishPromotionType] nvarchar(max) NULL,
    [FrenchPromotionType] nvarchar(max) NULL,
    [EnglishPromotionCategory] nvarchar(max) NULL,
    [SpanishPromotionCategory] nvarchar(max) NULL,
    [FrenchPromotionCategory] nvarchar(max) NULL,
    [StartDate] datetime2(6) NULL,
    [EndDate] datetime2(6) NULL,
    [MinQty] int NULL,
    [MaxQty] int NULL,
    CONSTRAINT [PK_DimPromotion] PRIMARY KEY CLUSTERED ([PromotionKey])
);
GO

CREATE TABLE [dw].[DimCurrency] (
    [CurrencyKey] int NOT NULL,
    [CurrencyAlternateKey] nvarchar(max) NULL,
    [CurrencyName] nvarchar(max) NULL,
    CONSTRAINT [PK_DimCurrency] PRIMARY KEY CLUSTERED ([CurrencyKey])
);
GO

CREATE TABLE [dw].[DimAccount] (
    [AccountKey] int NOT NULL,
    [ParentAccountKey] int NULL,
    [AccountCodeAlternateKey] int NULL,
    [ParentAccountCodeAlternateKey] int NULL,
    [AccountDescription] nvarchar(max) NULL,
    [AccountType] nvarchar(max) NULL,
    [Operator] nvarchar(max) NULL,
    [CustomMembers] nvarchar(max) NULL,
    [ValueType] nvarchar(max) NULL,
    [CustomMemberOptions] nvarchar(max) NULL,
    CONSTRAINT [PK_DimAccount] PRIMARY KEY CLUSTERED ([AccountKey])
);
GO

CREATE TABLE [dw].[DimOrganization] (
    [OrganizationKey] int NOT NULL,
    [ParentOrganizationKey] int NULL,
    [PercentageOfOwnership] nvarchar(max) NULL,
    [OrganizationName] nvarchar(max) NULL,
    [CurrencyKey] int NOT NULL,
    CONSTRAINT [PK_DimOrganization] PRIMARY KEY CLUSTERED ([OrganizationKey])
);
GO

CREATE TABLE [dw].[DimDepartmentGroup] (
    [DepartmentGroupKey] int NOT NULL,
    [ParentDepartmentGroupKey] int NULL,
    [DepartmentGroupName] nvarchar(max) NULL,
    CONSTRAINT [PK_DimDepartmentGroup] PRIMARY KEY CLUSTERED ([DepartmentGroupKey])
);
GO

CREATE TABLE [dw].[DimScenario] (
    [ScenarioKey] int NOT NULL,
    [ScenarioName] nvarchar(max) NULL,
    CONSTRAINT [PK_DimScenario] PRIMARY KEY CLUSTERED ([ScenarioKey])
);
GO

CREATE TABLE [dw].[FactInternetSales] (
    [ProductKey] int NOT NULL,
    [OrderDateKey] int NOT NULL,
    [DueDateKey] int NOT NULL,
    [ShipDateKey] int NOT NULL,
    [CustomerKey] int NOT NULL,
    [PromotionKey] int NOT NULL,
    [CurrencyKey] int NOT NULL,
    [SalesTerritoryKey] int NOT NULL,
    [SalesOrderNumber] nvarchar(128) COLLATE Latin1_General_100_BIN2 NOT NULL,
    [SalesOrderLineNumber] tinyint NOT NULL,
    [RevisionNumber] tinyint NULL,
    [OrderQuantity] smallint NOT NULL,
    [UnitPrice] decimal(19,4) NOT NULL,
    [ExtendedAmount] decimal(19,4) NOT NULL,
    [UnitPriceDiscountPct] float(53) NOT NULL,
    [DiscountAmount] float(53) NOT NULL,
    [ProductStandardCost] decimal(19,4) NOT NULL,
    [TotalProductCost] decimal(19,4) NOT NULL,
    [SalesAmount] decimal(19,4) NOT NULL,
    [TaxAmt] decimal(19,4) NOT NULL,
    [Freight] decimal(19,4) NOT NULL,
    [CarrierTrackingNumber] nvarchar(max) NULL,
    [CustomerPONumber] nvarchar(max) NULL,
    [OrderDate] datetime2(6) NOT NULL,
    [DueDate] datetime2(6) NOT NULL,
    [ShipDate] datetime2(6) NOT NULL,
    CONSTRAINT [PK_FactInternetSales] PRIMARY KEY CLUSTERED ([SalesOrderNumber], [SalesOrderLineNumber])
);
GO

CREATE TABLE [dw].[FactResellerSales] (
    [ProductKey] int NOT NULL,
    [OrderDateKey] int NOT NULL,
    [DueDateKey] int NOT NULL,
    [ShipDateKey] int NOT NULL,
    [ResellerKey] int NOT NULL,
    [EmployeeKey] int NOT NULL,
    [PromotionKey] int NOT NULL,
    [CurrencyKey] int NOT NULL,
    [SalesTerritoryKey] int NOT NULL,
    [SalesOrderNumber] nvarchar(128) COLLATE Latin1_General_100_BIN2 NOT NULL,
    [SalesOrderLineNumber] tinyint NOT NULL,
    [RevisionNumber] tinyint NULL,
    [OrderQuantity] smallint NOT NULL,
    [UnitPrice] decimal(19,4) NOT NULL,
    [ExtendedAmount] decimal(19,4) NOT NULL,
    [UnitPriceDiscountPct] float(53) NOT NULL,
    [DiscountAmount] float(53) NOT NULL,
    [ProductStandardCost] decimal(19,4) NOT NULL,
    [TotalProductCost] decimal(19,4) NOT NULL,
    [SalesAmount] decimal(19,4) NOT NULL,
    [TaxAmt] decimal(19,4) NOT NULL,
    [Freight] decimal(19,4) NOT NULL,
    [CarrierTrackingNumber] nvarchar(max) NULL,
    [CustomerPONumber] nvarchar(max) NULL,
    [OrderDate] datetime2(6) NOT NULL,
    [DueDate] datetime2(6) NOT NULL,
    [ShipDate] datetime2(6) NOT NULL,
    CONSTRAINT [PK_FactResellerSales] PRIMARY KEY CLUSTERED ([SalesOrderNumber], [SalesOrderLineNumber])
);
GO

CREATE TABLE [dw].[FactFinance] (
    [FinanceKey] int NOT NULL,
    [DateKey] int NOT NULL,
    [OrganizationKey] int NOT NULL,
    [DepartmentGroupKey] int NOT NULL,
    [ScenarioKey] int NOT NULL,
    [AccountKey] int NOT NULL,
    [Amount] float(53) NOT NULL,
    [Date] datetime2(6) NOT NULL,
    CONSTRAINT [PK_FactFinance] PRIMARY KEY CLUSTERED ([FinanceKey])
);
GO

CREATE TABLE [dw].[FactSalesQuota] (
    [SalesQuotaKey] int NOT NULL,
    [EmployeeKey] int NOT NULL,
    [DateKey] int NOT NULL,
    [CalendarYear] smallint NOT NULL,
    [CalendarQuarter] tinyint NOT NULL,
    [SalesAmountQuota] decimal(19,4) NOT NULL,
    [Date] datetime2(6) NOT NULL,
    CONSTRAINT [PK_FactSalesQuota] PRIMARY KEY CLUSTERED ([SalesQuotaKey])
);
GO

CREATE TABLE [dw].[FactProductInventory] (
    [ProductKey] int NOT NULL,
    [DateKey] int NOT NULL,
    [MovementDate] date NOT NULL,
    [UnitCost] decimal(19,4) NOT NULL,
    [UnitsIn] int NOT NULL,
    [UnitsOut] int NOT NULL,
    [UnitsBalance] int NOT NULL,
    CONSTRAINT [PK_FactProductInventory] PRIMARY KEY CLUSTERED ([ProductKey], [DateKey])
);
GO

CREATE TABLE [dw].[FactCurrencyRate] (
    [CurrencyKey] int NOT NULL,
    [DateKey] int NOT NULL,
    [AverageRate] float(53) NOT NULL,
    [EndOfDayRate] float(53) NOT NULL,
    [Date] datetime2(6) NOT NULL,
    CONSTRAINT [PK_FactCurrencyRate] PRIMARY KEY CLUSTERED ([CurrencyKey], [DateKey])
);
GO
