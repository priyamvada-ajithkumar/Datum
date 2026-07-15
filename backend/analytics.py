"""Turn a DataFrame into JSON-safe payloads for the API, via the datum core."""

from __future__ import annotations

import json
import math
from typing import Any

import pandas as pd

from datum.analysis.columns import compute_delta, find_text_col, pick_category, pick_headlines
from datum.analysis.correlation import ranked_correlations
from datum.analysis.quality import detect_outliers, quality_score
from datum.analysis.sentiment import score_sentiment
from datum.analysis.signals import derive_signals
from datum.format import human_fmt


def _num(x: Any) -> float | int | None:
    """Cast numpy/pandas scalars to JSON-safe Python numbers (or None)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    if math.isnan(f) or math.isinf(f):
        return None
    return int(f) if f.is_integer() else round(f, 4)


def column_groups(df: pd.DataFrame) -> tuple[list[str], list[str], list[str]]:
    nc = df.select_dtypes(include="number").columns.tolist()
    cc = df.select_dtypes(include=["object", "string"]).columns.tolist()
    dc = df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()
    return nc, cc, dc


def profile(name: str, df: pd.DataFrame) -> dict:
    """Lightweight dataset profile returned right after upload."""
    nc, cc, dc = column_groups(df)
    return {
        "name": name,
        "rows": int(len(df)),
        "cols": int(df.shape[1]),
        "quality": quality_score(df),
        "missing": int(df.isnull().sum().sum()),
        "columns": [{"name": c, "type": str(df[c].dtype)} for c in df.columns],
        "numeric": nc,
        "categorical": cc,
        "datetime": dc,
    }


def _kpis(df: pd.DataFrame, nc: list[str], dc: list[str]) -> list[dict]:
    cards: list[dict] = []
    order = df.sort_values(dc[0]) if dc else df
    for col in pick_headlines(df, nc, 2):
        series = order[col]
        spark = series.dropna().tolist()
        if len(spark) > 24:
            spark = pd.Series(spark).rolling(max(2, len(spark) // 18)).mean().dropna().tolist()
        cv = series.std() / abs(series.mean()) if series.mean() else 1
        agg = series.sum() if cv < 0.6 else series.mean()
        outs, _, _ = detect_outliers(df[col].dropna())
        cards.append(
            {
                "label": col.replace("_", " ").title(),
                "value": human_fmt(agg),
                "delta": _num(compute_delta(series)),
                "outlier": bool(len(outs)),
                "spark": [_num(v) for v in spark],
            }
        )
    cards.append({"label": "Rows", "value": f"{len(df):,}"})
    cards.append({"label": "Data quality", "value": f"{quality_score(df):.0f}%"})
    cards.append({"label": "Missing cells", "value": human_fmt(int(df.isnull().sum().sum()))})
    return cards


def _breakdown(df: pd.DataFrame, nc: list[str], cc: list[str]) -> dict | None:
    cat = pick_category(df, cc)
    if not cat or not nc:
        return None
    metric = pick_headlines(df, nc, 1)[0]
    g = df.groupby(cat)[metric].sum().sort_values(ascending=False).head(6)
    return {
        "category": cat.replace("_", " ").title(),
        "metric": metric.replace("_", " ").title(),
        "data": [{"label": str(k), "value": _num(v)} for k, v in g.items()],
    }


def _trend(df: pd.DataFrame, nc: list[str], dc: list[str]) -> dict | None:
    heads = pick_headlines(df, nc, 1)
    if not heads or not dc:
        return None
    col = heads[0]
    ts = df.set_index(dc[0])[col].resample("ME").mean().reset_index()
    ts["roll"] = ts[col].rolling(3, min_periods=1).mean()
    return {
        "label": col.replace("_", " ").title(),
        "data": [
            {"x": str(r[dc[0]])[:10], "y": _num(r[col]), "roll": _num(r["roll"])} for _, r in ts.iterrows()
        ],
    }


def _sentiment(df: pd.DataFrame, cc: list[str]) -> dict | None:
    col = find_text_col(df, cc)
    if not col:
        return None
    labels = df[col].dropna().head(300).apply(lambda x: score_sentiment(x)[1]).value_counts()
    return {
        "positive": int(labels.get("Positive", 0)),
        "neutral": int(labels.get("Neutral", 0)),
        "negative": int(labels.get("Negative", 0)),
    }


def overview(df: pd.DataFrame) -> dict:
    """Full payload for the Overview dashboard."""
    nc, cc, dc = column_groups(df)
    corr = ranked_correlations(df, nc, k=5, min_abs=0.0)
    signals = derive_signals(df, nc, cc, dc)
    return {
        "kpis": _kpis(df, nc, dc) if nc else [],
        "signals": [{"severity": s, "body": b, "meta": m} for s, b, m in signals],
        "correlations": [
            {
                "a": c.a.replace("_", " "),
                "b": c.b.replace("_", " "),
                "pearson": c.pearson,
                "spearman": c.spearman,
                "strength": c.strength,
                "nonlinear": c.nonlinear,
            }
            for c in corr
        ],
        "breakdown": _breakdown(df, nc, cc),
        "trend": _trend(df, nc, dc),
        "sentiment": _sentiment(df, cc),
        "recent": json.loads(df.head(6).to_json(orient="records", date_format="iso")),
        "columns": list(df.columns),
    }
