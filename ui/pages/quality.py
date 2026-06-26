"""Quality page: missing values, duplicates, IQR outliers and schema."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from datum.analysis.quality import detect_outliers
from ui.context import Context


@st.fragment
def render(ctx: Context) -> None:
    df, nc, qs = ctx.df, ctx.nc, ctx.qs

    st.markdown(
        f'<div style="margin:.5rem 0 1rem"><span class="qpill"><span class="dot"></span>{qs}% quality</span></div>',
        unsafe_allow_html=True,
    )
    missing = df.isnull().sum()
    mdf = pd.DataFrame({"Count": missing, "%": (missing / len(df) * 100).round(2)}).sort_values(
        "%", ascending=False
    )
    mdf = mdf[mdf["Count"] > 0]
    if len(mdf):
        st.markdown(
            f'<div class="issue-row warn"><span class="issue-icon">!</span><div class="issue-text"><b>{len(mdf)} columns</b> have missing values</div></div>',
            unsafe_allow_html=True,
        )
        st.dataframe(mdf, use_container_width=True)
    else:
        st.markdown(
            '<div class="issue-row ok"><span class="issue-icon">ok</span><div class="issue-text"><b>No missing values</b> found</div></div>',
            unsafe_allow_html=True,
        )
    dup = df.duplicated().sum()
    cls = "ok" if dup == 0 else "danger"
    msg = (
        "<b>No duplicate rows</b>"
        if dup == 0
        else f"<b>{dup} duplicate rows</b> ({dup / len(df) * 100:.1f}%)"
    )
    st.markdown(
        f'<div class="issue-row {cls}"><span class="issue-icon">{"ok" if dup == 0 else "!"}</span><div class="issue-text">{msg}</div></div>',
        unsafe_allow_html=True,
    )
    if nc:
        st.markdown('<div class="sec">Outlier detection</div>', unsafe_allow_html=True)
        od = []
        for c in nc:
            cl = df[c].dropna()
            outs, lo, hi = detect_outliers(cl)
            od.append(
                {
                    "Column": c,
                    "Outliers": len(outs),
                    "%": round(len(outs) / len(cl) * 100, 2) if len(cl) else 0,
                    "Lower": round(lo, 3),
                    "Upper": round(hi, 3),
                }
            )
        st.dataframe(pd.DataFrame(od).sort_values("Outliers", ascending=False), use_container_width=True)
    st.markdown('<div class="sec">Schema</div>', unsafe_allow_html=True)
    st.dataframe(
        pd.DataFrame(
            {
                "Column": df.columns,
                "Type": df.dtypes.astype(str).values,
                "Unique": [df[c].nunique() for c in df.columns],
            }
        ),
        use_container_width=True,
    )
