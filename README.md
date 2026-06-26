# Datum — AI Data Insights

Turn any spreadsheet into a living, AI-explained dashboard. Drop in a CSV or Excel
file and Datum profiles it, visualizes it, flags anomalies, and answers questions
about it in plain English — all in the browser.

Built with [Streamlit](https://streamlit.io/), [Plotly](https://plotly.com/python/),
and an LLM (Llama 3.3 70B via [Groq](https://groq.com/)) wired up through LangChain.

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
- **Light / dark themes** and a polished, custom-styled UI.

---

## Demo

> _Add a screenshot or GIF here once you've run it locally, e.g.:_
>
> `![Datum dashboard](docs/screenshot.png)`

---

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

## Project structure

```
ai-data-insights/
├── app.py            # Main Streamlit application & all dashboard pages
├── themes.py         # Light/dark theme tokens + CSS generation
├── config.toml       # Streamlit native theme config
├── requirements.txt  # Python dependencies
├── .env.example      # Template for environment variables
└── .gitignore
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

---

## Notes

- Designed for tabular data — CSV and `.xlsx` files up to 500 MB.
- Date columns are auto-detected and parsed on load.
- The LLM only sees a compact statistical summary of your data (shape, column
  names, missing-value counts, head, and describe output) — not the full dataset.

---

## License

Released under the MIT License. See `LICENSE` for details.
