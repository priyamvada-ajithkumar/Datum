"""Compare a metric across the levels of a categorical column."""

from __future__ import annotations

import pandas as pd


def group_comparison(df: pd.DataFrame, category: str, metric: str, max_groups: int = 12) -> pd.DataFrame:
    """Return mean / median / count of ``metric`` per ``category`` level, ranked."""
    g = df.dropna(subset=[category, metric]).groupby(category)[metric]
    stats = pd.DataFrame({"Mean": g.mean().round(2), "Median": g.median().round(2), "Count": g.size()})
    return stats.sort_values("Mean", ascending=False).head(max_groups)


def biggest_gap(stats: pd.DataFrame) -> dict | None:
    """Describe the gap between the top and bottom group by mean, if meaningful."""
    if len(stats) < 2:
        return None
    top, bottom = stats.iloc[0], stats.iloc[-1]
    hi, lo = top["Mean"], bottom["Mean"]
    pct = (hi - lo) / abs(lo) * 100 if lo else 0.0
    return {
        "leader": stats.index[0],
        "leader_value": hi,
        "laggard": stats.index[-1],
        "laggard_value": lo,
        "pct": pct,
    }
