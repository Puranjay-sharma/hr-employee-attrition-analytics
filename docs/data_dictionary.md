# Data Dictionary — HR Workforce & ML Attrition Star Schema

**Source:** [Kaggle — IBM HR Analytics Employee Attrition (`pavansubhasht/ibm-hr-analytics-attrition-dataset`)](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset) (`1,470` employee records; `3` zero-variance columns removed: `EmployeeCount`, `Over18`, `StandardHours`)  
**Grain of Fact Table:** One row per employee (`employee_id`)

---

## 1. `fact_employees` (`output/fact_employees.csv`)

- **Keys:** `employee_id` (PK), `department_id` (FK -> `dim_departments`), `job_role_id` (FK -> `dim_job_roles`)
- **Attrition Target:** `attrition` (`Yes`/`No`), `attrition_flag` (`1`/`0`)
- **Workforce & Comp Features:** `age`, `gender`, `marital_status`, `business_travel`, `distance_from_home`, `education_level`, `education_field`, `job_level`, `monthly_income` (`USD`), `percent_salary_hike`, `performance_rating`, `stock_option_level` (`0`–`3`), `overtime` (`Yes`/`No`), `work_life_balance` (`1`–`4`), `job_satisfaction`, `environment_satisfaction`
- **Tenure Features:** `total_working_years`, `training_times_last_year`, `years_at_company`, `tenure_band` (`0-1 Yr (Early)`, `2-4 Yrs (Growth)`, `5-9 Yrs (Core)`, `10+ Yrs (Veteran)`), `years_in_current_role`, `years_since_last_promotion`, `years_with_curr_manager`
- **ML Risk Scoring (Out-of-Fold 5-Fold CV Logistic Regression, ROC-AUC `0.8281`, Brier `0.095` — excludes `Age`, `Gender`, `MaritalStatus`):** `ml_attrition_risk_prob` (`0.0`–`1.0`), `ml_risk_tier` (`High Risk (>=40%)`, `Moderate Risk (20-39%)`, `Low Risk (<20%)`)

## 2. Dimension & Model Tables

- **`dim_departments` (`3` rows):** `department_id` (PK), `department_name` (`Sales`, `Human Resources`, `Research & Development`)
- **`dim_job_roles` (`9` rows):** `job_role_id` (PK), `job_role`, `headcount`, `exits`, `role_attrition_rate_pct`, `avg_monthly_income`
- **`ml_feature_importance.csv` (`15` rows):** Top standardized Logistic Regression predictors ranked by `abs_coef`.
