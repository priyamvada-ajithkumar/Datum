import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
import os
import io
from textblob import TextBlob
import warnings
warnings.filterwarnings("ignore")

from themes import THEMES, get_css

try:
    from streamlit_option_menu import option_menu
    HAS_OM = True
except Exception:
    HAS_OM = False

load_dotenv()
groq_key = os.getenv("GROQ_API_KEY")

st.set_page_config(page_title="Datum", page_icon="D", layout="wide", initial_sidebar_state="expanded")

for k, v in {"theme": "dark", "chat_history": [], "auto_summary": None,
             "last_file": None, "cmd_last": None}.items():
    st.session_state.setdefault(k, v)

T = THEMES[st.session_state.theme]
st.markdown(get_css(T), unsafe_allow_html=True)
C = T["chart_colors"]


# ── Core helpers ──────────────────────────────────────────────────────────────
@st.cache_resource
def get_llm():
    return ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=groq_key, max_tokens=2048)


def detect_outliers(series):
    Q1, Q3 = series.quantile(0.25), series.quantile(0.75)
    IQR = Q3 - Q1
    return series[(series < Q1 - 1.5 * IQR) | (series > Q3 + 1.5 * IQR)], Q1 - 1.5 * IQR, Q3 + 1.5 * IQR


def quality_score(df):
    return max(0, round(100 - df.isnull().mean().mean() * 50 - df.duplicated().mean() * 50, 1))


def data_summary(df):
    nc = df.select_dtypes(include="number").columns.tolist()
    return (f"Shape: {df.shape} | Cols: {df.columns.tolist()}\n"
            f"Missing: {df.isnull().sum().to_dict()} | Dupes: {df.duplicated().sum()}\n"
            f"First 5:\n{df.head().to_markdown()}\n"
            f"Stats:\n{df[nc].describe().to_markdown() if nc else 'none'}")


def get_sentiment(text):
    if not isinstance(text, str) or not text.strip():
        return 0.0, "Neutral"
    s = TextBlob(text).sentiment.polarity
    return round(s, 3), ("Positive" if s > 0.1 else ("Negative" if s < -0.1 else "Neutral"))


def to_excel(df):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="xlsxwriter") as w:
        df.to_excel(w, index=False, sheet_name="Data")
        nc = df.select_dtypes(include="number").columns.tolist()
        if nc:
            df[nc].describe().to_excel(w, sheet_name="Statistics")
    return buf.getvalue()


def styled_chart(fig, title=""):
    if title:
        fig.update_layout(title=dict(text=title, font=dict(size=12, color=T["text_secondary"], family="Inter")))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=T["plot_bg"],
        font=dict(family="Inter, sans-serif", color=T["text_muted"], size=11),
        margin=dict(l=12, r=12, t=36, b=12),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=T["text_muted"], size=10)),
    )
    fig.update_xaxes(gridcolor=T["grid_color"], linecolor=T["border"], tickfont=dict(size=10, color=T["tick_color"]), showgrid=True, zeroline=False)
    fig.update_yaxes(gridcolor=T["grid_color"], linecolor=T["border"], tickfont=dict(size=10, color=T["tick_color"]), showgrid=True, zeroline=False)
    return fig


