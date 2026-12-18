"""Page 4: Career Recommendations — Personalized Multi-Department Role Ranking."""

from __future__ import annotations

import html
from typing import Any

import pandas as pd
import streamlit as st

from utils.database import (
    get_assessment_by_id,
    get_student_assessments,
    get_student_by_id,
    list_student_certificates,
    list_student_projects,
    list_student_skills,
    list_students,
)
from utils.department_engine import detect_department_track, recommend_careers_for_student
from utils.job_portal import get_official_portal_links
from utils.ui import apply_custom_css, get_theme, render_sidebar_branding

apply_custom_css()
render_sidebar_branding()
t = get_theme()


def _safe(val: Any, fallback: str = "") -> str:
    if val is None:
        return fallback
    txt = str(val).strip()
    return txt if txt else fallback


st.markdown(
    """
    <div class="pink-header">
        <div class="pink-header-eyebrow">SkillMap • Personalized Career Guidance</div>
        <h1 class="pink-header-title">Your Career Recommendations</h1>
        <p class="pink-header-subtitle">
            Personalized based on your education, assessment performance, added skills, projects, and preferences.
        </p>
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
    st.info("Create and save your Student Profile first to see personalized career recommendations.")
    if st.button("Go to Student Profile", type="primary", icon=":material/person_add:"):
        st.switch_page("pages/8_Student_Profile.py")
    st.stop()

assessments = get_student_assessments(student["id"])
latest = get_assessment_by_id(assessments[0]["id"]) if assessments else None
manual_skills = list_student_skills(student["id"])
projects = list_student_projects(student["id"])
certificates = list_student_certificates(student["id"])
track_key, track_label, _ = detect_department_track(student)

recommendations = recommend_careers_for_student(
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
)

# Student profile & evidence summary bar
dept_display = _safe(student.get("department"), track_key)
full_name = _safe(student.get("full_name"), "Student")
degree = _safe(student.get("degree"), "Degree")
branch = _safe(student.get("branch"), "Branch")

if not latest:
    with st.container(border=True):
        c_msg, c_btn = st.columns([3.0, 1.0])
        with c_msg:
            st.warning(
                f"**Assessment Incomplete** for {full_name} ({degree} • {dept_display}). "
                "Suitability percentages below reflect your education and added profile items only until you complete the 20-question assessment."
            )
        with c_btn:
            if st.button("Start Assessment", type="primary", width="stretch", icon=":material/quiz:"):
                st.session_state["assessment_answers"] = {}
                st.session_state["assessment_q_idx"] = 0
                st.switch_page("pages/9_Skill_Assessment.py")
else:
    assessed_summary = ", ".join(f"{s['skill']} ({s['percentage']:.0f}%)" for s in (latest.get("skill_scores") or [])[:5])
    manual_summary = ", ".join(s["skill_name"] for s in manual_skills[:5]) if manual_skills else "None"
    st.caption(
        f"**{full_name}** ({degree} • {dept_display} • {branch}) &nbsp;|&nbsp; "
        f"**Assessment:** {latest.get('percentage', 0)}% ({assessed_summary}) &nbsp;|&nbsp; "
        f"**Profile Skills:** {manual_summary} &nbsp;|&nbsp; **Projects:** {len(projects)}"
    )

# Split into Primary/Department Matches vs Eligible Cross-Department Options
primary_roles = [r for r in recommendations if r["dept_match"]]
cross_roles = [r for r in recommendations if not r["dept_match"] and r["cross_eligible"]]

# Fallback if a General profile has no dept_match-specific roles beyond General
if not primary_roles:
    primary_roles = recommendations[:5]
    cross_roles = []

best = primary_roles[0]
alternatives = primary_roles[1:5]


def _render_career_card(rec: dict[str, Any], *, rank_label: str, is_hero: bool = False) -> None:
    score_display = (
        f"{rec['suitability_pct']:.0f}%"
        if rec["data_status"] != "Assessment Incomplete"
        else f"{rec['suitability_pct']:.0f}% (Assessment Incomplete)"
    )
    matching_txt = ", ".join(rec["matching_skills"][:5]) if rec["matching_skills"] else "No matching role skills demonstrated yet"
    improve_txt = ", ".join(rec["skills_to_improve"][:4]) if rec["skills_to_improve"] else "All core role requirements covered"

    border_css = f"2px solid {t['primary']}" if is_hero else f"1px solid {t['pink_border']}"
    bg_css = t["hero_grad"] if is_hero else t["card_bg"]

    with st.container(border=False):
        st.markdown(
            f"""
            <div style="background:{bg_css};border:{border_css};border-radius:14px;padding:1.1rem 1.25rem;margin-bottom:0.65rem;">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.5rem;">
                    <div>
                        <span class="pink-badge">{html.escape(rank_label)}</span>
                        <h3 style="margin:0.35rem 0 0.15rem 0;color:{t['primary']};font-size:{'1.45rem' if is_hero else '1.15rem'};">
                            {html.escape(rec['role'])}
                        </h3>
                        <div style="font-size:0.88rem;color:{t['text']};margin-bottom:0.45rem;">{html.escape(rec['explanation'])}</div>
                    </div>
                    <div style="text-align:right;min-width:110px;">
                        <div style="font-size:{'1.95rem' if is_hero else '1.4rem'};font-weight:800;color:{t['primary']};line-height:1;">
                            {rec['suitability_pct']:.0f}%
                        </div>
                        <div style="font-size:0.75rem;color:{t['text_muted']};margin-top:0.2rem;">{html.escape(rec['data_status'])}</div>
                    </div>
                </div>
                <div style="font-size:0.84rem;color:{t['text']};margin-bottom:0.3rem;">
                    <b>Why this role suits you:</b> {html.escape(rec['why_suits'])}
                </div>
                <div style="font-size:0.83rem;color:{t['green_text']};margin-bottom:0.25rem;">
                    <b>Your matching skills:</b> {html.escape(matching_txt)}
                </div>
                <div style="font-size:0.83rem;color:{t['gap_text']};margin-bottom:0.25rem;">
                    <b>Skills to improve:</b> {html.escape(improve_txt)}
                </div>
                <div style="font-size:0.8rem;color:{t['text_muted']};">
                    <b>Qualification:</b> {html.escape(rec['qualifications'])} &nbsp;•&nbsp;
                    <b>Industries in India:</b> {html.escape(rec['industries'])}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        b1, b2, b3 = st.columns([1.0, 1.0, 1.8])
        with b1:
            if st.button("View Skill Gap", key=f"gap_{rank_label}_{rec['role']}", width="stretch", icon=":material/trending_up:"):
                st.session_state["skill_gap_prefill_role"] = rec["role"]
                st.switch_page("pages/14_Skill_Gap_Analysis.py")
        with b2:
            if st.button("Find Indian Jobs", type="primary" if is_hero else "secondary", key=f"jobs_{rank_label}_{rec['role']}", width="stretch", icon=":material/work:"):
                st.session_state["job_search_prefill"] = rec["role"]
                st.switch_page("pages/13_Jobs_Internships.py")
        with b3:
            with st.expander("How this compatibility score was calculated"):
                bd = rec["score_breakdown"]
                st.markdown(
                    " | ".join(f"**{k}:** {v}" for k, v in bd.items())
                    + f" &rarr; **Total: {score_display}**"
                )


# 1. Best Career Match (Hero)
st.markdown("### 1. Best Career Match")
_render_career_card(best, rank_label="★ Best Career Match", is_hero=True)

# 2. Alternative Career Options (Ranks 2-5)
if alternatives:
    st.markdown("### Alternative Career Options")
    for idx, rec in enumerate(alternatives, start=2):
        _render_career_card(rec, rank_label=f"#{idx} Suitable Option", is_hero=False)

# 3. Cross-Department Career Options (Only when supported by actual skills or interests)
st.markdown("### Cross-Department Career Options")
if cross_roles:
    st.caption("Separated from your primary department matches — shown only because your skills or selected interests align with these roles.")
    for idx, rec in enumerate(cross_roles[:3], start=1):
        _render_career_card(rec, rank_label=f"Cross-Department #{idx}", is_hero=False)
else:
    st.info(
        "No cross-department roles are shown right now. Cross-department career paths only appear when you demonstrate relevant skills in your assessment/profile or select cross-domain career preferences."
    )

# 4. India-Based Career Opportunities
st.markdown("### India-Based Career Opportunities")
pref_city = _safe(student.get("city"), "India")
portals = get_official_portal_links(pref_city, best["role"])
with st.container(border=True):
    st.caption(
        f"Explore verified Indian job and internship listings for **{best['role']}** across MNCs, Indian startups, private firms, and government portals (near **{pref_city}** or pan-India)."
    )
    p_cols = st.columns(4)
    for idx, portal in enumerate(portals[:4]):
        with p_cols[idx]:
            st.markdown(
                f"**{portal['name']}**\n\n*{portal['category']}* — {portal['description']}\n\n[Search Openings ↗]({portal['url']})"
            )

# CSV Export
summary_df = pd.DataFrame(
    [
        {
            "Rank": idx + 1,
            "Category": "Primary Match" if r["dept_match"] else "Cross-Department",
            "Career Role": r["role"],
            "Compatibility (%)": r["suitability_pct"],
            "Data Status": r["data_status"],
            "Required Qualifications": r["qualifications"],
            "Your Matching Skills": ", ".join(r["matching_skills"]) or "None demonstrated",
            "Skills to Improve": ", ".join(r["skills_to_improve"]) or "Core covered",
            "Relevant Industries": r["industries"],
        }
        for idx, r in enumerate(primary_roles + cross_roles)
    ]
)
st.download_button(
    label="Download Career Recommendations (CSV)",
    data=summary_df.to_csv(index=False).encode("utf-8"),
    file_name=f"skillmap_careers_{full_name.lower().replace(' ', '_')}.csv",
    mime="text/csv",
)
