<div align="center">

# CodeReview AI

**Paste code or a GitHub file link and get a structured review from an LLM – every issue pinned to its line, with a score and an improved version.**

[![CI](https://github.com/MojtabaChebil/codereview-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/MojtabaChebil/codereview-ai/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://img.shields.io/badge/tests-30%20passing-34d399)

[**Live demo**](#) · [Portfolio](https://mojtabachebil.vercel.app) · [LinkedIn](https://www.linkedin.com/in/mojtaba-chebil-09996a18a/)

<img src="docs/screenshot-en.png" alt="CodeReview AI screenshot" width="900">

</div>

## What it does

- a **score** from 0 to 10
- **issues** sorted by severity (critical → info), each with an explanation and a fix
- your **code, annotated**: every issue is shown directly below its line
- an **improved version** of the code and a **Markdown export**

Works with **Gemini** and **Groq** (free tiers) or **OpenAI**, in English or German. Without an API key the app runs in **demo mode**.

## How it works

```mermaid
flowchart LR
    A[Code or GitHub URL] --> B[Prompt with<br/>numbered lines]
    B --> C[LLM<br/>Gemini · Groq · OpenAI]
    C --> D[Validate with Pydantic]
    D --> E[Annotated review]
```

- The code gets **line numbers**, so the model can point to exact lines.
- **Pydantic** validates the JSON answer and fixes common LLM mistakes (e.g. `"High"` → `major`).
- The LLM client is injected, so all tests run **without real API calls**.
- With the server's key, each visitor gets **5 reviews per hour**.

## Tech stack

Python 3.12 · Streamlit · OpenAI Python SDK · Pydantic v2 · pytest (30 tests) · Ruff · GitHub Actions

## Run it locally

```bash
git clone https://github.com/MojtabaChebil/codereview-ai.git
cd codereview-ai
python -m venv .venv
.venv\Scripts\activate          # macOS / Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
streamlit run app.py
```

Open http://localhost:8501 and click **Load example code**. To use a real model, add a free key from [Google AI Studio](https://aistudio.google.com/apikey) to `.streamlit/secrets.toml` (see `secrets.toml.example`) or paste it under *AI settings*.

```bash
pytest -q        # tests
ruff check .     # linting
```

---

**Deutsch:** CodeReview AI prüft Code mit einem LLM und zeigt eine Bewertung, nach Schwere sortierte Probleme direkt an der jeweiligen Zeile, Lösungsvorschläge und eine verbesserte Version des Codes.

<div align="center">

Built by **Mojtaba Chebil** · [Portfolio](https://mojtabachebil.vercel.app) · [GitHub](https://github.com/MojtabaChebil) · MIT License

</div>
