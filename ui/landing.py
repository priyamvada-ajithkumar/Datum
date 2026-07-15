"""The empty-state landing screen shown before a dataset is uploaded."""

from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components

from ui.components import theme_toggle

# Animated marketing template; bracketed tokens are replaced with theme colors.
LANDING_TPL = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap');
* { box-sizing: border-box; margin: 0; }
body { font-family: 'Inter', sans-serif; color: [TEXT2]; background: transparent; }
.wrap { max-width: 1180px; margin: 0 auto; padding: 1.5rem 1rem 3rem; }
.eyebrow { font-family: 'JetBrains Mono', monospace; font-size: .64rem; font-weight: 600; letter-spacing: .22em; text-transform: uppercase; color: [AC]; text-align: center; }
.headline { text-align: center; font-size: 1.9rem; font-weight: 700; color: [TEXT]; letter-spacing: -.02em; margin: .6rem auto .5rem; max-width: 720px; line-height: 1.2; }
.dek { text-align: center; font-size: .98rem; color: [MUT]; max-width: 620px; margin: 0 auto 2.4rem; line-height: 1.6; }

.pipe { display: flex; gap: .6rem; justify-content: center; flex-wrap: wrap; margin-bottom: 1.3rem; }
.step { display: flex; align-items: center; gap: .6rem; background: [SURF]; border: 1px solid [BORDER]; border-radius: 12px; padding: .7rem 1.1rem; cursor: pointer; transition: all .18s ease; }
.step:hover { border-color: [AC]; transform: translateY(-2px); }
.step.on { border-color: [AC]; background: [ACS]; box-shadow: 0 0 0 3px [ACS]; }
.step .num { font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: .8rem; width: 26px; height: 26px; border-radius: 8px; background: [ACS]; color: [AC]; display: flex; align-items: center; justify-content: center; }
.step .lbl { font-weight: 600; font-size: .9rem; color: [TEXT]; }
.detail { background: [SURF]; border: 1px solid [BORDER]; border-left: 3px solid [AC]; border-radius: 14px; padding: 1.3rem 1.5rem; max-width: 760px; margin: 0 auto 2.8rem; min-height: 92px; }
.detail h4 { font-size: 1.02rem; color: [TEXT]; margin-bottom: .35rem; }
.detail p { font-size: .9rem; color: [TEXT2]; line-height: 1.6; }
.detail code { font-family: 'JetBrains Mono', monospace; font-size: .82rem; background: [ACS]; color: [AC]; padding: .05rem .35rem; border-radius: 5px; }

.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; }
.feat { background: [SURF]; border: 1px solid [BORDER]; border-radius: 14px; padding: 1.2rem 1.3rem; transition: all .18s ease; }
.feat:hover { border-color: [AC]; transform: translateY(-3px); }
.feat .ic { width: 34px; height: 34px; border-radius: 9px; background: [ACS]; color: [AC]; display: flex; align-items: center; justify-content: center; font-family: 'JetBrains Mono', monospace; font-weight: 700; margin-bottom: .8rem; }
.feat h5 { font-size: .95rem; color: [TEXT]; margin-bottom: .35rem; font-weight: 600; }
.feat p { font-size: .84rem; color: [MUT]; line-height: 1.55; }
.cta { text-align: center; margin-top: 2.6rem; font-family: 'JetBrains Mono', monospace; font-size: .82rem; color: [FAINT]; }
.cta b { color: [AC]; }
@media (max-width: 760px) { .grid { grid-template-columns: 1fr; } .headline { font-size: 1.5rem; } }
</style>
<div class="wrap">
  <div class="eyebrow">data intelligence</div>
  <div class="headline">Your spreadsheet, explained the moment you drop it in</div>
  <div class="dek">Datum reads any CSV or Excel file, builds the dashboard for you, and reads the results back in plain English — no setup, no query language, no waiting.</div>

  <div class="pipe" id="pipe"></div>
  <div class="detail" id="detail"></div>

  <div class="grid" id="grid"></div>

  <div class="cta">↑ <b>Drop a file above</b> to see it on your own data</div>
