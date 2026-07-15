"""Dataset store.

Uploaded DataFrames are keyed by a generated id. There are two backends:

* **Redis** -- used when ``REDIS_URL``/``KV_URL`` is set (e.g. Upstash on
  Vercel). Required in serverless: each request may be served by a different,
  freshly started instance, so a process-local dict would lose the dataset
  between the upload and the very next call and every read would 404.
* **In-memory** -- the fallback when no Redis URL is configured. Fine for local
  dev and the single-process Streamlit app.

Entries expire after :data:`TTL_SECONDS` so the store doesn't grow without
bound; a dataset is only needed for the lifetime of a browsing session.
"""

from __future__ import annotations

import os
import pickle
import uuid
import zlib
from functools import lru_cache
from typing import Any

import pandas as pd

# How long an uploaded dataset stays retrievable.
TTL_SECONDS = 24 * 60 * 60

# Refuse payloads a hosted Redis would reject anyway, so the user gets a clear
# message instead of a driver-level error.
MAX_PAYLOAD_BYTES = 8 * 1024 * 1024

_MEMORY: dict[str, bytes] = {}


class DatasetTooLargeError(ValueError):
    """Raised when a serialised dataset exceeds :data:`MAX_PAYLOAD_BYTES`."""


@lru_cache(maxsize=1)
def _client() -> Any | None:
    """Return a Redis client, or None when no URL is configured.

    Cached so a warm instance reuses the connection pool instead of
    reconnecting on every request.
    """
    url = os.getenv("REDIS_URL") or os.getenv("KV_URL")
    if not url:
        return None
    import redis  # imported lazily so local/Streamlit use needn't install it

    return redis.from_url(url)


def _key(dataset_id: str) -> str:
    return f"datum:dataset:{dataset_id}"


def _dumps(name: str, df: pd.DataFrame) -> bytes:
    # pickle round-trips dtypes (datetimes, categoricals) that CSV/JSON would
    # flatten; zlib keeps typical frames well inside the payload ceiling.
    return zlib.compress(pickle.dumps({"name": name, "df": df}), level=6)


def _loads(blob: bytes) -> dict:
    return pickle.loads(zlib.decompress(blob))


def add(name: str, df: pd.DataFrame) -> str:
    """Store a DataFrame under a new id and return the id."""
    dataset_id = uuid.uuid4().hex[:12]
    blob = _dumps(name, df)
    if len(blob) > MAX_PAYLOAD_BYTES:
        raise DatasetTooLargeError(
            "That dataset is too large to store. Try a file with fewer rows or columns."
        )
    client = _client()
    if client is None:
        _MEMORY[dataset_id] = blob
    else:
        client.set(_key(dataset_id), blob, ex=TTL_SECONDS)
    return dataset_id


def _fetch(dataset_id: str) -> dict | None:
    client = _client()
    blob = _MEMORY.get(dataset_id) if client is None else client.get(_key(dataset_id))
    return _loads(blob) if blob else None


def get(dataset_id: str) -> pd.DataFrame | None:
    """Return the DataFrame for an id, or None if unknown or expired."""
    entry = _fetch(dataset_id)
    return entry["df"] if entry else None


def name_of(dataset_id: str) -> str | None:
    entry = _fetch(dataset_id)
    return entry["name"] if entry else None
