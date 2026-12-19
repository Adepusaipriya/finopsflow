from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(7)
dates = pd.date_range("2026-09-16", periods=91)

users = pd.DataFrame({
    "usage_date": dates.strftime("%Y-%m-%d"),
    "premium_users": rng.integers(900, 1101, len(dates)),
    "free_users": rng.integers(4500, 5501, len(dates)),
})
users.to_csv("data/raw/daily_users.csv", index=False)

# Assumption: one premium user uses as much as 3 free users
Path("models/cost_per_user.sql").write_text("""{{ config(materialized='table') }}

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
""")

print("User data and model created")