"""Page 1: Overview Dashboard."""

import streamlit as st

from utils.analysis import (
    compute_skill_summary,
    compute_tool_counts,
    get_overview_kpis,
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
    plot_donut_chart,
    plot_skill_distribution_box,
    plot_skill_ranking_bar,
)

init_page(
    page_title="Overview Dashboard",
    eyebrow="SkillMap Analytics • Executive Summary",
    subtitle=(
        "High-level view of student technical and communication skills, career interests, "
        "tool adoption, and readiness across the college survey dataset."
    ),
)

raw_df, clean_df, df, audit = get_survey_bundle()
kpis = get_overview_kpis(df)
skill_summary = compute_skill_summary(df)
tool_counts = compute_tool_counts(df)

# Top KPI Row
c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card(
        "Total Students",
        kpis["total_students"],
        f"{audit['exact_duplicate_rows']} duplicate rows • 100% retained",
    )
with c2:
    render_kpi_card(
        "Skills & Tools Tracked",
        f"{kpis['total_rated_skills']} + {kpis['total_unique_tools']}",
        f"{kpis['total_rated_skills']} rated skills • {kpis['total_unique_tools']} unique tools",
    )
with c3:
    render_kpi_card(
        "Top Rated Skill",
        kpis["top_rated_skill"],
        f"Avg {kpis['top_rated_avg']:.2f} / 5.0 across cohort",
    )
with c4:
    render_kpi_card(
        "Top Career Interest",
        kpis["top_career"],
        f"{kpis['top_career_count']} of {kpis['total_students']} students ({kpis['top_career_count']/kpis['total_students']*100:.0f}%)",
    )

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# Overall Skill Distribution & Career Mix
left_col, right_col = st.columns([1.45, 1.0])

with left_col:
    fig_box = plot_skill_distribution_box(df)
    st.plotly_chart(fig_box, width="stretch")
    render_chart_insight(
        f"<b>What this shows:</b> Distribution of self-reported ratings (1–5) across all 5 evaluated skills. "
        f"<b>{kpis['top_rated_skill']}</b> leads with an average of <b>{kpis['top_rated_avg']:.2f}/5</b>, "
        f"while Power BI shows the lowest median and spread (max 3/5), highlighting a cohort-wide BI opportunity."
    )

with right_col:
    career_counts = df["Career Interest"].value_counts()
    fig_career = plot_donut_chart(
        names=career_counts.index.tolist(),
        values=career_counts.values.tolist(),
        title="Student Career Interest Split",
        height=400,
    )
    st.plotly_chart(fig_career, width="stretch")
    render_chart_insight(
        f"<b>What this shows:</b> Share of target career tracks in the survey. "
        f"<b>{kpis['top_career']}</b> accounts for {kpis['top_career_count']}/{kpis['total_students']} students, "
        f"followed by Web Dev ({kpis['total_students'] - kpis['top_career_count']}/{kpis['total_students']})."
    )

# Ranking Bar + Key Insights
col_rank, col_insights = st.columns([1.3, 1.0])

with col_rank:
    fig_rank = plot_skill_ranking_bar(skill_summary)
    st.plotly_chart(fig_rank, width="stretch")
    render_chart_insight(
        "<b>What this shows:</b> Average proficiency (1–5) comparing technical skills (teal) against "
        "non-technical communication skills (amber). Non-technical communication averages 4.00/5, "
        "exceeding every individual technical skill."
    )

with col_insights:
    render_section_title("Key Project Insights")
    render_insight_card(
        "1. Strong Soft Skills, Uneven Technical Depth",
        f"Communication has the highest cohort average (4.00/5) with 100% of students scoring >= 3. "
        f"Among technical skills, Excel leads (3.40/5), while Power BI trails at 1.80/5.",
    )
    render_insight_card(
        "2. High Tool Diversity Across Small Cohort",
        f"Students collectively report {kpis['total_unique_tools']} distinct tools ({kpis['top_tools_label']} "
        f"tied at {kpis['top_tool_count']} students each), spanning programming, BI, and web stacks.",
    )
    render_insight_card(
        "3. Targeted Career Skill Gaps Exist",
        f"{kpis['skill_gap_yes_count']} out of {kpis['total_students']} students flag a formal Skill Gap = YES "
        f"under the Data Science threshold rules (Alice and Ethan), while 1 Web Dev student (Bob) is missing HTML.",
    )

# Data Quality & Validation Section
render_section_title("Data Quality & Cleaning Audit (college_survey.csv)")
q1, q2, q3, q4 = st.columns(4)
with q1:
    st.metric("Raw Rows Loaded", audit["row_count"])
with q2:
    st.metric("Missing Cells Found", audit["total_missing_cells"])
with q3:
    st.metric("Duplicate Rows", audit["exact_duplicate_rows"])
with q4:
    out_of_range = sum(audit["out_of_range_ratings"].values())
    st.metric("Out-of-Range Ratings", out_of_range)

with st.expander("View Cleaned Survey Dataset & Statistical Summary"):
    st.dataframe(
        df[
            [
                "Name",
                "Career Interest",
                "Python Rating",
                "SQL Rating",
                "Excel Rating",
                "Power BI Rating",
                "Communication Rating",
                "Tools Known",
                "Skill Gap",
            ]
        ],
        width="stretch",
        hide_index=True,
    )
    st.dataframe(skill_summary.drop(columns=["Skill Column"]), width="stretch", hide_index=True)