# ── Dashboard helpers ─────────────────────────────────────────────────────────
def human_fmt(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return str(x)
    a = abs(x)
    if a >= 1e9:
        return f"{x/1e9:.2f}B"
    if a >= 1e6:
        return f"{x/1e6:.2f}M"
    if a >= 1e3:
        return f"{x/1e3:.1f}K"
    if a == int(a):
        return f"{int(x):,}"
    return f"{x:,.2f}"


def sparkline_svg(values, color, w=62, h=24):
    vals = [v for v in values if pd.notna(v)]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    rng = (hi - lo) or 1
    step = w / (len(vals) - 1)
    pts = " ".join(f"{i*step:.1f},{h-2-((v-lo)/rng)*(h-4):.1f}" for i, v in enumerate(vals))
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<polyline fill="none" stroke="{color}" stroke-width="1.6" points="{pts}"/></svg>')


def is_id_like(df, col):
    return "id" in col.lower() or df[col].nunique() == len(df)


def pick_headlines(df, nc, k=2):
    cand = [c for c in nc if not is_id_like(df, c)]
    def cv(c):
        m = df[c].mean()
        return abs(df[c].std() / m) if m else 0
    cand.sort(key=cv, reverse=True)
    return cand[:k]


def compute_delta(series):
    s = series.dropna()
    if len(s) < 4:
        return 0.0
    half = len(s) // 2
    a, b = s.iloc[:half].mean(), s.iloc[half:].mean()
    return (b - a) / abs(a) * 100 if a else 0.0


def kpi_card(label, value, delta=None, color=None, flag=None, spark=None):
    color = color or T["accent"]
    flag_html = f'<div class="flag">{flag}</div>' if flag else ""
    if delta is None:
        drow = ""
    else:
        cls = "up" if delta >= 0.05 else ("down" if delta <= -0.05 else "flat")
        arrow = "▲" if delta >= 0.05 else ("▼" if delta <= -0.05 else "■")
        drow = f'<span class="delta {cls}">{arrow} {abs(delta):.1f}%</span>'
    spark_html = sparkline_svg(spark, color) if spark is not None else ""
    return (f'<div class="kpi">{flag_html}<div class="k">{label}</div>'
            f'<div class="v">{value}</div>'
            f'<div class="krow">{drow}{spark_html}</div></div>')


def derive_kpis(df, nc, dc):
    cards = []
    order = df.sort_values(dc[0]) if dc else df
    for col in pick_headlines(df, nc, 2):
        series = order[col]
        delta = compute_delta(series)
        outs, _, _ = detect_outliers(df[col].dropna())
        flag = "outlier" if len(outs) else None
        spark = series.dropna().tolist()
        if len(spark) > 24:
            spark = pd.Series(spark).rolling(max(2, len(spark) // 18)).mean().dropna().tolist()
        cv = series.std() / abs(series.mean()) if series.mean() else 1
        agg = series.sum() if cv < 0.6 else series.mean()
        cards.append(kpi_card(col.replace("_", " ").title(), human_fmt(agg), delta=delta, flag=flag, spark=spark))
    cards.append(kpi_card("Rows", f"{len(df):,}"))
    qsc = quality_score(df)
    qcol = T["ok"] if qsc >= 80 else (T["warn"] if qsc >= 50 else T["bad"])
    cards.append(kpi_card("Data quality", f"{qsc:.0f}%", color=qcol))
    miss = int(df.isnull().sum().sum())
    cards.append(kpi_card("Missing cells", human_fmt(miss), color=T["warn"] if miss else T["accent"]))
    return cards


def derive_signals(df, nc, cc, dc):
    sig = []
    if len(nc) >= 2:
        corr = df[nc].corr()
        ab = corr.abs().values.copy()
        np.fill_diagonal(ab, 0)
        if ab.size and ab.max() > 0:
            i, j = np.unravel_index(np.argmax(ab), ab.shape)
            r = corr.iloc[i, j]
            sig.append(("hi" if abs(r) >= 0.8 else "md",
                        f"<b>{nc[i].replace('_',' ').title()} drives {nc[j].replace('_',' ').title()}</b> — "
                        f"correlation <code>r={r:.2f}</code>. Strongest numeric relationship in the set.",
                        "correlation · auto"))
    worst, worst_pct = None, 0
    for c in nc:
        cl = df[c].dropna()
        if len(cl) < 5:
            continue
        outs, _, _ = detect_outliers(cl)
        pct = len(outs) / len(cl) * 100
        if pct > worst_pct:
            worst, worst_pct = c, pct
    if worst and worst_pct > 1:
        sig.append(("hi" if worst_pct > 8 else "md",
                    f"<b>{worst.replace('_',' ').title()} has outliers</b> — "
                    f"<code>{worst_pct:.1f}%</code> of values fall outside the expected range.",
                    "anomaly · IQR"))
    miss = df.isnull().mean()
    dup = df.duplicated().sum()
    if miss.max() > 0:
        c = miss.idxmax()
        sig.append(("md", f"<b>{c.replace('_',' ').title()} is incomplete</b> — "
                    f"<code>{miss.max()*100:.1f}%</code> missing. Worth imputing or filtering.", "quality · auto"))
    elif dup:
        sig.append(("md", f"<b>{dup} duplicate rows</b> detected — review before aggregating.", "quality · auto"))
    elif cc:
        top = df[cc[0]].value_counts(normalize=True)
        if len(top):
            sig.append(("lo", f"<b>{top.index[0]} dominates {cc[0].replace('_',' ').title()}</b> — "
                        f"<code>{top.iloc[0]*100:.0f}%</code> of rows.", "distribution · auto"))
    while len(sig) < 3:
        sig.append(("lo", "<b>Dataset looks clean</b> — no further anomalies at this threshold.", "status · auto"))
    return sig[:3]


def status_class(val):
    v = str(val).lower()
    if any(t in v for t in ["complete", "paid", "active", "done", "success", "deliver", "shipped", "approved"]):
        return "ok"
    if any(t in v for t in ["refund", "cancel", "fail", "reject", "error", "lost", "churn"]):
        return "bad"
    if any(t in v for t in ["pend", "process", "hold", "wait", "review", "open"]):
        return "warn"
    return "mut"


def find_status_col(df, cc):
    for c in cc:
        if "status" in c.lower():
            return c
    for c in cc:
        u = df[c].dropna().astype(str).str.lower().unique()
        if 0 < len(u) <= 8 and any(status_class(x) != "mut" for x in u):
            return c
    return None


def find_rating_col(df, nc):
    for c in nc:
        if any(t in c.lower() for t in ["rating", "score", "stars"]):
            return c
    for c in nc:
        s = df[c].dropna()
        if len(s) and s.min() >= 0 and s.max() <= 10 and (s == s.round()).all():
            return c
    return None


def find_text_col(df, cc):
    best, blen = None, 0
    for c in cc:
        try:
            ln = df[c].dropna().astype(str).str.len().mean()
        except Exception:
            ln = 0
        if ln and ln > blen and ln > 18:
            best, blen = c, ln
    return best


def recent_table(df, nc, cc, dc):
    rows = df.head(6)
    id_col = next((c for c in df.columns if "id" in c.lower()), df.columns[0])
    date_col = dc[0] if dc else None
    status_col = find_status_col(df, cc)
    rating_col = find_rating_col(df, nc)
    heads_num = pick_headlines(df, nc, 1)
    val_col = heads_num[0] if heads_num else (nc[0] if nc else None)
    text_col = find_text_col(df, [c for c in cc if c != status_col])

    heads = ["#", id_col]
    if date_col:
        heads.append(str(date_col))
    if status_col:
        heads.append(status_col)
    if rating_col:
        heads.append(rating_col)
    if val_col:
        heads.append(val_col)
    if text_col:
        heads.append("detail")
    th = "".join(f"<th>{h}</th>" for h in heads)

    body = ""
    for n, (_, r) in enumerate(rows.iterrows(), 1):
        cells = [f"<td class='mono' style='color:var(--faint);font-size:.7rem'>{n}</td>",
                 f"<td><span class='cid'>{str(r[id_col])[:14]}</span></td>"]
        if date_col:
            cells.append(f"<td class='mono' style='font-size:.72rem'>{str(r[date_col])[:10]}</td>")
        if status_col:
            cells.append(f"<td><span class='pill {status_class(r[status_col])}'>{r[status_col]}</span></td>")
        if rating_col:
            try:
                rv, mx = float(r[rating_col]), float(df[rating_col].max()) or 1
                cl, bg = ((T["ok"], T["ok_soft"]) if rv >= 0.7 * mx
                          else (T["warn"], T["warn_soft"]) if rv >= 0.4 * mx
                          else (T["bad"], T["bad_soft"]))
                cells.append(f"<td><span class='rate' style='color:{cl};background:{bg}'>{human_fmt(rv)}</span></td>")
            except Exception:
                cells.append(f"<td>{r[rating_col]}</td>")
        if val_col:
            cells.append(f"<td class='rev'>{human_fmt(r[val_col])}</td>")
        if text_col:
            anom = ""
            if rating_col:
                try:
                    sc, _ = get_sentiment(str(r[text_col]))
                    mx = float(df[rating_col].max()) or 1
                    rv = float(r[rating_col])
                    if (sc < -0.1 and rv >= 0.7 * mx) or (sc > 0.1 and rv <= 0.4 * mx):
                        anom = "<span class='anom' title='sentiment mismatch'></span>"
                except Exception:
                    pass
            cells.append(f"<td>{str(r[text_col])[:46]}{anom}</td>")
        body += "<tr>" + "".join(cells) + "</tr>"
    return f"<table class='recent'><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>"


llm = get_llm()


# ── Interactive landing template (color placeholders filled at render time) ────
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


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-logo">datum</span>'
                '<span class="brand-eyebrow">intelligence</span></div>', unsafe_allow_html=True)
    side_file = st.file_uploader("Dataset", type=["csv", "xlsx"], label_visibility="collapsed", key="up_side")

    sections = ["Overview", "Explore", "Quality", "Trends", "Sentiment", "Ask Datum", "Insights", "Export"]
    icons = ["grid-3x3-gap", "compass", "shield-check", "graph-up", "chat-square-text", "stars", "lightbulb", "download"]
    if HAS_OM:
        nav = option_menu(
            None, sections, icons=icons, default_index=0,
            styles={
                "container": {"padding": "4px 0", "background-color": "transparent"},
                "icon": {"color": T["text_muted"], "font-size": "15px"},
                "nav-link": {"font-size": "14px", "color": T["text_muted"], "padding": "8px 12px",
                             "border-radius": "9px", "margin": "2px 0", "--hover-color": T["surface2"]},
                "nav-link-selected": {"background-color": T["accent_soft"], "color": T["accent"], "font-weight": "600"},
            },
        )
    else:
        nav = st.radio("Section", sections, label_visibility="collapsed")

    nxt = "Light" if st.session_state.theme == "dark" else "Dark"
    if st.button(f"{nxt} mode", use_container_width=True):
        st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
        st.rerun()


# ── Resolve active dataset (sidebar switcher OR persisted upload) ──────────────
if side_file is not None:
    st.session_state["loaded_bytes"] = side_file.getvalue()
    st.session_state["loaded_name"] = side_file.name

file_name = st.session_state.get("loaded_name")

# ── Landing / empty state ─────────────────────────────────────────────────────
if file_name is None:
    _, mid, _ = st.columns([1, 1.5, 1])
    with mid:
        st.markdown('<div class="hero-head"><span class="brand-logo" style="font-size:2.8rem">datum</span>'
                    '<div class="hero-tag">Turn any spreadsheet into a living dashboard</div>'
                    '<div class="hero-sub">Drop a CSV or Excel file and Datum profiles it, flags anomalies, '
                    'and explains what it finds — automatically.</div></div>', unsafe_allow_html=True)
        up = st.file_uploader("Upload a CSV or Excel file", type=["csv", "xlsx"], key="up_main")
    if up is not None:
        st.session_state["loaded_bytes"] = up.getvalue()
        st.session_state["loaded_name"] = up.name
        st.rerun()

    _pal = {"BG": T["bg"], "SURF": T["surface"], "SURF2": T["surface2"], "BORDER": T["border"],
            "TEXT": T["text_primary"], "TEXT2": T["text_secondary"], "MUT": T["text_muted"], "FAINT": T["text_faint"],
            "AC": T["accent"], "AC2": T["accent2"], "AC3": T["accent3"], "ACS": T["accent_soft"],
            "OK": T["ok"], "WARN": T["warn"], "BAD": T["bad"]}
    landing = LANDING_TPL
    for _k, _v in _pal.items():
        landing = landing.replace("[" + _k + "]", _v)
    components.html(landing, height=900, scrolling=True)
    st.stop()

# ── Load + parse ──────────────────────────────────────────────────────────────
raw_df = pd.read_excel(io.BytesIO(st.session_state["loaded_bytes"])) if file_name.endswith(".xlsx") \
    else pd.read_csv(io.BytesIO(st.session_state["loaded_bytes"]))
for col in raw_df.select_dtypes(include="object").columns:
    try:
        p = pd.to_datetime(raw_df[col], errors="raise")
        if p.notna().sum() > len(raw_df) * 0.8:
            raw_df[col] = p
    except Exception:
        pass

cc_all = raw_df.select_dtypes(include="object").columns.tolist()
dc_all = raw_df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()

if st.session_state.last_file != file_name:
    st.session_state.last_file = file_name
    st.session_state.auto_summary = None


# ── Top bar ───────────────────────────────────────────────────────────────────
tcol, ccol = st.columns([1, 1])
with tcol:
    st.markdown(f'<div class="page-h">{nav}</div>'
                f'<div class="page-sub">{file_name} · {len(raw_df):,} rows · {len(raw_df.columns)} columns</div>',
                unsafe_allow_html=True)
with ccol:
    cmd = st.text_input("cmd", placeholder="Ask Datum anything about this data…  ⌘K",
                        label_visibility="collapsed", key="cmd")


# ── Filters ───────────────────────────────────────────────────────────────────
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
cc = df.select_dtypes(include="object").columns.tolist()
dc = df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()
qs = quality_score(df)


# ── Command bar handler ───────────────────────────────────────────────────────
if cmd and st.session_state.cmd_last != cmd:
    st.session_state.cmd_last = cmd
    with st.spinner("Datum is thinking…"):
        r = llm.invoke([HumanMessage(content=f"Senior data analyst. Bullet points. Reference actual values.\n{data_summary(df)}\nQ: {cmd}")])
        st.session_state.chat_history.append({"question": cmd, "answer": r.content})
    st.markdown(f'<div class="ai-card" style="margin-top:.6rem">{r.content}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
def page_overview():
    st.markdown('<div class="sec">Key metrics</div>', unsafe_allow_html=True)
    if nc:
        st.markdown(f'<div class="kpis">{"".join(derive_kpis(df, nc, dc))}</div>', unsafe_allow_html=True)
    else:
        st.info("No numeric columns to summarise.")

    st.markdown('<div class="sec">Performance <span class="ai-tag">AI annotated</span></div>', unsafe_allow_html=True)
    left, right = st.columns([2, 1])
    with left:
        with st.container(border=True):
            head = pick_headlines(df, nc, 1)
            if head and dc:
                col = head[0]
                st.markdown(f'<span class="card-t">{col.replace("_"," ").title()} over time</span>', unsafe_allow_html=True)
                ts = df.set_index(dc[0])[col].resample("ME").mean().reset_index()
                ts["roll"] = ts[col].rolling(3, min_periods=1).mean()
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=ts[dc[0]], y=ts[col], name="actual",
                                         line=dict(color=C[0], width=2.4), fill="tozeroy",
                                         fillcolor="rgba(129,140,248,0.12)"))
                fig.add_trace(go.Scatter(x=ts[dc[0]], y=ts["roll"], name="3-mo avg",
                                         line=dict(color=C[2], width=1.8, dash="dash")))
                if ts[col].notna().sum() > 2:
                    z = (ts[col] - ts[col].mean()) / (ts[col].std() or 1)
                    if z.abs().max() > 1.6:
                        p = int(z.abs().idxmax())
                        fig.add_trace(go.Scatter(x=[ts[dc[0]][p]], y=[ts[col][p]], mode="markers", name="anomaly",
                                                 marker=dict(color=T["warn"], size=11, line=dict(color=T["surface"], width=2))))
                        fig.add_annotation(x=ts[dc[0]][p], y=ts[col][p], text="spike",
                                           font=dict(color=T["warn"], size=10), showarrow=True, arrowcolor=T["warn"])
                st.plotly_chart(styled_chart(fig), use_container_width=True)
            elif head:
                col = head[0]
                st.markdown(f'<span class="card-t">{col.replace("_"," ").title()} by row</span>', unsafe_allow_html=True)
                fig = px.line(df.reset_index(), x="index", y=col, color_discrete_sequence=[C[0]], template=T["plotly_theme"])
                fig.update_traces(line_width=2)
                st.plotly_chart(styled_chart(fig), use_container_width=True)
            else:
                st.info("No numeric column for the trend chart.")
    with right:
        sig = derive_signals(df, nc, cc, dc)
        ins = "".join(f'<div class="ins"><span class="sev {s}"></span>'
                      f'<div class="body">{body}<span class="meta-t">{meta}</span></div></div>'
                      for s, body, meta in sig)
        st.markdown(f'<div class="ai-card"><div class="ai-h"><span class="ic">✦</span>'
                    f'<span class="t">What Datum found<small>{len(sig)} signals · auto-generated</small></span></div>{ins}</div>',
                    unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            if cc and nc:
                vcol = pick_headlines(df, nc, 1)[0]
                st.markdown(f'<span class="card-t">{vcol.replace("_"," ").title()} by {cc[0]}</span>', unsafe_allow_html=True)
                g = df.groupby(cc[0])[vcol].sum().sort_values(ascending=False).head(6).reset_index()
                fig = px.bar(g, x=cc[0], y=vcol, template=T["plotly_theme"], color_discrete_sequence=C)
                st.plotly_chart(styled_chart(fig), use_container_width=True)
            else:
                st.caption("Need a category + numeric column.")
    with c2:
        with st.container(border=True):
            tcol2 = find_text_col(df, cc)
            if tcol2:
                st.markdown('<span class="card-t">Review sentiment</span>', unsafe_allow_html=True)
                labs = df[tcol2].dropna().head(300).apply(lambda x: get_sentiment(x)[1]).value_counts()
                vals = [labs.get("Positive", 0), labs.get("Neutral", 0), labs.get("Negative", 0)]
                fig = px.pie(values=vals, names=["Positive", "Neutral", "Negative"], hole=0.55,
                             color_discrete_sequence=[T["ok"], T["warn"], T["bad"]], template=T["plotly_theme"])
                fig.update_traces(textfont=dict(color=T["text_primary"], size=10), marker=dict(line=dict(color=T["surface"], width=2)))
                st.plotly_chart(styled_chart(fig), use_container_width=True)
            elif cc:
                st.markdown(f'<span class="card-t">{cc[0].title()} composition</span>', unsafe_allow_html=True)
                vc = df[cc[0]].value_counts().head(6)
                fig = px.pie(values=vc.values, names=vc.index, hole=0.55, color_discrete_sequence=C, template=T["plotly_theme"])
                fig.update_traces(marker=dict(line=dict(color=T["surface"], width=2)))
                st.plotly_chart(styled_chart(fig), use_container_width=True)
            else:
                st.caption("No category or text column.")
    with c3:
        with st.container(border=True):
            corr_cols = [c for c in nc if not is_id_like(df, c)][:6]
            if len(corr_cols) >= 2:
                st.markdown('<span class="card-t">Correlation</span>', unsafe_allow_html=True)
                cm = df[corr_cols].corr().round(2)
                fig = px.imshow(cm, text_auto=".2f", aspect="auto", zmin=-1, zmax=1,
                                color_continuous_scale=[[0.0, T["bad"]], [0.5, T["surface3"]], [1.0, T["accent"]]],
                                template=T["plotly_theme"])
                fig.update_traces(textfont=dict(size=9, color=T["text_secondary"]))
                fig.update_layout(height=300,
                                  coloraxis_colorbar=dict(thickness=8, len=0.85, tickfont=dict(size=9), title=""))
                fig.update_xaxes(showgrid=False, side="bottom")
                fig.update_yaxes(showgrid=False)
                st.plotly_chart(styled_chart(fig), use_container_width=True)
            else:
                st.caption("Need 2+ numeric columns.")

    st.markdown('<div class="sec">Recent records</div>', unsafe_allow_html=True)
    st.markdown(recent_table(df, nc, cc, dc), unsafe_allow_html=True)


def page_explore():
    st.markdown('<div class="sec">Preview</div>', unsafe_allow_html=True)
    n_rows = st.slider("Rows", 5, min(200, len(df)), 20, label_visibility="collapsed")
    st.dataframe(df.head(n_rows), use_container_width=True)
    if nc:
        v1, v2 = st.columns(2)
        with v1:
            with st.container(border=True):
                st.markdown('<span class="card-t">Distribution</span>', unsafe_allow_html=True)
                sel = st.selectbox("Column", nc, key="dist", label_visibility="collapsed")
                fig = px.histogram(df, x=sel, nbins=30, template=T["plotly_theme"], color_discrete_sequence=C, opacity=0.85)
                st.plotly_chart(styled_chart(fig), use_container_width=True)
        with v2:
            if len(nc) >= 2:
                with st.container(border=True):
                    st.markdown('<span class="card-t">Scatter</span>', unsafe_allow_html=True)
                    xc = st.selectbox("X", nc, key="sx", label_visibility="collapsed")
                    yc = st.selectbox("Y", nc, index=min(1, len(nc) - 1), key="sy", label_visibility="collapsed")
                    fig = px.scatter(df, x=xc, y=yc, template=T["plotly_theme"], color_discrete_sequence=C, opacity=0.75)
                    st.plotly_chart(styled_chart(fig), use_container_width=True)
        st.markdown('<div class="sec">Statistics</div>', unsafe_allow_html=True)
        st.dataframe(df[nc].describe().round(3), use_container_width=True)


def page_quality():
    st.markdown(f'<div style="margin:.5rem 0 1rem"><span class="qpill"><span class="dot"></span>{qs}% quality</span></div>', unsafe_allow_html=True)
    missing = df.isnull().sum()
    mdf = pd.DataFrame({"Count": missing, "%": (missing / len(df) * 100).round(2)}).sort_values("%", ascending=False)
    mdf = mdf[mdf["Count"] > 0]
    if len(mdf):
        st.markdown(f'<div class="issue-row warn"><span class="issue-icon">!</span><div class="issue-text"><b>{len(mdf)} columns</b> have missing values</div></div>', unsafe_allow_html=True)
        st.dataframe(mdf, use_container_width=True)
    else:
        st.markdown('<div class="issue-row ok"><span class="issue-icon">ok</span><div class="issue-text"><b>No missing values</b> found</div></div>', unsafe_allow_html=True)
    dup = df.duplicated().sum()
    cls = "ok" if dup == 0 else "danger"
    msg = "<b>No duplicate rows</b>" if dup == 0 else f"<b>{dup} duplicate rows</b> ({dup/len(df)*100:.1f}%)"
    st.markdown(f'<div class="issue-row {cls}"><span class="issue-icon">{"ok" if dup==0 else "!"}</span><div class="issue-text">{msg}</div></div>', unsafe_allow_html=True)
    if nc:
        st.markdown('<div class="sec">Outlier detection</div>', unsafe_allow_html=True)
        od = []
        for c in nc:
            cl = df[c].dropna()
            outs, lo, hi = detect_outliers(cl)
            od.append({"Column": c, "Outliers": len(outs), "%": round(len(outs) / len(cl) * 100, 2) if len(cl) else 0,
                       "Lower": round(lo, 3), "Upper": round(hi, 3)})
        st.dataframe(pd.DataFrame(od).sort_values("Outliers", ascending=False), use_container_width=True)
    st.markdown('<div class="sec">Schema</div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame({"Column": df.columns, "Type": df.dtypes.astype(str).values,
                               "Unique": [df[c].nunique() for c in df.columns]}), use_container_width=True)


