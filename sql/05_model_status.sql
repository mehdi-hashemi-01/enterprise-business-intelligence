-- Confirm the committed Stage 04 model before calculating metrics.
SELECT
    DB_NAME() AS database_name,
    (SELECT COUNT(*) FROM sys.tables WHERE schema_id = SCHEMA_ID(N'dw')) AS warehouse_tables,
    (SELECT COUNT(*) FROM sys.columns AS c JOIN sys.tables AS t ON c.object_id = t.object_id
        WHERE t.schema_id = SCHEMA_ID(N'dw')) AS warehouse_columns,
    (SELECT COUNT(*) FROM sys.key_constraints AS k JOIN sys.tables AS t ON k.parent_object_id = t.object_id
        WHERE t.schema_id = SCHEMA_ID(N'dw') AND k.type = 'PK') AS primary_keys,
    (SELECT COUNT(*) FROM sys.foreign_keys AS f JOIN sys.tables AS t ON f.parent_object_id = t.object_id
        WHERE t.schema_id = SCHEMA_ID(N'dw')) AS foreign_keys,
    (SELECT COUNT(*) FROM sys.foreign_keys AS f JOIN sys.tables AS t ON f.parent_object_id = t.object_id
        WHERE t.schema_id = SCHEMA_ID(N'dw') AND f.is_disabled = 0 AND f.is_not_trusted = 0) AS trusted_foreign_keys,
    (SELECT COUNT(*) FROM sys.views WHERE schema_id = SCHEMA_ID(N'bi')) AS reporting_views;
