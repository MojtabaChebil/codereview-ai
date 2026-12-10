from reviewer.providers import PROVIDERS, make_client


def test_every_provider_is_complete():
    for provider in PROVIDERS.values():
        assert provider.default_model
        assert provider.secret_name.endswith("_API_KEY")
        assert provider.key_url.startswith("https://")


def test_make_client_uses_provider_base_url():
    client = make_client("groq", "test-key")
    assert str(client.base_url).startswith("https://api.groq.com/openai/v1")


def test_openai_uses_default_endpoint():
    client = make_client("openai", "test-key")
    assert "api.openai.com" in str(client.base_url)


def test_gemini_is_the_default_provider():
    assert list(PROVIDERS)[0] == "gemini"
