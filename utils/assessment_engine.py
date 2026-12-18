"""Skill Assessment 20-question MCQ bank, deterministic evaluation, career matching, and roadmap engine."""

from __future__ import annotations

from typing import Any

ASSESSED_SKILLS: list[str] = [
    "Python",
    "SQL",
    "Excel",
    "Statistics",
    "Power BI",
    "Data Analysis",
    "Machine Learning",
    "Problem Solving",
]

SKILL_CATEGORY_MAP: dict[str, str] = {
    "Python": "Programming & Query",
    "SQL": "Programming & Query",
    "Excel": "Analytics & BI Tools",
    "Power BI": "Analytics & BI Tools",
    "Statistics": "Quantitative & Data Foundations",
    "Data Analysis": "Quantitative & Data Foundations",
    "Machine Learning": "Applied AI & Modeling",
    "Problem Solving": "Analytical Reasoning",
}

# Exactly 20 unambiguous MCQs across all 8 skills (Easy, Medium, Hard)
QUESTION_BANK: list[dict[str, Any]] = [
    # --- Python (3) ---
    {
        "id": "PY_1",
        "skill": "Python",
        "difficulty": "Easy",
        "question": "Which built-in Python data structure stores unique, unordered elements and removes duplicates automatically?",
        "options": ["list", "tuple", "set", "dictionary key-value pair"],
        "answer": "set",
        "explanation": "A Python set stores distinct hashable items and automatically eliminates duplicate values.",
    },
    {
        "id": "PY_2",
        "skill": "Python",
        "difficulty": "Medium",
        "question": "In pandas, what does `df.groupby('Department')['Salary'].mean()` return?",
        "options": [
            "The overall mean salary across all rows",
            "A Series with the average salary for each Department",
            "A DataFrame sorted by Department alphabetically",
            "The count of non-null salaries per Department",
        ],
        "answer": "A Series with the average salary for each Department",
        "explanation": "Grouping by a column and aggregating a single numeric column with `.mean()` yields a pandas Series indexed by group keys.",
    },
    {
        "id": "PY_3",
        "skill": "Python",
        "difficulty": "Hard",
        "question": "What is the average-case time complexity of checking whether a key exists in a Python dictionary (`key in my_dict`)?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
        "answer": "O(1)",
        "explanation": "Python dictionaries use hash tables, providing average-case constant time O(1) lookups.",
    },
    # --- SQL (3) ---
    {
        "id": "SQL_1",
        "skill": "SQL",
        "difficulty": "Easy",
        "question": "Which SQL clause filters grouped results after an aggregation such as `COUNT()` or `SUM()`?",
        "options": ["WHERE", "HAVING", "ORDER BY", "DISTINCT"],
        "answer": "HAVING",
        "explanation": "`WHERE` filters rows before grouping, whereas `HAVING` filters groups after `GROUP BY` and aggregate functions.",
    },
    {
        "id": "SQL_2",
        "skill": "SQL",
        "difficulty": "Medium",
        "question": "Which join returns all rows from the left table and matching rows from the right table (or NULL when no match exists)?",
        "options": ["INNER JOIN", "LEFT JOIN", "CROSS JOIN", "SELF JOIN"],
        "answer": "LEFT JOIN",
        "explanation": "`LEFT JOIN` preserves every row from the left table and fills unmatched right-side columns with NULL.",
    },
    {
        "id": "SQL_3",
        "skill": "SQL",
        "difficulty": "Hard",
        "question": "Which SQL window function assigns consecutive ranks without gaps when two rows tie?",
        "options": ["ROW_NUMBER()", "RANK()", "DENSE_RANK()", "NTILE(4)"],
        "answer": "DENSE_RANK()",
        "explanation": "`DENSE_RANK()` gives tied rows the same rank and assigns the next integer without skipping numbers.",
    },
    # --- Excel (2) ---
    {
        "id": "EX_1",
        "skill": "Excel",
        "difficulty": "Easy",
        "question": "Which Excel feature summarizes large tabular datasets interactively by rows, columns, and aggregated values?",
        "options": ["Conditional Formatting", "PivotTable", "Data Validation", "Goal Seek"],
        "answer": "PivotTable",
        "explanation": "PivotTables quickly group, slice, and aggregate large spreadsheets without writing complex formulas.",
    },
    {
        "id": "EX_2",
        "skill": "Excel",
        "difficulty": "Medium",
        "question": "In `=VLOOKUP(A2, D2:F50, 3, FALSE)`, what does the `FALSE` argument specify?",
        "options": [
            "Approximate match sorted ascending",
            "Exact match lookup",
            "Case-sensitive text comparison",
            "Return the row number instead of value",
        ],
        "answer": "Exact match lookup",
        "explanation": "Setting the 4th VLOOKUP argument to `FALSE` (or 0) requires an exact match.",
    },
    # --- Statistics (3) ---
    {
        "id": "ST_1",
        "skill": "Statistics",
        "difficulty": "Easy",
        "question": "Which measure of central tendency is least affected by extreme salary outliers?",
        "options": ["Arithmetic Mean", "Median", "Range", "Variance"],
        "answer": "Median",
        "explanation": "The median depends only on the middle position(s) of sorted data, making it robust to extreme outliers.",
    },
    {
        "id": "ST_2",
        "skill": "Statistics",
        "difficulty": "Medium",
        "question": "In hypothesis testing, if the p-value is 0.02 and the significance level (alpha) is 0.05, what is the standard decision?",
        "options": [
            "Reject the null hypothesis",
            "Accept the null hypothesis as proven",
            "Increase the p-value to 0.05",
            "Conclude the sample size is too large",
        ],
        "answer": "Reject the null hypothesis",
        "explanation": "When p-value <= alpha (0.02 <= 0.05), there is sufficient statistical evidence to reject the null hypothesis.",
    },
    {
        "id": "ST_3",
        "skill": "Statistics",
        "difficulty": "Hard",
        "question": "What does a Pearson correlation coefficient of r = -0.85 between two variables indicate?",
        "options": [
            "No meaningful linear relationship",
            "Strong negative linear relationship",
            "Strong positive causal relationship",
            "85% of observations are invalid",
        ],
        "answer": "Strong negative linear relationship",
        "explanation": "Values close to -1 indicate a strong inverse linear association (correlation alone does not imply causation).",
    },
    # --- Power BI (2) ---
    {
        "id": "PBI_1",
        "skill": "Power BI",
        "difficulty": "Easy",
        "question": "Which Power BI component is used to clean, transform, and shape raw data before loading it into the model?",
        "options": ["Power Query Editor", "Bookmarks Pane", "Report Tooltip", "Q&A Visual"],
        "answer": "Power Query Editor",
        "explanation": "Power Query Editor handles ETL steps (filtering, splitting, unpivoting, type casting) before data enters the model.",
    },
    {
        "id": "PBI_2",
        "skill": "Power BI",
        "difficulty": "Hard",
        "question": "Which data modeling schema is generally recommended in Power BI for optimal performance and clear filter propagation?",
        "options": [
            "Star schema with central fact tables and surrounding dimension tables",
            "Single wide flat table with duplicated attributes",
            "Many-to-many bidirectional links across all tables",
            "Circular table relationships",
        ],
        "answer": "Star schema with central fact tables and surrounding dimension tables",
        "explanation": "A Star schema simplifies DAX, avoids ambiguous filter paths, and optimizes VertiPaq compression.",
    },
    # --- Data Analysis (3) ---
    {
        "id": "DA_1",
        "skill": "Data Analysis",
        "difficulty": "Easy",
        "question": "Why should undisclosed or missing salary records NOT be replaced with 0 before calculating average salary?",
        "options": [
            "Replacing missing salaries with 0 artificially pulls down the mean and distorts insights",
            "Databases reject numeric 0 values",
            "Zero values prevent bar charts from rendering",
            "Missing values always represent unpaid internships",
        ],
        "answer": "Replacing missing salaries with 0 artificially pulls down the mean and distorts insights",
        "explanation": "Missingness is distinct from zero; imputing 0 biases central tendency and spread downward.",
    },
    {
        "id": "DA_2",
        "skill": "Data Analysis",
        "difficulty": "Medium",
        "question": "Which chart type is best suited for comparing the distribution, median, and outliers of ratings across multiple skills?",
        "options": ["Box plot", "Pie chart", "3D funnel chart", "Stacked area chart"],
        "answer": "Box plot",
        "explanation": "Box plots summarize median, interquartile range, spread, and outliers cleanly across categories.",
    },
    {
        "id": "DA_3",
        "skill": "Data Analysis",
        "difficulty": "Hard",
        "question": "Overall conversion rates rise even though conversion fell in every individual city segment. What is this phenomenon called?",
        "options": [
            "Simpson's Paradox",
            "Overfitting",
            "Multicollinearity",
            "Selection bias",
        ],
        "answer": "Simpson's Paradox",
        "explanation": "Simpson's Paradox occurs when a trend appears in aggregated data but reverses within subgroups due to differing group weights.",
    },
    # --- Machine Learning (2) ---
    {
        "id": "ML_1",
        "skill": "Machine Learning",
        "difficulty": "Easy",
        "question": "Predicting whether a customer will churn (Yes/No) from historical behavior is an example of:",
        "options": [
            "Supervised Classification",
            "Unsupervised Clustering",
            "Dimensionality Reduction",
            "Association Rule Mining",
        ],
        "answer": "Supervised Classification",
        "explanation": "Churn prediction maps labeled input features to discrete categories (Yes/No), which is supervised classification.",
    },
    {
        "id": "ML_2",
        "skill": "Machine Learning",
        "difficulty": "Hard",
        "question": "When predicting a rare fraud event (1% positive class), why is overall Accuracy misleading and what metric is better?",
        "options": [
            "A model predicting 'Not Fraud' always gets 99% accuracy; Precision, Recall, and PR-AUC are more informative",
            "Accuracy cannot be computed for binary classification",
            "Mean Squared Error (MSE) is used instead of Precision",
            "R-squared measures class imbalance directly",
        ],
        "answer": "A model predicting 'Not Fraud' always gets 99% accuracy; Precision, Recall, and PR-AUC are more informative",
        "explanation": "Imbalanced datasets require Precision, Recall, F1, or PR-AUC to evaluate minority-class detection.",
    },
    # --- Problem Solving (2) ---
    {
        "id": "PS_1",
        "skill": "Problem Solving",
        "difficulty": "Easy",
        "question": "A dashboard shows a sudden 40% drop in daily signups starting yesterday. What is the best first analytical step?",
        "options": [
            "Verify data pipeline freshness and segment the drop by platform, region, and acquisition channel",
            "Immediately remove yesterday's data as an outlier",
            "Change the chart color to highlight the drop",
            "Retrain a machine learning model on the new data",
        ],
        "answer": "Verify data pipeline freshness and segment the drop by platform, region, and acquisition channel",
        "explanation": "Good root-cause analysis rules out instrumentation/ETL issues first, then isolates affected segments.",
    },
    {
        "id": "PS_2",
        "skill": "Problem Solving",
        "difficulty": "Hard",
        "question": "You must rank top 3 products by revenue within each category in a large table. Which approach is cleanest and scales well?",
        "options": [
            "Aggregate revenue by (category, product), apply a partitioned window rank (DENSE_RANK/ROW_NUMBER), and filter rank <= 3",
            "Export the full raw table to Excel and sort manually every day",
            "Run a separate query per category manually",
            "Use a pie chart across all products without filtering",
        ],
        "answer": "Aggregate revenue by (category, product), apply a partitioned window rank (DENSE_RANK/ROW_NUMBER), and filter rank <= 3",
        "explanation": "Pre-aggregating then partitioning with window ranking is concise, reproducible, and scales to large datasets.",
    },
]

