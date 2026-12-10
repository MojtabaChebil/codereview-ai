from reviewer.schema import Issue, Review, Severity


def make_issue(**overrides):
    data = {"title": "t", "severity": "minor", "category": "bug", "line": 1, "explanation": "e", "suggestion": "s"}
    data.update(overrides)
    return data


def test_severity_aliases_are_normalised():
    assert Issue(**make_issue(severity="High")).severity is Severity.major
    assert Issue(**make_issue(severity="LOW")).severity is Severity.info


def test_invalid_line_becomes_none():
    assert Issue(**make_issue(line="n/a")).line is None
    assert Issue(**make_issue(line=0)).line is None
    assert Issue(**make_issue(line="12")).line == 12


def test_score_is_clamped_and_rounded():
    assert Review(language="py", score=14, summary="s").score == 10
    assert Review(language="py", score=-3, summary="s").score == 0
    assert Review(language="py", score="7.6", summary="s").score == 8


def test_issues_sorted_by_severity_then_line():
    review = Review(
        language="py",
        score=5,
        summary="s",
        issues=[
            make_issue(severity="info", line=1),
            make_issue(severity="critical", line=30),
            make_issue(severity="critical", line=2),
        ],
    )
    ordered = [(i.severity, i.line) for i in review.sorted_issues()]
    assert ordered == [(Severity.critical, 2), (Severity.critical, 30), (Severity.info, 1)]


def test_count_by_severity():
    review = Review(
        language="py", score=5, summary="s", issues=[make_issue(severity="major"), make_issue(severity="major")]
    )
    counts = review.count_by_severity()
    assert counts[Severity.major] == 2
    assert counts[Severity.critical] == 0
