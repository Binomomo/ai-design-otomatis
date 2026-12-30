import json
import urllib.error

import pytest

from aaw.providers import FreeAIClient, ProviderQuotaExceeded, _post_json
from aaw.usage import TokenLedger


def test_provider_quota_error_never_falls_back(monkeypatch, tmp_path):
    import aaw.providers as providers

    def fail(*args, **kwargs):
        raise urllib.error.HTTPError("https://example.invalid", 429, "quota", {}, None)

    monkeypatch.setattr(providers.urllib.request, "urlopen", fail)
    with pytest.raises(ProviderQuotaExceeded):
        _post_json("https://example.invalid", {}, {})
    

def test_missing_or_unverified_model_is_blocked(monkeypatch, tmp_path):
    monkeypatch.delenv("AAW_GROQ_MODEL", raising=False)
    monkeypatch.setenv("AAW_GROQ_MODEL_TIER", "paid")
    monkeypatch.setenv("AAW_GROQ_API_KEY", "not-a-real-key")
    client = FreeAIClient(TokenLedger(tmp_path / "usage.sqlite3", daily_limit=1000))
    with pytest.raises(Exception):
        client.generate("groq", "hello", 20)
    assert client.ledger.report()["used_tokens"] == 0
    assert client.ledger.report()["reserved_tokens"] == 0


def test_openai_compatible_usage_parsing(monkeypatch):
    import aaw.providers as providers

    def fake(url, headers, payload):
        return {"choices": [{"message": {"content": "Hai"}}],
                "usage": {"prompt_tokens": 7, "completion_tokens": 3}}

    monkeypatch.setattr(providers, "_post_json", fake)
    assert providers.FreeAIClient._openai_compatible(
        "https://example.invalid", "secret", "free-model", "prompt", 20
    ) == ("Hai", 7, 3)
