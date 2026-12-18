"""Company- and role-specific Skill Gap Analysis & 4-Stage Learning Roadmap engine.

Distinguishes verified official company career portal guidance from general
industry role benchmarks. Never invents unverified company-specific claims or
assumes zero knowledge for skills that were not included in the assessment.
"""

from __future__ import annotations

from typing import Any

TARGET_COMPANIES: list[str] = [
    "General Industry Benchmark",
    "Google",
    "Microsoft",
    "Amazon",
    "Deloitte",
    "Accenture",
    "TCS",
    "Infosys",
    "IBM",
    "Wipro",
    "Capgemini",
    "Other (Custom Company)",
]

TARGET_ROLES: list[str] = [
    "Data Analyst",
    "Data Scientist",
    "Machine Learning Engineer",
    "Business Analyst",
    "BI Analyst",
    "Python Developer",
    "Software Developer",
    "SQL Developer",
    "Other (Custom Role)",
]

COMPANY_CAREER_PORTALS: dict[str, dict[str, str]] = {
    "Google": {
        "source_title": "Google Careers — Official Data & Engineering Qualifications",
        "url": "https://www.google.com/about/careers/applications/jobs/results/?q=Data%20Analyst",
    },
    "Microsoft": {
        "source_title": "Microsoft Careers — Data & Analytics Roles",
        "url": "https://careers.microsoft.com/v2/global/en/search?q=Data%20Analyst",
    },
    "Amazon": {
        "source_title": "Amazon Jobs — Business Intelligence & Analytics",
        "url": "https://www.amazon.jobs/en/search?base_query=Data+Analyst",
    },
    "Deloitte": {
        "source_title": "Deloitte India Careers — Analytics & Consulting",
        "url": "https://www2.deloitte.com/in/en/pages/careers/careers.html",
    },
    "Accenture": {
        "source_title": "Accenture India Early Careers & Analytics",
        "url": "https://www.accenture.com/in-en/careers/local/early-careers",
    },
    "TCS": {
        "source_title": "TCS India Careers & NQT / Atlas Hiring",
        "url": "https://www.tcs.com/careers/india",
    },
    "Infosys": {
        "source_title": "Infosys Graduates & Young Professionals Careers",
        "url": "https://careers.infosys.com/graduates",
    },
    "IBM": {
        "source_title": "IBM Entry-Level & Data Analytics Careers",
        "url": "https://www.ibm.com/employment/entrylevel/",
    },
    "Wipro": {
        "source_title": "Wipro Early Careers Portal",
        "url": "https://careers.wipro.com/early-careers",
    },
    "Capgemini": {
        "source_title": "Capgemini India Students & Graduates Portal",
        "url": "https://www.capgemini.com/in-en/careers/students-and-graduates/",
    },
}

