"""Smoke tests: the Streamlit app script runs end-to-end without exceptions.

Uses Streamlit's AppTest harness, which executes ``app.py`` in-process and
surfaces any uncaught exception — covering the landing state and a real page
render without needing a browser or an API key.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
AppTest = pytest.importorskip("streamlit.testing.v1").AppTest


def _sample_csv() -> bytes:
    rng = np.random.default_rng(0)
    n = 40
    df = pd.DataFrame(
        {
            "Order_ID": [f"ORD-{i:05d}" for i in range(n)],
            "Region": rng.choice(["North", "South", "East"], n),
            "Units_Sold": rng.integers(1, 100, n),
            "Unit_Price": rng.normal(50, 12, n).round(2),
            "Customer_Rating": rng.integers(1, 6, n),
            "Review": rng.choice(["Great, love it", "Awful, broke", "It is fine"], n),
            "Order_Date": pd.date_range("2024-01-01", periods=n, freq="D").astype(str),
        }
    )
    return df.to_csv(index=False).encode()


def test_app_boots_on_landing() -> None:
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception


def test_app_renders_with_dataset() -> None:
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["loaded_bytes"] = _sample_csv()
    at.session_state["loaded_name"] = "sales.csv"
    at.run()
    assert not at.exception
