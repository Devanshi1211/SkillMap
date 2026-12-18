"""Analytical logic for SkillMap.

Preserves the exact business rules from SkillMap.ipynb (`detect_skill_gap`,
`suggest_career`, and `Tools Known` dummy-encoding) while adding modular EDA,
skill-category comparisons, career readiness, and actionable recommendations
derived strictly from the actual survey columns.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from utils.data_loader import (
    NON_TECHNICAL_RATING_COLUMNS,
    RATING_COLUMNS,
    TECHNICAL_RATING_COLUMNS,
)

# Original required skill thresholds from SkillMap.ipynb (Cell 3)
REQUIRED_SKILLS: dict[str, dict[str, int]] = {
    "Data Science": {"Python Rating": 3, "SQL Rating": 3, "Power BI Rating": 3},
    "Business Analyst": {"Excel Rating": 3, "Power BI Rating": 3, "Communication Rating": 3},
}

# Core tools checked for Web Dev based on Tools Known in SkillMap.ipynb (Cell 5 & CSV)
WEB_DEV_CORE_TOOLS: list[str] = ["HTML", "CSS", "JavaScript"]

# Short readable labels for charts
SKILL_SHORT_LABELS: dict[str, str] = {
    "Python Rating": "Python",
    "SQL Rating": "SQL",
    "Excel Rating": "Excel",
    "Power BI Rating": "Power BI",
    "Communication Rating": "Communication",
}

# Tool categories grounded in the tools present in the survey
TOOL_CATEGORY_MAP: dict[str, str] = {
    "Python": "Programming & Query",
    "SQL": "Programming & Query",
    "JavaScript": "Web Technologies",
    "HTML": "Web Technologies",
    "CSS": "Web Technologies",
    "Excel": "BI & Spreadsheets",
    "Power BI": "BI & Spreadsheets",
}

LEARNING_RESOURCES: dict[str, str] = {
    "Python Rating": "Complete a structured Python + Pandas fundamentals track (target rating >= 3/5).",
    "SQL Rating": "Practice SQL joins, aggregations, and filtering queries (target rating >= 3/5).",
    "Excel Rating": "Build pivot tables, lookup formulas, and data cleaning sheets in Excel (target >= 3/5).",
    "Power BI Rating": "Create an interactive Power BI dashboard with DAX measures (target >= 3/5).",
    "Communication Rating": "Practice presenting project insights clearly with storytelling slides (target >= 3/5).",
    "HTML": "Start learning HTML structure & semantic tags on freeCodeCamp.",
    "CSS": "Practice responsive layouts with CSS Flexbox & Grid.",
    "JavaScript": "Build DOM manipulation mini-projects in JavaScript.",
}


def detect_skill_gap(row: pd.Series) -> str:
    """Original skill gap detection logic preserved from SkillMap.ipynb (Cell 3)."""
    career = row["Career Interest"]
    if career in REQUIRED_SKILLS:
        for skill, threshold in REQUIRED_SKILLS[career].items():
            if row[skill] < threshold:
                return "YES"
    return "NO"


def suggest_career(row: pd.Series) -> str:
    """Original career suggestion logic preserved from SkillMap.ipynb (Cell 5)."""
    if row["Career Interest"] == "Data Science" and row["Python Rating"] < 3:
        return "Try a basic Python + Pandas course (4 weeks)."
    elif row["Career Interest"] == "Web Dev" and "HTML" not in str(row["Tools Known"]):
        return "Start learning HTML & CSS basics on freeCodeCamp."
    else:
        return "You're on track. Keep building projects!"


def parse_tools_list(tools_str: object) -> list[str]:
    """Split a normalized Tools Known string into a clean list of tools."""
    text = str(tools_str).strip()
    if not text or text.lower() == "none":
        return []
    return [t.strip() for t in text.split(",") if t.strip() and t.strip().lower() != "none"]


def evaluate_career_readiness(row: pd.Series) -> dict[str, Any]:
    """Evaluate readiness, missing skills/tools, and actionable guidance for a student."""
    career = str(row["Career Interest"]).strip()
    tools = set(parse_tools_list(row["Tools Known"]))

    if career in REQUIRED_SKILLS:
        reqs = REQUIRED_SKILLS[career]
        met_count = 0
        missing_items: list[str] = []
        actions: list[str] = []
        total_deficit = 0

        for skill, threshold in reqs.items():
            score = int(row[skill])
            if score >= threshold:
                met_count += 1
            else:
                deficit = threshold - score
                total_deficit += deficit
                short_name = SKILL_SHORT_LABELS.get(skill, skill)
                missing_items.append(f"{short_name} ({score}/{threshold}, need +{deficit})")
                actions.append(LEARNING_RESOURCES[skill])

        readiness_pct = round((met_count / len(reqs)) * 100, 1)
        status = "Ready" if met_count == len(reqs) else ("Developing" if met_count > 0 else "Needs Foundation")
        basis = "Rating Thresholds (>=3/5)"
    elif career == "Web Dev":
        met_count = sum(1 for tool in WEB_DEV_CORE_TOOLS if tool in tools)
        missing_tools = [tool for tool in WEB_DEV_CORE_TOOLS if tool not in tools]
        missing_items = [f"{tool} (not in Tools Known)" for tool in missing_tools]
        actions = [LEARNING_RESOURCES[tool] for tool in missing_tools]
        total_deficit = len(missing_tools)
        readiness_pct = round((met_count / len(WEB_DEV_CORE_TOOLS)) * 100, 1)
        status = "Ready" if met_count == len(WEB_DEV_CORE_TOOLS) else "Developing"
        basis = "Core Web Tools (HTML, CSS, JavaScript)"
    else:
        # Fallback for any unexpected career label in future CSV updates
        tech_avg = float(np.mean([row[c] for c in TECHNICAL_RATING_COLUMNS]))
        readiness_pct = round((tech_avg / 5.0) * 100, 1)
        missing_items = []
        actions = ["Build portfolio projects aligned with your target role."]
        total_deficit = 0
        status = "General Profile"
        basis = "Overall Technical Average"

    if not actions:
        actions = [f"All core {career} criteria met. Build end-to-end portfolio projects and practice interviews."]

    return {
        "Readiness Score (%)": readiness_pct,
        "Readiness Status": status,
        "Readiness Basis": basis,
        "Missing Skills": ", ".join(missing_items) if missing_items else "None",
        "Missing Count": len(missing_items),
        "Total Point Deficit": int(total_deficit),
        "Actionable Recommendation": " ".join(actions),
    }


def enrich_student_data(clean_df: pd.DataFrame) -> pd.DataFrame:
    """Apply original SkillMap calculations plus derived analytical columns."""
    df = clean_df.copy()

    # Preserve original SkillMap.ipynb derived columns
    df["Skill Gap"] = df.apply(detect_skill_gap, axis=1)
    df["Suggestion"] = df.apply(suggest_career, axis=1)

    # Derived metrics strictly computed from existing columns
    df["Tools List"] = df["Tools Known"].apply(parse_tools_list)
    df["Tool Count"] = df["Tools List"].apply(len)
    df["Tech Avg Rating"] = df[TECHNICAL_RATING_COLUMNS].mean(axis=1).round(2)
    df["Non-Tech Rating"] = df[NON_TECHNICAL_RATING_COLUMNS[0]]
    df["Overall Avg Rating"] = df[RATING_COLUMNS].mean(axis=1).round(2)

    readiness_df = pd.DataFrame(df.apply(evaluate_career_readiness, axis=1).tolist(), index=df.index)
    for col in readiness_df.columns:
        df[col] = readiness_df[col]

    return df


def compute_skill_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Compute descriptive statistics for the 5 survey skill ratings."""
    rows: list[dict[str, Any]] = []
    n_students = max(len(df), 1)
    for col in RATING_COLUMNS:
        series = df[col]
        proficient_count = int((series >= 3).sum())
        rows.append(
            {
                "Skill Column": col,
                "Skill": SKILL_SHORT_LABELS[col],
                "Category": "Technical" if col in TECHNICAL_RATING_COLUMNS else "Non-Technical",
                "Mean Rating": round(float(series.mean()), 2),
                "Median Rating": round(float(series.median()), 2),
                "Min Rating": int(series.min()),
                "Max Rating": int(series.max()),
                "Std Dev": round(float(series.std(ddof=1)), 2) if len(series) > 1 else 0.0,
                "Proficient Students (>=3)": proficient_count,
                "Proficiency Rate (%)": round((proficient_count / n_students) * 100, 1),
            }
        )
    return pd.DataFrame(rows).sort_values(by="Mean Rating", ascending=False).reset_index(drop=True)


