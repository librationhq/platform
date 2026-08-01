-- 0011_content_keys.sql — the short-clock key store for §5.0 step 4's
-- FIRST clause, and the last one unbuilt: "content-keyed throttles
-- apply (burst of near-duplicates → collapsed)". §18's examples table
-- classes it DISCERNMENT — ungated — and adds the property that shapes
-- this whole table: "content-keyed, **EXPIRES WITH THE BURST**".
--
-- WHY IT LIVES BEHIND THE SEQUESTRATION WALL, said honestly rather than
-- implied. §5.0 step 3's short-clock store is described in terms of
-- DEVICE LOCATION AND IP; a content digest is derived from content, not
-- metadata, so the law does not name this table. What the law DOES name
-- is the discipline this table needs, exactly: "used for verification
-- and DE-DUP ONLY, never joined to any view outside that purpose
-- (Data-Gov §3, structural not procedural)". Putting the key store
-- inside `intake_meta` inherits that wall by construction — no
-- `spine.*` view may reference it — which is worth more than a promise
-- in a comment. **The key never enters the chain.**
--
-- WHY NO SALT, and why that is not laziness. A salted digest would
-- resist an attacker testing whether a GUESSABLE message was reported.
-- But that attacker needs read access to this table, and the same
-- access reads `spine.reports.content_text` — the PLAINTEXT — one
-- schema over. The digest is not the weak link, and a per-tenant salt
-- would add a key-management surface for no gain against the threat
-- that actually exists.
--   The one place that reasoning fails is AFTER a crypto-shred, where
--   the plaintext is destroyed and a surviving digest would be a
--   residue of shredded content. So the clock here is a REAL DELETION
--   and not a column nobody enforces: `record_content_key` removes
--   expired rows on its own path, so the promise does not depend on a
--   sweeper that was never built.
--   (**Docketed, pre-existing and NOT fixed here:**
--   `intake_meta.report_meta.expires_at` has no such enforcement — its
--   short clock is a COLUMN, not a deletion. Same class, older table.)
--
-- ONE SOURCE OF TRUTH, learned the expensive way (0010's door): nothing
-- here is copied from anywhere. `content_key` is the only place the
-- digest lives, `seen_count` is derived by the upsert itself, and no
-- second column restates a fact another writer is responsible for
-- keeping true.

BEGIN;

CREATE TABLE intake_meta.content_keys (
    tenant_id      uuid NOT NULL,
    source_channel text NOT NULL,
    -- sha256 of the NORMALISED body. Never the content, never a
    -- reporter, never a report_id: this table cannot identify a person
    -- even to someone holding all of it.
    content_key    bytea NOT NULL,
    seen_count     integer NOT NULL DEFAULT 1,
    first_seen_at  timestamptz NOT NULL DEFAULT now(),
    expires_at     timestamptz NOT NULL,
    PRIMARY KEY (tenant_id, source_channel, content_key)
);

ALTER TABLE intake_meta.content_keys ENABLE ROW LEVEL SECURITY;
ALTER TABLE intake_meta.content_keys FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON intake_meta.content_keys
    USING (tenant_id = spine.current_tenant());

-- the expiry sweep's own read, so the short clock costs a seek and not
-- a scan of every burst the tenant has ever had.
CREATE INDEX content_keys_expiry
    ON intake_meta.content_keys (tenant_id, expires_at);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0011', '(computed by the apply harness at apply time)');

COMMIT;
