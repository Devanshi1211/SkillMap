"""Page 6: Jobs & Internships — Top 10 Personalized India-Eligible Opportunities."""

from __future__ import annotations

import html
from typing import Any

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
)
from utils.department_engine import recommend_careers_for_student
from utils.job_portal import fetch_live_public_jobs, recommend_live_jobs_and_internships
from utils.ui import apply_custom_css, get_theme, render_sidebar_branding

apply_custom_css()
render_sidebar_branding()
t = get_theme()

_PRIMARY = t["primary"]
_SECONDARY = t["secondary"]
_ROSE = t["rose"]
_PALE_BLUSH = t["pale_blush"]
_BLUSH = t["blush"]
_CHAMPAGNE = t["champagne"]
_BG = t["bg"]
_CARD = t["card_bg"]
_TEXT = t["text"]
_MUTED = t["text_muted"]
_BORDER = t["border"]

st.markdown(
    f"""
    <style>
    .gj-hero {{
        background: linear-gradient(135deg, #FFFFFF 0%, {_PALE_BLUSH} 100%);
        border: 1px solid {_BORDER};
        border-left: 5px solid {_PRIMARY};
        border-radius: 16px;
        padding: 1.35rem 1.65rem;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.5rem;
        box-shadow: 0 3px 14px rgba(99, 44, 67, 0.05);
    }}
    .gj-eyebrow {{
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: {_ROSE};
        margin-bottom: 0.3rem;
    }}
    .gj-title {{
        font-size: 1.85rem;
        font-weight: 800;
        color: {_PRIMARY};
        line-height: 1.15;
        margin: 0 0 0.35rem 0;
    }}
    .gj-sub {{
        font-size: 0.94rem;
        color: {_MUTED};
        margin: 0;
        max-width: 620px;
    }}
    .gj-kpi {{
        background: {_CARD};
        border: 1px solid {_BORDER};
        border-top: 3px solid {_PRIMARY};
        border-radius: 14px;
        padding: 0.9rem 1.1rem;
        min-height: 102px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 2px 8px rgba(99, 44, 67, 0.04);
    }}
    .gj-kpi-val {{
        font-size: 1.55rem;
        font-weight: 800;
        color: {_PRIMARY};
        line-height: 1.1;
    }}
    .gj-kpi-lbl {{
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: {_MUTED};
    }}
    .gj-meta-row {{
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
        margin: 0.45rem 0 0.25rem 0;
    }}
    .gj-chip {{
        background: {_BG};
        border: 1px solid {_BORDER};
        color: {_TEXT};
        border-radius: 999px;
        padding: 0.18rem 0.65rem;
        font-size: 0.77rem;
        font-weight: 600;
    }}
    @media (max-width: 768px) {{
        .gj-hero {{
            flex-direction: column;
            align-items: flex-start;
            padding: 1.1rem;
        }}
        .gj-hero-art {{
            display: none;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

_SYMBOL_PALETTE: list[tuple[str, str]] = [
    (_PRIMARY, "#FFFFFF"),
    (_ROSE, "#FFFFFF"),
    (_PALE_BLUSH, _PRIMARY),
    (_SECONDARY, "#FFFFFF"),
]


@st.cache_data(ttl=900, show_spinner=False)
def _cached_india_live_jobs():
    return fetch_live_public_jobs(limit_per_source=45)


# Hero Banner
st.markdown(
    f"""
    <div class="gj-hero">
        <div>
            <div class="gj-eyebrow">Top 10 Personalized Opportunities • India Eligible</div>
            <h1 class="gj-title">Jobs &amp; Internships 🚀</h1>
            <p class="gj-sub">Top 10 verified full-time jobs and internships from reputed employers matched to your skills, assessment, projects, and career goals.</p>
        </div>
        <div class="gj-hero-art" aria-hidden="true">
            <svg width="150" height="98" viewBox="0 0 160 106" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect x="12" y="24" width="96" height="66" rx="12" fill="#FFFFFF" stroke="{_BORDER}" stroke-width="2"/>
                <rect x="42" y="14" width="36" height="14" rx="5" fill="{_PALE_BLUSH}" stroke="{_PRIMARY}" stroke-width="2"/>
                <rect x="12" y="46" width="96" height="6" fill="{_PALE_BLUSH}"/>
                <rect x="52" y="43" width="16" height="12" rx="4" fill="{_PRIMARY}"/>
                <rect x="86" y="34" width="60" height="58" rx="10" fill="#FFFFFF" stroke="{_PRIMARY}" stroke-width="2"/>
                <circle cx="104" cy="52" r="7" fill="{_PALE_BLUSH}" stroke="{_PRIMARY}" stroke-width="1.8"/>
                <rect x="116" y="48" width="20" height="4" rx="2" fill="{_PRIMARY}"/>
                <rect x="116" y="55" width="14" height="3" rx="1.5" fill="{_MUTED}"/>
                <rect x="96" y="68" width="40" height="4" rx="2" fill="{_PALE_BLUSH}"/>
                <rect x="96" y="77" width="30" height="4" rx="2" fill="{_ROSE}"/>
                <circle cx="142" cy="22" r="10" fill="{_CHAMPAGNE}"/>
                <path d="M138 22L141 25L147 19" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Active Student Profile
students = list_students()
active_student_id = st.session_state.get("active_student_id")
if active_student_id is None and students:
    active_student_id = students[0]["id"]
    st.session_state["active_student_id"] = active_student_id

student = get_student_by_id(active_student_id) if active_student_id is not None else None
if student is None:
    with st.container(border=True):
        st.info("Please create and save your Student Profile first to unlock personalized Top 10 job and internship recommendations.")
        if st.button("Go to Student Profile", type="primary", icon=":material/person_add:"):
            st.switch_page("pages/8_Student_Profile.py")
    st.stop()

assessments = get_student_assessments(student["id"])
latest = get_assessment_by_id(assessments[0]["id"]) if assessments else None
manual_skills = list_student_skills(student["id"])
projects = list_student_projects(student["id"])
certificates = list_student_certificates(student["id"])

if latest is None and not manual_skills and not projects and not certificates:
    with st.container(border=True):
        st.info(
            f"Hi **{student['full_name']}**, your profile is saved, but we need your Skill Assessment or Projects/Skills "
            "to personalize job and internship recommendations for you."
        )
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Take Skill Assessment", type="primary", width="stretch", icon=":material/quiz:"):
                st.session_state["assessment_answers"] = {}
                st.session_state["assessment_q_idx"] = 0
                st.switch_page("pages/9_Skill_Assessment.py")
        with b2:
            if st.button("Add Skills / Projects in Profile", width="stretch", icon=":material/person_edit:"):
                st.switch_page("pages/8_Student_Profile.py")
    st.stop()

career_recs = recommend_careers_for_student(
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
)
best_role = career_recs[0]["role"] if career_recs else "Data Analyst"
roadmap_progress = get_roadmap_progress(student["id"], "General Market", best_role)

live_jobs, feed_meta = _cached_india_live_jobs()

results = recommend_live_jobs_and_internships(
    live_jobs=live_jobs,
    student=student,
    assessment=latest,
    manual_skills=manual_skills,
    projects=projects,
    certificates=certificates,
    career_recs=career_recs,
    roadmap_progress=roadmap_progress,
    max_per_section=10,
)

top10_pool: list[dict[str, Any]] = results.get("top_10_opportunities") or sorted(
    [*results["recommended_jobs"], *results["recommended_internships"]],
    key=lambda x: (-x["score"], x["company"]),
)[:10]

# Refresh & Verified IST Bar
r_left, r_right = st.columns([3.5, 1.0], vertical_alignment="center")
with r_left:
    st.caption(
        f"Personalized for **{student['full_name']}** ({student.get('department') or student.get('branch') or 'Student'}) • "
        f"Last verified: {feed_meta.get('fetched_at', 'Recent')}"
    )
with r_right:
    if st.button("Refresh Vacancies", width="stretch", icon=":material/refresh:"):
        _cached_india_live_jobs.clear()
        st.rerun()

# Simple Filters
with st.container(border=True):
    f1, f2, f3, f4, f5 = st.columns([1.2, 1.5, 1.1, 1.0, 1.1])
    with f1:
        opp_filter = st.selectbox("Opportunity Type", ["All Opportunities", "Jobs", "Internships"], key="ji_type_filter")
    with f2:
        search_q = st.text_input("Company or Job Role", placeholder="e.g., Databricks, AI, Analyst...", key="ji_search_q").strip().lower()
    with f3:
        loc_opts = ["All Locations"] + sorted({str(x.get("location") or "India") for x in top10_pool})
        loc_filter = st.selectbox("Location", loc_opts, key="ji_loc_filter")
    with f4:
        mode_opts = ["All Modes"] + sorted({str(x.get("work_mode") or "Remote") for x in top10_pool})
        mode_filter = st.selectbox("Work Mode", mode_opts, key="ji_mode_filter")
    with f5:
        exp_opts = ["All Levels"] + sorted({str(x.get("experience_level") or "Entry Level") for x in top10_pool})
        exp_filter = st.selectbox("Experience Level", exp_opts, key="ji_exp_filter")

filtered_opps: list[dict[str, Any]] = []
for item in top10_pool:
    is_intern = item.get("employment_type") == "Internship"
    if opp_filter == "Jobs" and is_intern:
        continue
    if opp_filter == "Internships" and not is_intern:
        continue
    if search_q and search_q not in item["company"].lower() and search_q not in item["role"].lower():
        continue
    if loc_filter != "All Locations" and item.get("location") != loc_filter:
        continue
    if mode_filter != "All Modes" and item.get("work_mode") != mode_filter:
        continue
    if exp_filter != "All Levels" and item.get("experience_level") != exp_filter:
        continue
    filtered_opps.append(item)

# 3 Summary KPI Cards reflecting actual displayed opportunities
disp_total = len(filtered_opps)
disp_interns = sum(1 for x in filtered_opps if x.get("employment_type") == "Internship")
disp_jobs = disp_total - disp_interns

k1, k2, k3 = st.columns(3)
with k1:
    st.markdown(
        f'<div class="gj-kpi"><div class="gj-kpi-lbl">Total Opportunities</div>'
        f'<div class="gj-kpi-val">{disp_total}</div></div>',
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f'<div class="gj-kpi"><div class="gj-kpi-lbl">Full-Time Jobs</div>'
        f'<div class="gj-kpi-val">{disp_jobs}</div></div>',
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        f'<div class="gj-kpi"><div class="gj-kpi-lbl">Internships</div>'
        f'<div class="gj-kpi-val">{disp_interns}</div></div>',
        unsafe_allow_html=True,
    )

st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)