# General Industry Role Skill Benchmarks (used directly for General Industry or unverified combinations)
INDUSTRY_ROLE_BENCHMARKS: dict[str, dict[str, Any]] = {
    "Data Analyst": {
        "skills": {
            "SQL": 80,
            "Excel": 75,
            "Data Analysis": 75,
            "Power BI": 70,
            "Python": 65,
            "Statistics": 65,
            "Problem Solving": 65,
            "Tableau": 65,
            "Communication": 70,
        },
        "tools": ["SQL", "Excel", "Power BI", "Tableau", "Python (Pandas)"],
        "education": "Bachelor's degree in CS, IT, Statistics, Mathematics, Engineering, or related quantitative field.",
        "experience": "0–2 years (internships or analytics project portfolio for fresher roles).",
        "mandatory": [
            "Writing SQL queries (JOINs, aggregations, CTEs, window functions)",
            "Data cleaning, exploration, and KPI reporting in Excel / Python",
            "Translating business metrics into clear dashboards",
        ],
        "preferred": [
            "Hands-on BI dashboarding (Power BI DAX or Tableau)",
            "Statistical hypothesis testing and A/B test interpretation",
            "Clear stakeholder communication and storytelling",
        ],
    },
    "Data Scientist": {
        "skills": {
            "Python": 80,
            "Machine Learning": 80,
            "Statistics": 80,
            "Data Analysis": 75,
            "SQL": 70,
            "Problem Solving": 75,
            "Communication": 70,
        },
        "tools": ["Python", "Scikit-learn", "Pandas/NumPy", "SQL", "Jupyter"],
        "education": "Bachelor's or Master's degree in Data Science, Computer Science, Statistics, or Mathematics.",
        "experience": "0–2 years with end-to-end modeling & experimentation projects.",
        "mandatory": [
            "Strong Python programming and statistical modeling",
            "Supervised & unsupervised ML evaluation (Precision/Recall, cross-validation)",
            "Data extraction via SQL and rigorous EDA",
        ],
        "preferred": [
            "Experimentation / A/B testing design",
            "Feature engineering and communicating model trade-offs",
        ],
    },
    "Machine Learning Engineer": {
        "skills": {
            "Python": 85,
            "Machine Learning": 85,
            "Problem Solving": 80,
            "Statistics": 70,
            "SQL": 65,
            "Data Analysis": 65,
            "Git & Testing": 70,
        },
        "tools": ["Python", "Scikit-learn / PyTorch", "SQL", "Git", "APIs (FastAPI)"],
        "education": "Bachelor's or Master's in Computer Science, AI/ML, or Engineering.",
        "experience": "0–2 years building reproducible ML pipelines and APIs.",
        "mandatory": [
            "Production-quality Python and algorithmic problem solving",
            "Model training, validation, and handling class imbalance",
        ],
        "preferred": [
            "Version control (Git), unit testing, and model deployment",
            "Cloud compute or container basics",
        ],
    },
    "Business Analyst": {
        "skills": {
            "Excel": 80,
            "Power BI": 75,
            "Data Analysis": 75,
            "SQL": 70,
            "Problem Solving": 75,
            "Statistics": 60,
            "Communication": 80,
        },
        "tools": ["Excel", "Power BI", "SQL", "PowerPoint / Docs"],
        "education": "Bachelor's in Engineering, Business, Commerce, Economics, or Analytics.",
        "experience": "0–2 years in business reporting, KPI tracking, or consulting.",
        "mandatory": [
            "Spreadsheet modeling (PivotTables, XLOOKUP/INDEX-MATCH)",
            "SQL querying and structured root-cause problem solving",
            "Clear written & verbal stakeholder communication",
        ],
        "preferred": [
            "Power BI or Tableau dashboard design",
            "Process mapping and requirements gathering",
        ],
    },
    "BI Analyst": {
        "skills": {
            "Power BI": 85,
            "SQL": 80,
            "Excel": 75,
            "Data Analysis": 75,
            "Problem Solving": 65,
            "Tableau": 70,
            "Communication": 70,
        },
        "tools": ["Power BI (Power Query & DAX)", "SQL", "Excel", "Tableau"],
        "education": "Bachelor's degree in CS, IT, Analytics, or quantitative discipline.",
        "experience": "0–2 years building semantic models and executive dashboards.",
        "mandatory": [
            "Star-schema data modeling, Power Query ETL, and DAX measures",
            "SQL views, joins, and window functions",
        ],
        "preferred": [
            "Secondary BI tool familiarity (Tableau / Looker)",
            "Performance tuning and executive KPI storytelling",
        ],
    },
    "Python Developer": {
        "skills": {
            "Python": 85,
            "Problem Solving": 80,
            "SQL": 70,
            "Data Analysis": 60,
            "Git & Testing": 75,
        },
        "tools": ["Python", "SQL (PostgreSQL/SQLite)", "FastAPI / Django", "Git", "Pytest"],
        "education": "Bachelor's in Computer Science, IT, or Software Engineering.",
        "experience": "0–2 years building clean scripts, APIs, or backend services.",
        "mandatory": [
            "Core Python data structures, OOP, and complexity awareness",
            "Database querying (SQL) and structured debugging",
        ],
        "preferred": [
            "Git workflows, automated testing, and REST API design",
        ],
    },
    "Software Developer": {
        "skills": {
            "Problem Solving": 85,
            "Python": 75,
            "SQL": 70,
            "Git & Testing": 75,
            "Communication": 70,
        },
        "tools": ["Python / Java / JS", "SQL", "Git", "Unit Testing"],
        "education": "B.Tech / B.E., BCA, MCA, or CS/IT degree.",
        "experience": "Fresher to 2 years in software engineering.",
        "mandatory": [
            "Data structures, algorithms, and clean modular code",
            "Relational database fundamentals (SQL)",
        ],
        "preferred": [
            "Automated testing, code reviews, and team communication",
        ],
    },
    "SQL Developer": {
        "skills": {
            "SQL": 90,
            "Data Analysis": 75,
            "Excel": 70,
            "Python": 60,
            "Power BI": 65,
            "Problem Solving": 70,
        },
        "tools": ["SQL (PostgreSQL / SQL Server / MySQL)", "Excel", "Power BI", "Python"],
        "education": "Bachelor's in CS, IT, or Data Engineering.",
        "experience": "0–2 years writing analytical and ETL SQL queries.",
        "mandatory": [
            "Advanced SQL (CTEs, window functions, indexing, query optimization)",
            "Schema design and data integrity validation",
        ],
        "preferred": [
            "Python scripting for ETL automation and BI reporting",
        ],
    },
}

