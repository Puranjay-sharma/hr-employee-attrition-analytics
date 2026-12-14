"""Execute and print all 8 HR Workforce SQL queries in sql/01_hr_analysis.sql."""

import sqlite3
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_DIR / "output"
SQL_FILE = PROJECT_DIR / "sql" / "01_hr_analysis.sql"


def main() -> None:
    conn = sqlite3.connect(":memory:")
    for tbl in ["fact_employees", "dim_departments", "dim_job_roles"]:
        df = pd.read_csv(OUTPUT_DIR / f"{tbl}.csv")
        df.to_sql(tbl, conn, index=False, if_exists="replace")

    raw_sql = SQL_FILE.read_text(encoding="utf-8")
    stmts = [
        s.strip()
        for s in raw_sql.split(";")
        if s.strip() and not all(ln.strip().startswith("--") or not ln.strip() for ln in s.splitlines())
    ]
    for idx, stmt in enumerate(stmts, start=1):
        res = pd.read_sql_query(stmt, conn)
        print(f"\n=== SQL QUERY {idx} ({len(res)} rows) ===")
        print(res.to_string(index=False))

    conn.close()
    print("\nSQL_VERIFY_OK")


if __name__ == "__main__":
    main()
