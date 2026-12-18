"""Page 3: Analysis Report — Automatic individual skill analysis, gaps, and roadmap."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.assessment_engine import build_learning_roadmap, build_skill_gap_table
from utils.database import (
    get_assessment_by_id,
    get_student_assessments,
    get_student_by_id,
    list_student_certificates,
    list_student_projects,
    list_students,
)
from utils.ui import apply_custom_css, render_sidebar_branding

apply_custom_css()
render_sidebar_branding()

PINK_PRIMARY = "#DB2777"
PINK_DEEP = "#BE185D"
PINK_LIGHT = "#FFF7FB"
TEXT_CHARCOAL = "#374151"


def _render_pink_kpi(label: str, value: str | int, sub: str = "") -> None:
    sub_html = f'<div class="pink-kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="pink-kpi">
            <div class="pink-kpi-label">{label}</div>
            <div class="pink-kpi-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def _plot_skill_bars(skill_scores: list[dict]) -> go.Figure:
    df_s = pd.DataFrame(skill_scores).sort_values(by="percentage", ascending=True)
    fig = px.bar(
        df_s,
        x="percentage",
        y="skill",
        orientation="h",
        text="percentage",
        hover_data={"correct": True, "total": True, "rating_5": True},
        color_discrete_sequence=[PINK_PRIMARY],
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(
        title=dict(text="Skill-Wise Proficiency (%)", font=dict(size=15, color=TEXT_CHARCOAL)),
        height=370,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=20, r=30, t=50, b=30),
        xaxis=dict(title="Assessment Accuracy (%)", range=[0, 114], gridcolor="#FCE7F3"),
        yaxis=dict(title=""),
    )
    return fig


def _plot_skill_radar(skill_scores: list[dict]) -> go.Figure:
    cats = [s["skill"] for s in skill_scores]
    vals = [s["percentage"] for s in skill_scores]
    cats_c = [*cats, cats[0]]
    vals_c = [*vals, vals[0]]

    fig = go.Figure(
        go.Scatterpolar(
            r=vals_c,
            theta=cats_c,
            fill="toself",
            name="Proficiency (%)",
            line=dict(color=PINK_PRIMARY, width=2.5),
            fillcolor="rgba(219, 39, 119, 0.18)",
        )
    )
    fig.update_layout(
        title=dict(text="8-Skill Competency Radar", font=dict(size=15, color=TEXT_CHARCOAL)),
        height=370,
        paper_bgcolor="#FFFFFF",
        margin=dict(l=35, r=35, t=55, b=30),
        polar=dict(
            bgcolor=PINK_LIGHT,
            radialaxis=dict(visible=True, range=[0, 100], tickvals=[0, 25, 50, 75, 100]),
        ),
        showlegend=False,
    )
    return fig


def _plot_skill_gaps(gap_rows: list[dict], role_name: str) -> go.Figure:
    df_g = pd.DataFrame(gap_rows)
    sub = df_g[df_g["Role"] == role_name]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Current Level (%)",
            x=sub["Skill"],
            y=sub["Current (%)"],
            marker_color=PINK_PRIMARY,
            text=sub["Current (%)"].round(0),
            textposition="outside",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Required Level (%)",
            x=sub["Skill"],
            y=sub["Required (%)"],
            marker_color="#F9A8D4",
            text=sub["Required (%)"].round(0),
            textposition="outside",
        )
    )
    fig.update_layout(
        title=dict(text=f"Current vs Required Skill Levels — {role_name}", font=dict(size=15, color=TEXT_CHARCOAL)),
        barmode="group",
        height=360,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        margin=dict(l=20, r=20, t=55, b=30),
        yaxis=dict(title="Proficiency (%)", range=[0, 116], gridcolor="#FCE7F3"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


st.markdown(
    """
    <div class="pink-header">
        <div class="pink-header-eyebrow">SkillMap • Step 3 of 4</div>
        <h1 class="pink-header-title">Analysis Report</h1>
        <p class="pink-header-subtitle">
            Complete individual skill evaluation, strongest and weakest areas, skill gaps, and personalized roadmap.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="pink-stepper">
        <span class="pink-step pink-step-done">1. Student Profile</span>
        <span class="pink-step pink-step-done">2. Skill Assessment</span>
        <span class="pink-step pink-step-active">3. Analysis Report</span>
        <span class="pink-step">4. Career Recommendations</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Resolve Student & Assessment ---
