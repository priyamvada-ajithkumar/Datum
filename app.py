"""Datum — Streamlit entrypoint.

This file owns only orchestration: page config, theme, the data-load + filter
pipeline, navigation and dispatch. All rendering lives in the ``ui`` package and
all analysis in the framework-agnostic ``datum`` package.
"""

import os

import streamlit as st
from dotenv import load_dotenv

from datum.analysis.quality import data_summary, quality_score
from datum.data.loader import load_dataframe as _load_dataframe
from datum.llm.client import LLMError, MissingAPIKeyError, build_llm
from datum.llm.client import ask as client_ask
from datum.llm.client import summarize as client_summarize
from themes import THEMES, get_css
from ui import landing
from ui.components import theme_toggle
from ui.context import Context
from ui.pages import PAGES
from ui.styles import POLISH_CSS

try:
    from streamlit_option_menu import option_menu

    HAS_OM = True
except Exception:
    HAS_OM = False

load_dotenv()
groq_key = os.getenv("GROQ_API_KEY")

st.set_page_config(page_title="Datum", page_icon="D", layout="wide", initial_sidebar_state="expanded")

for k, v in {
    "theme": "dark",
    "chat_history": [],
    "auto_summary": None,
    "last_file": None,
    "cmd_last": None,
    "up_gen": 0,  # bumped to reset the file_uploader widget on "New dataset"
}.items():
    st.session_state.setdefault(k, v)

T = THEMES[st.session_state.theme]
st.markdown(get_css(T), unsafe_allow_html=True)
st.markdown(POLISH_CSS, unsafe_allow_html=True)
C = T["chart_colors"]

# Cache the expensive file parse so reruns are instant.
load_dataframe = st.cache_data(show_spinner=False)(_load_dataframe)


@st.cache_resource(show_spinner=False)
def get_llm():
    return build_llm(groq_key)


try:
    llm = get_llm()
except MissingAPIKeyError:
    llm = None


def run_or_warn(fn, *args):
    """Run an LLM helper, surfacing a friendly message instead of crashing."""
    if llm is None:
        st.warning("AI features are disabled — set GROQ_API_KEY in your .env to enable them.")
        return None
    try:
        return fn(llm, *args)
    except LLMError as exc:
        st.error(str(exc))
        return None


def reset_dataset():
    """Clear the loaded file and reset the uploader, returning to the landing screen."""
    for key in ("loaded_bytes", "loaded_name", "last_file", "auto_summary"):
        st.session_state.pop(key, None)
    st.session_state.up_gen += 1  # forces the file_uploader widget to reset
    st.rerun()


def toggle_theme():
    st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
    st.rerun()


# ── Sidebar: brand, upload, navigation, theme toggle ──────────────────────────
with st.sidebar:
    st.markdown(
        '<div class="brand"><span class="brand-logo">datum</span>'
        '<span class="brand-eyebrow">intelligence</span></div>',
        unsafe_allow_html=True,
    )
    # Dynamic key lets "New dataset" reset the widget so it can't reload the old file.
    side_file = st.file_uploader(
        "Upload / replace dataset", type=["csv", "xlsx"], key=f"up_side_{st.session_state.up_gen}"
    )
    if side_file is not None:
        st.session_state["loaded_bytes"] = side_file.getvalue()
        st.session_state["loaded_name"] = side_file.name
    file_name = st.session_state.get("loaded_name")

    sections = [
        "Overview",
        "Explore",
        "Compare",
        "Quality",
        "Trends",
        "Sentiment",
        "Ask Datum",
        "Insights",
        "Export",
    ]
    icons = [
        "grid-3x3-gap",
        "compass",
        "bar-chart-steps",
        "shield-check",
        "graph-up",
        "chat-square-text",
        "stars",
        "lightbulb",
        "download",
    ]
    # Navigation only makes sense once a dataset is loaded.
    nav = "Overview"
    if file_name is not None:
        if HAS_OM:
            nav = option_menu(
                None,
                sections,
                icons=icons,
                default_index=0,
                styles={
                    "container": {"padding": "4px 0", "background-color": "transparent"},
                    "icon": {"color": T["text_muted"], "font-size": "15px"},
                    "nav-link": {
                        "font-size": "14px",
                        "color": T["text_muted"],
                        "padding": "8px 12px",
                        "border-radius": "9px",
                        "margin": "2px 0",
                        "--hover-color": T["surface2"],
                    },
                    "nav-link-selected": {
                        "background-color": T["accent_soft"],
                        "color": T["accent"],
                        "font-weight": "600",
                    },
                },
            )
        else:
            nav = st.radio("Section", sections, label_visibility="collapsed")

        if st.button("↻ New dataset", use_container_width=True, key="new_side"):
            reset_dataset()

    # Theme toggle is always available, including on the landing screen.
    nxt = "Light" if st.session_state.theme == "dark" else "Dark"
    if st.button(f"{nxt} mode", use_container_width=True, key="theme_side"):
        toggle_theme()


