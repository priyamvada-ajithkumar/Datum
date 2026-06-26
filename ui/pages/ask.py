"""Ask Datum page: natural-language Q&A over the loaded dataset."""

from __future__ import annotations

import streamlit as st

from ui.context import Context

_PRESETS = [
    ("What are the key trends?", "Trends"),
    ("Any anomalies?", "Anomalies"),
    ("Most correlated columns?", "Correlation"),
    ("Summarise quality", "Quality"),
]


@st.fragment
def render(ctx: Context) -> None:
    qp = st.columns(4)
    for i, (preset, label) in enumerate(_PRESETS):
        with qp[i]:
            if st.button(label, key=f"qp{i}", use_container_width=True):
                st.session_state["pre"] = preset
    q = st.text_input(
        "ask",
        value=st.session_state.pop("pre", ""),
        placeholder='e.g. "Which region underperforms?"',
        label_visibility="collapsed",
        key="askq",
    )
    if st.button("Run analysis", key="ask_btn") and q:
        with st.spinner("Processing…"):
            answer = ctx.ask(q)
        if answer:
            st.session_state.chat_history.append({"question": q, "answer": answer})
            st.markdown(f'<div class="ai-card">{answer}</div>', unsafe_allow_html=True)
    if st.session_state.chat_history:
        st.markdown('<div class="sec">History</div>', unsafe_allow_html=True)
        for chat in st.session_state.chat_history[::-1]:
            with st.expander(chat["question"][:80]):
                st.markdown(f'<div class="ai-card">{chat["answer"]}</div>', unsafe_allow_html=True)
