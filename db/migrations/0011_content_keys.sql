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
-- inside `intake_meta` places it under that discipline, and the key
-- never enters the chain.
--
-- **CORRECTED at the door: this file first claimed the wall is
-- inherited "BY CONSTRUCTION — no `spine.*` view may reference it —
-- which is worth more than a promise in a comment." That is FALSE.**
-- `CREATE VIEW spine.dedup_dashboard AS SELECT * FROM
-- intake_meta.content_keys;` succeeds with no obstacle, has no policy,
-- and runs as its superuser owner — a full RLS bypass that the
-- harness's own header already admits it cannot see ("a VIEW is
-- outside every check in this harness"; docketed). Schema membership
-- is NAMING, not enforcement. 0004 stated the wall as a discipline and
-- was right to; upgrading it to "by construction" was the over-claim.
--
-- WHY NO SALT, and why that is not laziness. A salted digest would
-- resist an attacker testing whether a GUESSABLE message was reported.
-- But that attacker needs read access to this table, and in every
-- grant this repo actually makes, the same reader reads
-- `spine.reports.content_text` — the PLAINTEXT — one schema over. The
-- digest is not the weak link, and a per-tenant salt would add a
-- key-management surface for no gain against the threat that exists.
-- Stated precisely rather than grandly: that is true of TODAY'S grants,
-- not by construction — the wall exists so the two reader sets CAN
-- differ. **And narrower still than that: `spine_app` is the APPLY
-- HARNESS's verification role. No migration creates any role or issues
-- any GRANT; the product has no application role yet, and the only
-- database role is the superuser that reads both schemas.** That is a
-- fixture's fact, and stating it as the product's was the same move
-- this paragraph was corrected for. Revisit when the product grows a
-- role of its own.
--   The one place that reasoning fails is AFTER a crypto-shred, where
--   the plaintext is destroyed and a surviving digest would be a
--   residue of shredded content.
--
--   **CORRECTED at the door.** This file first said the write path
--   alone made the clock "a REAL DELETION and not a column nobody
--   enforces". It did not: that DELETE runs only for `unverified`
--   NON-tripwire arrivals, so the sweep stopped for a tenant that went
--   quiet, a tenant whose traffic was verified-tier, and — worst — a
--   tenant whose traffic was all emergency-worded, which is a campus
--   IN AN EMERGENCY, when digests matter most. 300 expired digests of
--   members' words, still stored. The carve-out had silently disabled
--   the clock and nobody had named the coupling. What is true now,
--   corrected AGAIN at the next door: the write path DELETES NOTHING.
--   Scoping that DELETE to the key it was about to re-insert made it
--   enforce the clock for ZERO keys — "partial enforcement" was still
--   too generous a word — so it is gone, and an expired count is reset
--   by the upsert's own CASE instead. **Only the STANDING WORKER
--   deletes**, via `sweep_expired_keys`. **So
--   the clock is exactly as real as the worker — and nothing runs the
--   worker yet. That is docketed, and it is what this promise honestly
--   amounts to today.**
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
