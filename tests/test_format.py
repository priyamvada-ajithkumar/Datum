"""Tests for compact number formatting and sparkline rendering."""

from __future__ import annotations

import pytest

from datum.format import human_fmt, sparkline_svg


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (950, "950"),
        (1_500, "1.5K"),
        (2_000_000, "2.00M"),
        (3_200_000_000, "3.20B"),
        (42.5, "42.50"),
        (1234, "1.2K"),
        (999, "999"),
    ],
)
def test_human_fmt_scales(value: float, expected: str) -> None:
    assert human_fmt(value) == expected


def test_human_fmt_passes_through_non_numeric() -> None:
    assert human_fmt("N/A") == "N/A"
    assert human_fmt(None) == "None"


def test_sparkline_returns_empty_for_too_few_points() -> None:
    assert sparkline_svg([], "#fff") == ""
    assert sparkline_svg([1.0], "#fff") == ""


def test_sparkline_emits_polyline_svg() -> None:
    svg = sparkline_svg([1, 2, 3, 2, 5], "#5b5bd6")
    assert svg.startswith("<svg")
    assert "polyline" in svg
    assert "#5b5bd6" in svg
