"""Tests for LLM client guards and error handling (no network calls)."""

from __future__ import annotations

import pytest

from datum.llm.client import LLMError, MissingAPIKeyError, ask, build_llm, summarize


def test_build_llm_requires_key() -> None:
    with pytest.raises(MissingAPIKeyError):
        build_llm(None)
    with pytest.raises(MissingAPIKeyError):
        build_llm("")


class _BoomLLM:
    """Stand-in model whose calls always fail, to exercise error handling."""

    def invoke(self, _messages: object) -> object:
        raise RuntimeError("network down")


class _EchoLLM:
    """Stand-in model that returns a fixed answer."""

    class _Resp:
        content = "• insight one\n• insight two"

    def invoke(self, _messages: object) -> _Resp:
        return self._Resp()


def test_ask_wraps_provider_errors() -> None:
    with pytest.raises(LLMError):
        ask(_BoomLLM(), "why?", "summary")


def test_summarize_wraps_provider_errors() -> None:
    with pytest.raises(LLMError):
        summarize(_BoomLLM(), "summary")


def test_ask_returns_content_on_success() -> None:
    assert "insight one" in ask(_EchoLLM(), "what?", "summary")
