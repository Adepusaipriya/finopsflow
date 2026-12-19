import duckdb
import pandas as pd

# Mock rule: which business unit owns each cloud account
UNITS = {
    "aws-acct-01": "Product",
    "aws-acct-02": "Platform",
    "az-sub-01": "Product",
    "az-sub-02": "Data",
}

con = duckdb.connect("finops.duckdb", read_only=True)
costs = con.sql("""
    SELECT ProviderName, SubAccountId, ServiceCategory,
           SUM(EffectiveCost) AS cost
    FROM focus_costs
    GROUP BY ALL
""").df()
con.close()

costs["BusinessUnit"] = costs["SubAccountId"].map(UNITS)

step1 = costs.groupby(["ProviderName", "BusinessUnit"], as_index=False)["cost"].sum()
step1.columns = ["Source", "Target", "Cost"]

step2 = costs.groupby(["BusinessUnit", "ServiceCategory"], as_index=False)["cost"].sum()
step2.columns = ["Source", "Target", "Cost"]

flows = pd.concat([step1, step2], ignore_index=True)
flows["Cost"] = flows["Cost"].round(2)
flows.to_csv("sankey_data.csv", index=False)
print(flows.to_string(index=False))