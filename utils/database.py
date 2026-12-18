"""SQLite database persistence for SkillMap student profiles, assessments, projects, and certificates.

Stores structured records in `data/skillmap.db` while leaving `data/college_survey.csv` intact.
"""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "skillmap.db"
UPLOADS_DIR = PROJECT_ROOT / "data" / "uploads"


@contextmanager
def _connect(db_path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection with foreign-key enforcement, auto-commit, and close."""
    path = Path(db_path) if db_path is not None else DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db(db_path: Path | str | None = None) -> None:
    """Create database tables if they do not already exist."""
    with _connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                college_name TEXT NOT NULL,
                degree TEXT NOT NULL,
                department TEXT,
                branch TEXT NOT NULL,
                specialization TEXT,
                current_semester INTEGER NOT NULL,
                graduation_year INTEGER NOT NULL,
                cgpa REAL,
                city TEXT,
                preferred_job_type TEXT,
                subjects_studied TEXT,
                career_preferences TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                department_track TEXT,
                total_score INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                percentage REAL NOT NULL,
                correct_count INTEGER NOT NULL,
                incorrect_count INTEGER NOT NULL,
                performance_level TEXT NOT NULL,
                skill_scores_json TEXT NOT NULL,
                career_matches_json TEXT NOT NULL,
                submitted_at TEXT NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS assessment_answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                assessment_id INTEGER NOT NULL,
                question_id TEXT NOT NULL,
                skill TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                selected_option TEXT,
                correct_option TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                FOREIGN KEY (assessment_id) REFERENCES assessments(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                technologies TEXT,
                project_link TEXT,
                live_link TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS certificates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                certificate_name TEXT NOT NULL,
                issuing_organization TEXT NOT NULL,
                issue_date TEXT,
                certificate_link TEXT,
                file_name TEXT,
                file_path TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS saved_jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                external_id TEXT NOT NULL,
                title TEXT NOT NULL,
                company_name TEXT NOT NULL,
                location TEXT,
                work_mode TEXT,
                employment_type TEXT,
                experience_level TEXT,
                salary_stipend TEXT,
                duration TEXT,
                posted_date TEXT,
                source TEXT NOT NULL,
                apply_url TEXT NOT NULL,
                required_skills TEXT,
                match_pct REAL NOT NULL,
                match_category TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Saved',
                notes TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(student_id, external_id),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS roadmap_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                target_company TEXT NOT NULL,
                target_role TEXT NOT NULL,
                stage TEXT NOT NULL,
                item_key TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Not Started',
                updated_at TEXT NOT NULL,
                UNIQUE(student_id, target_company, target_role, item_key),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS student_skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                skill_name TEXT NOT NULL,
                skill_type TEXT NOT NULL DEFAULT 'Technical',
                created_at TEXT NOT NULL,
                UNIQUE(student_id, skill_name),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS app_preferences (
                pref_key TEXT PRIMARY KEY,
                pref_value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )

        # Safe additive migrations
        student_cols = {r["name"] for r in conn.execute("PRAGMA table_info(students)").fetchall()}
        for col_name, col_type in [
            ("first_name", "TEXT"),
            ("last_name", "TEXT"),
            ("city", "TEXT"),
            ("department", "TEXT"),
            ("specialization", "TEXT"),
            ("preferred_job_type", "TEXT"),
            ("subjects_studied", "TEXT"),
        ]:
            if col_name not in student_cols:
                conn.execute(f"ALTER TABLE students ADD COLUMN {col_name} {col_type};")

        assess_cols = {r["name"] for r in conn.execute("PRAGMA table_info(assessments)").fetchall()}
        if "department_track" not in assess_cols:
            conn.execute("ALTER TABLE assessments ADD COLUMN department_track TEXT;")

        proj_cols = {r["name"] for r in conn.execute("PRAGMA table_info(projects)").fetchall()}
        if "technologies" not in proj_cols:
            conn.execute("ALTER TABLE projects ADD COLUMN technologies TEXT;")
        if "live_link" not in proj_cols:
            conn.execute("ALTER TABLE projects ADD COLUMN live_link TEXT;")

        cert_cols = {r["name"] for r in conn.execute("PRAGMA table_info(certificates)").fetchall()}
        if "issue_date" not in cert_cols:
            conn.execute("ALTER TABLE certificates ADD COLUMN issue_date TEXT;")

        job_cols = {r["name"] for r in conn.execute("PRAGMA table_info(saved_jobs)").fetchall()}
        if "applied_date" not in job_cols:
            conn.execute("ALTER TABLE saved_jobs ADD COLUMN applied_date TEXT;")


def _deserialize_student(row: sqlite3.Row | None) -> dict[str, Any] | None:
    """Convert a SQLite student row into a clean dictionary."""
    if row is None:
        return None
    data = dict(row)
    try:
        data["career_preferences"] = json.loads(data["career_preferences"])
    except (json.JSONDecodeError, TypeError):
        data["career_preferences"] = []
    return data


def upsert_student(
    *,
    full_name: str,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str,
    college_name: str,
    degree: str,
    branch: str,
    current_semester: int,
    graduation_year: int,
    cgpa: float | None,
    city: str | None = None,
    department: str | None = None,
    specialization: str | None = None,
    preferred_job_type: str | None = None,
    subjects_studied: str | None = None,
    career_preferences: list[str] | None = None,
    student_id: int | None = None,
    db_path: Path | str | None = None,
) -> tuple[int, str]:
    """Insert a new student or update an existing record without creating duplicates.

    Returns:
        Tuple of (student_id, action) where action is 'created' or 'updated'.
    """
    init_db(db_path)
    normalized_email = email.strip().lower()
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with _connect(db_path) as conn:
        existing_by_email = conn.execute(
            "SELECT id, first_name, last_name, career_preferences, city, department, specialization, preferred_job_type, subjects_studied "
            "FROM students WHERE lower(email) = ?",
            (normalized_email,),
        ).fetchone()

        target_id = student_id
        existing_row = existing_by_email
        if existing_by_email is not None:
            if target_id is not None and existing_by_email["id"] != target_id:
                raise ValueError(
                    f"Another student profile already uses the email '{normalized_email}'."
                )
            target_id = int(existing_by_email["id"])
        elif target_id is not None:
            existing_row = conn.execute(
                "SELECT first_name, last_name, career_preferences, city, department, specialization, preferred_job_type, subjects_studied "
                "FROM students WHERE id = ?",
                (target_id,),
            ).fetchone()

        name_parts = full_name.strip().split()
        final_first = (
            first_name.strip()
            if first_name is not None
            else ((existing_row["first_name"] or "") if existing_row else (name_parts[0] if name_parts else ""))
        )
        final_last = (
            last_name.strip()
            if last_name is not None
            else ((existing_row["last_name"] or "") if existing_row else (" ".join(name_parts[1:]) if len(name_parts) > 1 else ""))
        )

        prefs_json = (
            json.dumps(career_preferences)
            if career_preferences is not None
            else (existing_row["career_preferences"] if existing_row else "[]")
        )
        final_city = city.strip() if city is not None else ((existing_row["city"] or "") if existing_row else "")
        final_dept = department.strip() if department is not None else ((existing_row["department"] or "") if existing_row else "")
        final_spec = specialization.strip() if specialization is not None else ((existing_row["specialization"] or "") if existing_row else "")
        final_jtype = preferred_job_type.strip() if preferred_job_type is not None else ((existing_row["preferred_job_type"] or "") if existing_row else "")
        final_subj = subjects_studied.strip() if subjects_studied is not None else ((existing_row["subjects_studied"] or "") if existing_row else "")

        if target_id is not None:
            conn.execute(
                """
                UPDATE students
                SET full_name = ?,
                    first_name = ?,
                    last_name = ?,
                    email = ?,
                    college_name = ?,
                    degree = ?,
                    department = ?,
                    branch = ?,
                    specialization = ?,
                    current_semester = ?,
                    graduation_year = ?,
                    cgpa = ?,
                    city = ?,
                    preferred_job_type = ?,
                    subjects_studied = ?,
                    career_preferences = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    full_name.strip(),
                    final_first,
                    final_last,
                    normalized_email,
                    college_name.strip(),
                    degree.strip(),
                    final_dept,
                    branch.strip(),
                    final_spec,
                    int(current_semester),
                    int(graduation_year),
                    float(cgpa) if cgpa is not None else None,
                    final_city,
                    final_jtype,
                    final_subj,
                    prefs_json,
                    now_iso,
                    target_id,
                ),
            )
            return target_id, "updated"

        cursor = conn.execute(
            """
            INSERT INTO students (
                full_name, first_name, last_name, email, college_name, degree, department, branch, specialization,
                current_semester, graduation_year, cgpa, city, preferred_job_type,
                subjects_studied, career_preferences, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                full_name.strip(),
                final_first,
                final_last,
                normalized_email,
                college_name.strip(),
                degree.strip(),
                final_dept,
                branch.strip(),
                final_spec,
                int(current_semester),
                int(graduation_year),
                float(cgpa) if cgpa is not None else None,
                final_city,
                final_jtype,
                final_subj,
                prefs_json,
                now_iso,
                now_iso,
            ),
        )
        return int(cursor.lastrowid), "created"


def get_student_by_id(
    student_id: int, db_path: Path | str | None = None
) -> dict[str, Any] | None:
    """Fetch a single student profile by ID."""
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute("SELECT * FROM students WHERE id = ?", (int(student_id),)).fetchone()
    return _deserialize_student(row)


def get_student_by_email(
    email: str, db_path: Path | str | None = None
) -> dict[str, Any] | None:
    """Fetch a single student profile by normalized email."""
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM students WHERE lower(email) = ?",
            (email.strip().lower(),),
        ).fetchone()
    return _deserialize_student(row)


def list_students(db_path: Path | str | None = None) -> list[dict[str, Any]]:
    """Return all registered student profiles ordered by most recently updated."""
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute("SELECT * FROM students ORDER BY updated_at DESC, id DESC").fetchall()
    return [item for row in rows if (item := _deserialize_student(row)) is not None]


def save_assessment(
    student_id: int,
    evaluation_result: dict[str, Any],
    career_matches: list[dict[str, Any]],
    department_track: str | None = None,
    db_path: Path | str | None = None,
) -> int:
    """Persist a completed assessment and all submitted answers for a student."""
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    track = department_track or str(evaluation_result.get("department_track", "General"))

    with _connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO assessments (
                student_id, department_track, total_score, total_questions, percentage,
                correct_count, incorrect_count, performance_level,
                skill_scores_json, career_matches_json, submitted_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(student_id),
                track,
                int(evaluation_result["total_score"]),
                int(evaluation_result["total_questions"]),
                float(evaluation_result["percentage"]),
                int(evaluation_result["correct_count"]),
                int(evaluation_result["incorrect_count"]),
                str(evaluation_result["performance_level"]),
                json.dumps(evaluation_result["skill_scores"]),
                json.dumps(career_matches),
                now_iso,
            ),
        )
        assessment_id = int(cursor.lastrowid)

        answer_rows = [
            (
                assessment_id,
                ans["question_id"],
                ans["skill"],
                ans["difficulty"],
                ans["selected_option"],
                ans["correct_option"],
                1 if ans["is_correct"] else 0,
            )
            for ans in evaluation_result["question_results"]
        ]
        conn.executemany(
            """
            INSERT INTO assessment_answers (
                assessment_id, question_id, skill, difficulty,
                selected_option, correct_option, is_correct
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            answer_rows,
        )
    return assessment_id


def _deserialize_assessment(row: sqlite3.Row | None) -> dict[str, Any] | None:
    """Parse JSON columns on an assessment row."""
    if row is None:
        return None
    data = dict(row)
    data["skill_scores"] = json.loads(data["skill_scores_json"])
    data["career_matches"] = json.loads(data["career_matches_json"])
    return data


def get_student_assessments(
    student_id: int, db_path: Path | str | None = None
) -> list[dict[str, Any]]:
    """Return all saved assessments for a given student (newest first)."""
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT * FROM assessments
            WHERE student_id = ?
            ORDER BY submitted_at DESC, id DESC
            """,
            (int(student_id),),
        ).fetchall()
    return [item for row in rows if (item := _deserialize_assessment(row)) is not None]


def get_assessment_by_id(
    assessment_id: int, db_path: Path | str | None = None
) -> dict[str, Any] | None:
    """Fetch a single saved assessment along with its individual answers."""
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM assessments WHERE id = ?", (int(assessment_id),)
        ).fetchone()
        assessment = _deserialize_assessment(row)
        if assessment is None:
            return None
        answers = conn.execute(
            "SELECT * FROM assessment_answers WHERE assessment_id = ? ORDER BY id ASC",
            (int(assessment_id),),
        ).fetchall()
        assessment["answers"] = [dict(a) for a in answers]
    return assessment


# ------------------------------------------------------------------------------
# Projects CRUD (Optional supplemental portfolio records linked to student_id)
# ------------------------------------------------------------------------------


ALLOWED_CERTIFICATE_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}
MAX_CERTIFICATE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


def add_project(
    student_id: int,
    title: str,
    description: str,
    technologies: str = "",
    project_link: str = "",
    live_link: str = "",
    db_path: Path | str | None = None,
) -> int:
    """Add a student project record."""
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO projects (
                student_id, title, description, technologies, project_link, live_link, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(student_id),
                title.strip(),
                description.strip(),
                technologies.strip(),
                project_link.strip(),
                live_link.strip(),
                now_iso,
                now_iso,
            ),
        )
        return int(cursor.lastrowid)


def update_project(
    project_id: int,
    title: str,
    description: str,
    technologies: str = "",
    project_link: str = "",
    live_link: str = "",
    db_path: Path | str | None = None,
) -> None:
    """Update an existing project record."""
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        conn.execute(
            """
            UPDATE projects
            SET title = ?, description = ?, technologies = ?, project_link = ?, live_link = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                title.strip(),
                description.strip(),
                technologies.strip(),
                project_link.strip(),
                live_link.strip(),
                now_iso,
                int(project_id),
            ),
        )


