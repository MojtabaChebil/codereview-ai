from types import SimpleNamespace

import pytest

from reviewer.github import GitHubError, fetch_file, guess_language, to_raw_url


def test_blob_url_is_converted_to_raw():
    url = "https://github.com/MojtabaChebil/BuchShop/blob/main/backend/server.js"
    assert to_raw_url(url) == "https://raw.githubusercontent.com/MojtabaChebil/BuchShop/main/backend/server.js"


def test_query_string_is_removed():
    assert to_raw_url("https://github.com/a/b/blob/main/x.py?plain=1#L3").endswith("/a/b/main/x.py")


def test_repo_url_without_file_is_rejected():
    with pytest.raises(GitHubError):
        to_raw_url("https://github.com/MojtabaChebil/BuchShop")


def test_guess_language():
    assert guess_language("src/App.tsx") == "typescript"
    assert guess_language("Main.java") == "java"
    assert guess_language("README.md") == ""


class FakeSession:
    def __init__(self, status=200, text="print(1)"):
        self.response = SimpleNamespace(status_code=status, text=text, content=text.encode())

    def get(self, url, timeout):
        self.url = url
        return self.response


def test_fetch_file_returns_code_and_language():
    session = FakeSession()
    code, lang = fetch_file("https://github.com/a/b/blob/main/app.py", session=session)
    assert code == "print(1)"
    assert lang == "python"
    assert session.url.startswith("https://raw.githubusercontent.com/")


def test_fetch_file_404():
    with pytest.raises(GitHubError, match="not found"):
        fetch_file("https://github.com/a/b/blob/main/app.py", session=FakeSession(status=404))
