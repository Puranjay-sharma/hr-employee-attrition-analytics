# Executive HR Workforce, Attrition Drivers & Flight-Risk Report

**Prepared for:** Chief People Officer, Department Heads & HR Business Partners  
**Source Dataset:** [Kaggle — IBM HR Analytics Employee Attrition (`pavansubhasht/ibm-hr-analytics-attrition-dataset`)](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)  
**Records Audited:** `1,470` employee records (`0` nulls, `0` duplicates; `3` constant zero-variance columns removed: `EmployeeCount`, `Over18`, `StandardHours`)  
**Scope Note:** Educational People Analytics & explanatory modeling case study on a historical workforce cross-sectional snapshot (`237` exits, `16.12%` attrition) using leak-free 5-fold stratified CV Logistic Regression (`0.8281` ROC-AUC, `0.095` Brier score) trained strictly on workplace, role, compensation, overtime, travel, and tenure features (`Age`, `Gender`, and `MaritalStatus` excluded). Removing direct demographic columns reduces explicit bias but does not prove zero proxy bias (since `Department`, `JobRole`, or pay bands can still correlate indirectly). This is an exploratory portfolio demonstration—not a fairness-certified or live production HR decision system, and does not contain recruiting expense invoices or hire/exit timestamps.

---

## Executive Summary

1. **Overall Attrition Sits at 16.12% (237 of 1,470 Staff) — With Heavy Role Concentration:** **Sales** leads departmental turnover at **20.63%** (`92 / 446`), followed by **Human Resources (19.05%)** and **R&D (13.84%)**. At the role level, **Sales Representatives quit at 39.76% (`33 / 83`)**, followed by **Laboratory Technicians (23.94%)** and **HR Generalists (23.08%)**—versus **Research Directors (2.50%)** and **Managers (4.90%)**.
2. **Overtime Nearly Triples Attrition Across Every Department (`30.53% vs. 10.44%`):** Employees working overtime leave at **30.53% (`127 / 416`)** vs. **10.44% (`110 / 1,054`)** for non-overtime staff despite virtually identical average pay (**\$6,549 vs. \$6,485/mo**). In Sales with overtime, attrition spikes to **37.50%** (`27.31%` in R&D, `29.41%` in HR).
3. **First-Year Onboarding Cliff (`34.88%`) & Zero-Equity Vulnerability (`24.41%`):** **0–1 Yr tenure employees** exit at **34.88% (`75 / 215`)**—over 3× higher than `10+ Yr` veterans (**10.38%**). Meanwhile, staff with **StockOptionLevel = 0 (`631` employees)** quit at **24.41%**, dropping to **9.40% (Level 1)** and **7.59% (Level 2)**.
4. **Departing Employees Earned \$2,002 Lower Median Pay & Travelled More:** Departing staff earned a median **\$3,202/mo** vs. **\$5,204/mo** among retained staff, and frequent travelers left at **24.91%** (`69 / 277`) vs. **8.00%** (`12 / 150`) for non-travelers.
5. **Fair Workplace Risk Model Highlights 70 Retained Profiles (`0.8281` CV ROC-AUC, Brier `0.095`):** Excluding demographic fields (`Age`, `Gender`, `MaritalStatus`), employees scored `>= 40%` had **62.96% observed attrition (`119 / 189`)** vs. **6.54% (`70 / 1,070`)** in Low Risk (`<20%`), with **70 retained profiles in the historical sample** sitting in the `>=40%` tier (plus **163** in Moderate Risk `20%–39%`). *(Reported across 3 broad risk tiers rather than full calibration-curve binning.)*

---

## 1. Department & OverTime Multiplier Breakdown

| Department | OverTime | Headcount | Exits | Attrition % | Avg Monthly Income |
| :--- | :--- | ---: | ---: | ---: | ---: |
| **Sales** | Yes | 128 | 48 | **37.50%** | \$6,992.85 |
| **Sales** | No | 318 | 44 | 13.84% | \$6,945.62 |
| **Human Resources** | Yes | 17 | 5 | **29.41%** | \$7,281.24 |
| **Human Resources** | No | 46 | 7 | 15.22% | \$6,422.89 |
| **Research & Development** | Yes | 271 | 74 | **27.31%** | \$6,292.73 |
| **Research & Development** | No | 690 | 59 | 8.55% | \$6,276.74 |

---

## 2. Scenario-Based Retention Opportunities *(Illustrative, Not Guarantees)*

> *Note: Scenarios estimate retention outcomes assuming targeted HR interventions reduce exit risk within flagged cohorts—actual retention depends on manager execution and labor market conditions.*

1. **Cap Chronic Overtime & Audit Travel Load Across Flagged High-Risk Cohorts (`70` Retained Sample Profiles):** Cutting `Sales + OverTime` (`37.50%`) and `R&D + OverTime` (`27.31%`) churn halfway toward non-overtime baselines illustrates **~25–35 avoided departures per cohort cycle** while preserving institutional R&D/sales pipeline continuity.
2. **Introduce Milestone Check-Ins & Level-1 Equity for `0–1 Yr` & Early Sales/Tech Roles:** Extending `StockOptionLevel >= 1` or 6/12-month structured promotion checkpoints to `Sales Representatives` (`39.76%` attrition) and `Lab Technicians` (`23.94%`) targets the highest-turnover early-career pools (`$2,365–$2,919` avg departing pay).
3. **Unblock Promotion Stagnation (`YearsSinceLastPromotion` Top Driver):** Pair annual comp reviews with clear skill-band progression for mid-tenure specialists scoring `>= 20%` flight risk without sensitive demographic profiling.

## 3. How People Teams Should Act Monthly
- **Monthly Manager 1:1 Trigger:** Track departmental burnout levers (`OverTime = Yes`, `Travel_Frequently`, `YearsSinceLastPromotion >= 5`) at the cohort level rather than using predictive scores as automated personnel actions.
- **90-Day / 180-Day Onboarding Pulse:** Track `0–1 Yr (Early)` attrition (`34.88%`) monthly by manager and role so Sales Rep & Lab Tech onboarding gaps are caught before Month 12.
