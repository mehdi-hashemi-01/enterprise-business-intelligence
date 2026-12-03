-- Inventory balances only at a single date. Do not sum balances across dates.
WITH history AS (
    SELECT COUNT_BIG(*) AS inventory_records,
        COUNT_BIG(DISTINCT ProductKey) AS observed_products,
        MIN(MovementDate) AS first_date,
        MAX(MovementDate) AS latest_observed_date,
        SUM(CONVERT(bigint, CASE WHEN IsNegativeBalance = 1 THEN 1 ELSE 0 END)) AS negative_balance_records
    FROM [bi].[vInventory]
),
latest AS (
    SELECT COUNT_BIG(*) AS snapshot_records,
        COUNT_BIG(DISTINCT i.ProductKey) AS snapshot_products,
        SUM(CONVERT(bigint, CASE WHEN i.UnitsBalance < 0 THEN 1 ELSE 0 END)) AS negative_products,
        SUM(CONVERT(bigint, CASE WHEN i.UnitsBalance = 0 THEN 1 ELSE 0 END)) AS zero_balance_products,
        SUM(CONVERT(bigint, CASE WHEN i.UnitsBalance > 0 THEN 1 ELSE 0 END)) AS positive_balance_products
    FROM [bi].[vInventory] AS i
    CROSS JOIN history AS h
    WHERE i.MovementDate = h.latest_observed_date
)
SELECT h.*, l.*, h.observed_products - l.snapshot_products AS products_not_observed_on_latest_date
FROM history AS h CROSS JOIN latest AS l;
