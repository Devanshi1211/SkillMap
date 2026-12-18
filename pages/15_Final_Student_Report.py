"""Page 7: Final Student Report — Consolidated Multi-Department Career Report & PDF Export."""

from __future__ import annotations

import html
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

from utils.database import (
    get_assessment_by_id,
    get_student_assessments,
    get_student_by_id,
    list_saved_jobs,
    list_student_certificates,
    list_student_projects,
    list_student_skills,
    list_students,
)
from utils.department_engine import (
    MULTI_DEPT_CAREERS,
    compute_general_skill_gap,
    detect_department_track,
    recommend_careers_for_student,
)
from utils.job_portal import fetch_live_public_jobs, score_job_for_student
from utils.report_pdf import generate_student_report_pdf
from utils.ui import apply_custom_css, get_theme, render_sidebar_branding

apply_custom_css()
render_sidebar_branding()
_theme = get_theme()
PINK_PRIMARY = _theme["primary"]
TEXT_CHARCOAL = _theme["text"]


def _safe(val, fallback: str = "") -> str:
    if val is None:
        return fallback
    txt = str(val).strip()
    return txt if txt else fallback


@st.cache_data(ttl=900, show_spinner=False)
def _cached_live_jobs():
    return fetch_live_public_jobs(limit_per_source=45)


