"""One-request-per-provider smoke test for configured free-tier AI APIs."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from aaw.providers import FreeAIClient
from aaw.usage import TokenLedger


def main() -> int:
    providers = ("gemini", "groq")
    missing = []
    for provider in providers:
        prefix = provider.upper()
        for suffix in ("API_KEY", "MODEL", "MODEL_TIER"):
            if not os.getenv(f"AAW_{prefix}_{suffix}", "").strip():
                missing.append(f"AAW_{prefix}_{suffix}")
    if missing:
        print("Configuration missing: " + ", ".join(missing))
        return 2

    # This temporary ledger limits this diagnostic run; production must use
    # persistent shared storage for a true cross-run daily budget.
    with tempfile.TemporaryDirectory(prefix="aaw-smoke-") as tmp:
        ledger = TokenLedger(Path(tmp) / "smoke.sqlite3", daily_limit=2_000)
        client = FreeAIClient(ledger)
        failed = False
        for provider in providers:
            model = os.getenv(f"AAW_{provider.upper()}_MODEL", "").strip()
            try:
                result = client.generate(
                    provider,
                    "Reply with exactly: AAW CONNECTION OK",
                    max_output_tokens=128,
                )
                print(
                    f"PASS provider={provider} model={model} "
                    f"input_tokens={result.input_tokens} "
                    f"output_tokens={result.output_tokens} total_tokens={result.total_tokens}"
                )
            except Exception as exc:
                # Provider adapter errors intentionally exclude credentials.
                print(f"FAIL provider={provider} model={model} error={type(exc).__name__}: {exc}")
                failed = True
        report = ledger.report()
        print(
            f"SMOKE_BUDGET used={report['used_tokens']} "
            f"reserved={report['reserved_tokens']} limit={report['daily_limit']}"
        )
        return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
