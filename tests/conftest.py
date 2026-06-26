"""Shared fixtures for the Datum test suite."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def sales_df() -> pd.DataFrame:
    """A small, realistic sales frame with mixed column types.

    Deliberately includes the tricky cases the heuristics must handle: an ID
    column, a binary flag, a low-cardinality category, a rating, a free-text
    column and a datetime.
    """
    rng = np.random.default_rng(42)
    n = 60
    return pd.DataFrame(
        {
            "Order_ID": [f"ORD-{i:05d}" for i in range(n)],
            "Region": rng.choice(["North", "South", "East"], n),
            "Units_Sold": rng.integers(1, 100, n),
            "Unit_Price": rng.normal(50, 12, n).round(2),
            "Customer_Rating": rng.integers(1, 6, n),
            "Return_Flag": rng.integers(0, 2, n),
            "Review": rng.choice(
                ["Great product, very happy", "Terrible, broke immediately", "It was fine"], n
            ),
            "Order_Date": pd.date_range("2024-01-01", periods=n, freq="D"),
        }
    )
