# AAW v1.0 — AI Affiliate Workforce

Fashion & accessories affiliate content workflow starter for TikTok and Shopee.

## Current scope

This branch defines the eight worker roles, a 5-video daily target, free-only AI policy, SQLite token ledger, and provider adapters for Gemini, Groq, and OpenRouter. It is not yet a deployed content-generation or publishing service.

## Free-only AI setup

1. Verify the exact model is currently included in the provider's free tier for your account and region. Provider pricing, quotas, and model availability change.
2. Copy `.env.example` to `.env` locally (or configure deployment secrets). Set one provider's API key, exact model ID, and `AAW_<PROVIDER>_MODEL_TIER=free`.
3. Do not set a paid model to `free`. The tier flag is an operator assertion, not a live billing guarantee. This adapter does not have a reliable way to inspect your account billing entitlement.
4. Never commit API keys. No OpenAI or other paid-provider fallback is implemented.

Supported variables:
- `AAW_GEMINI_API_KEY`, `AAW_GEMINI_MODEL`, `AAW_GEMINI_MODEL_TIER`
- `AAW_GROQ_API_KEY`, `AAW_GROQ_MODEL`, `AAW_GROQ_MODEL_TIER`
- `AAW_OPENROUTER_API_KEY`, `AAW_OPENROUTER_MODEL`, `AAW_OPENROUTER_MODEL_TIER`

Only one selected provider is called per request. There is no automatic provider fallback. HTTP 402/403/429 is treated as a quota/permission stop and is not retried against a paid model.

## Daily token accounting

- Limit: 60,000 provider-reported input + output tokens per Asia/Makassar calendar day.
- Reserve a conservative estimate before the call.
- Settle against the provider's actual usage metadata.
- Usage is stored in `aaw_usage.sqlite3`.
- Check current usage with `python -m aaw.cli usage`.

Example:

```python
from aaw.providers import FreeAIClient
from aaw.usage import TokenLedger

ledger = TokenLedger("aaw_usage.sqlite3", daily_limit=60_000, timezone="Asia/Makassar")
client = FreeAIClient(ledger)
result = client.generate("groq", "Tulis skrip video fashion 20 detik.", max_output_tokens=700)
print(result.text)
print(ledger.report())
```

If a provider does not return token usage metadata, the request fails closed. If provider quota is exhausted, stop/defer the job; never auto-switch to a paid model.

## Local setup

```bash
cd aaw
python -m venv .venv
# activate the environment, then:
pip install -e ".[dev]"
python -m aaw.cli validate
python -m pytest -q
python -m aaw.cli usage
```

## Production readiness

The current adapter is a text API layer only. Product-source connectors, image generation, voice/video rendering, queue/deployment, TikTok authorization/publishing, and Shopee publishing integration remain separate work. Start with a 1-video pilot before enabling the 5/day target. Publishing requires approved APIs and authorized scopes; otherwise produce a manual handoff package.
