-- 0025_raw_is_not_understood.sql — the console could not tell a card the
-- model UNDERSTOOD from one it never touched (G-15 piece 2 leg 4).
--
-- §5.8's degraded row ends: **"Console banner 'AI assist degraded — raw
-- triage'; nothing waits silently."** The queue carried `floored`, which
-- says the §5.1a floor LIFTED a card — a different fact. A card that
-- reached an operator with no U-pass at all, and a card the model read
-- and classified, rendered identically. **That is the demo repo's own
-- soul-check property on a live surface: presumed is never shown as
-- confirmed.** A raw card that looks triaged is the lie this whole slice
-- exists to refuse.
--
-- **THREE STATES, because two would smuggle the third.** `understood`
-- (the run sealed `understand.pipeline_completed`), `raw_degraded` (it
-- sealed `understand.pipeline_degraded` — the model was asked and could
-- not answer), and `not_run` (no pipeline event exists on this card at
-- all). Collapsing the last two into "not understood" would be
-- defensible; collapsing either into `understood` is the lie. And
-- `not_run` is not hypothetical: **there is still no production caller
-- of `run_pipeline`**, so today EVERY card admitted through the member
-- surface is `not_run`, and the console should say so rather than let an
-- operator assume the machine has read it.
--
-- **READ FROM THE RECORD, never from live health.** `order.py` refuses
-- to compute the floor from `health.is_open` and says why: breaker state
-- is transient, and a signal computed from it evaporates at exactly the
-- moment the queue still holds every card the outage produced. The same
-- reasoning binds here — the state is derived from what was SEALED, so
-- a card that went raw at 2 AM still says so at 9.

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
              AND d.shredded_at IS NOT NULL) AS content_shredded,
    -- PRESUMED IS NEVER SHOWN AS CONFIRMED. Order matters: a card whose
    -- run degraded is `raw_degraded` even if an earlier attempt
    -- completed, because the operator is looking at a card whose
    -- understanding is in doubt and the doubt is the fact that governs.
    CASE
        WHEN EXISTS (SELECT 1 FROM spine.event_staging s
                     WHERE s.tenant_id = c.tenant_id
                       AND s.card_id = c.card_id
                       AND s.literal = 'understand.pipeline_degraded')
            THEN 'raw_degraded'
        WHEN EXISTS (SELECT 1 FROM spine.event_staging s
                     WHERE s.tenant_id = c.tenant_id
                       AND s.card_id = c.card_id
                       AND s.literal = 'understand.pipeline_completed')
            THEN 'understood'
        ELSE 'not_run'
    END AS assist_state
FROM spine.reports r
JOIN spine.cards c
  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id
JOIN spine.card_triage_signals g
  ON g.tenant_id = c.tenant_id AND g.card_id = c.card_id
WHERE r.tenant_id = spine.current_tenant()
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
    'reporter_ref or person_ref. `assist_state` is understood / '
    'raw_degraded / not_run, read from what was SEALED and never from '
    'live breaker health: presumed is never shown as confirmed.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0025', '(computed by the apply harness at apply time)');

COMMIT;
