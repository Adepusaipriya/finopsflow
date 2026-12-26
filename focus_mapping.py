import duckdb

con = duckdb.connect("finops.duckdb")

con.sql("""
CREATE OR REPLACE TABLE focus_costs AS
WITH combined AS (
    SELECT 'AWS' AS ProviderName,
           "lineItem/UsageStartDate" AS ChargePeriodStart,
           "lineItem/UsageAccountId" AS SubAccountId,
           "lineItem/ProductCode" AS ServiceName,
           "lineItem/ResourceId" AS ResourceId,
           "product/region" AS RegionName,
           "lineItem/UsageAmount" AS ConsumedQuantity,
           "lineItem/UnblendedCost" AS BilledCost
    FROM aws_cur
    UNION ALL
    SELECT 'Microsoft', Date, SubscriptionId, MeterCategory,
           ResourceId, ResourceLocation, Quantity, CostInBillingCurrency
    FROM azure_billing
)
SELECT *,
       BilledCost AS EffectiveCost,  -- mock data has no discounts
       'Usage' AS ChargeCategory,    -- mock data has usage charges only
       CASE
           WHEN ServiceName IN ('AmazonEC2', 'Virtual Machines') THEN 'Compute'
           WHEN ServiceName IN ('AmazonRDS', 'SQL Database') THEN 'Databases'
           WHEN ServiceName IN ('AmazonS3', 'Storage') THEN 'Storage'
           ELSE 'Other'
       END AS ServiceCategory
FROM combined
""")

con.sql("""
    SELECT ProviderName, RegionName, ChargeCategory,
           COUNT(*) AS total_rows,
           ROUND(SUM(EffectiveCost), 2) AS total_cost
    FROM focus_costs
    GROUP BY ALL
    ORDER BY ProviderName, RegionName
""").show()

con.close()