"""Data-quality profiling: outliers, a health score and an LLM-ready summary."""

from __future__ import annotations

import pandas as pd

# Standard Tukey fence multiplier for IQR-based outlier detection.
IQR_MULTIPLIER = 1.5


def detect_outliers(series: pd.Series) -> tuple[pd.Series, float, float]:
    """Return the IQR outliers of ``series`` plus the lower/upper fence values.

    Uses the Tukey rule: points below Q1 - 1.5*IQR or above Q3 + 1.5*IQR.
    """
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - IQR_MULTIPLIER * iqr, q3 + IQR_MULTIPLIER * iqr
    return series[(series < lower) | (series > upper)], lower, upper


def quality_score(df: pd.DataFrame) -> float:
    """Score data health 0-100 from missing-value and duplicate-row rates.

    Each is penalised up to 50 points, so a frame with no missing cells and no
    duplicate rows scores 100.
    """
    if len(df) == 0:
        return 0.0
    missing_rate = df.isnull().mean().mean()
    dup_rate = df.duplicated().mean()
    return max(0.0, round(100 - missing_rate * 50 - dup_rate * 50, 1))


def data_summary(df: pd.DataFrame) -> str:
    """Build a compact, text-only profile of ``df`` for the LLM prompt.

    Deliberately small: shape, columns, missing/duplicate counts, a head sample
    and numeric describe() — never the full dataset.
    """
    numeric = df.select_dtypes(include="number").columns.tolist()
    return (
        f"Shape: {df.shape} | Cols: {df.columns.tolist()}\n"
        f"Missing: {df.isnull().sum().to_dict()} | Dupes: {df.duplicated().sum()}\n"
        f"First 5:\n{df.head().to_markdown()}\n"
        f"Stats:\n{df[numeric].describe().to_markdown() if numeric else 'none'}"
    )