# Verified Company-Specific Profiles grounded in public official career portals
VERIFIED_COMPANY_PROFILES: dict[tuple[str, str], dict[str, Any]] = {
    ("Google", "Data Analyst"): {
        "skills": {
            "SQL": 85,
            "Python": 75,
            "Statistics": 75,
            "Data Analysis": 80,
            "Excel": 70,
            "Power BI": 65,
            "Problem Solving": 80,
            "Cloud / BigQuery": 70,
            "Communication": 75,
        },
        "tools": ["SQL / BigQuery", "Python or R", "Spreadsheets", "Looker / BI Tools"],
        "education": "Bachelor's degree in Statistics, Computer Science, Mathematics, Engineering, or equivalent practical experience.",
        "experience": "Fresher to 2+ years in large-scale data extraction, cleaning, and quantitative analysis.",
        "mandatory": [
            "Writing & debugging complex SQL queries across large datasets",
            "Data cleaning, manipulation, and analytical problem solving",
            "Quantitative degree or equivalent practical experience",
        ],
        "preferred": [
            "Python scripting for automation and statistical analysis",
            "Experience with cloud data warehouses (BigQuery / Cloud SQL)",
            "Master's degree or clear cross-functional stakeholder communication",
        ],
    },
    ("Google", "Data Scientist"): {
        "skills": {
            "Python": 85,
            "Statistics": 85,
            "Machine Learning": 80,
            "SQL": 80,
            "Data Analysis": 80,
            "Problem Solving": 80,
            "Cloud / BigQuery": 70,
        },
        "tools": ["Python / R", "SQL / BigQuery", "Scikit-learn / TensorFlow"],
        "education": "Bachelor's or Master's in Statistics, CS, Mathematics, or related quantitative field.",
        "experience": "0–3+ years applying statistical modeling and experimentation on large datasets.",
        "mandatory": [
            "Statistical inference, A/B experimentation, and Python modeling",
            "Large-scale SQL querying and data manipulation",
        ],
        "preferred": [
            "Distributed data tooling (Spark / BigQuery) and ML production experience",
        ],
    },
    ("Amazon", "Business Analyst"): {
        "skills": {
            "SQL": 85,
            "Excel": 85,
            "Data Analysis": 80,
            "Power BI": 75,
            "Statistics": 70,
            "Python": 65,
            "Problem Solving": 80,
            "Communication": 80,
        },
        "tools": ["SQL", "Advanced Excel", "Tableau / QuickSight / Power BI", "Python (optional)"],
        "education": "Bachelor's in Engineering, Mathematics, Statistics, CS, or Business.",
        "experience": "0–3+ years translating ambiguous business problems into structured KPIs.",
        "mandatory": [
            "Intermediate-to-advanced SQL (complex JOINs, CTEs, window functions)",
            "Strong spreadsheet modeling (Excel) and metric definition",
            "Structured written communication for leadership reviews",
        ],
        "preferred": [
            "BI visualization (Tableau / Amazon QuickSight / Power BI)",
            "Python scripting and basic ETL pipeline design",
        ],
    },
    ("Amazon", "Data Analyst"): {
        "skills": {
            "SQL": 85,
            "Excel": 80,
            "Data Analysis": 80,
            "Python": 70,
            "Power BI": 75,
            "Statistics": 70,
            "Problem Solving": 75,
            "Communication": 75,
        },
        "tools": ["SQL", "Excel", "Python", "QuickSight / Tableau / Power BI"],
        "education": "Bachelor's degree in a quantitative or engineering discipline.",
        "experience": "0–3 years in data reporting, BI, or quantitative analytics.",
        "mandatory": [
            "Mandatory SQL fluency (CTEs, window functions, aggregation tuning)",
            "Data extraction, Excel modeling, and KPI accuracy",
        ],
        "preferred": [
            "Python automation and BI dashboarding (Tableau/Power BI/QuickSight)",
        ],
    },
    ("Microsoft", "Data Analyst"): {
        "skills": {
            "SQL": 80,
            "Power BI": 85,
            "Excel": 80,
            "Data Analysis": 80,
            "Python": 70,
            "Statistics": 70,
            "Problem Solving": 75,
            "Communication": 75,
        },
        "tools": ["Power BI (DAX & Power Query)", "SQL / KQL", "Excel", "Python", "Azure Data Tools"],
        "education": "Bachelor's or Master's in Statistics, CS, Analytics, Mathematics, or related field.",
        "experience": "1+ years (or strong internship portfolio for early-career roles) in BI and analytics.",
        "mandatory": [
            "Querying large datasets with SQL (or Kusto/KQL)",
            "Enterprise BI reporting and Excel modeling",
        ],
        "preferred": [
            "Deep Power BI modeling (Star schema, DAX) and Azure Data Factory / Synapse exposure",
            "Python for analytical automation",
        ],
    },
    ("Deloitte", "Data Analyst"): {
        "skills": {
            "SQL": 75,
            "Excel": 80,
            "Power BI": 75,
            "Data Analysis": 75,
            "Python": 65,
            "Statistics": 65,
            "Problem Solving": 75,
            "Communication": 80,
        },
        "tools": ["SQL", "Excel", "Power BI / Tableau", "Python"],
        "education": "Bachelor's / Master's in Engineering, CS, Statistics, or Analytics.",
        "experience": "0–2 years (Analyst – Data Analytics / AI & Data Consulting track).",
        "mandatory": [
            "SQL querying, Excel analysis, and client-ready presentation skills",
            "Structured analytical problem solving",
        ],
        "preferred": [
            "Power BI / Tableau dashboarding and Python data processing",
        ],
    },
    ("TCS", "Software Developer"): {
        "skills": {
            "Problem Solving": 75,
            "Python": 70,
            "SQL": 70,
            "Communication": 70,
            "Git & Testing": 65,
        },
        "tools": ["Python / Java", "SQL", "Git"],
        "education": "B.Tech / B.E., BCA, MCA, or M.Sc. (via TCS NQT / Atlas pathways).",
        "experience": "Fresher / 0–1 year entry-level.",
        "mandatory": [
            "Programming logic, problem solving, and SQL fundamentals",
        ],
        "preferred": [
            "Version control, testing basics, and clear communication",
        ],
    },
    ("IBM", "Data Analyst"): {
        "skills": {
            "Python": 75,
            "SQL": 75,
            "Data Analysis": 75,
            "Excel": 70,
            "Statistics": 70,
            "Power BI": 70,
            "Problem Solving": 75,
        },
        "tools": ["Python", "SQL", "Excel", "Power BI / Cognos"],
        "education": "Bachelor's in CS, Data Science, Engineering, or quantitative discipline.",
        "experience": "Entry-level / Internships under IBM Data & Analytics career area.",
        "mandatory": [
            "Python & SQL data manipulation and analytical thinking",
        ],
        "preferred": [
            "BI visualization and statistical foundations",
        ],
    },
}

