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
        if len(nc) >= 3:
            st.markdown('<div class="sec">Relationships</div>', unsafe_allow_html=True)
            with st.container(border=True):
                dims = nc[:4]
                fig = px.scatter_matrix(
                    df, dimensions=dims, template=T["plotly_theme"], color_discrete_sequence=C
                )
                fig.update_traces(
                    diagonal_visible=False, showupperhalf=False, marker=dict(size=3, opacity=0.6)
                )
                fig = styled(fig)
                fig.update_layout(height=460)
                st.plotly_chart(fig, use_container_width=True)

        st.markdown('<div class="sec">Statistics</div>', unsafe_allow_html=True)
        st.dataframe(df[nc].describe().round(3), use_container_width=True)

    if df.isnull().any().any():
        st.markdown('<div class="sec">Missing-data map</div>', unsafe_allow_html=True)
        with st.container(border=True):
            miss = df.isnull().astype(int)
            fig = px.imshow(
                miss.T,
                aspect="auto",
                color_continuous_scale=[[0.0, T["surface2"]], [1.0, T["warn"]]],
                template=T["plotly_theme"],
            )
            fig.update_traces(showscale=False)
            fig = styled(fig)
            fig.update_layout(
                height=max(180, 22 * df.shape[1]), coloraxis_showscale=False, margin=dict(l=120)
            )
            fig.update_xaxes(showticklabels=False, title="rows")
            st.plotly_chart(fig, use_container_width=True)
