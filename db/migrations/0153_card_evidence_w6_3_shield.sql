-- 0153_card_evidence_w6_3_shield.sql — W6-3 existence-scoping on
-- `console.card_evidence` (issue #2109, Floor-2 [P0]).
--
-- `0038_the_queue_owes_the_implicated_chain_its_silence.sql` paid the W6-3
-- existence-scoping debt on `console.queue` and explicitly recorded
-- `console.card_evidence` as residue. When `console.card_evidence` was
-- replaced in `0124` to fold shreddable AI prose back under `_prose`, it
-- still omitted the W6-3 `implicated_refs` guard — so an implicated
-- operator reading evidence for an elevated card received HTTP 200 with
-- `evidence_withheld = true` rows, opening an existence and elevation
-- oracle.
--
-- THIS MIGRATION CLOSES THAT GAP IN THE VIEW ITSELF:
--   1. Adds pure IMMUTABLE helper `spine.canonical_operator_ref(text)` with
--      `SET search_path = pg_catalog` (NOT `SECURITY DEFINER`: the apply
--      harness bans `SECURITY DEFINER` in every non-system schema). It trims
--      all 29 Python `str.isspace()` code points, folds case, and normalizes
--      `{...}`, `urn:uuid:`, `uuid:`, and compact 32-hex UUID forms to
--      canonical lowercase dashed UUID text — keeping 100% parity with
--      `packages/spine/console/queue.py::canonical_operator_ref`.
--   2. Replaces `console.card_evidence` preserving every column, type, and
--      0030/0124 withholding arm unchanged, while adding W6-3 scoping:
--        - re-checks elevation itself (`shield_level = 'elevated'`) so the
--          0038 belt holds and a default-shield card with `implicated_refs`
--          remains readable;
--        - checks canonicalized caller claims across `app.reader_seat`
--          (0038's standing GUC), `app.operator_ref`, and
--          `app.reader_operator_id` against canonicalized entries of
--          `spine.cards.implicated_refs`;
--        - checks cross-card elevated ancestor reports (0030 + 0038) guarded
--          by `CASE WHEN jsonb_typeof(a.source_refs) = 'array'` so a
--          malformed non-array `source_refs` never raises (0029);
--        - preserves 0038's `COALESCE(..., false)` fail direction when no
--          reader claim is set;
--        - re-issues `OWNER TO spine_console_owner`,
--          `security_invoker = false`, and `security_barrier = true`
--          (`CREATE OR REPLACE VIEW` erases reloptions).
--   3. Emits ZERO new GRANTs: `spine_console_owner` already holds column-
--      level SELECT on `spine.cards (card_id, tenant_id, implicated_refs)`
--      and `spine.reports (report_id, tenant_id, card_id, shield_level)`
--      from 0017 and 0038.
--
-- Forward-only. Fictional register only: no real person data appears here.

BEGIN;

CREATE FUNCTION spine.canonical_operator_ref(raw text) RETURNS text
LANGUAGE plpgsql IMMUTABLE PARALLEL SAFE
SET search_path = pg_catalog, pg_temp AS $fn$
DECLARE
    -- All 29 Python str.isspace() code points:
    -- 0x09..0x0d, 0x1c..0x1f, 0x20, 0x85, 0xa0, 0x1680,
    -- 0x2000..0x200a, 0x2028..0x2029, 0x202f, 0x205f, 0x3000.
    ws CONSTANT text := U&'\0009\000a\000b\000c\000d\001c\001d\001e\001f\0020\0085\00a0\1680\2000\2001\2002\2003\2004\2005\2006\2007\2008\2009\200a\2028\2029\202f\205f\3000';
    -- All 170 Unicode 16.0 Cf (Format) code points:
    cf_re CONSTANT text := '[\u00AD\u0600-\u0605\u061C\u06DD\u070F\u0890-\u0891\u08E2\u180E\u200B-\u200F\u202A-\u202E\u2060-\u2064\u2066-\u206F\uFEFF\uFFF9-\uFFFB\U000110BD\U000110CD\U00013430-\U0001343F\U0001BCA0-\U0001BCA3\U0001D173-\U0001D17A\U000E0001\U000E0020-\U000E007F]';
    s text;
    u text;
BEGIN
    IF raw IS NULL THEN
        RETURN NULL;
    END IF;
    s := pg_catalog.regexp_replace(raw, cf_re, '', 'g');
    s := pg_catalog.normalize(s, 'NFKC');
    s := pg_catalog.btrim(s, ws);
    IF s = '' THEN
        RETURN NULL;
    END IF;
    s := pg_catalog.casefold(s COLLATE pg_catalog."pg_unicode_fast") COLLATE pg_catalog."default";
    u := s;
    LOOP
        IF pg_catalog.length(u) >= 2
           AND pg_catalog.left(u, 1) = '{'
           AND pg_catalog.right(u, 1) = '}' THEN
            u := pg_catalog.btrim(
                pg_catalog.substr(u, 2, pg_catalog.length(u) - 2), ws);
        ELSIF pg_catalog.left(u, 9) = 'urn:uuid:' THEN
            u := pg_catalog.btrim(pg_catalog.substr(u, 10), ws);
        ELSIF pg_catalog.left(u, 5) = 'uuid:' THEN
            u := pg_catalog.btrim(pg_catalog.substr(u, 6), ws);
        ELSE
            EXIT;
        END IF;
    END LOOP;
    IF u OPERATOR(pg_catalog.~) '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
       OR u OPERATOR(pg_catalog.~) '^[0-9a-f]{32}$' THEN
        RETURN u::pg_catalog.uuid::pg_catalog.text;
    END IF;
    RETURN s;
END;
$fn$;

COMMENT ON FUNCTION spine.canonical_operator_ref(text) IS
    'Canonicalize an operator handle, seat ref, or UUID for W6-3 '
    'implicated_refs comparison (0153, issue #2109). Applies NFKC, strips '
    'all 170 Unicode 16.0 Cf format code points, trims all 29 Python '
    'str.isspace() code points, applies full Unicode casefold via '
    'pg_catalog.casefold(... COLLATE pg_catalog."pg_unicode_fast"), and '
    'normalizes {...}, urn:uuid:, uuid:, and compact 32-hex UUID forms to '
    'canonical lowercase dashed UUID text while leaving non-UUID handles '
    'intact. IMMUTABLE, PARALLEL SAFE, SET search_path = pg_catalog, pg_temp, '
    'invoker-security. Exact parity with '
    'packages/spine/console/queue.py::canonical_operator_ref.';

CREATE OR REPLACE VIEW console.card_evidence AS
SELECT
    a.card_id,
    a.step,
    a.model_id,
    a.model_version,
    a.confidence,
    a.latency_ms,
    a.created_at,
    w.withheld AS evidence_withheld,
    CASE WHEN w.withheld THEN NULL
         WHEN p.run_id IS NULL THEN a.output
         ELSE a.output || jsonb_build_object('_prose', p.prose)
    END AS claim,
    CASE WHEN w.withheld THEN NULL ELSE a.prompt_hash END AS prompt_hash
FROM spine.ai_runs a
JOIN spine.cards c
  ON c.tenant_id = a.tenant_id
 AND c.card_id = a.card_id
LEFT JOIN spine.ai_prose p
       ON p.tenant_id = a.tenant_id
      AND p.run_id = a.run_id
CROSS JOIN LATERAL (
    SELECT CASE
        -- (0) THIS card's own content was crypto-shredded.
        WHEN EXISTS (SELECT 1 FROM spine.dek_registry d
                     WHERE d.tenant_id = a.tenant_id
                       AND d.card_id = a.card_id
                       AND d.shredded_at IS NOT NULL) THEN true
        -- (1) `source_refs` is not an array — withhold, never raise.
        WHEN jsonb_typeof(a.source_refs) <> 'array' THEN true
        -- (2) no ancestry at all.
        WHEN jsonb_array_length(a.source_refs) = 0 THEN true
        -- (3) any ref unparseable, unresolvable, ELEVATED, or living
        --     on a card whose content was SHREDDED (0030/0124).
        WHEN EXISTS (
            SELECT 1
            FROM jsonb_array_elements_text(a.source_refs) AS r(ref)
            LEFT JOIN spine.reports rp
              ON rp.tenant_id = a.tenant_id
             AND rp.report_id = spine.try_uuid(
                     CASE WHEN r.ref LIKE 'report:%'
                          THEN substring(r.ref from 8) END)
            LEFT JOIN spine.dek_registry d2
              ON d2.tenant_id = a.tenant_id
             AND d2.card_id = rp.card_id
             AND d2.shredded_at IS NOT NULL
            WHERE rp.report_id IS NULL
               OR rp.shield_level = 'elevated'
               OR d2.card_id IS NOT NULL) THEN true
        ELSE false
    END AS withheld
    OFFSET 0
) w
WHERE a.tenant_id = spine.current_tenant()
  -- ── W6-3 existence-scoping on the run's card (0038 parity, #2109) ───
  -- Re-checks elevation itself (0038 belt) and matches canonicalized caller
  -- claims across `app.reader_seat`, `app.operator_ref`, and
  -- `app.reader_operator_id`. With no claim set, COALESCE(..., false)
  -- preserves 0038's fail direction (row visible with content withheld).
  AND NOT COALESCE(
        c.implicated_refs IS NOT NULL
        AND EXISTS (SELECT 1 FROM spine.reports e
                    WHERE e.tenant_id = c.tenant_id
                      AND e.card_id = c.card_id
                      AND e.shield_level = 'elevated')
        AND EXISTS (
            SELECT 1
            FROM pg_catalog.unnest(c.implicated_refs) AS imp(ref)
            WHERE spine.canonical_operator_ref(imp.ref) IS NOT NULL
              AND spine.canonical_operator_ref(imp.ref) = ANY (ARRAY[
                  spine.canonical_operator_ref(
                      pg_catalog.current_setting('app.reader_seat', true)),
                  spine.canonical_operator_ref(
                      pg_catalog.current_setting('app.operator_ref', true)),
                  spine.canonical_operator_ref(
                      pg_catalog.current_setting('app.reader_operator_id', true)),
                  spine.canonical_operator_ref(
                      pg_catalog.current_setting('app.operator_id', true))
              ])
        ),
        false)
  -- ── Cross-card elevated ancestor defense-in-depth (0030 + 0038) ─────
  -- Guarded by CASE so a malformed non-array `source_refs` never raises.
  AND NOT COALESCE(
        CASE WHEN jsonb_typeof(a.source_refs) = 'array' THEN
            EXISTS (
                SELECT 1
                FROM jsonb_array_elements_text(a.source_refs) AS r(ref)
                JOIN spine.reports rp
                  ON rp.tenant_id = a.tenant_id
                 AND rp.report_id = spine.try_uuid(
                         CASE WHEN r.ref LIKE 'report:%'
                              THEN substring(r.ref from 8) END)
                JOIN spine.cards c2
                  ON c2.tenant_id = a.tenant_id
                 AND c2.card_id = rp.card_id
                 AND c2.implicated_refs IS NOT NULL
                WHERE EXISTS (
                    SELECT 1 FROM spine.reports e2
                    WHERE e2.tenant_id = c2.tenant_id
                      AND e2.card_id = c2.card_id
                      AND e2.shield_level = 'elevated'
                )
                  AND EXISTS (
                    SELECT 1
                    FROM pg_catalog.unnest(c2.implicated_refs) AS imp2(ref)
                    WHERE spine.canonical_operator_ref(imp2.ref) IS NOT NULL
                      AND spine.canonical_operator_ref(imp2.ref) = ANY (ARRAY[
                          spine.canonical_operator_ref(
                              pg_catalog.current_setting('app.reader_seat', true)),
                          spine.canonical_operator_ref(
                              pg_catalog.current_setting('app.operator_ref', true)),
                          spine.canonical_operator_ref(
                              pg_catalog.current_setting('app.reader_operator_id', true)),
                          spine.canonical_operator_ref(
                              pg_catalog.current_setting('app.operator_id', true))
                      ])
                )
            )
        ELSE false END,
        false);

ALTER VIEW console.card_evidence OWNER TO spine_console_owner;
-- `CREATE OR REPLACE VIEW` erases reloptions — re-issue both every time.
ALTER VIEW console.card_evidence SET (security_invoker = false);
ALTER VIEW console.card_evidence SET (security_barrier = true);

COMMENT ON VIEW console.card_evidence IS
    'WHY the system concluded what it did, per U-step. `claim` is the '
    'run''s `output` jsonb AS SEALED, with the prose that seal withheld '
    'folded back under `_prose` from spine.ai_prose — the shreddable '
    'home 0124 gave it, so an operator reads a rationale that a member''s '
    'erasure can still reach. The shield is NEVER stamped: '
    '`evidence_withheld` resolves at READ time and FAILS CLOSED when '
    'THIS card was crypto-shredded, when `source_refs` is not an array, '
    'when the ancestry is empty, or when any ancestor is unparseable, '
    'unresolvable, currently ELEVATED, or LIVES ON A SHREDDED CARD (X-2 '
    'read-time; the cross-card shred was 0029''s own gap). `claim`, its '
    '`_prose`, and `prompt_hash` withhold together: a digest over '
    'withheld content is a confirmation oracle (AC-16). For an ELEVATED '
    'card (or a run citing an elevated ancestor card), rows are suppressed '
    'from any reader whose canonicalized `app.reader_seat`, '
    '`app.operator_ref`, or `app.reader_operator_id` matches the card''s '
    '`implicated_refs` (W6-3 existence-scoping, 0038 parity, 0153/#2109); '
    'elevation is re-checked so default-shield cards remain visible, and '
    'with no claim set COALESCE(..., false) preserves 0038''s fail '
    'direction. `security_barrier` keeps a caller''s leaky qual above '
    'both the tenant belt and the W6-3 existence shield.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
