-- 0028_the_evidence_and_its_read_time_shield.sql — G-15 piece 3.
--
-- The goal is named "the EVIDENCE-BEARING operator console" and so far
-- the console bears none: it shows what the system CONCLUDED — a tier, a
-- rank, a `floored` flag — and nothing about WHY. §5.1's whole point is
-- that a model's claim is a claim, not a fact, and an operator who
-- cannot see what earned it is being asked to trust a number.
--
-- `spine.ai_runs` already holds every part of the answer, sealed per
-- step. So this is a PROJECTION problem, not a capture problem: nothing
-- new is sealed here.
--
-- ── X-2, WHICH IS THE WHOLE DIFFICULTY ────────────────────────────────
-- ARCHITECTURE, verbatim: an `ai_runs` row derived from an elevated
-- report **"is itself shield-scoped, its evidence text withheld from
-- non-cleared viewers"**, and the shield **"RESOLVES AT READ TIME from
-- every ancestor's CURRENT level (cures X-2 — the foreign lineage's
-- temporal-aliasing P0: stamp-at-copy-time let pre-route copies escape
-- route-time retro-elevation)"**. There is an AC-16 leg for it: a
-- pre-route copy must go invisible after route-time elevation.
--
-- So the shield is NEVER stamped on the row. It is a join, evaluated on
-- every read, from `source_refs` to each ancestor's CURRENT
-- `shield_level`. A row sealed while its report was `default` goes
-- withheld the moment retro-elevation fires, with the row untouched —
-- which it must be anyway: `ai_runs` is immutable-at-rest (0007 R4).
--
-- ── IT FAILS CLOSED, AND THAT IS NOT A ROBUSTNESS NICETY ──────────────
-- Three ways ancestry can fail to resolve, all of them WITHHOLD:
--
--   (1) a ref that does not parse as `report:<uuid>`. Failing OPEN here
--       would be a SHIELD BYPASS BY MALFORMED INPUT: seal a run with
--       `source_refs: ["reportX:whatever"]` and the evidence renders to
--       a non-cleared viewer.
--   (2) a ref that parses but names no row this reader can reach.
--   (3) an EMPTY `source_refs`. The column is `NOT NULL DEFAULT '[]'`,
--       so empty is reachable by plain omission — and a row whose
--       ancestry cannot be established is not a row known to be safe.
--       Calling it "not elevated" is PRESUMING, which is the one thing
--       this slice exists to refuse.
--
-- Fail-closed costs nothing today (there is no production caller of
-- `run_pipeline`, so there are no production `ai_runs` rows at all) and
-- makes the future caller's obligation un-skippable: record real refs
-- or nothing renders.
--
-- ── WHY A FUNCTION AND NOT A REGEX BESIDE A CAST ──────────────────────
-- `spine.try_uuid` exists because a `LIKE` guard sitting next to a
-- `::uuid` cast in the same `WHERE` is not a guard — PostgreSQL may
-- evaluate the cast first, and this repo has been bitten twice by
-- assuming evaluation order (a leaky qual that reached a scan; a cached
-- plan with RLS baked in). A function boundary cannot be reordered
-- around. Its EXCEPTION block costs a subtransaction per call; on a
-- console read that is the right trade, and it is named rather than
-- discovered later.
--
-- ── WHAT IS NOT EXPOSED, AND WHY `prompt_hash` GOES WITH THE CLAIM ────
-- `input_refs` is absent: it can name a report the viewer may not see.
-- The raw `output` blob is absent: it is a model's paraphrase of member
-- content (W5-1 — "a model's paraphrase is new bytes"); the rendered
-- claim is the evidence, the blob is the wreckage.
--
-- **`prompt_hash` NULLs together with `claim`.** An earlier draft of
-- this piece ruled it "safe to expose — it is only a digest". That is
-- the side-channel fallacy in its purest form, and `runs.prompt_hash`'s
-- own docstring had already written the refutation: *"an adversary with
-- read access and a candidate report can confirm it here."* AC-16's
-- negative test is that content side channels are sealed. A digest over
-- withheld content handed to a non-cleared viewer is a confirmation
-- oracle.
--
-- `confidence`, `latency_ms` and the model pins stay: a conclusion
-- ABOUT content is not content, and the queue already shows
-- `intake_rank` and `received_at` for elevated cards. `latency_ms`
-- correlates weakly with length — a real if faint channel, named here
-- rather than left for someone to find.
--
-- ── THE ROW STAYS, COUNTED ────────────────────────────────────────────
-- A withheld row is NOT dropped. A vanished row tells an operator "no
-- evidence" when the truth is "evidence you may not see" — absent shown
-- as none, which is the same lie as presumed shown as confirmed.
--
-- ── WITHHOLDING IS UNCONDITIONAL, AND THAT IS A DEBT, NOT A DESIGN ────
-- The law says withheld "from non-cleared viewers", which presumes a
-- cleared role to render TO. **None exists** — `spine_console_reader`
-- is the only reader and the console read path is unauthenticated
-- (Q-13). So this withholds from everyone, which is the safe direction
-- and matches what `console.queue` already does with `content_text`.
-- The cleared-viewer branch is TRIPWIRED in `test_console.py`, not left
-- as a paragraph: a debt in prose is a debt nothing collects.

