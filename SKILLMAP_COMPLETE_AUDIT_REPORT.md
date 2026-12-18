# SkillMap – Complete Application Audit & Maintenance Report

**Audit Date:** 18 Dec 2026 (IST)  
**Project Root:** `d:\projects\skillmap`  
**Git Remote:** `https://github.com/Devanshi1211/SkillMap.git` (`main` at commit `b3709e3`)  
**Theme:** Burgundy + Blush Minimal & Premium (`#632C43`, `#7B3854`, `#A64D68`, `#E8B9C6`, `#FAF0F1`, `#FCF9F8`, `#D9AE75`)

---

## 1. Executive Summary Table

| Module | Status | Tested Details & Findings |
| :--- | :--- | :--- |
| **Frontend** | **PASS** | All `.py` files passed `py_compile`; all 7 active pages passed `AppTest` with `0` exceptions; live Streamlit server returned HTTP `200` on `/` and all 7 page URLs (`/student-profile`, `/skill-assessment`, `/student-dashboard`, `/career-recommendations`, `/skill-gap-improvement`, `/jobs-internships`, `/final-student-report`). |
| **Backend** | **PASS** | Tested `utils/database.py`, `utils/department_engine.py`, `utils/data_loader.py`, `utils/analysis.py`, `utils/job_portal.py`, and `utils/report_pdf.py` end-to-end against an isolated temporary SQLite DB (`SURVEY: 5 5`, `QS: 20`, `ASSESS: 70.0%`, `TOP_CAREER: Data Analyst 60.5%`, `GAP_ROWS: 7`, `PDF_BYTES: 65103`). |
| **Authentication** | **GAP / N/A** | No password-based Login, Registration, Forgot Password, JWT, or Sign Out confirmation flow exists in this codebase. Access uses the `Active Student Profile` selector in `pages/8_Student_Profile.py` (`st.session_state["active_student_id"]`). |
| **Database** | **PASS** | SQLite `data/skillmap.db` passed `PRAGMA integrity_check` (`ok`) and `PRAGMA foreign_key_check` (`[]`). Verified 10 tables (`students: 1`, `assessments: 1`, `assessment_answers: 20`, `app_preferences: 1`, `projects: 0`, `certificates: 0`, `saved_jobs: 0`, `roadmap_progress: 0`, `student_skills: 0`) and duplicate-email rejection (`ValueError`). |
| **ML / AI & Scoring** | **PASS** | 20-question department-aware assessment engine (`get_questions_for_student`, `evaluate_department_assessment`), multi-factor career matching (`recommend_careers_for_student`), and skill gap computation (`compute_general_skill_gap`) verified with real outputs and zero hardcoded dummy scores. |
| **Jobs & Internships** | **PASS** | Live feeds (`Remotive`, `Jobicy`, `Himalayas`, `Greenhouse`, `Lever`, `SmartRecruiters`, `Ashby`, `Python.org RSS`) fetched `870` India-eligible postings (`Devanshi Chauhan` Top 10: `9` Full-Time Jobs + `1` Internship, `65.3%–83.3%`). Multi-student isolation and Top-10 ranking tests passed. |
| **Reports & PDF** | **PASS** | `pages/15_Final_Student_Report.py` passed `AppTest` (`0` exceptions, `5` rendered opportunity cards with `Apply on Website ↗` links) and `generate_student_report_pdf()` produced a valid `65,103`-byte PDF. |
| **Security** | **PASS (with Auth Note)** | Zero hardcoded secrets, zero `eval()`/`exec()`, parameterized SQLite queries throughout (`database.py` line 184 `ALTER TABLE` uses only an internal hardcoded column tuple), `.gitignore` excludes `data/*.db`, `.env*`, `.streamlit/secrets.toml`, and `.venv/`. Optional `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` are read solely from `os.environ`. |
| **Deployment** | **READY (Push Pending)** | Live server `/_stcore/health` returned `200 ok`; `requirements.txt` (45 pinned packages) and `render.yaml` are present. `9` modified files (`app.py`, `assets/style.css`, `pages/8,12,13,15`, `utils/database,job_portal,ui.py`) are verified locally and await `git commit` + `git push` to `origin/main` before redeploying Streamlit Community Cloud. |

