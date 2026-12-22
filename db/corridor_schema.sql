ALTER TABLE journal_entries
    ADD COLUMN fee_bearer TEXT NOT NULL DEFAULT 'SHA' CHECK (fee_bearer IN ('OUR','SHA','BEN')),
    ADD COLUMN expected_principal_minor BIGINT NOT NULL DEFAULT 0, ADD COLUMN travel_rule_verified BOOLEAN NOT NULL DEFAULT FALSE;
CREATE TABLE transfer_legs (
    leg_id UUID PRIMARY KEY, journal_entry_id UUID NOT NULL REFERENCES journal_entries(journal_entry_id),
    leg_order INT NOT NULL CHECK (leg_order > 0),
    leg_type TEXT NOT NULL CHECK (leg_type IN ('INBOUND_LEG','FX_CONVERSION_LEG','CORRESPONDENT_LEG','OUTBOUND_LEG','INTERMEDIARY_FEE','VARIANCE_HOLD','REVERSAL')),
    rail TEXT NOT NULL, currency_iso CHAR(3) NOT NULL, amount_minor BIGINT NOT NULL,
    return_reason_code TEXT CHECK (return_reason_code IN ('AC04','AM04','PENDING_COMPLIANCE_HOLD')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), UNIQUE (journal_entry_id, leg_order)
);
CREATE TABLE sanctions_checks (
    check_id UUID PRIMARY KEY, journal_entry_id UUID NOT NULL REFERENCES journal_entries(journal_entry_id),
    provider_status TEXT NOT NULL CHECK (provider_status IN ('CLEARED','HOLD','REJECTED')),
    travel_rule_hash TEXT NOT NULL, checked_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
