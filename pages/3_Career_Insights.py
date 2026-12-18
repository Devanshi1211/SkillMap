"""Page 3: Career Insights."""

import pandas as pd
import streamlit as st

from utils.analysis import (
    REQUIRED_SKILLS,
    SKILL_SHORT_LABELS,
    WEB_DEV_CORE_TOOLS,
    compute_career_summary,
)
from utils.ui import (
    get_survey_bundle,
    init_page,
    render_chart_insight,
    render_insight_card,
    render_kpi_card,
    render_section_title,
)
from utils.visualizations import (
    plot_career_readiness_stacked,
    plot_career_skill_comparison,
    plot_donut_chart,
)

init_page(
    page_title="Career Insights",
    eyebrow="SkillMap Analytics • Role Alignment & Readiness",
    subtitle=(
        "Analyze career interest distribution, compare skill profiles across target paths, "
        "and evaluate student readiness based strictly on observed survey columns."
    ),
)

_, _, df, _ = get_survey_bundle()
career_summary = compute_career_summary(df)

# Career KPI Row
k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Career Tracks in Data", df["Career Interest"].nunique(), "Distinct student interests")
with k2:
    ds_count = int((df["Career Interest"] == "Data Science").sum())
    render_kpi_card("Data Science Interest", ds_count, f"{ds_count/len(df)*100:.0f}% of students")
with k3:
    wd_count = int((df["Career Interest"] == "Web Dev").sum())
    render_kpi_card("Web Dev Interest", wd_count, f"{wd_count/len(df)*100:.0f}% of students")
with k4:
    avg_ready = float(df["Readiness Score (%)"].mean())
    render_kpi_card("Mean Cohort Readiness", f"{avg_ready:.1f}%", "Across role criteria")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# Row 1: Career Distribution Donut & Readiness Stacked Bar
col1, col2 = st.columns(2)
with col1:
    counts = df["Career Interest"].value_counts()
    st.plotly_chart(
        plot_donut_chart(
            names=counts.index.tolist(),
            values=counts.values.tolist(),
            title="Career Interest Distribution",
            height=360,
        ),
        width="stretch",
    )
    render_chart_insight(
        "<b>What this shows:</b> Proportion of students pursuing each career goal. "
        "Data Science is the most popular track (3 students), followed by Web Dev (2 students)."
    )

with col2:
    st.plotly_chart(plot_career_readiness_stacked(df), width="stretch")
    render_chart_insight(
        "<b>What this shows:</b> Readiness breakdown per target role. For Data Science, readiness checks "
        "Python, SQL, and Power BI >= 3/5; for Web Dev, it checks core web tools (HTML, CSS, JavaScript) in "
        "<code>Tools Known</code> because numeric HTML/CSS ratings are not part of the survey."
    )

# Row 2: Career-wise Skill Comparison Stacked Bar
st.plotly_chart(plot_career_skill_comparison(career_summary), width="stretch")
render_chart_insight(
    "<b>What this shows:</b> Cumulative average skill ratings across Career Interests. "
    "Data Science students average higher in SQL (3.00 vs 2.00), Excel (4.00 vs 2.50), and Power BI (2.33 vs 1.00), "
    "whereas Web Dev students average higher in Communication (5.00 vs 3.33)."
)

# Career Requirements & Data-Supported Readiness Details
render_section_title("Career-Wise Skill Requirements & Readiness Criteria")
req_cols = st.columns(3)

with req_cols[0]:
    ds_reqs = ", ".join(f"{SKILL_SHORT_LABELS[k]} >= {v}/5" for k, v in REQUIRED_SKILLS["Data Science"].items())
    render_insight_card(
        "Data Science (Survey + Notebook Rule)",
        f"<b>Required thresholds:</b> {ds_reqs}.<br>"
        f"<b>Cohort check:</b> Charlie meets 3/3 (Ready), Alice meets 1/3 (SQL=3), and Ethan meets 0/3.",
    )

with req_cols[1]:
    ba_reqs = ", ".join(f"{SKILL_SHORT_LABELS[k]} >= {v}/5" for k, v in REQUIRED_SKILLS["Business Analyst"].items())
    render_insight_card(
        "Business Analyst (Notebook Benchmark)",
        f"<b>Defined thresholds:</b> {ba_reqs}.<br>"
        f"<b>Survey note:</b> 0 students selected Business Analyst in the current CSV, though the rule is preserved for future survey entries.",
    )

with req_cols[2]:
    wd_tools = ", ".join(WEB_DEV_CORE_TOOLS)
    render_insight_card(
        "Web Dev (Tools Known Evaluation)",
        f"<b>Evaluated tools:</b> {wd_tools}.<br>"
        f"<b>Cohort check:</b> Diana lists all 3 core tools (100% tool coverage); Bob lists JavaScript & CSS (66.7%, missing HTML).",
    )

render_section_title("Career Summary Metrics Table")
st.dataframe(career_summary, width="stretch", hide_index=True)

render_section_title("Student Readiness Roster")
st.dataframe(
    df[
        [
            "Name",
            "Career Interest",
            "Readiness Score (%)",
            "Readiness Status",
            "Readiness Basis",
            "Skill Gap",
            "Tools Known",
        ]
    ],
    width="stretch",
    hide_index=True,
)
