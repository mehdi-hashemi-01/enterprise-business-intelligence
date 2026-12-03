-- Match at employee/calendar-quarter grain, never at order-line grain.
-- Readiness only: repeated quota interpretations and currency basis are unresolved.
WITH quota_groups AS (
    SELECT EmployeeKey, CalendarYear, CalendarQuarter, COUNT_BIG(*) AS quota_rows
    FROM [bi].[vSalesQuota]
    GROUP BY EmployeeKey, CalendarYear, CalendarQuarter
),
reseller_activity AS (
    SELECT EmployeeKey, YEAR(OrderDate) AS CalendarYear,
        DATEPART(quarter, OrderDate) AS CalendarQuarter,
        COUNT_BIG(*) AS sales_lines
    FROM [dw].[FactResellerSales]
    GROUP BY EmployeeKey, YEAR(OrderDate), DATEPART(quarter, OrderDate)
)
SELECT q.CalendarYear AS calendar_year, q.CalendarQuarter AS calendar_quarter,
    COUNT_BIG(*) AS employee_quarter_groups,
    SUM(q.quota_rows) AS quota_records,
    SUM(CONVERT(bigint, CASE WHEN q.quota_rows > 1 THEN 1 ELSE 0 END)) AS repeated_groups,
    SUM(CASE WHEN q.quota_rows > 1 THEN q.quota_rows ELSE CONVERT(bigint, 0) END) AS repeated_quota_records,
    SUM(CONVERT(bigint, CASE WHEN q.quota_rows = 1 THEN 1 ELSE 0 END)) AS unique_quota_groups,
    COUNT_BIG(a.EmployeeKey) AS groups_with_sales,
    SUM(CONVERT(bigint, CASE WHEN q.quota_rows = 1 AND a.EmployeeKey IS NOT NULL
        THEN 1 ELSE 0 END)) AS unique_groups_with_sales,
    SUM(CONVERT(bigint, CASE WHEN a.EmployeeKey IS NULL THEN 1 ELSE 0 END)) AS groups_without_observed_sales
FROM quota_groups AS q
LEFT JOIN reseller_activity AS a
    ON q.EmployeeKey = a.EmployeeKey
    AND q.CalendarYear = a.CalendarYear AND q.CalendarQuarter = a.CalendarQuarter
GROUP BY q.CalendarYear, q.CalendarQuarter
ORDER BY q.CalendarYear, q.CalendarQuarter;
