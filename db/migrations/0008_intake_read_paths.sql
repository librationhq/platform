-- 0008_intake_read_paths.sql — the flood damper's own reads, indexed
-- (G-13; the round-1 door's docketed F12). Migration zero closed at
-- 0007; this is the first FORWARD migration.
--
-- WHY IT COULD NOT WAIT: §5.0 step 4's rate limit is a DENIAL-OF-SERVICE
-- defence, and until this file every read it makes was a sequential
-- scan. The admission check counted the tenant's recent `unverified`
-- reports by reading EVERY report ever written — on the arrival path,
-- twice per submission — and the drain sorted the tenant's whole queue
-- to claim one row. A defence whose own cost grows with the attack it
-- damps is not a defence; it is a second target. This is the one open
-- item that got worse with every report the system accepted.
--
-- WHY THE ENUM RIDES THE SAME FILE — the index does not work without
-- it. The queue is claimed in the LAW's order (W5-P2: tripwire-lexicon,
-- then LEP/low-confidence, then normal), which is NOT the text
-- collation's order — alphabetically 'lep_low_confidence' sorts FIRST
-- and 'tripwire_lexicon' LAST, so an emergency would be claimed last of
-- the three. The order was therefore carried in the query as
-- `array_position(<list>, priority)`, and no btree can serve an ORDER BY
-- on a function of a bound parameter: with the index alone the plan
-- stayed a full scan and a sort of the whole queue, per row claimed.
-- Declaring the domain as an ENUM puts the law's order IN THE TYPE —
-- where the CHECK that enumerated the same three values already lived —
-- so the ORDER BY becomes two plain columns, one ordinary btree serves
-- it, and the ordering law is stated once, in the schema, instead of
-- being re-supplied by every caller. The type IS the constraint: the
-- CHECK it replaces is dropped rather than left as a second statement
-- of the same closed set.
--
-- THE CEILING THIS DOES **NOT** CLOSE, named rather than implied: the
-- backlog-pressure read is `count(*)` over the tenant's queue, so it is
-- O(queue) however it is indexed. The index makes it a scan of narrow
-- index tuples instead of the heap — an honest improvement, not a fix.
-- A counter table would be a second source of truth that could disagree
-- with the record (the damper's own NO NEW STATE rule), so the O(queue)
-- read stands, and leg 4's queue-age alarm is what tells a human the
-- queue has reached a size worth revisiting it for.

BEGIN;

-- ── the claim order IS the domain (W5-P2) ──────────────────────────────────
CREATE TYPE spine.intake_priority AS ENUM (
    'tripwire_lexicon',    -- §5.1a's deterministic emergency floor fired
    'lep_low_confidence',  -- the LEP/low-confidence-language floor (§5.1)
    'normal'
);

ALTER TABLE spine.intake_overflow ALTER COLUMN priority DROP DEFAULT;
ALTER TABLE spine.intake_overflow
    DROP CONSTRAINT intake_overflow_priority_check;
ALTER TABLE spine.intake_overflow ALTER COLUMN priority
    TYPE spine.intake_priority USING priority::spine.intake_priority;
ALTER TABLE spine.intake_overflow ALTER COLUMN priority
    SET DEFAULT 'normal';

-- ── the drain's claim: tenant → law order → oldest first ───────────────────
CREATE INDEX intake_overflow_claim
    ON spine.intake_overflow (tenant_id, priority, enqueued_at);

-- ── the admission window count (tenant × channel × tier × window — the
--    limiter's own structural axis, and never a person) ──────────────────────
CREATE INDEX reports_admission_window
    ON spine.reports (tenant_id, source_channel, verification_tier, received_at);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0008', '(computed by the apply harness at apply time)');

COMMIT;
