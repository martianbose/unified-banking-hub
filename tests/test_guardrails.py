import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import pytest
from src.fx_clearing import build_fx_conversion_postings
from src.hub_core import KeyRing, SigningKey, apply_webhook_event, check_tax_fixture_freshness, validate_fx_quote, verify_ledger_zero_sum

def test_guardrails():
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    ring = KeyRing([SigningKey("k1", now - timedelta(days=1), now + timedelta(hours=1))])
    validate_fx_quote(now + timedelta(seconds=10), now, "k1", ring)
    assert apply_webhook_event("AUTHORIZED", 1, 3, "SETTLED") == ("RECONCILE_REQUIRED", 3, True)
    fixture = json.loads(Path("tests/fixtures/tax/rrsp_2026.json").read_text())
    assert len(check_tax_fixture_freshness(fixture, datetime(2026, 12, 10, tzinfo=timezone.utc))) == 1
    postings = build_fx_conversion_postings("a", "b", "USD", "EUR", 100000, Decimal("0.92"), 25)
    verify_ledger_zero_sum([(p.currency_iso, p.amount_minor) for p in postings])
