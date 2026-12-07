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
--      and `0133` native-refusal floor verbatim, while adding:
--        - explicit tenant belt `c.tenant_id = spine.current_tenant()`;
--        - W6-3 existence-scoping re-checking elevation itself
--          (`e.shield_level = 'elevated'`, 0038 belt) and matching
--          canonicalized caller claims across all four standing GUC slots
--          (`app.reader_seat`, `app.operator_ref`, `app.reader_operator_id`,
--          `app.operator_id`) against canonicalized `c.implicated_refs`;
--        - 0038's `COALESCE(..., false)` fail direction so unset/blank/Cf-only
--          system callers retain aging visibility;
--        - `OWNER TO spine_console_owner`, `security_invoker = false`, and
--          `security_barrier = true` (`CREATE OR REPLACE VIEW` erases
--          reloptions, and `security_barrier` keeps leaky caller quals above
--          both the tenant belt and the W6-3 shield).
--   3. Emits ZERO new GRANTs: `spine_console_owner` already holds column-level
--      SELECT on `spine.cards.implicated_refs` (0038) and
--      `spine.reports.shield_level` (0017), and `spine_app` already holds
--      SELECT on `spine.card_triage_signals` and EXECUTE on `spine.*`
--      functions via 0116 default privileges.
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
WHERE c.tenant_id OPERATOR(pg_catalog.=) spine.current_tenant()
  -- THE CARD MUST CARRY A REPORT (0022's phantom law, unchanged).
  AND EXISTS (SELECT 1 FROM spine.reports r2
              WHERE r2.tenant_id OPERATOR(pg_catalog.=) c.tenant_id
                AND r2.card_id OPERATOR(pg_catalog.=) c.card_id)
  -- W6-3 existence-scoping (0038 parity, issue #2252).
  -- Re-checks elevation itself (0038 belt) and matches canonicalized caller
  -- claims across all four standing W6-3 GUC slots against canonicalized
  -- entries of `spine.cards.implicated_refs`. With no claim set (or blank /
  -- Cf-only), COALESCE(..., false) preserves 0038's fail direction.
  AND NOT COALESCE(
        c.implicated_refs IS NOT NULL
        AND EXISTS (SELECT 1 FROM spine.reports e
                    WHERE e.tenant_id OPERATOR(pg_catalog.=) c.tenant_id
                      AND e.card_id OPERATOR(pg_catalog.=) c.card_id
                      AND e.shield_level OPERATOR(pg_catalog.=) 'elevated'::pg_catalog.text)
        AND EXISTS (
            SELECT 1
            FROM pg_catalog.unnest(c.implicated_refs) AS imp(ref)
            WHERE spine.canonical_operator_ref(imp.ref) IS NOT NULL
              AND spine.canonical_operator_ref(imp.ref) OPERATOR(pg_catalog.=) ANY (ARRAY[
                  spine.canonical_operator_ref(
                      pg_catalog.current_setting('app.reader_seat'::pg_catalog.text, true)),
                  spine.canonical_operator_ref(
                      pg_catalog.current_setting('app.operator_ref'::pg_catalog.text, true)),
                  spine.canonical_operator_ref(
                      pg_catalog.current_setting('app.reader_operator_id'::pg_catalog.text, true)),
                  spine.canonical_operator_ref(
                      pg_catalog.current_setting('app.operator_id'::pg_catalog.text, true))
              ])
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

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
