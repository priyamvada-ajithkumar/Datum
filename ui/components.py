"""Theme-aware presentation helpers shared across pages.

These wrap the pure ``datum`` core with Streamlit/Plotly rendering and the
active theme. Sentiment scoring is cached here (in the UI layer) so reruns are
cheap while the core stays framework-agnostic.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from datum.analysis.columns import (
    find_rating_col,
    find_status_col,
    find_text_col,
    pick_headlines,
    status_class,
)
from datum.analysis.quality import detect_outliers, quality_score
from datum.analysis.sentiment import score_sentiment
from datum.format import human_fmt, sparkline_svg

# Cached sentiment: repeated reruns over the same text hit the cache.
get_sentiment = st.cache_data(max_entries=4096, show_spinner=False)(score_sentiment)


def styled_chart(fig, theme, title=""):
    """Apply the active theme to a Plotly figure."""
    t = theme
    if title:
        fig.update_layout(
            title=dict(text=title, font=dict(size=12, color=t["text_secondary"], family="Inter"))
        )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=t["plot_bg"],
        font=dict(family="Inter, sans-serif", color=t["text_muted"], size=11),
        margin=dict(l=12, r=12, t=36, b=12),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=t["text_muted"], size=10)),
    )
    fig.update_xaxes(
        gridcolor=t["grid_color"],
        linecolor=t["border"],
        tickfont=dict(size=10, color=t["tick_color"]),
        showgrid=True,
        zeroline=False,
    )
    fig.update_yaxes(
        gridcolor=t["grid_color"],
        linecolor=t["border"],
        tickfont=dict(size=10, color=t["tick_color"]),
        showgrid=True,
        zeroline=False,
    )
    return fig


def kpi_card(theme, label, value, delta=None, color=None, flag=None, spark=None):
    """Render a single KPI tile as HTML."""
    color = color or theme["accent"]
    flag_html = f'<div class="flag">{flag}</div>' if flag else ""
    if delta is None:
        drow = ""
    else:
        cls = "up" if delta >= 0.05 else ("down" if delta <= -0.05 else "flat")
        arrow = "▲" if delta >= 0.05 else ("▼" if delta <= -0.05 else "■")
        drow = f'<span class="delta {cls}">{arrow} {abs(delta):.1f}%</span>'
    spark_html = sparkline_svg(spark, color) if spark is not None else ""
    return (
        f'<div class="kpi">{flag_html}<div class="k">{label}</div>'
        f'<div class="v">{value}</div>'
        f'<div class="krow">{drow}{spark_html}</div></div>'
    )


def derive_kpis(df, nc, dc, theme):
    """Build the headline KPI tiles for the Overview page."""
    from datum.analysis.columns import compute_delta

    cards = []
    order = df.sort_values(dc[0]) if dc else df
    for col in pick_headlines(df, nc, 2):
        series = order[col]
        delta = compute_delta(series)
        outs, _, _ = detect_outliers(df[col].dropna())
        flag = "outlier" if len(outs) else None
        spark = series.dropna().tolist()
        if len(spark) > 24:
            spark = pd.Series(spark).rolling(max(2, len(spark) // 18)).mean().dropna().tolist()
        cv = series.std() / abs(series.mean()) if series.mean() else 1
        agg = series.sum() if cv < 0.6 else series.mean()
        cards.append(
            kpi_card(
                theme, col.replace("_", " ").title(), human_fmt(agg), delta=delta, flag=flag, spark=spark
            )
        )
    cards.append(kpi_card(theme, "Rows", f"{len(df):,}"))
    qsc = quality_score(df)
    qcol = theme["ok"] if qsc >= 80 else (theme["warn"] if qsc >= 50 else theme["bad"])
    cards.append(kpi_card(theme, "Data quality", f"{qsc:.0f}%", color=qcol))
    miss = int(df.isnull().sum().sum())
    cards.append(
        kpi_card(theme, "Missing cells", human_fmt(miss), color=theme["warn"] if miss else theme["accent"])
    )
    return cards


def signal_rail(signals, subtitle=""):
    """Render the 'What Datum found' insight rail from derived signals."""
    ins = "".join(
        f'<div class="ins"><span class="sev {sev}"></span>'
        f'<div class="body">{body}<span class="meta-t">{meta}</span></div></div>'
        for sev, body, meta in signals
    )
    return (
        f'<div class="ai-card"><div class="ai-h"><span class="ic">✦</span>'
        f'<span class="t">What Datum found<small>{len(signals)} signals{subtitle}</small></span></div>{ins}</div>'
    )


def theme_toggle(key):
    """Render a compact icon button that flips between light and dark themes."""
    is_dark = st.session_state.get("theme", "dark") == "dark"
    icon = "☀" if is_dark else "🌙"
    if st.button(icon, key=key, help="Switch light / dark theme", use_container_width=True):
        st.session_state.theme = "light" if is_dark else "dark"
        st.rerun()


def explain_button(ctx, key, prompt):
    """Render an 'Explain' button that asks the LLM for a one-line takeaway.

    No-op when AI is unavailable, so pages can drop it in unconditionally.
    """
    if not getattr(ctx, "llm_available", False):
        return
    if st.button("✦ Explain", key=key):
        with st.spinner("Datum is thinking…"):
            answer = ctx.ask(prompt)
        if answer:
            st.markdown(
                f'<div class="ai-card" style="margin-top:.4rem">{answer}</div>', unsafe_allow_html=True
            )


def correlation_rail(pairs, theme):
    """Render ranked correlation pairs as a compact list (HTML).

    ``pairs`` is a list of ``datum.analysis.correlation.Correlation``. Positive
    links are tinted with the 'ok' color, negative with 'bad', negligible muted.
    """
    t = theme
    if not pairs:
        return (
            '<div class="corr-empty" style="color:{m};font-size:.82rem;padding:.6rem .2rem;line-height:1.5">'
            "No strong correlations — the numeric columns move largely independently.</div>"
        ).format(m=t["text_muted"])

    rows = ""
    for c in pairs:
        sign = "+" if c.pearson >= 0 else "−"
        col = t["ok"] if c.pearson >= 0.2 else (t["bad"] if c.pearson <= -0.2 else t["text_muted"])
        tag = c.strength + (" · non-linear" if c.nonlinear else "")
        rows += (
            f'<div style="display:flex;align-items:center;justify-content:space-between;gap:.5rem;'
            f'padding:.42rem 0;border-bottom:1px solid {t["border"]}">'
            f'<span style="font-size:.82rem;color:{t["text_secondary"]}">'
            f'{c.a.replace("_", " ")} <span style="color:{t["text_faint"]}">↔</span> {c.b.replace("_", " ")}</span>'
            f'<span style="display:flex;align-items:center;gap:.5rem">'
            f'<span style="font-family:monospace;font-size:.8rem;color:{col};font-weight:600">{sign}{abs(c.pearson):.2f}</span>'
            f'<span style="font-size:.66rem;text-transform:uppercase;letter-spacing:.04em;color:{t["text_muted"]}">{tag}</span>'
            f"</span></div>"
        )
    return f'<div class="corr-list">{rows}</div>'


def recent_table(df, nc, cc, dc, theme):
    """Render the 'Recent records' table, choosing the most relevant columns."""
    t = theme
    rows = df.head(6)
    id_col = next((c for c in df.columns if "id" in c.lower()), df.columns[0])
    date_col = dc[0] if dc else None
    status_col = find_status_col(df, cc)
    rating_col = find_rating_col(df, nc)
    heads_num = pick_headlines(df, nc, 1)
    val_col = heads_num[0] if heads_num else (nc[0] if nc else None)
    text_col = find_text_col(df, [c for c in cc if c != status_col])

    heads = ["#", id_col]
    if date_col:
        heads.append(str(date_col))
    if status_col:
        heads.append(status_col)
    if rating_col:
        heads.append(rating_col)
    if val_col:
        heads.append(val_col)
    if text_col:
        heads.append("detail")
    th = "".join(f"<th>{h}</th>" for h in heads)

    body = ""
    for n, (_, r) in enumerate(rows.iterrows(), 1):
        cells = [
            f"<td class='mono' style='color:var(--faint);font-size:.7rem'>{n}</td>",
            f"<td><span class='cid'>{str(r[id_col])[:14]}</span></td>",
        ]
        if date_col:
            cells.append(f"<td class='mono' style='font-size:.72rem'>{str(r[date_col])[:10]}</td>")
        if status_col:
            cells.append(f"<td><span class='pill {status_class(r[status_col])}'>{r[status_col]}</span></td>")
        if rating_col:
            try:
                rv, mx = float(r[rating_col]), float(df[rating_col].max()) or 1
                cl, bg = (
                    (t["ok"], t["ok_soft"])
                    if rv >= 0.7 * mx
                    else (t["warn"], t["warn_soft"])
                    if rv >= 0.4 * mx
                    else (t["bad"], t["bad_soft"])
                )
                cells.append(
                    f"<td><span class='rate' style='color:{cl};background:{bg}'>{human_fmt(rv)}</span></td>"
                )
            except Exception:
                cells.append(f"<td>{r[rating_col]}</td>")
        if val_col:
            cells.append(f"<td class='rev'>{human_fmt(r[val_col])}</td>")
        if text_col:
            anom = ""
            if rating_col:
                try:
                    sc, _ = get_sentiment(str(r[text_col]))
                    mx = float(df[rating_col].max()) or 1
                    rv = float(r[rating_col])
                    if (sc < -0.1 and rv >= 0.7 * mx) or (sc > 0.1 and rv <= 0.4 * mx):
                        anom = "<span class='anom' title='sentiment mismatch'></span>"
                except Exception:
                    pass
            cells.append(f"<td>{str(r[text_col])[:46]}{anom}</td>")
        body += "<tr>" + "".join(cells) + "</tr>"
    return f"<table class='recent'><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>"
