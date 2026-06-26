"""Read uploaded files into a typed DataFrame and export results back out.

These functions are pure (no Streamlit). ``app.py`` wraps :func:`load_dataframe`
in ``st.cache_data`` so the expensive parse + type inference only runs once per
uploaded file rather than on every rerun.
"""

from __future__ import annotations

import io

import pandas as pd

# A column is treated as a date when at least this fraction of its values parse.
DATE_PARSE_THRESHOLD = 0.8


def load_dataframe(data: bytes, name: str) -> pd.DataFrame:
    """Parse raw CSV/Excel bytes and coerce date-like text columns to datetimes.

    Args:
        data: The raw file contents.
        name: The original filename; its extension selects the parser.
    """
    df = pd.read_excel(io.BytesIO(data)) if name.endswith(".xlsx") else pd.read_csv(io.BytesIO(data))
    return infer_datetime_columns(df)


def infer_datetime_columns(df: pd.DataFrame, threshold: float = DATE_PARSE_THRESHOLD) -> pd.DataFrame:
    """Convert object columns to datetime when most of their values parse.

    Operates on a copy; the input frame is left untouched.
    """
    out = df.copy()
    # Include both legacy "object" and the pandas-3 "string" dtype for text columns.
    for col in out.select_dtypes(include=["object", "string"]).columns:
        try:
            parsed = pd.to_datetime(out[col], errors="raise")
        except (ValueError, TypeError):
            continue
        if parsed.notna().sum() > len(out) * threshold:
            out[col] = parsed
    return out


def to_excel(df: pd.DataFrame) -> bytes:
    """Serialise a DataFrame to a two-sheet Excel workbook (Data + Statistics)."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="Data")
        numeric = df.select_dtypes(include="number").columns.tolist()
        if numeric:
            df[numeric].describe().to_excel(writer, sheet_name="Statistics")
    return buf.getvalue()
