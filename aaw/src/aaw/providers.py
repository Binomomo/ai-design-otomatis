"""Minimal text-generation adapters with fail-closed free-tier and token-budget guards.

Model free-tier eligibility is an operator-supplied assertion that must be checked
against the provider's current pricing/quota page before configuration. Providers
can change model access and free quotas at any time.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

from aaw.usage import TokenLedger, require_free_provider


class ProviderQuotaExceeded(RuntimeError):
    """Provider rejected a request because its account/model quota was exhausted."""


class ProviderRequestError(RuntimeError):
    pass


@dataclass(frozen=True)
class Generation:
    text: str
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


def _post_json(url: str, headers: dict[str, str], payload: dict[str, Any]) -> dict:
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={**headers, "Content-Type": "application/json", "User-Agent": "AAW-Affiliate-Workforce/0.1"}, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Read only structured provider diagnostics; never log request headers,
        # URLs, or credentials. Keep the message short and bounded.
        detail = ""
        try:
            response_body = exc.read().decode("utf-8", errors="replace")
            try:
                body = json.loads(response_body)
            except json.JSONDecodeError:
                body = None
            error = body.get("error", {}) if isinstance(body, dict) else {}
            if isinstance(error, dict):
                raw = error.get("message") or error.get("code") or error.get("type") or ""
            elif isinstance(error, str):
                raw = error
            else:
                raw = body.get("message", "") if isinstance(body, dict) else ""
            if not isinstance(raw, str) or not raw.strip():
                # Some gateways return plain text or HTML instead of JSON.
                raw = response_body
            if isinstance(raw, str) and raw.strip():
                detail = " " + " ".join(raw.split())[:240]
        except OSError:
            pass
        if exc.code in (402, 429):
            raise ProviderQuotaExceeded(
                f"Provider quota/billing restriction HTTP {exc.code}.{detail} No paid fallback will be attempted."
            ) from None
        if exc.code == 403:
            raise ProviderRequestError(
                f"Provider access denied HTTP 403.{detail} Check API key, project/org access, and model permissions."
            ) from None
        raise ProviderRequestError(f"Provider request failed with HTTP {exc.code}.{detail}") from None
    except urllib.error.URLError as exc:
        raise ProviderRequestError(f"Provider connection failed: {exc.reason}") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ProviderRequestError("Provider returned an invalid JSON response.") from None


class FreeAIClient:
    """Call one explicitly configured free-tier model; never auto-fallback."""

    def __init__(self, ledger: TokenLedger):
        self.ledger = ledger

    def generate(self, provider: str, prompt: str, max_output_tokens: int = 1200) -> Generation:
        provider = provider.lower().strip()
        if provider not in {"gemini", "groq", "openrouter"}:
            raise ProviderRequestError("Unsupported provider; paid or unknown providers are blocked.")

        prefix = provider.upper()
        model = os.getenv(f"AAW_{prefix}_MODEL", "").strip()
        tier = os.getenv(f"AAW_{prefix}_MODEL_TIER", "").strip().lower()
        api_key = os.getenv(f"AAW_{prefix}_API_KEY", "").strip()
        if not model or tier != "free":
            require_free_provider(provider, tier or "unverified")
        if not api_key:
            raise ProviderRequestError(f"Missing {prefix} API key in environment.")
        if max_output_tokens < 1:
            raise ValueError("max_output_tokens must be positive")

        # Conservative character-based reservation. Provider-reported usage is
        # authoritative at settlement; this estimate is not a tokenizer.
        estimate = max(1, (len(prompt) + 2) // 3) + max_output_tokens
        reservation = self.ledger.reserve(provider, model, estimate, model_tier=tier)
        try:
            if provider == "gemini":
                result = self._gemini(api_key, model, prompt, max_output_tokens)
            else:
                base = ("https://api.groq.com/openai/v1/chat/completions"
                        if provider == "groq" else
                        "https://openrouter.ai/api/v1/chat/completions")
                result = self._openai_compatible(base, api_key, model, prompt, max_output_tokens)
            text, input_tokens, output_tokens = result
            total = self.ledger.settle(reservation, input_tokens, output_tokens)
            return Generation(text, provider, model, input_tokens, output_tokens, total)
        except Exception:
            # settle removes a reservation; cancel is harmless if it was already settled.
            self.ledger.cancel(reservation)
            raise

    @staticmethod
    def _gemini(key: str, model: str, prompt: str, max_output: int):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        data = _post_json(url, {}, {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": max_output}
        })
        try:
            text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
            usage = data["usageMetadata"]
            input_tokens = int(usage["promptTokenCount"])
            output_tokens = int(usage["candidatesTokenCount"])
            return text, input_tokens, output_tokens
        except (KeyError, IndexError, TypeError, ValueError):
            raise ProviderRequestError("Gemini response omitted text or token usage metadata.") from None

    @staticmethod
    def _openai_compatible(url: str, key: str, model: str, prompt: str, max_output: int):
        data = _post_json(url, {"Authorization": f"Bearer {key}"}, {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_output,
            "stream": False
        })
        try:
            text = data["choices"][0]["message"]["content"]
            usage = data["usage"]
            input_tokens = int(usage["prompt_tokens"])
            output_tokens = int(usage["completion_tokens"])
            if not isinstance(text, str):
                raise TypeError
            return text, input_tokens, output_tokens
        except (KeyError, IndexError, TypeError, ValueError):
            raise ProviderRequestError("Provider response omitted text or token usage metadata.") from None