def delete_project(project_id: int, db_path: Path | str | None = None) -> None:
    """Delete a student project record."""
    init_db(db_path)
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM projects WHERE id = ?", (int(project_id),))


def list_student_projects(
    student_id: int, db_path: Path | str | None = None
) -> list[dict[str, Any]]:
    """Return all projects saved for a student (newest first)."""
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM projects WHERE student_id = ? ORDER BY updated_at DESC, id DESC",
            (int(student_id),),
        ).fetchall()
    return [dict(r) for r in rows]


# ------------------------------------------------------------------------------
# Certificates CRUD (Optional supplemental records linked to student_id)
# ------------------------------------------------------------------------------


def validate_certificate_upload(file_name: str, file_bytes: bytes) -> None:
    """Validate uploaded certificate file extension and maximum size (5 MB)."""
    ext = Path(file_name).suffix.lower()
    if ext not in ALLOWED_CERTIFICATE_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{ext}'. Allowed types: PDF, PNG, JPG, JPEG."
        )
    if not file_bytes:
        raise ValueError("Uploaded certificate file is empty.")
    if len(file_bytes) > MAX_CERTIFICATE_SIZE_BYTES:
        raise ValueError("Certificate file exceeds the 5 MB size limit.")


def save_certificate_file(
    student_id: int, file_name: str, file_bytes: bytes, uploads_dir: Path | None = None
) -> str:
    """Validate and save an uploaded certificate PDF/image under data/uploads/student_<id>/."""
    validate_certificate_upload(file_name, file_bytes)
    base_dir = uploads_dir if uploads_dir is not None else UPLOADS_DIR
    student_dir = base_dir / f"student_{int(student_id)}"
    student_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(file_name).name.replace(" ", "_")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    dest = student_dir / f"{stamp}_{safe_name}"
    dest.write_bytes(file_bytes)
    try:
        return str(dest.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(dest)


def add_certificate(
    student_id: int,
    certificate_name: str,
    issuing_organization: str,
    issue_date: str = "",
    certificate_link: str = "",
    file_name: str = "",
    file_path: str = "",
    db_path: Path | str | None = None,
) -> int:
    """Add a student certificate record."""
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO certificates (
                student_id, certificate_name, issuing_organization, issue_date,
                certificate_link, file_name, file_path, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(student_id),
                certificate_name.strip(),
                issuing_organization.strip(),
                issue_date.strip(),
                certificate_link.strip(),
                file_name.strip(),
                file_path.strip(),
                now_iso,
                now_iso,
            ),
        )
        return int(cursor.lastrowid)


