import pytest

from reviewer.llm import MAX_CODE_CHARS, ReviewError, parse_review, review_code
from reviewer.prompts import build_messages, number_lines


def test_review_code_returns_validated_review(fake_client, review_json):
    client = fake_client(review_json)
    review = review_code("print('hi')", client=client, model="test-model")

    assert review.score == 4
    assert review.sorted_issues()[0].title == "SQL injection"
    call = client.chat.completions.calls[0]
    assert call["model"] == "test-model"
    assert call["response_format"] == {"type": "json_object"}


def test_parse_review_accepts_markdown_fences(review_json):
    assert parse_review(f"```json\n{review_json}\n```").score == 4


def test_parse_review_accepts_text_around_json(review_json):
    assert parse_review(f"Here is the review:\n{review_json}\nHope it helps").score == 4


def test_parse_review_rejects_garbage():
    with pytest.raises(ReviewError):
        parse_review("sorry, I cannot do that")


def test_empty_code_is_rejected(fake_client, review_json):
    with pytest.raises(ReviewError):
        review_code("   ", client=fake_client(review_json))


def test_too_long_code_is_rejected(fake_client, review_json):
    with pytest.raises(ReviewError):
        review_code("x" * (MAX_CODE_CHARS + 1), client=fake_client(review_json))


def test_prompt_contains_numbered_lines_and_output_language():
    messages = build_messages("a = 1\nb = 2", "python", ["security"], output_lang="de")
    assert "German" in messages[0]["content"]
    assert "   2 | b = 2" in messages[1]["content"]
    assert "Focus areas: security" in messages[1]["content"]


def test_number_lines():
    assert number_lines("x\ny") == "   1 | x\n   2 | y"


class JsonModeRejected(Exception):
    status_code = 400


class FlakyCompletions:
    """Rejects JSON mode on the first call, like some OpenAI-compatible providers."""

    def __init__(self, content):
        self.content = content
        self.calls = []

    def create(self, **kwargs):
        from types import SimpleNamespace

        self.calls.append(kwargs)
        if "response_format" in kwargs:
            raise JsonModeRejected("response_format not supported")
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=self.content))])


def test_retries_without_json_mode_when_provider_rejects_it(review_json):
    from types import SimpleNamespace

    completions = FlakyCompletions(review_json)
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))

    review = review_code("x = 1", client=client, model="m")

    assert review.score == 4
    assert len(completions.calls) == 2
    assert "response_format" not in completions.calls[1]


def test_other_errors_are_not_retried(review_json):
    from types import SimpleNamespace

    class AuthError(Exception):
        status_code = 401

    class Failing:
        def create(self, **kwargs):
            raise AuthError("bad key")

    client = SimpleNamespace(chat=SimpleNamespace(completions=Failing()))
    with pytest.raises(AuthError):
        review_code("x = 1", client=client)
