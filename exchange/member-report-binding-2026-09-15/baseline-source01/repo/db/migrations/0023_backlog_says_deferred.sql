-- 0023_backlog_says_deferred.sql — the backlog reported a wait the drain
-- was forbidden to end (the second door's P2-8).
--
-- **MEASURED BY THE DOOR:** one burst-deferred row (`enqueued_at =
-- now()-3h`, `not_before = now()+1h`) beside one genuine → the console
-- said `waiting: 2`, `oldest_enqueued_at: 3 hours ago`. The operator
-- reads a three-hour backlog **the drain worker cannot legally touch for
-- another hour** and has no way to tell which part is which.
--
-- **BOTH FACTS ARE TRUE AND THEY ARE DIFFERENT FACTS.** The member HAS
-- been waiting three hours — that is not softened by the deferral, and
-- the clock keeps reporting it. What was missing is that some of the
-- queue is deliberately held: 0012's `not_before` is the burst damper
-- doing its job, not a stall. So the row count splits. An operator who
-- can see `waiting: 2 · deferred: 1` knows the difference between "the
-- drain is behind" and "the damper is holding, as designed".
--
-- Reporting only the drainable count would have been the other lie: it
-- would tell an operator the queue is shorter than the number of people
-- actually waiting in it.
--
-- `not_before IS NULL` means never deferred (the column is nullable and
-- most rows carry no deferral), so the predicate must be
-- `not_before > now()`, never `NOT (not_before <= now())`.

BEGIN;

-- The definer needs the deferral column it is now reading. Still no
-- `payload`: knowing that part of the queue is held never requires
-- reading what a member wrote while they waited.
GRANT SELECT (not_before) ON spine.intake_overflow TO spine_console_owner;

CREATE OR REPLACE VIEW console.intake_backlog AS
SELECT
    count(*)::int AS waiting,
    count(*) FILTER (WHERE priority = 'tripwire_lexicon')::int
        AS waiting_tripwire,
    min(enqueued_at) AS oldest_enqueued_at,
    -- Of those, how many the damper is deliberately holding. NOT
    -- subtracted from `waiting`: they are people waiting, and the count
    -- an operator needs is the whole queue plus the reason part of it
    -- is not moving.
    count(*) FILTER (WHERE not_before > now())::int AS waiting_deferred
FROM spine.intake_overflow
WHERE drained_at IS NULL
  AND tenant_id = spine.current_tenant();

ALTER VIEW console.intake_backlog OWNER TO spine_console_owner;

COMMENT ON VIEW console.intake_backlog IS
    'What is waiting BEHIND the card queue. Counts and a clock only — '
    'the owner is not granted `payload`, so this cannot read what a '
    'member wrote while they waited. `waiting_deferred` is the part the '
    'burst damper is holding by design (0012 `not_before`); it is '
    'included in `waiting`, because a held submission is still a person '
    'waiting.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0023', '(computed by the apply harness at apply time)');

COMMIT;