def update_certificate(
    certificate_id: int,
    certificate_name: str,
    issuing_organization: str,
    issue_date: str = "",
    certificate_link: str = "",
    file_name: str | None = None,
    file_path: str | None = None,
    db_path: Path | str | None = None,
) -> None:
    """Update an existing certificate record."""
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        if file_name is not None and file_path is not None:
            conn.execute(
                """
                UPDATE certificates
                SET certificate_name = ?, issuing_organization = ?, issue_date = ?,
                    certificate_link = ?, file_name = ?, file_path = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    certificate_name.strip(),
                    issuing_organization.strip(),
                    issue_date.strip(),
                    certificate_link.strip(),
                    file_name.strip(),
                    file_path.strip(),
                    now_iso,
                    int(certificate_id),
                ),
            )
        else:
            conn.execute(
                """
                UPDATE certificates
                SET certificate_name = ?, issuing_organization = ?, issue_date = ?,
                    certificate_link = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    certificate_name.strip(),
                    issuing_organization.strip(),
                    issue_date.strip(),
                    certificate_link.strip(),
                    now_iso,
                    int(certificate_id),
                ),
            )


def delete_certificate(certificate_id: int, db_path: Path | str | None = None) -> None:
    """Delete a student certificate record (and uploaded file if inside data/uploads)."""
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT file_path FROM certificates WHERE id = ?", (int(certificate_id),)
        ).fetchone()
        conn.execute("DELETE FROM certificates WHERE id = ?", (int(certificate_id),))
    if row and row["file_path"]:
        candidate = PROJECT_ROOT / row["file_path"]
        if candidate.exists() and UPLOADS_DIR in candidate.parents:
            candidate.unlink(missing_ok=True)


