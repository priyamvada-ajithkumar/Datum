"""Datum — turn any spreadsheet into an AI-explained dashboard.

This package holds the framework-agnostic core: data loading, profiling,
statistical analysis, column heuristics and the LLM client. None of these
modules import Streamlit, which keeps them unit-testable in isolation. The
Streamlit UI layer lives in ``app.py`` and composes these building blocks.
"""

__version__ = "0.1.0"
