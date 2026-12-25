import duckdb

con = duckdb.connect("finops.duckdb", read_only=True)

# Look at one AWS EC2 charge and one Azure VM charge
ec2 = con.sql("""
    SELECT * FROM focus_costs
    WHERE ProviderName = 'AWS' AND ServiceName = 'AmazonEC2' LIMIT 1
""").df()
vm = con.sql("""
    SELECT * FROM focus_costs
    WHERE ProviderName = 'Microsoft' AND ServiceName = 'Virtual Machines' LIMIT 1
""").df()
con.close()

print("AWS EC2 row (in FOCUS format)")
print(ec2.T.to_string(header=False))
print()
print("Azure VM row (in FOCUS format)")
print(vm.T.to_string(header=False))
print()

same_columns = list(ec2.columns) == list(vm.columns)
same_types = list(ec2.dtypes.astype(str)) == list(vm.dtypes.astype(str))
same_category = ec2["ServiceCategory"].iloc[0] == vm["ServiceCategory"].iloc[0]
has_cost = ec2["EffectiveCost"].notna().all() and vm["EffectiveCost"].notna().all()

print("AUDIT RESULT")
print("  Same column names:    ", "PASS" if same_columns else "FAIL")
print("  Same column types:    ", "PASS" if same_types else "FAIL")
print("  Same ServiceCategory: ", "PASS" if same_category else "FAIL", f"({ec2['ServiceCategory'].iloc[0]})")
print("  EffectiveCost filled: ", "PASS" if has_cost else "FAIL")