def list_student_certificates(
    student_id: int, db_path: Path | str | None = None
) -> list[dict[str, Any]]:
    """Return all certificates saved for a student (newest first)."""
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM certificates WHERE student_id = ? ORDER BY updated_at DESC, id DESC",
            (int(student_id),),
        ).fetchall()
    return [dict(r) for r in rows]


# ------------------------------------------------------------------------------
# Saved Jobs & Application Tracker CRUD
# ------------------------------------------------------------------------------

JOB_APPLICATION_STATUSES: list[str] = [
    "Saved",
    "Applied",
    "Interview Scheduled",
    "Selected",
    "Rejected",
]


def _normalize_job_status(status: str) -> str:
    if status == "Interview":
        return "Interview Scheduled"
    return status if status in JOB_APPLICATION_STATUSES else "Saved"


def save_job_bookmark(
    *,
    student_id: int,
    external_id: str,
    title: str,
    company_name: str,
    location: str,
    work_mode: str,
    employment_type: str,
    experience_level: str,
    salary_stipend: str,
    duration: str,
    posted_date: str,
    source: str,
    apply_url: str,
    required_skills: list[str] | str,
    match_pct: float | None,
    match_category: str,
    status: str = "Saved",
    notes: str = "",
    db_path: Path | str | None = None,
) -> int:
    """Bookmark/save a job or internship for a student without creating duplicates."""
    init_db(db_path)
    status = _normalize_job_status(status)
    safe_match = float(match_pct) if match_pct is not None else -1.0
    skills_str = ", ".join(required_skills) if isinstance(required_skills, list) else str(required_skills)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")

    with _connect(db_path) as conn:
        existing = conn.execute(
            "SELECT id FROM saved_jobs WHERE student_id = ? AND external_id = ?",
            (int(student_id), str(external_id)),
        ).fetchone()
        if existing is not None:
            conn.execute(
                """
                UPDATE saved_jobs
                SET title = ?, company_name = ?, location = ?, work_mode = ?,
                    employment_type = ?, experience_level = ?, salary_stipend = ?,
                    duration = ?, posted_date = ?, source = ?, apply_url = ?,
                    required_skills = ?, match_pct = ?, match_category = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    title.strip(),
                    company_name.strip(),
                    location.strip(),
                    work_mode.strip(),
                    employment_type.strip(),
                    experience_level.strip(),
                    salary_stipend.strip(),
                    duration.strip(),
                    posted_date.strip(),
                    source.strip(),
                    apply_url.strip(),
                    skills_str,
                    safe_match,
                    match_category.strip(),
                    now_iso,
                    int(existing["id"]),
                ),
            )
            return int(existing["id"])

        cursor = conn.execute(
            """
            INSERT INTO saved_jobs (
                student_id, external_id, title, company_name, location, work_mode,
                employment_type, experience_level, salary_stipend, duration,
                posted_date, source, apply_url, required_skills, match_pct,
                match_category, status, notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(student_id),
                str(external_id),
                title.strip(),
                company_name.strip(),
                location.strip(),
                work_mode.strip(),
                employment_type.strip(),
                experience_level.strip(),
                salary_stipend.strip(),
                duration.strip(),
                posted_date.strip(),
                source.strip(),
                apply_url.strip(),
                skills_str,
                safe_match,
                match_category.strip(),
                status,
                notes.strip(),
                now_iso,
                now_iso,
            ),
        )
        return int(cursor.lastrowid)