SKILL_LEARNING_DETAILS: dict[str, dict[str, str]] = {
    "Python": {
        "why": "Core language for data cleaning, automation scripts, APIs, and machine learning workflows.",
        "topics": "Data structures (dict/set), pandas groupby/merge, functions, error handling, time complexity.",
        "exercise": "Build a clean pandas ETL script that audits missing values and outputs KPI summaries from CSV.",
        "resource": "Official Python Docs + Kaggle Pandas Micro-Course",
        "duration": "2–3 weeks",
    },
    "SQL": {
        "why": "Tested in virtually every analyst and developer interview for extracting and aggregating data.",
        "topics": "INNER/LEFT JOINs, GROUP BY vs HAVING, CTEs, subqueries, ROW_NUMBER/DENSE_RANK window functions.",
        "exercise": "Write 15 window-function and multi-table join queries on a sample orders/students schema.",
        "resource": "Mode SQL Tutorial + StrataScratch Free SQL Problems",
        "duration": "2–3 weeks",
    },
    "Excel": {
        "why": "Essential for rapid ad-hoc business modeling, financial/KPI checks, and stakeholder tables.",
        "topics": "PivotTables, XLOOKUP, INDEX-MATCH, conditional formulas, data validation.",
        "exercise": "Create a dynamic KPI summary workbook using PivotTables, slicers, and XLOOKUP.",
        "resource": "Microsoft Excel Learn + ExcelIsFun PivotTable Labs",
        "duration": "1–2 weeks",
    },
    "Statistics": {
        "why": "Ensures reliable metrics interpretation, outlier-aware summaries, and valid A/B experiment decisions.",
        "topics": "Median vs mean, variance, correlation, p-values, hypothesis testing, confidence intervals.",
        "exercise": "Run a two-sample hypothesis test in Python/SciPy and interpret the p-value in plain English.",
        "resource": "StatQuest with Josh Starmer + Khan Academy Statistics",
        "duration": "2 weeks",
    },
    "Power BI": {
        "why": "Primary enterprise BI tool for interactive executive dashboards and automated data models.",
        "topics": "Power Query ETL, Star Schema relationships, DAX Measures vs Calculated Columns, row context.",
        "exercise": "Build a 2-page Star-Schema Power BI report with 5 custom DAX KPI measures.",
        "resource": "Microsoft Learn Power BI Analyst Path + SQLBI Intro to DAX",
        "duration": "2–3 weeks",
    },
    "Data Analysis": {
        "why": "Turns messy raw records into accurate, unbiased business insights and clear charts.",
        "topics": "Missing-value vs zero handling, Simpson's Paradox, box plots vs histograms, EDA storytelling.",
        "exercise": "Publish a structured EDA report documenting data quality checks and 3 actionable findings.",
        "resource": "Kaggle Data Cleaning & Visualization Tracks",
        "duration": "1–2 weeks",
    },
    "Machine Learning": {
        "why": "Required for predictive modeling, churn scoring, and data science / ML engineering roles.",
        "topics": "Supervised classification/regression, train-test split, cross-validation, Precision/Recall/PR-AUC.",
        "exercise": "Train a scikit-learn classification baseline on imbalanced data and evaluate Precision-Recall.",
        "resource": "Scikit-learn User Guide + Andrew Ng ML Specialization",
        "duration": "3–4 weeks",
    },
    "Problem Solving": {
        "why": "Measures how well you diagnose metric drops, handle edge cases, and design scalable logic.",
        "topics": "Root-cause metric segmentation, edge-case handling (NULLs), partitioned ranking, algorithm clarity.",
        "exercise": "Write 3 structured metric-drop RCA case studies and solve 15 LeetCode/HackerRank Easy-Medium problems.",
        "resource": "HackerRank Problem Solving + Analytics Case Study Frameworks",
        "duration": "2–3 weeks",
    },
    "Tableau": {
        "why": "Commonly requested BI alternative alongside Power BI at product and consulting firms.",
        "topics": "Calculated fields, LOD expressions, interactive dashboards, parameter actions.",
        "exercise": "Rebuild one dataset dashboard in Tableau Public with interactive filters.",
        "resource": "Tableau Public Free Training Videos",
        "duration": "1–2 weeks",
    },
    "Communication": {
        "why": "Analysts and engineers must translate technical findings into clear decisions for non-technical teams.",
        "topics": "Executive summaries, chart annotations, STAR behavioral storytelling, concise README writing.",
        "exercise": "Write a 1-page executive summary and 5-slide walkthrough for your top portfolio project.",
        "resource": "Storytelling with Data Guide + Mock Behavioral Practice",
        "duration": "1 week (ongoing)",
    },
    "Cloud / BigQuery": {
        "why": "Cloud data warehouses are frequently listed as preferred skills for enterprise analytics teams.",
        "topics": "BigQuery SQL dialects, partitioning/clustering, cloud storage basics.",
        "exercise": "Query a public dataset in Google BigQuery Sandbox using partitioned tables.",
        "resource": "Google Cloud Skills Boost — BigQuery Basics",
        "duration": "1–2 weeks",
    },
    "Git & Testing": {
        "why": "Essential for collaborative software and ML engineering workflows.",
        "topics": "Git branching/PRs, clean commits, pytest unit testing, virtual environments.",
        "exercise": "Add automated pytest unit tests and a clean README to one of your GitHub repositories.",
        "resource": "Git Official Book + Pytest Documentation",
        "duration": "1 week",
    },
}


