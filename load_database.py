import duckdb

con = duckdb.connect("finops.duckdb")

for name in ["aws_cur", "azure_billing"]:
    con.sql(f"""
        CREATE OR REPLACE TABLE {name} AS
        SELECT * FROM 'data/raw/{name}.parquet'
    """)

print("AWS cost by service")
con.sql("""
    SELECT "lineItem/ProductCode" AS service,
           ROUND(SUM("lineItem/UnblendedCost"), 2) AS total_cost
    FROM aws_cur
    GROUP BY service
    ORDER BY total_cost DESC
""").show()

con.close()