def update_saved_job_status(
    saved_job_id: int,
    status: str,
    notes: str = "",
    applied_date: str | None = None,
    db_path: Path | str | None = None,
) -> None:
    """Manually update a saved job's application tracking status, date, and notes."""
    norm_status = "Interview Scheduled" if status == "Interview" else status
    if norm_status not in JOB_APPLICATION_STATUSES:
        raise ValueError(f"Invalid status '{status}'.")
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        if applied_date is not None:
            conn.execute(
                "UPDATE saved_jobs SET status = ?, notes = ?, applied_date = ?, updated_at = ? WHERE id = ?",
                (norm_status, notes.strip(), applied_date.strip(), now_iso, int(saved_job_id)),
            )
        else:
            conn.execute(
                "UPDATE saved_jobs SET status = ?, notes = ?, updated_at = ? WHERE id = ?",
                (norm_status, notes.strip(), now_iso, int(saved_job_id)),
            )


def delete_saved_job(saved_job_id: int, db_path: Path | str | None = None) -> None:
    """Remove a bookmarked job from saved_jobs."""
    init_db(db_path)
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM saved_jobs WHERE id = ?", (int(saved_job_id),))


def list_saved_jobs(
    student_id: int, db_path: Path | str | None = None
) -> list[dict[str, Any]]:
    """List all saved/bookmarked jobs for a student (newest first)."""
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM saved_jobs WHERE student_id = ? ORDER BY updated_at DESC, id DESC",
            (int(student_id),),
        ).fetchall()
    return [dict(r) for r in rows]


