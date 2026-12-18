"""Page 3: Student Dashboard — Advanced Personal Skill & Career Analytics Dashboard."""

from __future__ import annotations

from datetime import datetime
import html
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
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
from utils.department_engine import (
    analyze_project_portfolio,
    build_current_vs_required_rows,
    build_next_steps_recommendations,
    detect_department_track,
    recommend_careers_for_student,
)
from utils.ui import apply_custom_css, get_theme, render_sidebar_branding

apply_custom_css()
render_sidebar_branding()

t = get_theme()
PINK_PRIMARY = t["primary"]
PINK_DEEP = t["secondary"]
PINK_MID = t["bar_mid"]
PINK_LIGHT = t["bar_light"]
PINK_SOFT = t["chart_grid"]
TEXT_CHARCOAL = t["text"]
TEXT_MUTED = t["text_muted"]
CARD_BG = t["card_bg"]
CARD_ALT = t["card_alt"]
BORDER_PINK = t["pink_border"]
HERO_GRAD = t["hero_grad"]
GREEN_TXT = t["green_text"]
GAP_TXT = t["gap_text"]


def _safe_text(value: Any, fallback: str = "") -> str:
    """Return a clean stripped string for any value, using fallback when None or blank."""
    if value is None:
        return fallback
    text = str(value).strip()
    return text if text else fallback


