import duckdb
import clickhouse_connect

duck = duckdb.connect("finops.duckdb", read_only=True)
rows = duck.execute("""
    SELECT usage_date,
           CAST(shared_cost AS DOUBLE),
           premium_users,
           free_users,
           cost_per_premium_user
    FROM cost_per_user
    ORDER BY usage_date
""").fetchall()

client = clickhouse_connect.get_client(
    host="localhost", port=8123,
    username="default", password="finops123"
)

client.command("DROP TABLE IF EXISTS cost_per_user")
client.command("""
    CREATE TABLE cost_per_user (
        usage_date Date,
        shared_cost Float64,
        premium_users UInt32,
        free_users UInt32,
        cost_per_premium_user Float64
    ) ENGINE = MergeTree
    ORDER BY usage_date
""")

client.insert("cost_per_user", rows, column_names=[
    "usage_date", "shared_cost", "premium_users",
    "free_users", "cost_per_premium_user"
])

print("Rows loaded:", client.command("SELECT count() FROM cost_per_user"))