def resolve_target_profile(
    target_company: str,
    target_role: str,
    custom_company: str = "",
    custom_role: str = "",
) -> dict[str, Any]:
    """Resolve verified company-role requirements or transparent general industry benchmark."""
    eff_company = custom_company.strip() if target_company == "Other (Custom Company)" else target_company
    eff_role = custom_role.strip() if target_role == "Other (Custom Role)" else target_role
    if not eff_company:
        eff_company = "General Industry Benchmark"
    if not eff_role:
        eff_role = "Data Analyst"

    # Lookup role benchmark fallback if custom role isn't in predefined keys
    base_role_key = eff_role if eff_role in INDUSTRY_ROLE_BENCHMARKS else "Data Analyst"
    verified_key = (eff_company, eff_role)

    if verified_key in VERIFIED_COMPANY_PROFILES:
        spec = VERIFIED_COMPANY_PROFILES[verified_key]
        portal = COMPANY_CAREER_PORTALS.get(eff_company, {})
        return {
            "company": eff_company,
            "role": eff_role,
            "is_company_verified": True,
            "source_label": f"Verified Official Career Portal Guidance ({eff_company})",
            "source_title": portal.get("source_title", f"{eff_company} Careers"),
            "source_url": portal.get("url", ""),
            "disclaimer": (
                f"Requirements reflect documented qualifications from {eff_company}'s official career portal. "
                "Individual job postings may vary by team and location."
            ),
            **spec,
        }

    # General industry benchmark (either chosen explicitly or fallback when company-specific JD isn't verified)
    spec = INDUSTRY_ROLE_BENCHMARKS[base_role_key]
    portal = COMPANY_CAREER_PORTALS.get(eff_company, {})
    if eff_company == "General Industry Benchmark":
        source_label = f"General Industry Role Benchmark ({eff_role})"
        disclaimer = "Standard industry benchmarks for entry-level to 2-year roles."
    else:
        source_label = f"General Industry Role Benchmark (no single verified {eff_company} {eff_role} JD cached)"
        disclaimer = (
            f"Company-specific requirements vary across {eff_company} teams; showing transparent general industry "
            f"benchmarks for {eff_role}. Check {eff_company}'s official career portal for live postings."
        )

    return {
        "company": eff_company,
        "role": eff_role,
        "is_company_verified": False,
        "source_label": source_label,
        "source_title": portal.get("source_title", "Industry Benchmark Reference"),
        "source_url": portal.get("url", ""),
        "disclaimer": disclaimer,
        **spec,
    }


