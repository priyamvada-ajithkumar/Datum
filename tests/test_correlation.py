"""Tests for ranked correlation analysis."""

from __future__ import annotations

import numpy as np
import pandas as pd

from datum.analysis.correlation import ranked_correlations, strength_label


def test_strength_label_bands() -> None:
    assert strength_label(0.9) == "strong"
    assert strength_label(-0.8) == "strong"
    assert strength_label(0.5) == "moderate"
    assert strength_label(0.25) == "weak"
    assert strength_label(0.05) == "negligible"


def test_ranks_strongest_pair_first() -> None:
    x = np.arange(60)
    df = pd.DataFrame({"a": x, "b": x * 2 + 1, "c": np.random.default_rng(0).normal(size=60)})
    pairs = ranked_correlations(df, ["a", "b", "c"])
    assert pairs[0].a == "a" and pairs[0].b == "b"
    assert abs(pairs[0].pearson) > 0.99


def test_excludes_id_like_columns() -> None:
    x = np.arange(50)
    df = pd.DataFrame({"user_id": x, "score": x, "noise": np.random.default_rng(1).normal(size=50)})
    pairs = ranked_correlations(df, ["user_id", "score", "noise"])
    assert all("user_id" not in (p.a, p.b) for p in pairs)


def test_empty_when_no_strong_relationships() -> None:
    rng = np.random.default_rng(2)
    df = pd.DataFrame({"a": rng.normal(size=200), "b": rng.normal(size=200)})
    assert ranked_correlations(df, ["a", "b"], min_abs=0.3) == []


def test_returns_empty_for_single_numeric() -> None:
    df = pd.DataFrame({"a": [1, 2, 3]})
    assert ranked_correlations(df, ["a"]) == []


def test_flags_nonlinear_monotonic_relationship() -> None:
    x = np.arange(20)
    df = pd.DataFrame({"x": x, "y": 2.0**x})  # monotonic but strongly convex
    pairs = ranked_correlations(df, ["x", "y"])
    assert pairs and pairs[0].nonlinear  # Spearman ~1.0, Pearson much lower
