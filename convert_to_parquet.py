import duckdb

for name in ["aws_cur", "azure_billing"]:
    duckdb.sql(f"""
        COPY (SELECT * FROM read_csv_auto('data/raw/{name}.csv'))
        TO 'data/raw/{name}.parquet' (FORMAT parquet)
    """)
    rows = duckdb.sql(
        f"SELECT COUNT(*) FROM 'data/raw/{name}.parquet'"
    ).fetchone()[0]
    print(f"{name}.parquet: {rows:,} rows")