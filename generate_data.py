from pathlib import Path
import numpy as np
import pandas as pd

ROWS = 100_000  # rows per cloud; we will increase this later
rng = np.random.default_rng(42)
region_rng = np.random.default_rng(99)  # separate, so the other numbers stay the same

folder = Path("data/raw")
folder.mkdir(parents=True, exist_ok=True)

def random_dates():
    days = pd.to_timedelta(rng.integers(0, 91, ROWS), unit="D")
    return (pd.Timestamp("2026-09-16") + days).strftime("%Y-%m-%d")

def random_costs():
    return rng.gamma(2.0, 0.5, ROWS).round(4)

aws = pd.DataFrame({
    "lineItem/UsageStartDate": random_dates(),
    "lineItem/UsageAccountId": rng.choice(["aws-acct-01", "aws-acct-02"], ROWS),
    "lineItem/ProductCode": rng.choice(["AmazonEC2", "AmazonRDS", "AmazonS3"], ROWS),
    "lineItem/ResourceId": rng.choice([f"aws-res-{i:03}" for i in range(50)], ROWS),
    "lineItem/UsageAmount": rng.uniform(0.1, 24, ROWS).round(2),
    "lineItem/UnblendedCost": random_costs(),
})
aws["product/region"] = region_rng.choice(["us-east-1", "eu-west-1", "ap-south-1"], ROWS)

azure = pd.DataFrame({
    "Date": random_dates(),
    "SubscriptionId": rng.choice(["az-sub-01", "az-sub-02"], ROWS),
    "MeterCategory": rng.choice(["Virtual Machines", "SQL Database", "Storage"], ROWS),
    "ResourceId": rng.choice([f"az-res-{i:03}" for i in range(50)], ROWS),
    "Quantity": rng.uniform(0.1, 24, ROWS).round(2),
    "CostInBillingCurrency": random_costs(),
})
azure["ResourceLocation"] = region_rng.choice(["eastus", "westeurope", "centralindia"], ROWS)

aws.to_csv(folder / "aws_cur.csv", index=False)
azure.to_csv(folder / "azure_billing.csv", index=False)
print(f"Created {len(aws):,} AWS rows and {len(azure):,} Azure rows")