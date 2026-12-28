# AI Digital Product Factory

An offline-first starter factory that creates original, editable digital-product starter packs with Python's standard library. No paid AI API, token, or third-party runtime dependency is required.

## What it creates
- Personal budget planner (CSV + printable HTML)
- Habit tracker (CSV + printable HTML)
- Social media content calendar (CSV + guide)
- Small-business client onboarding kit (checklist + questionnaire + guide)
- Product listing copy and a catalog index
- A ZIP bundle containing all products

These are useful starter templates, not market-demand guarantees. Review, customize, proofread, and verify commercial rights before selling. The current version does not generate AI artwork or call an AI model; that would require a local model on your own computer or an external service.

## Run locally
```bash
python -m factory.build
python -m unittest discover -s tests -v
```
Generated files appear in `dist/`.

## Run on GitHub
Open **Actions → Build digital products → Run workflow**. The workflow also runs on relevant pushes and uploads `digital-products-bundle` as a downloadable artifact.

## Free-tier notes
GitHub Actions has usage limits. This workflow is intentionally manual/on-push (no frequent schedule). Artifact storage and runtime are subject to GitHub plan limits. No marketplace publishing or PayPal payment integration is included: upload the reviewed ZIP to a seller platform yourself.

## Safety and quality
- No API keys or secrets required.
- Do not commit customer data, credentials, or copyrighted assets.
- Review every generated listing and template before publication.
