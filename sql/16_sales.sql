SELECT EmployeeKey AS employee, YEAR(OrderDate) AS yr,
       DATEPART(quarter,OrderDate) AS qtr, CurrencyKey AS currency,
       COUNT_BIG(*) AS sales_lines, SUM(CAST(SalesAmount AS decimal(38,4))) AS actual
FROM dw.FactResellerSales
GROUP BY EmployeeKey,YEAR(OrderDate),DATEPART(quarter,OrderDate),CurrencyKey;
