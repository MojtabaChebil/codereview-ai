"""Data model for a code review returned by the LLM."""

from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class Severity(StrEnum):
    critical = "critical"
    major = "major"
    minor = "minor"
    info = "info"


SEVERITY_ORDER = {Severity.critical: 0, Severity.major: 1, Severity.minor: 2, Severity.info: 3}


class Issue(BaseModel):
    title: str
    severity: Severity
    category: str = Field(description="e.g. bug, security, performance, readability, best-practice")
    line: int | None = Field(default=None, description="1-based line number, if it applies")
    explanation: str
    suggestion: str

    @field_validator("severity", mode="before")
    @classmethod
    def normalise_severity(cls, value):
        # LLMs sometimes answer "High" / "Low" – map them to our scale
        aliases = {"high": "major", "medium": "minor", "low": "info", "blocker": "critical"}
        if isinstance(value, str):
            value = value.strip().lower()
            return aliases.get(value, value)
        return value

    @field_validator("line", mode="before")
    @classmethod
    def normalise_line(cls, value):
        if value in ("", None):
            return None
        try:
            line = int(value)
        except (TypeError, ValueError):
            return None
        return line if line > 0 else None


class Review(BaseModel):
    language: str
    score: int = Field(ge=0, le=10, description="Overall quality from 0 (bad) to 10 (excellent)")
    summary: str
    strengths: list[str] = Field(default_factory=list)
    issues: list[Issue] = Field(default_factory=list)
    improved_code: str | None = None

    @field_validator("score", mode="before")
    @classmethod
    def clamp_score(cls, value):
        try:
            return max(0, min(10, round(float(value))))
        except (TypeError, ValueError):
            return 0

    def sorted_issues(self) -> list[Issue]:
        return sorted(self.issues, key=lambda i: (SEVERITY_ORDER[i.severity], i.line or 10**9))

    def count_by_severity(self) -> dict[Severity, int]:
        counts = {s: 0 for s in Severity}
        for issue in self.issues:
            counts[issue.severity] += 1
        return counts
