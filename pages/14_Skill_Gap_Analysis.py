"""Page 5: Skill Gap & Improvement — Personalized Skill Gap Analysis & Learning Roadmap."""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from utils.database import (
    get_assessment_by_id,
    get_roadmap_progress,
    get_student_assessments,
    get_student_by_id,
    list_student_certificates,
    list_student_projects,
    list_student_skills,
    list_students,
    upsert_roadmap_progress,
)
from utils.department_engine import (
    MULTI_DEPT_CAREERS,
    build_structured_skill_roadmap,
    detect_department_track,
    recommend_careers_for_student,
)
from utils.ui import apply_custom_css, get_theme, render_sidebar_branding

apply_custom_css()
render_sidebar_branding()
t = get_theme()

UI_STATUSES = ["Not Started", "In Progress", "Completed"]

st.markdown(
    """
    <div class="pink-header">
        <div class="pink-header-eyebrow">SkillMap • Personalized Learning Roadmap</div>
        <h1 class="pink-header-title">Your Skill Improvement Plan</h1>
        <p class="pink-header-subtitle">
            Personalized skill-gap analysis and Beginner → Intermediate → Advanced learning roadmap based on your career goals and assessment.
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
    st.info("Create and save your Student Profile first to unlock your personalized skill-gap roadmap.")
    if st.button("Go to Student Profile", type="primary", icon=":material/person_add:"):
        st.switch_page("pages/8_Student_Profile.py")
    st.stop()

assessments = get_student_assessments(student["id"])
latest = get_assessment_by_id(assessments[0]["id"]) if assessments else None
manual_skills = list_student_skills(student["id"])
projects = list_student_projects(student["id"])
certificates = list_student_certificates(student["id"])
track_key, _, _ = detect_department_track(student)

recs = recommend_careers_for_student(
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
)
ordered_roles = [r["role"] for r in recs if r.get("dept_match") or r.get("cross_eligible")]
for r_name in MULTI_DEPT_CAREERS:
    if r_name not in ordered_roles:
        ordered_roles.append(r_name)

prefill = st.session_state.pop("skill_gap_prefill_role", "")
default_role = prefill if prefill in ordered_roles else (ordered_roles[0] if ordered_roles else "Data Analyst")
default_idx = ordered_roles.index(default_role) if default_role in ordered_roles else 0

with st.container(border=True):
    c_role, c_btn = st.columns([2.2, 1.0])
    with c_role:
        selected_role = st.selectbox(
            "Career Target",
            options=ordered_roles,
            index=default_idx,
            help="Roles recommended for your department and skills appear first.",
        )
    with c_btn:
        st.markdown("<div style='height: 1.7rem;'></div>", unsafe_allow_html=True)
        if st.button("Find Matching Indian Jobs", type="primary", width="stretch", icon=":material/work:"):
            st.session_state["job_search_prefill"] = selected_role
            st.switch_page("pages/13_Jobs_Internships.py")

saved_progress = get_roadmap_progress(student["id"], "General Market", selected_role)
roadmap_data = build_structured_skill_roadmap(
    selected_role,
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
    saved_progress=saved_progress,
)
items = roadmap_data["items"]
counts = roadmap_data["counts"]

# Top KPI Cards
k1, k2, k3, k4 = st.columns(4)
for col, lbl, val, sub in [
    (k1, "Required Skills", counts["total"], f"For {selected_role}"),
    (k2, "Strong / Completed", counts["strong"] + counts["completed"], f"{counts['completed']} completed in tracker"),
    (k3, "Need Improvement", counts["need_improvement"], "Assessed below role target"),
    (k4, "Not Assessed", counts["not_assessed"], "Never treated as zero"),
]:
    with col:
        st.markdown(
            f"""
            <div class="pink-kpi">
                <div class="pink-kpi-label">{html.escape(lbl)}</div>
                <div class="pink-kpi-value">{val}</div>
                <div class="pink-kpi-sub">{html.escape(sub)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)

# Overall Learning Progress Tracker Summary
remaining_to_learn = counts["need_improvement"] + counts["not_assessed"]
total_trackable = max(counts["total"] - counts["strong"], 1)
completed_pct = min(counts["completed"] / total_trackable, 1.0)
with st.container(border=True):
    st.progress(
        completed_pct,
        text=(
            f"Learning Progress: {counts['completed']} Completed • "
            f"{counts['in_progress']} In Progress • "
            f"{max(remaining_to_learn - counts['in_progress'], 0)} Remaining"
        ),
    )

# Filter & Comparison Table
filter_choice = st.radio(
    "Filter Skills by Classification",
    options=[
        "All Relevant Skills",
        "Skills Needing Improvement",
        "Not Assessed",
        "Strong Skills",
        "Completed Learning",
    ],
    horizontal=True,
)

with st.expander("View Role Skill Comparison Table", expanded=False):
    tbl_df = pd.DataFrame(
        [
            {
                "Skill": it["skill"],
                "Classification": it["classification"],
                "Priority": it["priority"],
                "Your Score": it["level_display"],
                "Target": f"{it['required_pct']}%",
                "Gap": f"{it['gap_pct']:.0f} pts" if it["gap_pct"] is not None else "Not Assessed",
                "Progress": it["progress_status"],
            }
            for it in items
        ]
    )
    st.dataframe(tbl_df, width="stretch", hide_index=True)

filtered_items = (
    items
    if filter_choice == "All Relevant Skills"
    else [it for it in items if it["classification"] == filter_choice]
)

st.markdown("### Prioritized Learning Roadmap")
if not filtered_items:
    st.info(f"No skills currently fall under **{filter_choice}** for {selected_role}.")
else:
    for idx, it in enumerate(filtered_items):
        prio = it["priority"]
        if prio == "High Priority":
            prio_color = t["secondary"]
            prio_tag = "Priority 1 • High Priority"
        elif prio == "Medium Priority":
            prio_color = t["primary"]
            prio_tag = "Priority 2 • Medium Priority"
        elif prio == "Low Priority":
            prio_color = t["text_muted"]
            prio_tag = "Priority 3 • Low Priority"
        else:
            prio_color = t["green_text"]
            prio_tag = prio

        score_line = (
            f"Your score: {it['level_display']} &nbsp;•&nbsp; Target: {it['required_pct']}%"
            + (f" &nbsp;•&nbsp; Gap: {it['gap_pct']:.0f} pts" if it["gap_pct"] else "")
            if it["current_pct"] is not None
            else f"Status: {it['level_display']} &nbsp;•&nbsp; Role Target: {it['required_pct']}%"
        )

        with st.container(border=True):
            left, right = st.columns([2.7, 1.15])
            with left:
                st.markdown(
                    f"<span class='pink-badge'>{html.escape(prio_tag)}</span> &nbsp; "
                    f"<span class='pink-badge'>{html.escape(it['classification'])}</span>"
                    f"<h4 style='margin:0.4rem 0 0.15rem 0; color:{prio_color};'>{html.escape(it['skill'])}</h4>"
                    f"<div style='font-size:0.84rem; font-weight:600; color:var(--sm-text); margin-bottom:0.2rem;'>{score_line}</div>"
                    f"<div style='font-size:0.82rem; color:var(--sm-text-muted); margin-bottom:0.45rem;'>{html.escape(it['priority_reason'])}</div>"
                    f"<p style='margin:0 0 0.2rem 0; font-size:0.86rem; color:var(--sm-text);'><b>What it means:</b> {html.escape(it['meaning'])}</p>"
                    f"<p style='margin:0 0 0.35rem 0; font-size:0.86rem; color:var(--sm-text);'><b>Why employers need it:</b> {html.escape(it['why'])}</p>",
                    unsafe_allow_html=True,
                )

                # Beginner -> Intermediate -> Advanced Structured Roadmap
                r1, r2, r3 = st.columns(3)
                for rcol, stage_name in [(r1, "Beginner"), (r2, "Intermediate"), (r3, "Advanced")]:
                    with rcol:
                        bullets = "".join(
                            f"<li style='margin-bottom:0.15rem;'>{html.escape(step)}</li>"
                            for step in it["roadmap"].get(stage_name, [])
                        )
                        st.markdown(
                            f"""
                            <div style="background:{t['card_alt']};border:1px solid {t['pink_border']};border-radius:8px;padding:0.55rem 0.7rem;height:100%;">
                                <div style="font-size:0.75rem;font-weight:700;color:{t['primary']};text-transform:uppercase;">{stage_name}</div>
                                <ul style="margin:0.25rem 0 0 1rem;padding:0;font-size:0.8rem;color:{t['text']};">{bullets}</ul>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                st.markdown(
                    f"<div style='margin-top:0.45rem;font-size:0.84rem;color:var(--sm-text);'>"
                    f"<b>Practice activity:</b> {html.escape(it['practice'])}<br/>"
                    f"<b>Recommended mini-project:</b> {html.escape(it['mini_project'])}"
                    f"</div>",
                    unsafe_allow_html=True,
                )
                res_links = " &nbsp;•&nbsp; ".join(
                    f"[{lbl} ↗]({url})" for lbl, url in it["resources"]
                )
                st.markdown(f"**Trusted Resources:** {res_links}")

            with right:
                curr_status = it["progress_status"] if it["progress_status"] in UI_STATUSES else "Not Started"
                st_idx = UI_STATUSES.index(curr_status)
                selected_status = st.selectbox(
                    "Learning Progress",
                    options=UI_STATUSES,
                    index=st_idx,
                    key=f"sg_status_{selected_role}_{it['skill']}_{idx}",
                )

                if selected_status != curr_status:
                    if selected_status == "Completed":
                        st.info("Confirm completion of your practice activity or mini-project before marking Completed.")
                        confirmed = st.checkbox(
                            f"I completed the {it['skill']} practice / mini-project",
                            key=f"sg_confirm_{selected_role}_{it['skill']}_{idx}",
                        )
                        if st.button(
                            "Confirm Completed",
                            type="primary",
                            disabled=not confirmed,
                            key=f"sg_save_done_{selected_role}_{it['skill']}_{idx}",
                            width="stretch",
                        ):
                            upsert_roadmap_progress(
                                student_id=student["id"],
                                target_company="General Market",
                                target_role=selected_role,
                                stage="Skill Improvement",
                                item_key=it["item_key"],
                                status="Completed",
                            )
                            st.toast(f"Marked '{it['skill']}' as Completed!")
                            st.rerun()
                    else:
                        upsert_roadmap_progress(
                            student_id=student["id"],
                            target_company="General Market",
                            target_role=selected_role,
                            stage="Skill Improvement",
                            item_key=it["item_key"],
                            status=selected_status,
                        )
                        st.toast(f"Saved '{it['skill']}' as {selected_status}!")
                        st.rerun()

                if st.button("Add Project to Profile", key=f"sg_proj_{selected_role}_{it['skill']}_{idx}", width="stretch", icon=":material/add_circle:"):
                    st.switch_page("pages/8_Student_Profile.py")

st.divider()
n1, n2, n3 = st.columns(3)
with n1:
    if st.button("← Career Recommendations", width="stretch", icon=":material/business_center:"):
        st.switch_page("pages/11_Career_Recommendations.py")
with n2:
    if st.button("Update Skills / Projects in Profile", width="stretch", icon=":material/person_edit:"):
        st.switch_page("pages/8_Student_Profile.py")
with n3:
    if st.button("Find Matching Indian Jobs →", type="primary", width="stretch", icon=":material/work:"):
        st.session_state["job_search_prefill"] = selected_role
        st.switch_page("pages/13_Jobs_Internships.py")
