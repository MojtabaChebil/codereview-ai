"""Calls the OpenAI API and turns the answer into a Review."""

import json
import os

from pydantic import ValidationError

from .prompts import build_messages
from .schema import Review

DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_CODE_CHARS = 12_000  # keeps cost and latency predictable


class ReviewError(Exception):
    """Raised when the code cannot be reviewed (bad input or bad LLM answer)."""


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        # strip ```json ... ``` fences
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise
        return json.loads(text[start : end + 1])


def parse_review(text: str) -> Review:
    try:
        return Review.model_validate(_extract_json(text))
    except (json.JSONDecodeError, ValidationError) as exc:
        raise ReviewError("The model returned an answer that could not be read.") from exc


def review_code(
    code: str,
    *,
    language: str = "",
    focus: list[str] | None = None,
    output_lang: str = "en",
    client=None,
    model: str | None = None,
) -> Review:
    """Send the code to the LLM and return a validated Review.

    `client` is an `openai.OpenAI` instance; it is injected so tests can pass a fake.
    """
    if not code or not code.strip():
        raise ReviewError("Please provide some code to review.")
    if len(code) > MAX_CODE_CHARS:
        raise ReviewError(f"The code is too long (max {MAX_CODE_CHARS:,} characters).")

    if client is None:
        from openai import OpenAI  # imported lazily so the demo mode works without a key

        client = OpenAI()

    request = {
        "model": model or DEFAULT_MODEL,
        "messages": build_messages(code, language, focus or [], output_lang),
        "temperature": 0.2,
    }
    try:
        response = client.chat.completions.create(**request, response_format={"type": "json_object"})
    except Exception as exc:
        # Some OpenAI-compatible providers reject JSON mode. The prompt already asks for JSON
        # and the parser is tolerant, so retry once without it.
        if getattr(exc, "status_code", None) != 400:
            raise
        response = client.chat.completions.create(**request)
    content = response.choices[0].message.content or ""
    return parse_review(content)
