"""Heuristics that pick the *right* columns to chart, score and tabulate.

These encode the product judgement that separates a useful auto-dashboard from
one that plots an ID column against a binary flag: skip identifiers, skip flags,
prefer columns with signal, and recognise rating/status/free-text columns.
"""

from __future__ import annotations

import pandas as pd

# Status vocabulary used to colour-code and detect state-like columns.
_OK_TOKENS = ("complete", "paid", "active", "done", "success", "deliver", "shipped", "approved")
_BAD_TOKENS = ("refund", "cancel", "fail", "reject", "error", "lost", "churn")
_WARN_TOKENS = ("pend", "process", "hold", "wait", "review", "open")

# A category column is chart-friendly when it has at least 2 and at most this
# many distinct values.
MAX_CATEGORY_CARDINALITY = 20

# Free-text columns are those whose average length exceeds this many characters.
MIN_TEXT_LENGTH = 18


def is_id_like(df: pd.DataFrame, col: str) -> bool:
    """True if a column is an identifier (named ``*id*`` or all-unique)."""
    return "id" in col.lower() or df[col].nunique() == len(df)


def is_flag_like(df: pd.DataFrame, col: str) -> bool:
    """True for binary columns — flags are not measures, so don't sum them."""
    return df[col].dropna().nunique() <= 2


def pick_category(df: pd.DataFrame, categorical: list[str]) -> str | None:
    """Choose the best column to group by: non-ID, with a few clean buckets.

    Prefers the lowest-cardinality non-ID column within the chart-friendly
    range, falling back to any non-ID categorical, else ``None``.
    """
    candidates = [
        c for c in categorical if not is_id_like(df, c) and 2 <= df[c].nunique() <= MAX_CATEGORY_CARDINALITY
    ]
    candidates = candidates or [c for c in categorical if not is_id_like(df, c)]
    return min(candidates, key=lambda c: df[c].nunique()) if candidates else None


def pick_headlines(df: pd.DataFrame, numeric: list[str], k: int = 2) -> list[str]:
    """Pick the ``k`` most "interesting" numeric columns to headline.

    Excludes IDs and binary flags, then ranks by coefficient of variation
    (std/mean) so the most variable — and therefore most informative — measures
    surface first. Falls back gracefully so the result is never empty when
    numeric columns exist.
    """
    candidates = [c for c in numeric if not is_id_like(df, c) and not is_flag_like(df, c)]
    candidates = candidates or [c for c in numeric if not is_id_like(df, c)] or list(numeric)

    def coeff_var(col: str) -> float:
        mean = df[col].mean()
        return abs(df[col].std() / mean) if mean else 0.0

    candidates.sort(key=coeff_var, reverse=True)
    return candidates[:k]


def compute_delta(series: pd.Series) -> float:
    """Percent change between the first and second half of a series.

    Returns 0.0 when there are too few points to be meaningful (< 4).
    """
    s = series.dropna()
    if len(s) < 4:
        return 0.0
    half = len(s) // 2
    first, second = s.iloc[:half].mean(), s.iloc[half:].mean()
    return (second - first) / abs(first) * 100 if first else 0.0


def status_class(val: object) -> str:
    """Map a status value to a semantic class: ok / bad / warn / mut(ed)."""
    v = str(val).lower()
    if any(t in v for t in _OK_TOKENS):
        return "ok"
    if any(t in v for t in _BAD_TOKENS):
        return "bad"
    if any(t in v for t in _WARN_TOKENS):
        return "warn"
    return "mut"


def find_status_col(df: pd.DataFrame, categorical: list[str]) -> str | None:
    """Find a status-like column by name, else by low-cardinality status words."""
    for c in categorical:
        if "status" in c.lower():
            return c
    for c in categorical:
        uniques = df[c].dropna().astype(str).str.lower().unique()
        if 0 < len(uniques) <= 8 and any(status_class(x) != "mut" for x in uniques):
            return c
    return None


def find_rating_col(df: pd.DataFrame, numeric: list[str]) -> str | None:
    """Find a rating column by name, else a small integer 0-10 scale."""
    for c in numeric:
        if any(t in c.lower() for t in ("rating", "score", "stars")):
            return c
    for c in numeric:
        s = df[c].dropna()
        if len(s) and s.min() >= 0 and s.max() <= 10 and (s == s.round()).all():
            return c
    return None


def find_text_col(df: pd.DataFrame, categorical: list[str]) -> str | None:
    """Find the free-text column: the longest-average-length object column."""
    best, best_len = None, 0.0
    for c in categorical:
        try:
            avg_len = df[c].dropna().astype(str).str.len().mean()
        except (TypeError, ValueError):
            avg_len = 0.0
        if avg_len and avg_len > best_len and avg_len > MIN_TEXT_LENGTH:
            best, best_len = c, avg_len
    return best
