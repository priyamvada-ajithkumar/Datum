"""Export page: download data/stats/AI report and a Power BI hand-off guide."""

from __future__ import annotations

import streamlit as st

from datum.data.loader import to_excel
from ui.context import Context


@st.fragment
def render(ctx: Context) -> None:
    df, nc = ctx.df, ctx.nc

    st.markdown('<div class="sec">Download</div>', unsafe_allow_html=True)
    e1, e2, e3, e4 = st.columns(4)
    with e1:
        st.caption("Filtered data")
        st.download_button("Export CSV", df.to_csv(index=False), "datum_export.csv", "text/csv")
    with e2:
        st.caption("Data + statistics")
        st.download_button("Export Excel", to_excel(df), "datum_export.xlsx", "application/vnd.ms-excel")
    with e3:
        st.caption("Statistics only")
        if nc:
            st.download_button("Export Stats", df[nc].describe().to_csv(), "datum_stats.csv", "text/csv")
    with e4:
        st.caption("AI report")
        if st.session_state.chat_history or st.session_state.auto_summary:
            rep = "DATUM — ANALYSIS REPORT\n" + "=" * 40 + "\n\n"
            if st.session_state.auto_summary:
                rep += f"SUMMARY\n{'-' * 30}\n{st.session_state.auto_summary}\n\n"
            for ch in st.session_state.chat_history:
                rep += f"Q: {ch['question']}\nA: {ch['answer']}\n\n"
            st.download_button("Export Report", rep, "datum_report.txt", "text/plain")
        else:
            st.caption("Run an analysis first.")

    st.markdown('<div class="sec">Power BI guide</div>', unsafe_allow_html=True)
    for step, text in [
        ("1", "Download the Excel file above"),
        ("2", "Power BI Desktop → Get Data → Excel → Load"),
        ("3", "Transform Data to clean and type-cast columns"),
        ("4", "Drag fields onto the canvas from Visualisations"),
    ]:
        st.markdown(
            f'<div class="pbi-step"><span class="pbi-num">{step}</span>{text}</div>', unsafe_allow_html=True
        )
    if nc:
        ce = nc[0]
        st.markdown('<div class="sec">DAX measures</div>', unsafe_allow_html=True)
        for name, dax in [
            (f"Total {ce}", f"Total {ce} = SUM(Table[{ce}])"),
            (f"Avg {ce}", f"Avg {ce} = AVERAGE(Table[{ce}])"),
            ("Row count", "Row Count = COUNTROWS(Table)"),
        ]:
            st.markdown(f"**{name}**")
            st.code(dax, language="text")