def _symbol_colors(company_name: str) -> tuple[str, str]:
    idx = sum(ord(ch) for ch in (company_name or "C")) % len(_SYMBOL_PALETTE)
    return _SYMBOL_PALETTE[idx]


def _render_company_identity_html(comp_name: str, logo_url: str) -> str:
    initial = html.escape(comp_name[:1].upper() or "C")
    sym_bg, sym_fg = _symbol_colors(comp_name)
    fallback = (
        f"<div style='width:44px;height:44px;min-width:44px;border-radius:999px;background:{sym_bg};"
        f"color:{sym_fg};display:{{display_mode}};align-items:center;justify-content:center;"
        f"font-weight:800;font-size:1.05rem;'>{initial}</div>"
    )
    if logo_url and logo_url.startswith("http"):
        safe_url = html.escape(logo_url, quote=True)
        safe_alt = html.escape(comp_name, quote=True)
        return (
            f"<div style='width:44px;height:44px;min-width:44px;border-radius:10px;border:1px solid {_BORDER};"
            f"background:#FFFFFF;display:flex;align-items:center;justify-content:center;overflow:hidden;'>"
            f"<img src='{safe_url}' alt='{safe_alt}' "
            f"style='width:36px;height:36px;object-fit:contain;display:block;' "
            f"onerror=\"this.style.display='none';this.nextElementSibling.style.display='flex';\" />"
            + fallback.format(display_mode="none")
            + "</div>"
        )
    return fallback.format(display_mode="flex")


