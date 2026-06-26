"""Derive the "What Datum found" insight signals from a DataFrame.

Each signal is a ``(severity, body, meta)`` tuple where severity is one of
``hi``/``md``/``lo``. The body carries light inline markup the UI styles. The
function always returns exactly three signals, padding with an all-clear note.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from datum.analysis.columns import pick_category
from datum.analysis.quality import detect_outliers

Signal = tuple[str, str, str]

# Correlation strength above which a relationship is flagged "high" severity.
STRONG_CORRELATION = 0.8
# Outlier share (percent) above which the anomaly signal is "high" severity.
HIGH_OUTLIER_PCT = 8.0


def _title(name: str) -> str:
    return name.replace("_", " ").title()


def derive_signals(
    df: pd.DataFrame, numeric: list[str], categorical: list[str], _dates: list[str]
) -> list[Signal]:
    """Return up to three ranked insight signals for the dataset."""
    signals: list[Signal] = []

    # 1. Strongest numeric relationship.
    if len(numeric) >= 2:
        corr = df[numeric].corr()
        magnitude = corr.abs().values.copy()
        np.fill_diagonal(magnitude, 0)
        if magnitude.size and magnitude.max() > 0:
            i, j = np.unravel_index(np.argmax(magnitude), magnitude.shape)
            r = corr.iloc[i, j]
            signals.append(
                (
                    "hi" if abs(r) >= STRONG_CORRELATION else "md",
                    f"<b>{_title(numeric[i])} drives {_title(numeric[j])}</b> — "
                    f"correlation <code>r={r:.2f}</code>. Strongest numeric relationship in the set.",
                    "correlation · auto",
                )
            )

    # 2. Worst outlier column.
    worst, worst_pct = None, 0.0
    for c in numeric:
        clean = df[c].dropna()
        if len(clean) < 5:
            continue
        outliers, _, _ = detect_outliers(clean)
        pct = len(outliers) / len(clean) * 100
        if pct > worst_pct:
            worst, worst_pct = c, pct
    if worst and worst_pct > 1:
        signals.append(
            (
                "hi" if worst_pct > HIGH_OUTLIER_PCT else "md",
                f"<b>{_title(worst)} has outliers</b> — "
                f"<code>{worst_pct:.1f}%</code> of values fall outside the expected range.",
                "anomaly · IQR",
            )
        )

    # 3. A data-quality or distribution note.
    missing = df.isnull().mean()
    dupes = df.duplicated().sum()
    category = pick_category(df, categorical)
    if missing.max() > 0:
        col = missing.idxmax()
        signals.append(
            (
                "md",
                f"<b>{_title(col)} is incomplete</b> — "
                f"<code>{missing.max() * 100:.1f}%</code> missing. Worth imputing or filtering.",
                "quality · auto",
            )
        )
    elif dupes:
        signals.append(
            ("md", f"<b>{dupes} duplicate rows</b> detected — review before aggregating.", "quality · auto")
        )
    elif category:
        top = df[category].value_counts(normalize=True)
        if len(top):
            signals.append(
                (
                    "lo",
                    f"<b>{top.index[0]} dominates {_title(category)}</b> — "
                    f"<code>{top.iloc[0] * 100:.0f}%</code> of rows.",
                    "distribution · auto",
                )
            )

    while len(signals) < 3:
        signals.append(
            ("lo", "<b>Dataset looks clean</b> — no further anomalies at this threshold.", "status · auto")
        )
    return signals[:3]
