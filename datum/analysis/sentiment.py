"""Lexicon-based sentiment scoring.

TextBlob's polarity is a fast, dependency-light baseline (a 2013-era lexicon).
It is intentionally swappable: the UI labels results so users know the method,
and a transformer backend could be dropped in behind :func:`score_sentiment`.
"""

from __future__ import annotations

from textblob import TextBlob

# Polarity above/below these bounds is treated as clearly positive/negative.
POSITIVE_THRESHOLD = 0.1
NEGATIVE_THRESHOLD = -0.1


def score_sentiment(text: object) -> tuple[float, str]:
    """Return ``(polarity, label)`` for a piece of text.

    Polarity is in [-1, 1]; the label is one of Positive/Neutral/Negative.
    Empty or non-string input scores a neutral ``(0.0, "Neutral")``.
    """
    if not isinstance(text, str) or not text.strip():
        return 0.0, "Neutral"
    polarity = TextBlob(text).sentiment.polarity
    if polarity > POSITIVE_THRESHOLD:
        label = "Positive"
    elif polarity < NEGATIVE_THRESHOLD:
        label = "Negative"
    else:
        label = "Neutral"
    return round(polarity, 3), label
