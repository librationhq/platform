-- 0153_gate7_refusal_log.sql — Gate 7 (3_Engineering.md, section 0 and
-- section 7): append-only refusal log in code.
--
-- The number is the next free one on this change's base (logical slot 0165
-- per #564 Option A); it is re-keyed at landing if another migration lands
-- first (rename this file and its ledger and update schema_migrations below;
-- nothing else names the number).
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.refusal_log: permanent, strictly append-only record of every
--       Gate 7 refusal (who or what was refused, canonical subject_kind and
--       subject_ref, recorded reason, named human decided_by, UTC decided_at,
--       refusal_id, and tenant_id). Tenant-scoped with ENABLE and FORCE ROW
--       LEVEL SECURITY under the standard tenant_isolation policy so no
--       cross-campus read or write is possible under spine_app.
--   (2) Lookup index on (tenant_id, subject_kind, subject_ref).
--   (3) Strictly append-only guard function spine.a_refusal_record_is_kept()
--       attached as two ENABLE ALWAYS statement triggers refusing UPDATE,
--       DELETE, and TRUNCATE (even on an empty table and even under
--       session_replication_role = replica).
--
-- No existing table, column, constraint, trigger, literal, or index is
-- modified. No GRANT is written: spine_app reaches the table through 0116's
-- default privileges (SELECT/INSERT/UPDATE, never DELETE), and UPDATE is
-- refused unconditionally by the append-only trigger.

BEGIN;

-- (1)
CREATE TABLE spine.refusal_log (
    refusal_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    subject_kind  text NOT NULL,
    subject_ref   text NOT NULL,
    reason        text NOT NULL,
    decided_by    text NOT NULL,
    decided_at    timestamptz NOT NULL DEFAULT now(),
    recorded_at   timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT refusal_log_tenant_refusal UNIQUE (tenant_id, refusal_id),
    CONSTRAINT refusal_log_subject_kind_is_known CHECK (
        subject_kind IN ('tenant', 'customer', 'institution',
                         'government', 'domain', 'use_case')),
    -- two comparisons, never BETWEEN (test_hardener_names_its_catalogs)
    CONSTRAINT refusal_log_subject_ref_bounded CHECK (
        char_length(subject_ref) >= 1
        AND char_length(subject_ref) <= 256
        AND subject_ref = btrim(subject_ref)
        AND subject_ref ~ '[^[:space:]]'),
    CONSTRAINT refusal_log_tenant_subject_matches CHECK (
        subject_kind <> 'tenant' OR subject_ref = tenant_id::text),
    CONSTRAINT refusal_log_reason_present CHECK (
        char_length(reason) >= 1
        AND char_length(reason) <= 2000
        AND reason ~ '[^[:space:]]'),
    CONSTRAINT refusal_log_decided_by_present CHECK (
        char_length(decided_by) >= 1
        AND char_length(decided_by) <= 128
        AND decided_by ~ '[^[:space:]]'),
    CONSTRAINT refusal_log_instants_in_range CHECK (
        decided_at >= '2000-01-01Z' AND decided_at < '2100-01-01Z'
        AND recorded_at >= '2000-01-01Z' AND recorded_at < '2100-01-01Z')
);

COMMENT ON TABLE spine.refusal_log IS
    'Gate 7 append-only refusal log (3_Engineering.md, section 0 and section '
    '7): every recorded refusal of a tenant, customer, institution, '
    'government, domain, or use case is kept forever and drives the '
    'fail-closed hard-stop gate.';
COMMENT ON COLUMN spine.refusal_log.subject_ref IS
    'Canonicalized identifier of the refused subject (lowercase hyphenated '
    'UUID for tenant; NFKC case-folded normalized identifier for other kinds).';
COMMENT ON COLUMN spine.refusal_log.decided_by IS
    'Named accountable human who recorded the Gate 7 refusal decision.';

-- (2)
CREATE INDEX refusal_log_subject_lookup
    ON spine.refusal_log (tenant_id, subject_kind, subject_ref);

ALTER TABLE spine.refusal_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.refusal_log FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.refusal_log
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (3)
CREATE FUNCTION spine.a_refusal_record_is_kept()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    RAISE EXCEPTION USING ERRCODE = 'check_violation',
        MESSAGE = 'spine.refusal_log is append-only (Gate 7): a recorded '
                  'refusal is kept forever and cannot be updated, deleted, '
                  'or truncated';
END $$;

CREATE TRIGGER refusal_log_immutable
    BEFORE UPDATE OR DELETE ON spine.refusal_log
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_refusal_record_is_kept();
ALTER TABLE spine.refusal_log
    ENABLE ALWAYS TRIGGER refusal_log_immutable;

CREATE TRIGGER refusal_log_never_truncated
    BEFORE TRUNCATE ON spine.refusal_log
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_refusal_record_is_kept();
ALTER TABLE spine.refusal_log
    ENABLE ALWAYS TRIGGER refusal_log_never_truncated;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
