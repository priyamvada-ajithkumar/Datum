"""Explore page: data preview, distribution, scatter and summary statistics."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from ui.components import styled_chart
from ui.context import Context


@st.fragment
def render(ctx: Context) -> None:
    df, nc = ctx.df, ctx.nc
    T, C = ctx.theme, ctx.colors

    def styled(fig, title=""):
        return styled_chart(fig, T, title)

    st.markdown('<div class="sec">Preview</div>', unsafe_allow_html=True)
    n_rows = st.slider("Rows", 5, min(200, len(df)), 20, label_visibility="collapsed")
    st.dataframe(df.head(n_rows), use_container_width=True)
    if nc:
        v1, v2 = st.columns(2)
        with v1:
            with st.container(border=True):
                st.markdown('<span class="card-t">Distribution</span>', unsafe_allow_html=True)
                sel = st.selectbox("Column", nc, key="dist", label_visibility="collapsed")
                fig = px.histogram(
                    df, x=sel, nbins=30, template=T["plotly_theme"], color_discrete_sequence=C, opacity=0.85
                )
                st.plotly_chart(styled(fig), use_container_width=True)
        with v2:
            if len(nc) >= 2:
                with st.container(border=True):
                    st.markdown('<span class="card-t">Scatter</span>', unsafe_allow_html=True)
                    xc = st.selectbox("X", nc, key="sx", label_visibility="collapsed")
                    yc = st.selectbox(
                        "Y", nc, index=min(1, len(nc) - 1), key="sy", label_visibility="collapsed"
                    )
                    fig = px.scatter(
                        df, x=xc, y=yc, template=T["plotly_theme"], color_discrete_sequence=C, opacity=0.75
                    )
                    st.plotly_chart(styled(fig), use_container_width=True)
        st.markdown('<div class="sec">Statistics</div>', unsafe_allow_html=True)
        st.dataframe(df[nc].describe().round(3), use_container_width=True)
