"""Zero-trust validation checks for HR Attrition star schema, ML calibration, SQL, PBIR & HTML."""

import json
import re
import sqlite3
from pathlib import Path
import pandas as pd
from sklearn.metrics import roc_auc_score

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_DIR / "raw" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
OUTPUT_DIR = PROJECT_DIR / "output"
SQL_FILE = PROJECT_DIR / "sql" / "01_hr_analysis.sql"
PBIR_DIR = PROJECT_DIR / "powerbi" / "hr_dashboard.Report"


def main() -> None:
    fact = pd.read_csv(OUTPUT_DIR / "fact_employees.csv")
    depts = pd.read_csv(OUTPUT_DIR / "dim_departments.csv")
    roles = pd.read_csv(OUTPUT_DIR / "dim_job_roles.csv")

    for name, df, pk in [
        ("fact_employees", fact, "employee_id"),
        ("dim_departments", depts, "department_id"),
        ("dim_job_roles", roles, "job_role_id"),
    ]:
        assert int(df.isna().sum().sum()) == 0, f"Null values in {name}"
        assert df[pk].is_unique, f"Duplicate PK in {name}.{pk}"

    raw = pd.read_csv(RAW_CSV)
    assert len(fact) == len(raw)
    assert int(fact["attrition_flag"].sum()) == int((raw["Attrition"] == "Yes").sum())
    assert set(fact["department_id"]) == set(depts["department_id"])
    assert set(fact["job_role_id"]) == set(roles["job_role_id"])
    assert (fact["ml_attrition_risk_prob"].between(0.0, 1.0)).all()
    auc = roc_auc_score(fact["attrition_flag"], fact["ml_attrition_risk_prob"])
    assert auc >= 0.80, f"Unexpected low CV ROC-AUC: {auc}"

    conn = sqlite3.connect(":memory:")
    for tbl, df in [("fact_employees", fact), ("dim_departments", depts), ("dim_job_roles", roles)]:
        df.to_sql(tbl, conn, index=False, if_exists="replace")
    raw_sql = SQL_FILE.read_text(encoding="utf-8")
    stmts = [s.strip() for s in raw_sql.split(";") if s.strip() and not all(ln.strip().startswith("--") or not ln.strip() for ln in s.splitlines())]
    for s in stmts:
        res = pd.read_sql_query(s, conn)
        assert len(res) > 0
    conn.close()

    pbir_files = list(PBIR_DIR.rglob("*.json"))
    assert len(pbir_files) > 0
    for f in pbir_files:
        json.loads(f.read_text(encoding="utf-8"))
    tmdl_dir = PROJECT_DIR / "powerbi" / "hr_dashboard.SemanticModel" / "definition" / "tables"
    assert not list(tmdl_dir.glob("LocalDateTable_*.tmdl"))
    assert not list(tmdl_dir.glob("DateTableTemplate_*.tmdl"))

    html_rep = (PROJECT_DIR / "reports" / "hr_interactive_dashboard.html").read_text(encoding="utf-8")
    html_docs = (PROJECT_DIR / "docs" / "index.html").read_text(encoding="utf-8")
    assert html_rep == html_docs
    data = json.loads(re.search(r"const DATA = (\{.*?\});", html_docs).group(1))
    assert len(data["rows"]) > 0 and len(data["watchlist"]) > 0

    print(f"VALIDATION_PASSED: rows={len(fact)}, exits={int(fact['attrition_flag'].sum())}, cv_auc={auc:.4f}, sql_queries={len(stmts)}, pbir_json={len(pbir_files)}")


if __name__ == "__main__":
    main()
