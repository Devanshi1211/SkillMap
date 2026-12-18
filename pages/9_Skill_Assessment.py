"""Page 2: Skill Assessment — Department- and Subject-Adaptive 20-MCQ Assessment."""

from __future__ import annotations

import streamlit as st

from utils.database import (
    get_student_by_id,
    list_student_certificates,
    list_student_projects,
    list_student_skills,
    list_students,
    save_assessment,
)
from utils.department_engine import (
    evaluate_department_assessment,
    get_questions_for_student,
    recommend_careers_for_student,
)
from utils.ui import apply_custom_css, render_sidebar_branding

apply_custom_css()
render_sidebar_branding()

st.markdown(
    """
    <div class="pink-header">
        <div class="pink-header-eyebrow">SkillMap • Department-Based Evaluation</div>
        <h1 class="pink-header-title">Skill Assessment</h1>
        <p class="pink-header-subtitle">
            20 balanced questions tailored to your department, branch, and semester covering subject fundamentals, reasoning, and practical skills.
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
    st.info("Please create and save your Student Profile first so SkillMap can tailor questions to your department.")
    if st.button("Go to Student Profile", type="primary", icon=":material/person_add:"):
        st.switch_page("pages/8_Student_Profile.py")
    st.stop()

track_key, track_label, is_general_fallback, questions = get_questions_for_student(student)

# Reset question index/answers automatically if student or department track switched
if st.session_state.get("assessment_track_owner") != f"{student['id']}_{track_key}":
    st.session_state["assessment_track_owner"] = f"{student['id']}_{track_key}"
    st.session_state["assessment_answers"] = {}
    st.session_state["assessment_q_idx"] = 0

with st.container(border=True):
    st_name = str(student.get("full_name") or "Student").strip()
    st_deg = str(student.get("degree") or "Degree").strip()
    st_dept = str(student.get("department") or "Not specified").strip()
    st_branch = str(student.get("branch") or "Not specified").strip()
    st_sem = str(student.get("current_semester") or "N/A").strip()
    st.markdown(
        f"**Student:** {st_name} • **Degree:** {st_deg} • "
        f"**Department/Branch:** {st_dept} / {st_branch} • "
        f"**Semester:** {st_sem}"
    )
    if is_general_fallback:
        st.info(
            f"**Assessment Track:** {track_label} — Your branch uses our general career, logical reasoning, "
            "aptitude, and problem-solving assessment."
        )
    else:
        st.markdown(f"<span class='pink-badge'>Assigned Track: {track_label}</span>", unsafe_allow_html=True)

with st.container(border=True):
    answers: dict[str, str | None] = st.session_state.setdefault("assessment_answers", {})
    q_idx: int = int(st.session_state.get("assessment_q_idx", 0))
    total_q = len(questions)
    q_idx = max(0, min(q_idx, total_q - 1))
    st.session_state["assessment_q_idx"] = q_idx

    answered_count = sum(1 for q in questions if answers.get(q["id"]) is not None)
    st.progress(
        answered_count / total_q,
        text=f"Question {q_idx + 1} of {total_q} • Answered: {answered_count}/{total_q}",
    )

    current_q = questions[q_idx]
    st.markdown(
        f"""
        <div class="pink-question-box">
            <span class="pink-badge">Question {q_idx + 1} / {total_q}</span> &nbsp;
            <span class="pink-badge">{current_q['skill']}</span> &nbsp;
            <span class="pink-badge">{current_q['difficulty']}</span>
            <h4 style="margin: 0.65rem 0 0 0; color: #374151;">
                {current_q['question']}
            </h4>
        </div>
        """,
        unsafe_allow_html=True,
    )

    existing_choice = answers.get(current_q["id"])
    choice_idx = current_q["options"].index(existing_choice) if existing_choice in current_q["options"] else None
    selected_option = st.radio(
        "Select one option:",
        options=current_q["options"],
        index=choice_idx,
        key=f"dept_mcq_{current_q['id']}",
    )
    if selected_option is not None:
        answers[current_q["id"]] = selected_option
        st.session_state["assessment_answers"] = answers

    nav1, nav2, nav3 = st.columns([1.0, 1.0, 1.3])
    with nav1:
        if st.button("Previous", icon=":material/arrow_back:", disabled=q_idx == 0, use_container_width=True):
            st.session_state["assessment_q_idx"] = q_idx - 1
            st.rerun()
    with nav2:
        if st.button("Next", icon=":material/arrow_forward:", disabled=q_idx >= total_q - 1, use_container_width=True):
            st.session_state["assessment_q_idx"] = q_idx + 1
            st.rerun()
    with nav3:
        submit_clicked = st.button("Submit Assessment", type="primary", icon=":material/check_circle:", use_container_width=True)

    with st.expander("Question Navigator (1/20 to 20/20)"):
        jump_cols = st.columns(10)
        for i, q in enumerate(questions):
            label = f"✓ {i + 1}" if answers.get(q["id"]) is not None else f"{i + 1}"
            with jump_cols[i % 10]:
                if st.button(label, key=f"djump_{i}", type="primary" if i == q_idx else "secondary", use_container_width=True):
                    st.session_state["assessment_q_idx"] = i
                    st.rerun()

    if submit_clicked:
        unanswered = [idx for idx, q in enumerate(questions, start=1) if not answers.get(q["id"])]
        if unanswered:
            st.warning(
                f"Please answer all {total_q} questions before submitting. Unanswered: "
                f"{', '.join(f'{n}/{total_q}' for n in unanswered)}."
            )
        else:
            eval_res = evaluate_department_assessment(questions, answers, track_key)
            manual_skills = list_student_skills(student["id"])
            projects = list_student_projects(student["id"])
            certificates = list_student_certificates(student["id"])
            career_recs = recommend_careers_for_student(
                student=student,
                assessment=eval_res,
                manual_skills=manual_skills,
                projects=projects,
                certificates=certificates,
            )
            saved_aid = save_assessment(
                student_id=student["id"],
                evaluation_result=eval_res,
                career_matches=career_recs,
                department_track=track_key,
            )
            st.session_state["active_assessment_id"] = saved_aid
            st.switch_page("pages/12_Student_Dashboard.py")
