"""Page 2: Skill Analysis."""

import streamlit as st

from utils.analysis import (
    SKILL_SHORT_LABELS,
    compute_programming_language_analysis,
    compute_skill_summary,
    compute_tech_vs_nontech_summary,
    compute_tool_counts,
)
from utils.data_loader import RATING_COLUMNS, TECHNICAL_RATING_COLUMNS
from utils.ui import (
    get_survey_bundle,
    init_page,
    render_chart_insight,
    render_kpi_card,
    render_section_title,
)
from utils.visualizations import (
    plot_donut_chart,
    plot_language_comparison,
    plot_rating_histogram,
    plot_skill_ranking_bar,
    plot_tech_vs_nontech_bar,
    plot_tool_popularity_bar,
)

init_page(
    page_title="Skill Analysis",
    eyebrow="SkillMap Analytics • Technical & Tool Breakdown",
    subtitle=(
        "Explore technical vs non-technical ratings, programming language adoption, "
        "and tool popularity rankings with interactive cohort filters."
    ),
)

_, _, df, _ = get_survey_bundle()

# Interactive Sidebar Filters
with st.sidebar:
    st.markdown("#### Skill Analysis Filters")
    career_options = sorted(df["Career Interest"].unique().tolist())
    selected_careers = st.multiselect(
        "Career Interest",
        options=career_options,
        default=career_options,
    )
    min_tech_avg = st.slider(
        "Minimum Technical Avg Rating",
        min_value=1.0,
        max_value=5.0,
        value=1.0,
        step=0.25,
    )
    selected_skill_cols = st.multiselect(
        "Skills to Inspect in Histogram",
        options=RATING_COLUMNS,
        default=TECHNICAL_RATING_COLUMNS,
        format_func=lambda c: SKILL_SHORT_LABELS[c],
    )

filtered_df = df[
    (df["Career Interest"].isin(selected_careers)) & (df["Tech Avg Rating"] >= min_tech_avg)
].copy()

if filtered_df.empty:
    st.warning("No students match the selected filters. Adjust the sidebar filters to view charts.")
    st.stop()

skill_summary = compute_skill_summary(filtered_df)
tool_counts = compute_tool_counts(filtered_df)
lang_df = compute_programming_language_analysis(filtered_df)
tech_nontech_df = compute_tech_vs_nontech_summary(filtered_df)

# Top summary KPIs for filtered cohort
k1, k2, k3, k4 = st.columns(4)
with k1:
    render_kpi_card("Filtered Students", len(filtered_df), f"of {len(df)} total surveyed")
with k2:
    tech_overall = float(filtered_df[TECHNICAL_RATING_COLUMNS].values.mean())
    render_kpi_card("Technical Avg", f"{tech_overall:.2f} / 5", "Python, SQL, Excel, Power BI")
with k3:
    comm_overall = float(filtered_df["Communication Rating"].mean())
    render_kpi_card("Communication Avg", f"{comm_overall:.2f} / 5", "Non-technical soft skill")
with k4:
    avg_tools = float(filtered_df["Tool Count"].mean())
    render_kpi_card("Avg Tools per Student", f"{avg_tools:.1f}", f"{len(tool_counts)} distinct tools")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# Row 1: Technical Ranking & Tool Popularity
col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(plot_skill_ranking_bar(skill_summary), width="stretch")
    render_chart_insight(
        "<b>What this shows:</b> Average skill ratings ranked from highest to lowest. "
        "Notice how Communication and Excel lead the cohort while Power BI sits lowest."
    )

with col2:
    if not tool_counts.empty:
        st.plotly_chart(plot_tool_popularity_bar(tool_counts), width="stretch")
        render_chart_insight(
            "<b>What this shows:</b> Exact student counts for every tool listed in <code>Tools Known</code>, "
            "grouped into Programming & Query, BI & Spreadsheets, and Web Technologies."
        )
    else:
        st.info("No tools recorded for the current filter selection.")

# Row 2: Programming Language Comparison & Tool Category Donut
col3, col4 = st.columns([1.3, 1.0])
with col3:
    st.plotly_chart(plot_language_comparison(lang_df), width="stretch")
    render_chart_insight(
        "<b>What this shows:</b> Compares languages listed in <code>Tools Known</code> against students "
        "achieving a survey rating >= 3/5 (available for Python and SQL; JavaScript, HTML, and CSS are "
        "tracked via <code>Tools Known</code> only)."
    )

with col4:
    if not tool_counts.empty:
        cat_counts = tool_counts.groupby("Category")["Students"].sum()
        fig_cat = plot_donut_chart(
            names=cat_counts.index.tolist(),
            values=cat_counts.values.tolist(),
            title="Tool Mentions by Skill Category",
            height=380,
        )
        st.plotly_chart(fig_cat, width="stretch")
        render_chart_insight(
            "<b>What this shows:</b> Breakdown of total tool mentions across Web Technologies, "
            "BI & Spreadsheets, and Programming & Query languages."
        )

# Row 3: Technical vs Non-Technical & Numerical Distribution Histogram
col5, col6 = st.columns(2)
with col5:
    st.plotly_chart(plot_tech_vs_nontech_bar(filtered_df), width="stretch")
    render_chart_insight(
        "<b>What this shows:</b> Side-by-side view of each student's average technical rating vs "
        "communication rating. Charlie leads technically (4.00/5), while Bob and Diana score 5/5 in communication."
    )

with col6:
    hist_cols = selected_skill_cols if selected_skill_cols else TECHNICAL_RATING_COLUMNS
    st.plotly_chart(plot_rating_histogram(filtered_df, hist_cols), width="stretch")
    render_chart_insight(
        "<b>What this shows:</b> Frequency of rating scores (1 to 5) across the selected skills, "
        "helping spot whether ratings cluster around beginner (1–2) or proficient (3–5) levels."
    )

render_section_title("Programming & Technical Skill Reference Table")
st.dataframe(lang_df, width="stretch", hide_index=True)
st.dataframe(tech_nontech_df, width="stretch", hide_index=True)
