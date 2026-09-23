-- 0026_declined_is_not_understood.sql — the console called a card
-- `understood` when the model had explicitly DECLINED to classify it.
--
-- 0025 split "the model was never asked" from "the model answered", and
-- its header said three states were needed "because two would smuggle
-- the third". A door found the twin conflation one level up: three
-- separate runs sealed `understand.pipeline_completed` with nothing
-- degraded, and the console reported all three as `understood`:
--
--   * U2 answered with confidence 0.1, under the 0.4 floor;
--   * U3 declared `no_match` — the model resolved nothing;
--   * **U1 GATED the card, so u2–u8 never executed at all.**
--
-- The third is the sharpest. Seven of eight steps did not run, and the
-- operator was told the model understood the card — bottom lane, no
-- banner contribution. **That is presumed shown as confirmed, which is
-- the lie this whole slice exists to refuse, reintroduced by the
-- migration written to refuse it.**
--
-- **FOUR STATES, because each is a different fact about a person's
-- report:** `understood` (the model answered and asked for nothing),
-- **`declined`** (the model answered and ASKED FOR A HUMAN — working
-- correctly, and NOT degradation), `raw_degraded` (the model was asked
-- and could not answer), `not_run` (the model was never asked).
--
-- `needs_operator` is now sealed in the pipeline's payload. It was
-- computed all along and thrown away — `route` reached `run_pipeline`'s
-- return value and never the record.
--
-- **AND THE BANNER NARROWS TO WHAT §5.8 ACTUALLY NAMES.** Its row is
-- "Model API slow/down → U-steps time out". A model that DECLINED is
-- not degraded, and a model never ASKED is not degraded either. The
-- banner raises on `raw_degraded` alone; the per-card state carries the
-- rest. Today that means the banner is OFF and every card reads
-- `not_run` — which is the honest reading of a system whose pipeline no
-- live path invokes.

BEGIN;

CREATE OR REPLACE VIEW console.queue AS
SELECT DISTINCT ON (c.card_id)
    c.card_id, c.base, c.resolve, c.protect, c.overlay, c.stale_pending,
    r.report_id, r.source_channel, r.verification_tier, r.intake_priority,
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
            WHERE d.tenant_id = c.tenant_id AND d.card_id = c.card_id
              AND d.shredded_at IS NOT NULL) AS content_shredded,
    CASE
        WHEN EXISTS (SELECT 1 FROM spine.event_staging s
                     WHERE s.tenant_id = c.tenant_id
                       AND s.card_id = c.card_id
                       AND s.literal = 'understand.pipeline_degraded')
            THEN 'raw_degraded'
        -- DECLINED beats UNDERSTOOD, for the same reason degraded beats
        -- completed: the operator is looking at a card the model handed
        -- back, and being handed back is the fact that governs.
        WHEN EXISTS (SELECT 1 FROM spine.event_staging s
                     WHERE s.tenant_id = c.tenant_id
                       AND s.card_id = c.card_id
                       AND s.literal = 'understand.pipeline_completed'
                       AND (s.payload->>'needs_operator' = 'true'
                            OR s.payload->>'gated_at_u1' = 'true'))
            THEN 'declined'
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
         r.received_at, r.report_id;

ALTER VIEW console.queue OWNER TO spine_console_owner;
ALTER VIEW console.queue SET (security_invoker = false);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0026', '(computed by the apply harness at apply time)');

COMMIT;
