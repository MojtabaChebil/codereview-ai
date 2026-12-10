"""LLM providers with an OpenAI-compatible API.

Groq and Google Gemini offer free tiers, so the app can be tried without paying.
Free tiers and model names change – check the provider's docs if a model is not found.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str | None  # None = default OpenAI endpoint
    default_model: str
    secret_name: str  # name of the key in .streamlit/secrets.toml / env
    key_url: str  # where to create a key


PROVIDERS = {
    "gemini": Provider(
        name="Google Gemini (free tier)",
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        default_model="gemini-3.6-flash",
        secret_name="GEMINI_API_KEY",
        key_url="https://aistudio.google.com/apikey",
    ),
    "groq": Provider(
        name="Groq (free tier)",
        base_url="https://api.groq.com/openai/v1",
        default_model="llama-3.3-70b-versatile",
        secret_name="GROQ_API_KEY",
        key_url="https://console.groq.com/keys",
    ),
    "openai": Provider(
        name="OpenAI",
        base_url=None,
        default_model="gpt-4o-mini",
        secret_name="OPENAI_API_KEY",
        key_url="https://platform.openai.com/api-keys",
    ),
}


def make_client(provider_id: str, api_key: str):
    from openai import OpenAI

    provider = PROVIDERS[provider_id]
    # Fail fast instead of waiting minutes when a provider is slow or rate-limited.
    return OpenAI(api_key=api_key, base_url=provider.base_url, timeout=60, max_retries=1)