# ── Landing / empty state ─────────────────────────────────────────────────────
if file_name is None:
    landing.render(T)
    st.stop()

# ── Load + parse (cached on the file bytes, so reruns don't re-parse) ──────────
try:
    raw_df = load_dataframe(st.session_state["loaded_bytes"], file_name)
except Exception:
    st.error(
        f"⚠️ Couldn't read **{file_name}**. It may be corrupt, password-protected, "
        "or not a valid CSV / Excel file. Please try a different file."
    )
    if st.button("↻ Upload another file"):
        reset_dataset()
    st.stop()

if raw_df.empty or raw_df.shape[1] == 0:
    st.warning(f"**{file_name}** has no readable rows or columns.")
    if st.button("↻ Upload another file"):
        reset_dataset()
    st.stop()

cc_all = raw_df.select_dtypes(include=["object", "string"]).columns.tolist()
dc_all = raw_df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()

if st.session_state.last_file != file_name:
    st.session_state.last_file = file_name
    st.session_state.auto_summary = None


# ── Top bar: page title, quick actions, global command bar ────────────────────
tcol, theme_col, new_col = st.columns([12, 1, 1])
with tcol:
    st.markdown(
        f'<div class="page-h">{nav}</div>'
        f'<div class="page-sub">{file_name} · {len(raw_df):,} rows · {len(raw_df.columns)} columns</div>',
        unsafe_allow_html=True,
    )
with theme_col:
    theme_toggle("theme_top")
with new_col:
    if st.button("↻", key="new_top", help="Upload a new dataset", use_container_width=True):
        reset_dataset()

cmd = st.text_input(
    "cmd", placeholder="Ask Datum anything about this data…  ⌘K", label_visibility="collapsed", key="cmd"
)


# ── Filters → the working dataframe ───────────────────────────────────────────
active = {}
fcols = cc_all[:4]
ncols = min((len(fcols) + (1 if dc_all else 0)) or 1, 5)
cols = st.columns(ncols)
idx = 0
for c in fcols:
    with cols[idx % ncols]:
        vals = st.multiselect(c, sorted(raw_df[c].dropna().unique()), key=f"f_{c}", placeholder=c)
        if vals:
            active[c] = vals
    idx += 1

df = raw_df.copy()
if dc_all:
    dcc = dc_all[0]
    mn, mx = raw_df[dcc].min(), raw_df[dcc].max()
    with cols[idx % ncols]:
        dr = st.date_input("Period", value=(mn, mx), min_value=mn, max_value=mx, key="dr")
    if isinstance(dr, (list, tuple)) and len(dr) == 2:
        df = df[(df[dcc].dt.date >= dr[0]) & (df[dcc].dt.date <= dr[1])]
for c, v in active.items():
    df = df[df[c].isin(v)]

nc = df.select_dtypes(include="number").columns.tolist()
cc = df.select_dtypes(include=["object", "string"]).columns.tolist()
dc = df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()
qs = quality_score(df)


# ── Command bar handler ───────────────────────────────────────────────────────
if cmd and st.session_state.cmd_last != cmd:
    st.session_state.cmd_last = cmd
    with st.spinner("Datum is thinking…"):
        answer = run_or_warn(client_ask, cmd, data_summary(df))
    if answer:
        st.session_state.chat_history.append({"question": cmd, "answer": answer})
        st.markdown(f'<div class="ai-card" style="margin-top:.6rem">{answer}</div>', unsafe_allow_html=True)


# ── Build the render context and dispatch to the selected page ────────────────
ctx = Context(
    file_name=file_name,
    raw_df=raw_df,
    df=df,
    nc=nc,
    cc=cc,
    dc=dc,
    qs=qs,
    theme=T,
    colors=C,
    llm_available=llm is not None,
    ask=lambda q: run_or_warn(client_ask, q, data_summary(df)),
    summarize=lambda: run_or_warn(client_summarize, data_summary(df)),
)

PAGES.get(nav, PAGES["Overview"])(ctx)
