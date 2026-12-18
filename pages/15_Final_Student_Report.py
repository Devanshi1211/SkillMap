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
    get_roadmap_progress,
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
from utils.job_portal import fetch_live_public_jobs, recommend_live_jobs_and_internships
from utils.report_pdf import generate_student_report_pdf
from utils.ui import apply_custom_css, get_theme, render_sidebar_branding

apply_custom_css()
render_sidebar_branding()
_theme = get_theme()
PINK_PRIMARY = _theme["primary"]
TEXT_CHARCOAL = _theme["text"]

st.markdown(
    f"""
    <style>
    .rep-header {{
        background: linear-gradient(135deg, #FFFFFF 0%, {_theme['pale_blush']} 100%);
        border: 1px solid {_theme['border']};
        border-left: 5px solid {_theme['primary']};
        border-radius: 14px;
        padding: 1.05rem 1.4rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 10px rgba(99, 44, 67, 0.05);
    }}
    .rep-eyebrow {{
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: {_theme['rose']};
        margin-bottom: 0.2rem;
    }}
    .rep-title {{
        font-size: 1.65rem;
        font-weight: 800;
        color: {_theme['primary']};
        margin: 0 0 0.25rem 0;
        line-height: 1.18;
    }}
    .rep-sub {{
        font-size: 0.9rem;
        color: {_theme['text_muted']};
        margin: 0 0 0.7rem 0;
        line-height: 1.4;
    }}
    .rep-chips {{
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }}
    .rep-chip {{
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        background: #FFFFFF;
        border: 1px solid {_theme['border']};
        color: {_theme['text']};
        padding: 0.28rem 0.75rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }}
    .rep-kpi {{
        background: #FFFFFF;
        border: 1px solid {_theme['border']};
        border-top: 3px solid {_theme['primary']};
        border-radius: 14px;
        padding: 0.9rem 1rem;
        min-height: 122px;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 2px 8px rgba(99, 44, 67, 0.04);
    }}
    .rep-kpi-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.4rem;
    }}
    .rep-kpi-lbl {{
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: {_theme['text_muted']};
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .rep-kpi-ico {{
        font-size: 0.95rem;
        line-height: 1;
    }}
    .rep-kpi-val {{
        font-size: 1.48rem;
        font-weight: 800;
        color: {_theme['primary']};
        line-height: 1.18;
        margin: 0.3rem 0;
        word-break: break-word;
    }}
    .rep-kpi-val.compact {{
        font-size: 1.12rem;
    }}
    .rep-kpi-sub {{
        font-size: 0.78rem;
        color: {_theme['text_muted']};
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .rep-sec-hdr {{
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin: 1.25rem 0 0.65rem 0;
        padding-bottom: 0.4rem;
        border-bottom: 1px solid {_theme['border']};
    }}
    .rep-sec-num {{
        background: {_theme['pale_blush']};
        color: {_theme['primary']};
        border: 1px solid {_theme['blush']};
        font-size: 0.76rem;
        font-weight: 800;
        padding: 0.18rem 0.55rem;
        border-radius: 999px;
    }}
    .rep-sec-title {{
        font-size: 1.15rem;
        font-weight: 800;
        color: {_theme['primary']};
    }}
    .rep-info-grid {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.75rem;
    }}
    .rep-info-item {{
        background: {_theme['bg']};
        border: 1px solid {_theme['border']};
        border-radius: 10px;
        padding: 0.65rem 0.85rem;
    }}
    .rep-info-lbl {{
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: {_theme['text_muted']};
        margin-bottom: 0.2rem;
    }}
    .rep-info-val {{
        font-size: 0.9rem;
        font-weight: 600;
        color: {_theme['text']};
        word-break: break-word;
    }}
    @media (max-width: 992px) {{
        .rep-info-grid {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
    }}
    @media (max-width: 576px) {{
        .rep-info-grid {{
            grid-template-columns: 1fr;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def _safe(val, fallback: str = "") -> str:
    if val is None:
        return fallback
    txt = str(val).strip()
    return txt if txt else fallback


@st.cache_data(ttl=900, show_spinner=False)
def _cached_live_jobs():
    return fetch_live_public_jobs(limit_per_source=45)


def _kpi_card(label: str, value: str | int, sub: str, icon: str = "📊", compact: bool = False) -> None:
    val_cls = "rep-kpi-val compact" if compact else "rep-kpi-val"
    st.markdown(
        f"""
        <div class="rep-kpi">
            <div class="rep-kpi-top">
                <div class="rep-kpi-lbl" title="{html.escape(_safe(label, 'Metric'))}">{html.escape(_safe(label, 'Metric'))}</div>
                <span class="rep-kpi-ico">{icon}</span>
            </div>
            <div class="{val_cls}" title="{html.escape(_safe(value, 'Not Available'))}">{html.escape(_safe(value, 'Not Available'))}</div>
            <div class="rep-kpi-sub" title="{html.escape(_safe(sub))}">{html.escape(_safe(sub))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _sec_header(num: str, title: str) -> None:
    st.markdown(
        f"""
        <div class="rep-sec-hdr">
            <span class="rep-sec-num">{html.escape(num)}</span>
            <span class="rep-sec-title">{html.escape(title)}</span>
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

# Report Cover Banner (Compact & Premium)
st.markdown(
    f"""
    <div class="rep-header">
        <div class="rep-eyebrow">SkillMap • Consolidated Assessment Report</div>
        <h1 class="rep-title">Student Career Assessment Report</h1>
        <p class="rep-sub">
            Academic profile, department assessment results, skills, portfolio, career matches, and India job readiness.
        </p>
        <div class="rep-chips">
            <span class="rep-chip">👤 {html.escape(_safe(student.get('full_name'), 'Student'))}</span>
            <span class="rep-chip">🎓 {html.escape(_safe(dept_display, 'General'))} • {html.escape(_safe(student.get('degree'), 'Degree'))} ({html.escape(_safe(student.get('branch'), 'Branch'))})</span>
            <span class="rep-chip">📅 {report_date_str}</span>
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

# Executive KPIs (Equal-Height 5 Cards)
k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    _kpi_card("Assessment Score", f"{latest['percentage']}%" if latest else "Not Available", f"{latest['total_score']}/{latest['total_questions']} correct" if latest else "Pending", icon="📊")
with k2:
    _kpi_card("Best Career Match", best_role, f"{career_recs[0]['suitability_pct']}% fit" if career_recs else "—", icon="🎯", compact=len(str(best_role)) > 14)
with k3:
    _kpi_card("Added Skills", len(manual_skills), "In profile", icon="⚡")
with k4:
    _kpi_card("Projects", len(projects), "Submitted", icon="💻")
with k5:
    _kpi_card("Certificates", len(certificates), "Recorded", icon="🏅")

st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)

# 01. Academic Profile
_sec_header("01", "Academic Profile")
with st.container(border=True):
    _info_items = [
        ("Full Name", _safe(student.get("full_name"), "Not Available")),
        ("Email", _safe(student.get("email"), "Not Available")),
        ("College", _safe(student.get("college_name"), "Not Available")),
        ("Degree & Branch", f"{_safe(student.get('degree'), '—')} — {_safe(student.get('branch'), '—')}"),
        ("Department", dept_display),
        ("Semester / Grad Year", f"Semester {_safe(student.get('current_semester'), '—')} / {_safe(student.get('graduation_year'), '—')}"),
        ("CGPA", cgpa_display),
        ("Preferred City", city_display),
    ]
    _grid_html = "".join(
        f'<div class="rep-info-item"><div class="rep-info-lbl">{html.escape(k)}</div>'
        f'<div class="rep-info-val">{html.escape(v)}</div></div>'
        for k, v in _info_items
    )
    st.markdown(f'<div class="rep-info-grid">{_grid_html}</div>', unsafe_allow_html=True)

# 02. Assessment Performance & Subject Strengths
_sec_header("02", "Assessment Performance & Subject-Wise Strengths")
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
_sec_header("03", "Added Skills, Projects & Certificates")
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
_sec_header("04", "Best Career Recommendations & Skill Gap Roadmap")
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
with st.spinner("Loading verified Indian job opportunities..."):
    raw_jobs, jobs_meta = _cached_live_jobs()

roadmap_prog = get_roadmap_progress(student["id"], "General Market", best_role)
rec_bundle = recommend_live_jobs_and_internships(
    live_jobs=raw_jobs,
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
    career_recs=career_recs,
    roadmap_progress=roadmap_prog,
    max_per_section=10,
)
visible_opps = (rec_bundle.get("top_10_opportunities") or [])[:5]
indian_jobs = [
    {
        "title": o["role"],
        "company_name": o["company"],
        "location": o.get("location") or "India",
        "employment_type": o.get("employment_type") or "Full-time",
        "match_pct": o.get("score") or 0.0,
    }
    for o in visible_opps
]

_sec_header("05", f"Relevant Indian Job Opportunities ({len(visible_opps):02d})")
if visible_opps:
    for opp in visible_opps:
        with st.container(border=True):
            oc1, oc2, oc3 = st.columns([2.7, 1.3, 1.0], vertical_alignment="center")
            with oc1:
                st.markdown(
                    f"<div style='font-size:0.82rem;font-weight:700;color:{_theme['rose']};'>{html.escape(opp['company'])}</div>"
                    f"<div style='font-size:1.0rem;font-weight:800;color:{_theme['text']};line-height:1.25;'>{html.escape(opp['role'])}</div>"
                    f"<div style='font-size:0.8rem;color:{_theme['text_muted']};margin-top:0.2rem;'>"
                    f"📍 {html.escape(opp.get('location') or 'India')} &nbsp;•&nbsp; 🎓 {html.escape(opp.get('qualification') or 'B.Tech / Graduate')}</div>",
                    unsafe_allow_html=True,
                )
            with oc2:
                emp_lbl = "Internship" if opp.get("employment_type") == "Internship" else "Full-Time Job"
                st.markdown(
                    f"<div style='display:flex;flex-wrap:wrap;gap:0.35rem;'>"
                    f"<span style='background:{_theme['bg']};color:{_theme['text']};border:1px solid {_theme['border']};padding:0.18rem 0.6rem;border-radius:999px;font-size:0.74rem;font-weight:700;'>{html.escape(emp_lbl)}</span>"
                    f"<span style='background:{_theme['pale_blush']};color:{_theme['primary']};border:1px solid {_theme['blush']};padding:0.18rem 0.6rem;border-radius:999px;font-size:0.74rem;font-weight:700;'>{opp['score']:.0f}% Match</span>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
            with oc3:
                st.link_button("Apply on Website ↗", opp["url"], type="primary", width="stretch")
else:
    with st.container(border=True):
        st.info("No live India-eligible job opportunities matched your profile above 60% right now. Open Jobs & Internships to refresh feeds.")

# Export PDF & CSV
_sec_header("Export", "Download & Print Final Report")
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
