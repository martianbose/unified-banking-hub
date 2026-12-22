from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable

ALLOWED_TRANSITIONS = {
    "AUTHORIZED": {"SETTLED", "SETTLED_PARTIAL", "REVERSED", "FROZEN"},
    "SETTLED": {"REVERSED", "RECONCILE_REQUIRED"},
    "RECONCILE_REQUIRED": {"SETTLED", "REVERSED", "FROZEN"},
    "FROZEN": {"RECONCILE_REQUIRED"},
    "REVERSED": set(),
}

@dataclass(frozen=True)
class SigningKey:
    key_id: str
    valid_from: datetime
    valid_until: datetime
    retired: bool = False

class KeyRing:
    def __init__(self, keys: Iterable[SigningKey]) -> None:
        self._keys = {k.key_id: k for k in keys}
    def can_verify(self, key_id: str, at_time: datetime) -> bool:
        k = self._keys.get(key_id)
        return bool(k and not k.retired and k.valid_from <= at_time <= k.valid_until)

def validate_fx_quote(expires_at: datetime, now_utc: datetime, key_id: str, keyring: KeyRing, skew: int = 5) -> None:
    if not keyring.can_verify(key_id, now_utc):
        raise ValueError("INVALID_OR_EXPIRED_SIGNING_KEY")
    if (now_utc - timedelta(seconds=skew)) > expires_at:
        raise ValueError("FX_QUOTE_EXPIRED")

def apply_webhook_event(state: str, last_seq: int, seq: int, target: str) -> tuple[str, int, bool]:
    if seq <= last_seq:
        return state, last_seq, False
    if seq > last_seq + 1 and target == "SETTLED":
        return "RECONCILE_REQUIRED", seq, True
    return (target if target in ALLOWED_TRANSITIONS.get(state, set()) else "RECONCILE_REQUIRED"), seq, True

def check_tax_fixture_freshness(fixture: dict, as_of: datetime, warn_days: int = 30) -> list[str]:
    exp = datetime.fromisoformat(fixture["expires_at"]).astimezone(timezone.utc)
    now = as_of.astimezone(timezone.utc)
    if now > exp:
        raise RuntimeError(f"EXPIRED_TAX_FIXTURE:{fixture['policy_version']}")
    return [f"WARN_EXPIRING_SOON:{fixture['policy_version']}"] if exp - now <= timedelta(days=warn_days) else []

def verify_ledger_zero_sum(postings: list[tuple[str, int]]) -> None:
    totals: dict[str, int] = {}
    for ccy, amt in postings:
        totals[ccy] = totals.get(ccy, 0) + amt
    for ccy, total in totals.items():
        if total != 0:
            raise AssertionError(f"NON_ZERO_SUM_LEDGER:{ccy}:{total}")
