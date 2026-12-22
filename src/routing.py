from dataclasses import dataclass

@dataclass(frozen=True)
class CorridorQuote:
    route_id: str
    rail: str
    estimated_fee_minor: int
    fx_spread_bps: int
    sanctions_cleared: bool

def select_corridor(quotes: list[CorridorQuote]) -> CorridorQuote:
    ok = [q for q in quotes if q.sanctions_cleared]
    if not ok:
        raise PermissionError("NO_SANCTIONS_CLEARED_ROUTE")
    return min(ok, key=lambda q: (q.estimated_fee_minor + q.fx_spread_bps, q.route_id))
