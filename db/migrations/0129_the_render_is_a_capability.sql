-- 0129_the_render_is_a_capability.sql — J2 (witness 4936, P1-c): the
-- digest of the one-time token the member surface must carry to confirm
-- that the 911 guidance rendered. Written by maker 4944 (Claude Opus 5.5);
-- none of these sentences is the founder's.
--
-- Renumbered at integration, behind the two other unlanded units that also claim 0129.
--
-- WHY THIS COLUMN. `POST /api/reports/{id}/deflection-rendered` sealed
-- "the reporter was shown the 911 guidance", and moved the hold to
-- `contact_attempted`, for anyone holding the report id, which the open
-- queue serves without a session (Q-13). The web report answer now hands
-- the submitting page a random token (256 bits) when its card carries a
-- live deflection, and only the token's SHA-256 is kept, on the report the
-- receipt names. Nothing already in the schema was an honest home:
-- `reports.provenance` is §5.0's {source, chain, time} and is sealed beside
-- `report.received`; any staged payload is sealed into the chain the export
-- proves; the card has no such column. The token itself is stored nowhere.
--
-- THE SEAL IS THE RECORD OF USE; NOTHING IS WIPED. The route checks the
-- token against this digest on every call; the same token again answers
-- already_sealed, as a repeat always has. The column is written once, by
-- the report route right after intake commits, and is never cleared. NULL
-- means no token was ever issued — every report before this migration,
-- every non-web report, every report without a live deflection — and then
-- nothing can confirm a render for it.
--
-- WRITTEN ONCE, IN THE STORE AND NOT ONLY IN CODE (door 4954's A1).
-- `spine_app` holds table-level UPDATE on `spine.reports` (0116), so the
-- one-write rule above held only because no code path wrote the column a
-- second time. The trigger below makes the store refuse it: NULL may become
-- a digest once; a digest may never change and may never be cleared, by
-- any role. ENABLE ALWAYS, the house discipline (0005/0006), so the refusal
-- survives `session_replication_role = replica`; a plain CREATE FUNCTION,
-- never OR REPLACE (0103's rule: a replaceable body can hijack a guard).
BEGIN;

ALTER TABLE spine.reports ADD COLUMN render_token_digest bytea
    CONSTRAINT reports_render_token_digest_is_sha256
        CHECK (octet_length(render_token_digest) = 32);

CREATE FUNCTION spine.forbid_render_token_digest_change()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.render_token_digest IS NOT NULL
       AND NEW.render_token_digest IS DISTINCT FROM OLD.render_token_digest
    THEN
        RAISE EXCEPTION USING ERRCODE = '23514',
            CONSTRAINT = 'reports_render_token_digest_written_once',
            MESSAGE = format('report %s: its render token digest is written '
                'once and never changed or cleared - it is what the page '
                'that submitted the report holds the key to, and a second '
                'write would hand that key to someone else', OLD.report_id);
    END IF;
    RETURN NEW;
END
$$;

COMMENT ON FUNCTION spine.forbid_render_token_digest_change() IS
    'J2 (door 4954''s A1): spine.reports.render_token_digest is written '
    'once. NULL may become a digest (the report route does this right '
    'after intake); a digest may never change and may never be cleared, by '
    'any role, because the render route reads it as the only proof that the '
    'caller holds the token the submitting page was handed. Refused as '
    'reports_render_token_digest_written_once (SQLSTATE 23514).';

CREATE TRIGGER reports_render_token_digest_written_once
    BEFORE UPDATE ON spine.reports
    FOR EACH ROW
    EXECUTE FUNCTION spine.forbid_render_token_digest_change();
ALTER TABLE spine.reports
    ENABLE ALWAYS TRIGGER reports_render_token_digest_written_once;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');
COMMIT;