</div>
<script>
const STEPS = [
  {n:"1", lbl:"Upload", h:"Drop in a file", p:"Point Datum at a <code>.csv</code> or <code>.xlsx</code>. It infers column types, parses dates, and detects categories automatically — nothing to configure."},
  {n:"2", lbl:"Profile", h:"It measures everything", p:"Row counts, missing cells, duplicates, distributions and a <code>quality score</code> are computed instantly, then surfaced as KPI tiles with trend sparklines."},
  {n:"3", lbl:"Detect", h:"It finds what's odd", p:"IQR outlier detection, correlation scanning and distribution checks flag the anomalies worth your attention — pinned right onto the charts."},
  {n:"4", lbl:"Explain", h:"It tells you why", p:"The signals become a ranked, plain-English insight rail. Ask follow-ups in the command bar and Datum answers from your actual numbers."},
];
const FEATS = [
  {ic:"K", h:"KPI bento", p:"Headline metrics auto-derived from your data, each with a delta versus the prior period and a sparkline."},
  {ic:"✦", h:"AI insight rail", p:"Three ranked, severity-coded signals generated on every load — correlations, outliers and quality flags."},
  {ic:"!", h:"Anomaly flags", p:"Spikes and odd rows are marked directly on charts and tables, so problems find you instead of the reverse."},
  {ic:"☺", h:"Sentiment", p:"Free-text columns are scored for positive / neutral / negative tone and cross-checked against ratings."},
  {ic:"~", h:"Trends", p:"Resample any time series by day to year with a rolling average to separate signal from noise."},
  {ic:"?", h:"Ask Datum", p:"A command bar that answers questions about the loaded data in natural language, citing real values."},
];
const pipe = document.getElementById('pipe'), detail = document.getElementById('detail'), grid = document.getElementById('grid');
function show(i){
  document.querySelectorAll('.step').forEach((s,j)=>s.classList.toggle('on', j===i));
  detail.innerHTML = '<h4>'+STEPS[i].h+'</h4><p>'+STEPS[i].p+'</p>';
}
STEPS.forEach((s,i)=>{
  const el=document.createElement('div'); el.className='step';
  el.innerHTML='<span class="num">'+s.n+'</span><span class="lbl">'+s.lbl+'</span>';
  el.onclick=()=>show(i); pipe.appendChild(el);
});
FEATS.forEach(f=>{
  const el=document.createElement('div'); el.className='feat';
  el.innerHTML='<div class="ic">'+f.ic+'</div><h5>'+f.h+'</h5><p>'+f.p+'</p>';
  grid.appendChild(el);
});
show(0);
let i=0; setInterval(()=>{ i=(i+1)%STEPS.length; show(i); }, 3800);
</script>
"""

_PALETTE_KEYS = {
    "BG": "bg",
    "SURF": "surface",
    "SURF2": "surface2",
    "BORDER": "border",
    "TEXT": "text_primary",
    "TEXT2": "text_secondary",
    "MUT": "text_muted",
    "FAINT": "text_faint",
    "AC": "accent",
    "AC2": "accent2",
    "AC3": "accent3",
    "ACS": "accent_soft",
    "OK": "ok",
    "WARN": "warn",
    "BAD": "bad",
}


def render(theme: dict) -> None:
    """Draw the hero, the upload control and the animated explainer."""
    # Compact theme toggle, top-right, always available on the landing screen.
    _, toggle = st.columns([14, 1])
    with toggle:
        theme_toggle("theme_landing")

    _, mid, _ = st.columns([1, 1.5, 1])
    with mid:
        st.markdown(
            '<div class="hero-head"><span class="brand-logo" style="font-size:2.8rem">datum</span>'
            '<div class="hero-tag">Turn any spreadsheet into a living dashboard</div>'
            '<div class="hero-sub">Drop a CSV or Excel file and Datum profiles it, flags anomalies, '
            "and explains what it finds — automatically.</div></div>",
            unsafe_allow_html=True,
        )
        up = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"], key="up_main")
    if up is not None:
        st.session_state["loaded_bytes"] = up.getvalue()
        st.session_state["loaded_name"] = up.name
        st.rerun()

    landing = LANDING_TPL
    for token, key in _PALETTE_KEYS.items():
        landing = landing.replace("[" + token + "]", theme[key])
    components.html(landing, height=880, scrolling=False)
