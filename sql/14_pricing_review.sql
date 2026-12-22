-- SQL Server, optional invoice review. Validate transaction details before a pilot.
DECLARE @CurrencyKey int = 100;
DECLARE @Target decimal(8,5) = 0.05;
WITH lines AS (
 SELECT p.ProductAlternateKey AS sku, f.ProductKey, f.ResellerKey,
        f.SalesOrderNumber, f.SalesOrderLineNumber, f.OrderDate, f.CurrencyKey,
        f.OrderQuantity AS qty, f.DiscountAmount AS discount_amount,
        f.SalesAmount AS net_sales, f.TotalProductCost AS cost
 FROM bi.vFactSales AS f
 JOIN bi.vDimProduct AS p ON f.ProductKey=p.ProductKey
 WHERE f.SalesChannel=N'Reseller' AND f.CurrencyKey=@CurrencyKey
   AND f.OrderDate >= '20101229' AND f.OrderDate < '20131130'
)
SELECT *, net_sales-cost AS gross_profit,
       net_sales/NULLIF(qty*1.0,0) AS net_unit_price,
       cost/NULLIF(qty*1.0,0) AS break_even_price,
       cost/NULLIF(qty*(1-@Target),0) AS target_price,
       CASE WHEN (net_sales+discount_amount)*(1-@Target)>=cost
            THEN 100.0*(1-cost/NULLIF((net_sales+discount_amount)*(1-@Target),0))
       END AS discount_cap_pct
FROM lines
ORDER BY gross_profit, SalesOrderNumber, SalesOrderLineNumber;
