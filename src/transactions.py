from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from src.fx_clearing import LedgerPosting, build_fx_conversion_postings
from src.hub_core import ALLOWED_TRANSITIONS, KeyRing, validate_fx_quote, verify_ledger_zero_sum


@dataclass
class TransactionReceipt:
    journal_entry_id: str
    idempotency_key: str
    state: str
    rail: str
    postings: list[LedgerPosting]
    last_webhook_seq: int = 0
    metadata: dict[str, str] = field(default_factory=dict)


class TransactionEngine:
    def __init__(self) -> None:
        self._by_idempotency: dict[str, TransactionReceipt] = {}
        self._by_id: dict[str, TransactionReceipt] = {}

    def get(self, journal_entry_id: str) -> TransactionReceipt:
        return self._by_id[journal_entry_id]

    def submit_transfer(
        self,
        *,
        idempotency_key: str,
        source_account: str,
        dest_account: str,
        currency_iso: str,
        amount_minor: int,
        rail: str = "MOCK_ACH",
    ) -> TransactionReceipt:
        if idempotency_key in self._by_idempotency:
            return self._by_idempotency[idempotency_key]
        if amount_minor <= 0:
            raise ValueError("INVALID_AMOUNT")
        if source_account == dest_account:
            raise ValueError("SELF_TRANSFER_NOT_ALLOWED")

        postings = [
            LedgerPosting(source_account, "PRINCIPAL", currency_iso, -amount_minor),
            LedgerPosting(dest_account, "PRINCIPAL", currency_iso, amount_minor),
        ]
        verify_ledger_zero_sum([(p.currency_iso, p.amount_minor) for p in postings])

        receipt = TransactionReceipt(
            journal_entry_id=str(uuid4()),
            idempotency_key=idempotency_key,
            state="AUTHORIZED",
            rail=rail,
            postings=postings,
        )
        self._by_idempotency[idempotency_key] = receipt
        self._by_id[receipt.journal_entry_id] = receipt
        return receipt

    def submit_fx_transfer(
        self,
        *,
        idempotency_key: str,
        source_account: str,
        dest_account: str,
        source_currency: str,
        dest_currency: str,
        source_amount_minor: int,
        fx_rate: Decimal,
        expires_at: datetime,
        now_utc: datetime,
        key_id: str,
        keyring: KeyRing,
        spread_bps: int = 0,
        rail: str = "MOCK_SEPA",
    ) -> TransactionReceipt:
        if idempotency_key in self._by_idempotency:
            return self._by_idempotency[idempotency_key]
        if source_account == dest_account and source_currency == dest_currency:
            raise ValueError("SELF_TRANSFER_NOT_ALLOWED")

        validate_fx_quote(expires_at, now_utc, key_id, keyring)
        postings = build_fx_conversion_postings(
            source_account,
            dest_account,
            source_currency,
            dest_currency,
            source_amount_minor,
            fx_rate,
            spread_bps=spread_bps,
        )
        verify_ledger_zero_sum([(p.currency_iso, p.amount_minor) for p in postings])

        receipt = TransactionReceipt(
            journal_entry_id=str(uuid4()),
            idempotency_key=idempotency_key,
            state="AUTHORIZED",
            rail=rail,
            postings=postings,
            metadata={"fx_rate": str(fx_rate), "spread_bps": str(spread_bps)},
        )
        self._by_idempotency[idempotency_key] = receipt
        self._by_id[receipt.journal_entry_id] = receipt
        return receipt

    def settle(self, journal_entry_id: str, webhook_seq: int = 1) -> TransactionReceipt:
        receipt = self.get(journal_entry_id)
        if "SETTLED" not in ALLOWED_TRANSITIONS.get(receipt.state, set()):
            raise ValueError(f"INVALID_TRANSITION:{receipt.state}->SETTLED")
        if webhook_seq <= receipt.last_webhook_seq:
            return receipt
        receipt.state = "SETTLED"
        receipt.last_webhook_seq = webhook_seq
        return receipt

    def reverse(self, journal_entry_id: str, webhook_seq: int = 2) -> TransactionReceipt:
        receipt = self.get(journal_entry_id)
        if "REVERSED" not in ALLOWED_TRANSITIONS.get(receipt.state, set()):
            raise ValueError(f"INVALID_TRANSITION:{receipt.state}->REVERSED")
        reversal_postings = [
            LedgerPosting(p.account_id, "REVERSAL", p.currency_iso, -p.amount_minor)
            for p in receipt.postings
        ]
        verify_ledger_zero_sum([(p.currency_iso, p.amount_minor) for p in reversal_postings])
        receipt.postings.extend(reversal_postings)
        receipt.state = "REVERSED"
        receipt.last_webhook_seq = max(receipt.last_webhook_seq, webhook_seq)
        return receipt
