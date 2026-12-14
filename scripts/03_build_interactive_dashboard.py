"""Build standalone mobile-responsive interactive HR Workforce & ML Risk Dashboard."""

import json
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = PROJECT_DIR / "output"
OUT_HTML = PROJECT_DIR / "reports" / "hr_interactive_dashboard.html"
PAGES_HTML = PROJECT_DIR / "docs" / "index.html"


def main() -> None:
    fact = pd.read_csv(OUT_DIR / "fact_employees.csv")
    depts = pd.read_csv(OUT_DIR / "dim_departments.csv")
    roles = pd.read_csv(OUT_DIR / "dim_job_roles.csv")

    df = fact.merge(depts, on="department_id", how="left").merge(roles[["job_role_id", "job_role"]], on="job_role_id", how="left")

    agg = (
        df.groupby(["department_name", "job_role", "overtime", "tenure_band", "ml_risk_tier"], as_index=False)
        .agg(
            headcount=("employee_id", "count"),
            exits=("attrition_flag", "sum"),
            sum_income=("monthly_income", "sum"),
            sum_tenure=("years_at_company", "sum"),
            sum_prob=("ml_attrition_risk_prob", "sum"),
        )
    )
    agg["sum_income"] = agg["sum_income"].round(2)
    agg["sum_prob"] = agg["sum_prob"].round(4)

    # Top active high/moderate flight-risk watchlist (retained staff sorted by risk prob)
    watchlist = (
        df[df["attrition_flag"] == 0]
        .sort_values("ml_attrition_risk_prob", ascending=False)
        .head(60)[["employee_id", "department_name", "job_role", "overtime", "tenure_band", "monthly_income", "stock_option_level", "ml_attrition_risk_prob", "ml_risk_tier"]]
    )

    payload = {
        "rows": agg.to_dict(orient="records"),
        "watchlist": watchlist.to_dict(orient="records"),
        "departments": sorted(df["department_name"].unique().tolist()),
        "overtimes": ["Yes", "No"],
        "tenures": ["0-1 Yr (Early)", "2-4 Yrs (Growth)", "5-9 Yrs (Core)", "10+ Yrs (Veteran)"],
        "risks": ["High Risk (>=40%)", "Moderate Risk (20-39%)", "Low Risk (<20%)"],
    }

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>HR Workforce &amp; ML Attrition Risk Dashboard</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg: #F8FAFC; --card: #FFFFFF; --border: #E2E8F0;
      --text: #0F172A; --muted: #64748B; --violet: #6D28D9;
      --teal: #0F766E; --red: #DC2626; --amber: #D97706;
    }}
    * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
    body {{ margin: 0; padding: 24px; background: var(--bg); color: var(--text); }}
    .wrap {{ max-width: 1280px; margin: 0 auto; }}
    .header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px; margin-bottom: 20px; }}
    .title h1 {{ margin: 0; font-size: 22px; font-weight: 700; }}
    .title p {{ margin: 4px 0 0; color: var(--muted); font-size: 13px; }}
    .filters {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: stretch; }}
    .filter-box {{ background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 8px 12px; min-width: 136px; }}
    .filter-box label {{ display: block; font-size: 11px; color: var(--muted); font-weight: 600; margin-bottom: 4px; text-transform: uppercase; }}
    .filter-box select {{ width: 100%; border: none; outline: none; font-size: 13px; font-weight: 600; color: var(--text); background: transparent; cursor: pointer; }}
    .reset-btn {{ background: var(--violet); color: #fff; border: none; border-radius: 8px; padding: 8px 14px; font-size: 12px; font-weight: 600; cursor: pointer; }}
    .reset-btn:hover {{ opacity: 0.92; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-bottom: 20px; }}
    .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px 20px; }}
    .kpi .label {{ font-size: 12px; color: var(--muted); font-weight: 600; }}
    .kpi .val {{ font-size: 25px; font-weight: 700; margin-top: 6px; color: var(--text); }}
    .kpi .sub {{ font-size: 12px; color: var(--violet); margin-top: 4px; font-weight: 500; }}
    .grid {{ display: grid; grid-template-columns: repeat(12, 1fr); gap: 16px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 18px 20px; min-width: 0; }}
    .span-6 {{ grid-column: span 6; }}
    .span-12 {{ grid-column: span 12; }}
    @media (max-width: 960px) {{ .span-6 {{ grid-column: span 12; }} }}
    @media (max-width: 640px) {{
      body {{ padding: 14px; }}
      .title h1 {{ font-size: 18px; }}
      .filters {{ width: 100%; }}
      .filter-box {{ flex: 1 1 140px; }}
      .kpis {{ grid-template-columns: repeat(2, 1fr); }}
      .kpi .val {{ font-size: 19px; }}
      .chart-wrap {{ height: 230px; }}
    }}
    .card h3 {{ margin: 0 0 12px; font-size: 14px; font-weight: 700; color: var(--text); }}
    .chart-wrap {{ position: relative; height: 270px; }}
    .table-wrap {{ width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }}
    table {{ width: 100%; min-width: 580px; border-collapse: collapse; font-size: 13px; }}
    th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid #F1F5F9; }}
    th {{ color: var(--muted); font-size: 11px; text-transform: uppercase; font-weight: 700; }}
    td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .badge-hi {{ background: #FEE2E2; color: #991B1B; padding: 2px 8px; border-radius: 99px; font-size: 11px; font-weight: 700; }}
    .foot {{ margin-top: 16px; font-size: 12px; color: var(--muted); text-align: center; }}
  </style>
</head>
<body>
<div class="wrap">
  <div class="header">
    <div class="title">
      <h1>HR Workforce, Attrition &amp; ML Flight-Risk Analytics</h1>
      <p>IBM HR Historical Sample (1,470 Employees) · Workplace-Only 5-Fold CV Risk Study (ROC-AUC 0.8281)</p>
    </div>
    <div class="filters">
      <div class="filter-box"><label for="fDept">Department</label><select id="fDept"><option value="ALL">All Departments</option></select></div>
      <div class="filter-box"><label for="fOT">OverTime</label><select id="fOT"><option value="ALL">All Staff</option></select></div>
      <div class="filter-box"><label for="fTen">Tenure Band</label><select id="fTen"><option value="ALL">All Tenures</option></select></div>
      <div class="filter-box"><label for="fRisk">ML Risk Tier</label><select id="fRisk"><option value="ALL">All Tiers</option></select></div>
      <button class="reset-btn" id="btnReset" type="button">Reset Filters</button>
    </div>
  </div>

  <div class="kpis">
    <div class="kpi"><div class="label">Headcount (Filtered)</div><div class="val" id="kHead">0</div><div class="sub" id="kExits">0 exits observed</div></div>
    <div class="kpi"><div class="label">Attrition Rate</div><div class="val" id="kRate">0%</div><div class="sub">Historical exit rate</div></div>
    <div class="kpi"><div class="label">Avg Monthly Income</div><div class="val" id="kInc">$0</div><div class="sub">Gross base monthly pay</div></div>
    <div class="kpi"><div class="label">Avg ML Flight Risk</div><div class="val" id="kProb">0%</div><div class="sub">Stratified CV probability</div></div>
  </div>

  <div class="grid">
    <div class="card span-6">
      <h3>Attrition Rate % by Job Role</h3>
      <div class="chart-wrap"><canvas id="cRole"></canvas></div>
    </div>
    <div class="card span-6">
      <h3>Attrition Rate % by OverTime Status</h3>
      <div class="chart-wrap"><canvas id="cOT"></canvas></div>
    </div>
    <div class="card span-6">
      <h3>Attrition Rate % by Tenure Band</h3>
      <div class="chart-wrap"><canvas id="cTen"></canvas></div>
    </div>
    <div class="card span-6">
      <h3>Headcount by ML Flight-Risk Tier</h3>
      <div class="chart-wrap"><canvas id="cRisk"></canvas></div>
    </div>
    <div class="card span-12">
      <h3>Retained Employee Watchlist (Highest Modelled Risk Profiles in Sample)</h3>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Emp ID</th><th>Department</th><th>Job Role</th><th>OverTime</th><th>Tenure Band</th><th class="num">Monthly Income</th><th class="num">Equity Lvl</th><th class="num">ML Risk %</th></tr></thead>
          <tbody id="tWatch"></tbody>
        </table>
      </div>
    </div>
  </div>
  <div class="foot">Source: Kaggle IBM HR Analytics (pavansubhasht/ibm-hr-analytics-attrition-dataset) · Educational case study (excludes Age, Gender &amp; MaritalStatus; workplace roles may still carry proxy correlation—not a fairness-certified or production HR decision tool).</div>
</div>

<script>
const DATA = {json.dumps(payload)};
const fmtUSD = v => "$" + Math.round(v).toLocaleString("en-US");
const fmtInt = v => Math.round(v).toLocaleString("en-US");

const fDept = document.getElementById("fDept");
const fOT = document.getElementById("fOT");
const fTen = document.getElementById("fTen");
const fRisk = document.getElementById("fRisk");

DATA.departments.forEach(x => fDept.add(new Option(x, x)));
DATA.overtimes.forEach(x => fOT.add(new Option(x, x)));
DATA.tenures.forEach(x => fTen.add(new Option(x, x)));
DATA.risks.forEach(x => fRisk.add(new Option(x, x)));

let charts = {{}};
function makeChart(id, cfg) {{
  if (charts[id]) charts[id].destroy();
  charts[id] = new Chart(document.getElementById(id), cfg);
}}

function render() {{
  const dp = fDept.value, ot = fOT.value, tn = fTen.value, rk = fRisk.value;
  const rows = DATA.rows.filter(r =>
    (dp === "ALL" || r.department_name === dp) &&
    (ot === "ALL" || r.overtime === ot) &&
    (tn === "ALL" || r.tenure_band === tn) &&
    (rk === "ALL" || r.ml_risk_tier === rk)
  );
  const head = rows.reduce((a, r) => a + r.headcount, 0);
  const exits = rows.reduce((a, r) => a + r.exits, 0);
  const inc = rows.reduce((a, r) => a + r.sum_income, 0);
  const prob = rows.reduce((a, r) => a + r.sum_prob, 0);

  document.getElementById("kHead").textContent = fmtInt(head);
  document.getElementById("kExits").textContent = fmtInt(exits) + " exits observed";
  document.getElementById("kRate").textContent = (head ? (exits * 100 / head) : 0).toFixed(1) + "%";
  document.getElementById("kInc").textContent = fmtUSD(head ? inc / head : 0);
  document.getElementById("kProb").textContent = (head ? (prob * 100 / head) : 0).toFixed(1) + "%";

  // Role Attrition
  const rMap = {{}};
  rows.forEach(r => {{
    if (!rMap[r.job_role]) rMap[r.job_role] = {{ n: 0, e: 0 }};
    rMap[r.job_role].n += r.headcount;
    rMap[r.job_role].e += r.exits;
  }});
  const rKeys = Object.keys(rMap).sort((a, b) => (rMap[b].e / rMap[b].n) - (rMap[a].e / rMap[a].n));
  makeChart("cRole", {{
    type: "bar",
    data: {{ labels: rKeys, datasets: [{{ label: "Attrition %", data: rKeys.map(k => +((rMap[k].e * 100) / rMap[k].n).toFixed(1)), backgroundColor: rKeys.map(k => (rMap[k].e * 100 / rMap[k].n) >= 20 ? "#DC2626" : "#6D28D9"), borderRadius: 4 }}] }},
    options: {{ indexAxis: "y", responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ x: {{ beginAtZero: true }} }} }}
  }});

  // OverTime
  const oMap = {{ Yes: {{ n: 0, e: 0 }}, No: {{ n: 0, e: 0 }} }};
  rows.forEach(r => {{ oMap[r.overtime].n += r.headcount; oMap[r.overtime].e += r.exits; }});
  const oKeys = DATA.overtimes.filter(k => oMap[k].n > 0);
  makeChart("cOT", {{
    type: "bar",
    data: {{ labels: oKeys.map(k => "OverTime: " + k), datasets: [{{ label: "Attrition %", data: oKeys.map(k => +((oMap[k].e * 100) / oMap[k].n).toFixed(1)), backgroundColor: oKeys.map(k => k === "Yes" ? "#DC2626" : "#0F766E"), borderRadius: 5 }}] }},
    options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true }} }} }}
  }});

  // Tenure
  const tMap = {{}};
  rows.forEach(r => {{
    if (!tMap[r.tenure_band]) tMap[r.tenure_band] = {{ n: 0, e: 0 }};
    tMap[r.tenure_band].n += r.headcount;
    tMap[r.tenure_band].e += r.exits;
  }});
  const tKeys = DATA.tenures.filter(k => tMap[k] && tMap[k].n > 0);
  makeChart("cTen", {{
    type: "bar",
    data: {{ labels: tKeys, datasets: [{{ label: "Attrition %", data: tKeys.map(k => +((tMap[k].e * 100) / tMap[k].n).toFixed(1)), backgroundColor: "#D97706", borderRadius: 5 }}] }},
    options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true }} }} }}
  }});

  // Risk Tier Doughnut
  const kMap = {{}};
  rows.forEach(r => kMap[r.ml_risk_tier] = (kMap[r.ml_risk_tier] || 0) + r.headcount);
  const kKeys = DATA.risks.filter(k => kMap[k] > 0);
  const legPos = window.innerWidth < 640 ? "bottom" : "right";
  makeChart("cRisk", {{
    type: "doughnut",
    data: {{ labels: kKeys, datasets: [{{ data: kKeys.map(k => kMap[k]), backgroundColor: kKeys.map(k => k.startsWith("High") ? "#DC2626" : (k.startsWith("Mod") ? "#D97706" : "#0F766E")) }}] }},
    options: {{ responsive: true, maintainAspectRatio: false, plugins: {{ legend: {{ position: legPos }} }} }}
  }});

  // Active Watchlist
  const wRows = DATA.watchlist.filter(r =>
    (dp === "ALL" || r.department_name === dp) &&
    (ot === "ALL" || r.overtime === ot) &&
    (tn === "ALL" || r.tenure_band === tn) &&
    (rk === "ALL" || r.ml_risk_tier === rk)
  ).slice(0, 12);
  document.getElementById("tWatch").innerHTML = wRows.length
    ? wRows.map(w =>
        `<tr><td>${{w.employee_id}}</td><td>${{w.department_name}}</td><td>${{w.job_role}}</td><td>${{w.overtime}}</td><td>${{w.tenure_band}}</td><td class="num">${{fmtUSD(w.monthly_income)}}</td><td class="num">${{w.stock_option_level}}</td><td class="num"><span class="badge-hi">${{(w.ml_attrition_risk_prob * 100).toFixed(1)}}%</span></td></tr>`
      ).join("")
    : `<tr><td colspan="8" style="text-align:center;color:#64748B;padding:16px;">No active employees in top watchlist match the selected filters.</td></tr>`;
}}

[fDept, fOT, fTen, fRisk].forEach(el => el.addEventListener("change", render));
document.getElementById("btnReset").addEventListener("click", () => {{
  fDept.value = "ALL"; fOT.value = "ALL"; fTen.value = "ALL"; fRisk.value = "ALL"; render();
}});
window.addEventListener("resize", () => render());
render();
</script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    PAGES_HTML.parent.mkdir(parents=True, exist_ok=True)
    PAGES_HTML.write_text(html, encoding="utf-8")
    print("HR_HTML_OK:", OUT_HTML, "and", PAGES_HTML)


if __name__ == "__main__":
    main()
