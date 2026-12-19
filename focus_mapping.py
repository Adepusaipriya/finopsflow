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
           "lineItem/UsageAmount" AS ConsumedQuantity,
           "lineItem/UnblendedCost" AS BilledCost
    FROM aws_cur
    UNION ALL
    SELECT 'Microsoft', Date, SubscriptionId, MeterCategory,
           ResourceId, Quantity, CostInBillingCurrency
    FROM azure_billing
)
SELECT *,
       BilledCost AS EffectiveCost,  -- mock data has no discounts
       CASE
           WHEN ServiceName IN ('AmazonEC2', 'Virtual Machines') THEN 'Compute'
           WHEN ServiceName IN ('AmazonRDS', 'SQL Database') THEN 'Databases'
           WHEN ServiceName IN ('AmazonS3', 'Storage') THEN 'Storage'
           ELSE 'Other'
       END AS ServiceCategory
FROM combined
""")

con.sql("""
    SELECT ProviderName, ServiceCategory, COUNT(*) AS total_rows,
           ROUND(SUM(EffectiveCost), 2) AS total_cost
    FROM focus_costs
    GROUP BY ProviderName, ServiceCategory
    ORDER BY ServiceCategory, ProviderName
""").show()

con.close()
