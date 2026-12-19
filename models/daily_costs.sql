{{ config(materialized='table') }}

SELECT ChargePeriodStart,
       ProviderName,
       SubAccountId,
       ServiceCategory,
       ROUND(SUM(EffectiveCost), 2) AS total_cost
FROM main.focus_costs
GROUP BY ALL
