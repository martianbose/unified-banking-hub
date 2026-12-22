from dataclasses import dataclass
from typing import Literal

FeeBearer = Literal["OUR", "SHA", "BEN"]
ReturnCode = Literal["AC04", "AM04", "PENDING_COMPLIANCE_HOLD"]

@dataclass(frozen=True)
class CurrencyLeg:
    leg_type: str
    currency_iso: str
    amount_minor: int
    return_reason_code: ReturnCode | None = None

@dataclass(frozen=True)
class SettlementPlan:
    status: str
    legs: list[CurrencyLeg]

def resolve_compliance_hold(resolution: Literal["RELEASE_HOLD", "RETURN_TO_SENDER"], ccy: str, amt: int) -> SettlementPlan:
    if resolution == "RELEASE_HOLD":
        return SettlementPlan("AUTHORIZED", [CurrencyLeg("VARIANCE_HOLD", ccy, -amt), CurrencyLeg("INBOUND_LEG", ccy, amt)])
    return SettlementPlan("REVERSED", [CurrencyLeg("VARIANCE_HOLD", ccy, -amt, "PENDING_COMPLIANCE_HOLD"), CurrencyLeg("REVERSAL", ccy, amt, "PENDING_COMPLIANCE_HOLD")])

def reconcile_incoming_wire(ccy: str, expected: int, received: int, fee: int, bearer: FeeBearer, cleared: bool, code: ReturnCode | None = None) -> SettlementPlan:
    if not cleared:
        return SettlementPlan("PENDING_COMPLIANCE_HOLD", [CurrencyLeg("VARIANCE_HOLD", ccy, received, "PENDING_COMPLIANCE_HOLD")])
    if code in {"AC04", "AM04"}:
        return SettlementPlan("RECONCILE_REQUIRED", [CurrencyLeg("INBOUND_LEG", ccy, received, code), CurrencyLeg("REVERSAL", ccy, -received, code)])
    diff = expected - received
    legs = [CurrencyLeg("INBOUND_LEG", ccy, received)]
    if diff == 0:
        return SettlementPlan("SETTLED", legs)
    if bearer == "BEN":
        return SettlementPlan("SETTLED", legs + [CurrencyLeg("INTERMEDIARY_FEE", ccy, -diff)])
    if bearer == "OUR":
        return SettlementPlan("RECONCILE_REQUIRED", legs + [CurrencyLeg("VARIANCE_HOLD", ccy, diff)])
    return SettlementPlan("SETTLED_PARTIAL" if fee and diff == fee else "RECONCILE_REQUIRED", legs + [CurrencyLeg("INTERMEDIARY_FEE" if fee and diff == fee else "VARIANCE_HOLD", ccy, -fee if fee and diff == fee else diff)])
