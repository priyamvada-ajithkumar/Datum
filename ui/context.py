"""The render context passed to every page.

Bundling the active dataframe, its column groups, the theme and the LLM helpers
into one object is what lets each page be a simple ``render(ctx)`` function —
no module-level globals, no hidden coupling.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import pandas as pd


@dataclass
class Context:
    """Everything a page needs to render one view of the loaded dataset."""

    file_name: str
    raw_df: pd.DataFrame
    df: pd.DataFrame  # the filtered frame the page should display
    nc: list[str]  # numeric column names
    cc: list[str]  # categorical column names
    dc: list[str]  # datetime column names
    qs: float  # data-quality score
    theme: dict  # active theme tokens (the old ``T``)
    colors: list  # chart color sequence (the old ``C``)
    llm_available: bool
    ask: Callable[[str], str | None]  # answer a question about the data
    summarize: Callable[[], str | None]  # produce the narrative summary
