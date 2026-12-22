CREATE TABLE unified_users (
    global_user_id UUID PRIMARY KEY, residency_code TEXT NOT NULL, token_epoch BIGINT NOT NULL DEFAULT 1,
    status TEXT NOT NULL CHECK (status IN ('ACTIVE', 'FROZEN_SUSPECTED_COMPROMISE')), created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE fx_snapshots (
    quote_id UUID PRIMARY KEY, base_currency CHAR(3) NOT NULL, quote_currency CHAR(3) NOT NULL,
    fx_rate NUMERIC(18, 8) NOT NULL CHECK (fx_rate > 0), issued_at TIMESTAMPTZ NOT NULL, expires_at TIMESTAMPTZ NOT NULL,
    key_id TEXT NOT NULL, signature TEXT NOT NULL
);
CREATE TABLE journal_entries (
    journal_entry_id UUID PRIMARY KEY, idempotency_key TEXT NOT NULL UNIQUE,
    rail TEXT NOT NULL CHECK (rail IN ('MOCK_ACH', 'MOCK_SEPA', 'MOCK_FPS')), quote_id UUID REFERENCES fx_snapshots(quote_id),
    state TEXT NOT NULL CHECK (state IN ('PENDING_STEP_UP','COOLDOWN_HOLD','AUTHORIZED','SETTLED_PARTIAL','SETTLED','REVERSED','RECONCILE_REQUIRED','FROZEN')),
    last_webhook_seq BIGINT NOT NULL DEFAULT 0, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE ledger_postings (
    posting_id BIGSERIAL PRIMARY KEY, journal_entry_id UUID NOT NULL REFERENCES journal_entries(journal_entry_id),
    account_id TEXT NOT NULL, leg_type TEXT NOT NULL CHECK (leg_type IN ('PRINCIPAL','FX_OFFSET','WITHHOLDING','REVERSAL')),
    currency_iso CHAR(3) NOT NULL, amount_minor BIGINT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE approval_requests (
    approval_id UUID PRIMARY KEY, action_type TEXT NOT NULL, maker_id TEXT NOT NULL, checker_id TEXT,
    quarantined BOOLEAN NOT NULL DEFAULT FALSE, payload_hash TEXT NOT NULL,
    CHECK (checker_id IS NULL OR checker_id <> maker_id)
);
CREATE TABLE webhook_events (
    event_id TEXT PRIMARY KEY, journal_entry_id UUID NOT NULL REFERENCES journal_entries(journal_entry_id),
    sequence_num BIGINT NOT NULL, event_type TEXT NOT NULL, payload_json JSONB NOT NULL, received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
