-- 0020_overflow_is_visible.sql — "overflow VISIBLY queued" had no
-- surface to be visible on (the piece-1 door's P2-3).
--
-- **THE LAW `damper.py` WROTE FOR ITSELF:** §5.0 step 4 admits under
-- flood by QUEUEING rather than dropping — "overflow visibly queued,
-- never dropped". Nothing was dropped. But the only read path this
-- system has shows CARDS, and an overflowed report is not a card until
-- the drain worker runs — so the operator saw a queue of N and had no
-- way to learn that M more were waiting behind it. Under the exact
-- flood the damper exists to absorb, the console told a shorter truth
-- than it had. The word "visibly" only cashes out on a surface, and this
-- is the surface.
--
-- **THE BACKLOG IS COUNTS AND A CLOCK, NEVER CONTENT.** The owner's
-- grant on `spine.intake_overflow` is COLUMN-LEVEL and deliberately
-- omits `payload` — the queued submission's verbatim member text. The
-- operator needs to know that a backlog exists, how old it is, and
-- whether anything in it tripped the lexicon; none of that requires
-- reading what a member wrote while they waited. A projection that
-- needed the payload to count rows would be a second content surface
-- nobody asked for.
--
-- **`waiting_tripwire` is the one that matters at 2 AM.** A count alone
-- says "there is a backlog"; it does not say a gas-leak report is in it.
-- The tripwire tier is model-free by design (§5.1a's floor sits beneath
-- the model), so it is knowable about a row that has not been understood
-- and may not even be a card yet.
--
-- No GROUP BY: bare aggregates over a filtered set always return exactly
-- one row, so an EMPTY backlog reads as `waiting = 0` rather than as no
-- row at all. A queue that vanishes when it is empty is indistinguishable
-- from a queue that failed to load.

BEGIN;

GRANT SELECT (tenant_id, priority, enqueued_at, drained_at)
    ON spine.intake_overflow TO spine_console_owner;

CREATE VIEW console.intake_backlog AS
SELECT
    count(*)::int AS waiting,
    count(*) FILTER (WHERE priority = 'tripwire_lexicon')::int
        AS waiting_tripwire,
    min(enqueued_at) AS oldest_enqueued_at
FROM spine.intake_overflow
WHERE drained_at IS NULL
  AND tenant_id = spine.current_tenant();

ALTER VIEW console.intake_backlog OWNER TO spine_console_owner;
GRANT SELECT ON console.intake_backlog TO spine_console_reader;

COMMENT ON VIEW console.intake_backlog IS
    'What is waiting BEHIND the card queue: submissions the damper '
    'queued under flood and the drain worker has not admitted yet. '
    'Counts and a clock only — the owner is not granted `payload`, so '
    'this projection cannot read what a member wrote while they waited.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0020', '(computed by the apply harness at apply time)');

COMMIT;
