"""Tests for the insight-signal derivation."""

from __future__ import annotations

import numpy as np
import pandas as pd

from datum.analysis.signals import derive_signals


def _split(df: pd.DataFrame) -> tuple[list[str], list[str], list[str]]:
    numeric = df.select_dtypes(include="number").columns.tolist()
    categorical = df.select_dtypes(include=["object", "string"]).columns.tolist()
    dates = df.select_dtypes(include="datetime").columns.tolist()
    return numeric, categorical, dates


def test_always_returns_three_signals(sales_df: pd.DataFrame) -> None:
    numeric, categorical, dates = _split(sales_df)
    signals = derive_signals(sales_df, numeric, categorical, dates)
    assert len(signals) == 3
    assert all(sev in {"hi", "md", "lo"} for sev, _, _ in signals)


def test_detects_strong_correlation() -> None:
    x = np.arange(50)
    df = pd.DataFrame({"a": x, "b": x * 2 + 1})  # perfectly correlated
    signals = derive_signals(df, ["a", "b"], [], [])
    assert any("correlation" in meta for _, _, meta in signals)


def test_clean_frame_pads_with_all_clear() -> None:
    df = pd.DataFrame({"a": [1, 2, 3, 4, 5]})
    signals = derive_signals(df, ["a"], [], [])
    assert len(signals) == 3
    assert any("clean" in body.lower() for _, body, _ in signals)