def _kpi_card(label: Any, value: Any, sub: Any = "", icon: str = "📊") -> None:
    st.markdown(
        f"""
        <div class="pink-kpi" style="min-height:132px;height:100%;display:flex;flex-direction:column;justify-content:space-between;">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:0.4rem;">
                <div class="pink-kpi-label" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{html.escape(_safe_text(label, "Metric"))}</div>
                <span style="font-size:0.95rem;line-height:1;">{icon}</span>
            </div>
            <div class="pink-kpi-value" style="margin:0.25rem 0;">{html.escape(_safe_text(value, "Not Available"))}</div>
            <div class="pink-kpi-sub" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;" title="{html.escape(_safe_text(sub))}">{html.escape(_safe_text(sub))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _chart_heading(title: str, subtitle: str = "") -> None:
    sub_html = f'<div style="font-size:0.8rem;color:{TEXT_MUTED};margin-top:0.15rem;">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f'<div style="margin-bottom:0.35rem;"><div style="font-size:1.02rem;font-weight:800;color:{PINK_PRIMARY};line-height:1.25;">{html.escape(title)}</div>{sub_html}</div>',
        unsafe_allow_html=True,
    )


def _insight_caption(title: Any, body: Any) -> None:
    st.markdown(
        f"""
        <div style="background:{CARD_ALT};border-left:3px solid {PINK_PRIMARY};border-radius:0 8px 8px 0;padding:0.55rem 0.8rem;margin-top:0.35rem;">
            <div style="font-size:0.82rem;font-weight:700;color:{PINK_PRIMARY};">{html.escape(_safe_text(title))}</div>
            <div style="font-size:0.82rem;color:{TEXT_CHARCOAL};margin-top:0.15rem;">{html.escape(_safe_text(body))}</div>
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
            <div class="pink-header-eyebrow">SkillMap • Student Career Analytics</div>
            <h1 class="pink-header-title">Student Dashboard</h1>
            <p class="pink-header-subtitle">Create your Student Profile and complete your assessment to unlock personalized analytics.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Create Student Profile", type="primary", icon=":material/person_add:"):
        st.switch_page("pages/8_Student_Profile.py")
    st.stop()

track_key, track_label, _ = detect_department_track(student)
assessments = get_student_assessments(student["id"])
latest = get_assessment_by_id(assessments[0]["id"]) if assessments else None
manual_skills = list_student_skills(student["id"])
projects = list_student_projects(student["id"])
certificates = list_student_certificates(student["id"])

career_recs = recommend_careers_for_student(
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
)
eligible_careers = [c for c in career_recs if c.get("dept_match") or c.get("cross_eligible")]
if not eligible_careers:
    eligible_careers = list(career_recs)
eligible_careers.sort(key=lambda c: (-c["suitability_pct"], c["role"]))

best_career = eligible_careers[0] if eligible_careers else None
viable_career_matches = [c for c in eligible_careers if c["suitability_pct"] >= 50.0]

dept_display = _safe_text(student.get("department"), track_key)
full_name_safe = _safe_text(student.get("full_name"), "Student")
first_name_safe = _safe_text(student.get("first_name")) or (full_name_safe.split()[0] if full_name_safe else "Student")
college_safe = _safe_text(student.get("college_name"), "College Not Available")
degree_safe = _safe_text(student.get("degree"), "Degree Not Available")
branch_safe = _safe_text(student.get("branch"), "Branch Not Available")
semester_safe = _safe_text(student.get("current_semester"), "N/A")
grad_year_safe = _safe_text(student.get("graduation_year"), "N/A")
today_str = datetime.now().strftime("%d %b %Y")

# --------------------------------------------------------------------------
# 1. Personalized Header
# --------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="pink-header">
        <div class="pink-header-eyebrow">SkillMap • Student Career Intelligence Dashboard • {html.escape(today_str)}</div>
        <h1 class="pink-header-title">Hello, {html.escape(first_name_safe)}! 👋</h1>
        <p class="pink-header-subtitle">
            Welcome back! Here's your personalized skill and career intelligence overview.<br/>
            <b>{html.escape(college_safe)}</b> • {html.escape(degree_safe)} — {html.escape(branch_safe)}
            ({html.escape(dept_display)}) • Semester {html.escape(semester_safe)} • Class of {html.escape(grad_year_safe)}
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# 2. Top KPI Cards (5 compact cards from real student DB records)
# --------------------------------------------------------------------------
assessed_scores = (latest.get("skill_scores") or []) if latest else []
assessed_count = len(assessed_scores)
dept_track_sub = (_safe_text(latest.get("department_track")) or track_key) if latest else "Assessment Pending"
pct_val = latest.get("percentage") if latest else None
tot_score = latest.get("total_score") if latest else None
tot_q = latest.get("total_questions") if latest else None
if pct_val is not None:
    if float(pct_val) >= 85:
        interp = "Advanced"
    elif float(pct_val) >= 70:
        interp = "Proficient"
    elif float(pct_val) >= 50:
        interp = "Developing"
    else:
        interp = "Needs Focus"
else:
    interp = _safe_text(latest.get("performance_level"), "Completed") if latest else ""

score_sub = (
    f"{tot_score if tot_score is not None else 0}/{tot_q if tot_q is not None else assessed_count} correct • {interp}"
    if latest
    else "Complete 20-MCQ test"
)

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    _kpi_card(
        "Total Skills Assessed",
        f"{assessed_count}/{assessed_count}" if latest else "0/8",
        f"+{len(manual_skills)} added in Profile" if manual_skills else dept_track_sub,
        icon="⚡",
    )
with k2:
    _kpi_card(
        "Overall Assessment Score",
        f"{pct_val}%" if pct_val is not None else ("Not Available" if latest else "Not Assessed"),
        score_sub,
        icon="📊",
    )
with k3:
    _kpi_card(
        "Total Projects",
        len(projects),
        f"{sum(1 for p in projects if _safe_text(p.get('project_link')))} with GitHub links" if projects else "None added yet",
        icon="💻",
    )
with k4:
    _kpi_card(
        "Total Certificates",
        len(certificates),
        "Verified credentials" if certificates else "None added yet",
        icon="🏅",
    )
with k5:
    _kpi_card(
        "Career Matches",
        len(viable_career_matches),
        f"Best: {_safe_text(best_career.get('role'))} ({best_career.get('suitability_pct', 0)}%)" if best_career else "Pending",
        icon="🎯",
    )

if not projects or not certificates:
    st.markdown("<div style='height: 0.45rem;'></div>", unsafe_allow_html=True)
    act_cols = st.columns([1.2, 1.2, 2.6])
    with act_cols[0]:
        if not projects and st.button("+ Add Project in Profile", key="kpi_add_proj", width="stretch"):
            st.switch_page("pages/8_Student_Profile.py")
    with act_cols[1]:
        if not certificates and st.button("+ Add Certificate in Profile", key="kpi_add_cert", width="stretch"):
            st.switch_page("pages/8_Student_Profile.py")

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

if not latest:
    with st.container(border=True):
        st.info(
            f"Complete your **{track_label}** (20 questions) to unlock all 6 interactive analytics charts, skill distributions, and role-gap comparisons."
        )
        if st.button("Start Skill Assessment Now", type="primary", icon=":material/quiz:"):
            st.session_state["assessment_answers"] = {}
            st.session_state["assessment_q_idx"] = 0
            st.switch_page("pages/9_Skill_Assessment.py")

# Prepare analytics data from real DB records
sorted_skills_desc = sorted(assessed_scores, key=lambda x: (-x["percentage"], x["skill"])) if assessed_scores else []
target_role_name = best_career["role"] if best_career else "Data Analyst"
gap_rows = build_current_vs_required_rows(
    target_role_name,
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
)
portfolio_stats = analyze_project_portfolio(projects)

# --------------------------------------------------------------------------
# 3. Six Different Interactive Analytics Graphs (3 Rows x 2 Columns)
# --------------------------------------------------------------------------
if latest and assessed_scores:
    # ROW 1: Graph 1 (Horizontal Tiered Bar) + Graph 2 (Lollipop Role Comparison)
    r1_c1, r1_c2 = st.columns(2)

    with r1_c1:
        with st.container(border=True):
            _chart_heading("1. Skill Proficiency Breakdown", "Actual assessment score by subject")
            df_bar = pd.DataFrame(assessed_scores).copy()
            df_bar["Tier"] = df_bar["percentage"].apply(
                lambda p: "Strong (>=75%)" if p >= 75 else ("Intermediate (50–74%)" if p >= 50 else "Needs Work (<50%)")
            )
            df_bar = df_bar.sort_values(by="percentage", ascending=True)
            fig1 = px.bar(
                df_bar,
                x="percentage",
                y="skill",
                color="Tier",
                orientation="h",
                text="percentage",
                color_discrete_map={
                    "Strong (>=75%)": PINK_PRIMARY,
                    "Intermediate (50–74%)": PINK_MID,
                    "Needs Work (<50%)": PINK_LIGHT,
                },
                custom_data=["correct", "total"],
            )
            fig1.update_traces(
                texttemplate="%{text:.0f}%",
                textposition="outside",
                textfont=dict(size=12, color=TEXT_CHARCOAL),
                hovertemplate="<b>%{y}</b><br>Score: %{x:.1f}% (%{customdata[0]}/%{customdata[1]} correct)<extra></extra>",
            )
            fig1.update_layout(
                height=360,
                paper_bgcolor=CARD_BG,
                plot_bgcolor=CARD_BG,
                font=dict(color=TEXT_CHARCOAL, size=12),
                margin=dict(l=10, r=45, t=15, b=65),
                xaxis=dict(title="Score (%)", range=[0, 118], gridcolor=PINK_SOFT, tickfont=dict(size=11)),
                yaxis=dict(title="", tickfont=dict(size=12)),
                legend=dict(orientation="h", yanchor="top", y=-0.20, xanchor="center", x=0.5, title=None, font=dict(size=11)),
            )
            st.plotly_chart(fig1, width="stretch")
            top_sk = sorted_skills_desc[0]
            low_sk = sorted_skills_desc[-1]
            _insight_caption(
                "What this chart shows",
                f"Compares your actual score in each assessed subject. Strongest: {top_sk['skill']} ({top_sk['percentage']:.0f}%); lowest: {low_sk['skill']} ({low_sk['percentage']:.0f}%).",
            )

    with r1_c2:
        with st.container(border=True):
            _chart_heading("2. Career Match Ranking (Top 5)", "Sorted highest to lowest compatibility")
            top_roles_chart = list(reversed(eligible_careers[:5]))
            roles_y = [r["role"] for r in top_roles_chart]
            vals_x = [r["suitability_pct"] for r in top_roles_chart]
            bar_colors = [PINK_PRIMARY if (best_career and r == best_career["role"]) else PINK_MID for r in roles_y]
            fig2 = go.Figure(
                go.Bar(
                    x=vals_x,
                    y=roles_y,
                    orientation="h",
                    marker=dict(color=bar_colors, line=dict(color="#FFFFFF", width=1)),
                    text=[f"{v:.1f}% ★" if (best_career and r == best_career["role"]) else f"{v:.1f}%" for r, v in zip(roles_y, vals_x)],
                    textposition="outside",
                    textfont=dict(size=12, color=TEXT_CHARCOAL),
                    hovertemplate="<b>%{y}</b><br>Career Match: %{x:.1f}%<extra></extra>",
                )
            )
            fig2.update_layout(
                height=360,
                paper_bgcolor=CARD_BG,
                plot_bgcolor=CARD_BG,
                font=dict(color=TEXT_CHARCOAL, size=12),
                margin=dict(l=10, r=60, t=15, b=45),
                xaxis=dict(title="Compatibility (%)", range=[0, 118], gridcolor=PINK_SOFT, tickfont=dict(size=11)),
                yaxis=dict(title="", categoryorder="array", categoryarray=roles_y, tickfont=dict(size=12)),
                showlegend=False,
            )
            st.plotly_chart(fig2, width="stretch")
            _insight_caption(
                f"Your Best Career Match: {best_career['role']} ({best_career['suitability_pct']}%)" if best_career else "Career Compatibility",
                best_career["why_suits"] if best_career else "Calculated from department alignment, assessed skills, and portfolio.",
            )

    # ROW 2: Graph 3 (Donut Chart) + Graph 4 (Grouped Bar: Current vs Required)
    r2_c1, r2_c2 = st.columns(2)

    with r2_c1:
        with st.container(border=True):
            _chart_heading("3. Skill Distribution by Proficiency Tier", "Balance across Beginner, Intermediate & Advanced")
            adv_n = sum(1 for s in assessed_scores if s["percentage"] >= 75)
            int_n = sum(1 for s in assessed_scores if 50 <= s["percentage"] < 75)
            beg_n = sum(1 for s in assessed_scores if s["percentage"] < 50)
            donut_df = pd.DataFrame(
                [
                    {"Level": "Advanced (75–100%)", "Count": adv_n},
                    {"Level": "Intermediate (50–74%)", "Count": int_n},
                    {"Level": "Beginner (<50%)", "Count": beg_n},
                ]
            )
            donut_df = donut_df[donut_df["Count"] > 0]
            fig3 = px.pie(
                donut_df,
                names="Level",
                values="Count",
                hole=0.58,
                color="Level",
                color_discrete_map={
                    "Advanced (75–100%)": PINK_DEEP,
                    "Intermediate (50–74%)": PINK_PRIMARY,
                    "Beginner (<50%)": PINK_LIGHT,
                },
            )
            fig3.update_traces(
                textinfo="value+percent",
                hovertemplate="<b>%{label}</b><br>Skills: %{value} (%{percent})<extra></extra>",
            )
            fig3.add_annotation(
                text=f"<b>{assessed_count}</b><br>Assessed",
                x=0.5,
                y=0.5,
                font=dict(size=14, color=PINK_DEEP),
                showarrow=False,
            )
            fig3.update_layout(
                height=330,
                paper_bgcolor=CARD_BG,
                font=dict(color=TEXT_CHARCOAL, size=12),
                margin=dict(l=15, r=15, t=15, b=45),
                legend=dict(orientation="h", yanchor="top", y=-0.08, xanchor="center", x=0.5, font=dict(size=11)),
            )
            st.plotly_chart(fig3, width="stretch")
            _insight_caption(
                "Proficiency balance",
                f"Out of {assessed_count} assessed subjects: {adv_n} Advanced (>=75%), {int_n} Intermediate (50–74%), and {beg_n} Beginner (<50%).",
            )

    with r2_c2:
        with st.container(border=True):
            # Allow comparing against Top 3 roles while defaulting to Best Career
            top3_names = [r["role"] for r in eligible_careers[:3]] or ["Data Analyst"]
            selected_comp_role = st.selectbox(
                "Target Role for Skill Comparison",
                options=top3_names,
                index=0,
                key="dash_comp_role",
            )
            comp_rows = build_current_vs_required_rows(
                selected_comp_role,
                student=student,
                assessment=latest,
                manual_skills=manual_skills,
                projects=projects,
                certificates=certificates,
            )
            disp_rows = comp_rows[:7]
            fig4 = go.Figure(
                data=[
                    go.Bar(
                        name="Current Level (Assessed)",
                        x=[r["skill"] for r in disp_rows],
                        y=[r["current_pct"] if r["status"] == "Assessed" else None for r in disp_rows],
                        marker_color=PINK_PRIMARY,
                        text=[r["current_display"] if r["status"] == "Assessed" else "Not Assessed" for r in disp_rows],
                        textposition="outside",
                        customdata=[[r["status"], r["gap_pct"]] for r in disp_rows],
                        hovertemplate="<b>%{x}</b><br>Current: %{text} (%{customdata[0]})<br>Gap: %{customdata[1]:.0f} pts<extra></extra>",
                    ),
                    go.Bar(
                        name="Required Level",
                        x=[r["skill"] for r in disp_rows],
                        y=[r["required_pct"] for r in disp_rows],
                        marker_color=PINK_LIGHT,
                        marker_line=dict(color=PINK_DEEP, width=1),
                        text=[f"{r['required_pct']:.0f}%" for r in disp_rows],
                        textposition="outside",
                        hovertemplate="<b>%{x}</b><br>Role Benchmark: %{y:.0f}%<extra></extra>",
                    ),
                ]
            )
            _chart_heading(f"4. Current vs Required Skills ({selected_comp_role})", "Your assessed level vs target role benchmark")
            fig4.update_layout(
                barmode="group",
                height=300,
                paper_bgcolor=CARD_BG,
                plot_bgcolor=CARD_BG,
                font=dict(color=TEXT_CHARCOAL, size=12),
                margin=dict(l=15, r=15, t=15, b=60),
                yaxis=dict(title="Proficiency (%)", range=[0, 118], gridcolor=PINK_SOFT),
                xaxis=dict(title="", tickangle=-18),
                legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5, font=dict(size=11)),
            )
            st.plotly_chart(fig4, width="stretch")
            biggest_gap = next((r for r in comp_rows if r["gap_pct"] > 0), None)
            _insight_caption(
                "Current vs Target benchmark",
                (
                    f"Largest gap for {selected_comp_role}: {biggest_gap['skill']} ({biggest_gap['current_display']} vs {biggest_gap['required_pct']:.0f}% required)."
                    if biggest_gap
                    else f"Your assessed scores meet or exceed all listed targets for {selected_comp_role}."
                ),
            )

    # ROW 3: Graph 5 (Radar / Spider Chart) + Graph 6 (Project Portfolio Treemap)
    r3_c1, r3_c2 = st.columns(2)

    with r3_c1:
        with st.container(border=True):
            radar_skills = [s["skill"] for s in assessed_scores]
            radar_vals = [float(s["percentage"]) for s in assessed_scores]
            radar_closed_theta = radar_skills + [radar_skills[0]]
            radar_closed_r = radar_vals + [radar_vals[0]]
            benchmark_r = [70.0] * len(radar_closed_theta)

            fig5 = go.Figure()
            fig5.add_trace(
                go.Scatterpolar(
                    r=benchmark_r,
                    theta=radar_closed_theta,
                    mode="lines",
                    name="Readiness Target (70%)",
                    line=dict(color="#9CA3AF", dash="dot", width=1.5),
                    hovertemplate="%{theta}: 70% Readiness Benchmark<extra></extra>",
                )
            )
            fig5.add_trace(
                go.Scatterpolar(
                    r=radar_closed_r,
                    theta=radar_closed_theta,
                    fill="toself",
                    fillcolor="rgba(194, 65, 93, 0.22)",
                    line=dict(color=PINK_PRIMARY, width=2.5),
                    marker=dict(size=7, color=PINK_DEEP),
                    name="Your Proficiency",
                    hovertemplate="<b>%{theta}</b><br>Score: %{r:.1f}%<extra></extra>",
                )
            )
            fig5.update_layout(
                title=dict(text="5. Technical Skill Balance Radar", font=dict(size=15, color=TEXT_CHARCOAL)),
                polar=dict(
                    bgcolor=CARD_BG,
                    radialaxis=dict(visible=True, range=[0, 100], ticksuffix="%", gridcolor=PINK_SOFT, tickfont=dict(color=TEXT_MUTED)),
                    angularaxis=dict(gridcolor=PINK_SOFT, tickfont=dict(color=TEXT_CHARCOAL)),
                ),
                height=345,
                paper_bgcolor=CARD_BG,
                font=dict(color=TEXT_CHARCOAL),
                margin=dict(l=40, r=40, t=55, b=25),
                legend=dict(orientation="h", yanchor="bottom", y=-0.12, xanchor="center", x=0.5, font=dict(size=11)),
            )
            st.plotly_chart(fig5, width="stretch")
            above_70 = sum(1 for v in radar_vals if v >= 70.0)
            _insight_caption(
                "Skill balance shape",
                f"{above_70} of {len(radar_vals)} assessed areas reach the 70% benchmark ring. Areas dipping inside the dashed ring need focused revision.",
            )

    with r3_c2:
        with st.container(border=True):
            st.markdown(f"<div style='font-size:15px;font-weight:700;color:{TEXT_CHARCOAL};margin-bottom:0.35rem;'>6. Project Portfolio Analysis</div>", unsafe_allow_html=True)
            if projects and portfolio_stats["treemap_rows"]:
                df_tree = pd.DataFrame(portfolio_stats["treemap_rows"])
                fig6 = px.treemap(
                    df_tree,
                    path=["category", "technology", "project"],
                    values="count",
                    color="category",
                    color_discrete_sequence=[PINK_DEEP, PINK_PRIMARY, PINK_MID, "#E8B9C6", "#806D73"],
                )
                fig6.update_traces(
                    hovertemplate="<b>%{label}</b><br>Projects: %{value}<extra></extra>",
                    textinfo="label+value",
                )
                fig6.update_layout(
                    height=280,
                    paper_bgcolor=CARD_BG,
                    font=dict(color=TEXT_CHARCOAL),
                    margin=dict(l=8, r=8, t=12, b=8),
                )
                st.plotly_chart(fig6, width="stretch")
                p_badges = (
                    f"Projects: <b>{portfolio_stats['total']}</b> &nbsp;|&nbsp; "
                    f"Technologies: <b>{portfolio_stats['unique_tech_count']}</b> &nbsp;|&nbsp; "
                    f"GitHub/Repo Links: <b>{portfolio_stats['with_github']}</b> &nbsp;|&nbsp; "
                    f"Live Demos: <b>{portfolio_stats['with_live']}</b>"
                )
                st.markdown(f"<div style='font-size:0.84rem;color:{TEXT_CHARCOAL};padding:0.2rem 0;'>{p_badges}</div>", unsafe_allow_html=True)
                top_tech = portfolio_stats["tech_counts"][0][0] if portfolio_stats["tech_counts"] else "General"
                _insight_caption(
                    "Portfolio coverage",
                    f"Your {portfolio_stats['total']} project(s) emphasize {top_tech} ({portfolio_stats['with_github']} repo links, {portfolio_stats['with_live']} live demos).",
                )
            else:
                st.info("No projects added yet. Add your academic or personal projects in Student Profile to visualize technologies, categories, and link readiness.")
                if st.button("Add Project in Student Profile", key="dash_add_proj", icon=":material/add_circle:"):
                    st.switch_page("pages/8_Student_Profile.py")
                _insight_caption(
                    "Why projects matter",
                    "Real projects verify practical skill application to recruiters beyond MCQ scores.",
                )

    # Strong Skills vs Developing vs Skills to Improve (strictly from assessed subjects)
    st.markdown("### Strong Skills vs Skills to Improve")
    strong_list = [s for s in sorted_skills_desc if float(s["percentage"]) >= 70.0]
    dev_list = [s for s in sorted_skills_desc if 50.0 <= float(s["percentage"]) < 70.0]
    weak_list = [s for s in sorted_skills_desc if float(s["percentage"]) < 50.0]
    s_c1, s_c2, s_c3 = st.columns(3)
    with s_c1:
        with st.container(border=True):
            st.markdown(f"**Strong (>= 70%) — {len(strong_list)}**")
            if strong_list:
                for s in strong_list:
                    st.markdown(f"- **{s['skill']}**: {s['percentage']:.0f}% ({s['correct']}/{s['total']})")
            else:
                st.caption("No assessed subjects >= 70% yet.")
    with s_c2:
        with st.container(border=True):
            st.markdown(f"**Developing (50%–69%) — {len(dev_list)}**")
            if dev_list:
                for s in dev_list:
                    st.markdown(f"- **{s['skill']}**: {s['percentage']:.0f}% ({s['correct']}/{s['total']})")
            else:
                st.caption("No assessed subjects in 50%–69%.")
    with s_c3:
        with st.container(border=True):
            st.markdown(f"**Needs Improvement (< 50%) — {len(weak_list)}**")
            if weak_list:
                for s in weak_list:
                    st.markdown(f"- **{s['skill']}**: {s['percentage']:.0f}% ({s['correct']}/{s['total']})")
            else:
                st.caption("No assessed subjects below 50%.")

