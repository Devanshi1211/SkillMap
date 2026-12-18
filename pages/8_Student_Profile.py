"""Page 1: Student Profile — Personal Info, Academic Details, Career Preferences & Optional Portfolio."""

from __future__ import annotations

import html
import re
from urllib.parse import urlparse

import streamlit as st

from utils.database import (
    PROJECT_ROOT,
    add_certificate,
    add_project,
    add_student_skill,
    delete_certificate,
    delete_project,
    delete_student_skill,
    get_student_by_id,
    list_student_certificates,
    list_student_projects,
    list_student_skills,
    list_students,
    save_certificate_file,
    update_certificate,
    update_project,
    upsert_student,
    validate_certificate_upload,
)
from utils.department_engine import (
    CAREER_INTEREST_AREAS,
    DEGREE_OPTIONS,
    DEPARTMENT_OPTIONS,
    detect_department_track,
)
from utils.ui import apply_custom_css, render_sidebar_branding

apply_custom_css()
render_sidebar_branding()

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
JOB_TYPE_OPTIONS = ["Internship", "Fresher / Full-time", "Both Internship & Full-time", "Part-time", "Apprenticeship"]

# Page Header (no internal step navigation)
st.markdown(
    """
    <div class="pink-header">
        <div class="pink-header-eyebrow">SkillMap • Student Career Intelligence</div>
        <h1 class="pink-header-title">Student Profile</h1>
        <p class="pink-header-subtitle">
            Save your personal details, academic department, and career preferences. Optionally add skills, projects, and certificates.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Active student management
students = list_students()
active_student_id = st.session_state.get("active_student_id")
if active_student_id is None and students:
    active_student_id = students[0]["id"]
    st.session_state["active_student_id"] = active_student_id

if students:
    top_p1, top_p2 = st.columns([2.2, 1.0])
    profile_choices = [(s["id"], f"{s['full_name']} — {s.get('department') or s['branch']} ({s['email']})") for s in students]
    profile_choices.append((None, "+ Create New Student Profile"))
    choice_ids = [c[0] for c in profile_choices]
    if active_student_id not in choice_ids:
        active_student_id = choice_ids[0]
        st.session_state["active_student_id"] = active_student_id

    with top_p1:
        chosen_id = st.selectbox(
            "Active Student Profile",
            options=choice_ids,
            index=choice_ids.index(active_student_id),
            format_func=lambda sid: dict(profile_choices).get(sid, "New Profile"),
        )
        if chosen_id != active_student_id:
            st.session_state["active_student_id"] = chosen_id
            st.session_state["profile_edit_mode"] = chosen_id is None
            st.session_state.pop("active_assessment_id", None)
            st.rerun()

loaded_student = get_student_by_id(active_student_id) if active_student_id is not None else None
if "profile_edit_mode" not in st.session_state:
    st.session_state["profile_edit_mode"] = loaded_student is None
is_editable = bool(st.session_state["profile_edit_mode"])

if "profile_feedback" in st.session_state:
    msg_type, msg_text = st.session_state.pop("profile_feedback")
    if msg_type == "success":
        st.success(msg_text)
    else:
        st.info(msg_text)

# Defaults
d_name = loaded_student["full_name"] if loaded_student else ""
_d_parts = d_name.strip().split()
d_first = (loaded_student.get("first_name") or "").strip() if loaded_student else ""
d_last = (loaded_student.get("last_name") or "").strip() if loaded_student else ""
if not d_first and _d_parts:
    d_first = _d_parts[0]
if not d_last and len(_d_parts) > 1:
    d_last = " ".join(_d_parts[1:])
d_email = loaded_student["email"] if loaded_student else ""
d_college = loaded_student["college_name"] if loaded_student else ""
d_degree = loaded_student["degree"] if (loaded_student and loaded_student["degree"] in DEGREE_OPTIONS) else "B.Tech / B.E."
d_dept = loaded_student.get("department") if (loaded_student and loaded_student.get("department") in DEPARTMENT_OPTIONS) else "IT / Computer Science"
d_branch = loaded_student["branch"] if loaded_student else ""
d_spec = (loaded_student.get("specialization") or "") if loaded_student else ""
d_sem = int(loaded_student["current_semester"]) if loaded_student else 6
d_grad = int(loaded_student["graduation_year"]) if loaded_student else 2027
d_cgpa = float(loaded_student["cgpa"]) if (loaded_student and loaded_student["cgpa"] is not None) else None
d_subjects = (loaded_student.get("subjects_studied") or "") if loaded_student else ""
d_city = (loaded_student.get("city") or "") if loaded_student else ""
d_jtype = loaded_student.get("preferred_job_type") if (loaded_student and loaded_student.get("preferred_job_type") in JOB_TYPE_OPTIONS) else "Both Internship & Full-time"
d_interests = [p for p in (loaded_student.get("career_preferences") or []) if p in CAREER_INTEREST_AREAS] if loaded_student else []

# 1. Personal & Academic Information
with st.container(border=True):
    st.markdown(
        '<p class="pink-section-title">Personal &amp; Academic Information</p>'
        '<p class="pink-section-sub">Your department, degree, and branch automatically customize your 20-question Skill Assessment and career guidance.</p>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)
    with c1:
        fn_col, ln_col = st.columns(2)
        with fn_col:
            first_name = st.text_input("First Name *", value=d_first, placeholder="e.g., Devanshi", disabled=not is_editable)
        with ln_col:
            last_name = st.text_input("Last Name *", value=d_last, placeholder="e.g., Chauhan", disabled=not is_editable)
        full_name = f"{first_name.strip()} {last_name.strip()}".strip()
        college_name = st.text_input("College Name *", value=d_college, placeholder="e.g., NIT Surat / Commerce College", disabled=not is_editable)
        department = st.selectbox("Department *", options=DEPARTMENT_OPTIONS, index=DEPARTMENT_OPTIONS.index(d_dept), disabled=not is_editable)
        specialization = st.text_input("Specialization (Optional)", value=d_spec, placeholder="e.g., Thermal, Power Systems, AI & Data Science, Finance", disabled=not is_editable)
        graduation_year = st.number_input("Graduation Year *", min_value=2020, max_value=2035, value=d_grad, step=1, disabled=not is_editable)

    with c2:
        email = st.text_input("Email Address *", value=d_email, placeholder="e.g., ananya@college.edu", disabled=not is_editable)
        degree = st.selectbox("Degree *", options=DEGREE_OPTIONS, index=DEGREE_OPTIONS.index(d_degree), disabled=not is_editable)
        branch = st.text_input("Branch *", value=d_branch, placeholder="e.g., Computer Engineering, Mechanical, Accounting", disabled=not is_editable)
        current_semester = st.number_input("Current Semester *", min_value=1, max_value=12, value=d_sem, step=1, disabled=not is_editable)
        cgpa = st.number_input("CGPA (Optional)", min_value=0.0, max_value=10.0, value=d_cgpa, step=0.05, placeholder="Optional (0.0 – 10.0)", disabled=not is_editable)

    subjects_studied = st.text_input(
        "Key Subjects Studied (Optional)",
        value=d_subjects,
        placeholder="e.g., DBMS, Operating Systems, Thermodynamics, Cost Accounting...",
        disabled=not is_editable,
    )

# 2. Career Preferences
with st.container(border=True):
    st.markdown(
        '<p class="pink-section-title">Career Preferences</p>'
        '<p class="pink-section-sub">Select your interested career areas, preferred job type, and preferred Indian city/state.</p>',
        unsafe_allow_html=True,
    )
    cp1, cp2 = st.columns([1.6, 1.0])
    with cp1:
        career_interests = st.multiselect(
            "Interested Career Areas (Optional)",
            options=CAREER_INTEREST_AREAS,
            default=d_interests,
            disabled=not is_editable,
        )
    with cp2:
        preferred_job_type = st.selectbox(
            "Preferred Job Type",
            options=JOB_TYPE_OPTIONS,
            index=JOB_TYPE_OPTIONS.index(d_jtype),
            disabled=not is_editable,
        )
        preferred_city = st.text_input(
            "Preferred Location (City / State in India)",
            value=d_city,
            placeholder="e.g., Surat, Ahmedabad, Pune, Bengaluru",
            disabled=not is_editable,
        )


def _validate_and_save() -> int | None:
    errors: list[str] = []
    if not first_name.strip():
        errors.append("First Name is required.")
    if not last_name.strip():
        errors.append("Last Name is required.")
    if not email.strip() or not EMAIL_REGEX.match(email.strip()):
        errors.append("A valid Email Address is required.")
    if not college_name.strip():
        errors.append("College Name is required.")
    if not branch.strip():
        errors.append("Branch is required.")

    if errors:
        for err in errors:
            st.error(err)
        return None

    try:
        saved_id, action = upsert_student(
            full_name=full_name,
            first_name=first_name,
            last_name=last_name,
            email=email,
            college_name=college_name,
            degree=degree,
            department=department,
            branch=branch,
            specialization=specialization,
            current_semester=int(current_semester),
            graduation_year=int(graduation_year),
            cgpa=float(cgpa) if cgpa is not None else None,
            city=preferred_city,
            preferred_job_type=preferred_job_type,
            subjects_studied=subjects_studied,
            career_preferences=career_interests,
            student_id=active_student_id,
        )
    except ValueError as exc:
        st.error(str(exc))
        return None

    # Flush staged optional items created before initial profile save
    for sk in st.session_state.get("pending_skills", []):
        add_student_skill(saved_id, sk["skill_name"], sk["skill_type"])
    st.session_state["pending_skills"] = []

    for p in st.session_state.get("pending_projects", []):
        add_project(saved_id, p["title"], p["description"], p.get("technologies", ""), p.get("project_link", ""), p.get("live_link", ""))
    st.session_state["pending_projects"] = []

    for c in st.session_state.get("pending_certificates", []):
        fpath = ""
        fname = c.get("file_name", "")
        if c.get("file_bytes") and fname:
            fpath = save_certificate_file(saved_id, fname, c["file_bytes"])
        add_certificate(saved_id, c["certificate_name"], c["issuing_organization"], c.get("issue_date", ""), c.get("certificate_link", ""), file_name=fname, file_path=fpath)
    st.session_state["pending_certificates"] = []

    st.session_state["active_student_id"] = saved_id
    st.session_state["profile_edit_mode"] = False
    st.session_state["profile_feedback"] = (
        "success",
        f"Profile {action} for {full_name.strip()}! Department track: {detect_department_track(get_student_by_id(saved_id))[1]}.",
    )
    return saved_id


b1, b2, b3 = st.columns([1.0, 1.0, 1.3])
with b1:
    save_clicked = st.button("Save Profile", icon=":material/save:", type="primary" if is_editable else "secondary", disabled=not is_editable, use_container_width=True)
with b2:
    edit_clicked = st.button("Edit Profile", icon=":material/edit:", disabled=(loaded_student is None or is_editable), use_container_width=True)
with b3:
    take_test_clicked = st.button("Go to Skill Assessment", icon=":material/quiz:", type="primary", use_container_width=True)

if save_clicked:
    if _validate_and_save() is not None:
        st.rerun()

if edit_clicked:
    st.session_state["profile_edit_mode"] = True
    st.rerun()

if take_test_clicked:
    target_id = active_student_id
    if is_editable or target_id is None:
        target_id = _validate_and_save()
    if target_id is not None:
        st.session_state["active_student_id"] = target_id
        st.session_state["assessment_answers"] = {}
        st.session_state["assessment_q_idx"] = 0
        st.switch_page("pages/9_Skill_Assessment.py")

# 3. Optional Section: Skills
pending_skills: list[dict] = st.session_state.setdefault("pending_skills", [])
saved_skills = list_student_skills(loaded_student["id"]) if loaded_student else []

with st.container(border=True):
    st.markdown(
        '<p class="pink-section-title">Skills (Optional)</p>'
        '<p class="pink-section-sub">Optionally list technical or soft skills you already practice. Note: Your Skill Assessment evaluates skills independently from real questions.</p>',
        unsafe_allow_html=True,
    )
    with st.form("add_skill_form", clear_on_submit=True):
        sk_c1, sk_c2, sk_c3 = st.columns([2.0, 1.2, 0.9])
        with sk_c1:
            new_skill_name = st.text_input("Skill Name", placeholder="e.g., AutoCAD, Tally, Python, SolidWorks, Communication")
        with sk_c2:
            new_skill_type = st.selectbox("Skill Type", options=["Technical", "Core Subject", "Tool / Software", "Soft Skill"])
        with sk_c3:
            st.markdown("<div style='height: 1.7rem;'></div>", unsafe_allow_html=True)
            add_sk_btn = st.form_submit_button("Add Skill", type="primary", use_container_width=True)

    if add_sk_btn:
        if not new_skill_name.strip():
            st.error("Please enter a skill name.")
        elif loaded_student is not None:
            add_student_skill(loaded_student["id"], new_skill_name, new_skill_type)
            st.rerun()
        else:
            pending_skills.append({"skill_name": new_skill_name.strip(), "skill_type": new_skill_type})
            st.rerun()

    all_skill_items = [*[("db", s["id"], s) for s in saved_skills], *[("pending", i, s) for i, s in enumerate(pending_skills)]]
    if all_skill_items:
        for sk_kind, sk_ref, sk_item in all_skill_items:
            sc1, sc2 = st.columns([3.5, 0.7])
            with sc1:
                st.markdown(f"<span class='pink-badge'>{sk_item['skill_type']}</span> &nbsp; <b>{sk_item['skill_name']}</b>", unsafe_allow_html=True)
            with sc2:
                if st.button("Delete", key=f"del_sk_{sk_kind}_{sk_ref}", use_container_width=True):
                    if sk_kind == "db":
                        delete_student_skill(sk_ref)
                    else:
                        pending_skills.pop(sk_ref)
                    st.rerun()

def _validate_optional_url(raw_url: str, label: str) -> str | None:
    """Validate optional http(s) URLs and return an error message if malformed."""
    val = raw_url.strip()
    if not val:
        return None
    parsed = urlparse(val)
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
        return f"{label} must be a valid URL starting with https:// or http://"
    return None


# 4. Optional Section: Projects
pending_projects: list[dict] = st.session_state.setdefault("pending_projects", [])
saved_projects = list_student_projects(loaded_student["id"]) if loaded_student else []
proj_form_ver = st.session_state.setdefault("proj_form_ver", 0)

with st.container(border=True):
    st.markdown(
        '<p class="pink-section-title">My Projects (Optional)</p>'
        '<p class="pink-section-sub">Add multiple academic, lab, or personal projects with GitHub and live demo links.</p>',
        unsafe_allow_html=True,
    )
    edit_proj_target = st.session_state.get("edit_proj_target")
    editing_proj_data = None
    if edit_proj_target:
        kind, ref = edit_proj_target
        if kind == "db":
            editing_proj_data = next((p for p in saved_projects if p["id"] == ref), None)
        elif kind == "pending" and isinstance(ref, int) and 0 <= ref < len(pending_projects):
            editing_proj_data = pending_projects[ref]

    with st.form(f"student_project_form_{proj_form_ver}", clear_on_submit=False):
        p_col1, p_col2 = st.columns(2)
        with p_col1:
            proj_title = st.text_input("Project Name *", value=editing_proj_data["title"] if editing_proj_data else "", placeholder="e.g., Solar Inverter Prototype / Inventory DBMS")
            proj_github = st.text_input("GitHub URL (Optional)", value=(editing_proj_data.get("project_link") or "") if editing_proj_data else "", placeholder="https://github.com/username/project")
        with p_col2:
            proj_tech = st.text_input("Technologies Used (Optional)", value=(editing_proj_data.get("technologies") or "") if editing_proj_data else "", placeholder="e.g., Python, SQL, AutoCAD, MATLAB, Tally")
            proj_live = st.text_input("Live Project URL (Optional)", value=(editing_proj_data.get("live_link") or "") if editing_proj_data else "", placeholder="https://your-demo-link.com")
        proj_desc = st.text_area("Project Description *", value=editing_proj_data["description"] if editing_proj_data else "", height=75)
        pb1, pb2 = st.columns([1.2, 1.0])
        with pb1:
            proj_submit = st.form_submit_button("Update Project" if editing_proj_data else "Add Project", type="primary", width="stretch")
        with pb2:
            proj_cancel = st.form_submit_button("Cancel Edit" if editing_proj_data else "Clear", width="stretch")

    if proj_cancel:
        st.session_state.pop("edit_proj_target", None)
        st.session_state["proj_form_ver"] = proj_form_ver + 1
        st.rerun()

    if proj_submit:
        url_err = _validate_optional_url(proj_github, "GitHub URL") or _validate_optional_url(proj_live, "Live Project URL")
        if not proj_title.strip() or not proj_desc.strip():
            st.error("Project Name and Project Description are required.")
        elif url_err:
            st.error(url_err)
        elif editing_proj_data and edit_proj_target:
            kind, ref = edit_proj_target
            if kind == "db":
                update_project(ref, proj_title, proj_desc, proj_tech, proj_github, proj_live)
            else:
                pending_projects[ref] = {"title": proj_title.strip(), "description": proj_desc.strip(), "technologies": proj_tech.strip(), "project_link": proj_github.strip(), "live_link": proj_live.strip()}
            st.session_state.pop("edit_proj_target", None)
            st.session_state["proj_form_ver"] = proj_form_ver + 1
            st.rerun()
        elif loaded_student is not None:
            add_project(loaded_student["id"], proj_title, proj_desc, proj_tech, proj_github, proj_live)
            st.session_state["proj_form_ver"] = proj_form_ver + 1
            st.rerun()
        else:
            pending_projects.append({"title": proj_title.strip(), "description": proj_desc.strip(), "technologies": proj_tech.strip(), "project_link": proj_github.strip(), "live_link": proj_live.strip()})
            st.session_state["proj_form_ver"] = proj_form_ver + 1
            st.rerun()

    for kind, ref, proj in [*[("db", p["id"], p) for p in saved_projects], *[("pending", idx, p) for idx, p in enumerate(pending_projects)]]:
        pc1, pc2, pc3 = st.columns([3.2, 0.7, 0.7])
        with pc1:
            tech_badge = f" <span class='pink-badge'>{html.escape(proj['technologies'])}</span>" if proj.get("technologies") else ""
            link_bits = []
            if str(proj.get("project_link") or "").strip():
                link_bits.append(f"<a href='{html.escape(proj['project_link'])}' target='_blank' style='color:var(--sm-primary);font-weight:600;'>GitHub ↗</a>")
            if str(proj.get("live_link") or "").strip():
                link_bits.append(f"<a href='{html.escape(proj['live_link'])}' target='_blank' style='color:var(--sm-primary);font-weight:600;'>Live Demo ↗</a>")
            links_line = f"<br>{' &nbsp;•&nbsp; '.join(link_bits)}" if link_bits else ""
            st.markdown(
                f"<b>{html.escape(proj['title'])}</b>{tech_badge}"
                f"<br><span style='color:var(--sm-text-muted);font-size:0.86rem;'>{html.escape(proj['description'])}</span>"
                f"<span style='font-size:0.82rem;'>{links_line}</span>",
                unsafe_allow_html=True,
            )
        with pc2:
            if st.button("Edit", key=f"edit_p_{kind}_{ref}", width="stretch"):
                st.session_state["edit_proj_target"] = (kind, ref)
                st.session_state["proj_form_ver"] = proj_form_ver + 1
                st.rerun()
        with pc3:
            if st.button("Delete", key=f"del_p_{kind}_{ref}", width="stretch"):
                if kind == "db":
                    delete_project(ref)
                else:
                    pending_projects.pop(ref)
                if edit_proj_target == (kind, ref):
                    st.session_state.pop("edit_proj_target", None)
                st.rerun()

# 5. Optional Section: Certificates
pending_certs: list[dict] = st.session_state.setdefault("pending_certificates", [])
saved_certs = list_student_certificates(loaded_student["id"]) if loaded_student else []
cert_form_ver = st.session_state.setdefault("cert_form_ver", 0)

with st.container(border=True):
    st.markdown(
        '<p class="pink-section-title">My Certificates (Optional)</p>'
        '<p class="pink-section-sub">Add multiple NPTEL, Coursera, Tally, CAD, or industry certifications (PDF or image up to 5 MB).</p>',
        unsafe_allow_html=True,
    )
    edit_cert_target = st.session_state.get("edit_cert_target")
    editing_cert_data = None
    if edit_cert_target:
        ckind, cref = edit_cert_target
        if ckind == "db":
            editing_cert_data = next((c for c in saved_certs if c["id"] == cref), None)
        elif ckind == "pending" and isinstance(cref, int) and 0 <= cref < len(pending_certs):
            editing_cert_data = pending_certs[cref]

    with st.form(f"student_certificate_form_{cert_form_ver}", clear_on_submit=False):
        cc1, cc2 = st.columns(2)
        with cc1:
            cert_name = st.text_input("Certificate Name *", value=editing_cert_data["certificate_name"] if editing_cert_data else "")
            cert_date = st.text_input("Issue Date (Optional)", value=(editing_cert_data.get("issue_date") or "") if editing_cert_data else "", placeholder="e.g., Mar 2026")
        with cc2:
            cert_org = st.text_input("Issuing Organization *", value=editing_cert_data["issuing_organization"] if editing_cert_data else "")
            cert_link = st.text_input("Verification URL (Optional)", value=(editing_cert_data.get("certificate_link") or "") if editing_cert_data else "", placeholder="https://...")
        cert_file = st.file_uploader("Upload Certificate (PDF or Image • Max 5 MB)", type=["pdf", "png", "jpg", "jpeg"])
        cb1, cb2 = st.columns([1.2, 1.0])
        with cb1:
            cert_submit = st.form_submit_button("Update Certificate" if editing_cert_data else "Add Certificate", type="primary", width="stretch")
        with cb2:
            cert_cancel = st.form_submit_button("Cancel Edit" if editing_cert_data else "Clear", width="stretch")

    if cert_cancel:
        st.session_state.pop("edit_cert_target", None)
        st.session_state["cert_form_ver"] = cert_form_ver + 1
        st.rerun()

    if cert_submit:
        cert_url_err = _validate_optional_url(cert_link, "Verification URL")
        if not cert_name.strip() or not cert_org.strip():
            st.error("Certificate Name and Issuing Organization are required.")
        elif cert_url_err:
            st.error(cert_url_err)
        else:
            upload_error = None
            raw_bytes, raw_name = None, None
            if cert_file is not None:
                raw_name, raw_bytes = cert_file.name, cert_file.getvalue()
                try:
                    validate_certificate_upload(raw_name, raw_bytes)
                except ValueError as exc:
                    upload_error = str(exc)
            if upload_error:
                st.error(upload_error)
            elif editing_cert_data and edit_cert_target:
                ckind, cref = edit_cert_target
                if ckind == "db":
                    sf_name, sf_path = None, None
                    if raw_bytes is not None and raw_name is not None and loaded_student is not None:
                        sf_name, sf_path = raw_name, save_certificate_file(loaded_student["id"], raw_name, raw_bytes)
                    update_certificate(cref, cert_name, cert_org, cert_date, cert_link, file_name=sf_name, file_path=sf_path)
                else:
                    pending_certs[cref] = {
                        "certificate_name": cert_name.strip(),
                        "issuing_organization": cert_org.strip(),
                        "issue_date": cert_date.strip(),
                        "certificate_link": cert_link.strip(),
                        "file_name": raw_name or editing_cert_data.get("file_name", ""),
                        "file_bytes": raw_bytes if raw_bytes is not None else editing_cert_data.get("file_bytes"),
                    }
                st.session_state.pop("edit_cert_target", None)
                st.session_state["cert_form_ver"] = cert_form_ver + 1
                st.rerun()
            elif loaded_student is not None:
                sf_name, sf_path = "", ""
                if raw_bytes is not None and raw_name is not None:
                    sf_name, sf_path = raw_name, save_certificate_file(loaded_student["id"], raw_name, raw_bytes)
                add_certificate(loaded_student["id"], cert_name, cert_org, cert_date, cert_link, file_name=sf_name, file_path=sf_path)
                st.session_state["cert_form_ver"] = cert_form_ver + 1
                st.rerun()
            else:
                pending_certs.append({"certificate_name": cert_name.strip(), "issuing_organization": cert_org.strip(), "issue_date": cert_date.strip(), "certificate_link": cert_link.strip(), "file_name": raw_name or "", "file_bytes": raw_bytes})
                st.session_state["cert_form_ver"] = cert_form_ver + 1
                st.rerun()

    for ckind, cref, cert in [*[("db", c["id"], c) for c in saved_certs], *[("pending", idx, c) for idx, c in enumerate(pending_certs)]]:
        ci1, ci2, ci3 = st.columns([3.2, 0.7, 0.7])
        with ci1:
            meta_parts = [html.escape(cert["issuing_organization"])]
            if str(cert.get("issue_date") or "").strip():
                meta_parts.append(html.escape(cert["issue_date"]))
            if str(cert.get("file_name") or "").strip():
                meta_parts.append(f"📎 {html.escape(cert['file_name'])}")
            ver_html = (
                f" &nbsp;•&nbsp; <a href='{html.escape(cert['certificate_link'])}' target='_blank' style='color:var(--sm-primary);font-weight:600;'>Verify ↗</a>"
                if str(cert.get("certificate_link") or "").strip()
                else ""
            )
            st.markdown(
                f"<b>{html.escape(cert['certificate_name'])}</b><br>"
                f"<span style='color:var(--sm-text-muted);font-size:0.85rem;'>{' • '.join(meta_parts)}{ver_html}</span>",
                unsafe_allow_html=True,
            )
        with ci2:
            if st.button("Edit", key=f"edit_c_{ckind}_{cref}", width="stretch"):
                st.session_state["edit_cert_target"] = (ckind, cref)
                st.session_state["cert_form_ver"] = cert_form_ver + 1
                st.rerun()
        with ci3:
            if st.button("Delete", key=f"del_c_{ckind}_{cref}", width="stretch"):
                if ckind == "db":
                    delete_certificate(cref)
                else:
                    pending_certs.pop(cref)
                if edit_cert_target == (ckind, cref):
                    st.session_state.pop("edit_cert_target", None)
                st.rerun()
