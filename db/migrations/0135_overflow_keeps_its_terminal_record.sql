-- R160, 2026-09-30: terminalize and scrub, without runtime DELETE.
-- Provisional 0135: operator recovery reserves 0133 and native refusal 0134.
-- Reconcile the complete migration sequence before any application.
--
-- Existing drained_at is the one active/terminal discriminator, including
-- console.intake_backlog (0023). A transferred payload is the empty object,
-- not a second plaintext copy outside the report's retention machinery.
-- Existing unsanitized terminal rows cause validation to fail; this migration
-- does not erase historical data to manufacture a successful application.
--
-- The existing runtime privileges remain unchanged: spine_app cannot DELETE
-- records. The database owner still has its existing maintenance powers; this
-- unit grants no such operation or owner-hardening claim. Terminal fields
-- cannot be rewritten through ordinary UPDATE, including replica mode.
--
-- Three nonunique read indexes are replaced transactionally, retaining their
-- names, keys and law order while excluding terminal history. No uniqueness,
-- RLS, role, channel vocabulary or console projection is widened. These exact
-- DROP INDEX statements are enumerated in the migration checker, and the
-- new module and apply-harness probe witness their replacement predicates.

BEGIN;

ALTER TABLE spine.intake_overflow
    ADD CONSTRAINT intake_overflow_terminal_payload
    CHECK (drained_at IS NULL OR payload = '{}'::jsonb);

CREATE FUNCTION spine.intake_overflow_terminal_kept() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.drained_at IS NOT NULL AND
       ROW(NEW.overflow_id, NEW.tenant_id, NEW.payload, NEW.priority,
           NEW.enqueued_at, NEW.drained_at, NEW.not_before)
       IS DISTINCT FROM
       ROW(OLD.overflow_id, OLD.tenant_id, OLD.payload, OLD.priority,
           OLD.enqueued_at, OLD.drained_at, OLD.not_before) THEN
        RAISE EXCEPTION USING ERRCODE = '23514',
            CONSTRAINT = 'intake_overflow_terminal_kept',
            MESSAGE = 'intake_overflow_terminal_kept: a terminal queue record cannot be rewritten';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER intake_overflow_terminal_kept
    BEFORE UPDATE ON spine.intake_overflow
    FOR EACH ROW EXECUTE FUNCTION spine.intake_overflow_terminal_kept();
ALTER TABLE spine.intake_overflow
    ENABLE ALWAYS TRIGGER intake_overflow_terminal_kept;

DROP INDEX spine.intake_overflow_claim_by_channel;
CREATE INDEX intake_overflow_claim_by_channel ON spine.intake_overflow (
    tenant_id, source_channel,
    array_position(
        ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[], priority),
    enqueued_at) WHERE drained_at IS NULL;

DROP INDEX spine.intake_overflow_age;
CREATE INDEX intake_overflow_age
    ON spine.intake_overflow (tenant_id, enqueued_at)
    WHERE drained_at IS NULL;

DROP INDEX spine.intake_overflow_unchanneled;
CREATE INDEX intake_overflow_unchanneled
    ON spine.intake_overflow (tenant_id, enqueued_at)
    WHERE source_channel IS NULL AND drained_at IS NULL;

COMMENT ON COLUMN spine.intake_overflow.drained_at IS
    'R160: terminal transfer time, for a report/appeal or quarantine. '
    'Set with payload scrubbing in the same transaction as that transfer. '
    'NULL alone means active; the queue identity and original clock remain.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0135', '(computed by the apply harness at apply time)');

COMMIT;
