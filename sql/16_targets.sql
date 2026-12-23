SELECT SalesQuotaKey AS quota_id, EmployeeKey AS employee,
       CalendarYear AS yr, CalendarQuarter AS qtr, [Date] AS quota_date,
       SalesAmountQuota AS target
FROM dw.FactSalesQuota;
