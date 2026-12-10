from reviewer.demo import sample_review
from reviewer.i18n import t
from reviewer.report import to_markdown


def test_markdown_report_contains_score_and_issues():
    md = to_markdown(sample_review("en"), t("en"))
    assert "**Score:** 3/10" in md
    assert "### [Critical] SQL injection in get_user (Line 6)" in md
    assert "```python" in md


def test_german_report_uses_german_labels():
    md = to_markdown(sample_review("de"), t("de"))
    assert "## Zusammenfassung" in md
    assert "[Kritisch]" in md


def test_translations_have_the_same_keys():
    assert t("en").keys() == t("de").keys()