def page_trends():
    if dc:
        tc = st.selectbox("Time column", dc, label_visibility="collapsed")
        vc = st.selectbox("Value", nc, label_visibility="collapsed")
        period = st.selectbox("Period", ["Day", "Week", "Month", "Quarter", "Year"], index=2, label_visibility="collapsed")
        freq = {"Day": "D", "Week": "W", "Month": "ME", "Quarter": "QE", "Year": "YE"}[period]
        tdf = df.set_index(tc)[vc].resample(freq).mean().reset_index()
        w = st.slider("Rolling window", 2, 30, 7, label_visibility="collapsed")
        tdf["roll"] = tdf[vc].rolling(w).mean()
        with st.container(border=True):
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=tdf[tc], y=tdf[vc], name="actual", line=dict(color=C[1], width=1.5), opacity=0.7))
            fig.add_trace(go.Scatter(x=tdf[tc], y=tdf["roll"], name=f"{w}p avg", line=dict(color=C[2], width=2.5, dash="dash")))
            st.plotly_chart(styled_chart(fig), use_container_width=True)
    elif nc:
        vc = st.selectbox("Value", nc, label_visibility="collapsed")
        fig = px.line(df.reset_index(), x="index", y=vc, template=T["plotly_theme"], color_discrete_sequence=[C[0]])
        st.plotly_chart(styled_chart(fig), use_container_width=True)
    else:
        st.info("No numeric columns for trend analysis.")


