"""Exports a Review as Markdown."""

from .schema import Review


def to_markdown(review: Review, texts: dict) -> str:
    sev = texts["severity"]
    lines = [
        f"# {texts['title']}",
        "",
        f"**{texts['score']}:** {review.score}/10 · **{texts['language']}:** {review.language}",
        "",
        f"## {texts['summary']}",
        review.summary,
    ]
    if review.strengths:
        lines += ["", f"## {texts['strengths']}"] + [f"- {s}" for s in review.strengths]
    lines += ["", f"## {texts['issues']}"]
    if not review.issues:
        lines.append(texts["no_issues"])
    for issue in review.sorted_issues():
        where = f" ({texts['line']} {issue.line})" if issue.line else ""
        lines += [
            "",
            f"### [{sev[issue.severity.value]}] {issue.title}{where}",
            f"**{texts['why']}:** {issue.explanation}",
            "",
            f"**{texts['fix']}:** {issue.suggestion}",
        ]
    if review.improved_code:
        lines += ["", f"## {texts['improved']}", f"```{review.language}", review.improved_code.rstrip(), "```"]
    return "\n".join(lines) + "\n"
