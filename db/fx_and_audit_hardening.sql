CREATE INDEX IF NOT EXISTS idx_ledger_postings_entry_currency ON ledger_postings (journal_entry_id, currency_iso);
CREATE TABLE IF NOT EXISTS compliance_audit_log (
    audit_id BIGSERIAL PRIMARY KEY, entity_type TEXT NOT NULL, entity_id UUID NOT NULL,
    action TEXT NOT NULL, actor_id TEXT NOT NULL, payload_hash TEXT NOT NULL, recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE OR REPLACE FUNCTION fn_block_audit_mutation() RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'IMMUTABLE_AUDIT_LOG:%:%', TG_TABLE_NAME, TG_OP; END; $$;
DROP TRIGGER IF EXISTS trg_block_compliance_audit_mutation ON compliance_audit_log;
CREATE TRIGGER trg_block_compliance_audit_mutation BEFORE UPDATE OR DELETE ON compliance_audit_log
FOR EACH ROW EXECUTE FUNCTION fn_block_audit_mutation();
