import json
from types import SimpleNamespace

import pytest


class FakeCompletions:
    def __init__(self, content):
        self.content = content
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        message = SimpleNamespace(content=self.content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class FakeClient:
    """Stands in for openai.OpenAI so tests never call the real API."""

    def __init__(self, content):
        self.chat = SimpleNamespace(completions=FakeCompletions(content))


@pytest.fixture
def review_json():
    return json.dumps(
        {
            "language": "python",
            "score": 4,
            "summary": "Has an SQL injection.",
            "strengths": ["Readable"],
            "issues": [
                {
                    "title": "Style",
                    "severity": "info",
                    "category": "readability",
                    "line": 9,
                    "explanation": "x",
                    "suggestion": "y",
                },
                {
                    "title": "SQL injection",
                    "severity": "critical",
                    "category": "security",
                    "line": 3,
                    "explanation": "x",
                    "suggestion": "y",
                },
            ],
            "improved_code": None,
        }
    )


@pytest.fixture
def fake_client():
    return FakeClient
