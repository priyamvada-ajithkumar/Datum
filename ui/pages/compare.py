"""Compare page: break a metric down across the levels of a category."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from datum.analysis.columns import pick_category
from datum.analysis.groups import biggest_gap, group_comparison
from datum.format import human_fmt
from ui.components import explain_button, styled_chart
from ui.context import Context


@st.fragment
def render(ctx: Context) -> None:
    df, nc, cc = ctx.df, ctx.nc, ctx.cc
    T, C = ctx.theme, ctx.colors

    cats = [c for c in cc if 1 < df[c].nunique() <= 30]
    if not cats or not nc:
        st.info("Need at least one low-cardinality category and one numeric column.")
        return

    col1, col2 = st.columns(2)
    default_cat = pick_category(df, cc)
    with col1:
        category = st.selectbox(
            "Group by", cats, index=cats.index(default_cat) if default_cat in cats else 0, key="cmp_cat"
        )
    with col2:
        metric = st.selectbox("Metric", nc, key="cmp_metric")

    stats = group_comparison(df, category, metric)
    gap = biggest_gap(stats)
    if gap:
        direction = "higher" if gap["pct"] >= 0 else "lower"
        st.markdown(
            f'<div class="ai-card"><b>{gap["leader"]}</b> leads on {metric.replace("_", " ")} '
            f"(avg {human_fmt(gap['leader_value'])}), while <b>{gap['laggard']}</b> trails "
            f"(avg {human_fmt(gap['laggard_value'])}) — about <b>{abs(gap['pct']):.0f}% {direction}</b>.</div>",
            unsafe_allow_html=True,
        )

    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            st.markdown(
                f'<span class="card-t">Average {metric.replace("_", " ")} by {category.replace("_", " ")}</span>',
                unsafe_allow_html=True,
            )
            bars = stats.reset_index()
            fig = px.bar(bars, x=category, y="Mean", template=T["plotly_theme"], color_discrete_sequence=C)
            st.plotly_chart(styled_chart(fig, T), use_container_width=True)
    with right:
        with st.container(border=True):
            st.markdown('<span class="card-t">Distribution</span>', unsafe_allow_html=True)
            fig = px.box(df, x=category, y=metric, template=T["plotly_theme"], color_discrete_sequence=C)
            st.plotly_chart(styled_chart(fig, T), use_container_width=True)

    st.markdown('<div class="sec">Breakdown</div>', unsafe_allow_html=True)
    st.dataframe(stats, use_container_width=True)

    explain_button(
        ctx,
        "explain_compare",
        f"In one short sentence, explain this breakdown of {metric} by {category}: {stats['Mean'].to_dict()}",
    )
