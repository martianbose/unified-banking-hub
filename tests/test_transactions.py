from datetime import datetime, timedelta, timezone
from decimal import Decimal
import pytest

from src.hub_core import KeyRing, SigningKey, verify_ledger_zero_sum
from src.transactions import TransactionEngine


def test_idempotent_transfer_and_settlement():
    engine = TransactionEngine()
    r1 = engine.submit_transfer(
        idempotency_key="tx-001",
        source_account="acct_src",
        dest_account="acct_dst",
        currency_iso="USD",
        amount_minor=25000,
    )
    r2 = engine.submit_transfer(
        idempotency_key="tx-001",
        source_account="acct_src",
        dest_account="acct_dst",
        currency_iso="USD",
        amount_minor=25000,
    )
    assert r1.journal_entry_id == r2.journal_entry_id
    settled = engine.settle(r1.journal_entry_id, webhook_seq=1)
    assert settled.state == "SETTLED"


def test_fx_transfer_and_reversal_balances_per_currency():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    ring = KeyRing([SigningKey("k1", now - timedelta(days=1), now + timedelta(hours=1))])
    engine = TransactionEngine()

    tx = engine.submit_fx_transfer(
        idempotency_key="fx-001",
        source_account="acct_usd",
        dest_account="acct_eur",
        source_currency="USD",
        dest_currency="EUR",
        source_amount_minor=100000,
        fx_rate=Decimal("0.92"),
        expires_at=now + timedelta(minutes=5),
        now_utc=now,
        key_id="k1",
        keyring=ring,
        spread_bps=25,
    )
    verify_ledger_zero_sum([(p.currency_iso, p.amount_minor) for p in tx.postings])

    reversed_tx = engine.reverse(tx.journal_entry_id, webhook_seq=2)
    assert reversed_tx.state == "REVERSED"
    verify_ledger_zero_sum([(p.currency_iso, p.amount_minor) for p in reversed_tx.postings])


def test_rejects_self_transfer():
    engine = TransactionEngine()
    with pytest.raises(ValueError, match="SELF_TRANSFER_NOT_ALLOWED"):
        engine.submit_transfer(
            idempotency_key="tx-bad",
            source_account="acct_same",
            dest_account="acct_same",
            currency_iso="USD",
            amount_minor=1000,
        )
