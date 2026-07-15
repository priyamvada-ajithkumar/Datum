"""Per-section page renderers, each a ``render(ctx)`` function.

``PAGES`` maps the sidebar section label to its renderer so the entrypoint can
dispatch without a long if/elif chain.
"""

from __future__ import annotations

from ui.pages import ask, compare, explore, export, insights, overview, quality, sentiment, trends

PAGES = {
    "Overview": overview.render,
    "Explore": explore.render,
    "Compare": compare.render,
    "Quality": quality.render,
    "Trends": trends.render,
    "Sentiment": sentiment.render,
    "Ask Datum": ask.render,
    "Insights": insights.render,
    "Export": export.render,
}
