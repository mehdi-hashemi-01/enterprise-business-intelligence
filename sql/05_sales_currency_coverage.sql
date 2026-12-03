-- Coverage of exact currency/date keys. Missing rates (including any base currency)
-- are not assigned a rate of 1; neither direction nor currency basis is inferred.
WITH coverage AS (
    SELECT s.SalesChannel AS sales_channel, s.CurrencyKey AS currency_key,
        COUNT_BIG(*) AS sales_lines,
        COUNT_BIG(r.CurrencyKey) AS matched_rate_lines,
        SUM(CONVERT(bigint, CASE WHEN r.CurrencyKey IS NOT NULL
            AND r.AverageRate > 0 AND r.EndOfDayRate > 0 THEN 1 ELSE 0 END)) AS positive_rate_lines
    FROM [bi].[vFactSales] AS s
    LEFT JOIN [dw].[FactCurrencyRate] AS r
        ON s.CurrencyKey = r.CurrencyKey AND s.OrderDateKey = r.DateKey
    GROUP BY s.SalesChannel, s.CurrencyKey
)
SELECT t.sales_channel, t.currency_key, c.CurrencyAlternateKey AS currency_code,
    t.sales_lines, t.matched_rate_lines,
    t.sales_lines - t.matched_rate_lines AS missing_rate_lines,
    t.positive_rate_lines,
    t.matched_rate_lines - t.positive_rate_lines AS nonpositive_rate_lines,
    CAST(100.0 * t.matched_rate_lines / NULLIF(t.sales_lines, 0) AS decimal(12,6)) AS matched_rate_pct
FROM coverage AS t
JOIN [dw].[DimCurrency] AS c ON t.currency_key = c.CurrencyKey
ORDER BY t.sales_channel, t.currency_key;
