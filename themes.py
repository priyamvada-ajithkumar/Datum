"""
Datum — theme tokens + stylesheet (dashboard edition).

Dark / light palettes plus get_css(T) returning a <style> block. Includes the
original component classes (so the ported analysis sections keep working) and
the new dashboard system: KPI bento, chart cards, the AI insight rail, status
pills, and the command bar.
"""

THEMES = {
    "dark": {
        "bg": "#0b0d14",
        "surface": "#111320",
        "surface2": "#171a28",
        "surface3": "#1e2231",
        "border": "#262a3b",
        "border_strong": "#343b53",
        "text_primary": "#f2f4fa",
        "text_secondary": "#c6cbdc",
        "text_muted": "#8a92ab",
        "text_faint": "#5a6178",
        "accent": "#818cf8",
        "accent2": "#6366f1",
        "accent3": "#a5b4fc",
        "accent_soft": "rgba(129,140,248,0.14)",
        "plot_bg": "#111320",
        "grid_color": "#1d2233",
        "tick_color": "#6b7390",
        "code_bg": "rgba(129,140,248,0.13)",
        "code_text": "#c7d2fe",
        "code_border": "rgba(129,140,248,0.25)",
        "shadow": "0 1px 2px rgba(0,0,0,0.45)",
        "shadow_lg": "0 24px 60px -22px rgba(0,0,0,0.65)",
        "ok": "#34d399",
        "warn": "#fbbf24",
        "bad": "#f87171",
        "ok_soft": "rgba(52,211,153,0.15)",
        "warn_soft": "rgba(251,191,36,0.15)",
        "bad_soft": "rgba(248,113,113,0.15)",
        "chart_colors": [
            "#818cf8",
            "#6366f1",
            "#a5b4fc",
            "#22d3ee",
            "#34d399",
            "#fbbf24",
            "#f472b6",
            "#f87171",
        ],
        "plotly_theme": "plotly_dark",
    },
    "light": {
        "bg": "#eceef3",
        "surface": "#ffffff",
        "surface2": "#f4f6fa",
        "surface3": "#eaedf3",
        "border": "#e0e3ec",
        "border_strong": "#cdd2df",
        "text_primary": "#0f1729",
        "text_secondary": "#313a52",
        "text_muted": "#5d6680",
        "text_faint": "#99a1b5",
        "accent": "#5b5bd6",
        "accent2": "#6366f1",
        "accent3": "#4f46e5",
        "accent_soft": "rgba(91,91,214,0.10)",
        "plot_bg": "#ffffff",
        "grid_color": "#edeff5",
        "tick_color": "#8a93a8",
        "code_bg": "#eef0fe",
        "code_text": "#4f46e5",
        "code_border": "#e0e3fb",
        "shadow": "0 1px 2px rgba(16,23,41,0.06), 0 1px 1px rgba(16,23,41,0.04)",
        "shadow_lg": "0 24px 50px -24px rgba(16,23,41,0.18)",
        "ok": "#059669",
        "warn": "#d97706",
        "bad": "#dc2626",
        "ok_soft": "rgba(5,150,105,0.10)",
        "warn_soft": "rgba(217,119,6,0.10)",
        "bad_soft": "rgba(220,38,38,0.10)",
        "chart_colors": [
            "#6366f1",
            "#4f46e5",
            "#818cf8",
            "#0891b2",
            "#059669",
            "#d97706",
            "#db2777",
            "#dc2626",
        ],
        "plotly_theme": "plotly_white",
    },
}


def get_css(T):
    tokens = {
        "--bg": T["bg"],
        "--surface": T["surface"],
        "--surface2": T["surface2"],
        "--surface3": T["surface3"],
        "--border": T["border"],
        "--border-strong": T["border_strong"],
        "--text": T["text_primary"],
        "--text2": T["text_secondary"],
        "--muted": T["text_muted"],
        "--faint": T["text_faint"],
        "--accent": T["accent"],
        "--accent2": T["accent2"],
        "--accent3": T["accent3"],
        "--accent-soft": T["accent_soft"],
        "--plot": T["plot_bg"],
        "--code-bg": T["code_bg"],
        "--code-text": T["code_text"],
        "--code-border": T["code_border"],
        "--shadow": T["shadow"],
        "--shadow-lg": T["shadow_lg"],
        "--ok": T["ok"],
        "--warn": T["warn"],
        "--bad": T["bad"],
        "--ok-soft": T["ok_soft"],
        "--warn-soft": T["warn_soft"],
        "--bad-soft": T["bad_soft"],
    }
    root = ":root{" + ";".join(f"{k}:{v}" for k, v in tokens.items()) + "}"

    css = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

