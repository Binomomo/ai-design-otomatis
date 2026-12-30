# AAW v1.0 — AI Affiliate Workforce

Fashion & accessories affiliate content workflow starter for TikTok and Shopee.

## Current scope

This branch defines the eight worker roles, campaign contract, free-only AI budget policy, persistent SQLite token ledger, validation, and CI checks. It is not yet a deployed content-generation or publishing service.

## Daily operating limits

- Target: exactly 5 videos/day (initial pilot remains 1/day until integrations and QA are ready).
- AI text budget: 60,000 tokens/day, using Asia/Makassar calendar day.
- Mode: free-tier models only. Paid API fallback is disabled.
- Providers configured for free-tier use: Gemini, Groq, and OpenRouter. Before each call, the integration must explicitly identify the selected model as free; do not infer that every model from a provider is free.
- Reserve estimated tokens before requests; settle with actual input/output token counts after responses.
- If free provider quota or the daily token budget is exhausted, stop/defer the job. Never switch to a paid model automatically.
- Token ledger is stored in `aaw_usage.sqlite3`; keep this file on persistent storage in deployment.

## Local setup

```bash
cd aaw
python -m venv .venv
# activate the environment, then:
pip install -e ".[dev]"
python -m aaw.cli validate
python -m pytest
python -m aaw.cli usage
```

## Token ledger integration contract

Before an AI request, call `TokenLedger.reserve(provider, model, estimated_tokens, model_tier="free")`.
After the response, call `settle(reservation_id, input_tokens, output_tokens)`. If the request fails, call `cancel(reservation_id)`. Obtain token counts from the provider response usage metadata; do not guess. The reservation must conservatively cover input plus maximum output. Do not send a request if reservation fails.

The ledger is concurrency-safe for reservations using SQLite transactions. Actual usage above a reservation is recorded and raises a budget exception, preventing subsequent work; reserve a conservative estimate to avoid this condition.

## Publishing and safety

- Product claims, prices, discounts, materials, sizing, and claims must be supported by source data.
- Use product photos, logos, music, and footage only when usage rights permit.
- No fabricated testimonials, scarcity, discounts, or creator endorsements.
- Publish only through approved platform APIs and authorized scopes; otherwise create a manual handoff package.
- Keep credentials in encrypted deployment secrets, never in Git.