# Required proficiency (%) per target career role across assessed skills
CAREER_ROLE_PROFILES: dict[str, dict[str, Any]] = {
    "Data Analyst": {
        "required_skills": {
            "SQL": 70,
            "Excel": 70,
            "Data Analysis": 70,
            "Power BI": 65,
            "Statistics": 60,
            "Python": 60,
            "Problem Solving": 65,
        },
        "summary": "Turns raw business datasets into clear dashboards, SQL queries, and KPI insights.",
    },
    "Data Scientist": {
        "required_skills": {
            "Python": 75,
            "Machine Learning": 75,
            "Statistics": 75,
            "Data Analysis": 70,
            "SQL": 65,
            "Problem Solving": 70,
        },
        "summary": "Builds predictive models, designs statistical experiments, and extracts insights in Python/SQL.",
    },
    "Machine Learning Engineer": {
        "required_skills": {
            "Python": 80,
            "Machine Learning": 80,
            "Statistics": 70,
            "Problem Solving": 75,
            "SQL": 60,
        },
        "summary": "Designs, evaluates, and productionizes scalable machine learning systems.",
    },
    "Business Analyst": {
        "required_skills": {
            "Excel": 75,
            "Power BI": 70,
            "Data Analysis": 70,
            "Problem Solving": 70,
            "SQL": 65,
            "Statistics": 60,
        },
        "summary": "Bridges business stakeholders and analytics through KPI reporting, Excel, and BI tools.",
    },
    "BI Analyst": {
        "required_skills": {
            "Power BI": 80,
            "SQL": 75,
            "Excel": 70,
            "Data Analysis": 70,
            "Problem Solving": 60,
        },
        "summary": "Models star schemas, authors DAX measures, and builds executive Power BI dashboards.",
    },
    "Python Developer": {
        "required_skills": {
            "Python": 85,
            "Problem Solving": 75,
            "SQL": 65,
            "Data Analysis": 55,
        },
        "summary": "Develops clean backend services, automation scripts, and data pipelines in Python.",
    },
    "Software Developer": {
        "required_skills": {
            "Problem Solving": 80,
            "Python": 75,
            "SQL": 65,
        },
        "summary": "Designs modular software systems, algorithms, and database-backed applications.",
    },
}

