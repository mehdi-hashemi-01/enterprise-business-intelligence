-- Account signs, scenario comparability and currency basis need separate validation.
-- Counts by scenario and organization currency give coverage, not P&L totals.
WITH coverage AS (
    SELECT ScenarioKey AS scenario_key, OrganizationCurrencyKey AS organization_currency_key,
        COUNT_BIG(*) AS finance_records,
        COUNT_BIG(DISTINCT OrganizationKey) AS organizations,
        COUNT_BIG(DISTINCT AccountKey) AS accounts,
        COUNT_BIG(DISTINCT DepartmentGroupKey) AS department_groups,
        MIN(CONVERT(date, [Date])) AS first_date,
        MAX(CONVERT(date, [Date])) AS last_date,
        SUM(CONVERT(bigint, CASE WHEN Amount < 0 THEN 1 ELSE 0 END)) AS negative_amount_records,
        SUM(CONVERT(bigint, CASE WHEN Amount = 0 THEN 1 ELSE 0 END)) AS zero_amount_records,
        SUM(CONVERT(bigint, CASE WHEN Amount > 0 THEN 1 ELSE 0 END)) AS positive_amount_records
    FROM [bi].[vFinance]
    GROUP BY ScenarioKey, OrganizationCurrencyKey
)
SELECT t.*, s.ScenarioName AS scenario_name, c.CurrencyAlternateKey AS organization_currency_code
FROM coverage AS t
JOIN [dw].[DimScenario] AS s ON t.scenario_key = s.ScenarioKey
JOIN [dw].[DimCurrency] AS c ON t.organization_currency_key = c.CurrencyKey
ORDER BY t.scenario_key, t.organization_currency_key;
