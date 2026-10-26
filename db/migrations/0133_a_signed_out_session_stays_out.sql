-- 0133 — A SIGNED-OUT SESSION STAYS OUT (SR-1, maker 6620, 2026-10-26).
--
-- NUMBER PROVISIONAL: 0133 is the next number above main's highest (0132)
-- when this unit was cut; other unlanded units also carry an 0133, and the
-- landing re-keys whichever lands second.
--
-- WHAT THIS TABLE IS. Every operator session token now carries a session id
-- (`sid`, a uuid4 minted by `session.py::mint_token`). `POST
-- /api/console/session/logout` writes one row here for a verified token of
-- this campus, and the acting-plane guard (`session.py::_resolve_operator`)
-- refuses, inside the one seat read it already makes, any session whose id
-- has a row. A token copied before sign-out stops acting on its next request.
--
-- WHAT IT HOLDS. The campus, the session id, the token's own expiry and the
-- moment of sign-out. No operator id, no address, no user agent: nothing here
-- names a person. Rows are never updated or deleted, and nothing here purges
-- them; a row past `expires_at` is inert, because the token it names is
-- already refused by its expiry.
-- ponytail: one row per signed-out session, kept after it is inert; if the
-- table's size ever matters, a later migration purges rows past `expires_at`
-- (maker 6671, 2026-10-26).
--
-- ONE WRITER, ONE READER: `logout` inserts, `_resolve_operator` reads.
-- No GRANT: the `spine` schema's default privileges (0116) apply.
BEGIN;

CREATE TABLE spine.operator_session_revocations (
    tenant_id  uuid        NOT NULL REFERENCES spine.tenants (tenant_id),
    session_id uuid        NOT NULL,
    expires_at timestamptz NOT NULL,
    revoked_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, session_id)
);

ALTER TABLE spine.operator_session_revocations ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.operator_session_revocations FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.operator_session_revocations
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- INSERT-ONLY, by the house refusal function: 0005 created
-- `spine.forbid_release_mutation()`, 0007 replaced its body, and this table
-- reuses it as 0006's approvals do, rather than writing a second function.
-- A refused UPDATE, DELETE or TRUNCATE here raises that function's one
-- message, which is shared with every table that reuses it and does not name
-- this one (re-worded by maker 6671, 2026-10-26).
CREATE TRIGGER operator_session_revocations_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.operator_session_revocations
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.operator_session_revocations
    ENABLE ALWAYS TRIGGER operator_session_revocations_insert_only;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0133', '(computed by the apply harness at apply time)');

COMMIT;
