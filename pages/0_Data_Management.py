"""Page 0: Data Management.

Placeholder workspace entry for managing student survey records while keeping
the original college_survey.csv intact.
"""

import streamlit as st

from utils.ui import get_survey_bundle, init_page, render_section_title

init_page(
    page_title="Data Management",
    eyebrow="SkillMap Analytics • Student Records",
    subtitle=(
        "Add, upload, edit, delete, and manage student survey records. "
        "Currently displaying the verified college_survey.csv dataset."
    ),
)

_, clean_df, _, audit = get_survey_bundle()

st.info(
    "Data Management navigation route is active. Original `data/college_survey.csv` "
    f"remains unmodified ({audit['row_count']} student records loaded)."
)

render_section_title("Current Student Records Preview")
st.dataframe(clean_df, width="stretch", hide_index=True)
