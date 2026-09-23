-- 0022_no_phantom_cards.sql — the floor ranked a card the console
-- cannot show (the second door's P2-6, and the danger behind its
-- surviving `tier_rank` mutant).
--
-- **MEASURED BY THE DOOR:** `floor len: 4 · console len: 3`. A card with
-- NO reports is in `spine.card_triage_signals` (which reads
-- `spine.cards`) and absent from `console.queue` (which INNER JOINs
-- `spine.reports`). So `triage_order` would hand an operator a card that
-- the one surface they work from cannot display — a phantom in a safety
-- queue, and with the surviving mutant (`coalesce(…, 3)` → `1`) it would
-- have ranked **tripwire-first**.
--
-- **THE FLOOR NOW REQUIRES A REPORT.** A card with no reports carries no
-- member's words: there is nothing to triage, nothing to read, and
-- nothing an operator could act on. Ranking it is not caution, it is a
-- queue entry that wastes the attention §5.1a exists to direct.
--
-- **AND THE `coalesce` DEFAULT IS NOW UNREACHABLE — said plainly rather
-- than dressed as a witness.** With a report required, the `min(…)`
-- subquery always returns a row, and `intake_priority` is NOT NULL
-- (0014) and CHECK-constrained to the law's three values, so
-- `array_position` cannot return NULL either. The default stays as a
-- structural backstop against a future column widening; **nothing can
-- reach it, so no test claims to cover it.** A door's mutant on that
-- literal will survive, and it survives honestly — an unreachable
-- default is dead weight, not an unguarded property.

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
                        OR s.payload->'cause' @> '"not_dispatched"')
                       AND (s.payload->>'gated_at_u1' = 'true'
                            OR jsonb_array_length(
                                   s.payload->'steps_degraded') >= 4)))
           ) AS degraded,
    EXISTS (SELECT 1 FROM spine.event_staging s2
            WHERE s2.tenant_id = c.tenant_id AND s2.card_id = c.card_id
              AND s2.literal = 'understand.pipeline_degraded'
              AND s2.payload->'cause' @> '"refusal"') AS refused
FROM spine.cards c
-- THE CARD MUST CARRY A REPORT. Without this the floor and the console
-- disagree about which cards exist, and the floor is the one that can
-- be wrong in the dangerous direction.
WHERE EXISTS (SELECT 1 FROM spine.reports r2
              WHERE r2.tenant_id = c.tenant_id AND r2.card_id = c.card_id);

ALTER VIEW spine.card_triage_signals OWNER TO spine_console_owner;

COMMENT ON VIEW spine.card_triage_signals IS
    'THE ONE ANSWER to "which card matters most", and the only place the '
    '§5.1a floor is implemented. `order.py` and `console.queue` are both '
    'consumers; a third copy of this rule is a third truth. Cards with no '
    'reports are excluded, because the console cannot show one and a '
    'phantom in a safety queue wastes the attention the floor directs.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0022', '(computed by the apply harness at apply time)');

COMMIT;
