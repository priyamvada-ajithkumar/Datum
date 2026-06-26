"""Tests for file parsing, datetime inference and Excel export."""

from __future__ import annotations

import io

import pandas as pd

from datum.data.loader import infer_datetime_columns, load_dataframe, to_excel


def test_load_dataframe_reads_csv_bytes() -> None:
    data = b"a,b\n1,2\n3,4\n"
    df = load_dataframe(data, "sample.csv")
    assert list(df.columns) == ["a", "b"]
    assert len(df) == 2


def test_infer_datetime_columns_converts_dates() -> None:
    df = pd.DataFrame({"when": ["2024-01-01", "2024-01-02", "2024-01-03"], "label": ["x", "y", "z"]})
    out = infer_datetime_columns(df)
    assert pd.api.types.is_datetime64_any_dtype(out["when"])
    assert not pd.api.types.is_datetime64_any_dtype(out["label"])


def test_infer_datetime_columns_leaves_text_alone() -> None:
    df = pd.DataFrame({"name": ["alice", "bob", "carol"]})
    out = infer_datetime_columns(df)
    assert not pd.api.types.is_datetime64_any_dtype(out["name"])


def test_infer_datetime_does_not_mutate_input() -> None:
    df = pd.DataFrame({"when": ["2024-01-01", "2024-01-02"]})
    infer_datetime_columns(df)
    assert not pd.api.types.is_datetime64_any_dtype(df["when"])  # original untouched


def test_to_excel_roundtrips(sales_df: pd.DataFrame) -> None:
    payload = to_excel(sales_df)
    assert isinstance(payload, bytes) and len(payload) > 0
    sheets = pd.read_excel(io.BytesIO(payload), sheet_name=None)
    assert "Data" in sheets
    assert "Statistics" in sheets
