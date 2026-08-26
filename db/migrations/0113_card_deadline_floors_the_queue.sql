-- 0113_card_deadline_floors_the_queue.sql — the tenth cause joins the
-- §5.1a(iv) outage floor (D-135's door, finding F1).
--
-- **THE HOLE, MEASURED BY A DOOR BEFORE IT SHIPPED:** D-135 minted
-- `card_deadline` (the card's landing promise cut the wait) and, in
-- production, the card's 4.5s clock structurally beats the 6.0s
-- first-progress and 30s hard budgets — so every hang-shaped failure
-- now seals `card_deadline` where it used to seal `first_progress`.
-- The floor below (0018, re-stated by 0022) enumerates the OLD timeout
-- causes: without this migration, the first ~4 LEP cards of every hang
-- outage (until the breaker's min_samples fills) would lose the triage
-- floor — the exact hole a previous door closed for `transport_error`
-- ("excluding it had left the first four LEP cards of every outage
-- unfloored", the floor test's own record).
--
-- **THE CURE IS THE SAME GUARDED SHAPE:** `card_deadline` joins the
-- AND-guarded enumeration — it floors only with `gated_at_u1` or a
-- half-dead DAG, exactly like its timeout siblings. A dribbling-alive
-- provider cut by the card clock still gates u1, and over-flooring
-- costs an operator's attention, not a reporter's safety (the U1
-- comment's own fail-safe direction).
--
-- 0022's view text is re-stated whole with the one addition; shipped
-- migrations are never edited (0018/0022 stand as history).

BEGIN;

CREATE OR REPLACE VIEW spine.card_triage_signals AS
SELECT
    c.tenant_id,
    c.card_id,
    c.base,
    c.created_at,
    coalesce(
        (SELECT min(array_position(
                     ARRAY['tripwire_lexicon','lep_low_confidence',
                           'normal']::text[],
                     coalesce(r.intake_priority, 'normal')))
         FROM spine.reports r
         WHERE r.tenant_id = c.tenant_id AND r.card_id = c.card_id),
        3) AS tier_rank,
    EXISTS (SELECT 1 FROM spine.event_staging s
            WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id
              AND s.literal = 'understand.pipeline_degraded'
              AND (s.payload->'cause' @> '"breaker_open"'
                   OR ((s.payload->'cause' @> '"transport_error"'
                        OR s.payload->'cause' @> '"first_progress"'
                        OR s.payload->'cause' @> '"hard_timeout"'
                        OR s.payload->'cause' @> '"not_dispatched"'
                        OR s.payload->'cause' @> '"card_deadline"')
                       AND (s.payload->>'gated_at_u1' = 'true'
                            OR jsonb_array_length(
                                   s.payload->'steps_degraded') >= 4)))
           ) AS degraded,
    EXISTS (SELECT 1 FROM spine.event_staging s2
            WHERE s2.tenant_id = c.tenant_id AND s2.card_id = c.card_id
              AND s2.literal = 'understand.pipeline_degraded'
              AND s2.payload->'cause' @> '"refusal"') AS refused
FROM spine.cards c
-- THE CARD MUST CARRY A REPORT (0022's phantom law, unchanged).
WHERE EXISTS (SELECT 1 FROM spine.reports r2
              WHERE r2.tenant_id = c.tenant_id AND r2.card_id = c.card_id);

ALTER VIEW spine.card_triage_signals OWNER TO spine_console_owner;

COMMENT ON VIEW spine.card_triage_signals IS
    'THE ONE ANSWER to "which card matters most", and the only place the '
    '§5.1a floor is implemented. `order.py` and `console.queue` are both '
    'consumers; a third copy of this rule is a third truth. Cards with no '
    'reports are excluded, because the console cannot show one and a '
    'phantom in a safety queue wastes the attention the floor directs. '
    'Since 0113, `card_deadline` (D-135''s founder-minted tenth cause) '
    'floors under the same gated/half-DAG guard as its timeout siblings.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0113', '(computed by the apply harness at apply time)');

COMMIT;
