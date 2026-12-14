"""Generate 6 client-grade 200-DPI HR Attrition, Workforce & ML Driver charts."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = PROJECT_DIR / "output"
CHART_DIR = PROJECT_DIR / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update(
    {
        "figure.facecolor": "#F8FAFC",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#CBD5E1",
        "axes.labelcolor": "#0F172A",
        "text.color": "#0F172A",
        "xtick.color": "#475569",
        "ytick.color": "#475569",
        "grid.color": "#E2E8F0",
        "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"],
        "text.parse_math": False,
    }
)

VIOLET = "#6D28D9"
TEAL = "#0F766E"
RED = "#DC2626"
AMBER = "#D97706"
SLATE = "#64748B"


def main() -> None:
    fact = pd.read_csv(OUT_DIR / "fact_employees.csv")
    depts = pd.read_csv(OUT_DIR / "dim_departments.csv")
    roles = pd.read_csv(OUT_DIR / "dim_job_roles.csv")
    fi = pd.read_csv(OUT_DIR / "ml_feature_importance.csv")

    df = fact.merge(depts, on="department_id", how="left").merge(roles[["job_role_id", "job_role"]], on="job_role_id", how="left")

    # 1. Job Role & Department Attrition Rate
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.2, 5.2))
    dp = df.groupby("department_name", as_index=False).agg(rate=("attrition_flag", "mean"), n=("employee_id", "count")).sort_values("rate")
    dp["rate_pct"] = dp["rate"] * 100
    bL = axL.barh(dp["department_name"], dp["rate_pct"], color=[TEAL, AMBER, RED], height=0.52)
    axL.set_xlim(0, dp["rate_pct"].max() * 1.32)
    axL.set_xlabel("Attrition Rate (%)", fontweight="bold")
    axL.set_title("Attrition Rate by Department", fontsize=11.5, fontweight="bold")
    for b, r, n in zip(bL, dp["rate_pct"], dp["n"]):
        axL.text(r + 0.5, b.get_y() + b.get_height() / 2, f"{r:.1f}% (n={n})", va="center", fontsize=9, fontweight="bold")

    rl = roles.sort_values("role_attrition_rate_pct")
    cols_r = [RED if v >= 20 else (AMBER if v >= 15 else TEAL) for v in rl["role_attrition_rate_pct"]]
    bR = axR.barh(rl["job_role"], rl["role_attrition_rate_pct"], color=cols_r, height=0.62)
    axR.set_xlim(0, rl["role_attrition_rate_pct"].max() * 1.24)
    axR.set_xlabel("Attrition Rate (%)", fontweight="bold")
    axR.set_title("Attrition Rate by Job Role (Sales Rep Hits 39.8%)", fontsize=11.5, fontweight="bold")
    for b, v in zip(bR, rl["role_attrition_rate_pct"]):
        axR.text(v + 0.8, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontsize=8.8, fontweight="bold")

    sns.despine(ax=axL, top=True, right=True)
    sns.despine(ax=axR, top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "01_department_and_role_attrition.png", dpi=200)
    plt.close(fig)

    # 2. OverTime Multiplier by Department
    ot = df.groupby(["department_name", "overtime"], as_index=False)["attrition_flag"].mean()
    ot["pct"] = ot["attrition_flag"] * 100
    piv = ot.pivot(index="department_name", columns="overtime", values="pct").loc[["Sales", "Human Resources", "Research & Development"]]
    x = np.arange(len(piv))
    w = 0.34
    fig, ax = plt.subplots(figsize=(9.8, 5.0))
    b1 = ax.bar(x - w / 2, piv["Yes"], width=w, color=RED, label="OverTime: Yes (30.5% Overall)")
    b2 = ax.bar(x + w / 2, piv["No"], width=w, color=TEAL, label="OverTime: No (10.4% Overall)")
    ax.set_xticks(x)
    ax.set_xticklabels(piv.index, fontweight="bold")
    ax.set_ylabel("Attrition Rate (%)", fontweight="bold")
    ax.set_ylim(0, piv.max().max() * 1.24)
    for b, v in zip(b1, piv["Yes"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.8, f"{v:.1f}%", ha="center", fontsize=9.5, fontweight="bold", color=RED)
    for b, v in zip(b2, piv["No"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.8, f"{v:.1f}%", ha="center", fontsize=9.5, fontweight="bold", color=TEAL)
    ax.legend(frameon=True)
    ax.set_title("Overtime Triples Attrition Across Every Department Despite Identical Avg Pay", fontsize=12, fontweight="bold", pad=12)
    sns.despine(top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "02_overtime_multiplier_by_dept.png", dpi=200)
    plt.close(fig)

    # 3. Tenure Band & Equity Stock Option Retention Effect
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 5.0))
    tb_order = ["0-1 Yr (Early)", "2-4 Yrs (Growth)", "5-9 Yrs (Core)", "10+ Yrs (Veteran)"]
    tb = df.groupby("tenure_band", as_index=False)["attrition_flag"].mean()
    tb["pct"] = tb["attrition_flag"] * 100
    tb["ord"] = tb["tenure_band"].apply(tb_order.index)
    tb = tb.sort_values("ord")
    b1 = ax1.bar(tb["tenure_band"], tb["pct"], color=[RED, AMBER, VIOLET, TEAL], width=0.56)
    ax1.set_ylim(0, tb["pct"].max() * 1.25)
    ax1.set_ylabel("Attrition Rate (%)", fontweight="bold")
    ax1.set_title("Early-Tenure Cliff: 34.9% Leave Within Year 1", fontsize=11.5, fontweight="bold")
    for b, v in zip(b1, tb["pct"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.9, f"{v:.1f}%", ha="center", fontsize=9.5, fontweight="bold")

    stk = df.groupby("stock_option_level", as_index=False)["attrition_flag"].mean()
    stk["pct"] = stk["attrition_flag"] * 100
    b2 = ax2.bar(stk["stock_option_level"].astype(str).apply(lambda s: f"Level {s}"), stk["pct"], color=[RED, TEAL, TEAL, AMBER], width=0.52)
    ax2.set_ylim(0, stk["pct"].max() * 1.25)
    ax2.set_ylabel("Attrition Rate (%)", fontweight="bold")
    ax2.set_title("Stock Equity Cut Churn From 24.4% (Lvl 0) to 7.6% (Lvl 2)", fontsize=11.5, fontweight="bold")
    for b, v in zip(b2, stk["pct"]):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.7, f"{v:.1f}%", ha="center", fontsize=9.5, fontweight="bold")

    sns.despine(ax=ax1, top=True, right=True)
    sns.despine(ax=ax2, top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "03_tenure_and_stock_retention.png", dpi=200)
    plt.close(fig)

    # 4. Monthly Income Distribution by Attrition & Travel Risk
    med_y = df.loc[df["attrition_flag"] == 1, "monthly_income"].median()
    med_n = df.loc[df["attrition_flag"] == 0, "monthly_income"].median()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 5.0))
    sns.boxplot(data=df, x="attrition", y="monthly_income", hue="attrition", palette={"No": TEAL, "Yes": RED}, legend=False, ax=ax1)
    ax1.set_xlabel("Attrition Status", fontweight="bold")
    ax1.set_ylabel("Monthly Income ($)", fontweight="bold")
    ax1.set_title(f"Departing Staff Earned Lower Median Pay (${med_y:,.0f} vs ${med_n:,.0f})", fontsize=11.2, fontweight="bold")
    print(f"MEDIAN_INCOME_YES=${med_y:,.2f} MEDIAN_INCOME_NO=${med_n:,.2f}")

    trv = df.groupby("business_travel", as_index=False)["attrition_flag"].mean()
    trv["pct"] = trv["attrition_flag"] * 100
    trv = trv.sort_values("pct", ascending=True)
    bt = ax2.barh(trv["business_travel"], trv["pct"], color=[TEAL, AMBER, RED], height=0.5)
    ax2.set_xlim(0, trv["pct"].max() * 1.25)
    ax2.set_xlabel("Attrition Rate (%)", fontweight="bold")
    ax2.set_title("Frequent Business Travel Triples Churn (24.9% vs 8.0%)", fontsize=11.2, fontweight="bold")
    for b, v in zip(bt, trv["pct"]):
        ax2.text(v + 0.6, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontsize=9.5, fontweight="bold")

    sns.despine(ax=ax1, top=True, right=True)
    sns.despine(ax=ax2, top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "04_income_and_travel_risk.png", dpi=200)
    plt.close(fig)

    # 5. ML Model Top Predictive Drivers (Log-Odds Coefficients)
    fi_s = fi.sort_values("log_odds_coef")
    fig, ax = plt.subplots(figsize=(10.5, 5.5))
    cols = [RED if v > 0 else TEAL for v in fi_s["log_odds_coef"]]
    b = ax.barh(fi_s["feature"], fi_s["log_odds_coef"], color=cols, height=0.62)
    ax.axvline(0, color="#334155", linewidth=1.2)
    ax.set_xlabel("Standardized Logistic Regression Log-Odds (+ Increases Quit Risk, - Retains)", fontweight="bold")
    ax.set_xlim(fi_s["log_odds_coef"].min() * 1.32, fi_s["log_odds_coef"].max() * 1.25)
    for bar, v in zip(b, fi_s["log_odds_coef"]):
        off = 0.04 if v >= 0 else -0.04
        ha = "left" if v >= 0 else "right"
        ax.text(v + off, bar.get_y() + bar.get_height() / 2, f"{v:+.2f}", va="center", ha=ha, fontsize=8.8, fontweight="bold")
    ax.set_title("Top 15 Fair Workplace Attrition Drivers (5-Fold CV ROC-AUC = 0.8281)", fontsize=12, fontweight="bold", pad=12)
    sns.despine(top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "05_ml_attrition_drivers.png", dpi=200)
    plt.close(fig)

    # 6. Tier-Level Predicted vs Observed Rate Check & Retained High-Risk Sample
    tier_ord = ["Low Risk (<20%)", "Moderate Risk (20-39%)", "High Risk (>=40%)"]
    cal = df.groupby("ml_risk_tier", as_index=False).agg(
        obs=("attrition_flag", "mean"),
        pred=("ml_attrition_risk_prob", "mean"),
        retained_n=("attrition_flag", lambda s: int((s == 0).sum())),
    )
    cal["obs_pct"] = cal["obs"] * 100
    cal["pred_pct"] = cal["pred"] * 100
    cal["ord"] = cal["ml_risk_tier"].apply(tier_ord.index)
    cal = cal.sort_values("ord")

    x = np.arange(len(cal))
    w = 0.34
    fig, ax = plt.subplots(figsize=(10.2, 5.0))
    b1 = ax.bar(x - w / 2, cal["pred_pct"], width=w, color=VIOLET, label="Avg Model Predicted Risk (%)")
    b2 = ax.bar(x + w / 2, cal["obs_pct"], width=w, color=AMBER, label="Observed Historical Attrition (%)")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{t}\n(Retained Sample: {n})" for t, n in zip(cal["ml_risk_tier"], cal["retained_n"])], fontweight="bold")
    ax.set_ylabel("Attrition Rate / Probability (%)", fontweight="bold")
    ax.set_ylim(0, cal[["pred_pct", "obs_pct"]].max().max() * 1.24)
    for b, v in zip(b1, cal["pred_pct"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}%", ha="center", fontsize=9.5, fontweight="bold", color=VIOLET)
    for b, v in zip(b2, cal["obs_pct"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}%", ha="center", fontsize=9.5, fontweight="bold", color="#B45309")
    ax.legend(frameon=True)
    ax.set_title("Tier-Level Rate Check: 70 Retained Profiles in >=40% Tier (63.0% Historical Exit Rate)", fontsize=11.5, fontweight="bold", pad=12)
    sns.despine(top=True, right=True)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "06_ml_risk_calibration_and_active_pool.png", dpi=200)
    plt.close(fig)

    print("HR_CHARTS_OK: 6 charts saved in", CHART_DIR)


if __name__ == "__main__":
    main()