SKILL_ROADMAP_GUIDANCE: dict[str, dict[str, str]] = {
    "Python": {
        "focus": "Data structures, functions, pandas DataFrames, and clean scripting",
        "practice": "Solve 15 Python data manipulation exercises in pandas and build one CSV-to-insights script.",
    },
    "SQL": {
        "focus": "Joins, GROUP BY/HAVING, CTEs, and window functions (RANK, DENSE_RANK)",
        "practice": "Write 20 analytical SQL queries against a multi-table sales/student database.",
    },
    "Excel": {
        "focus": "PivotTables, XLOOKUP/INDEX-MATCH, and data validation",
        "practice": "Build an interactive KPI workbook with PivotTables, slicers, and dynamic lookups.",
    },
    "Statistics": {
        "focus": "Distributions, median vs mean, correlation, and hypothesis testing (p-values)",
        "practice": "Perform an A/B test or hypothesis walkthrough on a real survey dataset.",
    },
    "Power BI": {
        "focus": "Power Query ETL, Star Schema modeling, and DAX Measures",
        "practice": "Build a 2-page Power BI report with a star schema and 5 custom DAX measures.",
    },
    "Data Analysis": {
        "focus": "Data cleaning, handling missingness vs zero, and choosing accurate charts",
        "practice": "Publish an end-to-end EDA notebook documenting data cleaning decisions and insights.",
    },
    "Machine Learning": {
        "focus": "Train/test splitting, classification vs regression, and imbalanced metrics",
        "practice": "Train and evaluate a scikit-learn baseline model with Precision/Recall and confusion matrix.",
    },
    "Problem Solving": {
        "focus": "Root-cause segmentation, edge-case handling, and scalable analytical workflows",
        "practice": "Document 3 business case studies breaking down ambiguous metrics drops step by step.",
    },
}


