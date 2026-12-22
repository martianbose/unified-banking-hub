import os, pytest
from src.corridor_engine import reconcile_incoming_wire, resolve_compliance_hold

pytestmark = pytest.mark.skipif(not os.getenv("DATABASE_URL"), reason="DATABASE_URL not set")

def test_hold_exits():
    assert reconcile_incoming_wire("USD", 50000, 50000, 0, "SHA", True, "AC04").status == "RECONCILE_REQUIRED"
    assert resolve_compliance_hold("RELEASE_HOLD", "GBP", 25000).status == "AUTHORIZED"
