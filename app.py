"""SkillMap – Multi-Department Student Career Guidance & Job-Readiness Platform.

Entry point configuring sidebar branding and the seven-item sidebar navigation:
1. Student Profile
2. Skill Assessment
3. Student Dashboard
4. Career Recommendations
5. Skill Gap & Improvement
6. Jobs & Internships
7. Final Student Report
Run with: streamlit run app.py
"""

from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="SkillMap | Student Career Intelligence",
    page_icon="assets/skillmap_icon.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
LOGO_PATH = ASSETS_DIR / "skillmap_logo.svg"
ICON_PATH = ASSETS_DIR / "skillmap_icon.svg"

if LOGO_PATH.exists():
    st.logo(
        str(LOGO_PATH),
        size="large",
        icon_image=str(ICON_PATH) if ICON_PATH.exists() else None,
    )

pages = [
    st.Page(
        "pages/8_Student_Profile.py",
        title="Student Profile",
        icon=":material/person_add:",
        url_path="student-profile",
        default=True,
    ),
    st.Page(
        "pages/9_Skill_Assessment.py",
        title="Skill Assessment",
        icon=":material/quiz:",
        url_path="skill-assessment",
    ),
    st.Page(
        "pages/12_Student_Dashboard.py",
        title="Student Dashboard",
        icon=":material/dashboard:",
        url_path="student-dashboard",
    ),
    st.Page(
        "pages/11_Career_Recommendations.py",
        title="Career Recommendations",
        icon=":material/business_center:",
        url_path="career-recommendations",
    ),
    st.Page(
        "pages/14_Skill_Gap_Analysis.py",
        title="Skill Gap & Improvement",
        icon=":material/target:",
        url_path="skill-gap-improvement",
    ),
    st.Page(
        "pages/13_Jobs_Internships.py",
        title="Jobs & Internships",
        icon=":material/work_outline:",
        url_path="jobs-internships",
    ),
    st.Page(
        "pages/15_Final_Student_Report.py",
        title="Final Student Report",
        icon=":material/description:",
        url_path="final-student-report",
    ),
    st.Page(
        "pages/7_Settings.py",
        title="Settings",
        icon=":material/settings:",
        url_path="settings",
        visibility="hidden",
    ),
]

navigation = st.navigation(pages, position="sidebar", expanded=True)
navigation.run()

with st.sidebar:
    st.divider()
    foot_left, foot_right = st.columns([3.0, 1.0])
    with foot_left:
        st.markdown(
            """
            <div class="sidebar-footer-card">
                <div>
                    <div class="sidebar-footer-title">SkillMap v1.0</div>
                    <div class="sidebar-footer-sub">Your Career. Your Skills. Your Future.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with foot_right:
        st.markdown("<div style='height: 0.42rem;'></div>", unsafe_allow_html=True)
        st.page_link(
            "pages/7_Settings.py",
            label="",
            icon=":material/settings:",
            help="Open Settings",
            use_container_width=True,
        )
