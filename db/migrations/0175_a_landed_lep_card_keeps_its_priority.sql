-- A LOW-CONFIDENCE-LANGUAGE CARD THAT LANDS AT ITS DEADLINE KEEPS THE PRIORITY
-- THE FLOOR PROMISED (ruling 264).
--
-- WHY. A pass still running at the card deadline stages
-- `understand.card_landed` and puts the card in front of an operator (0114).
-- As 0171 left the view, its `degraded` column read only
-- `understand.pipeline_degraded`, so the report of a person who may not read
-- English waited behind every earlier ordinary card. Ruling 264 chose to widen
-- the signal for these landings.
--
-- WHAT THIS FILE CHANGES. It replaces `spine.card_triage_signals` with 0171's
-- text, byte for byte, except that `degraded` is also true when the strongest
-- tier among the card's reports is `lep_low_confidence` and the card landed.
-- By 0018's `spine.triage_rank` such a card ranks 2, before ordinary cards and
-- after emergency words and refusals; if the model also refused it, it ranks 1.
-- The landing is read from the record, so the priority outlasts the pass.
--
-- WHAT THIS FILE LEAVES AS IT WAS. For any other card a landing changes neither
-- `degraded` nor the rank, and a card that never landed is judged as 0171 judged
-- it. The view's columns are the same, so nothing that reads it is restated.
-- CREATE OR REPLACE VIEW keeps the owner and the grants and drops the view's
-- options, so both options are set again. The view's comment is 0171's with the
-- landing rule added.

BEGIN;

CREATE OR REPLACE VIEW spine.card_triage_signals AS
WITH caller_gucs(raw_val, canon_val) AS MATERIALIZED (
    SELECT
        v.raw_val,
        spine.canonical_operator_ref(v.raw_val) AS canon_val
    FROM (
        VALUES
            (pg_catalog.current_setting('app.reader_seat'::pg_catalog.text, true)),
            (pg_catalog.current_setting('app.operator_ref'::pg_catalog.text, true)),
            (pg_catalog.current_setting('app.reader_operator_id'::pg_catalog.text, true)),
            (pg_catalog.current_setting('app.operator_id'::pg_catalog.text, true))
    ) AS v(raw_val)
),
caller(has_claim, has_unparseable) AS MATERIALIZED (
    SELECT
        pg_catalog.bool_or(cg.canon_val IS NOT NULL),
        pg_catalog.bool_or(
            cg.raw_val IS NOT NULL
            AND cg.raw_val OPERATOR(pg_catalog.<>) ''::pg_catalog.text
            AND cg.canon_val IS NULL
        )
    FROM caller_gucs cg
)
SELECT
    c.tenant_id,
    c.card_id,
    c.base,
    c.created_at,
    COALESCE(r_agg.tier_rank, 3) AS tier_rank,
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
           )
    -- Ruling 264: the card's strongest tier is low-confidence language (the
    -- second position in the array below) and it landed at its deadline.
    OR (r_agg.tier_rank = 2
        AND EXISTS (SELECT 1 FROM spine.event_staging s3
                    WHERE s3.tenant_id = c.tenant_id
                      AND s3.card_id = c.card_id
                      AND s3.literal = 'understand.card_landed')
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
-- Single tenant-scoped report aggregation replaces three correlated
-- `spine.reports` scans: `tier_rank`, 0022's phantom-card INNER JOIN
-- report-presence law, and 0038's `shield_level = 'elevated'` re-check.
JOIN (
    SELECT
        r.tenant_id,
        r.card_id,
        pg_catalog.min(
            pg_catalog.array_position(
                ARRAY['tripwire_lexicon'::pg_catalog.text,
                      'lep_low_confidence'::pg_catalog.text,
                      'normal'::pg_catalog.text],
                COALESCE(r.intake_priority, 'normal'::pg_catalog.text)
            )
        ) AS tier_rank,
        pg_catalog.bool_or(
            r.shield_level OPERATOR(pg_catalog.=) 'elevated'::pg_catalog.text
        ) AS has_elevated
    FROM spine.reports r
    WHERE r.tenant_id OPERATOR(pg_catalog.=) spine.current_tenant()
    GROUP BY r.tenant_id, r.card_id
) r_agg
  ON r_agg.tenant_id OPERATOR(pg_catalog.=) c.tenant_id
 AND r_agg.card_id OPERATOR(pg_catalog.=) c.card_id
CROSS JOIN caller
WHERE c.tenant_id OPERATOR(pg_catalog.=) spine.current_tenant()
  -- W6-3 existence-scoping (0038 parity, issue #2252).
  -- Re-checks elevation itself (`r_agg.has_elevated`, 0038 belt). Fails
  -- CLOSED on ALL elevated cards when any standing W6-3 session GUC is
  -- non-empty yet unparseable (`caller.has_unparseable`). When a valid reader
  -- claim is active (`caller.has_claim`), fails CLOSED on empty non-NULL
  -- `implicated_refs` (`'{}'`), any NULL / invisible-only element, or any
  -- canonicalized match across all four GUC slots. With no claim set (NULL or
  -- empty '' GUCs), COALESCE(..., false) preserves 0038's aging visibility.
  AND NOT COALESCE(
        COALESCE(r_agg.has_elevated, false)
        AND (
            COALESCE(caller.has_unparseable, false)
            OR (
                COALESCE(caller.has_claim, false)
                AND c.implicated_refs IS NOT NULL
                AND (
                    pg_catalog.cardinality(c.implicated_refs) OPERATOR(pg_catalog.=) 0
                    OR EXISTS (
                        SELECT 1
                        FROM pg_catalog.unnest(c.implicated_refs) AS imp(ref)
                        WHERE imp.ref IS NULL
                           OR spine.canonical_operator_ref(imp.ref) IS NULL
                           OR EXISTS (
                               SELECT 1
                               FROM caller_gucs cg
                               WHERE cg.canon_val OPERATOR(pg_catalog.=) spine.canonical_operator_ref(imp.ref)
                           )
                    )
                )
            )
        ),
        false);

ALTER VIEW spine.card_triage_signals SET (security_invoker = false);
ALTER VIEW spine.card_triage_signals SET (security_barrier = true);

COMMENT ON VIEW spine.card_triage_signals IS
    'The shared triage signal projection. Existing 0022 report-presence, '
    '0113 outage, and 0133 native-refusal floors remain intact. Since 0171 '
    '(issue #2252), elevated cards are also existence-scoped away from any '
    'reader with an unparseable non-empty W6-3 session GUC or whose '
    'canonicalized app.reader_seat, app.operator_ref, '
    'app.reader_operator_id, or app.operator_id matches implicated_refs '
    '(W6-3, 0038 parity, failing closed on empty non-NULL or corrupted '
    'NULL/blank implicated entries when a reader claim is set), with '
    'elevation re-checked, COALESCE(..., false) preserving unset '
    'system-caller visibility, and security_barrier keeping caller quals '
    'above both the tenant belt and the W6-3 shield. No new disclosure or '
    'privilege. A card whose strongest tier is lep_low_confidence also '
    'counts as degraded once it has landed at its deadline (ruling 264).';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0175', '(computed by the apply harness at apply time)');

COMMIT;
