"""Trends page: resample a time series with a rolling average."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from ui.components import styled_chart
from ui.context import Context

_FREQ = {"Day": "D", "Week": "W", "Month": "ME", "Quarter": "QE", "Year": "YE"}


@st.fragment
def render(ctx: Context) -> None:
    df, nc, dc = ctx.df, ctx.nc, ctx.dc
    T, C = ctx.theme, ctx.colors

    def styled(fig, title=""):
        return styled_chart(fig, T, title)

    if dc:
        tc = st.selectbox("Time column", dc, label_visibility="collapsed")
        vc = st.selectbox("Value", nc, label_visibility="collapsed")
        period = st.selectbox(
            "Period", ["Day", "Week", "Month", "Quarter", "Year"], index=2, label_visibility="collapsed"
        )
        tdf = df.set_index(tc)[vc].resample(_FREQ[period]).mean().reset_index()
        w = st.slider("Rolling window", 2, 30, 7, label_visibility="collapsed")
        tdf["roll"] = tdf[vc].rolling(w).mean()
        with st.container(border=True):
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(x=tdf[tc], y=tdf[vc], name="actual", line=dict(color=C[1], width=1.5), opacity=0.7)
            )
            fig.add_trace(
                go.Scatter(
                    x=tdf[tc], y=tdf["roll"], name=f"{w}p avg", line=dict(color=C[2], width=2.5, dash="dash")
                )
            )
            st.plotly_chart(styled(fig), use_container_width=True)
    elif nc:
        vc = st.selectbox("Value", nc, label_visibility="collapsed")
        fig = px.line(
            df.reset_index(), x="index", y=vc, template=T["plotly_theme"], color_discrete_sequence=[C[0]]
        )
        st.plotly_chart(styled(fig), use_container_width=True)
    else:
        st.info("No numeric columns for trend analysis.")
