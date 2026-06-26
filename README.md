# Datum — AI Data Insights

[![CI](https://github.com/priyamvada-ajithkumar/Datum/actions/workflows/ci.yml/badge.svg)](https://github.com/priyamvada-ajithkumar/Datum/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Code style: ruff](https://img.shields.io/badge/lint-ruff-261230.svg)](https://github.com/astral-sh/ruff)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Turn any spreadsheet into a living, AI-explained dashboard. Drop in a CSV or Excel
file and Datum profiles it, visualizes it, flags anomalies, and answers questions
about it in plain English — all in the browser.

Built with [Streamlit](https://streamlit.io/), [Plotly](https://plotly.com/python/),
and an LLM (Llama 3.3 70B via [Groq](https://groq.com/)) wired up through LangChain.

---

![Datum landing page](docs/screenshot.png)

---

## Features

- **Overview** — instant profile of any dataset: row/column counts, a data-quality
  score, key metrics with sparklines, and an auto-generated narrative summary.
- **Explore** — interactive charts (distributions, correlations, breakdowns) that
  adapt to your column types.
- **Quality** — missing-value, duplicate, and outlier detection (IQR-based) with a
  scored health check.
- **Trends** — time-series views with automatic date-column detection.
- **Sentiment** — polarity scoring on free-text columns via TextBlob.
- **Ask Datum** — a chat interface and a global command bar (`⌘K`) to ask natural-
  language questions about your data and get answers that reference real values.
- **Insights** — LLM-generated observations and recommendations.
- **Export** — download cleaned data and summary statistics as a multi-sheet Excel file.

## Getting started

### 1. Prerequisites

- Python 3.9+
- A free [Groq API key](https://console.groq.com/keys)

### 2. Install

```bash
git clone https://github.com/<your-username>/ai-data-insights.git
cd ai-data-insights

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

# one-time: download the corpora TextBlob needs for sentiment analysis
python -m textblob.download_corpora
```

### 3. Configure your API key

Copy the example env file and add your key:

```bash
cp .env.example .env
```

Then edit `.env`:

```env
GROQ_API_KEY=your-groq-api-key-here
```

> `.env` is git-ignored, so your key is never committed.

### 4. Run

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. Upload a CSV or Excel file to begin.

---

## Architecture

The code is split in three layers. The **`datum/`** core is deliberately
**framework-agnostic** — none of it imports Streamlit, so every function is
unit-testable in isolation. The **`ui/`** layer turns that core into rendered
pages (each a `render(ctx)` function receiving a `Context`, wrapped in
`@st.fragment` so in-page interactions don't trigger a full rerun). **`app.py`**
is a thin entrypoint owning orchestration: theme, the data-load + filter
pipeline, navigation and dispatch.

```
Upload (CSV/XLSX)
      │
      ▼
datum.data.loader      ── parse + infer datetime columns        (cached in the UI layer)
      │
      ▼
datum.analysis         ── quality score, outliers, column
  ├─ quality              heuristics, sentiment, insight signals
  ├─ columns
  ├─ sentiment
  └─ signals
      │
      ▼
app.py (Streamlit)     ── charts (Plotly), KPIs, tables, themes
      │
      ▼
datum.llm.client       ── prompt templates + defensive Groq wrapper
```

### Project structure

```
ai-data-insights/
├── app.py                  # Thin entrypoint: theme, load+filter, nav, dispatch
├── themes.py               # Light/dark theme tokens + CSS generation
├── datum/                  # Framework-agnostic core (no Streamlit imports)
│   ├── format.py           # Number formatting + sparkline SVGs
│   ├── data/loader.py      # File parsing, datetime inference, Excel export
│   ├── analysis/           # quality, columns, sentiment, signals
│   └── llm/client.py       # Prompt templates + Groq client with error handling
├── ui/                     # Streamlit layer (imports Streamlit)
│   ├── context.py          # Context dataclass passed to every page
│   ├── components.py       # styled charts, KPI tiles, insight rail, tables
│   ├── landing.py          # Animated empty-state screen
│   ├── styles.py           # Additive polish CSS (motion, focus, scrollbars)
│   └── pages/              # One render(ctx) per section, each an @st.fragment
├── tests/                  # pytest suite: core + app-boot smoke tests (45)
├── .github/workflows/ci.yml# Lint + format + tests on every push/PR
├── pyproject.toml          # Packaging, dependencies, ruff/pytest config
└── .env.example            # Template for environment variables
```

---

## Tech stack

| Area        | Tools                                             |
|-------------|---------------------------------------------------|
| UI          | Streamlit, custom CSS, streamlit-option-menu      |
| Charts      | Plotly                                            |
| Data        | pandas, NumPy, openpyxl / xlsxwriter              |
| LLM         | LangChain + Groq (Llama 3.3 70B)                  |
| NLP         | TextBlob (sentiment)                              |
| Tooling     | pytest, ruff, pre-commit, GitHub Actions          |

---

## Development

Install with the dev extras, then run the linters and tests:

```bash
pip install -e ".[dev]"
python -m textblob.download_corpora   # one-time, for sentiment

ruff check .          # lint
ruff format --check . # formatting
pytest                # run the test suite
```

Optionally enable the git hooks so checks run before each commit:

```bash
pre-commit install
```

---

## Notes

- Designed for tabular data — CSV and `.xlsx` files up to 500 MB.
- Date columns are auto-detected and parsed on load.
- The LLM only sees a compact statistical summary of your data (shape, column
  names, missing-value counts, head, and describe output) — not the full dataset.

---

## License

Released under the MIT License. See `LICENSE` for details.