# ------------------------------------------------------------------------------
# Learning Roadmap Progress Persistence
# ------------------------------------------------------------------------------

ROADMAP_STATUSES: list[str] = ["Not Started", "Learning", "Completed"]


def upsert_roadmap_progress(
    *,
    student_id: int,
    target_company: str,
    target_role: str,
    stage: str,
    item_key: str,
    status: str,
    db_path: Path | str | None = None,
) -> None:
    """Save or update a student's learning roadmap item status."""
    if status == "In Progress":
        status = "Learning"
    if status not in ROADMAP_STATUSES:
        raise ValueError(f"Invalid roadmap status '{status}'.")
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO roadmap_progress (
                student_id, target_company, target_role, stage, item_key, status, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(student_id, target_company, target_role, item_key)
            DO UPDATE SET stage = excluded.stage,
                          status = excluded.status,
                          updated_at = excluded.updated_at
            """,
            (
                int(student_id),
                target_company.strip(),
                target_role.strip(),
                stage.strip(),
                item_key.strip(),
                status,
                now_iso,
            ),
        )


def get_roadmap_progress(
    student_id: int,
    target_company: str,
    target_role: str,
    db_path: Path | str | None = None,
) -> dict[str, str]:
    """Return {item_key: status} for a student's target company + role."""
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT item_key, status FROM roadmap_progress
            WHERE student_id = ? AND target_company = ? AND target_role = ?
            """,
            (int(student_id), target_company.strip(), target_role.strip()),
        ).fetchall()
    return {
        str(r["item_key"]): ("Learning" if r["status"] == "In Progress" else str(r["status"]))
        for r in rows
    }


# ------------------------------------------------------------------------------
# Optional Manually Added Student Skills
# ------------------------------------------------------------------------------


def add_student_skill(
    student_id: int,
    skill_name: str,
    skill_type: str = "Technical",
    db_path: Path | str | None = None,
) -> int:
    """Add an optional manually entered skill linked to student_id (deduplicated)."""
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    clean_name = skill_name.strip()
    with _connect(db_path) as conn:
        existing = conn.execute(
            "SELECT id FROM student_skills WHERE student_id = ? AND lower(skill_name) = ?",
            (int(student_id), clean_name.lower()),
        ).fetchone()
        if existing is not None:
            conn.execute(
                "UPDATE student_skills SET skill_name = ?, skill_type = ? WHERE id = ?",
                (clean_name, skill_type.strip(), int(existing["id"])),
            )
            return int(existing["id"])
        cursor = conn.execute(
            """
            INSERT INTO student_skills (student_id, skill_name, skill_type, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (int(student_id), clean_name, skill_type.strip(), now_iso),
        )
        return int(cursor.lastrowid)


def delete_student_skill(skill_id: int, db_path: Path | str | None = None) -> None:
    """Remove a manually added skill."""
    init_db(db_path)
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM student_skills WHERE id = ?", (int(skill_id),))


def list_student_skills(
    student_id: int, db_path: Path | str | None = None
) -> list[dict[str, Any]]:
    """List manually added skills for a student."""
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM student_skills WHERE student_id = ? ORDER BY id DESC",
            (int(student_id),),
        ).fetchall()
    return [dict(r) for r in rows]


def get_preference(
    pref_key: str, default: str = "", db_path: Path | str | None = None
) -> str:
    """Read a persisted application preference from SQLite."""
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT pref_value FROM app_preferences WHERE pref_key = ?",
            (pref_key.strip(),),
        ).fetchone()
    return str(row["pref_value"]) if row is not None else default


def set_preference(
    pref_key: str, pref_value: str, db_path: Path | str | None = None
) -> None:
    """Persist an application preference in SQLite across restarts."""
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO app_preferences (pref_key, pref_value, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(pref_key)
            DO UPDATE SET pref_value = excluded.pref_value, updated_at = excluded.updated_at
            """,
            (pref_key.strip(), str(pref_value).strip(), now_iso),
        )


