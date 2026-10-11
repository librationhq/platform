-- 0129_member_web_attempts.sql — FD1c: the attempt ledger behind reporting
-- without JavaScript (the native `/report` form, its per-attempt receipt).
--
-- THE NUMBER IS PROVISIONAL. STORE's migration takes 0129 if it lands
-- first; this file is then renamed 0130 at integration, which is a rename
-- plus two literals (the self-record below and its ALLOWED_WEAKENINGS key
-- in packages/spine/tests/test_migrations.py).
--
-- WHOSE. The body below `BEGIN;` is the Codex branch's unnumbered draft
-- `exchange/fd1c-native-reporting-20261005/member_web_attempts.sql` at
-- afb178b537779feb751dd827b3aa36538cd56d9c (140 lines, blob 57d5dab6508d),
-- byte for byte except this header, which replaces its five comment
-- lines, and the self-record row. Composed by maker 4855 (Claude Opus 5.5).
--
-- WHAT A ROW HOLDS. One row per attempt: ids, the issuing key id and
-- restore generation, a 32-byte keyed verifier of the attempt cookie, the
-- issuer's signature, policy and clock references and, once committed,
-- a keyed digest of the request and the report or queue id it produced.
-- No words of the report and no contact are stored here: the request is
-- held only as an HMAC commitment (D-022's refs-and-commitments law).
--
-- WHAT IT DOES NOT SUPPLY. No policy duration, login, password, real key
-- keeper, restore generation or cleanup schedule. The application binds a
-- fictional profile for a synthetic campus only (api/app.py); real
-- activation binds the approved ones.
--
-- Dependencies: 0001 current_tenant/tenants, 0004 reports composite key,
-- 0007 retention_clocks composite key, 0116 spine_app.
BEGIN;

CREATE TABLE spine.member_web_attempts (
    tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
    attempt_id uuid NOT NULL,
    protocol_version smallint NOT NULL DEFAULT 2 CHECK (protocol_version=2),
    binding_version smallint NOT NULL DEFAULT 1 CHECK (binding_version=1),
    key_id text NOT NULL CHECK (key_id ~ '^[A-Za-z0-9_.-]{1,64}$'),
    generation_id uuid NOT NULL,
    issuance_nonce text NOT NULL CHECK (issuance_nonce ~ '^[A-Za-z0-9_-]{43}$'),
    issued_at_canonical text NOT NULL CHECK (
        issued_at_canonical ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{6}Z$'),
    credential_verifier bytea NOT NULL CHECK (octet_length(credential_verifier)=32),
    issuance_signature bytea NOT NULL CHECK (octet_length(issuance_signature)=32),
    state text NOT NULL DEFAULT 'ISSUED' CHECK (state IN ('ISSUED','COMMITTED','CLOSED')),
    request_commitment bytea CHECK (octet_length(request_commitment)=32),
    initial_disposition text CHECK (initial_disposition IN ('admitted','queued')),
    committed_at timestamptz,
    initial_report_id uuid,
    origin_overflow_id uuid,
    current_report_id uuid,
    issued_policy_ref text NOT NULL CHECK (issued_policy_ref<>''),
    issued_policy_version text NOT NULL CHECK (issued_policy_version<>''),
    metadata_policy_ref text NOT NULL CHECK (metadata_policy_ref<>''),
    metadata_policy_version text NOT NULL CHECK (metadata_policy_version<>''),
    issued_clock_id uuid NOT NULL,
    metadata_clock_id uuid NOT NULL,
    source_policy_ref text CHECK (source_policy_ref<>''),
    source_policy_version text CHECK (source_policy_version<>''),
    source_clock_id uuid,
    PRIMARY KEY (tenant_id,attempt_id),
    FOREIGN KEY (tenant_id,initial_report_id) REFERENCES spine.reports(tenant_id,report_id),
    FOREIGN KEY (tenant_id,current_report_id) REFERENCES spine.reports(tenant_id,report_id),
    FOREIGN KEY (tenant_id,issued_clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id),
    FOREIGN KEY (tenant_id,metadata_clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id),
    FOREIGN KEY (tenant_id,source_clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id),
    -- A historical overflow ID must not prevent ordinary queue retirement.
    CHECK (
        (state='ISSUED' AND request_commitment IS NULL AND initial_disposition IS NULL
         AND committed_at IS NULL AND initial_report_id IS NULL AND origin_overflow_id IS NULL
         AND current_report_id IS NULL AND source_policy_ref IS NULL
         AND source_policy_version IS NULL AND source_clock_id IS NULL)
        OR
        (state IN ('COMMITTED','CLOSED') AND initial_disposition IS NOT NULL
         AND request_commitment IS NOT NULL
         AND committed_at IS NOT NULL AND source_policy_ref IS NOT NULL
         AND source_policy_version IS NOT NULL AND source_clock_id IS NOT NULL
         AND ((initial_disposition='admitted' AND initial_report_id IS NOT NULL
               AND origin_overflow_id IS NULL AND current_report_id IS NOT NULL
               AND current_report_id=initial_report_id)
              OR (initial_disposition='queued' AND initial_report_id IS NULL
                  AND origin_overflow_id IS NOT NULL)))
    )
);
CREATE UNIQUE INDEX member_web_attempt_origin
    ON spine.member_web_attempts(tenant_id,origin_overflow_id)
    WHERE origin_overflow_id IS NOT NULL;
CREATE INDEX member_web_attempt_issued
    ON spine.member_web_attempts(tenant_id,issued_clock_id) WHERE state='ISSUED';
CREATE INDEX member_web_attempt_cleanup
    ON spine.member_web_attempts(tenant_id,metadata_clock_id);

ALTER TABLE spine.member_web_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.member_web_attempts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.member_web_attempts
    USING (tenant_id=spine.current_tenant())
    WITH CHECK (tenant_id=spine.current_tenant());

CREATE FUNCTION spine.member_web_attempt_guard() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
    IF TG_OP='INSERT' THEN
        IF NEW.state<>'ISSUED' THEN
            RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='FD1C_ISSUANCE_ONLY';
        END IF;
    ELSE
        IF ROW(NEW.tenant_id,NEW.attempt_id,NEW.protocol_version,NEW.binding_version,
               NEW.key_id,NEW.generation_id,NEW.issuance_nonce,NEW.issued_at_canonical,
               NEW.credential_verifier,NEW.issuance_signature,NEW.issued_policy_ref,NEW.issued_policy_version,
               NEW.metadata_policy_ref,NEW.metadata_policy_version,
               NEW.issued_clock_id,NEW.metadata_clock_id)
           IS DISTINCT FROM
           ROW(OLD.tenant_id,OLD.attempt_id,OLD.protocol_version,OLD.binding_version,
               OLD.key_id,OLD.generation_id,OLD.issuance_nonce,OLD.issued_at_canonical,
               OLD.credential_verifier,OLD.issuance_signature,OLD.issued_policy_ref,OLD.issued_policy_version,
               OLD.metadata_policy_ref,OLD.metadata_policy_version,
               OLD.issued_clock_id,OLD.metadata_clock_id) THEN
            RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='FD1C_IMMUTABLE_CONTEXT';
        END IF;
        IF OLD.state IN ('COMMITTED','CLOSED') AND
            ROW(NEW.request_commitment,NEW.initial_disposition,NEW.committed_at,
                NEW.initial_report_id,NEW.origin_overflow_id)
            IS DISTINCT FROM
            ROW(OLD.request_commitment,OLD.initial_disposition,OLD.committed_at,
                OLD.initial_report_id,OLD.origin_overflow_id) THEN
            RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='FD1C_IMMUTABLE_OUTCOME';
        END IF;
        IF OLD.state='CLOSED' AND NEW IS DISTINCT FROM OLD THEN
            RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='FD1C_CLOSED';
        END IF;
        IF OLD.state='COMMITTED' AND NEW.state NOT IN ('COMMITTED','CLOSED') THEN
            RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='FD1C_NO_REISSUE';
        END IF;
        IF OLD.current_report_id IS NOT NULL AND
           NEW.current_report_id IS DISTINCT FROM OLD.current_report_id THEN
            RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='FD1C_IMMUTABLE_LINK';
        END IF;
    END IF;
    RETURN NEW;
END
$$;
CREATE TRIGGER member_web_attempt_immutable
    BEFORE INSERT OR UPDATE ON spine.member_web_attempts
    FOR EACH ROW EXECUTE FUNCTION spine.member_web_attempt_guard();
ALTER TABLE spine.member_web_attempts ENABLE ALWAYS TRIGGER member_web_attempt_immutable;

-- Undo broad table defaults for this new purpose, then name only its runtime
-- capabilities. The application cannot delete/retire clocks or attempt rows.
REVOKE ALL ON spine.member_web_attempts FROM PUBLIC,spine_app;
GRANT SELECT,INSERT,UPDATE ON spine.member_web_attempts TO spine_app;
REVOKE ALL ON FUNCTION spine.member_web_attempt_guard() FROM PUBLIC,spine_app;

-- Separately seated lifecycle principal; no LOGIN/password.
-- Its existing tenant context still faces FORCE RLS. Deployment binds the
-- cleanup scheduler and policy/erasure owner before enabling issuance.
-- Ruling 240 (2026-10-11) admits it as the ONE deleting principal, scoped to
-- this table: spine_app may SET ROLE into it for the cleanup transaction and
-- never inherits it, so spine_app itself still holds no DELETE (0116's rule).
CREATE ROLE spine_member_web_cleanup NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION;
GRANT spine_member_web_cleanup TO CURRENT_USER;
GRANT spine_member_web_cleanup TO spine_app WITH INHERIT FALSE, SET TRUE;
GRANT USAGE ON SCHEMA spine TO spine_member_web_cleanup;
GRANT SELECT,DELETE ON spine.member_web_attempts TO spine_member_web_cleanup;
GRANT UPDATE(state) ON spine.member_web_attempts TO spine_member_web_cleanup;
GRANT SELECT ON spine.retention_clocks TO spine_member_web_cleanup;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO spine_member_web_cleanup;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
