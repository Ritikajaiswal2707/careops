"""Load CareOps CSVs into in-memory SQLite and run every query in queries.sql.
Usage: python sql/run.py   (from repo root)"""
import sqlite3, pandas as pd, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
con = sqlite3.connect(":memory:")
for t in ["appointments","communications","operational","patients","providers","availability"]:
    pd.read_csv(root/"data"/f"{t}.csv").to_sql(t, con, index=False)
text = (root/"sql"/"queries.sql").read_text()
parts = re.split(r"(?m)^(?=-- Q\d+\.)", text)
for p in parts:
    if not p.startswith("-- Q"): continue
    title = p.splitlines()[0][3:]
    print(f"\n### {title}")
    print(pd.read_sql_query(p, con).to_string(index=False))
