-- 0134: a committed native refusal receives priority before its pass ends.
-- The step's existing immutable run/event is the cause. No premature final
-- pipeline event, lexical-tripwire claim, renderer seal or contact is invented.
-- Preserve the complete0113 outage floor and0022 report-presence condition.
-- CREATE OR REPLACE keeps the existing view privileges; no role or grant changes.
--0133 is reserved by the separately prepared operator-command migration.
-- Reconcile the complete integration base and qualification profile before use.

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
              AND ((s2.literal = 'understand.pipeline_degraded'
                    AND s2.payload->'cause' @> '"refusal"')
                   OR (s2.literal = 'understand.abstained'
                       AND s2.payload->>'cause' = 'refusal'
                       AND s2.payload->'_actor'->>'type' = 'ai_run'
                       AND s2.payload->'_actor'->>'ref' = s2.payload->>'ai_run_id'
                       AND s2.payload->>'ai_run_id' IS NOT NULL
                       AND s2.payload->>'step' IN
                           ('u1','u2','u3','u4','u5','u6','u7','u8')))) AS refused
FROM spine.cards c
-- THE CARD MUST CARRY A REPORT (0022's phantom law, unchanged).
WHERE EXISTS (SELECT 1 FROM spine.reports r2
              WHERE r2.tenant_id = c.tenant_id AND r2.card_id = c.card_id);

ALTER VIEW spine.card_triage_signals OWNER TO spine_console_owner;

COMMENT ON VIEW spine.card_triage_signals IS
    'The shared triage signal projection. Existing outage and report-presence '
    'floors remain; a trusted native-refusal step supplies refusal priority '
    'before the final pipeline conclusion. No new disclosure or grant.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0134', '(computed by the apply harness at apply time)');

COMMIT;