def compute_tool_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Compute tool usage counts preserving SkillMap.ipynb's get_dummies(sep=',') approach."""
    if df.empty:
        return pd.DataFrame(columns=["Tool", "Category", "Students", "Share (%)"])

    dummies = df["Tools Known"].str.get_dummies(sep=",")
    if "None" in dummies.columns:
        dummies = dummies.drop(columns=["None"])
    if dummies.empty:
        return pd.DataFrame(columns=["Tool", "Category", "Students", "Share (%)"])

    counts = dummies.sum().sort_values(ascending=False)
    total_students = len(df)
    rows = []
    for tool, count in counts.items():
        tool_clean = str(tool).strip()
        if not tool_clean:
            continue
        rows.append(
            {
                "Tool": tool_clean,
                "Category": TOOL_CATEGORY_MAP.get(tool_clean, "Other Tool"),
                "Students": int(count),
                "Share (%)": round((int(count) / total_students) * 100, 1),
            }
        )
    return pd.DataFrame(rows)


def compute_programming_language_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Compare programming and query languages present in the survey data."""
    tool_df = compute_tool_counts(df)
    tool_lookup = dict(zip(tool_df["Tool"], tool_df["Students"])) if not tool_df.empty else {}
    n_students = max(len(df), 1)

    language_specs = [
        ("Python", "Programming Language", "Python Rating"),
        ("SQL", "Query Language", "SQL Rating"),
        ("JavaScript", "Programming Language", None),
        ("HTML", "Web Markup", None),
        ("CSS", "Web Styling", None),
    ]

    rows = []
    for lang, lang_type, rating_col in language_specs:
        listed_count = int(tool_lookup.get(lang, 0))
        if rating_col and rating_col in df.columns:
            avg_rating: float | None = round(float(df[rating_col].mean()), 2)
            proficient_count: int | None = int((df[rating_col] >= 3).sum())
        else:
            avg_rating = None
            proficient_count = None

        rows.append(
            {
                "Language / Tech": lang,
                "Type": lang_type,
                "Listed in Tools Known": listed_count,
                "Tool Adoption (%)": round((listed_count / n_students) * 100, 1),
                "Avg Survey Rating (1-5)": avg_rating,
                "Rated >= 3 Count": proficient_count,
            }
        )
    return pd.DataFrame(rows)


def compute_tech_vs_nontech_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return Technical vs Non-Technical averages overall and per career interest."""
    if df.empty:
        return pd.DataFrame(columns=["Group", "Technical Avg", "Non-Technical (Communication) Avg"])

    rows = [
        {
            "Group": "All Students",
            "Technical Avg": round(float(df[TECHNICAL_RATING_COLUMNS].values.mean()), 2),
            "Non-Technical (Communication) Avg": round(float(df["Communication Rating"].mean()), 2),
        }
    ]
    for career, group_df in df.groupby("Career Interest"):
        rows.append(
            {
                "Group": str(career),
                "Technical Avg": round(float(group_df[TECHNICAL_RATING_COLUMNS].values.mean()), 2),
                "Non-Technical (Communication) Avg": round(
                    float(group_df["Communication Rating"].mean()), 2
                ),
            }
        )
    return pd.DataFrame(rows)


