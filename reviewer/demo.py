"""Example code and a pre-computed review, used when no API key is set."""

from .schema import Review

SAMPLE_CODE = """import sqlite3

def get_user(username):
    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    user = cursor.fetchone()
    return user

def average(numbers):
    total = 0
    for n in numbers:
        total = total + n
    return total / len(numbers)

def read_config(path):
    f = open(path)
    data = f.read()
    return eval(data)
"""

_IMPROVED = """import ast
import sqlite3
from contextlib import closing


def get_user(username: str):
    with closing(sqlite3.connect("app.db")) as conn:
        cursor = conn.execute("SELECT * FROM users WHERE username = ?", (username,))
        return cursor.fetchone()


def average(numbers: list[float]) -> float:
    if not numbers:
        raise ValueError("numbers must not be empty")
    return sum(numbers) / len(numbers)


def read_config(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return ast.literal_eval(f.read())
"""

_TEXT = {
    "en": {
        "summary": "The code is short and easy to follow, but it has a serious security problem: user input is put directly into an SQL query, and the config is loaded with eval(). Database connections and files are also never closed.",
        "strengths": ["Small functions with clear names", "Simple logic that is easy to test"],
        "issues": [
            (
                "SQL injection in get_user",
                "critical",
                "security",
                6,
                "The username is concatenated into the SQL string, so input like ' OR '1'='1 returns other users' data.",
                'Use a parameterised query: conn.execute("... WHERE username = ?", (username,)).',
            ),
            (
                "eval() on file contents",
                "critical",
                "security",
                20,
                "eval() runs any Python code in the file, so a manipulated config file can execute arbitrary commands.",
                "Use ast.literal_eval() or a real format such as JSON/TOML.",
            ),
            (
                "Database connection is never closed",
                "major",
                "bug",
                4,
                "Each call opens a new SQLite connection and leaks it.",
                "Wrap the connection in a with-block (contextlib.closing).",
            ),
            (
                "Division by zero for an empty list",
                "major",
                "bug",
                15,
                "average([]) raises ZeroDivisionError without a clear message.",
                "Check for an empty list and raise a ValueError with a helpful message.",
            ),
            (
                "File handle is not closed",
                "minor",
                "best-practice",
                18,
                "open() without a with-block keeps the file open until garbage collection.",
                'Use with open(path, encoding="utf-8") as f:',
            ),
            (
                "Manual sum loop",
                "info",
                "readability",
                12,
                "The loop re-implements the built-in sum().",
                "Return sum(numbers) / len(numbers).",
            ),
        ],
    },
    "de": {
        "summary": "Der Code ist kurz und gut lesbar, hat aber ein ernstes Sicherheitsproblem: Benutzereingaben landen direkt in einer SQL-Abfrage, und die Konfiguration wird mit eval() geladen. Außerdem werden Datenbankverbindungen und Dateien nie geschlossen.",
        "strengths": ["Kleine Funktionen mit klaren Namen", "Einfache Logik, die gut testbar ist"],
        "issues": [
            (
                "SQL-Injection in get_user",
                "critical",
                "security",
                6,
                "Der Benutzername wird in den SQL-String eingefügt, sodass eine Eingabe wie ' OR '1'='1 Daten anderer Nutzer liefert.",
                'Eine parametrisierte Abfrage verwenden: conn.execute("... WHERE username = ?", (username,)).',
            ),
            (
                "eval() auf Dateiinhalt",
                "critical",
                "security",
                20,
                "eval() führt beliebigen Python-Code aus der Datei aus – eine manipulierte Konfiguration kann so Befehle ausführen.",
                "ast.literal_eval() oder ein echtes Format wie JSON/TOML verwenden.",
            ),
            (
                "Datenbankverbindung wird nie geschlossen",
                "major",
                "bug",
                4,
                "Jeder Aufruf öffnet eine neue SQLite-Verbindung und gibt sie nicht frei.",
                "Die Verbindung in einen with-Block (contextlib.closing) packen.",
            ),
            (
                "Division durch null bei leerer Liste",
                "major",
                "bug",
                15,
                "average([]) wirft einen ZeroDivisionError ohne verständliche Meldung.",
                "Auf eine leere Liste prüfen und einen ValueError mit klarer Meldung auslösen.",
            ),
            (
                "Datei wird nicht geschlossen",
                "minor",
                "best-practice",
                18,
                "open() ohne with-Block hält die Datei bis zur Garbage Collection offen.",
                'with open(path, encoding="utf-8") as f: verwenden.',
            ),
            (
                "Manuelle Summenschleife",
                "info",
                "readability",
                12,
                "Die Schleife baut die eingebaute Funktion sum() nach.",
                "sum(numbers) / len(numbers) zurückgeben.",
            ),
        ],
    },
}


def sample_review(lang: str = "en") -> Review:
    t = _TEXT.get(lang, _TEXT["en"])
    return Review(
        language="python",
        score=3,
        summary=t["summary"],
        strengths=t["strengths"],
        issues=[
            {"title": a, "severity": b, "category": c, "line": d, "explanation": e, "suggestion": f}
            for a, b, c, d, e, f in t["issues"]
        ],
        improved_code=_IMPROVED,
    )
