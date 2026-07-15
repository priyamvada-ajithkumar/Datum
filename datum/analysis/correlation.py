"""Ranked correlation analysis.

A correlation *matrix* of mostly-zero cells reads as noise. This module instead
surfaces the handful of relationships that actually matter — ranked, labelled by
strength, computed with both Pearson (linear) and Spearman (monotonic) so a
strong-but-curved relationship isn't missed.
"""

from __future__ import annotations

from typing import NamedTuple

import pandas as pd

# |r| thresholds for human-readable strength labels.
STRONG = 0.7
MODERATE = 0.4
WEAK = 0.2

# Spearman must beat Pearson by at least this margin (and be at least moderate)
# before a pair is flagged as non-linear.
NONLINEAR_MARGIN = 0.15


class Correlation(NamedTuple):
    """One column pair with its linear and monotonic correlation."""

    a: str
    b: str
    pearson: float
    spearman: float

    @property
    def strength(self) -> str:
        return strength_label(self.pearson)

    @property
    def nonlinear(self) -> bool:
        return abs(self.spearman) - abs(self.pearson) >= NONLINEAR_MARGIN and abs(self.spearman) >= MODERATE


def strength_label(r: float) -> str:
    """Map a correlation coefficient to strong / moderate / weak / negligible."""
    a = abs(r)
    if a >= STRONG:
        return "strong"
    if a >= MODERATE:
        return "moderate"
    if a >= WEAK:
        return "weak"
    return "negligible"


def ranked_correlations(
    df: pd.DataFrame, numeric: list[str], k: int = 5, min_abs: float = WEAK
) -> list[Correlation]:
    """Return the top ``k`` column pairs by correlation strength.

    Identifier columns (those named ``*id*``) are excluded, but continuous
    measures are kept even when every value is unique. A pair is kept when
    *either* its Pearson or Spearman magnitude reaches ``min_abs``, so non-linear
    links are not filtered out. Results are sorted by the stronger magnitude.
    """
    cols = [c for c in numeric if "id" not in c.lower()]
    if len(cols) < 2:
        return []

    pearson = df[cols].corr()
    spearman = df[cols].corr(method="spearman")

    pairs: list[Correlation] = []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            r, s = pearson.iloc[i, j], spearman.iloc[i, j]
            if pd.isna(r) and pd.isna(s):
                continue
            r = 0.0 if pd.isna(r) else float(r)
            s = 0.0 if pd.isna(s) else float(s)
            if max(abs(r), abs(s)) >= min_abs:
                pairs.append(Correlation(cols[i], cols[j], round(r, 2), round(s, 2)))

    pairs.sort(key=lambda c: max(abs(c.pearson), abs(c.spearman)), reverse=True)
    return pairs[:k]