def compute_career_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate student counts, average skill ratings, and readiness by Career Interest."""
    if df.empty:
        return pd.DataFrame()

    total_students = len(df)
    rows = []
    for career, group_df in df.groupby("Career Interest"):
        row_data: dict[str, Any] = {
            "Career Interest": str(career),
            "Students": int(len(group_df)),
            "Share (%)": round((len(group_df) / total_students) * 100, 1),
        }
        for col in RATING_COLUMNS:
            row_data[SKILL_SHORT_LABELS[col]] = round(float(group_df[col].mean()), 2)
        row_data["Avg Tools Known"] = round(float(group_df["Tool Count"].mean()), 2)
        row_data["Avg Readiness (%)"] = round(float(group_df["Readiness Score (%)"].mean()), 1)
        row_data["Skill Gap (YES)"] = int((group_df["Skill Gap"] == "YES").sum())
        rows.append(row_data)

    return pd.DataFrame(rows).sort_values(by="Students", ascending=False).reset_index(drop=True)


def compute_career_fit_for_student(row: pd.Series) -> pd.DataFrame:
    """Compare one student's actual skills against each career track defined in SkillMap."""
    tools = set(parse_tools_list(row["Tools Known"]))
    rows = []

    for career, reqs in REQUIRED_SKILLS.items():
        met = sum(1 for skill, thresh in reqs.items() if row[skill] >= thresh)
        avg_score = float(np.mean([row[skill] for skill in reqs]))
        fit_pct = round((met / len(reqs)) * 100, 1)
        gap_details = [
            f"{SKILL_SHORT_LABELS[s]} ({int(row[s])}/{t})"
            for s, t in reqs.items()
            if row[s] < t
        ]
        rows.append(
            {
                "Career Path": career,
                "Match (%)": fit_pct,
                "Avg Track Rating (1-5)": round(avg_score, 2),
                "Evaluation Basis": f"{len(reqs)} rating thresholds (>=3)",
                "Gaps for Track": ", ".join(gap_details) if gap_details else "All thresholds met",
            }
        )

    web_met = sum(1 for t in WEB_DEV_CORE_TOOLS if t in tools)
    web_gaps = [f"{t} (missing)" for t in WEB_DEV_CORE_TOOLS if t not in tools]
    rows.append(
        {
            "Career Path": "Web Dev",
            "Match (%)": round((web_met / len(WEB_DEV_CORE_TOOLS)) * 100, 1),
            "Avg Track Rating (1-5)": round(float(row["Communication Rating"]), 2),
            "Evaluation Basis": "3 core web tools (HTML, CSS, JS)",
            "Gaps for Track": ", ".join(web_gaps) if web_gaps else "All core web tools known",
        }
    )

    return pd.DataFrame(rows).sort_values(by=["Match (%)", "Avg Track Rating (1-5)"], ascending=False)


