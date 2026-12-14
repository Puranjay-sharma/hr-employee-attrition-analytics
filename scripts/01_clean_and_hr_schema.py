"""Audit IBM HR Attrition dataset, drop constant noise, build star schema, and fit CV risk model."""

import json
import shutil
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_DIR / "raw" / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
OUTPUT_DIR = PROJECT_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def ensure_raw() -> None:
    if RAW_CSV.exists():
        return
    import kagglehub

    src = Path(kagglehub.dataset_download("pavansubhasht/ibm-hr-analytics-attrition-dataset"))
    RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src / "WA_Fn-UseC_-HR-Employee-Attrition.csv", RAW_CSV)


def tenure_band(yrs: int) -> str:
    if yrs < 2:
        return "0-1 Yr (Early)"
    if yrs <= 4:
        return "2-4 Yrs (Growth)"
    if yrs <= 9:
        return "5-9 Yrs (Core)"
    return "10+ Yrs (Veteran)"


def risk_tier(p: float) -> str:
    if p >= 0.40:
        return "High Risk (>=40%)"
    if p >= 0.20:
        return "Moderate Risk (20-39%)"
    return "Low Risk (<20%)"


def main() -> None:
    ensure_raw()
    raw = pd.read_csv(RAW_CSV)
    raw_rows = int(len(raw))
    dupes = int(raw.duplicated().sum())
    nulls = int(raw.isna().sum().sum())

    const_cols = [c for c in raw.columns if raw[c].nunique() <= 1]
    df = raw.drop(columns=const_cols).copy()
    df["attrition_flag"] = (df["Attrition"] == "Yes").astype(int)
    df["tenure_band"] = df["YearsAtCompany"].apply(tenure_band)

    # Fit leak-free 5-fold stratified out-of-fold Logistic Regression on workplace/role/comp/tenure features ONLY
    # (Excludes Age, Gender, and MaritalStatus for workforce fairness)
    num_cols = [
        "DistanceFromHome",
        "EnvironmentSatisfaction",
        "JobInvolvement",
        "JobLevel",
        "JobSatisfaction",
        "MonthlyIncome",
        "NumCompaniesWorked",
        "PercentSalaryHike",
        "RelationshipSatisfaction",
        "StockOptionLevel",
        "TotalWorkingYears",
        "TrainingTimesLastYear",
        "WorkLifeBalance",
        "YearsAtCompany",
        "YearsInCurrentRole",
        "YearsSinceLastPromotion",
        "YearsWithCurrManager",
    ]
    cat_cols = ["BusinessTravel", "Department", "EducationField", "JobRole", "OverTime"]

    pre = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore"), cat_cols),
        ]
    )
    clf = Pipeline([("pre", pre), ("lr", LogisticRegression(max_iter=1500, random_state=42))])
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof_probs = cross_val_predict(clf, df[num_cols + cat_cols], df["attrition_flag"], cv=cv, method="predict_proba")[:, 1]
    cv_auc = round(float(roc_auc_score(df["attrition_flag"], oof_probs)), 4)
    cv_brier = round(float(brier_score_loss(df["attrition_flag"], oof_probs)), 4)

    clf.fit(df[num_cols + cat_cols], df["attrition_flag"])
    feat_names = clf.named_steps["pre"].get_feature_names_out()
    coefs = clf.named_steps["lr"].coef_[0]
    fi = (
        pd.DataFrame({"feature": feat_names, "log_odds_coef": coefs, "abs_coef": np.abs(coefs)})
        .sort_values("abs_coef", ascending=False)
        .head(15)
        .reset_index(drop=True)
    )
    fi["feature"] = fi["feature"].str.replace("num__", "", regex=False).str.replace("cat__", "", regex=False)
    fi["log_odds_coef"] = fi["log_odds_coef"].round(4)
    fi["abs_coef"] = fi["abs_coef"].round(4)
    fi.to_csv(OUTPUT_DIR / "ml_feature_importance.csv", index=False)

    df["ml_attrition_risk_prob"] = np.round(oof_probs, 4)
    df["ml_risk_tier"] = df["ml_attrition_risk_prob"].apply(risk_tier)

    # Dimensions
    depts = sorted(df["Department"].unique().tolist())
    dept_map = {d: i + 1 for i, d in enumerate(depts)}
    dim_departments = pd.DataFrame([{"department_id": i + 1, "department_name": d} for i, d in enumerate(depts)])
    dim_departments.to_csv(OUTPUT_DIR / "dim_departments.csv", index=False)

    roles = (
        df.groupby("JobRole", as_index=False)
        .agg(
            headcount=("EmployeeNumber", "count"),
            exits=("attrition_flag", "sum"),
            avg_monthly_income=("MonthlyIncome", "mean"),
        )
        .sort_values("JobRole")
        .reset_index(drop=True)
    )
    roles["job_role_id"] = np.arange(1, len(roles) + 1)
    roles["role_attrition_rate_pct"] = (roles["exits"] * 100 / roles["headcount"]).round(2)
    roles["avg_monthly_income"] = roles["avg_monthly_income"].round(2)
    dim_job_roles = roles[
        ["job_role_id", "JobRole", "headcount", "exits", "role_attrition_rate_pct", "avg_monthly_income"]
    ].rename(columns={"JobRole": "job_role"})
    dim_job_roles.to_csv(OUTPUT_DIR / "dim_job_roles.csv", index=False)

    role_map = dict(zip(dim_job_roles["job_role"], dim_job_roles["job_role_id"]))
    df["department_id"] = df["Department"].map(dept_map)
    df["job_role_id"] = df["JobRole"].map(role_map)

    fact_employees = df[
        [
            "EmployeeNumber",
            "department_id",
            "job_role_id",
            "Attrition",
            "attrition_flag",
            "Age",
            "Gender",
            "MaritalStatus",
            "BusinessTravel",
            "DistanceFromHome",
            "Education",
            "EducationField",
            "JobLevel",
            "MonthlyIncome",
            "PercentSalaryHike",
            "PerformanceRating",
            "StockOptionLevel",
            "OverTime",
            "WorkLifeBalance",
            "JobSatisfaction",
            "EnvironmentSatisfaction",
            "TotalWorkingYears",
            "TrainingTimesLastYear",
            "YearsAtCompany",
            "tenure_band",
            "YearsInCurrentRole",
            "YearsSinceLastPromotion",
            "YearsWithCurrManager",
            "ml_attrition_risk_prob",
            "ml_risk_tier",
        ]
    ].rename(
        columns={
            "EmployeeNumber": "employee_id",
            "Attrition": "attrition",
            "Age": "age",
            "Gender": "gender",
            "MaritalStatus": "marital_status",
            "BusinessTravel": "business_travel",
            "DistanceFromHome": "distance_from_home",
            "Education": "education_level",
            "EducationField": "education_field",
            "JobLevel": "job_level",
            "MonthlyIncome": "monthly_income",
            "PercentSalaryHike": "percent_salary_hike",
            "PerformanceRating": "performance_rating",
            "StockOptionLevel": "stock_option_level",
            "OverTime": "overtime",
            "WorkLifeBalance": "work_life_balance",
            "JobSatisfaction": "job_satisfaction",
            "EnvironmentSatisfaction": "environment_satisfaction",
            "TotalWorkingYears": "total_working_years",
            "TrainingTimesLastYear": "training_times_last_year",
            "YearsAtCompany": "years_at_company",
            "YearsInCurrentRole": "years_in_current_role",
            "YearsSinceLastPromotion": "years_since_last_promotion",
            "YearsWithCurrManager": "years_with_curr_manager",
        }
    ).sort_values("employee_id").reset_index(drop=True)
    fact_employees.to_csv(OUTPUT_DIR / "fact_employees.csv", index=False)

    retained_high_risk = int(((fact_employees["attrition_flag"] == 0) & (fact_employees["ml_risk_tier"] == "High Risk (>=40%)")).sum())
    audit = {
        "raw_rows": raw_rows,
        "dupes": dupes,
        "nulls": nulls,
        "constant_cols_dropped": const_cols,
        "exits": int(fact_employees["attrition_flag"].sum()),
        "attrition_rate_pct": round(float(fact_employees["attrition_flag"].mean() * 100), 2),
        "cv_roc_auc": cv_auc,
        "cv_brier_score": cv_brier,
        "retained_high_risk_employees": retained_high_risk,
    }
    (OUTPUT_DIR / "audit_metrics.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print("HR_ETL_OK:", json.dumps(audit))


if __name__ == "__main__":
    main()
