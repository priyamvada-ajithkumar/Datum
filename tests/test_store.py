"""Tests for the dataset store, including the serverless (Redis) backend."""

from __future__ import annotations

import fakeredis
import pandas as pd
import pytest

from backend import store


@pytest.fixture
def frame() -> pd.DataFrame:
    # Includes a datetime column: the store must round-trip dtypes, not just values.
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-01", "2024-02-01", "2024-03-01"]),
            "region": ["North", "South", "East"],
            "revenue": [100.5, 220.25, 140.0],
        }
    )


@pytest.fixture
def memory_store(monkeypatch):
    """Force the in-memory backend (no REDIS_URL), as used locally."""
    monkeypatch.delenv("REDIS_URL", raising=False)
    monkeypatch.delenv("KV_URL", raising=False)
    store._client.cache_clear()
    store._MEMORY.clear()
    yield
    store._client.cache_clear()


@pytest.fixture
def redis_store(monkeypatch):
    """Force the Redis backend, backed by a shared in-process fake server."""
    server = fakeredis.FakeServer()
    monkeypatch.setattr("redis.from_url", lambda url, **kw: fakeredis.FakeStrictRedis(server=server))
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379")
    store._client.cache_clear()
    store._MEMORY.clear()
    yield server
    store._client.cache_clear()


def test_memory_roundtrip(memory_store, frame):
    dataset_id = store.add("sales.csv", frame)
    assert store.get(dataset_id).equals(frame)
    assert store.name_of(dataset_id) == "sales.csv"


def test_unknown_id_returns_none(memory_store):
    assert store.get("does-not-exist") is None
    assert store.name_of("does-not-exist") is None


def test_redis_roundtrip_preserves_dtypes(redis_store, frame):
    dataset_id = store.add("sales.csv", frame)
    restored = store.get(dataset_id)
    assert restored.equals(frame)
    assert list(restored.dtypes) == list(frame.dtypes)


def test_dataset_survives_a_cold_instance(redis_store, frame):
    """The regression this backend exists for.

    On Vercel the upload and the next read may hit different instances. Clearing
    all process-local state simulates that; with the old dict store the read
    returned None and the API 404'd.
    """
    dataset_id = store.add("sales.csv", frame)

    store._MEMORY.clear()
    store._client.cache_clear()

    assert store.get(dataset_id).equals(frame)


def test_entries_expire(redis_store, frame):
    """Stored datasets carry a TTL so the store can't grow without bound."""
    dataset_id = store.add("sales.csv", frame)
    ttl = fakeredis.FakeStrictRedis(server=redis_store).ttl(store._key(dataset_id))
    assert 0 < ttl <= store.TTL_SECONDS


def test_oversized_dataset_is_rejected(memory_store, frame, monkeypatch):
    monkeypatch.setattr(store, "MAX_PAYLOAD_BYTES", 10)
    with pytest.raises(store.DatasetTooLargeError):
        store.add("huge.csv", frame)
