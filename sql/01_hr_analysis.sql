-- =============================================================================
-- HR Workforce, Attrition Drivers & Flight-Risk Analytics (SQL Verification)
-- Source: IBM HR Analytics Attrition Dataset (1,470 employees)
-- =============================================================================

-- 1. Executive Workforce & Attrition Snapshot
SELECT
    COUNT(*) AS total_employees,
    SUM(attrition_flag) AS total_exits,
    COUNT(*) - SUM(attrition_flag) AS retained_headcount,
    ROUND(AVG(attrition_flag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2) AS avg_monthly_income_usd,
    ROUND(AVG(years_at_company), 2) AS avg_tenure_years,
    SUM(CASE WHEN attrition_flag = 0 AND ml_risk_tier = 'High Risk (>=40%)' THEN 1 ELSE 0 END) AS retained_high_risk_count
FROM fact_employees;

-- 2. Department Headcount, Attrition Rate & Income
SELECT
    d.department_name,
    COUNT(*) AS headcount,
    SUM(f.attrition_flag) AS exits,
    ROUND(AVG(f.attrition_flag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(f.monthly_income), 2) AS avg_monthly_income_usd,
    ROUND(SUM(CASE WHEN f.overtime = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS overtime_share_pct
FROM fact_employees f
JOIN dim_departments d ON f.department_id = d.department_id
GROUP BY d.department_name
ORDER BY attrition_rate_pct DESC;

-- 3. Job Role Attrition Rate vs Pay Gap (Stayed vs Left)
SELECT
    r.job_role,
    COUNT(*) AS headcount,
    SUM(f.attrition_flag) AS exits,
    ROUND(AVG(f.attrition_flag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(CASE WHEN f.attrition_flag = 0 THEN f.monthly_income END), 2) AS avg_inc_stayed,
    ROUND(AVG(CASE WHEN f.attrition_flag = 1 THEN f.monthly_income END), 2) AS avg_inc_left
FROM fact_employees f
JOIN dim_job_roles r ON f.job_role_id = r.job_role_id
GROUP BY r.job_role
ORDER BY attrition_rate_pct DESC;

-- 4. OverTime x Department Interaction Matrix
SELECT
    d.department_name,
    f.overtime,
    COUNT(*) AS headcount,
    SUM(f.attrition_flag) AS exits,
    ROUND(AVG(f.attrition_flag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(f.monthly_income), 2) AS avg_monthly_income_usd
FROM fact_employees f
JOIN dim_departments d ON f.department_id = d.department_id
GROUP BY d.department_name, f.overtime
ORDER BY d.department_name, f.overtime DESC;

-- 5. Tenure Band Attrition & Early-Tenure Vulnerability
SELECT
    tenure_band,
    COUNT(*) AS headcount,
    SUM(attrition_flag) AS exits,
    ROUND(AVG(attrition_flag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2) AS avg_monthly_income_usd
FROM fact_employees
GROUP BY tenure_band
ORDER BY
    CASE tenure_band
        WHEN '0-1 Yr (Early)' THEN 1
        WHEN '2-4 Yrs (Growth)' THEN 2
        WHEN '5-9 Yrs (Core)' THEN 3
        ELSE 4
    END;

-- 6. Equity / Stock Option Level Retention Effect
SELECT
    stock_option_level,
    COUNT(*) AS headcount,
    SUM(attrition_flag) AS exits,
    ROUND(AVG(attrition_flag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(monthly_income), 2) AS avg_monthly_income_usd
FROM fact_employees
GROUP BY stock_option_level
ORDER BY stock_option_level;

-- 7. Tier-Level Predicted vs. Observed Rate Check
SELECT
    ml_risk_tier,
    COUNT(*) AS total_employees,
    SUM(attrition_flag) AS actual_exits,
    SUM(CASE WHEN attrition_flag = 0 THEN 1 ELSE 0 END) AS retained_employees_in_sample,
    ROUND(AVG(attrition_flag) * 100.0, 2) AS observed_attrition_pct,
    ROUND(AVG(ml_attrition_risk_prob) * 100.0, 2) AS avg_model_risk_pct
FROM fact_employees
GROUP BY ml_risk_tier
ORDER BY avg_model_risk_pct DESC;

-- 8. Business Travel & Work-Life Balance Impact
SELECT
    business_travel,
    COUNT(*) AS headcount,
    SUM(attrition_flag) AS exits,
    ROUND(AVG(attrition_flag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(work_life_balance), 2) AS avg_wlb_score
FROM fact_employees
GROUP BY business_travel
ORDER BY attrition_rate_pct DESC;
