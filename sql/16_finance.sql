SELECT CAST(f.[Date] AS date) AS period, f.OrganizationKey AS org,
       f.DepartmentGroupKey AS department, f.AccountKey AS account,
       f.OrganizationCurrencyKey AS currency, s.ScenarioName AS scenario,
       SUM(CAST(f.Amount AS decimal(38,4))) AS amount
FROM bi.vFinance f JOIN dw.DimScenario s ON f.ScenarioKey=s.ScenarioKey
WHERE s.ScenarioName IN ('Actual','Budget')
GROUP BY CAST(f.[Date] AS date),f.OrganizationKey,f.DepartmentGroupKey,
         f.AccountKey,f.OrganizationCurrencyKey,s.ScenarioName;