.stApp { background: var(--bg); }
.block-container, .stMainBlockContainer { max-width: 1320px !important; padding-top: 2.4rem !important; padding-bottom: 4rem !important; }
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer { display: none !important; }
[data-testid="stSidebar"] { display: flex !important; }
[data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"], [data-testid="stExpandSidebarButton"] { display: flex !important; visibility: visible !important; opacity: 1 !important; }
html, body, .stApp, p, span, div, label, input, button, textarea, li, td, th { font-family: 'Inter', system-ui, sans-serif; }
.stApp { color: var(--text2); }
.mono { font-family: 'JetBrains Mono', monospace; }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 6px; border: 2px solid var(--bg); }

[data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--border); }
.brand { display: flex; align-items: baseline; gap: .5rem; padding: .1rem .2rem .2rem; }
.brand-logo { font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: 1.5rem; letter-spacing: -.04em; background: linear-gradient(135deg, var(--accent3), var(--accent)); -webkit-background-clip: text; background-clip: text; color: transparent; }
.brand-eyebrow { font-family: 'JetBrains Mono', monospace; font-size: .54rem; font-weight: 600; letter-spacing: .24em; text-transform: uppercase; color: var(--faint); }
.qpill { display: inline-flex; align-items: center; gap: .4rem; font-family: 'JetBrains Mono', monospace; font-size: .68rem; font-weight: 600; color: var(--ok); background: var(--ok-soft); border-radius: 999px; padding: .3rem .65rem; }
.qpill .dot { width: 6px; height: 6px; border-radius: 50%; background: var(--ok); }

.page-h { font-size: 1.3rem; font-weight: 650; color: var(--text); letter-spacing: -.01em; margin: 0; }
.page-sub { font-family: 'JetBrains Mono', monospace; font-size: .72rem; color: var(--faint); margin-top: .15rem; }

.sec, .sec-label { display: flex; align-items: center; gap: .65rem; font-family: 'JetBrains Mono', monospace; font-size: .68rem; font-weight: 600; letter-spacing: .16em; text-transform: uppercase; color: var(--faint); margin: 1.6rem 0 .9rem; }
.sec::before, .sec-label::before { content: ""; width: 3px; height: 13px; border-radius: 2px; background: var(--accent); }
.sec::after, .sec-label::after { content: ""; flex: 1; height: 1px; background: var(--border); }
.sec .ai-tag { color: var(--accent); background: var(--accent-soft); padding: .12rem .45rem; border-radius: 6px; letter-spacing: .06em; font-size: .6rem; }

.kpis { display: grid; grid-template-columns: repeat(5, 1fr); gap: .85rem; }
.kpi { background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: .95rem 1.05rem; box-shadow: var(--shadow); position: relative; overflow: hidden; }
.kpi .k { font-family: 'JetBrains Mono', monospace; font-size: .6rem; font-weight: 600; letter-spacing: .12em; text-transform: uppercase; color: var(--faint); }
.kpi .v { font-family: 'JetBrains Mono', monospace; font-size: 1.5rem; font-weight: 700; color: var(--text); letter-spacing: -.02em; margin-top: .35rem; line-height: 1; }
.kpi .krow { display: flex; align-items: flex-end; justify-content: space-between; margin-top: .55rem; }
.delta { font-family: 'JetBrains Mono', monospace; font-size: .7rem; font-weight: 600; }
.delta.up { color: var(--ok); } .delta.down { color: var(--bad); } .delta.flat { color: var(--muted); }
.kpi .flag { position: absolute; top: .65rem; right: .65rem; font-family: 'JetBrains Mono', monospace; font-size: .55rem; color: var(--warn); background: var(--warn-soft); padding: .12rem .4rem; border-radius: 5px; }

[data-testid="stVerticalBlockBorderWrapper"] { background: var(--surface); border: 1px solid var(--border) !important; border-radius: 14px; box-shadow: var(--shadow); }
.card-t { font-size: .86rem; font-weight: 600; color: var(--text); }
.card-x { font-family: 'JetBrains Mono', monospace; font-size: .64rem; color: var(--faint); }

