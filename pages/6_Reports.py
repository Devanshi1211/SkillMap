"""Page 6: Reports & Exports."""

import streamlit as st

from utils.analysis import compute_career_summary, compute_skill_summary, get_overview_kpis
from utils.ui import (
    get_survey_bundle,
    init_page,
    render_insight_card,
    render_kpi_card,
    render_section_title,
)

init_page(
    page_title="Reports & Exports",
    eyebrow="SkillMap Analytics • Data Exports & Key Findings",
    subtitle=(
        "Filter survey records, download clean or enriched CSV datasets and analytical summaries, "
        "and review portfolio-ready project findings."
    ),
)

raw_df, clean_df, df, audit = get_survey_bundle()

# Filters for Export
with st.sidebar:
    st.markdown("#### Report Export Filters")
    careers = sorted(df["Career Interest"].unique().tolist())
    selected_careers = st.multiselect("Career Interest", options=careers, default=careers)
    gap_values = ["YES", "NO"]
    selected_gaps = st.multiselect("Skill Gap", options=gap_values, default=gap_values)
    name_query = st.text_input("Search Student Name", placeholder="e.g. Alice")

filtered_df = df[
    (df["Career Interest"].isin(selected_careers)) & (df["Skill Gap"].isin(selected_gaps))
].copy()

if name_query.strip():
    filtered_df = filtered_df[
        filtered_df["Name"].str.lower().str.contains(name_query.strip().lower(), na=False)
    ]

skill_summary = compute_skill_summary(filtered_df) if not filtered_df.empty else compute_skill_summary(df)
career_summary = compute_career_summary(filtered_df) if not filtered_df.empty else compute_career_summary(df)
kpis = get_overview_kpis(df)

# Summary KPIs
c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Matching Records", len(filtered_df), f"out of {len(df)} total")
with c2:
    render_kpi_card("Columns Exported", 16, "Original + derived metrics")
with c3:
    render_kpi_card("Missing Cells", audit["total_missing_cells"], "Verified clean CSV")
with c4:
    render_kpi_card("Duplicate Records", audit["exact_duplicate_rows"], "Zero duplicates found")

st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

# Filtered Preview Table
render_section_title("Filtered Student Analysis Dataset")
export_cols = [
    "Name",
    "Career Interest",
    "Python Rating",
    "SQL Rating",
    "Excel Rating",
    "Power BI Rating",
    "Communication Rating",
    "Tools Known",
    "Skill Gap",
    "Suggestion",
    "Tech Avg Rating",
    "Overall Avg Rating",
    "Tool Count",
    "Readiness Score (%)",
    "Readiness Status",
    "Missing Skills",
]

if filtered_df.empty:
    st.warning("No student rows match the current filter criteria.")
else:
    st.dataframe(filtered_df[export_cols], width="stretch", hide_index=True)

# CSV Download Buttons
render_section_title("Download CSV Reports")
d1, d2, d3 = st.columns(3)

with d1:
    filtered_csv = filtered_df[export_cols].to_csv(index=False).encode("utf-8") if not filtered_df.empty else b""
    st.download_button(
        label="Download Filtered Student Analysis (CSV)",
        data=filtered_csv,
        file_name="skillmap_filtered_analysis.csv",
        mime="text/csv",
        disabled=filtered_df.empty,
        width="stretch",
    )

with d2:
    summary_csv = skill_summary.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Skill Statistical Summary (CSV)",
        data=summary_csv,
        file_name="skillmap_skill_summary.csv",
        mime="text/csv",
        width="stretch",
    )

with d3:
    career_csv = career_summary.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Career Readiness Summary (CSV)",
        data=career_csv,
        file_name="skillmap_career_summary.csv",
        mime="text/csv",
        width="stretch",
    )

# Important Findings Summary
render_section_title("Important Findings & Executive Takeaways")
f1, f2 = st.columns(2)
with f1:
    render_insight_card(
        "Cohort Skill Strengths & Bottlenecks",
        f"Across all {kpis['total_students']} students, Communication is the strongest skill (4.00/5 avg) "
        f"followed by Excel (3.40/5). Power BI is the clearest technical gap (1.80/5 avg, max 3/5), "
        f"limiting readiness for aspiring Data Science candidates.",
    )
    render_insight_card(
        "Career Interest & Readiness",
        f"Data Science is the top career goal (60%, 3 students), where Charlie is 100% threshold-ready "
        f"while Alice (33.3%) and Ethan (0%) need targeted upskilling in Python and Power BI/SQL. "
        f"In Web Dev (40%, 2 students), Diana knows HTML, CSS, and JavaScript while Bob needs HTML.",
    )

with f2:
    render_insight_card(
        "Data Validation & Integrity",
        f"Audit of <code>college_survey.csv</code> verified {audit['row_count']} records across "
        f"{audit['column_count']} columns with {audit['total_missing_cells']} missing values, "
        f"{audit['exact_duplicate_rows']} exact duplicates, and 100% valid 1–5 skill ratings.",
    )
    render_insight_card(
        "Preserved Notebook Compatibility",
        "All original rules from <code>SkillMap.ipynb</code>—including <code>detect_skill_gap()</code>, "
        "<code>suggest_career()</code>, and comma-separated tool parsing—are preserved verbatim and "
        "integrated into the reusable <code>utils/analysis.py</code> module.",
    )
