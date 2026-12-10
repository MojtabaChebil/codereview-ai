"""Loads a single file from a public GitHub URL."""

import re

import requests

BLOB_RE = re.compile(r"^https?://github\.com/([^/]+)/([^/]+)/blob/(.+)$")
RAW_HOST = "https://raw.githubusercontent.com"
MAX_BYTES = 200_000

EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".kt": "kotlin",
    ".go": "go",
    ".rs": "rust",
    ".php": "php",
    ".rb": "ruby",
    ".cs": "csharp",
    ".cpp": "cpp",
    ".c": "c",
    ".sql": "sql",
    ".dart": "dart",
    ".swift": "swift",
}


class GitHubError(Exception):
    pass


def to_raw_url(url: str) -> str:
    url = url.strip().split("?")[0].split("#")[0]
    if url.startswith(RAW_HOST):
        return url
    match = BLOB_RE.match(url)
    if not match:
        raise GitHubError("Use a link to a single file, e.g. https://github.com/user/repo/blob/main/app.py")
    owner, repo, rest = match.groups()
    return f"{RAW_HOST}/{owner}/{repo}/{rest}"


def guess_language(path: str) -> str:
    for ext, lang in EXTENSIONS.items():
        if path.lower().endswith(ext):
            return lang
    return ""


def fetch_file(url: str, session=None) -> tuple[str, str]:
    """Return (code, language) for a public GitHub file URL."""
    raw = to_raw_url(url)
    http = session or requests
    try:
        resp = http.get(raw, timeout=10)
    except requests.RequestException as exc:
        raise GitHubError("Could not reach GitHub.") from exc
    if resp.status_code == 404:
        raise GitHubError("File not found. Is the repository public?")
    if resp.status_code != 200:
        raise GitHubError(f"GitHub answered with status {resp.status_code}.")
    if len(resp.content) > MAX_BYTES:
        raise GitHubError("The file is too large.")
    return resp.text, guess_language(raw)
