import time
import clickhouse_connect

client = clickhouse_connect.get_client(
    host="localhost", port=8123,
    username="default", password="finops123"
)

client.command("DROP TABLE IF EXISTS focus_speed_test")
client.command("""
    CREATE TABLE focus_speed_test (
        ChargePeriodStart Date,
        ProviderName String,
        EffectiveCost Float64
    ) ENGINE = MergeTree
    ORDER BY ChargePeriodStart
""")

client.command("""
    INSERT INTO focus_speed_test
    SELECT toDate('2026-01-01') + rand(1) % 365,
           if(number % 2 = 0, 'AWS', 'Microsoft'),
           (rand(2) % 200) / 100
    FROM numbers(10000000)
""")

start = time.perf_counter()
result = client.query("""
    SELECT toStartOfMonth(ChargePeriodStart) AS month,
           round(sum(EffectiveCost), 2) AS total_cost
    FROM focus_speed_test
    GROUP BY month
    ORDER BY month
""")
seconds = time.perf_counter() - start

for month, total in result.result_rows:
    print(month, total)

rows = client.command("SELECT count() FROM focus_speed_test")
print(f"Rows: {int(rows):,}")
print(f"Query time: {seconds:.3f} seconds")