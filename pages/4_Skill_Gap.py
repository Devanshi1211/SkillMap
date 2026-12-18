"""Page 4: Skill Gap Analysis."""

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.analysis import REQUIRED_SKILLS, SKILL_SHORT_LABELS, WEB_DEV_CORE_TOOLS
from utils.ui import (
    get_survey_bundle,
    init_page,
    render_chart_insight,
    render_insight_card,
    render_kpi_card,
    render_section_title,
)
from utils.visualizations import COLOR_AMBER, COLOR_PRIMARY, _apply_bi_layout, plot_student_skill_heatmap

init_page(
    page_title="Skill Gap Analysis",
    eyebrow="SkillMap Analytics • Gap Detection & Learning Plan",
    subtitle=(
        "Identify missing skills against career thresholds, compare student profiles via heatmaps, "
        "and review actionable learning recommendations."
    ),
)

_, _, df, _ = get_survey_bundle()

# Filters
with st.sidebar:
    st.markdown("#### Skill Gap Filters")
    careers = sorted(df["Career Interest"].unique().tolist())
    selected_careers = st.multiselect("Career Interest", options=careers, default=careers)
    gap_options = ["YES", "NO"]
    selected_gaps = st.multiselect("Notebook Skill Gap Flag", options=gap_options, default=gap_options)

filtered_df = df[
    (df["Career Interest"].isin(selected_careers)) & (df["Skill Gap"].isin(selected_gaps))
].copy()

if filtered_df.empty:
    st.warning("No records match the current Skill Gap filters. Adjust the sidebar filters.")
    st.stop()

# KPI Row
yes_count = int((filtered_df["Skill Gap"] == "YES").sum())
any_missing = int((filtered_df["Missing Count"] > 0).sum())
avg_deficit = float(filtered_df["Total Point Deficit"].mean())
ready_count = int((filtered_df["Readiness Status"] == "Ready").sum())

k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Notebook Gap = YES", yes_count, "Failed DS/BA rating threshold (<3)")
with k2:
    render_kpi_card("Students with Any Gap", any_missing, "Includes missing Web Dev core tools")
with k3:
    render_kpi_card("Fully Ready Students", ready_count, f"of {len(filtered_df)} filtered")
with k4:
    render_kpi_card("Mean Deficit Items", f"{filtered_df['Missing Count'].mean():.1f}", f"Avg point gap: {avg_deficit:.1f}")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# Heatmap & Missing Skills Frequency Bar
col_heat, col_bar = st.columns([1.3, 1.0])

with col_heat:
    st.plotly_chart(plot_student_skill_heatmap(filtered_df), width="stretch")
    render_chart_insight(
        "<b>What this shows:</b> Matrix comparing every student's rating across all 5 skills (1 = lowest, 5 = highest). "
        "Amber cells (1–2) flag immediate improvement areas below the proficiency threshold of 3."
    )

with col_bar:
    # Count specific gaps across filtered cohort
    gap_counter: dict[str, int] = {}
    for _, row in filtered_df.iterrows():
        career = row["Career Interest"]
        if career in REQUIRED_SKILLS:
            for skill, thresh in REQUIRED_SKILLS[career].items():
                if row[skill] < thresh:
                    label = f"{SKILL_SHORT_LABELS[skill]} (<{thresh}/5)"
                    gap_counter[label] = gap_counter.get(label, 0) + 1
        elif career == "Web Dev":
            tools = set(row["Tools List"])
            for tool in WEB_DEV_CORE_TOOLS:
                if tool not in tools:
                    label = f"{tool} (Missing Tool)"
                    gap_counter[label] = gap_counter.get(label, 0) + 1

    if gap_counter:
        gap_df = (
            pd.DataFrame(list(gap_counter.items()), columns=["Gap Area", "Students"])
            .sort_values(by="Students", ascending=True)
        )
        fig_gap = px.bar(
            gap_df,
            x="Students",
            y="Gap Area",
            orientation="h",
            text="Students",
            color_discrete_sequence=[COLOR_AMBER],
        )
        fig_gap.update_traces(texttemplate="%{text} student(s)", textposition="outside")
        fig_gap.update_xaxes(title="Affected Students", range=[0, int(gap_df["Students"].max()) + 1.1], dtick=1)
        fig_gap.update_yaxes(title="")
        fig_gap = _apply_bi_layout(fig_gap, "Most Frequent Missing Skills & Tools", height=380)
        st.plotly_chart(fig_gap, width="stretch")
        render_chart_insight(
            "<b>What this shows:</b> Specific skills or tools causing readiness gaps. "
            "Python and Power BI (<3/5) affect both Alice and Ethan in Data Science."
        )
    else:
        st.success("No skill or tool gaps detected for the filtered selection.")

# Comparison Table: Existing Skills vs Career Requirements
render_section_title("Existing Skills vs Career Requirements")
st.dataframe(
    filtered_df[
        [
            "Name",
            "Career Interest",
            "Skill Gap",
            "Readiness Score (%)",
            "Missing Skills",
            "Suggestion",
        ]
    ],
    width="stretch",
    hide_index=True,
)

# Actionable Learning Recommendations per Student
render_section_title("Actionable Learning Recommendations")
for _, row in filtered_df.iterrows():
    badge_class = "badge-ready" if row["Readiness Status"] == "Ready" else "badge-gap"
    title_html = f"{row['Name']} — {row['Career Interest']} ({row['Readiness Score (%)']}% Ready)"
    body_html = (
        f"<span class='{badge_class}'>{row['Readiness Status']}</span> &nbsp; "
        f"<b>Notebook Suggestion:</b> {row['Suggestion']}<br>"
        f"<b>Missing Requirements:</b> {row['Missing Skills']}<br>"
        f"<b>Recommended Next Steps:</b> {row['Actionable Recommendation']}"
    )
    render_insight_card(title_html, body_html)
