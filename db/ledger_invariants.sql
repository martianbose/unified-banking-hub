CREATE OR REPLACE FUNCTION fn_check_journal_zero_sum() RETURNS TRIGGER LANGUAGE plpgsql AS $$
DECLARE v_entry UUID; v_ccy CHAR(3); v_sum BIGINT;
BEGIN
    v_entry := COALESCE(NEW.journal_entry_id, OLD.journal_entry_id);
    SELECT currency_iso, SUM(amount_minor) INTO v_ccy, v_sum FROM ledger_postings
     WHERE journal_entry_id = v_entry GROUP BY currency_iso HAVING SUM(amount_minor) <> 0 LIMIT 1;
    IF FOUND THEN RAISE EXCEPTION 'LEDGER_IMBALANCE:%:%:%', v_entry, v_ccy, v_sum; END IF;
    RETURN NULL;
END; $$;
DROP TRIGGER IF EXISTS trg_ledger_postings_zero_sum ON ledger_postings;
CREATE CONSTRAINT TRIGGER trg_ledger_postings_zero_sum AFTER INSERT OR UPDATE OR DELETE ON ledger_postings
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fn_check_journal_zero_sum();

CREATE OR REPLACE FUNCTION fn_block_settled_mutation() RETURNS TRIGGER LANGUAGE plpgsql AS $$
DECLARE v_state TEXT;
BEGIN
    SELECT state INTO v_state FROM journal_entries WHERE journal_entry_id = OLD.journal_entry_id;
    IF v_state IN ('SETTLED', 'REVERSED') THEN RAISE EXCEPTION 'IMMUTABLE_SETTLED_LEDGER:%', OLD.journal_entry_id; END IF;
    RETURN CASE WHEN TG_OP = 'DELETE' THEN OLD ELSE NEW END;
END; $$;
DROP TRIGGER IF EXISTS trg_block_settled_postings_mutation ON ledger_postings;
CREATE TRIGGER trg_block_settled_postings_mutation BEFORE UPDATE OR DELETE ON ledger_postings
FOR EACH ROW EXECUTE FUNCTION fn_block_settled_mutation();
