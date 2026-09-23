-- 0029_the_shield_learns_about_shredding.sql — the fifth door's P1-A,
-- P1-B, P2-D, P2-E, P3-F, P3-G, in one forward act. `0028` is never
-- edited: an applied migration is a fact about what ran.
--
-- ── P1-A · THE SEVENTH RE-CREATION, AND THE GRAVEST ───────────────────
-- `0028` withheld on exactly one condition: an ancestor is `elevated`.
-- **A SHREDDED ancestor is not elevated.** A door measured it live, on a
-- real shred performed with `envelope.shred_envelope`'s own statements:
--
--     console.queue      → content_shredded = true,  content withheld
--     console.card_evidence → evidence_withheld = FALSE
--                             claim = {...}, prompt_hash = 0x01…
--
-- A member exercises erasure. The shred reports SUCCESS. And this view
-- hands a non-cleared operator the model's paraphrase of her words AND
-- **an unsalted sha256 over the prompt that contained them verbatim** —
-- which `runs.prompt_hash`'s own docstring already indicted: *"an
-- adversary with read access and a candidate report can confirm it
-- here."* `spine.ai_runs` is immutable-at-rest (0007 R4), so that digest
-- **can never be scrubbed**.
--
-- This is precisely the class `0021_shred_from_the_record.sql` cured on
-- `console.queue` — "the console denied it had happened" — and the P0
-- `runs.py` records, where a model's paraphrase outlived a successful
-- shred. **`0028` made that residue readable and did not carry the
-- shred signal across.** Seven times now a cure in this goal has
-- re-created a defect it or a sibling had just fixed.
--
-- **AND IT IS STRICTLY GRAVER THAN THE ELEVATED CASE.** For elevated
-- content the bytes still exist and the shield is policy; for shredded
-- content the whole guarantee is that the bytes are GONE. Withholding
-- is the weaker remedy here and it is the one available.
--
-- No new grant is needed: `0021` already gave the owner
-- `(tenant_id, card_id, shredded_at)` on `spine.dek_registry`.
--
-- ── P1-B · THE TENANT BELT WAS REACHABLE BY A LEAKY QUAL ──────────────
-- `0024` states the repo's law: `console.queue`'s `DISTINCT ON` +
-- windows "make this view non-flattenable — which is the very property
-- that keeps the tenant belt un-bypassable under a leaky-qual attack (a
-- door proved that too)." **`card_evidence` was the only console view
-- without that accident of shape.** A door flattened it to a bare
-- `Seq Scan on spine.ai_runs` whose Filter carried the caller's cheap
-- leaky function AND the belt in one qual list, cost-ordered — and
-- printed another tenant's row.
--
-- **The cure is the mechanism POSTGRES BUILT FOR THIS, not another
-- accident of shape:** `security_barrier = true`. Non-flattenability
-- protects `console.queue` by luck of its `DISTINCT ON`; a barrier
-- protects by declaration, and says what it is for. RLS holds the line
-- today (the owner is NOSUPERUSER/NOBYPASSRLS) — but the belt is
-- precisely the layer that must survive when RLS does not, which is
-- what `0017`'s own header promises: "If some future hand grants the
-- owner BYPASSRLS … the predicate still holds." It did not. Now it
-- does, and `test_console.py` witnesses it UNDER BYPASSRLS, because a
-- belt tested only while RLS works is not tested at all.
--
-- ── P2-D · A FOURTH FAIL-CLOSED SHAPE, AND IT WAS FATAL ───────────────
-- `source_refs` that is not a JSON array at all. `jsonb_array_length`
-- RAISES on it, and the row cannot be deleted (0007 R4), so **one bad
-- row denied `console.card_evidence` to the entire tenant, forever.**
-- The migration's own doctrine says such a row must WITHHOLD, not
-- explode. Now it does.
--
-- **THE ORDER OF THE TESTS IS LOAD-BEARING AND IS A `CASE`, NOT `OR`.**
-- `jsonb_typeof(...) <> 'array' OR jsonb_array_length(...) = 0` would
-- rely on `OR` short-circuiting left to right, which PostgreSQL does
-- not guarantee — the same assumption that has bitten this repo twice.
-- A `CASE` chain evaluates its arms in order by definition, so the
-- array test genuinely guards the length test and the elements walk.
--
-- ── P2-E · A CLAIM IN `0028`'s OWN HEADER THAT WAS FALSE ──────────────
-- It said "the raw `output` blob is absent … the rendered claim is the
-- evidence, the blob is the wreckage." **There is no rendering step.**
-- `claim` IS `a.output`, renamed. Corrected in the comment below rather
-- than left to flatter the design — the same class this goal cured two
-- commits earlier and re-created here.
--
-- ── P3-F · THE LATERAL WAS DEFEATED ───────────────────────────────────
-- `w.withheld` is referenced three times, so the planner inlined it
-- three times: three SubPlans, each looping per row (~2.9× cost
-- measured). `OFFSET 0` is the documented fence that makes the subquery
-- compute once.
--
-- ── P3-G · A NARROWER EXCEPTION ───────────────────────────────────────
-- `WHEN others` is wider than the body can raise. `RETURN t::uuid`
-- realistically raises only `invalid_text_representation`; naming it
-- stops the handler silently absorbing a class nobody has thought
-- about. (`IMMUTABLE` and `STRICT` were both verified HONEST by the
-- door: `provolatile='i'`, `proisstrict=true`, `uuid_in` immutable.)

