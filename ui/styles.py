"""Additive polish layered on top of the base theme CSS.

Kept separate (and purely additive) so it enhances motion, depth and focus
states without touching the base palette in ``themes.py``.
"""

POLISH_CSS = """
<style>
/* Smooth, content-only fade-in on each rerun (snappy, not sluggish). */
section.main .block-container { animation: datum-fade .28s ease both; }
@keyframes datum-fade { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }

/* Lift KPI tiles and cards on hover for a tactile, modern feel. */
.kpi, .ai-card, .feat { transition: transform .16s ease, box-shadow .16s ease, border-color .16s ease; }
.kpi:hover { transform: translateY(-3px); box-shadow: 0 10px 28px -14px rgba(0,0,0,.45); }

/* Section labels get a subtle accent tick. */
.sec { position: relative; }

/* Refined, theme-aware scrollbars. */
* { scrollbar-width: thin; scrollbar-color: var(--border, #2a2a3a) transparent; }
*::-webkit-scrollbar { width: 9px; height: 9px; }
*::-webkit-scrollbar-thumb { background: var(--border, #2a2a3a); border-radius: 6px; }
*::-webkit-scrollbar-thumb:hover { background: var(--accent, #5b5bd6); }
*::-webkit-scrollbar-track { background: transparent; }

/* Buttons: gentle hover lift + clear keyboard focus ring (accessibility). */
.stButton > button { transition: transform .14s ease, box-shadow .14s ease, border-color .14s ease; }
.stButton > button:hover { transform: translateY(-1px); }
.stButton > button:focus-visible,
.stTextInput input:focus-visible,
.stSelectbox div[data-baseweb="select"]:focus-within {
  outline: 2px solid var(--accent, #5b5bd6);
  outline-offset: 1px;
}

/* Plotly charts ease in rather than snapping. */
.stPlotlyChart { animation: datum-fade .35s ease both; }

/* Tighten the top padding Streamlit adds so the app feels more app-like. */
section.main .block-container { padding-top: 2.2rem; }
</style>
"""
