"""Prompts sent to the LLM."""

import json

FOCUS_AREAS = ("bugs", "security", "performance", "readability", "best-practices")

LANG_NAMES = {"en": "English", "de": "German"}

SYSTEM_PROMPT = """You are a senior software engineer doing a careful, fair code review.
Review only the code you are given. Do not invent files, functions or context that is not there.
Report real problems, not style nitpicks, unless readability is a focus area.
Every issue needs a concrete suggestion. Line numbers refer to the numbered code you receive.

Answer with ONE JSON object and nothing else, using exactly this structure:
{schema}

Rules:
- "severity" is one of: critical, major, minor, info.
- "score" is an integer from 0 to 10 for the overall quality.
- "line" is the 1-based line number or null.
- Write all human-readable text (summary, strengths, titles, explanations, suggestions) in {language}.
- "improved_code" is the full corrected code, or null if the code is already fine.
"""

SCHEMA_EXAMPLE = {
    "language": "python",
    "score": 6,
    "summary": "Two to three sentences about the overall quality.",
    "strengths": ["What is done well"],
    "issues": [
        {
            "title": "Short title",
            "severity": "major",
            "category": "security",
            "line": 12,
            "explanation": "Why this is a problem",
            "suggestion": "How to fix it",
        }
    ],
    "improved_code": "full improved code or null",
}


def number_lines(code: str) -> str:
    return "\n".join(f"{i:>4} | {line}" for i, line in enumerate(code.splitlines(), start=1))


def build_messages(code: str, language: str, focus: list[str], output_lang: str = "en") -> list[dict]:
    system = SYSTEM_PROMPT.format(
        schema=json.dumps(SCHEMA_EXAMPLE, indent=2),
        language=LANG_NAMES.get(output_lang, "English"),
    )
    focus_text = ", ".join(focus) if focus else ", ".join(FOCUS_AREAS)
    user = (
        f"Programming language: {language or 'detect it yourself'}\n"
        f"Focus areas: {focus_text}\n\n"
        f"Code (with line numbers):\n```\n{number_lines(code)}\n```"
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]