.ai-card { background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 1.05rem 1.15rem; box-shadow: var(--shadow); position: relative; line-height: 1.6; }
.ai-card::before { content: ""; position: absolute; inset: 0; border-radius: 14px; padding: 1px; background: linear-gradient(160deg, var(--accent), transparent 45%); -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor; mask-composite: exclude; opacity: .5; pointer-events: none; }
.ai-h { display: flex; align-items: center; gap: .5rem; margin-bottom: .7rem; }
.ai-h .ic { width: 25px; height: 25px; border-radius: 7px; background: var(--accent-soft); color: var(--accent); display: flex; align-items: center; justify-content: center; font-size: .8rem; }
.ai-h .t { font-size: .86rem; font-weight: 600; color: var(--text); }
.ai-h .t small { display: block; font-family: 'JetBrains Mono', monospace; font-weight: 400; font-size: .58rem; color: var(--faint); letter-spacing: .04em; }
.ins { display: flex; gap: .6rem; padding: .65rem 0; border-top: 1px solid var(--border); }
.ins:first-of-type { border-top: none; }
.ins .sev { width: 7px; height: 7px; border-radius: 50%; margin-top: .45rem; flex: none; }
.sev.hi { background: var(--bad); } .sev.md { background: var(--warn); } .sev.lo { background: var(--accent); }
.ins .body { font-size: .79rem; line-height: 1.5; color: var(--text2); }
.ins .body b { color: var(--text); font-weight: 600; }
.ins .body code { font-family: 'JetBrains Mono', monospace; font-size: .73rem; background: var(--accent-soft); color: var(--accent); padding: .02rem .32rem; border-radius: 4px; }
.ins .body .meta-t { display: block; font-family: 'JetBrains Mono', monospace; font-size: .58rem; color: var(--faint); margin-top: .22rem; }

.summary-card { background: var(--surface); border: 1px solid var(--border); border-left: 3px solid var(--accent); border-radius: 14px; padding: 1.4rem 1.6rem; box-shadow: var(--shadow); color: var(--text2); font-size: .9rem; line-height: 1.66; }
.summary-card strong { color: var(--text); font-weight: 650; }
.summary-card ul { margin: .35rem 0; padding-left: 1.15rem; } .summary-card li { margin: .32rem 0; }
.summary-card code { font-family: 'JetBrains Mono', monospace; font-size: .82em; background: var(--code-bg); color: var(--code-text); border: 1px solid var(--code-border); padding: .05rem .4rem; border-radius: 6px; }

.issue-row { display: flex; align-items: center; gap: .85rem; background: var(--surface); border: 1px solid var(--border); border-left: 3px solid var(--border-strong); border-radius: 11px; padding: .85rem 1.1rem; margin-bottom: .7rem; font-size: .87rem; color: var(--text2); }
.issue-row.ok { border-left-color: var(--ok); } .issue-row.warn { border-left-color: var(--warn); } .issue-row.danger { border-left-color: var(--bad); }
.issue-text b { color: var(--text); }
.issue-icon { display: inline-flex; align-items: center; justify-content: center; min-width: 22px; height: 22px; border-radius: 6px; font-family: 'JetBrains Mono', monospace; font-size: .68rem; font-weight: 700; background: var(--surface3); color: var(--muted); }
.issue-row.ok .issue-icon { background: var(--ok-soft); color: var(--ok); }
.issue-row.warn .issue-icon { background: var(--warn-soft); color: var(--warn); }
.issue-row.danger .issue-icon { background: var(--bad-soft); color: var(--bad); }
.prow { display: flex; justify-content: space-between; align-items: center; padding: .5rem .9rem; border: 1px solid var(--border); border-radius: 8px; background: var(--surface); margin-bottom: .4rem; }
.prow-k { font-family: 'JetBrains Mono', monospace; font-size: .72rem; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); }
.prow-v { font-family: 'JetBrains Mono', monospace; font-size: .82rem; font-weight: 600; color: var(--text); }
.pbi-step { display: flex; align-items: center; gap: .75rem; background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: .8rem 1rem; margin-bottom: .55rem; font-size: .87rem; color: var(--text2); }
.pbi-step b { color: var(--text); }
.pbi-num { display: inline-flex; align-items: center; justify-content: center; min-width: 24px; height: 24px; border-radius: 7px; background: var(--accent-soft); color: var(--accent); font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: .78rem; }
.chip-pos, .chip-neg, .chip-neu { display: inline-block; font-family: 'JetBrains Mono', monospace; font-size: .7rem; font-weight: 600; padding: .26rem .65rem; border-radius: 999px; margin-bottom: .5rem; }
.chip-pos { color: var(--ok); background: var(--ok-soft); } .chip-neg { color: var(--bad); background: var(--bad-soft); } .chip-neu { color: var(--warn); background: var(--warn-soft); }

