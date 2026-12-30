import pytest

from aaw.usage import BudgetExceeded, PaidProviderBlocked, TokenLedger, require_free_provider


def test_free_provider_required():
    require_free_provider("gemini", "free")
    with pytest.raises(PaidProviderBlocked):
        require_free_provider("gemini", "paid")
    with pytest.raises(PaidProviderBlocked):
        require_free_provider("unknown", "free")


def test_daily_budget_reservation_and_usage(tmp_path):
    ledger = TokenLedger(tmp_path / "usage.sqlite3", daily_limit=100)
    reservation = ledger.reserve("groq", "free-model", 60)
    assert ledger.report()["reserved_tokens"] == 60
    assert ledger.settle(reservation, 20, 30) == 50
    report = ledger.report()
    assert report["used_tokens"] == 50
    assert report["remaining_tokens"] == 50


def test_budget_blocks_over_reservation(tmp_path):
    ledger = TokenLedger(tmp_path / "usage.sqlite3", daily_limit=100)
    ledger.reserve("gemini", "free-model", 80)
    with pytest.raises(BudgetExceeded):
        ledger.reserve("groq", "free-model", 21)
