"""Page 6: Jobs & Internships — Burgundy + Blush Personalized India-Eligible Opportunities."""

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

# Burgundy + Blush | Minimal & Premium tokens (matching unified SkillMap theme)
_G_PRIMARY = t["primary"]        # #632C43 Primary Burgundy
_G_SECONDARY = t["secondary"]    # #7B3854 Secondary Burgundy
_G_ROSE = t["rose"]              # #A64D68 Rose
_G_MINT = t["pale_blush"]        # #FAF0F1 Pale Blush
_G_BLUSH = t["blush"]            # #E8B9C6 Blush
_G_CHAMPAGNE = t["champagne"]    # #D9AE75 Champagne Accent
_G_BG = t["bg"]                  # #FCF9F8 Warm Background
_G_CARD = t["card_bg"]           # #FFFFFF White
_G_TEXT = t["text"]              # #35242B Primary Text
_G_MUTED = t["text_muted"]       # #806D73 Secondary Text
_G_BORDER = t["border"]          # #EBDDE1 Border

st.markdown(
    f"""
    <style>
    [data-testid="stAppViewContainer"], .stApp {{
        background-color: {_G_BG} !important;
        color: {_G_TEXT} !important;
    }}
    [data-testid="stSidebar"] {{
        background-color: {_G_BG} !important;
        border-right: 1px solid {_G_BORDER} !important;
    }}
    [data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"],
    [data-testid="stSidebar"] a[aria-current="page"] {{
        background-color: {_G_MINT} !important;
        color: {_G_PRIMARY} !important;
        border-left: 3px solid {_G_PRIMARY} !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }}
    [data-testid="stSidebar"] a[aria-current="page"] span,
    [data-testid="stSidebar"] a[aria-current="page"] svg {{
        color: {_G_PRIMARY} !important;
    }}
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {_G_CARD} !important;
        border: 1px solid {_G_BORDER} !important;
        border-radius: 14px !important;
        box-shadow: 0 2px 10px rgba(99, 44, 67, 0.04) !important;
    }}
    .stLinkButton > a[kind="primary"],
    .stButton > button[kind="primary"] {{
        background-color: {_G_PRIMARY} !important;
        border-color: {_G_PRIMARY} !important;
        color: #FFFFFF !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }}
    .stLinkButton > a[kind="primary"]:hover,
    .stButton > button[kind="primary"]:hover {{
        background-color: {_G_SECONDARY} !important;
        border-color: {_G_SECONDARY} !important;
        color: #FFFFFF !important;
    }}
    .stButton > button[kind="secondary"] {{
        background-color: {_G_CARD} !important;
        border: 1px solid {_G_PRIMARY} !important;
        color: {_G_PRIMARY} !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }}
    .gj-hero {{
        background: linear-gradient(135deg, #FFFFFF 0%, {_G_MINT} 100%);
        border: 1px solid {_G_BORDER};
        border-left: 5px solid {_G_PRIMARY};
        border-radius: 16px;
        padding: 1.45rem 1.75rem;
        margin-bottom: 1.15rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.5rem;
        box-shadow: 0 4px 16px rgba(99, 44, 67, 0.05);
    }}
    .gj-eyebrow {{
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: {_G_ROSE};
        margin-bottom: 0.35rem;
    }}
    .gj-title {{
        font-size: 1.95rem;
        font-weight: 800;
        color: {_G_PRIMARY};
        line-height: 1.15;
        margin: 0 0 0.45rem 0;
    }}
    .gj-sub {{
        font-size: 0.96rem;
        color: {_G_MUTED};
        margin: 0;
        max-width: 600px;
    }}
    .gj-kpi {{
        background: {_G_CARD};
        border: 1px solid {_G_BORDER};
        border-top: 3px solid {_G_PRIMARY};
        border-radius: 14px;
        padding: 0.85rem 1.1rem;
        box-shadow: 0 2px 8px rgba(99, 44, 67, 0.04);
    }}
    .gj-kpi-val {{
        font-size: 1.45rem;
        font-weight: 800;
        color: {_G_PRIMARY};
        line-height: 1.1;
    }}
    .gj-kpi-lbl {{
        font-size: 0.78rem;
        font-weight: 600;
        color: {_G_MUTED};
        margin-top: 0.2rem;
    }}
    @media (max-width: 768px) {{
        .gj-hero {{
            flex-direction: column;
            align-items: flex-start;
            padding: 1.15rem;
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
    (_G_PRIMARY, "#FFFFFF"),
    (_G_ROSE, "#FFFFFF"),
    (_G_MINT, _G_PRIMARY),
    (_G_SECONDARY, "#FFFFFF"),
]


@st.cache_data(ttl=900, show_spinner=False)
def _cached_india_live_jobs():
    return fetch_live_public_jobs(limit_per_source=45)


# Hero Banner with embedded career SVG illustration
st.markdown(
    f"""
    <div class="gj-hero">
        <div>
            <div class="gj-eyebrow">Find Your Dream Opportunity</div>
            <h1 class="gj-title">Jobs &amp; Internships 🚀</h1>
            <p class="gj-sub">Explore the best job and internship opportunities tailored to your skills, assessment, projects, and career goals.</p>
        </div>
        <div class="gj-hero-art" aria-hidden="true">
            <svg width="160" height="106" viewBox="0 0 160 106" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect x="12" y="24" width="96" height="66" rx="12" fill="#FFFFFF" stroke="{_G_BORDER}" stroke-width="2"/>
                <rect x="42" y="14" width="36" height="14" rx="5" fill="{_G_MINT}" stroke="{_G_PRIMARY}" stroke-width="2"/>
                <rect x="12" y="46" width="96" height="6" fill="{_G_MINT}"/>
                <rect x="52" y="43" width="16" height="12" rx="4" fill="{_G_PRIMARY}"/>
                <rect x="86" y="34" width="60" height="58" rx="10" fill="#FFFFFF" stroke="{_G_PRIMARY}" stroke-width="2"/>
                <circle cx="104" cy="52" r="7" fill="{_G_MINT}" stroke="{_G_PRIMARY}" stroke-width="1.8"/>
                <rect x="116" y="48" width="20" height="4" rx="2" fill="{_G_PRIMARY}"/>
                <rect x="116" y="55" width="14" height="3" rx="1.5" fill="{_G_MUTED}"/>
                <rect x="96" y="68" width="40" height="4" rx="2" fill="{_G_MINT}"/>
                <rect x="96" y="77" width="30" height="4" rx="2" fill="{_G_ROSE}"/>
                <circle cx="142" cy="22" r="10" fill="{_G_CHAMPAGNE}"/>
                <path d="M138 22L141 25L147 19" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Load complete saved profile & analytics strictly for the active student ID
students = list_students()
active_student_id = st.session_state.get("active_student_id")
if active_student_id is None and students:
    active_student_id = students[0]["id"]
    st.session_state["active_student_id"] = active_student_id

student = get_student_by_id(active_student_id) if active_student_id is not None else None
if student is None:
    with st.container(border=True):
        st.info("Please create and save your Student Profile first to unlock personalized job and internship recommendations.")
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

rec_jobs = results["recommended_jobs"]
rec_interns = results["recommended_internships"]
all_scores = [x["score"] for x in [*rec_jobs, *rec_interns] if x.get("score") is not None]
best_score = max(all_scores) if all_scores else 0.0

# Refresh & IST status bar + 3 compact KPI cards
r_left, r_right = st.columns([3.5, 1.0], vertical_alignment="center")
with r_left:
    st.caption(
        f"Personalized for **{student['full_name']}** ({student.get('department') or student.get('branch') or 'Student'}) • "
        f"Last checked: {feed_meta.get('fetched_at', 'Recent')}"
    )
with r_right:
    if st.button("Refresh Vacancies", width="stretch", icon=":material/refresh:"):
        _cached_india_live_jobs.clear()
        st.rerun()

k1, k2, k3 = st.columns(3)
with k1:
    st.markdown(
        f'<div class="gj-kpi"><div class="gj-kpi-val">{len(rec_jobs)}</div>'
        f'<div class="gj-kpi-lbl">Matching Jobs (India-Eligible)</div></div>',
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f'<div class="gj-kpi"><div class="gj-kpi-val">{len(rec_interns)}</div>'
        f'<div class="gj-kpi-lbl">Matching Internships</div></div>',
        unsafe_allow_html=True,
    )
with k3:
    best_lbl = f"{best_score:.0f}%" if all_scores else "—"
    st.markdown(
        f'<div class="gj-kpi"><div class="gj-kpi-val">{best_lbl}</div>'
        f'<div class="gj-kpi-lbl">Best Career Match</div></div>',
        unsafe_allow_html=True,
    )


def _render_section_banner(icon_char: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div style="background:{_G_MINT};border:1px solid {_G_BORDER};border-radius:14px;
                    padding:0.75rem 1.15rem;margin:1rem 0 0.65rem 0;display:flex;align-items:center;gap:0.85rem;">
            <div style="width:38px;height:38px;min-width:38px;border-radius:999px;background:{_G_PRIMARY};
                        color:#FFFFFF;display:flex;align-items:center;justify-content:center;font-size:1.05rem;font-weight:700;">
                {icon_char}
            </div>
            <div>
                <div style="font-size:1.1rem;font-weight:800;color:{_G_TEXT};line-height:1.2;">{html.escape(title)}</div>
                <div style="font-size:0.82rem;color:{_G_MUTED};margin-top:0.1rem;">{html.escape(subtitle)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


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
            f"<div style='width:44px;height:44px;min-width:44px;border-radius:10px;border:1px solid {_G_BORDER};"
            f"background:#FFFFFF;display:flex;align-items:center;justify-content:center;overflow:hidden;'>"
            f"<img src='{safe_url}' alt='{safe_alt}' "
            f"style='width:36px;height:36px;object-fit:contain;display:block;' "
            f"onerror=\"this.style.display='none';this.nextElementSibling.style.display='flex';\" />"
            + fallback.format(display_mode="none")
            + "</div>"
        )
    return fallback.format(display_mode="flex")


def _render_vacancy_card(item: dict[str, Any]) -> None:
    comp_name = str(item.get("company") or "Company").strip()
    role_name = str(item.get("role") or "").strip()
    logo_url = str(item.get("company_logo") or "").strip()

    badge_txt = str(item.get("badge") or "Good Match").strip()
    score_val = item.get("score")
    badge_display = f"{badge_txt} • {score_val:.0f}%" if score_val is not None else badge_txt
    b_bg, b_fg = (_G_MINT, _G_PRIMARY) if badge_txt == "High Match" else ("#FDF5F7", _G_ROSE)

    with st.container(border=True):
        c_sym, c_comp, c_role, c_badge, c_btn = st.columns([0.45, 1.35, 1.85, 0.95, 1.15], vertical_alignment="center")
        with c_sym:
            st.markdown(_render_company_identity_html(comp_name, logo_url), unsafe_allow_html=True)
        with c_comp:
            st.markdown(
                f"<div title='{html.escape(comp_name)}' style='font-size:0.98rem;font-weight:700;color:{_G_TEXT};"
                f"white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>{html.escape(comp_name)}</div>",
                unsafe_allow_html=True,
            )
        with c_role:
            st.markdown(
                f"<div title='{html.escape(role_name)}' style='border-left:1px solid {_G_BORDER};padding-left:0.85rem;"
                f"font-size:0.93rem;font-weight:600;color:{_G_TEXT};white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>"
                f"💼 {html.escape(role_name)}</div>",
                unsafe_allow_html=True,
            )
        with c_badge:
            st.markdown(
                f"<span style='display:inline-block;background:{b_bg};color:{b_fg};border:1px solid {_G_BORDER};"
                f"padding:0.2rem 0.65rem;border-radius:999px;font-size:0.75rem;font-weight:700;white-space:nowrap;'>"
                f"{html.escape(badge_display)}</span>",
                unsafe_allow_html=True,
            )
        with c_btn:
            st.link_button("Apply on Website ↗", item["url"], type="primary", width="stretch")

        with st.expander("› Opportunity Details & Why It Matches"):
            st.markdown(f"**Match Summary:** {html.escape(item.get('match_reason', ''))}")
            matched_str = ", ".join(item.get("matched_skills") or []) or "Aligned via role/profile context"
            missing_str = ", ".join(item.get("missing_skills") or []) or "None listed"
            st.markdown(f"**Matched Skills:** {html.escape(matched_str)} &nbsp;|&nbsp; **Skill Gap:** {html.escape(missing_str)}")
            st.caption(f"Source: {item.get('source', 'Verified Public API')} • Checked: {item.get('last_updated', 'Recent')}")


def _render_paginated_section(items: list[dict[str, Any]], key_prefix: str, empty_msg: str) -> None:
    if not items:
        with st.container(border=True):
            st.info(empty_msg)
        return
    page_size = 5
    total_pages = max(1, (len(items) + page_size - 1) // page_size)
    state_key = f"{key_prefix}_page"
    cur_page = min(max(int(st.session_state.get(state_key, 1)), 1), total_pages)
    start = (cur_page - 1) * page_size
    for item in items[start : start + page_size]:
        _render_vacancy_card(item)
    if total_pages > 1:
        p1, p2, p3 = st.columns([1, 2, 1], vertical_alignment="center")
        with p1:
            if st.button("← Previous", key=f"{key_prefix}_prev", disabled=cur_page <= 1, width="stretch"):
                st.session_state[state_key] = cur_page - 1
                st.rerun()
        with p2:
            st.markdown(
                f"<div style='text-align:center;font-size:0.85rem;font-weight:600;color:{_G_MUTED};'>"
                f"Page {cur_page} of {total_pages}</div>",
                unsafe_allow_html=True,
            )
        with p3:
            if st.button("Next →", key=f"{key_prefix}_next", disabled=cur_page >= total_pages, width="stretch"):
                st.session_state[state_key] = cur_page + 1
                st.rerun()


_render_section_banner(
    "💼",
    f"Recommended Jobs ({len(rec_jobs)})",
    "Top India-eligible live job vacancies ranked by your skills, assessment, projects, and career goals.",
)
_render_paginated_section(
    rec_jobs,
    "jobs_pg",
    "No verified India-eligible live job vacancies matched your profile above 60% right now.",
)

_render_section_banner(
    "🎓",
    f"Recommended Internships ({len(rec_interns)})",
    "Top India-eligible internship opportunities matched to your academic background and skills.",
)
_render_paginated_section(
    rec_interns,
    "interns_pg",
    "No verified India-eligible live internship openings matched your profile above 60% right now.",
)
