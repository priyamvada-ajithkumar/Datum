"""Tests for lexicon-based sentiment scoring."""

from __future__ import annotations

from datum.analysis.sentiment import score_sentiment


def test_positive_text() -> None:
    polarity, label = score_sentiment("This is wonderful and I love it")
    assert polarity > 0
    assert label == "Positive"


def test_negative_text() -> None:
    polarity, label = score_sentiment("This is terrible and awful")
    assert polarity < 0
    assert label == "Negative"


def test_empty_and_non_string_are_neutral() -> None:
    assert score_sentiment("") == (0.0, "Neutral")
    assert score_sentiment("   ") == (0.0, "Neutral")
    assert score_sentiment(None) == (0.0, "Neutral")
    assert score_sentiment(42) == (0.0, "Neutral")
