import json
import urllib.request

import duckdb
import pandas as pd
from sklearn.ensemble import IsolationForest

DEMO = False         # True = add one fake spike so you can see an alert
WEBHOOK_URL = ""     # paste a webhook address here later (optional)
SPIKE_TIMES = 6      # alert only if a day costs this many times the usual

con = duckdb.connect("finops.duckdb", read_only=True)
daily = con.sql("""
    SELECT ResourceId, CAST(ChargePeriodStart AS DATE) AS day,
           SUM(EffectiveCost) AS cost
    FROM focus_costs
    GROUP BY ResourceId, day
""").df()
con.close()

if DEMO:
    last_day = daily["day"].max()
    row = (daily["ResourceId"] == daily["ResourceId"].iloc[0]) & (daily["day"] == last_day)
    if row.any():
        daily.loc[row, "cost"] *= 8
    else:
        extra = {"ResourceId": daily["ResourceId"].iloc[0], "day": last_day, "cost": 400.0}
        daily = pd.concat([daily, pd.DataFrame([extra])], ignore_index=True)

alerts = []
for resource, group in daily.groupby("ResourceId"):
    if len(group) < 20:
        continue
    model = IsolationForest(contamination=0.01, random_state=42)
    flags = model.fit_predict(group[["cost"]])
    typical = group["cost"].median()
    for (_, r), flag in zip(group.iterrows(), flags):
        # unusual AND much higher than normal (spikes up only)
        if flag == -1 and r["cost"] > typical * SPIKE_TIMES:
            alerts.append({"resource": resource, "day": str(r["day"]),
                           "cost": round(r["cost"], 2),
                           "typical_cost": round(typical, 2)})

print(f"Spikes found: {len(alerts)}")
for a in alerts:
    print(f"ALERT  {a['resource']}  {a['day']}  cost {a['cost']}  (typical {a['typical_cost']})")

if alerts and WEBHOOK_URL:
    request = urllib.request.Request(
        WEBHOOK_URL,
        data=json.dumps({"text": f"{len(alerts)} cloud cost spike(s)", "alerts": alerts}).encode(),
        headers={"Content-Type": "application/json"})
    urllib.request.urlopen(request)
    print("Webhook sent")