# HR Workforce, Attrition Drivers & ML Flight-Risk Analytics

[![HR Attrition Pipeline & QA Validation](https://github.com/Puranjay-sharma/hr-employee-attrition-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/Puranjay-sharma/hr-employee-attrition-analytics/actions/workflows/ci.yml)

**Live Interactive Dashboard:** [Launch Interactive Dashboard (GitHub Pages)](https://puranjay-sharma.github.io/hr-employee-attrition-analytics/) · **Source Dataset:** [Kaggle (`pavansubhasht/ibm-hr-analytics-attrition-dataset`)](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)

An end-to-end **People Analytics & Explanatory HR Modeling** case study analyzing **1,470 employee records** (`237` exits, `16.12%` attrition) via normalized star-schema modeling, verified SQL analytics, 5-fold stratified CV Logistic Regression trained strictly on workplace features (**0.8281 ROC-AUC**, **0.095 Brier score**; `Age`, `Gender`, and `MaritalStatus` excluded), zero-trust CI rebuilds, interactive HTML dashboard, and a 2-page Power BI (`.pbip`) report. *(Educational analytics case study—not a fairness-certified or production HR decision system, as workplace features like `Department` and `JobRole` can still act as indirect demographic proxies.)*

---

## Executive Snapshot

| Metric | Verified Value |
| :--- | :--- |
| **Workforce Audited** | **1,470** employees (`0` nulls, `0` duplicates; `3` constant noise columns stripped) |
| **Overall Attrition Rate** | **16.12%** (`237` exits · `1,233` currently retained staff) |
| **OverTime Attrition Multiplier** | **30.53% (`OverTime = Yes`)** vs. **10.44% (`OverTime = No`)** — nearly **3×** risk |
| **Highest-Turnover Role** | **Sales Representative (39.76%)** · **Lab Technician (23.94%)** · **HR (23.08%)** |
| **ML Model Validation (5-Fold CV)** | **0.8281 ROC-AUC** (Brier `0.095`) · **62.96%** observed rate in `>=40%` tier (`70` retained profiles in sample) |

---

## Key People Insights

1. **Overtime Triples Churn Across Every Department Despite Identical Pay:** Overtime workers average **30.53% attrition** (`37.50%` in Sales, `27.31%` in R&D, `29.41%` in HR) vs. **10.44%** without overtime, despite nearly equal average salaries (`$6,549` vs. `$6,485/mo`).
2. **First-Year Onboarding Cliff (`34.88%`) & Zero-Equity Churn (`24.41%`):** Employees in `0–1 Yr (Early)` tenure leave at **34.88% (`75 / 215`)**, over 3× higher than `10+ Yr` veterans (`10.38%`). Employees without stock options (`Level 0`) churn at **24.41%** vs. **9.40% (Level 1)** and **7.59% (Level 2)**.
3. **Pay Gap, Travel Burden & Promotion Stagnation:** Exiting staff earned lower median monthly income (**\$3,202 vs. \$5,204**), and frequent business travelers exited at **24.91%** (`3.1×` higher than non-travelers at `8.00%`).
4. **Workplace-Only Risk Model Highlights 70 Retained High-Risk Profiles:** Excluding demographic variables (`Age`, `Gender`, `MaritalStatus`), 5-fold stratified CV Logistic Regression confirms `OverTime_Yes`, `Travel_Frequently`, and `YearsSinceLastPromotion` accelerate exit risk—with **70 retained profiles in the historical sample** falling in the `>=40%` tier (`62.96%` historical exit rate vs. `6.54%` in `<20%`, evaluated across 3 broad risk tiers).

---

## Visual Insights

![Department and Role Attrition](charts/01_department_and_role_attrition.png)
![OverTime Multiplier by Department](charts/02_overtime_multiplier_by_dept.png)
![Tenure and Stock Option Retention](charts/03_tenure_and_stock_retention.png)
![Monthly Income and Business Travel Risk](charts/04_income_and_travel_risk.png)
![Top 15 ML Attrition Drivers](charts/05_ml_attrition_drivers.png)
![ML Risk Calibration and Active High-Risk Pool](charts/06_ml_risk_calibration_and_active_pool.png)

---

## Scenario-Based Retention Strategy & Weekly HR Actions
- **Address Chronic Burnout (`70` Retained High-Risk Profiles in Sample):** Prioritize overtime caps and travel rotation before relying on compensation counteroffers.
- **Revamp Month 1–12 Onboarding & Early Equity:** Target `Sales Representatives` (`39.76%` attrition) and `0–1 Yr` cohorts (`34.88%`) with 6-month milestone reviews and Level-1 equity grants.
- **Manager Retention Checklists:** Track `OverTime = Yes`, `YearsSinceLastPromotion >= 5`, and `Active High-Risk Staff` monthly inside the interactive dashboard.

---

## How to Reproduce

```bash
pip install -r requirements.txt
python scripts/01_clean_and_hr_schema.py
python scripts/02_eda_ml_and_charts.py
python scripts/03_build_interactive_dashboard.py
python scripts/04_verify_sql.py
python scripts/05_validate_pipeline.py
```

## Power BI Project (`powerbi/hr_dashboard.pbip`)
- **Format:** Source-controlled `.pbip` using **PBIR** report definitions and a **TMDL** star-schema model (`fact_employees`, `dim_departments`, `dim_job_roles`, `_Measures`) with **Auto Date/Time disabled** (`__PBI_TimeIntelligenceEnabled = 0`).
- **2-Page Report:** **Page 1 (`Workforce & Attrition Drivers`)** covers Headcount/Attrition/Income/Active High-Risk KPIs, Department/OverTime/Tenure slicers, Role/OverTime/Tenure visuals; **Page 2 (`ML Flight-Risk Watchlist`)** covers ML Risk tier split, Equity lock-in chart, and Active Retention Explorer table.
