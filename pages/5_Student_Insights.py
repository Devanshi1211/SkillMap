"""Page 5: Student Insights."""

import streamlit as st

from utils.analysis import compute_career_fit_for_student
from utils.ui import (
    get_survey_bundle,
    init_page,
    render_chart_insight,
    render_insight_card,
    render_kpi_card,
    render_section_title,
)
from utils.visualizations import (
    plot_student_radar,
    plot_student_skill_bars,
    plot_tech_vs_comm_scatter,
)

init_page(
    page_title="Student Insights",
    eyebrow="SkillMap Analytics • Individual Student Profiler",
    subtitle=(
        "Inspect an individual student's skill profile, benchmark against cohort averages, "
        "and explore data-backed career suggestions."
    ),
)

_, _, df, _ = get_survey_bundle()

# Student Selector (preserves Cell 8 individual lookup functionality)
student_names = df["Name"].tolist()
with st.sidebar:
    st.markdown("#### Select Student")
    selected_name = st.selectbox("Student Name", options=student_names, index=0)

student_row = df[df["Name"] == selected_name].iloc[0]
fit_df = compute_career_fit_for_student(student_row)

# Individual KPI Cards
k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Career Interest", student_row["Career Interest"], f"Readiness: {student_row['Readiness Status']}")
with k2:
    render_kpi_card("Overall Avg Rating", f"{student_row['Overall Avg Rating']:.2f} / 5", f"Tech Avg: {student_row['Tech Avg Rating']:.2f}/5")
with k3:
    render_kpi_card("Tools Known", f"{student_row['Tool Count']} tools", student_row["Tools Known"])
with k4:
    render_kpi_card("Skill Gap Flag", student_row["Skill Gap"], f"Track Match: {student_row['Readiness Score (%)']}%")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# Radar Chart & Horizontal Bar Chart
col_radar, col_bars = st.columns(2)
with col_radar:
    st.plotly_chart(plot_student_radar(student_row, df), width="stretch")
    render_chart_insight(
        f"<b>What this shows:</b> Compares <b>{selected_name}</b>'s 5 skill ratings (teal) directly against "
        f"the cohort mean (dotted gray), revealing relative strengths and areas below peer average."
    )

with col_bars:
    st.plotly_chart(plot_student_skill_bars(student_row), width="stretch")
    render_chart_insight(
        f"<b>What this shows:</b> Individual proficiency ratings for <b>{selected_name}</b> compared against "
        f"the 3/5 target threshold (dashed vertical line)."
    )

# Cohort Comparison Scatter Plot
st.plotly_chart(plot_tech_vs_comm_scatter(df), width="stretch")
render_chart_insight(
    "<b>What this shows:</b> Relationship between Average Technical Rating (x-axis) and Communication Rating (y-axis), "
    "with bubble size proportional to number of <code>Tools Known</code>. Students in the upper-right combine "
    "strong technical foundations with strong communication."
)

# Career Fit & Suggestion Section
col_fit, col_advice = st.columns([1.25, 1.0])

with col_fit:
    render_section_title(f"Career Track Fit Comparison for {selected_name}")
    st.dataframe(fit_df, width="stretch", hide_index=True)

with col_advice:
    render_section_title("Personalized Career Guidance")
    best_track = fit_df.iloc[0]
    render_insight_card(
        f"Original Notebook Suggestion ({selected_name})",
        f"{student_row['Suggestion']}",
    )
    render_insight_card(
        f"Highest Data-Supported Fit: {best_track['Career Path']} ({best_track['Match (%)']}%)",
        f"<b>Basis:</b> {best_track['Evaluation Basis']}.<br>"
        f"<b>Gaps to close:</b> {best_track['Gaps for Track']}.<br>"
        f"<b>Next step:</b> {student_row['Actionable Recommendation']}",
    )
