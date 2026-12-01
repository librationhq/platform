-- 0153_a_refused_person_is_told_by_who.sql — issue 844, third round: the
-- last-inch sweep tells a named human WHO it refused, not how many. The number
-- is the next free one on this change's base; it is re-keyed at the landing if
-- another migration lands first (the lander renames this file and its ledger
-- and changes the schema_migrations row below; nothing else names the number).
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.last_inch_refusal_salts: one random 32-byte salt per (campus,
--       notice) the sweep has refused. A refusal's seal commits to each person
--       it names as HMAC-SHA256 under this salt (`notify/restore_reach.py`),
--       so two seals of the same person on the same notice carry the same
--       commitment and a person on another notice another one, while the
--       sealed record holds no member reference. The salt is never sealed,
--       logged, paged, served, returned or exported: only the sweep writes and
--       reads it, under its card and notice lock.
--   (2) the guard: a salt is written once; a row is never updated, deleted or
--       truncated.
-- No literal is added, no existing row, column or constraint is changed, and
-- no privilege is given: spine_app reaches the table through 0116's default
-- privileges. Nothing erases a salt yet (a stated limit of issue 844's cure).

BEGIN;

-- (1)
CREATE TABLE spine.last_inch_refusal_salts (
    tenant_id  uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    notice_id  uuid NOT NULL,
    salt       bytea NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT last_inch_refusal_salt_is_its_notices PRIMARY KEY
        (tenant_id, notice_id),
    CONSTRAINT last_inch_refusal_salt_names_its_notice FOREIGN KEY
        (tenant_id, notice_id)
        REFERENCES spine.notices (tenant_id, notice_id),
    CONSTRAINT last_inch_refusal_salt_is_32_bytes CHECK (
        octet_length(salt) = 32)
);

COMMENT ON TABLE spine.last_inch_refusal_salts IS
    'One random salt per notice the last-inch sweep refused (issue 844): the '
    'key of the commitments a refusal''s seal carries for the people it names, '
    'so the record can tell a new person from one already told without '
    'holding a member reference. Read and written by the sweep alone; never '
    'sealed, served or exported.';

ALTER TABLE spine.last_inch_refusal_salts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.last_inch_refusal_salts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.last_inch_refusal_salts
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (2)
CREATE FUNCTION spine.a_last_inch_refusal_salt_is_kept()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        RETURN NEW;
    END IF;
    RAISE EXCEPTION USING ERRCODE = 'check_violation',
        MESSAGE = 'a refused notice''s salt is written once and kept: '
                  'changing or removing it would unbind the commitments '
                  'its seals carry (issue 844)';
END $$;

CREATE TRIGGER a_last_inch_refusal_salt_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.last_inch_refusal_salts
    FOR EACH ROW EXECUTE FUNCTION spine.a_last_inch_refusal_salt_is_kept();
ALTER TABLE spine.last_inch_refusal_salts
    ENABLE ALWAYS TRIGGER a_last_inch_refusal_salt_is_kept;
CREATE TRIGGER a_last_inch_refusal_salt_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.last_inch_refusal_salts
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_last_inch_refusal_salt_is_kept();
ALTER TABLE spine.last_inch_refusal_salts
    ENABLE ALWAYS TRIGGER a_last_inch_refusal_salt_is_kept_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
