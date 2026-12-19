from pathlib import Path

Path("models").mkdir(exist_ok=True)

Path("dbt_project.yml").write_text("""name: finopsflow
version: "1.0"
profile: finopsflow
model-paths: ["models"]
""")

Path("profiles.yml").write_text("""finopsflow:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: finops.duckdb
""")

Path("models/daily_costs.sql").write_text("""{{ config(materialized='table') }}

SELECT ChargePeriodStart,
       ProviderName,
       SubAccountId,
       ServiceCategory,
       ROUND(SUM(EffectiveCost), 2) AS total_cost
FROM main.focus_costs
GROUP BY ALL
""")

print("dbt files created")