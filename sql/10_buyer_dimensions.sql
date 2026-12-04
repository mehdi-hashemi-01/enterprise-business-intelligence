-- Only analytical attributes; do not extract names, contact details or addresses.
SELECT
    N'Internet' AS sales_channel,
    CustomerKey AS buyer_key,
    CustomerAlternateKey AS alternate_key,
    BirthDate AS birth_date,
    Gender AS gender,
    MaritalStatus AS marital_status,
    EnglishEducation AS education,
    EnglishOccupation AS occupation,
    CAST(NULL AS nvarchar(max)) AS business_type
FROM dw.DimCustomer
UNION ALL
SELECT
    N'Reseller', ResellerKey, ResellerAlternateKey,
    CAST(NULL AS date), NULL, NULL, NULL, NULL, BusinessType
FROM dw.DimReseller;