students = list_students()
if not students:
    st.info("No student profiles saved yet. Complete Step 1 (Student Profile) and Step 2 (Skill Assessment) first.")
    if st.button("Go to Student Profile", type="primary", icon=":material/person_add:"):
        st.switch_page("pages/8_Student_Profile.py")
    st.stop()

active_student_id = st.session_state.get("active_student_id")
student_ids = [s["id"] for s in students]
if active_student_id not in student_ids:
    active_student_id = student_ids[0]
    st.session_state["active_student_id"] = active_student_id

sel_col1, sel_col2, sel_col3 = st.columns([1.6, 1.8, 1.0])
with sel_col1:
    chosen_student_id = st.selectbox(
        "Student Profile",
        options=student_ids,
        index=student_ids.index(active_student_id),
        format_func=lambda sid: next(f"{s['full_name']} ({s['email']})" for s in students if s["id"] == sid),
    )
    if chosen_student_id != st.session_state.get("active_student_id"):
        st.session_state["active_student_id"] = chosen_student_id
        st.session_state.pop("active_assessment_id", None)
        st.rerun()

student = get_student_by_id(chosen_student_id)
history = get_student_assessments(chosen_student_id)

if not history:
    st.warning(f"No saved assessment found for **{student['full_name']}** yet.")
    if st.button("Take Skill Assessment Now", type="primary", icon=":material/quiz:"):
        st.session_state["assessment_answers"] = {}
        st.session_state["assessment_q_idx"] = 0
        st.switch_page("pages/9_Skill_Assessment.py")
    st.stop()

active_aid = st.session_state.get("active_assessment_id")
history_ids = [h["id"] for h in history]
if active_aid not in history_ids:
    active_aid = history_ids[0]
    st.session_state["active_assessment_id"] = active_aid

with sel_col2:
    chosen_aid = st.selectbox(
        "Assessment Attempt",
        options=history_ids,
        index=history_ids.index(active_aid),
        format_func=lambda aid: next(
            f"{h['submitted_at']} UTC — {h['total_score']}/{h['total_questions']} ({h['percentage']}%)"
            for h in history
            if h["id"] == aid
        ),
    )
    st.session_state["active_assessment_id"] = chosen_aid

with sel_col3:
    st.markdown("<div style='height: 1.7rem;'></div>", unsafe_allow_html=True)
    if st.button("Career Matches →", type="primary", use_container_width=True):
        st.switch_page("pages/11_Career_Recommendations.py")

assessment = get_assessment_by_id(chosen_aid)
skill_scores = assessment["skill_scores"]
career_matches = assessment["career_matches"]

sorted_skills = sorted(skill_scores, key=lambda s: (-s["percentage"], s["skill"]))
max_pct = sorted_skills[0]["percentage"]
min_pct = sorted_skills[-1]["percentage"]
strongest = [s["skill"] for s in sorted_skills if s["percentage"] == max_pct]
weakest = [s["skill"] for s in sorted_skills if s["percentage"] == min_pct]
areas_to_improve = [s for s in sorted_skills if s["percentage"] < 70.0]

# --- Overall Assessment Score ---
st.markdown("### Overall Assessment Performance")
k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    _render_pink_kpi("Overall Score", f"{assessment['total_score']} / {assessment['total_questions']}", "Saved MCQ evaluation")
with k2:
    _render_pink_kpi("Accuracy", f"{assessment['percentage']}%", "Actual score percentage")
with k3:
    _render_pink_kpi("Correct Answers", assessment["correct_count"], "Verified correct")
with k4:
    _render_pink_kpi("Incorrect Answers", assessment["incorrect_count"], "Needs review")
with k5:
    _render_pink_kpi("Performance Level", assessment["performance_level"], "Tier from score")

st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

