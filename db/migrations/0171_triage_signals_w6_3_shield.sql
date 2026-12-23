-- 0171_triage_signals_w6_3_shield.sql — W6-3 existence-scoping on
-- `spine.card_triage_signals` (issue #2252, Floor-2 [P0]).
--
-- `0038_the_queue_owes_the_implicated_chain_its_silence.sql` paid the W6-3
-- existence-scoping debt on `console.queue`, but `spine.card_triage_signals`
-- (0018 -> 0022 -> 0113 -> 0133) never carried an `implicated_refs` guard.
-- Any operator session with `app.reader_seat` (or `app.operator_ref`,
-- `app.reader_operator_id`, `app.operator_id`) naming an implicated handle or
-- UUID querying `spine.card_triage_signals` directly or via
-- `triage/order.py::triage_order()` received elevated `triage_review`
-- `card_id`s with their `tier` and `floored` flag — disclosing the existence
-- of an elevated report naming them (Floor-2 W6-3 violation).
--
-- THIS MIGRATION CLOSES THAT GAP AT THE VIEW LAYER:
--   1. Defines pure IMMUTABLE `spine.canonical_operator_ref(pg_catalog.text)`
--      (`LANGUAGE sql`, `IMMUTABLE PARALLEL SAFE`, `SET search_path =
--      pg_catalog, pg_temp`, invoker-security, zero `SECURITY DEFINER`, every
--      type/function/operator explicitly qualified against `pg_catalog`).
--      Strips all 137,994 assigned non-Cn invisible/control/whitespace/filler
--      Unicode 16.0 code points, all official Unicode 16.0
--      `Default_Ignorable` Cn ranges (`U+2065`, `U+FFF0..U+FFF8`,
--      `U+E0000..U+E0FFF`), and all 66 Unicode noncharacters (`U+FDD0..U+FDEF`
--      and `U+nFFFE..U+nFFFF` across Planes 0..16, preserving visible `U+FFFC`
--      and `U+FFFD`) BOTH BEFORE and AFTER `pg_catalog.normalize(..., 'NFKC')`,
--      applies PG18 native Unicode casefold via `pg_catalog.casefold(...
--      COLLATE pg_catalog."pg_unicode_fast") COLLATE pg_catalog."default"`,
--      performs non-recursive arbitrary-depth outer wrapper peeling (`{`, `}`,
--      `urn:uuid:`, `uuid:`, `urn:`) without collapsing interior braces, and
--      canonicalizes dashed or compact 32-hex UUIDs to lowercase `8-4-4-4-12`
--      while leaving non-UUID handles intact. Exact parity with
--      `packages/spine/triage/order.py::canonical_operator_ref` and
--      `packages/spine/console/ledger.py::_canonical_seat_ref_parts`. Uses
--      explicit `E'...'` regex escape literal and zero-backslash plain
--      literals so behavior is invariant under any backslash setting.
--   2. Replaces `spine.card_triage_signals` preserving all seven columns,
--      types, column order, `0022` report-presence law, `0113` outage floor,
--      and `0133` native-refusal floor verbatim, while:
--        - folding the three correlated `spine.reports` scans (`tier_rank`,
--          `0022` report-presence, and `0038` elevation re-check) into a single
--          tenant-scoped `GROUP BY` INNER JOIN (`r_agg`) and hoisting the four
--          GUC canonicalizations into materialized `caller_gucs` / `caller` CTEs;
--        - adding explicit tenant belt `c.tenant_id OPERATOR(pg_catalog.=)
--          spine.current_tenant()`;
--        - adding W6-3 existence-scoping re-checking elevation itself
--          (`r_agg.has_elevated`, 0038 belt) and:
--            * failing CLOSED on ALL elevated cards whenever any of the four
--              standing W6-3 session GUCs is non-empty (`<> ''`) yet
--              canonicalizes to NULL (`has_unparseable`, e.g. whitespace or
--              invisible/filler-only spoofing, even when paired with a valid
--              bystander claim);
--            * failing CLOSED when a valid reader claim is present and
--              `c.implicated_refs` is empty non-NULL (`'{}'::text[]`) or
--              contains any NULL / invisible-only element or matches any
--              canonicalized caller GUC across all four slots (`app.reader_seat`,
--              `app.operator_ref`, `app.reader_operator_id`, `app.operator_id`);
--        - preserving 0038's `COALESCE(..., false)` fail direction for World-0
--          unset / empty (`NULL` or `''`) system callers so aging visibility
--          stands untouched;
--        - re-issuing `OWNER TO spine_console_owner`, `security_invoker =
--          false`, and `security_barrier = true` (`CREATE OR REPLACE VIEW`
--          erases reloptions, and `security_barrier` keeps leaky caller quals
--          above both the tenant belt and the W6-3 shield).
--   3. Re-issues `console.queue` preserving every column name, type, order,
--      `DISTINCT ON`, `ORDER BY`, `0038` W6-3 predicate, `OWNER TO
--      spine_console_owner`, `security_invoker = false`, and 4-state `COMMENT`
--      verbatim, reading `spine.card_triage_signals` through a single
--      `WITH g AS MATERIALIZED (...)` CTE (filtered to non-terminal cards) so
--      PG18 materializes the `security_barrier` view once per query instead
--      of re-evaluating it inside an O(N^2) Nested Loop on un-analyzed tables.
--   4. Emits ZERO new privilege statements: `spine_console_owner` already
--      holds column-level SELECT on `spine.cards.implicated_refs` (0038) and
--      `spine.reports.shield_level` (0017), and `spine_app` /
--      `spine_console_reader` already hold their standing view privileges.
--
-- Forward-only. Fictional register only.

BEGIN;

CREATE OR REPLACE FUNCTION spine.canonical_operator_ref(raw pg_catalog.text)
RETURNS pg_catalog.text
LANGUAGE sql IMMUTABLE PARALLEL SAFE
SET search_path = pg_catalog, pg_temp AS $fn$
    WITH
    consts(strip_re) AS (
        VALUES (
            -- Full Unicode 16.0 parity with `console.ledger._is_stripped_seat_char`
            -- across all 137,994 assigned non-Cn stripped code points, all official
            -- Unicode 16.0 Default_Ignorable Cn ranges (U+2065,
            -- U+FFF0..U+FFF8, U+E0000..U+E0FFF), and all 66 Unicode noncharacters
            -- (U+FDD0..U+FDEF and U+nFFFE..U+nFFFF across Planes 0..16, leaving
            -- visible U+FFFC and U+FFFD untouched).
            E'[\u0001-\u0020\u007F-\u00A0\u00AD\u0600-\u0605\u061C\u06DD\u070F\u0890-\u0891\u08E2\u1680\u180E\u2000-\u200F\u2028-\u202F\u205F-\u206F\u3000\uE000-\uF8FF\uFEFF\uFFF9-\uFFFB\U000110BD\U000110CD\U00013430-\U0001343F\U0001BCA0-\U0001BCA3\U0001D173-\U0001D17A\U000E0001\U000E0020-\U000E007F\U000F0000-\U000FFFFF\U00100000-\U0010FFFF\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180D\u180F\u3164\uFE00-\uFE0F\uFFA0\U000E0100-\U000E01EF\u2800\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\uFDD0-\uFDEF\uFFF0-\uFFF8\uFFFE-\uFFFF\U0001FFFE-\U0001FFFF\U0002FFFE-\U0002FFFF\U0003FFFE-\U0003FFFF\U0004FFFE-\U0004FFFF\U0005FFFE-\U0005FFFF\U0006FFFE-\U0006FFFF\U0007FFFE-\U0007FFFF\U0008FFFE-\U0008FFFF\U0009FFFE-\U0009FFFF\U000AFFFE-\U000AFFFF\U000BFFFE-\U000BFFFF\U000CFFFE-\U000CFFFF\U000DFFFE-\U000DFFFF\U000E0000-\U000E0FFF\U000EFFFE-\U000EFFFF]+'::pg_catalog.text
        )
    ),
    cleaned(s) AS (
        SELECT CASE
            WHEN raw IS NULL THEN NULL::pg_catalog.text
            ELSE NULLIF(
                pg_catalog.regexp_replace(
                    pg_catalog.normalize(
                        pg_catalog.regexp_replace(
                            raw,
                            c.strip_re,
                            ''::pg_catalog.text,
                            'g'::pg_catalog.text
                        ),
                        'NFKC'::pg_catalog.text
                    ),
                    c.strip_re,
                    ''::pg_catalog.text,
                    'g'::pg_catalog.text
                ),
                ''::pg_catalog.text
            )
        END
        FROM consts c
    ),
    folded(s) AS (
        SELECT CASE
            WHEN cl.s IS NULL THEN NULL::pg_catalog.text
            ELSE NULLIF(
                pg_catalog.casefold(cl.s COLLATE pg_catalog."pg_unicode_fast")
                    COLLATE pg_catalog."default",
                ''::pg_catalog.text
            )
        END
        FROM cleaned cl
    ),
    unwrapped(s, u) AS (
        SELECT
            f.s,
            CASE
                WHEN f.s IS NULL THEN NULL::pg_catalog.text
                ELSE pg_catalog.regexp_replace(
                    pg_catalog.regexp_replace(
                        f.s,
                        '^(?:[{}]|urn:uuid:|uuid:|urn:)+'::pg_catalog.text,
                        ''::pg_catalog.text
                    ),
                    '[{}]+$'::pg_catalog.text,
                    ''::pg_catalog.text
                )
            END
        FROM folded f
    )
    SELECT CASE
        WHEN uw.s IS NULL THEN NULL::pg_catalog.text
        WHEN uw.u OPERATOR(pg_catalog.~) '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'::pg_catalog.text
             OR uw.u OPERATOR(pg_catalog.~) '^[0-9a-f]{32}$'::pg_catalog.text
        THEN uw.u::pg_catalog.uuid::pg_catalog.text
        ELSE uw.s
    END
    FROM unwrapped uw
$fn$;

COMMENT ON FUNCTION spine.canonical_operator_ref(pg_catalog.text) IS
    'Canonicalize an operator handle, seat ref, or UUID for W6-3 '
    'implicated_refs comparison (0171, issue #2252). Strips all 137,994 '
    'assigned non-Cn invisible, control, whitespace, and blank-filler '
    'Unicode 16.0 code points plus Default_Ignorable Cn ranges and all 66 '
    'noncharacters both BEFORE and AFTER NFKC normalization, applies PG18 '
    'Unicode casefold via pg_catalog.casefold(... COLLATE '
    'pg_catalog."pg_unicode_fast"), runs non-recursive outer wrapper peeling '
    '(braces and urn:uuid:/uuid:/urn: prefixes without collapsing interior '
    'braces), and canonicalizes dashed or 32-hex UUIDs to lowercase '
    '8-4-4-4-12 while leaving non-UUID handles intact. IMMUTABLE, PARALLEL '
    'SAFE, pinned pg_catalog-first resolution, invoker-security.';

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

ALTER VIEW spine.card_triage_signals OWNER TO spine_console_owner;
-- `CREATE OR REPLACE VIEW` erases reloptions — re-issue both every time.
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
    'privilege.';

-- Re-issue `console.queue` preserving every column, type, order, DISTINCT ON,
-- ORDER BY, 0038 W6-3 predicate, owner, reloption, and comment verbatim while
-- materializing `spine.card_triage_signals` once per query (`WITH g AS
-- MATERIALIZED`) so PG18 does not re-evaluate the security_barrier view inside
-- an O(N^2) Nested Loop on un-analyzed tables.
CREATE OR REPLACE VIEW console.queue AS
WITH g AS MATERIALIZED (
    SELECT tenant_id, card_id, tier_rank, degraded, refused
    FROM spine.card_triage_signals
    WHERE base <> ALL (ARRAY['resolved', 'closed_unverified',
                             'closed_not_campus', 'merged'])
)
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
JOIN g
  ON g.tenant_id = c.tenant_id AND g.card_id = c.card_id
WHERE r.tenant_id = spine.current_tenant()
  AND c.base <> ALL (ARRAY['resolved', 'closed_unverified',
                           'closed_not_campus', 'merged'])
  AND NOT COALESCE(
        c.implicated_refs IS NOT NULL
        AND EXISTS (SELECT 1 FROM spine.reports e
                    WHERE e.tenant_id = c.tenant_id
                      AND e.card_id = c.card_id
                      AND e.shield_level = 'elevated')
        AND current_setting('app.reader_seat', true)
              = ANY (c.implicated_refs),
        false)
ORDER BY c.card_id,
         CASE r.intake_priority
             WHEN 'tripwire_lexicon'   THEN 0
             WHEN 'lep_low_confidence' THEN 1
             ELSE 2
         END,
         r.received_at, r.report_id;

ALTER VIEW console.queue OWNER TO spine_console_owner;
ALTER VIEW console.queue SET (security_invoker = false);

COMMENT ON VIEW console.queue IS
    'THE OPERATOR WORK QUEUE — one row per non-terminal card, through a '
    'DEFINER view owned by an unprivileged role that cannot read '
    'reporter_ref or person_ref. `assist_state` is one of FOUR: '
    'understood / declined / raw_degraded / not_run — read from what was '
    'SEALED and never from live breaker health. `declined` is a run the '
    'model COMPLETED and handed back (needs_operator, or gated at U1); '
    '`raw_degraded` is a run it could not answer at all and it wins over '
    'both, because the operator is looking at a card whose understanding '
    'is in doubt and the doubt is the fact that governs. Presumed is '
    'never shown as confirmed. An ELEVATED card''s row is additionally '
    'withheld from a reader claiming a seat in its recorded implicated '
    'chain (W6-3 existence-scoping, 0038): the window that would tell '
    'the implicated person a report about them exists is not opened by '
    'this view. With no seat context the row is shown — 0015''s '
    'aging-harm judgment stands.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0171', '(computed by the apply harness at apply time)');

COMMIT;