---

## 2. Modules & Features Verified

- **Student Profile (`pages/8_Student_Profile.py`):** Separate `First Name *` and `Last Name *` inputs, academic fields, career preferences, projects, certificates, and active profile switching; `AppTest` passed (`0` exceptions).
- **Skill Assessment (`pages/9_Skill_Assessment.py`):** 20-question department-customized MCQ workflow (`IT / Computer Science` and multi-department tracks); `AppTest` passed (`0` exceptions).
- **Student Dashboard (`pages/12_Student_Dashboard.py`):** `Hello, Devanshi! 👋` greeting, 5 equal-height KPI summary cards, 6 interactive Plotly visualizations with non-overlapping titles/legends; `AppTest` passed (`0` exceptions).
- **Career Recommendations (`pages/11_Career_Recommendations.py`):** Ranked suitability percentages backed by profile, assessment, and portfolio evidence; `AppTest` passed (`0` exceptions).
- **Skill Gap & Improvement (`pages/14_Skill_Gap_Analysis.py`):** Comparison table, missing-skill roadmap, and progress tracking; `AppTest` passed (`0` exceptions).
- **Jobs & Internships (`pages/13_Jobs_Internships.py`):** Top 10 India-eligible jobs and internships, 3 KPI summary cards, 5 filters, company logos with circular initial fallback, `Apply on Website ↗`, and expandable `View Details & Why It Matches`; `AppTest` passed (`0` exceptions).
- **Final Student Report (`pages/15_Final_Student_Report.py`):** Consolidated report header, 5 equal-height KPI cards, responsive Academic Profile grid, Section `05` (`05` rendered opportunity cards with `Apply on Website ↗` links), and PDF/CSV/Print exports; `AppTest` passed (`0` exceptions).
- **Sidebar & Navigation (`app.py`):** Settings button/link removed cleanly with full-width footer (`SkillMap v1.0`).

---

## 3. Bugs & Gaps Identified

1. **High (Architectural Gap — Missing User Authentication):** SkillMap does not currently implement password-based student login, registration, password hashing, Forgot Password, or protected-route enforcement. Any user with access to the app can switch profiles via the `Active Student Profile` dropdown.
2. **Medium (Uncommitted Local Changes):** `9` tracked files have local updates tested in this session that are not yet pushed to `https://github.com/Devanshi1211/SkillMap.git` (`origin/main` is still at `b3709e3`).
3. **Low (Cloud SQLite Persistence):** `data/skillmap.db` is SQLite; on free-tier cloud containers (Streamlit Community Cloud / Render Free), writes to local disk reset on container restart/redeploy.

---

## 4. Security & Performance Findings

- **SQL Injection:** All user-supplied database operations use parameterized `?` placeholders (`utils/database.py`).
- **XSS / HTML Rendering:** User-controlled values passed into HTML cards (`pages/12_Student_Dashboard.py`, `pages/13_Jobs_Internships.py`, `pages/15_Final_Student_Report.py`, `utils/ui.py`) are sanitized with `html.escape(...)`.
- **Secrets Management:** No credentials or API keys exist in source code or Git history; `.gitignore` excludes `.env*`, `.streamlit/secrets.toml`, `data/*.db`, and `data/uploads/`.
- **Performance:** Live ATS/API fetching uses `ThreadPoolExecutor` and `@st.cache_data(ttl=900)` in `pages/13_Jobs_Internships.py` and `pages/15_Final_Student_Report.py`.

---

## 5. Maintenance Recommendations

1. **Commit & Push Local Verified Changes:**
   ```powershell
   git add app.py assets/style.css pages/ utils/
   git commit -m "Apply Burgundy+Blush theme, Top 10 jobs/internships, and report fixes"
   git push origin main
   ```
2. **Add Authentication Before Multi-User Public Launch (Optional):** If deploying for real external students with private records, add password hashing (`bcrypt`/`argon2`) and session-gated login in `app.py` backed by a managed database (e.g., PostgreSQL/Supabase) so accounts and data persist across cloud redeploys.
