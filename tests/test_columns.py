"""Tests for the column-selection heuristics — the core product judgement."""

from __future__ import annotations

import pandas as pd

from datum.analysis.columns import (
    compute_delta,
    find_rating_col,
    find_status_col,
    find_text_col,
    is_flag_like,
    is_id_like,
    pick_category,
    pick_headlines,
    status_class,
)


def test_is_id_like_detects_name_and_uniqueness(sales_df: pd.DataFrame) -> None:
    assert is_id_like(sales_df, "Order_ID")
    assert not is_id_like(sales_df, "Region")


def test_is_flag_like_detects_binary(sales_df: pd.DataFrame) -> None:
    assert is_flag_like(sales_df, "Return_Flag")
    assert not is_flag_like(sales_df, "Units_Sold")


def test_pick_category_skips_id_and_picks_region(sales_df: pd.DataFrame) -> None:
    categorical = sales_df.select_dtypes(include=["object", "string"]).columns.tolist()
    assert pick_category(sales_df, categorical) == "Region"


def test_pick_category_none_when_only_ids() -> None:
    df = pd.DataFrame({"Order_ID": ["a", "b", "c"]})
    assert pick_category(df, ["Order_ID"]) is None


def test_pick_headlines_excludes_ids_and_flags(sales_df: pd.DataFrame) -> None:
    numeric = sales_df.select_dtypes(include="number").columns.tolist()
    heads = pick_headlines(sales_df, numeric, k=3)
    assert "Return_Flag" not in heads  # binary flag must not headline
    assert all(not is_id_like(sales_df, c) for c in heads)


def test_pick_headlines_never_empty_when_numeric_exists() -> None:
    df = pd.DataFrame({"user_id": [1, 2, 3, 4]})  # only an id-like numeric
    assert pick_headlines(df, ["user_id"], k=1) == ["user_id"]


def test_compute_delta_positive_for_rising_series() -> None:
    assert compute_delta(pd.Series([1, 1, 1, 10, 10, 10])) > 0


def test_compute_delta_zero_for_short_series() -> None:
    assert compute_delta(pd.Series([1, 2])) == 0.0


def test_status_class_mapping() -> None:
    assert status_class("Delivered") == "ok"
    assert status_class("Cancelled") == "bad"
    assert status_class("Pending") == "warn"
    assert status_class("Whatever") == "mut"


def test_find_rating_col(sales_df: pd.DataFrame) -> None:
    numeric = sales_df.select_dtypes(include="number").columns.tolist()
    assert find_rating_col(sales_df, numeric) == "Customer_Rating"


def test_find_status_col_by_values() -> None:
    df = pd.DataFrame({"state": ["shipped", "cancelled", "pending"]})
    assert find_status_col(df, ["state"]) == "state"


def test_find_text_col_picks_longest(sales_df: pd.DataFrame) -> None:
    categorical = sales_df.select_dtypes(include=["object", "string"]).columns.tolist()
    assert find_text_col(sales_df, categorical) == "Review"
