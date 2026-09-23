-- 0024_the_queue_filters_early.sql — the page was O(every card the
-- tenant has ever had (the second door's P2-10), and the fix is where
-- the filter sits, not what it filters.
--
-- **MEASURED, and my first hypothesis was WRONG.** The door reported
-- 26,000 cards → 290 ms and 156,299 buffer hits for a 200-row page, and
-- named the driver as the un-indexed computed `intake_rank` rather than
-- `count(*) OVER ()` (which it measured at ~11%). I assumed an index
-- would help — `spine.cards` carries none beyond its primary key, and
-- the docket has wanted one since G-13. It does not:
--
--     20 000 cards, filter outside the view       : 335 ms
--     …plus an index on cards (tenant_id, base)   : 333 ms
--
-- **THE FILTER WAS OUTSIDE THE VIEW, SO IT COULD NOT BE PUSHED DOWN.**
-- `DISTINCT ON` + the window functions make this view non-flattenable —
-- which is the very property that keeps the tenant belt un-bypassable
-- under a leaky-qual attack (a door proved that too). The same
-- non-flattenability that PROTECTS the belt prevents a caller's `WHERE`
-- from reaching the scan, so every card the tenant ever had was
-- de-duplicated, windowed and ranked before 200 rows survived. On an
-- aged tenant (90% terminal, the realistic shape):
--
--     filter OUTSIDE the view : 337 ms
--     filter INSIDE the view  :  30 ms      -- 11x
--
-- **0019 PUT IT OUTSIDE ON PURPOSE, AND THE PURPOSE WAS SPECULATIVE.**
-- Its comment reads: "The view carries EVERY card state: the operator
-- work queue filters terminals in its read path, so a later detail
-- surface can reuse this." No detail surface exists. That is generality
-- bought for an unnamed future caller and paid for by every operator
-- opening the queue during a flood — which is exactly when the page
-- matters. When a detail surface arrives it gets its own view, then,
-- with its own reason.
--
-- The four states are `spine.cards`'s own `overlay_blocks_terminals`
-- constraint's list, inlined here because a view cannot take a
-- parameter. They are re-witnessed by name in `test_console.py`, which
-- exercises all four.

BEGIN;

CREATE OR REPLACE VIEW console.queue AS
SELECT DISTINCT ON (c.card_id)
    c.card_id,
    c.base,
    c.resolve,
    c.protect,
    c.overlay,
    c.stale_pending,
    r.report_id,
    r.source_channel,
    r.verification_tier,
    r.intake_priority,
    spine.triage_rank(g.tier_rank, g.degraded, g.refused) AS intake_rank,
    min(r.received_at) OVER (PARTITION BY c.tenant_id, c.card_id)
        AS received_at,
    r.occurred_at,
    bool_or(r.shield_level = 'elevated')
        OVER (PARTITION BY c.tenant_id, c.card_id) AS content_withheld,
    CASE WHEN r.shield_level = 'elevated' THEN NULL
         ELSE r.content_text END AS content_text,
    count(*) OVER (PARTITION BY c.tenant_id, c.card_id) AS report_count,
    (g.degraded OR g.refused) AS floored,
    c.created_at AS card_created_at,
    EXISTS (SELECT 1 FROM spine.dek_registry d
            WHERE d.tenant_id = c.tenant_id
              AND d.card_id = c.card_id
              AND d.shredded_at IS NOT NULL) AS content_shredded
FROM spine.reports r
JOIN spine.cards c
  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id
JOIN spine.card_triage_signals g
  ON g.tenant_id = c.tenant_id AND g.card_id = c.card_id
WHERE r.tenant_id = spine.current_tenant()
  -- A WORK QUEUE IS NOT A HISTORY, and saying so HERE rather than in the
  -- read path is worth 11x on an aged tenant.
  AND c.base <> ALL (ARRAY['resolved', 'closed_unverified',
                           'closed_not_campus', 'merged'])
ORDER BY c.card_id,
         CASE r.intake_priority
             WHEN 'tripwire_lexicon'   THEN 0
             WHEN 'lep_low_confidence' THEN 1
             ELSE 2
         END,
         r.received_at,
         r.report_id;

ALTER VIEW console.queue OWNER TO spine_console_owner;
ALTER VIEW console.queue SET (security_invoker = false);

COMMENT ON VIEW console.queue IS
    'THE OPERATOR WORK QUEUE — one row per non-terminal card, through a '
    'DEFINER view owned by an unprivileged role that cannot read '
    'reporter_ref or person_ref. Terminal states are excluded HERE, not '
    'by the caller: this view is non-flattenable (DISTINCT ON + windows), '
    'so a caller''s WHERE cannot reach the scan and the page would cost '
    'every card the tenant ever had.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0024', '(computed by the apply harness at apply time)');

COMMIT;
