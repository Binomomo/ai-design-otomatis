# AAW v1.0 — AI Affiliate Workforce

A modular starter for producing 5–10 original fashion and accessories affiliate videos per day for TikTok and Shopee.

## Current scope

This branch adds a separate `aaw/` workspace without changing the existing product studio. It defines the eight worker roles, campaign contract, validation, and a safe CI workflow.

**This scaffold does not yet generate or publish content.** Provider credentials, product-source integrations, storage, platform approvals, and deployment must be configured before live production.

## Worker pipeline

1. Research Agent — collect product facts from approved sources.
2. Product Analyst — score relevance, evidence, commission data (if supplied), and content suitability.
3. Copywriter Agent — write Indonesian hooks, scripts, captions, and CTA.
4. Visual Agent — create scene/image prompts using authorized product assets.
5. Video Agent — render vertical 1080×1920 MP4 with FFmpeg.
6. QA Agent — check technical quality, claims, rights, and platform policy.
7. Publisher Agent — publish only through approved platform APIs and authorized account scopes; otherwise queue a manual handoff.
8. Analytics Agent — ingest available performance data and recommend experiments.

## Local setup

```bash
cd aaw
python -m venv .venv
# activate the environment, then:
pip install -e ".[dev]"
python -m aaw.cli validate
python -m pytest
```

## Configuration

- Edit `config/agents.yaml` for worker responsibilities and guardrails.
- Edit `config/pipeline.yaml` for daily volume, format, timezone, and publishing behavior.
- Copy `.env.example` to `.env` for local development. Never commit real credentials.
- Add production credentials as encrypted secrets in the deployment environment, not in Git.

## Safety and publishing

- Product facts, prices, discounts, materials, sizing, and claims must be supported by source data and refreshed before publication.
- Use product photos, logos, music, and footage only when usage rights permit.
- Do not fabricate testimonials, scarcity, discounts, product performance, or creator endorsements.
- TikTok publishing requires the relevant app review, scopes, and user authorization. Shopee publishing depends on the official capabilities available to the specific account/market. If no approved API is available, Publisher emits a ready-to-upload package instead of automating the app UI.
- Keep idempotency keys and publication records to prevent duplicate posts.
- AI-generated or materially altered content must receive any disclosure/label required by the destination platform and local law.

## Next implementation milestones

1. Add approved product-source connector and affiliate link mapping.
2. Add OpenAI text/image provider adapters and cost limits.
3. Add FFmpeg renderer, subtitle and voice-over adapters.
4. Add PostgreSQL job store and Redis queue.
5. Add TikTok authorization/publishing adapter and Shopee manual-handoff adapter.
6. Deploy workers and dashboard; then run a controlled 1-video pilot before increasing to 5–10/day.
