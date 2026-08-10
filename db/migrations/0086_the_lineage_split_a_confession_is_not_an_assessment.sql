-- 0086 — THE LINEAGE SPLIT: a confession and an assessment are two
-- different answers to two different questions, and "newest" had stopped
-- being able to tell them apart.
--
-- **THE DEFECT IS DOOR-PROVEN AND NEEDS NO CONCURRENCY.** C1a
-- (`notify/confession.py`) seals the harmed people into
-- `spine.impact_snapshots` — the FIRST thing in this system to put a
-- SECOND snapshot on one card. Every "the card's newest snapshot" read
-- in the repo was written when a card had exactly one lineage, so each
-- of them now reads across the two:
--
--   * **P1-1 — the ordinary notice binds the confession.** Draft an
--     ordinary notice, mint a confession, then approve the ordinary
--     notice: `record_approval` derives the card's newest snapshot,
--     which is now the CONFESSION. The approver is shown the harmed
--     handful while the notice's audience is the whole building, the
--     send worker's count belt balances (it compares the signed
--     snapshot to itself), and the dispatch fence PASSES because newest
--     still equals signed. The people the notice was for are never
--     reached, and the sealed record says a named human approved it.
--   * **P1-2 — the lawful confession is stranded forever.** A confession
--     approved against its own snapshot is bound to it immutably; the
--     moment ANY ordinary reassessment seals on that card, newest moves
--     and the fence's signed-snapshot leg can never match again. The
--     one notice canon says must never wait (ARCHITECTURE.md:635-641)
--     becomes permanently undeliverable.
--
-- One defect, two read sites. The cure is a LINEAGE marker so every
-- newest-read asks for the newest of ITS OWN kind: an assessment binds
-- assessments, a confession binds confessions.
--
-- **WHY A COLUMN AND NOT A JOIN THROUGH THE CORRECTION EVENT.** The
-- fence's legs are ONE SQL statement that re-derives authorization from
-- its source tables (that is what makes it a fence and not
-- check-then-hope); a marker it can read as a column on the row it
-- already touches keeps that property. Walking to `spine.events` for
-- the classing would put the proof chain's fold inside the fence.
--
-- **`harm_correction` IS THE FOUNDER'S OWN RULED WORD**, not a coinage:
-- ARCHITECTURE.md:635 names the `harm_correction` re-notify, and
-- `notify/correction.py` has commanded since piece B that the re-notify
-- be classed exactly this.
--
-- **APPEND-ONLY, AND DEFAULT FALSE, SO NOTHING ALREADY SEALED MOVES.**
-- `spine.impact_snapshots` is INSERT-only under an `ENABLE ALWAYS`
-- trigger (0006) covering UPDATE, DELETE and TRUNCATE. DDL is lawful
-- here — that guard binds DML, and the apply harness re-witnesses the
-- rewrite refusal on a REAL row after this migration lands. Every
-- existing snapshot and every existing notice reads `false`, which is
-- exactly what it was: an ordinary assessment, an ordinary notice. No
-- behaviour changes for anything that existed before this line.
--
-- **THAT LAST SENTENCE IS TRUE ONLY BECAUSE OF WHERE WE ARE, AND THE
-- CONDITION BELONGS WITH IT.** It holds because NO PERSISTENT PRE-0086
-- STORE EXISTS — T0, ephemeral containers, every database in this repo
-- built from migration zero on each run. Where a pre-0086 row DID
-- survive, the backfill would not be free: a confession sealed before
-- this line has no marker to carry, so `DEFAULT false` would silently
-- re-class it as an ORDINARY assessment — and it would then be eligible
-- to be bound by an ordinary approval, which is P1-1 above, restored by
-- the very column that closes it. Nothing to backfill today; the day
-- there is, this column is a migration with a WHERE clause, not a
-- default.

BEGIN;

ALTER TABLE spine.impact_snapshots
    ADD COLUMN harm_correction boolean NOT NULL DEFAULT false;

COMMENT ON COLUMN spine.impact_snapshots.harm_correction IS
    'The LINEAGE this sealed audience belongs to. false = an ordinary '
    '§5.5 assessment (who is affected?); true = a confession''s audience '
    '(who did we harm?), minted by notify/confession.py from a human''s '
    'naming. Every "the card''s newest snapshot" read filters on it, so '
    'an assessment can never bind a confession''s audience and a '
    'confession is never stranded by an assessment sealing beside it.';

ALTER TABLE spine.notices
    ADD COLUMN harm_correction boolean NOT NULL DEFAULT false;

COMMENT ON COLUMN spine.notices.harm_correction IS
    'This notice IS the harm_correction re-notify (ARCHITECTURE.md:635-641). '
    'It selects the lineage the approval binds and the fence re-derives, '
    'and it carries the never-held/never-queued delivery into '
    'cascade.plan_channels FROM THE ROW rather than from a caller''s '
    'memory — the confession outranks the comfort feature, always.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0086', '(computed by the apply harness at apply time)');

COMMIT;
