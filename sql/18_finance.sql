-- SQL Server. Export the first result with headers to data/stage18_inputs/finance.csv.
-- Keep it outside data/processed. The Python loader prefers this CSV over the bundled gzip.
WITH entries AS (
    SELECT CAST(f.[Date] AS date) AS period, f.OrganizationKey AS org,
           f.DepartmentGroupKey AS department, f.AccountKey AS account,
           o.CurrencyKey AS currency, s.ScenarioName,
           CAST(f.Amount AS decimal(38,4)) AS amount
    FROM dw.FactFinance f
    JOIN dw.DimOrganization o ON f.OrganizationKey=o.OrganizationKey
    JOIN dw.DimScenario s ON f.ScenarioKey=s.ScenarioKey
    WHERE s.ScenarioName IN ('Actual','Budget')
)
SELECT period, org, department, account, currency,
       SUM(CASE WHEN ScenarioName='Actual' THEN amount END) AS Actual,
       SUM(CASE WHEN ScenarioName='Budget' THEN amount END) AS Budget
FROM entries
GROUP BY period, org, department, account, currency
ORDER BY period, org, department, account;

-- Independent operating profit calculation for the known hierarchy, by exact posting date.
SELECT CAST(f.[Date] AS date) AS period, f.OrganizationKey, o.CurrencyKey,
       SUM(CASE WHEN f.AccountKey IN (101,52) THEN CAST(f.Amount AS decimal(38,4))
                WHEN f.AccountKey IN (53,54,56,57) OR f.AccountKey BETWEEN 60 AND 87
                THEN -CAST(f.Amount AS decimal(38,4)) ELSE 0 END) AS operating_profit
FROM dw.FactFinance f
JOIN dw.DimOrganization o ON o.OrganizationKey=f.OrganizationKey
JOIN dw.DimScenario s ON s.ScenarioKey=f.ScenarioKey
WHERE s.ScenarioName='Actual'
GROUP BY CAST(f.[Date] AS date), f.OrganizationKey, o.CurrencyKey
ORDER BY period, f.OrganizationKey;
