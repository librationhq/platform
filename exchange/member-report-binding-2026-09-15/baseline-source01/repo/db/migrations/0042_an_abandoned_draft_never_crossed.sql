-- 0042_an_abandoned_draft_never_crossed.sql — two laws I wrote in the
-- same slice collided, and the collision is recorded rather than glossed.
--
-- `0040` said: **a row that claims to have crossed carries the
-- crossing's id** — `CHECK (state IN ('draft','pushed','push_failed')
-- OR their_ref IS NOT NULL)`. A link that never happened must not be
-- shown as one that did.
--
-- `0041`'s cure for the first door's Finding D said: **an orphaned
-- draft must be releasable**. `draft_work_order` commits the draft row
-- and its seal before calling the port — it must, because the lease has
-- to exist before anything crosses — so a crash in that window leaves a
-- row in `draft` holding the lease with no way out. The release moves
-- it to `closed` with a recorded reason.
--
-- **AND `closed` WITH NO `their_ref` IS EXACTLY WHAT THE FIRST CHECK
-- FORBIDS.** Postgres refused the abandonment, live, on the first run
-- of its own witness. Neither law is wrong: the CHECK's real subject is
-- a row that CLAIMS A CROSSING, and `closed` is reachable two ways —
-- after a real link, and after an abandonment that never touched a
-- wire. The row could not tell those apart, so the constraint could not
-- either.
--
-- **SO ABANDONMENT BECOMES A FACT OF THE ROW, not only of the seal.**
-- That is the better shape regardless of the constraint: an auditor
-- reading the store must be able to distinguish "this work order was
-- completed and closed" from "this one never reached anyone and was
-- released" WITHOUT joining to the event record. A close that means
-- two different things is the presumed-versus-confirmed defect wearing
-- a state machine's clothes.
--
-- The CHECK is then re-stated over three cases rather than two, and
-- says out loud which ones claim a crossing.

BEGIN;

ALTER TABLE spine.work_orders
    ADD COLUMN abandoned boolean NOT NULL DEFAULT false;

ALTER TABLE spine.work_orders
    DROP CONSTRAINT work_orders_linked_carries_their_ref;

ALTER TABLE spine.work_orders
    ADD CONSTRAINT work_orders_a_claimed_crossing_carries_its_id
        CHECK (state IN ('draft', 'pushed', 'push_failed')
               OR abandoned
               OR their_ref IS NOT NULL);

-- An abandonment is a release, never an outcome: it can only end a row
-- that never crossed, so it may not coexist with a crossing's id.
ALTER TABLE spine.work_orders
    ADD CONSTRAINT work_orders_abandoned_never_crossed
        CHECK (NOT abandoned OR their_ref IS NULL);

COMMENT ON COLUMN spine.work_orders.abandoned IS
    'TRUE when this work order was RELEASED without ever reaching a '
    'port — the orphaned-draft window (0041, first door Finding D): '
    '`draft_work_order` commits the lease before anything can cross, so '
    'a crash between them strands the card. An abandonment is an '
    'explicit recorded act with a reason, never a sweep and never a '
    'timeout heuristic. It lives on the ROW so an auditor can tell a '
    'completed close from a released one without reading the event '
    'record: a `closed` that means two things is presumed-versus-'
    'confirmed in a state machine''s clothes.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0042', '(computed by the apply harness at apply time)');

COMMIT;