def get_overview_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute top-level KPI values for the Overview Dashboard."""
    skill_summary = compute_skill_summary(df)
    tool_counts = compute_tool_counts(df)
    career_counts = df["Career Interest"].value_counts()

    top_rated_row = skill_summary.iloc[0] if not skill_summary.empty else None
    top_tool_names = []
    top_tool_count = 0
    if not tool_counts.empty:
        top_tool_count = int(tool_counts["Students"].max())
        top_tool_names = tool_counts.loc[tool_counts["Students"] == top_tool_count, "Tool"].tolist()

    top_career = str(career_counts.index[0]) if not career_counts.empty else "N/A"
    top_career_count = int(career_counts.iloc[0]) if not career_counts.empty else 0

    return {
        "total_students": int(len(df)),
        "total_rated_skills": len(RATING_COLUMNS),
        "total_unique_tools": int(len(tool_counts)),
        "top_rated_skill": str(top_rated_row["Skill"]) if top_rated_row is not None else "N/A",
        "top_rated_avg": float(top_rated_row["Mean Rating"]) if top_rated_row is not None else 0.0,
        "top_tools_label": ", ".join(top_tool_names) if top_tool_names else "N/A",
        "top_tool_count": top_tool_count,
        "top_career": top_career,
        "top_career_count": top_career_count,
        "skill_gap_yes_count": int((df["Skill Gap"] == "YES").sum()),
        "avg_readiness_pct": round(float(df["Readiness Score (%)"].mean()), 1) if not df.empty else 0.0,
    }
