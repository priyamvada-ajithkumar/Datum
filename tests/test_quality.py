"""Tests for outlier detection, the quality score and the LLM summary."""

from __future__ import annotations

import numpy as np
import pandas as pd

from datum.analysis.quality import data_summary, detect_outliers, quality_score


def test_detect_outliers_flags_extreme_value() -> None:
    series = pd.Series([10, 11, 12, 9, 10, 11, 1000])
    outliers, lower, upper = detect_outliers(series)
    assert 1000 in outliers.values
    assert lower < upper


def test_detect_outliers_empty_when_uniform() -> None:
    series = pd.Series([5, 5, 5, 5, 5])
    outliers, _, _ = detect_outliers(series)
    assert len(outliers) == 0


def test_quality_score_perfect_for_clean_frame() -> None:
    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    assert quality_score(df) == 100.0


def test_quality_score_penalises_missing_and_dupes() -> None:
    df = pd.DataFrame({"a": [1, 1, np.nan, np.nan], "b": [1, 1, 3, 3]})
    score = quality_score(df)
    assert 0 <= score < 100


def test_quality_score_handles_empty_frame() -> None:
    assert quality_score(pd.DataFrame()) == 0.0


def test_data_summary_mentions_shape_and_columns(sales_df: pd.DataFrame) -> None:
    summary = data_summary(sales_df)
    assert "Shape" in summary
    assert "Region" in summary
    assert "Missing" in summary