.recent { width: 100%; border-collapse: collapse; font-size: .8rem; background: var(--surface); border: 1px solid var(--border); border-radius: 14px; overflow: hidden; box-shadow: var(--shadow); }
.recent thead th { font-family: 'JetBrains Mono', monospace; font-size: .6rem; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; color: var(--faint); text-align: left; padding: .7rem 1rem; border-bottom: 1px solid var(--border); background: var(--surface2); }
.recent tbody td { padding: .6rem 1rem; border-bottom: 1px solid var(--border); color: var(--text2); }
.recent tbody tr:last-child td { border-bottom: none; }
.recent .cid { font-family: 'JetBrains Mono', monospace; font-size: .72rem; color: var(--text); font-weight: 500; }
.recent .rev { font-family: 'JetBrains Mono', monospace; color: var(--text); font-weight: 500; }
.pill { font-family: 'JetBrains Mono', monospace; font-size: .62rem; font-weight: 600; padding: .16rem .5rem; border-radius: 999px; display: inline-flex; }
.pill.ok { color: var(--ok); background: var(--ok-soft); } .pill.bad { color: var(--bad); background: var(--bad-soft); }
.pill.warn { color: var(--warn); background: var(--warn-soft); } .pill.mut { color: var(--muted); background: var(--surface3); }
.rate { font-family: 'JetBrains Mono', monospace; font-weight: 600; padding: .12rem .45rem; border-radius: 6px; }
.anom { display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: var(--warn); margin-left: .35rem; }

.empty-hero { display: flex; flex-direction: column; align-items: center; text-align: center; padding: 4.5rem 2rem; background: radial-gradient(circle at 50% -10%, var(--accent-soft), transparent 55%), var(--surface); border: 1px solid var(--border); border-radius: 22px; box-shadow: var(--shadow-lg); margin-top: 1.5rem; }
.empty-glyph { font-family: 'JetBrains Mono', monospace; font-size: 3rem; font-weight: 700; letter-spacing: -.05em; background: linear-gradient(135deg, var(--accent3), var(--accent)); -webkit-background-clip: text; background-clip: text; color: transparent; }
.empty-title { font-size: 1.18rem; font-weight: 650; color: var(--text); margin-top: 1rem; }
.empty-sub { font-size: .92rem; color: var(--muted); margin-top: .35rem; }
.caps-grid { display: flex; flex-wrap: wrap; gap: .5rem; justify-content: center; margin-top: 1.9rem; max-width: 560px; }
.cap-pill { font-family: 'JetBrains Mono', monospace; font-size: .73rem; color: var(--muted); background: var(--surface2); border: 1px solid var(--border); border-radius: 999px; padding: .42rem .9rem; }
.hero-head { text-align: center; padding: 2rem 0 .4rem; }
.hero-tag { font-size: 1.2rem; font-weight: 650; color: var(--text); margin-top: .5rem; letter-spacing: -.01em; }
.hero-sub { font-size: .92rem; color: var(--muted); margin: .55rem auto 0; max-width: 460px; line-height: 1.55; }