# --- Strongest & Weakest Skills ---
s1, s2 = st.columns(2)
with s1:
    st.markdown(
        f"""
        <div class="pink-card">
            <span class="pink-badge">Strongest Skills • {max_pct:.1f}%</span>
            <p style="margin:0.55rem 0 0 0; font-size:1rem; font-weight:600; color:#374151;">
                {", ".join(strongest)}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with s2:
    st.markdown(
        f"""
        <div class="pink-card">
            <span class="pink-badge">Weakest Skills • {min_pct:.1f}%</span>
            <p style="margin:0.55rem 0 0 0; font-size:1rem; font-weight:600; color:#374151;">
                {", ".join(weakest)}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- Skill Proficiency Charts ---
st.markdown("### Skill-Wise Performance & Proficiency Charts")
c_bar, c_rad = st.columns(2)
with c_bar:
    st.plotly_chart(_plot_skill_bars(skill_scores), width="stretch")
with c_rad:
    st.plotly_chart(_plot_skill_radar(skill_scores), width="stretch")

skill_df = pd.DataFrame(skill_scores).rename(
    columns={
        "skill": "Skill",
        "correct": "Correct",
        "total": "Questions",
        "percentage": "Proficiency (%)",
        "rating_5": "Score (0–5)",
    }
)
st.dataframe(skill_df, width="stretch", hide_index=True)

# --- Skill Gap Analysis ---
st.markdown("### Skill Gap Analysis (Current vs Required Levels)")
gap_rows = build_skill_gap_table(skill_scores, career_matches, top_n_roles=3)
top_roles = [m["role"] for m in career_matches[:3]]
selected_gap_role = st.selectbox("Inspect Required vs Current Skill Levels for Role", options=top_roles, index=0)
st.plotly_chart(_plot_skill_gaps(gap_rows, selected_gap_role), width="stretch")
st.dataframe(pd.DataFrame(gap_rows), width="stretch", hide_index=True)

# --- Areas Requiring Improvement & Personalized Learning Roadmap ---
st.markdown("### Areas Requiring Improvement & Personalized Learning Roadmap")
if areas_to_improve:
    imp_list = ", ".join(f"{a['skill']} ({a['percentage']}%)" for a in reversed(areas_to_improve))
    st.markdown(
        f"""
        <div class="pink-card">
            <b style="color:#BE185D;">Skills Below 70% Target Benchmark:</b> {imp_list}
        </div>
        """,
        unsafe_allow_html=True,
    )

roadmap = build_learning_roadmap(skill_scores, career_matches, top_n_roles=3)
for item in roadmap:
    st.markdown(
        f"""
        <div class="pink-card">
            <span class="pink-badge">Step {item['step']} • {item['skill']}</span>
            <span style="font-size:0.84rem; color:#6B7280; margin-left:0.5rem;">
                Current: <b>{item['current_pct']}%</b> → Target: <b>{item['target_pct']}%</b>
                • Supports: {", ".join(item['roles_impacted'])}
            </span>
            <p style="margin:0.5rem 0 0.25rem 0; color:#374151;"><b>Core Focus:</b> {item['focus']}</p>
            <p style="margin:0; color:#4B5563;"><b>Action Plan:</b> {item['recommendation']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- Supplemental Portfolio Summary (Projects & Certificates, informational only) ---
projects = list_student_projects(chosen_student_id)
certificates = list_student_certificates(chosen_student_id)
if projects or certificates:
    st.markdown("### Submitted Portfolio Attachments (Informational)")
    p_col, c_col = st.columns(2)
    with p_col:
        st.markdown(f"**Projects ({len(projects)})**")
        for p in projects:
            st.markdown(f"- **{p['title']}** — {p['description']}")
    with c_col:
        st.markdown(f"**Certificates ({len(certificates)})**")
        for cert in certificates:
            st.markdown(f"- **{cert['certificate_name']}** ({cert['issuing_organization']})")

# --- Exports & Answer Review ---
report_csv = pd.DataFrame(gap_rows).to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Analysis & Skill Gap Report (CSV)",
    data=report_csv,
    file_name=f"skillmap_analysis_{student['full_name'].strip().lower().replace(' ', '_')}.csv",
    mime="text/csv",
)

with st.expander("Review Submitted Assessment Answers"):
    ans_df = pd.DataFrame(assessment.get("answers", []))
    if not ans_df.empty:
        ans_df["Result"] = ans_df["is_correct"].map(lambda x: "Correct" if x else "Incorrect")
        st.dataframe(
            ans_df[["question_id", "skill", "difficulty", "selected_option", "correct_option", "Result"]],
            width="stretch",
            hide_index=True,
        )