def page_sentiment():
    tcols = [c for c in df.columns if df[c].dtype == object and df[c].dropna().astype(str).str.len().mean() > 20] or cc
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
            cards = [kpi_card("Positive", pos, color=T["ok"]), kpi_card("Negative", neg, color=T["bad"]),
                     kpi_card("Neutral", neu, color=T["warn"]), kpi_card("Avg score", avg, color=ac)]
            st.markdown(f'<div class="kpis" style="grid-template-columns:repeat(4,1fr)">{"".join(cards)}</div>', unsafe_allow_html=True)
            s1, s2 = st.columns(2)
            with s1:
                with st.container(border=True):
                    fig = px.pie(values=[pos, neg, neu], names=["Positive", "Negative", "Neutral"], hole=0.5,
                                 color_discrete_map={"Positive": T["ok"], "Negative": T["bad"], "Neutral": T["warn"]},
                                 template=T["plotly_theme"])
                    st.plotly_chart(styled_chart(fig), use_container_width=True)
            with s2:
                with st.container(border=True):
                    fig = px.histogram(sdf, x="Score", nbins=30, template=T["plotly_theme"], color_discrete_sequence=[C[0]], opacity=0.85)
                    fig.add_vline(x=0, line_dash="dash", line_color=T["warn"])
                    st.plotly_chart(styled_chart(fig), use_container_width=True)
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
                st.dataframe(sdf.iloc[(sdf["Score"]).abs().argsort()[:3]][[scol, "Score"]], use_container_width=True)


