"""Data loading, validation, and cleaning utilities for SkillMap.

Preserves the original cleaning conventions from SkillMap.ipynb while adding
structured data quality checks (missing values, duplicates, and type validation)
without silently dropping student records.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

# Core schema constants matching college_survey.csv and SkillMap.ipynb
RATING_COLUMNS: list[str] = [
    "Python Rating",
    "SQL Rating",
    "Excel Rating",
    "Power BI Rating",
    "Communication Rating",
]

TECHNICAL_RATING_COLUMNS: list[str] = [
    "Python Rating",
    "SQL Rating",
    "Excel Rating",
    "Power BI Rating",
]

NON_TECHNICAL_RATING_COLUMNS: list[str] = [
    "Communication Rating",
]

TEXT_COLUMNS: list[str] = [
    "Name",
    "Career Interest",
    "Tools Known",
]

REQUIRED_COLUMNS: list[str] = ["Name", "Career Interest", *RATING_COLUMNS, "Tools Known"]

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_PATH = PROJECT_ROOT / "data" / "college_survey.csv"


def get_default_data_path() -> Path:
    """Return the relative project path to college_survey.csv."""
    return DEFAULT_DATA_PATH


def load_raw_survey(data_path: Path | str | None = None) -> pd.DataFrame:
    """Load the raw CSV survey dataset from a relative path.

    Raises:
        FileNotFoundError: If the dataset file does not exist.
        ValueError: If required survey columns are missing.
    """
    path = Path(data_path) if data_path is not None else DEFAULT_DATA_PATH
    if not path.exists():
        raise FileNotFoundError(
            f"Survey dataset not found at '{path}'. Ensure data/college_survey.csv exists."
        )

    df = pd.read_csv(path)
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Dataset is missing required columns: {missing_cols}")
    return df


def audit_data_quality(raw_df: pd.DataFrame) -> dict[str, Any]:
    """Inspect missing values, duplicates, and rating validity before cleaning."""
    missing_by_col = raw_df.isna().sum().to_dict()
    total_missing = int(sum(missing_by_col.values()))

    exact_duplicates = int(raw_df.duplicated().sum())
    normalized_names = raw_df["Name"].astype(str).str.strip().str.lower()
    duplicate_names = int(normalized_names.duplicated().sum())

    dtype_summary = {col: str(dtype) for col, dtype in raw_df.dtypes.items()}

    invalid_ratings: dict[str, int] = {}
    out_of_range_ratings: dict[str, int] = {}
    for col in RATING_COLUMNS:
        numeric_series = pd.to_numeric(raw_df[col], errors="coerce")
        invalid_count = int(numeric_series.isna().sum() - raw_df[col].isna().sum())
        invalid_ratings[col] = max(invalid_count, 0)
        out_of_range_ratings[col] = int(
            ((numeric_series < 1) | (numeric_series > 5)).fillna(False).sum()
        )

    return {
        "row_count": int(len(raw_df)),
        "column_count": int(len(raw_df.columns)),
        "missing_by_column": {k: int(v) for k, v in missing_by_col.items()},
        "total_missing_cells": total_missing,
        "exact_duplicate_rows": exact_duplicates,
        "duplicate_student_names": duplicate_names,
        "raw_dtypes": dtype_summary,
        "non_numeric_ratings": invalid_ratings,
        "out_of_range_ratings": out_of_range_ratings,
    }


def clean_survey_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Clean the survey DataFrame while preserving all records and notebook logic.

    Steps preserved from SkillMap.ipynb:
    1. Fill missing text values with "None".
    2. Coerce rating columns to numeric with fallback to 0.
    3. Normalize comma-separated spacing in 'Tools Known'.
    """
    df = raw_df.copy()

    # Preserve original fillna("None") behavior for text fields
    for col in TEXT_COLUMNS:
        if col in df.columns:
            df[col] = df[col].fillna("None").astype(str).str.strip()
            df.loc[df[col] == "", col] = "None"

    # Preserve numeric conversion from SkillMap.ipynb (pd.to_numeric + fillna(0))
    for col in RATING_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        # Keep integer display when values are whole numbers (1-5 survey ratings)
        if (df[col] % 1 == 0).all():
            df[col] = df[col].astype(int)

    # Preserve Tools Known normalization from Cell 4 of SkillMap.ipynb
    df["Tools Known"] = df["Tools Known"].apply(_normalize_tools_cell)
    return df


def _normalize_tools_cell(value: object) -> str:
    """Strip whitespace around each comma-separated tool while keeping order."""
    text = str(value).strip()
    if not text or text.lower() == "none":
        return "None"
    parts = [item.strip() for item in text.split(",") if item.strip()]
    return ",".join(parts) if parts else "None"


def load_and_clean_survey(data_path: Path | str | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Load raw CSV, run data quality audit, and return (raw_df, clean_df, audit_report)."""
    raw_df = load_raw_survey(data_path)
    audit_report = audit_data_quality(raw_df)
    clean_df = clean_survey_data(raw_df)
    return raw_df, clean_df, audit_report
