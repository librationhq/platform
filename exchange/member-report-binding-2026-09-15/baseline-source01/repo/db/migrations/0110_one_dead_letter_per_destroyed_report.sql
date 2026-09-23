-- 0110 - ONE DESTROYED REPORT, ONE DEAD LETTER: the quarantine learns that
--        two drainers racing one queued row are still one person's one report.
--
-- **THE DEFECT, DEMONSTRATED DETERMINISTICALLY AND LIVE ON MAIN** (the
-- re-door's WAVE-2 F-1, 2026-08-21, filed against 8104377). C4-3 gave the
-- dead letter a READ and a named human's READMIT. The readmit's compare-and-
-- swap is `reconciled_at IS NULL` - and that CAS is per QUARANTINE ROW, not
-- per REPORT. `intake/damper.py::_drain_locked` claims a queued row with
-- `FOR UPDATE SKIP LOCKED`, and when the row is poison its transaction ROLLS
-- BACK - which RELEASES the claim - and only then writes the dead letter in a
-- fresh transaction. So:
--
--     drainer A   claim row X - poison - ROLLBACK  (X is claimable again)
--     drainer B   claim row X - poison - ROLLBACK
--     drainer A   INSERT quarantine(X) ; DELETE overflow(X)   COMMIT
--     drainer B   INSERT quarantine(X) ; DELETE overflow(X)   COMMIT
--
-- TWO open quarantine rows for ONE person's ONE report. Both are readable on
-- the operator's quarantine surface, both pass the per-row CAS, both re-admit
-- 200/admitted, and the campus gets TWO desk cards from one report - with no
-- 409 anywhere, because nothing in the system ever compared the two rows.
-- `Quarantine.tsx` now renders both, so the duplication reaches a human's
-- screen as two separate destroyed reports to put back.
--
-- == THE CURE IS THE IDENTITY THE WRITERS ALREADY CARRY ===================
-- Both intake writers already stamp the source row's own primary key into
-- the evidence they preserve - `staging_row->>'overflow_id'`, written by
-- `_drain_locked`'s poison arm and by `sweep_unchanneled`. Nothing had to be
-- invented, and nothing about what the record SAYS moves here: `staging_row`
-- and `reason` are the writers' own account of what was destroyed and stay
-- byte-for-byte as written (0101's law, kept).
--
-- **WHY PARTIAL, ON `reconciled_at IS NULL`.** It is the same predicate the
-- read (`console/quarantine_read.py::_OPEN`) and the act
-- (`damper.readmit_quarantined`'s CAS) already stand on, so the uniqueness
-- this adds is exactly the uniqueness the surface and the act assume: at most
-- ONE OPEN dead letter per destroyed queue row. A row a named human has
-- already re-admitted leaves the index with its `reconciled_at`, so history
-- accumulates freely and only the OPEN set is constrained - a total unique
-- index would have made the record un-appendable, which is the one thing this
-- system may never do.
--
-- **WHY IT COSTS THE OTHER WRITERS NOTHING.** `store/fold.py`'s rows preserve
-- an UNFOLDABLE STAGED EVENT and carry no `source` and no `overflow_id`, so
-- the expression is NULL for them - and NULLs never collide in a unique
-- index. `sweep_unchanneled` holds `FOR UPDATE` on the overflow row for its
-- whole transaction (its INSERT and DELETE ride the claim), so it has no race
-- to lose. The index binds exactly the arm that had one.
--
-- == WHAT THIS FILE DOES NOT DECIDE ======================================
-- **The losing drainer's EXCEPTION IS LEFT TO PROPAGATE, deliberately, and
-- the maker names it rather than choosing quietly.** With this index the
-- second dead letter is REFUSED BY NAME
-- (`staging_quarantine_one_open_dead_letter_per_overflow_row`) and the
-- refusal comes out of `drain_overflow`. Nothing is lost when it does: the
-- winner's transaction wrote the dead letter AND deleted the queue row
-- together, so the report is recorded, is on the operator's surface, and is
-- no longer claimable by anyone. Absorbing that refusal inside `_drain_locked`
-- would be a SECOND behaviour - silence where the database just spoke - and
-- it is unwitnessable without a threaded interleave nothing else in this
-- suite has. `intake/worker.py::drain_tick` has no production caller today,
-- so the choice costs nothing live either way. **The door adjudicates**; the
-- honest close on the finding said so in those words.
--
-- The readmit's 409 is UNCHANGED and needs no widening: with at most one OPEN
-- row per queue row, a second re-admission is a second act on the SAME row,
-- which `readmit_quarantined`'s CAS already refuses with a ValueError naming
-- WHO re-admitted it and WHEN - the 409 the route answers with.

BEGIN;

CREATE UNIQUE INDEX staging_quarantine_one_open_dead_letter_per_overflow_row
    ON spine.staging_quarantine (tenant_id, (staging_row->>'overflow_id'))
    WHERE reconciled_at IS NULL;

COMMENT ON INDEX spine.staging_quarantine_one_open_dead_letter_per_overflow_row IS
    'ONE PERSON''S ONE REPORT IS ONE DEAD LETTER (0110, the re-door WAVE-2 F-1, '
    '2026-08-21). `_drain_locked` releases its SKIP LOCKED claim on rollback '
    'and writes the dead letter in a later transaction, so two drainers could '
    'file TWO quarantine rows for ONE queued row - both readable, both past '
    'the per-row readmit CAS, both re-admitting 200, and one reporter''s one '
    'report becoming TWO desk cards with no 409 anywhere. The key is the '
    'source row''s own identity, which both intake writers already stamp into '
    'the evidence they preserve. PARTIAL on `reconciled_at IS NULL` - the same '
    'predicate quarantine_read._OPEN and readmit_quarantined''s CAS stand on - '
    'so at most one OPEN dead letter per destroyed queue row while re-admitted '
    'history accumulates freely. `store/fold.py`''s rows carry no overflow_id, '
    'so the expression is NULL for them and NULLs never collide.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0110', '(computed by the apply harness at apply time)');

COMMIT;