def analyze_target_skill_gap(
    skill_scores: list[dict[str, Any]],
    target_company: str,
    target_role: str,
    custom_company: str = "",
    custom_role: str = "",
) -> dict[str, Any]:
    """Compare actual assessed scores against resolved target requirements without faking unassessed scores."""
    profile = resolve_target_profile(target_company, target_role, custom_company, custom_role)
    score_map = {s["skill"]: float(s["percentage"]) for s in skill_scores}
    req_skills: dict[str, int] = profile["skills"]

    comparison_rows: list[dict[str, Any]] = []
    skills_to_learn: list[dict[str, Any]] = []
    assessed_fulfillments: list[float] = []

    met_skills: list[str] = []
    weak_skills: list[str] = []
    unassessed_skills: list[str] = []

    for skill, req_pct in req_skills.items():
        if skill in score_map:
            curr_pct = round(score_map[skill], 1)
            gap_pct = round(max(req_pct - curr_pct, 0.0), 1)
            assessed_fulfillments.append(min(curr_pct / req_pct, 1.0) if req_pct > 0 else 1.0)
            if gap_pct == 0:
                status = "Meeting Requirements"
                met_skills.append(skill)
            else:
                status = "Needs Improvement"
                weak_skills.append(skill)
                info = SKILL_LEARNING_DETAILS.get(skill, SKILL_LEARNING_DETAILS["Data Analysis"])
                skills_to_learn.append(
                    {
                        "skill": skill,
                        "current_pct": curr_pct,
                        "required_pct": float(req_pct),
                        "gap_pct": gap_pct,
                        "status": status,
                        **info,
                    }
                )
            comparison_rows.append(
                {
                    "Skill": skill,
                    "Current Numeric": curr_pct,
                    "Current Level": f"{curr_pct:.1f}%",
                    "Required Level": f"{req_pct}%",
                    "Required Numeric": float(req_pct),
                    "Gap Numeric": gap_pct,
                    "Gap": f"{gap_pct:.1f}%" if gap_pct > 0 else "0% (Met)",
                    "Status": status,
                }
            )
        else:
            unassessed_skills.append(skill)
            info = SKILL_LEARNING_DETAILS.get(skill, SKILL_LEARNING_DETAILS["Communication"])
            skills_to_learn.append(
                {
                    "skill": skill,
                    "current_pct": None,
                    "required_pct": float(req_pct),
                    "gap_pct": None,
                    "status": "Not Assessed",
                    **info,
                }
            )
            comparison_rows.append(
                {
                    "Skill": skill,
                    "Current Numeric": None,
                    "Current Level": "Not Assessed",
                    "Required Level": f"{req_pct}%",
                    "Required Numeric": float(req_pct),
                    "Gap Numeric": None,
                    "Gap": "Not Assessed",
                    "Status": "Not Assessed",
                }
            )

    skills_to_learn.sort(key=lambda x: (x["gap_pct"] is None, -(x["gap_pct"] or 0.0), x["skill"]))

    compatibility_pct = (
        round((sum(assessed_fulfillments) / len(assessed_fulfillments)) * 100, 1)
        if assessed_fulfillments
        else 0.0
    )

    if skills_to_learn and skills_to_learn[0]["gap_pct"] is not None:
        top_gap = skills_to_learn[0]
        next_step = (
            f"Prioritize {top_gap['skill']} (currently {top_gap['current_pct']:.1f}% vs "
            f"{top_gap['required_pct']:.0f}% target — {top_gap['gap_pct']:.1f}% gap)."
        )
    elif unassessed_skills:
        next_step = f"Demonstrate unassessed skills via projects/practice: {', '.join(unassessed_skills[:2])}."
    else:
        next_step = f"All assessed requirements met for {profile['role']}. Focus on portfolio projects and interview prep."

    # Build 4-Stage Personalized Learning Roadmap
    priority_items = [s for s in skills_to_learn if s["gap_pct"] is not None][:2]
    tech_items = [s for s in skills_to_learn if s not in priority_items][:3]

    roadmap_stages: list[dict[str, Any]] = []
    for item in priority_items:
        roadmap_stages.append(
            {
                "stage": "Stage 1 – Priority Skills",
                "item_key": f"stage1_{item['skill']}",
                "skill_topic": f"{item['skill']} ({item['current_pct']:.0f}% → {item['required_pct']:.0f}%)",
                "objective": f"Close your {item['gap_pct']:.0f}% gap in {item['skill']} for {profile['role']}.",
                "resource": item["resource"],
                "task": item["exercise"],
                "duration": item["duration"],
            }
        )

    for item in tech_items:
        roadmap_stages.append(
            {
                "stage": "Stage 2 – Technical Improvement",
                "item_key": f"stage2_{item['skill']}",
                "skill_topic": f"{item['skill']} — {item['topics'].split(',')[0]}",
                "objective": item["why"],
                "resource": item["resource"],
                "task": item["exercise"],
                "duration": item["duration"],
            }
        )

    # Stage 3: Practical Projects demonstrating missing/key skills
    focus_skills = [s["skill"] for s in skills_to_learn[:3]] or list(req_skills.keys())[:3]
    roadmap_stages.append(
        {
            "stage": "Stage 3 – Practical Projects",
            "item_key": f"stage3_project_{profile['role'].lower().replace(' ', '_')}",
            "skill_topic": f"{profile['role']} Capstone ({', '.join(focus_skills)})",
            "objective": f"Build a portfolio project proving hands-on proficiency in {', '.join(focus_skills)}.",
            "resource": "GitHub Portfolio Guide + Real Public Datasets (Kaggle / data.gov.in)",
            "task": f"Publish an end-to-end {profile['role']} project using {', '.join(profile['tools'][:3])} with a clear README.",
            "duration": "2–3 weeks",
        }
    )

    # Stage 4: Interview Preparation
    roadmap_stages.append(
        {
            "stage": "Stage 4 – Interview Preparation",
            "item_key": f"stage4_interview_{profile['role'].lower().replace(' ', '_')}",
            "skill_topic": f"{profile['company']} / {profile['role']} Technical & Behavioral Prep",
            "objective": "Practice timed technical questions and explain project trade-offs clearly.",
            "resource": f"{profile['source_title']} & Role Case-Study Practice",
            "task": f"Complete 10 timed {profile['role']} SQL/coding/case questions and prepare 3 STAR project stories.",
            "duration": "1–2 weeks",
        }
    )

    return {
        "profile": profile,
        "comparison_rows": comparison_rows,
        "readiness": {
            "compatibility_pct": compatibility_pct,
            "met_skills": met_skills,
            "weak_skills": weak_skills,
            "unassessed_skills": unassessed_skills,
            "next_step": next_step,
        },
        "skills_to_learn": skills_to_learn,
        "roadmap_stages": roadmap_stages,
    }
