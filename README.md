# SkillMap – Student Skills & Career Insights Dashboard

An interactive Data Analytics portfolio project built with **Python, Pandas, NumPy, Plotly, and Streamlit** that transforms the original [SkillMap.ipynb](SkillMap.ipynb) exploratory notebook into a multi-page Business Intelligence dashboard.

## Project Highlights

- **Preserved Core Logic:** Keeps all original notebook rules intact—missing-value handling, numeric rating validation, `Tools Known` parsing, `detect_skill_gap()`, and `suggest_career()`.
- **Data Quality Audit:** Performs automated missing-value analysis, duplicate detection, and 1–5 rating range validation on `data/college_survey.csv` without silently dropping records.
- **6 Interactive Dashboard Pages:**
  1. **Overview Dashboard** (`pages/1_Overview.py`) — KPIs, overall skill rating boxplot, career interest donut, skill ranking, data audit, and key insights.
  2. **Skill Analysis** (`pages/2_Skill_Analysis.py`) — Technical vs non-technical comparison, programming & web language comparison, tool adoption rankings, rating histograms, and interactive filters.
  3. **Career Insights** (`pages/3_Career_Insights.py`) — Career distribution, stacked skill comparison across roles, role requirements, and data-backed readiness breakdown.
  4. **Skill Gap Analysis** (`pages/4_Skill_Gap.py`) — Student skill heatmap, missing skills/tools breakdown, threshold comparisons, and actionable learning recommendations.
  5. **Student Insights** (`pages/5_Student_Insights.py`) — Individual student profiler with radar chart vs cohort average, horizontal skill bars, peer scatter plot, and career fit comparison.
  6. **Reports & Exports** (`pages/6_Reports.py`) — Filterable survey explorer, executive findings, and one-click CSV exports (filtered data, statistical summary, career summary).

## Project Structure

```text
skillmap/
├── app.py                     # Streamlit multipage entry point
├── SkillMap.ipynb             # Original Jupyter Notebook (updated to relative data path)
├── requirements.txt           # Pinned Python dependencies
├── README.md
├── .streamlit/
│   └── config.toml            # Light warm-neutral & emerald/teal theme
├── assets/
│   └── style.css              # Custom BI cards, typography, and layout styling
├── data/
│   └── college_survey.csv     # Actual student survey dataset
├── pages/
│   ├── 1_Overview.py
│   ├── 2_Skill_Analysis.py
│   ├── 3_Career_Insights.py
│   ├── 4_Skill_Gap.py
│   ├── 5_Student_Insights.py
│   └── 6_Reports.py
└── utils/
    ├── __init__.py
    ├── data_loader.py         # Relative CSV loading, data audit, and cleaning
    ├── analysis.py            # Preserved SkillMap rules + EDA & readiness logic
    ├── visualizations.py      # Interactive Plotly Express & Graph Objects charts
    └── ui.py                  # Shared KPI cards, headers, and insight components
```

## Setup & Running Locally

```powershell
# 1. Create and activate virtual environment (if not already created)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the Streamlit dashboard
streamlit run app.py
```

## Dataset Schema (`data/college_survey.csv`)

- `Name` — Student name
- `Career Interest` — Target career track (`Data Science`, `Web Dev`)
- `Python Rating`, `SQL Rating`, `Excel Rating`, `Power BI Rating`, `Communication Rating` — Self-reported ratings on a `1–5` scale
- `Tools Known` — Comma-separated tools and technologies reported by each student
