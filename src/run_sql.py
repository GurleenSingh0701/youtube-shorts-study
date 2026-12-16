"""Run one SQL file or every SQL file in a folder, and save each result as a CSV.
Usage:
  python src/run_sql.py sql/q1_overview.sql
  python src/run_sql.py sql/
"""
import sys
from pathlib import Path

import duckdb

if len(sys.argv) < 2:
    sys.exit("Usage: python src/run_sql.py sql/<file>.sql  or  python src/run_sql.py sql/")

con = duckdb.connect()
con.execute("CREATE OR REPLACE VIEW videos AS SELECT * FROM 'data/clean/videos_clean.parquet'")
con.execute("CREATE OR REPLACE VIEW channels AS SELECT * FROM 'data/clean/channels_clean.csv'")

target = Path(sys.argv[1])
sql_files = sorted(target.glob("*.sql")) if target.is_dir() else [target]

out_dir = Path("reports/results")
out_dir.mkdir(parents=True, exist_ok=True)

for sql_file in sql_files:
    if sql_file.name.startswith("00"):
        continue  # setup file, only for VS Code
    try:
        result = con.sql(sql_file.read_text(encoding="utf-8")).df()
    except Exception as e:
        print(f"\n✗ {sql_file.name}: {e}")
        continue
    result.to_csv(out_dir / f"{sql_file.stem}.csv", index=False)
    print(f"\n✓ {sql_file.name}: {len(result)} rows")
    print(result.head().to_string())