"""Presentation-free formatting helpers (numbers and tiny inline SVGs)."""

from __future__ import annotations

from collections.abc import Iterable

import pandas as pd


def human_fmt(x: object) -> str:
    """Format a number compactly (1_500 -> '1.5K', 2_000_000 -> '2.00M').

    Non-numeric input is returned as its string form, so this is safe to call
    on mixed cells without guarding the call site.
    """
    try:
        x = float(x)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return str(x)
    a = abs(x)
    if a >= 1e9:
        return f"{x / 1e9:.2f}B"
    if a >= 1e6:
        return f"{x / 1e6:.2f}M"
    if a >= 1e3:
        return f"{x / 1e3:.1f}K"
    if a == int(a):
        return f"{int(x):,}"
    return f"{x:,.2f}"


def sparkline_svg(values: Iterable[float], color: str, w: int = 62, h: int = 24) -> str:
    """Render a minimal polyline sparkline as an inline SVG string.

    Returns an empty string when there are fewer than two finite points, so the
    caller can drop it in unconditionally.
    """
    vals = [v for v in values if pd.notna(v)]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    rng = (hi - lo) or 1
    step = w / (len(vals) - 1)
    pts = " ".join(f"{i * step:.1f},{h - 2 - ((v - lo) / rng) * (h - 4):.1f}" for i, v in enumerate(vals))
    return (
        f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<polyline fill="none" stroke="{color}" stroke-width="1.6" points="{pts}"/></svg>'
    )
