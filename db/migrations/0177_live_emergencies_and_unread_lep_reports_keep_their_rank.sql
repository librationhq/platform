-- A LIVE EMERGENCY RANKS 1, AND A REPORT IN A LOW-CONFIDENCE LANGUAGE THAT THE
-- MACHINE HAS NOT READ NEVER RANKS BELOW 2.
--
-- Replaces the view `spine.card_triage_signals` with 0171's text, byte for byte
-- except for two columns. `spine.triage_rank` (0018) makes the rank from them and
-- stays as it is.
--
-- `tier_rank` is 1 while the card's emergency hold is live, that is while
-- `overlay` is `engaged` or `contact_attempted` (#1810). A hold can begin after
-- the report was filed, as when its sender writes an emergency through the
-- receipt, and `intake_priority` keeps what the first words earned. The hold
-- ends when a named person confirms the handoff (`handoff_confirmed`); no other
-- act and no clock ends it, and the card cannot close before.
--
-- On this rule for `tier_rank`. Asked on 28 December 2026 whether a report with a
-- running emergency may always stand first in the staff's queue, until a named
-- person confirms that someone has taken over, the founder answered yes. That is
-- not carried out in full: a running emergency does not stand before every other
-- card. It shares rank 1 with cards that have emergency words, also after a
-- confirmed handoff, and with cards the model refused, all by the card's arrival,
-- not by when the hold began.
--
-- `degraded` is also true when the strongest tier among the card's reports is
-- `lep_low_confidence` and one of these holds:
--   * the card has no usable answer from U1 on record
--     (`understand.step_completed`, step `u1`), so also while the report still
--     waits for its first pass, or for good if it was erased before one;
--   * the card landed at its deadline (`understand.card_landed`, 0114);
--   * a pass's own seal names U1 in `steps_degraded`: that pass did not read the
--     report, even if one before it, cut off, did.
-- The last two outlast a later reading. On this rule for `degraded` alone: ruling
-- 264 decided the landing. Asked on 27 December 2026 whether such a report should
-- keep its promised priority in every case where the machine did not read it (the
-- deadline, a crash, the spending limit), the founder answered yes. Asked on
-- 28 December 2026 whether unread reports from people with limited English may go
-- ahead of earlier ordinary ones, the founder answered yes.
--
-- Our own reading, not asked: a report is unread also when U1 declined or answered
-- off contract, and when a pass failed at U1 after an earlier, killed one had read
-- it.
--
-- The view's owner may already read `overlay` (0017).
-- CREATE OR REPLACE VIEW keeps the owner and the grants and drops the view's
-- options, so both are set again.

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
    -- A live emergency hold, whatever the words of the report earned.
    CASE WHEN c.overlay IN ('engaged', 'contact_attempted') THEN 1
         ELSE COALESCE(r_agg.tier_rank, 3) END AS tier_rank,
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
    -- Ruling 264: low-confidence language (the second position in the array
    -- below) that the machine has not read.
    OR (r_agg.tier_rank = 2
        AND (NOT EXISTS (SELECT 1 FROM spine.event_staging s3
                         WHERE s3.tenant_id = c.tenant_id
                           AND s3.card_id = c.card_id
                           AND s3.literal = 'understand.step_completed'
                           AND s3.payload->>'step' = 'u1')
             OR EXISTS (SELECT 1 FROM spine.event_staging s4
                        WHERE s4.tenant_id = c.tenant_id
                          AND s4.card_id = c.card_id
                          AND s4.literal = 'understand.card_landed')
             OR EXISTS (SELECT 1 FROM spine.event_staging s5
                        WHERE s5.tenant_id = c.tenant_id
                          AND s5.card_id = c.card_id
                          AND s5.literal = 'understand.pipeline_degraded'
                          AND s5.payload->'steps_degraded' @> '"u1"'))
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
    'privilege. Live emergency holds and unread lep_low_confidence cards: '
    'see the header of migration 0177.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0177', '(computed by the apply harness at apply time)');

COMMIT;