.stButton > button, .stButton > button * { background: var(--surface2) !important; color: var(--text2) !important; border-color: var(--border) !important; }
.stButton > button { border: 1px solid var(--border) !important; border-radius: 9px; padding: .5rem .9rem; font-size: .82rem; font-weight: 500; transition: all .15s ease; }
.stButton > button:hover, .stButton > button:hover * { background: var(--surface3) !important; border-color: var(--accent) !important; color: var(--text) !important; }
.stButton > button:hover { transform: translateY(-1px); }
.stDownloadButton > button, .stDownloadButton > button * { background: var(--accent) !important; color: #fff !important; border-color: var(--accent) !important; }
.stDownloadButton > button { border: 1px solid var(--accent) !important; border-radius: 9px; font-weight: 600; font-size: .82rem; }
.stDownloadButton > button:hover { filter: brightness(1.07); }
[data-baseweb="tab-list"] { gap: .25rem; border-bottom: 1px solid var(--border); }
[data-baseweb="tab"] { padding: .55rem .85rem; background: transparent; color: var(--muted); font-size: .84rem; font-weight: 500; border-radius: 8px 8px 0 0; }
[data-baseweb="tab"]:hover { color: var(--text2); background: var(--surface2); }
[data-baseweb="tab"][aria-selected="true"] { color: var(--accent); }
[data-baseweb="tab-highlight"] { background: var(--accent); height: 2px; }
[data-baseweb="tab-border"] { display: none; }
.stTextInput input, .stNumberInput input, .stDateInput input { background: var(--surface2) !important; border: 1px solid var(--border) !important; border-radius: 10px !important; color: var(--text) !important; }
.stTextInput input::placeholder { color: var(--faint) !important; }
.stTextInput input:focus { border-color: var(--accent) !important; box-shadow: 0 0 0 3px var(--accent-soft) !important; }
[data-baseweb="select"] > div, [data-baseweb="input"] { background: var(--surface2) !important; border: 1px solid var(--border) !important; border-radius: 9px !important; }
[data-baseweb="select"] > div:hover { border-color: var(--accent) !important; }
/* Force readable value + placeholder text (baseweb's default is unreadable on the light surface). */
[data-baseweb="select"] > div, [data-baseweb="select"] > div * { color: var(--text) !important; }
[data-baseweb="select"] input { color: var(--text) !important; }
/* Dropdown menu list. */
[data-baseweb="popover"] ul, [data-baseweb="popover"] [data-baseweb="menu"] { background: var(--surface) !important; border: 1px solid var(--border) !important; }
[data-baseweb="popover"] [role="option"] { color: var(--text2) !important; background: transparent !important; }
[data-baseweb="popover"] [role="option"]:hover { background: var(--surface3) !important; color: var(--text) !important; }
/* Keep multiselect tags tinted (higher specificity so it beats the rule above). */
[data-baseweb="select"] [data-baseweb="tag"], [data-baseweb="select"] [data-baseweb="tag"] * { background: var(--accent-soft) !important; color: var(--accent) !important; border-radius: 6px !important; }
/* Widget labels (the filter names above each dropdown) must stay readable in both themes. */
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, label[data-baseweb="form-control-label"],
.stSelectbox label, .stMultiSelect label, .stDateInput label, .stSlider label, .stTextInput label,
.stNumberInput label, .stRadio label, .stCheckbox label { color: var(--text2) !important; }
[data-testid="stFileUploaderDropzone"] { background: var(--surface2) !important; border: 1px dashed var(--border-strong) !important; border-radius: 12px; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--accent) !important; }
/* File uploader internals: the dropzone text and the Browse button. */
[data-testid="stFileUploaderDropzone"] *, [data-testid="stFileUploaderDropzoneInstructions"], [data-testid="stFileUploaderDropzoneInstructions"] * { color: var(--text2) !important; }
[data-testid="stFileUploaderDropzone"] button { background: var(--surface3) !important; color: var(--text) !important; border: 1px solid var(--border) !important; }
[data-testid="stFileUploader"] small, [data-testid="stFileUploaderDropzoneInstructions"] small { color: var(--muted) !important; }
[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] { background: var(--accent) !important; border-color: var(--accent) !important; box-shadow: 0 0 0 3px var(--accent-soft) !important; }
[data-testid="stThumbValue"] { color: var(--accent); }
[data-testid="stTickBar"] { display: none; }
[data-testid="stDataFrame"] { border: 1px solid var(--border); border-radius: 12px; overflow: hidden; box-shadow: var(--shadow); }
[data-testid="stExpander"] { border: 1px solid var(--border) !important; border-radius: 11px !important; background: var(--surface) !important; box-shadow: var(--shadow); }
[data-testid="stExpander"] summary:hover { color: var(--accent); }
[data-testid="stCaptionContainer"] { color: var(--muted); }
[data-testid="stAlert"] { background: var(--surface) !important; border: 1px solid var(--border) !important; border-radius: 11px !important; color: var(--text2) !important; }

@media (max-width: 1100px) { .kpis { grid-template-columns: repeat(2, 1fr); } }
"""
    return f"<style>{root}{css}</style>"