BEGIN;

CREATE OR REPLACE FUNCTION spine.try_uuid(t text) RETURNS uuid
LANGUAGE plpgsql IMMUTABLE STRICT AS $$
BEGIN
    RETURN t::uuid;
EXCEPTION WHEN invalid_text_representation THEN
    RETURN NULL;
END;
$$;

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
    CASE WHEN w.withheld THEN NULL ELSE a.output END AS claim,
    CASE WHEN w.withheld THEN NULL ELSE a.prompt_hash END AS prompt_hash
FROM spine.ai_runs a
CROSS JOIN LATERAL (
    -- A `CASE` CHAIN, NEVER AN `OR` CHAIN: each arm guards the next,
    -- and PostgreSQL guarantees CASE's order where it guarantees
    -- nothing about `OR`'s.
    SELECT CASE
        -- (0) THE CARD'S CONTENT WAS CRYPTO-SHREDDED. First, because it
        -- is the strongest fact available: the bytes are gone and this
        -- row is their residue.
        WHEN EXISTS (SELECT 1 FROM spine.dek_registry d
                     WHERE d.tenant_id = a.tenant_id
                       AND d.card_id = a.card_id
                       AND d.shredded_at IS NOT NULL) THEN true
        -- (1) `source_refs` is not an array at all — withhold rather
        -- than raise and kill the projection for the whole tenant.
        WHEN jsonb_typeof(a.source_refs) <> 'array' THEN true
        -- (2) no ancestry at all: a lineage that cannot be established
        -- is not one known to be safe.
        WHEN jsonb_array_length(a.source_refs) = 0 THEN true
        -- (3) any ref unparseable, unresolvable, or ELEVATED.
        WHEN EXISTS (
            SELECT 1
            FROM jsonb_array_elements_text(a.source_refs) AS r(ref)
            LEFT JOIN spine.reports rp
              ON rp.tenant_id = a.tenant_id
             AND rp.report_id = spine.try_uuid(
                     CASE WHEN r.ref LIKE 'report:%'
                          THEN substring(r.ref from 8) END)
            WHERE rp.report_id IS NULL
               OR rp.shield_level = 'elevated') THEN true
        ELSE false
    END AS withheld
    -- THE FENCE. Without it the planner inlines this three times, once
    -- per reference to `w.withheld`.
    OFFSET 0
) w
WHERE a.tenant_id = spine.current_tenant();

ALTER VIEW console.card_evidence OWNER TO spine_console_owner;
-- **`CREATE OR REPLACE VIEW` ERASES reloptions** — piece 1 learned that
-- the hard way when a declared property silently became a default. Both
-- are re-issued here, every time, deliberately.
ALTER VIEW console.card_evidence SET (security_invoker = false);
ALTER VIEW console.card_evidence SET (security_barrier = true);

COMMENT ON VIEW console.card_evidence IS
    'WHY the system concluded what it did, per U-step. `claim` is the '
    'run''s `output` jsonb AS SEALED — there is no rendering step, and '
    '0028''s header claimed otherwise. The shield is NEVER stamped: '
    '`evidence_withheld` is resolved at READ time and FAILS CLOSED on '
    'FOUR conditions — the card''s content was crypto-SHREDDED (the '
    'bytes are gone; this row is their residue, and `prompt_hash` is an '
    'unsalted digest of them), `source_refs` is not an array, the '
    'ancestry is empty, or any ancestor is unparseable, unresolvable or '
    'currently ELEVATED (X-2, read-time). `claim` and `prompt_hash` '
    'withhold together: a digest over withheld content is a '
    'confirmation oracle (AC-16). The row STAYS and is counted — absent '
    'is never shown as none. `security_barrier` keeps a caller''s leaky '
    'qual from reaching below the tenant belt.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0029', '(computed by the apply harness at apply time)');

COMMIT;
