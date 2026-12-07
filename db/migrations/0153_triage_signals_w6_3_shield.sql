-- 0153_triage_signals_w6_3_shield.sql — W6-3 existence-scoping on
-- `spine.card_triage_signals` (issue #2252, Floor-2 [P0]; logical slot 0161
-- once stacked atop #2109/#2223, shipped at 0153 on base 47db9384).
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
--      (`SET search_path = pg_catalog, pg_temp`, NOT `SECURITY DEFINER`,
--      `pg_temp` explicitly last, every type/function/operator schema-qualified
--      against `pg_catalog`). Strips all 170 Unicode 16.0 `Cf` format code
--      points BEFORE `pg_catalog.normalize(..., 'NFKC')`, trims all 29 Python
--      `str.isspace()` code points, applies PG18 native Unicode casefold via
--      `pg_catalog.casefold(... COLLATE pg_catalog."pg_unicode_fast")`, runs
--      bounded `WITH RECURSIVE` wrapper unwrapping (balanced `{...}` and
--      repeated `urn:uuid:` / `uuid:` / `urn:` prefixes, depth < 16), and
--      canonicalizes dashed or compact 32-hex UUIDs to lowercase `8-4-4-4-12`
--      while leaving non-UUID handles intact. Exact parity with
--      `packages/spine/triage/order.py::canonical_operator_ref`.
--   2. Replaces `spine.card_triage_signals` preserving all seven columns,
--      types, column order, `0022` report-presence law, `0113` outage floor,
--      and `0133` native-refusal floor verbatim, while:
--        - folding the three correlated `spine.reports` scans (`tier_rank`,
--          `0022` report-presence, and `0038` elevation re-check) into a single
--          tenant-scoped `GROUP BY` INNER JOIN (`r_agg`) and hoisting the four
--          GUC canonicalizations into a single materialized `caller` CTE;
--        - adding explicit tenant belt `c.tenant_id = spine.current_tenant()`;
--        - adding W6-3 existence-scoping re-checking elevation itself
--          (`r_agg.has_elevated`, 0038 belt) and matching canonicalized caller
--          claims across all four standing GUC slots (`app.reader_seat`,
--          `app.operator_ref`, `app.reader_operator_id`, `app.operator_id`)
--          against canonicalized `c.implicated_refs`;
--        - preserving 0038's `COALESCE(..., false)` fail direction so
--          unset/blank/Cf-only system callers retain aging visibility;
--        - re-issuing `OWNER TO spine_console_owner`, `security_invoker =
--          false`, and `security_barrier = true` (`CREATE OR REPLACE VIEW`
--          erases reloptions, and `security_barrier` keeps leaky caller quals
--          above both the tenant belt and the W6-3 shield).
--   3. Re-issues `console.queue` preserving every column name, type, order,
--      `DISTINCT ON`, `ORDER BY`, `0038` W6-3 predicate, `OWNER TO
--      spine_console_owner`, `security_invoker = false`, and `COMMENT`
--      verbatim, reading `spine.card_triage_signals` through a single
--      `WITH g AS MATERIALIZED (...)` CTE (filtered to non-terminal cards) so
--      PG18 materializes the `security_barrier` view once per query instead
--      of re-evaluating it inside an O(N^2) Nested Loop on un-analyzed tables.
--   4. Emits ZERO new GRANTs: `spine_console_owner` already holds column-level
--      SELECT on `spine.cards.implicated_refs` (0038) and
--      `spine.reports.shield_level` (0017), and `spine_app` /
--      `spine_console_reader` already hold their standing view privileges.
--
-- Forward-only. Fictional register only.

BEGIN;

CREATE OR REPLACE FUNCTION spine.canonical_operator_ref(raw pg_catalog.text)
RETURNS pg_catalog.text
LANGUAGE sql IMMUTABLE PARALLEL SAFE
SET search_path = pg_catalog, pg_temp AS $fn$
    WITH RECURSIVE
    consts(ws, cf_re) AS (
        VALUES (
            -- All 29 Python str.isspace() code points:
            -- 0x09..0x0d, 0x1c..0x1f, 0x20, 0x85, 0xa0, 0x1680,
            -- 0x2000..0x200a, 0x2028..0x2029, 0x202f, 0x205f, 0x3000.
            pg_catalog.concat(pg_catalog.chr(9), pg_catalog.chr(10), pg_catalog.chr(11), pg_catalog.chr(12), pg_catalog.chr(13), pg_catalog.chr(28), pg_catalog.chr(29), pg_catalog.chr(30), pg_catalog.chr(31), pg_catalog.chr(32), pg_catalog.chr(133), pg_catalog.chr(160), pg_catalog.chr(5760), pg_catalog.chr(8192), pg_catalog.chr(8193), pg_catalog.chr(8194), pg_catalog.chr(8195), pg_catalog.chr(8196), pg_catalog.chr(8197), pg_catalog.chr(8198), pg_catalog.chr(8199), pg_catalog.chr(8200), pg_catalog.chr(8201), pg_catalog.chr(8202), pg_catalog.chr(8232), pg_catalog.chr(8233), pg_catalog.chr(8239), pg_catalog.chr(8287), pg_catalog.chr(12288))::pg_catalog.text,
            -- All 170 Unicode 16.0 Cf (Format) code points, stripped BEFORE NFKC.
            pg_catalog.concat('['::pg_catalog.text, pg_catalog.chr(173), pg_catalog.chr(1536), '-'::pg_catalog.text, pg_catalog.chr(1541), pg_catalog.chr(1564), pg_catalog.chr(1757), pg_catalog.chr(1807), pg_catalog.chr(2192), '-'::pg_catalog.text, pg_catalog.chr(2193), pg_catalog.chr(2274), pg_catalog.chr(6158), pg_catalog.chr(8203), '-'::pg_catalog.text, pg_catalog.chr(8207), pg_catalog.chr(8234), '-'::pg_catalog.text, pg_catalog.chr(8238), pg_catalog.chr(8288), '-'::pg_catalog.text, pg_catalog.chr(8292), pg_catalog.chr(8294), '-'::pg_catalog.text, pg_catalog.chr(8303), pg_catalog.chr(65279), pg_catalog.chr(65529), '-'::pg_catalog.text, pg_catalog.chr(65531), pg_catalog.chr(69821), pg_catalog.chr(69837), pg_catalog.chr(78896), '-'::pg_catalog.text, pg_catalog.chr(78911), pg_catalog.chr(113824), '-'::pg_catalog.text, pg_catalog.chr(113827), pg_catalog.chr(119155), '-'::pg_catalog.text, pg_catalog.chr(119162), pg_catalog.chr(917505), pg_catalog.chr(917536), '-'::pg_catalog.text, pg_catalog.chr(917631), ']'::pg_catalog.text)::pg_catalog.text
        )
    ),
    stripped(s) AS (
        SELECT CASE
            WHEN raw IS NULL THEN NULL::pg_catalog.text
            ELSE pg_catalog.regexp_replace(
                raw,
                c.cf_re,
                ''::pg_catalog.text,
                'g'::pg_catalog.text
            )
        END
        FROM consts c
    ),
    base(s) AS (
        SELECT CASE
            WHEN st.s IS NULL THEN NULL::pg_catalog.text
            ELSE NULLIF(
                pg_catalog.btrim(
                    pg_catalog.normalize(st.s, 'NFKC'::pg_catalog.text),
                    c.ws
                ),
                ''::pg_catalog.text
            )
        END
        FROM stripped st
        CROSS JOIN consts c
    ),
    folded(s) AS (
        SELECT CASE
            WHEN b.s IS NULL THEN NULL::pg_catalog.text
            ELSE NULLIF(
                pg_catalog.btrim(
                    pg_catalog.casefold(b.s COLLATE pg_catalog."pg_unicode_fast")
                        COLLATE pg_catalog."default",
                    c.ws
                ),
                ''::pg_catalog.text
            )
        END
        FROM base b
        CROSS JOIN consts c
    ),
    unwrap(u, depth) AS (
        SELECT f.s, 0::pg_catalog.int4
        FROM folded f
        WHERE f.s IS NOT NULL
        UNION ALL
        SELECT
            CASE
                WHEN pg_catalog.length(w.u) OPERATOR(pg_catalog.>=) 2
                     AND pg_catalog.left(w.u, 1) OPERATOR(pg_catalog.=) '{'::pg_catalog.text
                     AND pg_catalog.right(w.u, 1) OPERATOR(pg_catalog.=) '}'::pg_catalog.text
                THEN pg_catalog.btrim(
                    pg_catalog.substr(
                        w.u,
                        2,
                        pg_catalog.length(w.u) OPERATOR(pg_catalog.-) 2
                    ),
                    c.ws
                )
                WHEN pg_catalog.left(w.u, 9) OPERATOR(pg_catalog.=) 'urn:uuid:'::pg_catalog.text
                THEN pg_catalog.btrim(pg_catalog.substr(w.u, 10), c.ws)
                WHEN pg_catalog.left(w.u, 5) OPERATOR(pg_catalog.=) 'uuid:'::pg_catalog.text
                THEN pg_catalog.btrim(pg_catalog.substr(w.u, 6), c.ws)
                WHEN pg_catalog.left(w.u, 4) OPERATOR(pg_catalog.=) 'urn:'::pg_catalog.text
                THEN pg_catalog.btrim(pg_catalog.substr(w.u, 5), c.ws)
            END,
            w.depth OPERATOR(pg_catalog.+) 1
        FROM unwrap w
        CROSS JOIN consts c
        WHERE w.depth OPERATOR(pg_catalog.<) 16
          AND (
              (pg_catalog.length(w.u) OPERATOR(pg_catalog.>=) 2
               AND pg_catalog.left(w.u, 1) OPERATOR(pg_catalog.=) '{'::pg_catalog.text
               AND pg_catalog.right(w.u, 1) OPERATOR(pg_catalog.=) '}'::pg_catalog.text)
              OR pg_catalog.left(w.u, 9) OPERATOR(pg_catalog.=) 'urn:uuid:'::pg_catalog.text
              OR pg_catalog.left(w.u, 5) OPERATOR(pg_catalog.=) 'uuid:'::pg_catalog.text
              OR pg_catalog.left(w.u, 4) OPERATOR(pg_catalog.=) 'urn:'::pg_catalog.text
          )
    ),
    final_u(u) AS (
        SELECT w.u
        FROM unwrap w
        ORDER BY w.depth DESC
        LIMIT 1
    )
    SELECT CASE
        WHEN f.s IS NULL THEN NULL::pg_catalog.text
        WHEN fu.u OPERATOR(pg_catalog.~) '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'::pg_catalog.text
             OR fu.u OPERATOR(pg_catalog.~) '^[0-9a-f]{32}$'::pg_catalog.text
        THEN fu.u::pg_catalog.uuid::pg_catalog.text
        ELSE f.s
    END
    FROM folded f
    LEFT JOIN final_u fu ON true
$fn$;

COMMENT ON FUNCTION spine.canonical_operator_ref(pg_catalog.text) IS
    'Canonicalize an operator handle, seat ref, or UUID for W6-3 '
    'implicated_refs comparison (0153, issue #2252). Strips all 170 Unicode '
    '16.0 Cf format code points BEFORE NFKC normalization, trims all 29 '
    'Python str.isspace() code points, applies PG18 Unicode casefold via '
    'pg_catalog.casefold(... COLLATE pg_catalog."pg_unicode_fast"), runs '
    'bounded WITH RECURSIVE unwrapping (balanced {...} and repeated '
    'urn:uuid:/uuid:/urn: prefixes, depth < 16), and canonicalizes dashed or '
    '32-hex UUIDs to lowercase 8-4-4-4-12 while leaving non-UUID handles '
    'intact. IMMUTABLE, PARALLEL SAFE, SET search_path = pg_catalog, pg_temp, '
    'invoker-security (standard_conforming_strings = on enforced by migrate.py).';

CREATE OR REPLACE VIEW spine.card_triage_signals AS
WITH caller(claims) AS MATERIALIZED (
    SELECT ARRAY[
        spine.canonical_operator_ref(
            pg_catalog.current_setting('app.reader_seat'::pg_catalog.text, true)),
        spine.canonical_operator_ref(
            pg_catalog.current_setting('app.operator_ref'::pg_catalog.text, true)),
        spine.canonical_operator_ref(
            pg_catalog.current_setting('app.reader_operator_id'::pg_catalog.text, true)),
        spine.canonical_operator_ref(
            pg_catalog.current_setting('app.operator_id'::pg_catalog.text, true))
    ]::pg_catalog.text[]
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
  -- Re-checks elevation itself (`r_agg.has_elevated`, 0038 belt) and matches
  -- canonicalized caller claims across all four standing W6-3 GUC slots
  -- against canonicalized entries of `spine.cards.implicated_refs`. With no
  -- claim set (or blank / Cf-only), COALESCE(..., false) preserves 0038's
  -- fail direction.
  AND NOT COALESCE(
        c.implicated_refs IS NOT NULL
        AND COALESCE(r_agg.has_elevated, false)
        AND EXISTS (
            SELECT 1
            FROM pg_catalog.unnest(c.implicated_refs) AS imp(ref)
            WHERE spine.canonical_operator_ref(imp.ref) IS NOT NULL
              AND spine.canonical_operator_ref(imp.ref) OPERATOR(pg_catalog.=) ANY (caller.claims)
        ),
        false);

ALTER VIEW spine.card_triage_signals OWNER TO spine_console_owner;
-- `CREATE OR REPLACE VIEW` erases reloptions — re-issue both every time.
ALTER VIEW spine.card_triage_signals SET (security_invoker = false);
ALTER VIEW spine.card_triage_signals SET (security_barrier = true);

COMMENT ON VIEW spine.card_triage_signals IS
    'The shared triage signal projection. Existing 0022 report-presence, '
    '0113 outage, and 0133 native-refusal floors remain intact. Since 0153 '
    '(issue #2252), elevated cards are also existence-scoped away from any '
    'reader whose canonicalized app.reader_seat, app.operator_ref, '
    'app.reader_operator_id, or app.operator_id matches implicated_refs '
    '(W6-3, 0038 parity), with elevation re-checked, COALESCE(..., false) '
    'preserving unset system-caller visibility, and security_barrier keeping '
    'caller quals above both the tenant belt and the W6-3 shield. No new '
    'disclosure or privilege.';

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
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
