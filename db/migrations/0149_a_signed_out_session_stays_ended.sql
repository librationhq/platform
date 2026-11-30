-- 0149_a_signed_out_session_stays_ended.sql — issue #602, first slice: an
-- operator's sign-out ends that session on the server, so a copy of its
-- token taken before sign-out is refused afterwards. The number is TAKEN AT
-- THE LANDING, in the migration order: 0149 is the next after 0148 (#909's
-- dispatch expiry). If another migration lands first this one is
-- renumbered: the lander re-keys this file's name, its schema_migrations
-- row below and its ledger file's name
-- (0149_a_signed_out_session_stays_ended.ledger.toml) together.
-- Everything else names it by its stem.
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.operator_session_ends: one row per ended session. Each session
--       token now carries a random session id (`sid`, `api/session.py`
--       `mint_token`); logout writes that id here, with the campus and the
--       token's own expiry, before it answers, and the session guard
--       refuses a token whose id has a row. It holds no operator id. The
--       key is (tenant_id, session_id): an end recorded under one campus
--       never stands in for, or blocks, an end on another.
--   (2) the guard, ENABLE ALWAYS (so replica mode does not turn it off): an
--       ended session stays ended, so a row is never updated, deleted or
--       truncated. Pruning rows past their expiry is a later decision that
--       needs its own grant.
-- No GRANT: spine_app reaches the table through 0116's default privileges
-- (SELECT, INSERT, UPDATE), and the guard refuses the UPDATE.
-- It changes no existing row, column, trigger, literal or index.

BEGIN;

-- (1)
CREATE TABLE spine.operator_session_ends (
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    session_id  uuid NOT NULL,
    valid_until timestamptz NOT NULL,
    PRIMARY KEY (tenant_id, session_id)
);

ALTER TABLE spine.operator_session_ends ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.operator_session_ends FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.operator_session_ends
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (2)
CREATE FUNCTION spine.an_ended_session_stays_ended()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION USING ERRCODE = 'check_violation',
        MESSAGE = 'an ended session stays ended: its record is not '
                  'rewritten or removed (issue #602)';
END $$;

CREATE TRIGGER an_ended_session_stays_ended
    BEFORE UPDATE OR DELETE ON spine.operator_session_ends
    FOR EACH ROW EXECUTE FUNCTION spine.an_ended_session_stays_ended();
ALTER TABLE spine.operator_session_ends
    ENABLE ALWAYS TRIGGER an_ended_session_stays_ended;
CREATE TRIGGER an_ended_session_stays_ended_by_truncate
    BEFORE TRUNCATE ON spine.operator_session_ends
    FOR EACH STATEMENT EXECUTE FUNCTION spine.an_ended_session_stays_ended();
ALTER TABLE spine.operator_session_ends
    ENABLE ALWAYS TRIGGER an_ended_session_stays_ended_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0149', '(computed by the apply harness at apply time)');

COMMIT;
