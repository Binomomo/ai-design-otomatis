"""Free-tier guardrails and a persistent daily token ledger (SQLite)."""
from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DEFAULT_LIMIT = 60_000
FREE_PROVIDERS = {"gemini", "groq", "openrouter"}


class BudgetExceeded(RuntimeError):
    pass


class PaidProviderBlocked(RuntimeError):
    pass


def require_free_provider(provider: str, model_tier: str, paid_api_fallback: bool = False) -> None:
    """Fail closed: callers must explicitly identify a free-tier model."""
    if paid_api_fallback or provider.lower() not in FREE_PROVIDERS or model_tier.lower() != "free":
        raise PaidProviderBlocked(
            f"Blocked provider/model {provider!r}: AAW is configured for verified free-tier models only."
        )


class TokenLedger:
    def __init__(self, database: str | Path = "aaw_usage.sqlite3",
                 daily_limit: int = DEFAULT_LIMIT, timezone: str = "Asia/Makassar"):
        if daily_limit <= 0:
            raise ValueError("daily_limit must be positive")
        self.database = str(database)
        self.daily_limit = daily_limit
        self.timezone = ZoneInfo(timezone)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS reservations (
                id TEXT PRIMARY KEY, day TEXT NOT NULL, reserved_tokens INTEGER NOT NULL,
                provider TEXT NOT NULL, model TEXT NOT NULL, created_at TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS usage (
                id TEXT PRIMARY KEY, day TEXT NOT NULL, provider TEXT NOT NULL,
                model TEXT NOT NULL, input_tokens INTEGER NOT NULL,
                output_tokens INTEGER NOT NULL, total_tokens INTEGER NOT NULL,
                created_at TEXT NOT NULL)""")

    def _connect(self):
        db = sqlite3.connect(self.database, timeout=30)
        db.execute("PRAGMA journal_mode=WAL")
        return db

    def _day(self):
        return datetime.now(self.timezone).date().isoformat()

    def reserve(self, provider: str, model: str, estimated_tokens: int,
                model_tier: str = "free") -> str:
        require_free_provider(provider, model_tier)
        if estimated_tokens <= 0:
            raise ValueError("estimated_tokens must be positive")
        day = self._day()
        now = datetime.now(self.timezone).isoformat()
        reservation_id = uuid.uuid4().hex
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            used = db.execute("SELECT COALESCE(SUM(total_tokens),0) FROM usage WHERE day=?",
                              (day,)).fetchone()[0]
            reserved = db.execute("SELECT COALESCE(SUM(reserved_tokens),0) FROM reservations WHERE day=?",
                                  (day,)).fetchone()[0]
            if used + reserved + estimated_tokens > self.daily_limit:
                raise BudgetExceeded(
                    f"Daily token budget would be exceeded: {used} used + {reserved} reserved + "
                    f"{estimated_tokens} requested > {self.daily_limit}."
                )
            db.execute("INSERT INTO reservations VALUES (?,?,?,?,?,?)",
                       (reservation_id, day, estimated_tokens, provider, model, now))
        return reservation_id

    def settle(self, reservation_id: str, input_tokens: int, output_tokens: int) -> int:
        if min(input_tokens, output_tokens) < 0:
            raise ValueError("token counts cannot be negative")
        total = input_tokens + output_tokens
        now = datetime.now(self.timezone).isoformat()
        over_limit = False
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT day,provider,model FROM reservations WHERE id=?",
                             (reservation_id,)).fetchone()
            if row is None:
                raise KeyError("Unknown or already settled reservation")
            day, provider, model = row
            used = db.execute("SELECT COALESCE(SUM(total_tokens),0) FROM usage WHERE day=?",
                              (day,)).fetchone()[0]
            db.execute("DELETE FROM reservations WHERE id=?", (reservation_id,))
            db.execute("INSERT INTO usage VALUES (?,?,?,?,?,?,?,?)",
                       (uuid.uuid4().hex, day, provider, model, input_tokens,
                        output_tokens, total, now))
            over_limit = used + total > self.daily_limit
        if over_limit:
            raise BudgetExceeded(
                "Actual provider usage exceeded the reservation and daily limit; usage was recorded and further work must stop."
            )
        return total

    def cancel(self, reservation_id: str) -> None:
        with self._connect() as db:
            db.execute("DELETE FROM reservations WHERE id=?", (reservation_id,))

    def report(self) -> dict:
        day = self._day()
        with self._connect() as db:
            used, calls = db.execute(
                "SELECT COALESCE(SUM(total_tokens),0), COUNT(*) FROM usage WHERE day=?", (day,)
            ).fetchone()
            reserved = db.execute(
                "SELECT COALESCE(SUM(reserved_tokens),0) FROM reservations WHERE day=?", (day,)
            ).fetchone()[0]
        return {"day": day, "used_tokens": used, "reserved_tokens": reserved,
                "remaining_tokens": max(0, self.daily_limit - used - reserved),
                "daily_limit": self.daily_limit, "calls": calls}
