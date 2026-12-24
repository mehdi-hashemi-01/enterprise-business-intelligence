-- SQL Server. Export the first result as data/stage17_inputs/FactProductInventory.csv with headers.
SELECT ProductKey, DateKey, MovementDate, UnitsIn, UnitsOut, UnitsBalance, UnitCost
FROM dw.FactProductInventory
ORDER BY ProductKey, MovementDate;

-- Compare daily balances only on consecutive dates.
WITH daily AS (
 SELECT ProductKey, MovementDate, UnitsBalance, UnitsIn, UnitsOut,
 LAG(MovementDate) OVER (PARTITION BY ProductKey ORDER BY MovementDate) AS prior_date,
 LAG(UnitsBalance) OVER (PARTITION BY ProductKey ORDER BY MovementDate) AS prior_balance
 FROM dw.FactProductInventory
)
SELECT ProductKey, COUNT_BIG(*) AS observed_days,
 SUM(CASE WHEN UnitsBalance < 0 THEN 1 ELSE 0 END) AS negative_days,
 SUM(CASE WHEN DATEDIFF(day,prior_date,MovementDate)>1 THEN 1 ELSE 0 END) AS gaps,
 SUM(CASE WHEN DATEDIFF(day,prior_date,MovementDate)=1 AND
 CAST(UnitsBalance AS bigint)-prior_balance<>UnitsIn-UnitsOut THEN 1 ELSE 0 END) AS mismatches
FROM daily GROUP BY ProductKey ORDER BY negative_days DESC,ProductKey;