# --------------------------------------------------------------------------
# 4. Best Career Role Analysis ("Which Career Is Best For You?")
# --------------------------------------------------------------------------
st.markdown("### Which Career Is Best For You?")
top3 = eligible_careers[:3]
if top3:
    c_cols = st.columns(3)
    for idx, (col, rec) in enumerate(zip(c_cols, top3)):
        with col:
            border_style = f"2px solid {PINK_PRIMARY}" if idx == 0 else f"1px solid {BORDER_PINK}"
            bg_tint = HERO_GRAD if idx == 0 else CARD_BG
            badge = "★ Your Best Career Match" if idx == 0 else f"#{idx + 1} Career Option"
            st.markdown(
                f"""
                <div style="background:{bg_tint};border:{border_style};border-radius:12px;padding:1rem 1.1rem;min-height:275px;">
                    <div style="font-size:0.75rem;font-weight:700;color:{PINK_PRIMARY};text-transform:uppercase;letter-spacing:0.04em;">{badge}</div>
                    <div style="font-size:1.15rem;font-weight:700;color:{TEXT_CHARCOAL};margin:0.2rem 0;">{html.escape(_safe_text(rec.get('role'), 'Career Role'))} — {rec.get('suitability_pct', 0):.0f}% Match</div>
                    <div style="font-size:0.84rem;color:{TEXT_CHARCOAL};margin-bottom:0.55rem;">{html.escape(_safe_text(rec.get('why_suits')))}</div>
                    <div style="font-size:0.8rem;color:{GREEN_TXT};margin-bottom:0.35rem;"><b>Matching:</b> {html.escape(', '.join((rec.get('matching_skills') or [])[:4]) or 'Transferable aptitude')}</div>
                    <div style="font-size:0.8rem;color:{GAP_TXT};margin-bottom:0.35rem;"><b>To Improve / Missing:</b> {html.escape(', '.join((rec.get('skills_to_improve') or [])[:4]) or 'All baseline skills covered')}</div>
                    <div style="font-size:0.78rem;color:{TEXT_MUTED};"><b>Required Skills:</b> {html.escape(', '.join(rec.get('required_skills') or []))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# 5. Skill Gap Insights ("Skills You Need to Improve")
# --------------------------------------------------------------------------
st.markdown("### Skills You Need to Improve")
gap_focus_rows = [r for r in gap_rows if r["gap_pct"] > 0]
with st.container(border=True):
    st.caption(f"Comparing your current skills against target requirements for your best matching role: **{target_role_name}**.")
    if gap_rows:
        df_gap = pd.DataFrame(
            [
                {
                    "Skill Name": r["skill"],
                    "Current Proficiency": r["current_display"],
                    "Required Proficiency": f"{r['required_pct']:.0f}%",
                    "Gap (%)": f"{r['gap_pct']:.0f} pts" if r["gap_pct"] > 0 else "0 pts (On Track)",
                    "Suggested Improvement Action": r["action"],
                }
                for r in gap_rows
            ]
        )
        st.dataframe(df_gap, width="stretch", hide_index=True)
    if not gap_focus_rows and latest:
        st.success(f"Excellent readiness! Your assessed skills already meet all baseline benchmarks for {target_role_name}.")

# --------------------------------------------------------------------------
# 6. Projects & Certificates (Live Synced from Student Profile)
# --------------------------------------------------------------------------
st.markdown("### Projects & Certificates Portfolio")
pc1, pc2 = st.columns(2)

with pc1:
    with st.container(border=True):
        st.markdown(f"**My Projects ({len(projects)})**")
        if projects:
            for p in projects:
                links_html = []
                proj_link = _safe_text(p.get("project_link"))
                live_link = _safe_text(p.get("live_link"))
                if proj_link:
                    links_html.append(f"<a href='{html.escape(proj_link)}' target='_blank' style='color:{PINK_PRIMARY};font-weight:600;'>GitHub / Project Link ↗</a>")
                if live_link:
                    links_html.append(f"<a href='{html.escape(live_link)}' target='_blank' style='color:{PINK_DEEP};font-weight:600;'>Live Demo ↗</a>")
                links_str = f" &nbsp;•&nbsp; ".join(links_html) if links_html else f"<span style='color:{TEXT_MUTED};'>No links attached</span>"
                st.markdown(
                    f"""
                    <div style="border:1px solid {BORDER_PINK};border-radius:10px;padding:0.7rem 0.85rem;margin-bottom:0.55rem;background:{CARD_ALT};">
                        <div style="font-weight:700;color:{TEXT_CHARCOAL};">{html.escape(_safe_text(p.get('title'), 'Untitled Project'))}</div>
                        <div style="font-size:0.82rem;color:{TEXT_CHARCOAL};margin:0.2rem 0;">{html.escape(_safe_text(p.get('description'), 'No description provided.'))}</div>
                        <div style="font-size:0.78rem;color:{TEXT_MUTED};"><b>Technologies:</b> {html.escape(_safe_text(p.get('technologies'), 'Not specified'))}</div>
                        <div style="font-size:0.8rem;margin-top:0.25rem;">{links_str}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No projects saved yet. Add projects in Student Profile to showcase hands-on work.")
            if st.button("Add Project", key="card_add_proj", icon=":material/add_circle:"):
                st.switch_page("pages/8_Student_Profile.py")

with pc2:
    with st.container(border=True):
        st.markdown(f"**My Certificates ({len(certificates)})**")
        if certificates:
            for c in certificates:
                ver_link = _safe_text(c.get("certificate_link"))
                link_part = (
                    f"<a href='{html.escape(ver_link)}' target='_blank' style='color:{PINK_PRIMARY};font-weight:600;'>Verify Certificate ↗</a>"
                    if ver_link
                    else (f"<span style='color:{TEXT_MUTED};'>Uploaded file attached</span>" if _safe_text(c.get("file_path")) else f"<span style='color:{TEXT_MUTED};'>No verification link</span>")
                )
                issue_dt = _safe_text(c.get("issue_date"))
                date_part = f" • {html.escape(issue_dt)}" if issue_dt else ""
                st.markdown(
                    f"""
                    <div style="border:1px solid {BORDER_PINK};border-radius:10px;padding:0.7rem 0.85rem;margin-bottom:0.55rem;background:{CARD_ALT};">
                        <div style="font-weight:700;color:{TEXT_CHARCOAL};">{html.escape(_safe_text(c.get('certificate_name'), 'Certificate'))}</div>
                        <div style="font-size:0.82rem;color:{TEXT_CHARCOAL};margin:0.2rem 0;">Issued by <b>{html.escape(_safe_text(c.get('issuing_organization'), 'Issuer Not Specified'))}</b>{date_part}</div>
                        <div style="font-size:0.8rem;">{link_part}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No certificates added yet. Add course or hackathon certificates in Student Profile.")
            if st.button("Add Certificate", key="card_add_cert", icon=":material/add_circle:"):
                st.switch_page("pages/8_Student_Profile.py")

# --------------------------------------------------------------------------
# 7. Personalized Recommendations ("Your Next Steps")
# --------------------------------------------------------------------------
st.markdown("### Your Next Steps")
next_steps = build_next_steps_recommendations(
    student=student,
    assessment=latest,
    best_career=best_career,
    gap_rows=gap_rows,
    projects=projects,
    certificates=certificates,
)
step_cols = st.columns(min(len(next_steps), 3) if next_steps else 1)
for idx, step in enumerate(next_steps):
    with step_cols[idx % len(step_cols)]:
        st.markdown(
            f"""
            <div class="pink-card" style="padding:0.85rem 1rem;margin-bottom:0.65rem;">
                <div style="font-size:0.75rem;font-weight:700;color:{PINK_PRIMARY};text-transform:uppercase;">{html.escape(_safe_text(step.get('priority'), 'Next Step'))}</div>
                <div style="font-size:0.96rem;font-weight:700;color:{TEXT_CHARCOAL};margin:0.15rem 0 0.3rem 0;">{html.escape(_safe_text(step.get('title')))}</div>
                <div style="font-size:0.83rem;color:{TEXT_CHARCOAL};">{html.escape(_safe_text(step.get('detail')))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("### Quick Actions")
q1, q2, q3, q4 = st.columns(4)
with q1:
    if st.button("View All Skills", width="stretch", icon=":material/psychology:"):
        st.switch_page("pages/8_Student_Profile.py")
with q2:
    if st.button("Add Project", width="stretch", icon=":material/folder_open:"):
        st.switch_page("pages/8_Student_Profile.py")
with q3:
    if st.button("Add Certificate", width="stretch", icon=":material/workspace_premium:"):
        st.switch_page("pages/8_Student_Profile.py")
with q4:
    if st.button("Explore Career Recommendations", width="stretch", icon=":material/work:"):
        st.switch_page("pages/11_Career_Recommendations.py")

q5, q6, q7 = st.columns(3)
with q5:
    if st.button("Improve Skills", width="stretch", icon=":material/trending_up:"):
        st.switch_page("pages/14_Skill_Gap_Analysis.py")
with q6:
    if st.button("Find Jobs & Internships", width="stretch", icon=":material/travel_explore:"):
        st.switch_page("pages/13_Jobs_Internships.py")
with q7:
    if st.button("Download Final Student Report", type="primary", width="stretch", icon=":material/description:"):
        st.switch_page("pages/15_Final_Student_Report.py")
