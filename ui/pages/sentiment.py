"""Sentiment page: score a free-text column and summarise the distribution."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from ui.components import get_sentiment, kpi_card, styled_chart
from ui.context import Context


@st.fragment
def render(ctx: Context) -> None:
    df, cc = ctx.df, ctx.cc
    T, C = ctx.theme, ctx.colors

    def styled(fig, title=""):
        return styled_chart(fig, T, title)

    tcols = [
        c for c in df.columns if df[c].dtype == object and df[c].dropna().astype(str).str.len().mean() > 20
    ] or cc
    if not tcols:
        st.info("No text columns detected.")
        return
    scol = st.selectbox("Text column", tcols, label_visibility="collapsed")
    if st.button("Analyse sentiment"):
        with st.spinner("Running analysis…"):
            sdf = df[[scol]].dropna().copy()
            res = sdf[scol].apply(lambda x: pd.Series(get_sentiment(x), index=["Score", "Sentiment"]))
            sdf = pd.concat([sdf, res], axis=1)
            counts = sdf["Sentiment"].value_counts()
            pos, neg, neu = counts.get("Positive", 0), counts.get("Negative", 0), counts.get("Neutral", 0)
            avg = round(sdf["Score"].mean(), 3)
            ac = T["ok"] if avg > 0.1 else (T["bad"] if avg < -0.1 else T["warn"])
            cards = [
                kpi_card(T, "Positive", pos, color=T["ok"]),
                kpi_card(T, "Negative", neg, color=T["bad"]),
                kpi_card(T, "Neutral", neu, color=T["warn"]),
                kpi_card(T, "Avg score", avg, color=ac),
            ]
            st.markdown(
                f'<div class="kpis" style="grid-template-columns:repeat(4,1fr)">{"".join(cards)}</div>',
                unsafe_allow_html=True,
            )
            s1, s2 = st.columns(2)
            with s1:
                with st.container(border=True):
                    fig = px.pie(
                        values=[pos, neg, neu],
                        names=["Positive", "Negative", "Neutral"],
                        hole=0.5,
                        color_discrete_map={"Positive": T["ok"], "Negative": T["bad"], "Neutral": T["warn"]},
                        template=T["plotly_theme"],
                    )
                    st.plotly_chart(styled(fig), use_container_width=True)
            with s2:
                with st.container(border=True):
                    fig = px.histogram(
                        sdf,
                        x="Score",
                        nbins=30,
                        template=T["plotly_theme"],
                        color_discrete_sequence=[C[0]],
                        opacity=0.85,
                    )
                    fig.add_vline(x=0, line_dash="dash", line_color=T["warn"])
                    st.plotly_chart(styled(fig), use_container_width=True)
            st.markdown('<div class="sec">Sample reviews</div>', unsafe_allow_html=True)
            r1, r2, r3 = st.columns(3)
            with r1:
                st.markdown('<span class="chip-pos">Most positive</span>', unsafe_allow_html=True)
                st.dataframe(sdf.nlargest(3, "Score")[[scol, "Score"]], use_container_width=True)
            with r2:
                st.markdown('<span class="chip-neg">Most negative</span>', unsafe_allow_html=True)
                st.dataframe(sdf.nsmallest(3, "Score")[[scol, "Score"]], use_container_width=True)
            with r3:
                st.markdown('<span class="chip-neu">Most neutral</span>', unsafe_allow_html=True)
                st.dataframe(
                    sdf.iloc[(sdf["Score"]).abs().argsort()[:3]][[scol, "Score"]], use_container_width=True
                )
