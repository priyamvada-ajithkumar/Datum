"""Datum API — FastAPI service over the datum core.

Endpoints:
  POST /api/datasets                  upload a CSV/XLSX, returns a profile
  GET  /api/datasets/{id}/overview    full Overview dashboard payload
  GET  /api/datasets/{id}/compare     group a metric by a category
  POST /api/datasets/{id}/ask         natural-language Q&A (LLM)
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend import analytics, store
from datum.analysis.groups import biggest_gap, group_comparison
from datum.analysis.quality import data_summary
from datum.data.loader import load_dataframe
from datum.llm.client import LLMError, MissingAPIKeyError, build_llm
from datum.llm.client import ask as llm_ask

load_dotenv()

app = FastAPI(title="Datum API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _require(dataset_id: str):
    df = store.get(dataset_id)
    if df is None:
        raise HTTPException(status_code=404, detail="Dataset not found. Upload a file first.")
    return df


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/datasets")
async def upload(file: UploadFile) -> dict:
    if not file.filename or not file.filename.lower().endswith((".csv", ".xlsx")):
        raise HTTPException(status_code=400, detail="Please upload a .csv or .xlsx file.")
    raw = await file.read()
    try:
        df = load_dataframe(raw, file.filename)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=422, detail="Couldn't parse that file. Is it a valid CSV/Excel?"
        ) from exc
    if df.empty or df.shape[1] == 0:
        raise HTTPException(status_code=422, detail="That file has no readable rows or columns.")
    try:
        dataset_id = store.add(file.filename, df)
    except store.DatasetTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    return {"id": dataset_id, **analytics.profile(file.filename, df)}


@app.get("/api/datasets/{dataset_id}/overview")
def overview(dataset_id: str) -> dict:
    return analytics.overview(_require(dataset_id))


@app.get("/api/datasets/{dataset_id}/compare")
def compare(dataset_id: str, category: str, metric: str) -> dict:
    df = _require(dataset_id)
    if category not in df.columns or metric not in df.columns:
        raise HTTPException(status_code=400, detail="Unknown category or metric column.")
    stats = group_comparison(df, category, metric)
    gap = biggest_gap(stats)
    return {
        "category": category,
        "metric": metric,
        "rows": [
            {
                "group": str(idx),
                "mean": analytics._num(r["Mean"]),
                "median": analytics._num(r["Median"]),
                "count": int(r["Count"]),
            }
            for idx, r in stats.iterrows()
        ],
        "gap": None
        if gap is None
        else {
            "leader": str(gap["leader"]),
            "leader_value": analytics._num(gap["leader_value"]),
            "laggard": str(gap["laggard"]),
            "laggard_value": analytics._num(gap["laggard_value"]),
            "pct": analytics._num(gap["pct"]),
        },
    }


class AskBody(BaseModel):
    question: str


@app.post("/api/datasets/{dataset_id}/ask")
def ask(dataset_id: str, body: AskBody) -> dict:
    df = _require(dataset_id)
    try:
        llm = build_llm(os.getenv("GROQ_API_KEY"))
        answer = llm_ask(llm, body.question, data_summary(df))
    except MissingAPIKeyError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {"answer": answer}