def _render_opportunity_card(item: dict[str, Any]) -> None:
    comp_name = str(item.get("company") or "Company").strip()
    role_name = str(item.get("role") or "").strip()
    logo_url = str(item.get("company_logo") or "").strip()
    emp_type = "Internship" if item.get("employment_type") == "Internship" else "Full-Time Job"

    badge_txt = str(item.get("badge") or "Good Match").strip()
    score_val = item.get("score")
    badge_display = f"{badge_txt} • {score_val:.0f}%" if score_val is not None else badge_txt
    b_bg, b_fg = (_PALE_BLUSH, _PRIMARY) if badge_txt == "High Match" else ("#FDF5F7", _ROSE)

    with st.container(border=True):
        c_sym, c_main, c_badges, c_btn = st.columns([0.45, 2.55, 1.25, 1.2], vertical_alignment="center")
        with c_sym:
            st.markdown(_render_company_identity_html(comp_name, logo_url), unsafe_allow_html=True)
        with c_main:
            st.markdown(
                f"<div style='font-size:0.84rem;font-weight:700;color:{_ROSE};'>{html.escape(comp_name)}</div>"
                f"<div style='font-size:1.02rem;font-weight:800;color:{_TEXT};line-height:1.25;'>{html.escape(role_name)}</div>",
                unsafe_allow_html=True,
            )
        with c_badges:
            st.markdown(
                f"<div style='display:flex;flex-wrap:wrap;gap:0.35rem;justify-content:flex-start;'>"
                f"<span style='background:{_BG};color:{_TEXT};border:1px solid {_BORDER};padding:0.18rem 0.6rem;border-radius:999px;font-size:0.74rem;font-weight:700;'>{html.escape(emp_type)}</span>"
                f"<span style='background:{b_bg};color:{b_fg};border:1px solid {_BLUSH};padding:0.18rem 0.6rem;border-radius:999px;font-size:0.74rem;font-weight:700;'>{html.escape(badge_display)}</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
        with c_btn:
            st.link_button("Apply on Official Website ↗", item["url"], type="primary", width="stretch")

        chips = [
            f"📍 {item.get('location') or 'India'}",
            f"🏠 {item.get('work_mode') or 'Remote'}",
            f"🎓 {item.get('qualification') or 'B.Tech / Graduate'}",
            f"💼 {item.get('experience_level') or 'Entry Level'}",
        ]
        sal = str(item.get("salary_stipend") or "").strip()
        if sal and sal.lower() != "not disclosed":
            chips.append(f"💰 {sal}")
        dl = str(item.get("deadline") or "").strip()
        if dl and dl.lower() != "see official posting":
            chips.append(f"🗓️ Deadline: {dl}")
        st.markdown(
            '<div class="gj-meta-row">' + "".join(f'<span class="gj-chip">{html.escape(c)}</span>' for c in chips) + "</div>",
            unsafe_allow_html=True,
        )

        with st.expander("View Details & Why It Matches"):
            st.markdown(f"**Why It Matches:** {html.escape(item.get('match_reason', ''))}")
            matched_str = ", ".join(item.get("matched_skills") or []) or "Aligned via role/profile context"
            missing_str = ", ".join(item.get("missing_skills") or []) or "None listed"
            st.markdown(f"**Matched Skills:** {html.escape(matched_str)} &nbsp;|&nbsp; **Missing Skills:** {html.escape(missing_str)}")
            st.caption(
                f"Source: {item.get('source', 'Verified Public API')} • "
                f"Posted: {item.get('posted_date', 'Recent')} • Verified: {item.get('last_updated', 'Recent')}"
            )


if filtered_opps:
    for opp in filtered_opps:
        _render_opportunity_card(opp)
else:
    with st.container(border=True):
        st.info("No verified India-eligible opportunities match the current filters above 60%. Try broadening your filters or clicking Refresh Vacancies.")