def page_ask():
    qp = st.columns(4)
    for i, (p, label) in enumerate([("What are the key trends?", "Trends"), ("Any anomalies?", "Anomalies"),
                                    ("Most correlated columns?", "Correlation"), ("Summarise quality", "Quality")]):
        with qp[i]:
            if st.button(label, key=f"qp{i}", use_container_width=True):
                st.session_state["pre"] = p
    q = st.text_input("ask", value=st.session_state.pop("pre", ""),
                      placeholder='e.g. "Which region underperforms?"', label_visibility="collapsed", key="askq")
    if st.button("Run analysis", key="ask_btn") and q:
        with st.spinner("Processing…"):
            r = llm.invoke([HumanMessage(content=f"Senior data analyst. Bullet points. Reference actual values.\n{data_summary(df)}\nQ: {q}")])
            st.session_state.chat_history.append({"question": q, "answer": r.content})
            st.markdown(f'<div class="ai-card">{r.content}</div>', unsafe_allow_html=True)
    if st.session_state.chat_history:
        st.markdown('<div class="sec">History</div>', unsafe_allow_html=True)
        for chat in st.session_state.chat_history[::-1]:
            with st.expander(chat["question"][:80]):
                st.markdown(f'<div class="ai-card">{chat["answer"]}</div>', unsafe_allow_html=True)


