"""Insights page: ranked signals plus an LLM narrative summary."""

from __future__ import annotations

import streamlit as st

from datum.analysis.signals import derive_signals
from ui.components import signal_rail
from ui.context import Context


@st.fragment
def render(ctx: Context) -> None:
    df, nc, cc, dc = ctx.df, ctx.nc, ctx.cc, ctx.dc

    if st.session_state.auto_summary is None:
        with st.spinner("Analysing dataset…"):
            st.session_state.auto_summary = ctx.summarize()

    st.markdown('<div class="sec">Signals <span class="ai-tag">auto</span></div>', unsafe_allow_html=True)
    st.markdown(signal_rail(derive_signals(df, nc, cc, dc)), unsafe_allow_html=True)

    st.markdown('<div class="sec">Narrative summary</div>', unsafe_allow_html=True)
    if st.session_state.auto_summary:
        st.markdown(
            f'<div class="summary-card">{st.session_state.auto_summary}</div>', unsafe_allow_html=True
        )