def _kpi_card(label: str, value: str | int, sub: str) -> None:
    st.markdown(
        f"""
        <div class="pink-kpi">
            <div class="pink-kpi-label">{html.escape(_safe(label, 'Metric'))}</div>
            <div class="pink-kpi-value">{html.escape(_safe(value, 'Not Available'))}</div>
            <div class="pink-kpi-sub">{html.escape(_safe(sub))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


students = list_students()
active_student_id = st.session_state.get("active_student_id")
if active_student_id is None and students:
    active_student_id = students[0]["id"]
    st.session_state["active_student_id"] = active_student_id

student = get_student_by_id(active_student_id) if active_student_id is not None else None
if student is None:
    st.markdown(
        """
        <div class="pink-header">
            <div class="pink-header-eyebrow">SkillMap • Consolidated Report</div>
            <h1 class="pink-header-title">Final Student Report</h1>
            <p class="pink-header-subtitle">Create your Student Profile first to generate your consolidated career assessment report.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Go to Student Profile", type="primary", icon=":material/person_add:"):
        st.switch_page("pages/8_Student_Profile.py")
    st.stop()

track_key, track_label, _ = detect_department_track(student)
assessments = get_student_assessments(student["id"])
latest = get_assessment_by_id(assessments[0]["id"]) if assessments else None
manual_skills = list_student_skills(student["id"])
projects = list_student_projects(student["id"])
certificates = list_student_certificates(student["id"])
saved_jobs = list_saved_jobs(student["id"])

career_recs = recommend_careers_for_student(
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
)
best_role = career_recs[0]["role"] if career_recs else "Data Analyst"

report_date_str = datetime.now().strftime("%d %b %Y, %I:%M %p")
cgpa_display = f"{student['cgpa']:.2f}" if student.get("cgpa") is not None else "Not Available"
city_display = (student.get("city") or "").strip() or "Not Specified"
dept_display = (student.get("department") or "").strip() or track_key

# Report Cover Banner
st.markdown(
    f"""
    <div class="jobs-hero-banner">
        <div>
            <div class="jobs-hero-eyebrow">SkillMap • Consolidated Career Report</div>
            <h1 class="jobs-hero-title">STUDENT CAREER ASSESSMENT REPORT</h1>
            <p class="jobs-hero-sub">
                Academic profile, department assessment results, skills, portfolio, career matches, and India job readiness.
            </p>
            <div class="jobs-hero-pills">
                <span class="jobs-hero-pill">👤 {html.escape(_safe(student.get('full_name'), 'Student'))}</span>
                <span class="jobs-hero-pill">🏫 {html.escape(_safe(dept_display, 'General'))} • {html.escape(_safe(student.get('degree'), 'Degree'))} ({html.escape(_safe(student.get('branch'), 'Branch'))})</span>
                <span class="jobs-hero-pill">📅 {report_date_str}</span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

role_opts = list(MULTI_DEPT_CAREERS.keys())
target_role = st.selectbox(
    "Target Career Role for Skill Gap & Improvement Plan",
    options=role_opts,
    index=role_opts.index(best_role) if best_role in role_opts else 0,
)
gap_data = compute_general_skill_gap(
    target_role,
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
)

# Executive KPIs
k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    _kpi_card("Assessment Score", f"{latest['percentage']}%" if latest else "Not Available", f"{latest['total_score']}/{latest['total_questions']}" if latest else "Pending")
with k2:
    _kpi_card("Best Career Match", best_role, f"{career_recs[0]['suitability_pct']}% fit" if career_recs else "—")
with k3:
    _kpi_card("Added Skills", len(manual_skills), "In profile")
with k4:
    _kpi_card("Projects", len(projects), "Submitted")
with k5:
    _kpi_card("Certificates", len(certificates), "Recorded")

st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)

# 01. Academic Profile
st.markdown("### 01. Academic Profile")
with st.container(border=True):
    prof_df = pd.DataFrame(
        [
            {"Field": "Full Name", "Details": student["full_name"], "Field ": "Email", "Details ": student["email"]},
            {"Field": "College", "Details": student["college_name"], "Field ": "Degree & Branch", "Details ": f"{student['degree']} — {student['branch']}"},
            {"Field": "Department", "Details": dept_display, "Field ": "Semester / Grad Year", "Details ": f"Semester {student['current_semester']} / {student['graduation_year']}"},
            {"Field": "CGPA", "Details": cgpa_display, "Field ": "Preferred City", "Details ": city_display},
        ]
    )
    st.dataframe(prof_df, width="stretch", hide_index=True)

# 02. Assessment Performance & Subject Strengths
st.markdown("### 02. Assessment Performance & Subject-Wise Strengths")
if not latest:
    st.info("Assessment not completed yet. Complete the 20-question department assessment to populate subject performance.")
else:
    skill_scores = latest["skill_scores"]
    c_chart, c_tbl = st.columns([1.25, 1.0])
    with c_chart:
        with st.container(border=True):
            df_s = pd.DataFrame(skill_scores).sort_values(by="percentage", ascending=True)
            fig = px.bar(df_s, x="percentage", y="skill", orientation="h", text="percentage", color_discrete_sequence=[PINK_PRIMARY])
            fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside")
            fig.update_layout(
                title=dict(text=f"Subject Performance ({latest.get('department_track') or track_key})", font=dict(size=14, color=_theme["text"])),
                height=330, paper_bgcolor=_theme["card_bg"], plot_bgcolor=_theme["card_bg"], font=dict(color=_theme["text"]),
                margin=dict(l=15, r=30, t=45, b=20), xaxis=dict(title="Score (%)", range=[0, 114], gridcolor=_theme["chart_grid"]), yaxis=dict(title=""),
            )
            st.plotly_chart(fig, width="stretch")
    with c_tbl:
        with st.container(border=True):
            st.dataframe(
                pd.DataFrame(
                    [
                        {"Subject": s["skill"], "Score": f"{s['correct']}/{s['total']}", "Accuracy (%)": s["percentage"]}
                        for s in sorted(skill_scores, key=lambda x: (-x["percentage"], x["skill"]))
                    ]
                ),
                width="stretch",
                hide_index=True,
            )

# 03. Technical/Non-Technical Skills, Projects & Certificates
st.markdown("### 03. Added Skills, Projects & Certificates")
p1, p2, p3 = st.columns(3)
with p1:
    with st.container(border=True):
        st.markdown(f"**Added Skills ({len(manual_skills)})**")
        if manual_skills:
            for sk in manual_skills:
                st.markdown(f"- {sk['skill_name']} (`{sk['skill_type']}`)")
        else:
            st.caption("No manually added skills.")
with p2:
    with st.container(border=True):
        st.markdown(f"**Projects ({len(projects)})**")
        if projects:
            for p in projects:
                st.markdown(f"- **{p['title']}** ({p.get('technologies') or 'Project'})")
        else:
            st.caption("No projects added.")
with p3:
    with st.container(border=True):
        st.markdown(f"**Certificates ({len(certificates)})**")
        if certificates:
            for c in certificates:
                st.markdown(f"- **{c['certificate_name']}** ({c['issuing_organization']})")
        else:
            st.caption("No certificates added.")

# 04. Career Recommendations & Skill Gap Roadmap
st.markdown("### 04. Best Career Recommendations & Skill Gap Roadmap")
cr1, cr2 = st.columns(2)
with cr1:
    with st.container(border=True):
        st.markdown("**Top Career Matches**")
        car_df = pd.DataFrame(
            [{"Career Role": r["role"], "Suitability (%)": r["suitability_pct"], "Why It Suits You": r["why_suits"]} for r in career_recs[:6]]
        )
        st.dataframe(car_df, width="stretch", hide_index=True)

with cr2:
    with st.container(border=True):
        st.markdown(f"**Skill Gap & Improvement ({target_role})**")
        st.dataframe(pd.DataFrame(gap_data["comparison_rows"]), width="stretch", hide_index=True)

if gap_data["missing_skills"]:
    with st.container(border=True):
        st.markdown("**Improvement Roadmap**")
        for m in gap_data["missing_skills"]:
            st.markdown(f"- **{m['skill']}** ({m['student_level']}): {m['practice']} — *Project:* {m['project']}")

# 05. Relevant Indian Job Opportunities
st.markdown("### 05. Relevant Indian Job Opportunities")
raw_jobs, _ = _cached_live_jobs()
indian_jobs = sorted(
    [
        score_job_for_student(
            j, student=student, skill_scores=(latest["skill_scores"] if latest else []), projects=projects, selected_city=student.get("city") or ""
        )
        for j in raw_jobs
    ],
    key=lambda x: -x["match_pct"],
)

with st.container(border=True):
    if indian_jobs:
        st.dataframe(
            pd.DataFrame(
                [
                    {"Job Role": j["title"], "Company": j["company_name"], "Location": j["location"], "Type": j["employment_type"], "Match (%)": j["match_pct"]}
                    for j in indian_jobs[:8]
                ]
            ),
            width="stretch",
            hide_index=True,
        )
    else:
        st.info("No live India-eligible listings returned right now. Visit Jobs & Internships for official Indian portals.")

# Export PDF & CSV
st.markdown("### Export Final Report")
pdf_bytes = generate_student_report_pdf(
    student=student,
    track_label=track_label,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
    career_recs=career_recs,
    gap_data=gap_data,
    indian_jobs=indian_jobs,
    saved_jobs=saved_jobs,
)
csv_bytes = pd.DataFrame(gap_data["comparison_rows"]).to_csv(index=False).encode("utf-8")
slug = student["full_name"].strip().lower().replace(" ", "_")

e1, e2, e3 = st.columns(3)
with e1:
    st.download_button(
        label="Download Full Report (PDF)",
        data=pdf_bytes,
        file_name=f"skillmap_report_{slug}.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )
with e2:
    st.download_button(
        label="Download Skill Gap Summary (CSV)",
        data=csv_bytes,
        file_name=f"skillmap_skill_gap_{slug}.csv",
        mime="text/csv",
        use_container_width=True,
    )
with e3:
    if st.button("Print Report", icon=":material/print:", use_container_width=True):
        components.html("<script>window.parent.print();</script>", height=0)