BEGIN;

CREATE FUNCTION spine.try_uuid(t text) RETURNS uuid
LANGUAGE plpgsql IMMUTABLE STRICT AS $$
BEGIN
    RETURN t::uuid;
EXCEPTION WHEN others THEN
    RETURN NULL;
END;
$$;

COMMENT ON FUNCTION spine.try_uuid(text) IS
    'Parse or NULL — never raise. Exists so a malformed ancestry ref '
    'FAILS CLOSED instead of erroring the whole read path, and so the '
    'parse cannot be reordered around by the planner.';

-- The definer needs the run envelope, column by column. `input_refs` is
-- NOT granted: it can name a report the viewer may not see, and a
-- column the owner cannot select is unreachable from this view by
-- anyone rather than merely unselected by it.
GRANT SELECT (run_id, tenant_id, card_id, step, model_id, model_version,
              prompt_hash, output, confidence, latency_ms, source_refs,
              created_at)
    ON spine.ai_runs TO spine_console_owner;

CREATE VIEW console.card_evidence AS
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
    SELECT (
        -- (3) no ancestry at all
        jsonb_array_length(a.source_refs) = 0
        -- (1) unparseable / (2) unresolvable / elevated
        OR EXISTS (
            SELECT 1
            FROM jsonb_array_elements_text(a.source_refs) AS r(ref)
            LEFT JOIN spine.reports rp
              ON rp.tenant_id = a.tenant_id
             AND rp.report_id = spine.try_uuid(
                     CASE WHEN r.ref LIKE 'report:%'
                          THEN substring(r.ref from 8) END)
            WHERE rp.report_id IS NULL
               OR rp.shield_level = 'elevated')
    ) AS withheld
) w
WHERE a.tenant_id = spine.current_tenant();

ALTER VIEW console.card_evidence OWNER TO spine_console_owner;
ALTER VIEW console.card_evidence SET (security_invoker = false);
GRANT SELECT ON console.card_evidence TO spine_console_reader;

COMMENT ON VIEW console.card_evidence IS
    'WHY the system concluded what it did, per U-step. The shield is '
    'NEVER stamped: `evidence_withheld` is resolved at READ time by '
    'walking `source_refs` to every ancestor''s CURRENT shield_level '
    '(X-2). It FAILS CLOSED — an unparseable ref, an unresolvable ref, '
    'and an empty ancestry all withhold, because a lineage that cannot '
    'be established is not one known to be safe. `claim` and '
    '`prompt_hash` withhold together: a digest over withheld content is '
    'a confirmation oracle (AC-16, content side channels sealed). The '
    'row itself STAYS and is counted — absent is never shown as none.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0028', '(computed by the apply harness at apply time)');

COMMIT;
