from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

@dataclass(frozen=True)
class LedgerPosting:
    account_id: str
    leg_type: str
    currency_iso: str
    amount_minor: int

def build_fx_conversion_postings(src_acct: str, dst_acct: str, src_ccy: str, dst_ccy: str, amt: int, rate: Decimal, spread_bps: int = 0) -> list[LedgerPosting]:
    dst_amt = int((Decimal(amt) * rate * (Decimal(10_000 - spread_bps) / Decimal(10_000))).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return [
        LedgerPosting(src_acct, "PRINCIPAL", src_ccy, -amt),
        LedgerPosting(f"fx_clearing:{src_ccy}", "FX_OFFSET", src_ccy, amt),
        LedgerPosting(f"fx_clearing:{dst_ccy}", "FX_OFFSET", dst_ccy, -dst_amt),
        LedgerPosting(dst_acct, "PRINCIPAL", dst_ccy, dst_amt),
    ]
