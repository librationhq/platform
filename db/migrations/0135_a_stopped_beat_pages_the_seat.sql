-- 0135_a_stopped_beat_pages_the_seat.sql — the stopped-beat alarm: when the
-- worker's beats stop, the independent observer (operations/beat_watch.py)
-- writes a page row for the stop through the page lane and delivers it by a
-- pass of its own; when the observer itself goes quiet, the worker's page
-- organ pages that. The number is provisional; the hand re-keys it at
-- landing.
--
-- (1) TWO PAGE SUBJECTS. `stopped_beat` (subject: the observer's episode id)
-- and `observer_silent` (subject: the observer run id that stopped looking).
-- The CHECK is restated whole from its newest statement (0127): the four
-- incumbent kinds byte-identical, two added, nothing else moves. Both pages
-- are card-free; card_scope needs no change, because 0134 already admits
-- page.sent, page.acknowledged, page.stale_escalated and
-- page.delivery_attempted card-free with a scope key. Re-witnessed by name in
-- db/apply_harness.py (probe_stopped_beat_pages).
--
-- (2) THE OBSERVER'S OWN MARK, three columns on spine.tenants in 0098's
-- form: the run that last looked, when it looked by the database's clock,
-- and the deadline by which it promised to look again (derived from its own
-- configured policy; no product constant). One mark per campus, updated in
-- place by the observer's latest run: a restarted run replaces a dead run's
-- mark, and a run that ends on its own clears the deadline. Columns, not a
-- table, deliberately: the mark is one fact about the campus, like
-- last_beat_at beside it, and it adds no surface, no grant and no edge.
-- NULL means no observer has looked, the ordinary answer at T0, never an
-- alarm.

BEGIN;

ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
 subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff',
                  'stopped_beat','observer_silent'));

ALTER TABLE spine.tenants ADD COLUMN observer_run_id uuid;
ALTER TABLE spine.tenants ADD COLUMN observer_looked_at timestamptz;
ALTER TABLE spine.tenants ADD COLUMN observer_look_again_by timestamptz;

COMMENT ON COLUMN spine.tenants.observer_looked_at IS
    'WHEN THE BEAT OBSERVER LAST LOOKED AT THIS CAMPUS (0135), by the '
    'database''s clock, stamped by operations/beat_watch.py on each '
    'observation it can write. A fact, never a verdict: it says an observer '
    'run looked, not that the worker is healthy. NULL means no observer has '
    'looked.';
COMMENT ON COLUMN spine.tenants.observer_look_again_by IS
    'THE DEADLINE THE OBSERVER SET ITSELF (0135): its own stale bound plus '
    'one poll, from its configured policy. Past it with no new look, the '
    'worker''s page organ writes one observer_silent page for '
    'observer_run_id. NULL after a run ends on its own (a declared stop, not '
    'a silence).';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0135', '(computed by the apply harness at apply time)');

COMMIT;
