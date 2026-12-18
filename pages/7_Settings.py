"""Page 8: Settings — Application & Configuration Information."""

from __future__ import annotations

import streamlit as st

from utils.analysis import REQUIRED_SKILLS
from utils.data_loader import get_default_data_path
from utils.ui import get_survey_bundle, init_page, render_section_title

init_page(
    page_title="Settings",
    eyebrow="SkillMap • Application Settings",
    subtitle="Review SkillMap configuration, dataset source path, and platform version details.",
)

_, _, _, audit = get_survey_bundle()

render_section_title("Application Information")
c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Application", "SkillMap")
with c2:
    st.metric("Version", "v1.0.0")
with c3:
    st.metric("Survey Records", audit["row_count"])

render_section_title("Active Configuration")
with st.container(border=True):
    st.markdown(f"- **Dataset Path:** `{get_default_data_path().relative_to(get_default_data_path().parent.parent)}`")
    st.markdown("- **Brand System:** Burgundy (`#632C43`) • Rose (`#A64D68`) • Blush (`#E8B9C6`) • Champagne (`#D9AE75`) • Warm (`#FCF9F8`)")
    st.markdown("- **Preserved Career Thresholds (`detect_skill_gap`):**")
    st.json(REQUIRED_SKILLS)
