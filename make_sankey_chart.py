import duckdb
import pandas as pd
import plotly.graph_objects as go

flows = pd.read_csv("sankey_data.csv")

# Final step: how much of the shared Compute + Database cost
# is carried by premium users, and the cost per premium user
con = duckdb.connect("finops.duckdb", read_only=True)
usage = con.sql("SELECT * FROM cost_per_user").df()
con.close()

premium_cost = (usage["cost_per_premium_user"] * usage["premium_users"]).sum()
average = usage["cost_per_premium_user"].mean()
final_node = f"Cost per premium user: ${average:.2f}/day"

shared = flows[flows["Target"].isin(["Compute", "Databases"])]
totals = shared.groupby("Target")["Cost"].sum()
last_step = pd.DataFrame({
    "Source": totals.index,
    "Target": final_node,
    "Cost": (totals / totals.sum() * premium_cost).round(2).values,
})
flows = pd.concat([flows, last_step], ignore_index=True)

names = list(pd.unique(flows[["Source", "Target"]].values.ravel()))
position = {name: i for i, name in enumerate(names)}

figure = go.Figure(go.Sankey(
    node=dict(label=names, pad=20, thickness=20),
    link=dict(
        source=flows["Source"].map(position),
        target=flows["Target"].map(position),
        value=flows["Cost"],
    ),
))
figure.update_layout(
    title_text="Cloud spend: provider to business unit to service type to cost per premium user",
    font_size=14,
)

figure.write_html("sankey.html")
print("Created sankey.html")
print(final_node)