"""Overview page: KPIs, an AI-annotated trend, an insight rail and key charts."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from datum.analysis.columns import find_text_col, is_id_like, pick_category, pick_headlines
from datum.analysis.signals import derive_signals
from ui.components import derive_kpis, get_sentiment, recent_table, signal_rail, styled_chart
from ui.context import Context


@st.fragment
def render(ctx: Context) -> None:
    df, nc, cc, dc = ctx.df, ctx.nc, ctx.cc, ctx.dc
    T, C = ctx.theme, ctx.colors

    def styled(fig, title=""):
        return styled_chart(fig, T, title)

    st.markdown('<div class="sec">Key metrics</div>', unsafe_allow_html=True)
    if nc:
        st.markdown(f'<div class="kpis">{"".join(derive_kpis(df, nc, dc, T))}</div>', unsafe_allow_html=True)
    else:
        st.info("No numeric columns to summarise.")

    st.markdown(
        '<div class="sec">Performance <span class="ai-tag">AI annotated</span></div>', unsafe_allow_html=True
    )
    left, right = st.columns([2, 1])
    with left:
        with st.container(border=True):
            head = pick_headlines(df, nc, 1)
            if head and dc:
                col = head[0]
                st.markdown(
                    f'<span class="card-t">{col.replace("_", " ").title()} over time</span>',
                    unsafe_allow_html=True,
                )
                ts = df.set_index(dc[0])[col].resample("ME").mean().reset_index()
                ts["roll"] = ts[col].rolling(3, min_periods=1).mean()
                fig = go.Figure()
                fig.add_trace(
                    go.Scatter(
                        x=ts[dc[0]],
                        y=ts[col],
                        name="actual",
                        line=dict(color=C[0], width=2.4),
                        fill="tozeroy",
                        fillcolor="rgba(129,140,248,0.12)",
                    )
                )
                fig.add_trace(
                    go.Scatter(
                        x=ts[dc[0]],
                        y=ts["roll"],
                        name="3-mo avg",
                        line=dict(color=C[2], width=1.8, dash="dash"),
                    )
                )
                if ts[col].notna().sum() > 2:
                    z = (ts[col] - ts[col].mean()) / (ts[col].std() or 1)
                    if z.abs().max() > 1.6:
                        p = int(z.abs().idxmax())
                        fig.add_trace(
                            go.Scatter(
                                x=[ts[dc[0]][p]],
                                y=[ts[col][p]],
                                mode="markers",
                                name="anomaly",
                                marker=dict(color=T["warn"], size=11, line=dict(color=T["surface"], width=2)),
                            )
                        )
                        fig.add_annotation(
                            x=ts[dc[0]][p],
                            y=ts[col][p],
                            text="spike",
                            font=dict(color=T["warn"], size=10),
                            showarrow=True,
                            arrowcolor=T["warn"],
                        )
                st.plotly_chart(styled(fig), use_container_width=True)
            elif head:
                col = head[0]
                st.markdown(
                    f'<span class="card-t">{col.replace("_", " ").title()} by row</span>',
                    unsafe_allow_html=True,
                )
                fig = px.line(
                    df.reset_index(),
                    x="index",
                    y=col,
                    color_discrete_sequence=[C[0]],
                    template=T["plotly_theme"],
                )
                fig.update_traces(line_width=2)
                st.plotly_chart(styled(fig), use_container_width=True)
            else:
                st.info("No numeric column for the trend chart.")
    with right:
        st.markdown(signal_rail(derive_signals(df, nc, cc, dc), " · auto-generated"), unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            catcol = pick_category(df, cc)
            if catcol and nc:
                vcol = pick_headlines(df, nc, 1)[0]
                st.markdown(
                    f'<span class="card-t">{vcol.replace("_", " ").title()} by {catcol.replace("_", " ").title()}</span>',
                    unsafe_allow_html=True,
                )
                g = df.groupby(catcol)[vcol].sum().sort_values(ascending=False).head(6).reset_index()
                fig = px.bar(g, x=catcol, y=vcol, template=T["plotly_theme"], color_discrete_sequence=C)
                st.plotly_chart(styled(fig), use_container_width=True)
            else:
                st.caption("Need a category + numeric column.")
    with c2:
        with st.container(border=True):
            tcol2 = find_text_col(df, cc)
            if tcol2:
                st.markdown('<span class="card-t">Review sentiment</span>', unsafe_allow_html=True)
                labs = df[tcol2].dropna().head(300).apply(lambda x: get_sentiment(x)[1]).value_counts()
                vals = [labs.get("Positive", 0), labs.get("Neutral", 0), labs.get("Negative", 0)]
                fig = px.pie(
                    values=vals,
                    names=["Positive", "Neutral", "Negative"],
                    hole=0.55,
                    color_discrete_sequence=[T["ok"], T["warn"], T["bad"]],
                    template=T["plotly_theme"],
                )
                fig.update_traces(
                    textfont=dict(color=T["text_primary"], size=10),
                    marker=dict(line=dict(color=T["surface"], width=2)),
                )
                st.plotly_chart(styled(fig), use_container_width=True)
            elif cc:
                st.markdown(
                    f'<span class="card-t">{cc[0].title()} composition</span>', unsafe_allow_html=True
                )
                vc = df[cc[0]].value_counts().head(6)
                fig = px.pie(
                    values=vc.values,
                    names=vc.index,
                    hole=0.55,
                    color_discrete_sequence=C,
                    template=T["plotly_theme"],
                )
                fig.update_traces(marker=dict(line=dict(color=T["surface"], width=2)))
                st.plotly_chart(styled(fig), use_container_width=True)
            else:
                st.caption("No category or text column.")
    with c3:
        with st.container(border=True):
            corr_cols = [c for c in nc if not is_id_like(df, c)][:6]
            if len(corr_cols) >= 2:
                st.markdown('<span class="card-t">Correlation</span>', unsafe_allow_html=True)
                cm = df[corr_cols].corr().round(2)
                fig = px.imshow(
                    cm,
                    text_auto=".2f",
                    aspect="auto",
                    zmin=-1,
                    zmax=1,
                    color_continuous_scale=[[0.0, T["bad"]], [0.5, T["surface3"]], [1.0, T["accent"]]],
                    template=T["plotly_theme"],
                )
                fig.update_traces(textfont=dict(size=9, color=T["text_secondary"]))
                fig.update_layout(
                    height=300,
                    coloraxis_colorbar=dict(thickness=8, len=0.85, tickfont=dict(size=9), title=""),
                )
                fig.update_xaxes(showgrid=False, side="bottom")
                fig.update_yaxes(showgrid=False)
                st.plotly_chart(styled(fig), use_container_width=True)
            else:
                st.caption("Need 2+ numeric columns.")

    st.markdown('<div class="sec">Recent records</div>', unsafe_allow_html=True)
    st.markdown(recent_table(df, nc, cc, dc, T), unsafe_allow_html=True)
