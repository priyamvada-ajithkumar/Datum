"""Thin, defensive wrapper around the Groq chat model.

Centralises model configuration, prompt construction and — importantly — error
handling, so the UI can call :func:`ask` and only ever deal with a clean string
or a typed :class:`LLMError` instead of raw provider exceptions or crashes.
"""

from __future__ import annotations

import logging

from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "llama-3.3-70b-versatile"
MAX_TOKENS = 2048

ANALYST_PROMPT = "Senior data analyst. Bullet points. Reference actual values.\n{summary}\nQ: {question}"
INSIGHTS_PROMPT = (
    "Senior data analyst. 5-7 bullet points max. What is this data, key patterns, "
    "quality issues, actionable insights. Use actual column names and values.\n{summary}"
)


class LLMError(RuntimeError):
    """Raised when the model cannot be reached or returns an error."""


class MissingAPIKeyError(LLMError):
    """Raised when no API key is configured."""


def build_llm(api_key: str | None, model: str = DEFAULT_MODEL, max_tokens: int = MAX_TOKENS) -> ChatGroq:
    """Construct the chat model, failing fast and clearly if the key is absent."""
    if not api_key:
        raise MissingAPIKeyError("GROQ_API_KEY is not set. Add it to your .env file to enable AI features.")
    return ChatGroq(model=model, groq_api_key=api_key, max_tokens=max_tokens)


def _complete(llm: ChatGroq, prompt: str) -> str:
    """Invoke the model, converting any provider failure into an LLMError."""
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
    except Exception as exc:  # noqa: BLE001 - provider raises a wide range of errors
        logger.exception("LLM request failed")
        raise LLMError("Datum couldn't reach the AI service. Check your connection or API key.") from exc
    return response.content


def ask(llm: ChatGroq, question: str, summary: str) -> str:
    """Answer a question grounded in a dataset summary."""
    return _complete(llm, ANALYST_PROMPT.format(summary=summary, question=question))


def summarize(llm: ChatGroq, summary: str) -> str:
    """Produce the auto-generated narrative summary of a dataset."""
    return _complete(llm, INSIGHTS_PROMPT.format(summary=summary))
