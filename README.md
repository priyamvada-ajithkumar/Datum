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

Datum ships with **two frontends over the same `datum` core**:

#### Option A — React + FastAPI (recommended)

A FastAPI backend exposes the analysis as a JSON API; a React (Vite + Tailwind)
single-page app renders it with a true light/dark theme and instant navigation.

```bash
# 1. backend — from the repo root
pip install -e ".[backend]"
uvicorn backend.main:app --reload --port 8000

# 2. frontend — in a second terminal
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**. The Vite dev server proxies `/api` to the
backend on port 8000.

#### Option B — Streamlit (single command)

```bash
pip install -e ".[app]"
streamlit run app.py
```

Opens at `http://localhost:8501`.

### Deploying to Vercel

The React app is built as static output and `api/index.py` runs the FastAPI app
as a serverless function; `vercel.json` wires them together.

```bash
vercel link      # create/link the project
vercel deploy    # or just push to the connected Git branch
```

Set these in **Project → Settings → Environment Variables**:

| Variable | Purpose |
| --- | --- |
| `GROQ_API_KEY` | AI answers and summaries. Without it `/api/.../ask` returns 503. |
| `REDIS_URL` | Shared dataset store. Added automatically by the Upstash Redis integration (Storage → Upstash). |

`REDIS_URL` is not optional in production. Serverless instances don't share
memory, so without it an upload lands in one instance and the next request hits
another and 404s. Locally you can leave it unset — the store falls back to an
in-memory dict.

Two constraints worth knowing before changing dependencies:

- **Base dependencies in `pyproject.toml` are what ship to the function**, and
  the bundle limit is 250 MB unzipped. UI-only packages belong in the `app`
  extra — putting `streamlit` back in base pulls in altair/pyarrow/pillow and
  breaks the deploy.
- **`framework: null` in `vercel.json` is load-bearing.** Without it Vercel
  auto-detects FastAPI, ignores `outputDirectory` (so the React app never ships)
  and serves the API at `/index` instead of `/api/index`.

Both read `GROQ_API_KEY` from `.env` for the AI features and upload a CSV/Excel
file to begin.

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
              datum/  ── framework-agnostic core
                ├─ data.loader      parse + infer datetime columns
                ├─ analysis         quality, columns, sentiment,
                │                   signals, correlation, groups
                └─ llm.client       prompt templates + Groq wrapper
                         │                        │
            ┌────────────┘                        └────────────┐
            ▼                                                   ▼
   backend/ (FastAPI)                              app.py + ui/ (Streamlit)
   JSON API over the core                          server-rendered dashboard
            │
            ▼
   frontend/ (React + Vite + Tailwind)
   SPA with a true light/dark theme
```

Two frontends, one core: the **same `datum` package** powers both the React +
FastAPI app and the Streamlit app. The 51-test suite covers the core, so both
inherit the same verified analysis.

### Project structure

```
ai-data-insights/
├── app.py                  # Thin entrypoint: theme, load+filter, nav, dispatch
├── themes.py               # Light/dark theme tokens + CSS generation
├── datum/                  # Framework-agnostic core (no UI imports)
│   ├── format.py           # Number formatting + sparkline SVGs
│   ├── data/loader.py      # File parsing, datetime inference, Excel export
│   ├── analysis/           # quality, columns, sentiment, signals, correlation, groups
│   └── llm/client.py       # Prompt templates + Groq client with error handling
├── backend/                # FastAPI service over the core (JSON API)
│   ├── main.py             # Routes: upload, overview, compare, ask
│   ├── analytics.py        # DataFrame → JSON-safe payloads
│   └── store.py            # In-memory dataset store
├── frontend/               # React + Vite + Tailwind SPA
│   └── src/                # theme, api client, Upload + Dashboard, charts
├── ui/                     # Streamlit layer (alternative frontend)
│   ├── components.py       # styled charts, KPI tiles, insight rail, tables
│   └── pages/              # One render(ctx) per section, each an @st.fragment
├── tests/                  # pytest suite: core + app-boot smoke tests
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
pip install -e ".[dev,app,backend]"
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