def find_unanswered_questions(answers_by_id: dict[str, str | None]) -> list[int]:
    """Return 1-based question numbers that have not been answered."""
    unanswered: list[int] = []
    for idx, q in enumerate(QUESTION_BANK, start=1):
        choice = answers_by_id.get(q["id"])
        if choice is None or str(choice).strip() == "":
            unanswered.append(idx)
    return unanswered


def classify_performance_level(percentage: float) -> str:
    """Map actual percentage score to a transparent performance tier."""
    if percentage >= 85.0:
        return "Advanced"
    if percentage >= 70.0:
        return "Proficient"
    if percentage >= 50.0:
        return "Developing"
    return "Foundational"


def evaluate_assessment(answers_by_id: dict[str, str | None]) -> dict[str, Any]:
    """Score the 20-question assessment strictly from actual submitted answers."""
    question_results: list[dict[str, Any]] = []
    skill_buckets: dict[str, dict[str, int]] = {
        skill: {"correct": 0, "total": 0} for skill in ASSESSED_SKILLS
    }

    correct_count = 0
    for q in QUESTION_BANK:
        selected = answers_by_id.get(q["id"])
        is_correct = selected is not None and selected == q["answer"]
        if is_correct:
            correct_count += 1
            skill_buckets[q["skill"]]["correct"] += 1
        skill_buckets[q["skill"]]["total"] += 1

        question_results.append(
            {
                "question_id": q["id"],
                "skill": q["skill"],
                "difficulty": q["difficulty"],
                "question": q["question"],
                "selected_option": selected,
                "correct_option": q["answer"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
            }
        )

    total_questions = len(QUESTION_BANK)
    incorrect_count = total_questions - correct_count
    percentage = round((correct_count / total_questions) * 100, 1) if total_questions else 0.0

    skill_scores: list[dict[str, Any]] = []
    for skill in ASSESSED_SKILLS:
        c = skill_buckets[skill]["correct"]
        t = skill_buckets[skill]["total"]
        pct = round((c / t) * 100, 1) if t else 0.0
        prof_5 = round((c / t) * 5, 2) if t else 0.0
        skill_scores.append(
            {
                "skill": skill,
                "correct": c,
                "total": t,
                "percentage": pct,
                "rating_5": prof_5,
            }
        )

    sorted_desc = sorted(skill_scores, key=lambda s: (-s["percentage"], s["skill"]))
    sorted_asc = sorted(skill_scores, key=lambda s: (s["percentage"], s["skill"]))
    max_pct = sorted_desc[0]["percentage"] if sorted_desc else 0.0
    min_pct = sorted_asc[0]["percentage"] if sorted_asc else 0.0

    strongest_skills = [s["skill"] for s in sorted_desc if s["percentage"] == max_pct]
    weakest_skills = [s["skill"] for s in sorted_asc if s["percentage"] == min_pct]

    return {
        "total_score": correct_count,
        "total_questions": total_questions,
        "percentage": percentage,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "performance_level": classify_performance_level(percentage),
        "skill_scores": skill_scores,
        "strongest_skills": strongest_skills,
        "weakest_skills": weakest_skills,
        "question_results": question_results,
    }


def match_career_roles(
    skill_scores: list[dict[str, Any]],
    career_preferences: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Rank all 7 career roles strictly from actual skill proficiency vs role requirements."""
    score_map = {item["skill"]: float(item["percentage"]) for item in skill_scores}
    pref_set = {p.strip() for p in (career_preferences or []) if p.strip()}
    matches: list[dict[str, Any]] = []

    for role, profile in CAREER_ROLE_PROFILES.items():
        reqs: dict[str, int] = profile["required_skills"]
        fulfillments: list[float] = []
        matching_skills: list[str] = []
        missing_requirements: list[str] = []
        skills_to_improve: list[str] = []

        for skill, req_pct in reqs.items():
            actual = score_map.get(skill, 0.0)
            ratio = min(actual / req_pct, 1.0) if req_pct > 0 else 1.0
            fulfillments.append(ratio)
            if actual >= req_pct:
                matching_skills.append(f"{skill} ({actual:.0f}% >= {req_pct}%)")
            else:
                missing_requirements.append(f"{skill} ({actual:.0f}% vs {req_pct}% target)")
                skills_to_improve.append(skill)

        compatibility_pct = round((sum(fulfillments) / len(fulfillments)) * 100, 1)
        is_preferred = role in pref_set

        if matching_skills and not missing_requirements:
            reason = (
                f"Meets all required proficiency benchmarks across "
                f"{', '.join(s.split(' (')[0] for s in matching_skills[:4])}."
            )
        elif matching_skills:
            reason = (
                f"Strong proficiency in {', '.join(s.split(' (')[0] for s in matching_skills[:3])}; "
                f"closing gaps in {', '.join(skills_to_improve[:2])} will boost readiness."
            )
        else:
            reason = (
                f"Skill alignment is {compatibility_pct:.1f}%; focus first on "
                f"{', '.join(skills_to_improve[:3])}."
            )

        matches.append(
            {
                "role": role,
                "compatibility_pct": compatibility_pct,
                "skill_fit_pct": compatibility_pct,
                "preferred": is_preferred,
                "required_skills": reqs,
                "matching_skills": matching_skills,
                "missing_requirements": missing_requirements,
                "skills_to_improve": skills_to_improve,
                "reason": reason,
                "summary": profile["summary"],
            }
        )

    matches.sort(key=lambda m: (-m["compatibility_pct"], len(m["missing_requirements"]), m["role"]))
    return matches


def build_skill_gap_table(
    skill_scores: list[dict[str, Any]],
    career_matches: list[dict[str, Any]],
    top_n_roles: int = 3,
) -> list[dict[str, Any]]:
    """Build required vs current skill gap rows for top recommended career roles."""
    score_map = {item["skill"]: float(item["percentage"]) for item in skill_scores}
    rows: list[dict[str, Any]] = []

    for match in career_matches[:top_n_roles]:
        role = match["role"]
        reqs = CAREER_ROLE_PROFILES[role]["required_skills"]
        for skill, req_pct in reqs.items():
            actual = score_map.get(skill, 0.0)
            gap = round(max(req_pct - actual, 0.0), 1)
            rows.append(
                {
                    "Role": role,
                    "Skill": skill,
                    "Current (%)": round(actual, 1),
                    "Required (%)": float(req_pct),
                    "Gap (%)": gap,
                    "Status": "Met" if gap == 0 else "Needs Improvement",
                }
            )
    return rows


def build_learning_roadmap(
    skill_scores: list[dict[str, Any]],
    career_matches: list[dict[str, Any]],
    top_n_roles: int = 3,
) -> list[dict[str, Any]]:
    """Generate a prioritized, practical learning sequence based on actual gaps."""
    score_map = {item["skill"]: float(item["percentage"]) for item in skill_scores}
    priority_tracker: dict[str, dict[str, Any]] = {}

    for rank, match in enumerate(career_matches[:top_n_roles], start=1):
        role = match["role"]
        reqs = CAREER_ROLE_PROFILES[role]["required_skills"]
        for skill, req_pct in reqs.items():
            actual = score_map.get(skill, 0.0)
            gap = max(req_pct - actual, 0.0)
            if gap > 0:
                entry = priority_tracker.setdefault(
                    skill,
                    {
                        "skill": skill,
                        "current_pct": actual,
                        "target_pct": req_pct,
                        "max_gap": gap,
                        "roles_impacted": [],
                        "weight": 0.0,
                    },
                )
                entry["target_pct"] = max(entry["target_pct"], req_pct)
                entry["max_gap"] = max(entry["max_gap"], gap)
                entry["roles_impacted"].append(role)
                entry["weight"] += gap * (top_n_roles + 1 - rank)

    if not priority_tracker:
        lowest = sorted(skill_scores, key=lambda s: (s["percentage"], s["skill"]))[:3]
        roadmap = []
        for idx, item in enumerate(lowest, start=1):
            guide = SKILL_ROADMAP_GUIDANCE[item["skill"]]
            roadmap.append(
                {
                    "step": idx,
                    "skill": item["skill"],
                    "current_pct": item["percentage"],
                    "target_pct": 100.0,
                    "roles_impacted": [m["role"] for m in career_matches[:2]],
                    "focus": guide["focus"],
                    "recommendation": (
                        f"All core target thresholds met. Deepen mastery: {guide['practice']}"
                    ),
                }
            )
        return roadmap

    ordered = sorted(
        priority_tracker.values(),
        key=lambda x: (-x["weight"], -x["max_gap"], x["skill"]),
    )
    roadmap: list[dict[str, Any]] = []
    for idx, item in enumerate(ordered, start=1):
        guide = SKILL_ROADMAP_GUIDANCE[item["skill"]]
        roadmap.append(
            {
                "step": idx,
                "skill": item["skill"],
                "current_pct": round(item["current_pct"], 1),
                "target_pct": float(item["target_pct"]),
                "roles_impacted": item["roles_impacted"],
                "focus": guide["focus"],
                "recommendation": guide["practice"],
            }
        )
    return roadmap


def classify_skill_band(percentage: float) -> str:
    """Classify an individual skill percentage into Beginner / Intermediate / Advanced."""
    if percentage >= 75.0:
        return "Advanced"
    if percentage >= 50.0:
        return "Intermediate"
    return "Beginner"


def classify_skill_strength(percentage: float) -> str:
    """Classify an individual skill percentage into Strong / Average / Weak."""
    if percentage >= 75.0:
        return "Strong"
    if percentage >= 50.0:
        return "Average"
    return "Weak"


def compute_skill_distribution_counts(skill_scores: list[dict[str, Any]]) -> dict[str, int]:
    """Count how many assessed skills fall into Beginner, Intermediate, and Advanced."""
    counts = {"Advanced": 0, "Intermediate": 0, "Beginner": 0}
    for item in skill_scores:
        band = classify_skill_band(float(item["percentage"]))
        counts[band] += 1
    return counts


def _infer_project_category(project: dict[str, Any]) -> str:
    """Derive a concise project category from actual title, description, and technologies."""
    blob = " ".join(
        [
            str(project.get("title", "")),
            str(project.get("description", "")),
            str(project.get("technologies", "")),
        ]
    ).lower()

    if any(k in blob for k in ("machine learning", "ml", "scikit", "tensorflow", "pytorch", "predict", "model", "nlp", "ai")):
        return "Machine Learning & AI"
    if any(k in blob for k in ("power bi", "tableau", "dashboard", "excel", "kpi", "analytics", "eda", "pandas")):
        return "Analytics & BI"
    if any(k in blob for k in ("sql", "database", "etl", "pipeline", "warehouse", "postgres", "sqlite")):
        return "Data & SQL"
    if any(k in blob for k in ("html", "css", "javascript", "react", "web", "flask", "django", "fastapi", "streamlit")):
        return "Web & App Dev"
    return "General Tech"


def analyze_student_projects(projects: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute real portfolio metrics from saved student project records."""
    tech_counts: dict[str, int] = {}
    category_counts: dict[str, int] = {}
    github_count = 0
    live_count = 0

    for proj in projects:
        if str(proj.get("project_link", "")).strip():
            github_count += 1
        if str(proj.get("live_link", "")).strip():
            live_count += 1

        cat = _infer_project_category(proj)
        category_counts[cat] = category_counts.get(cat, 0) + 1

        raw_tech = str(proj.get("technologies", "")).strip()
        if raw_tech:
            for item in raw_tech.split(","):
                t = item.strip()
                if t:
                    tech_counts[t] = tech_counts.get(t, 0) + 1
        else:
            tech_counts["Not Specified"] = tech_counts.get("Not Specified", 0) + 1

    return {
        "total_projects": len(projects),
        "github_count": github_count,
        "live_count": live_count,
        "tech_counts": tech_counts,
        "category_counts": category_counts,
    }


def build_student_next_steps(
    skill_scores: list[dict[str, Any]],
    career_matches: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    certificates: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """Generate actionable, data-backed Next Steps from actual gaps and portfolio records."""
    steps: list[dict[str, str]] = []
    top_role = career_matches[0] if career_matches else None
    score_map = {s["skill"]: float(s["percentage"]) for s in skill_scores}

    if top_role:
        reqs = CAREER_ROLE_PROFILES[top_role["role"]]["required_skills"]
        gaps = [
            (skill, req_pct, score_map.get(skill, 0.0), round(req_pct - score_map.get(skill, 0.0), 1))
            for skill, req_pct in reqs.items()
            if score_map.get(skill, 0.0) < req_pct
        ]
        gaps.sort(key=lambda x: (-x[3], x[0]))

        for skill, req_pct, actual, gap_pct in gaps[:3]:
            steps.append(
                {
                    "title": f"Improve {skill} (+{gap_pct:.0f}% needed for {top_role['role']})",
                    "detail": (
                        f"Your {skill} score is {actual:.1f}% vs {req_pct}% target. "
                        f"{SKILL_ROADMAP_GUIDANCE[skill]['practice']}"
                    ),
                }
            )

        if not gaps:
            steps.append(
                {
                    "title": f"Ready for {top_role['role']} Applications",
                    "detail": (
                        f"You meet all skill benchmarks for {top_role['role']}. "
                        f"Prepare mock interviews and showcase end-to-end case studies."
                    ),
                }
            )

    if len(projects) == 0:
        role_hint = top_role["role"] if top_role else "Data Analytics"
        steps.append(
            {
                "title": f"Build & Add a {role_hint} Portfolio Project",
                "detail": "You have 0 saved projects. Add at least 1 real project with a GitHub link in Student Profile.",
            }
        )
    elif all(not str(p.get("project_link", "")).strip() for p in projects):
        steps.append(
            {
                "title": "Add GitHub Links to Your Projects",
                "detail": "Include public GitHub repository links so recruiters can inspect your code and documentation.",
            }
        )

    if len(certificates) == 0:
        steps.append(
            {
                "title": "Attach Verified Skill Certificates",
                "detail": "You have 0 certificates added. Upload or link completed course credentials in Student Profile.",
            }
        )

    return steps

