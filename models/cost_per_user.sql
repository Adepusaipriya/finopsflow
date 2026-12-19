{{ config(materialized='table') }}

WITH shared AS (
    SELECT ChargePeriodStart AS usage_date,
           SUM(total_cost) AS shared_cost
    FROM {{ ref('daily_costs') }}
    WHERE ServiceCategory IN ('Compute', 'Databases')
    GROUP BY 1
)
SELECT s.usage_date,
       ROUND(s.shared_cost, 2) AS shared_cost,
       u.premium_users,
       u.free_users,
       ROUND(s.shared_cost * 3 / (u.premium_users * 3 + u.free_users), 4)
           AS cost_per_premium_user
FROM shared s
JOIN 'data/raw/daily_users.csv' u ON s.usage_date = u.usage_date
