-- 0130_the_render_is_a_capability.sql — J2 (witness 4936, P1-c): the
-- digest of the one-time token the member surface must carry to confirm
-- that the 911 guidance rendered. Written by maker 4944 (Claude Opus 5.5);
-- none of these sentences is the founder's.
--
-- NUMBERED 0130, AND IT MUST BE RENUMBERED AT INTEGRATION. `main` ends at
-- 0128 and two unlanded units already claim 0129. On a tree that carries
-- this file beside 0128 alone, `test_migrations`' gapless law is red until
-- the number is settled.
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
-- SPENT BY THE SEAL, NOT BY THIS COLUMN. The route refuses a token whose
-- card already carries `redirect.deflection_sealed`, so the column is
-- written once, by the report route right after intake commits, and is
-- never cleared. NULL means no token was ever issued — every report before
-- this migration, every non-web report, every report without a live
-- deflection — and then nothing can confirm a render for it.
BEGIN;

ALTER TABLE spine.reports ADD COLUMN render_token_digest bytea
    CONSTRAINT reports_render_token_digest_is_sha256
        CHECK (octet_length(render_token_digest) = 32);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0130', '(computed by the apply harness at apply time)');
COMMIT;