def page_insights():
    if st.session_state.auto_summary is None:
        with st.spinner("Analysing dataset…"):
            r = llm.invoke([HumanMessage(content=f"Senior data analyst. 5-7 bullet points max. What is this data, key patterns, quality issues, actionable insights. Use actual column names and values.\n{data_summary(df)}")])
            st.session_state.auto_summary = r.content
    st.markdown('<div class="sec">Signals <span class="ai-tag">auto</span></div>', unsafe_allow_html=True)
    sig = derive_signals(df, nc, cc, dc)
    ins = "".join(f'<div class="ins"><span class="sev {s}"></span><div class="body">{body}<span class="meta-t">{meta}</span></div></div>'
                  for s, body, meta in sig)
    st.markdown(f'<div class="ai-card"><div class="ai-h"><span class="ic">✦</span><span class="t">What Datum found<small>{len(sig)} signals</small></span></div>{ins}</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec">Narrative summary</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="summary-card">{st.session_state.auto_summary}</div>', unsafe_allow_html=True)


def page_export():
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
                rep += f"SUMMARY\n{'-'*30}\n{st.session_state.auto_summary}\n\n"
            for ch in st.session_state.chat_history:
                rep += f"Q: {ch['question']}\nA: {ch['answer']}\n\n"
            st.download_button("Export Report", rep, "datum_report.txt", "text/plain")
        else:
            st.caption("Run an analysis first.")

    st.markdown('<div class="sec">Power BI guide</div>', unsafe_allow_html=True)
    for step, text in [("1", "Download the Excel file above"),
                       ("2", "Power BI Desktop → Get Data → Excel → Load"),
                       ("3", "Transform Data to clean and type-cast columns"),
                       ("4", "Drag fields onto the canvas from Visualisations")]:
        st.markdown(f'<div class="pbi-step"><span class="pbi-num">{step}</span>{text}</div>', unsafe_allow_html=True)
    if nc:
        ce = nc[0]
        st.markdown('<div class="sec">DAX measures</div>', unsafe_allow_html=True)
        for name, dax in [(f"Total {ce}", f"Total {ce} = SUM(Table[{ce}])"),
                          (f"Avg {ce}", f"Avg {ce} = AVERAGE(Table[{ce}])"),
                          ("Row count", "Row Count = COUNTROWS(Table)")]:
            st.markdown(f"**{name}**")
            st.code(dax, language="text")


PAGES = {
    "Overview": page_overview, "Explore": page_explore, "Quality": page_quality,
    "Trends": page_trends, "Sentiment": page_sentiment, "Ask Datum": page_ask,
    "Insights": page_insights, "Export": page_export,
}
PAGES.get(nav, page_overview)()