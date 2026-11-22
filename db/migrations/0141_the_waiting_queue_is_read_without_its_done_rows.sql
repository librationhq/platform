-- 0141 — THE WAITING QUEUE IS READ WITHOUT ITS DONE ROWS (issue #510,
-- founder ruling 160 of 2026-09-30).
--
-- NUMBER PROVISIONAL: 0141 is the next free number on main today
-- (0dbee0fa, after AP1's 0140). If another unit lands a 0141 first, this
-- file is re-keyed at landing: its file name, the `version` it records
-- below, and the number named in `packages/spine/tests/
-- test_overflow_mark_and_scrub.py` (`MIGRATION`) move together.
--
-- WHY. Ruling 160: "A drained queue row is marked done and the person's
-- words are removed from it in the same transaction. The runtime still
-- cannot delete any record." So a row that has left the queue STAYS in
-- `spine.intake_overflow`, marked `drained_at` and holding only its
-- channel word, until ruling 172's maintenance role removes old finished
-- rows (#516). Every reader of the queue reads a waiting row as
-- `drained_at IS NULL` (`intake/damper.py::ACTIVE`), and 0008/0010's
-- indexes are not partial on it, so each read on the ARRIVAL path walked
-- every done row the campus ever drained: measured by #510's checker as
-- a sequential scan of all 200,000 done rows for the claim, the backlog
-- count and the age read, and 45-52 ms for one submission. 0008's own
-- header names this class: a defence whose cost grows with what it has
-- handled is a second target.
--
-- WHAT. Two partial indexes, WHERE drained_at IS NULL, serving the three
-- statements:
--   · the CLAIM (`damper._CLAIM_SQL`): tenant → channel → the law's order
--     → oldest first, the expression of 0010's `intake_overflow_claim_by_
--     channel` exactly (the ARRAY literal is the law's order, pinned by
--     the module named above as 0010's is pinned by test_damper);
--   · the AGE (`damper.overflow_age_seconds`, and `console.intake_backlog`'s
--     clock): tenant → enqueued_at, so min(enqueued_at) is one index step;
--   · the BACKLOG count (`damper._BACKLOG_COUNT_SQL`): needs only a
--     tenant-leading index whose predicate is the same `drained_at IS
--     NULL`; the AGE index serves it, as 0008's age index served the old
--     count. No third index.
-- They are NAMED FRESH, never `IF NOT EXISTS` over a name an earlier file
-- gave a different definition. 0008/0010's indexes stay: they are what
-- `db/apply_harness.py` asserts by name, and a read without the
-- predicate (an owner's census of every row) still has them.
--
-- WHAT IT COSTS. Two more indexes on the queue's write path; a done row
-- leaves both when it is marked (the UPDATE that marks it changes the
-- predicate). CREATE INDEX runs inside this file's transaction
-- (CONCURRENTLY cannot), so writes to the queue wait while each builds:
-- nothing is deployed and every row is fictional (0008's DEFERRED note
-- says when that stops being acceptable).
--
-- This file adds two indexes, their comments and its own row in
-- spine.schema_migrations, and nothing else.

BEGIN;

CREATE INDEX intake_overflow_waiting_claim_by_channel
    ON spine.intake_overflow (
        tenant_id,
        source_channel,
        array_position(
            ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[],
            priority),
        enqueued_at)
    WHERE drained_at IS NULL;

CREATE INDEX intake_overflow_waiting_age
    ON spine.intake_overflow (tenant_id, enqueued_at)
    WHERE drained_at IS NULL;

COMMENT ON INDEX spine.intake_overflow_waiting_claim_by_channel IS
    '#510 (ruling 160): the drain claim over WAITING rows only; done rows '
    'stay in the table, marked, until maintenance removes them (#516).';
COMMENT ON INDEX spine.intake_overflow_waiting_age IS
    '#510 (ruling 160): the oldest WAITING row and the bounded backlog '
    'count, without walking done rows.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0141', '(computed by the apply harness at apply time)');

COMMIT;
