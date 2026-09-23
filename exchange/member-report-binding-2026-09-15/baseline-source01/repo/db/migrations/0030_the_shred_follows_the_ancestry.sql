-- 0030_the_shred_follows_the_ancestry.sql — the EIGHTH re-creation, and
-- it is inside the cure for the seventh.
--
-- `0029` taught the shield about shredding. It asked the wrong card.
--
--     WHEN EXISTS (SELECT 1 FROM spine.dek_registry d
--                  WHERE d.tenant_id = a.tenant_id
--                    AND d.card_id = a.card_id       -- ← THE RUN'S card
--                    AND d.shredded_at IS NOT NULL) THEN true
--
-- Every other arm walks `source_refs` to the ancestor REPORTS. Arm (0)
-- walked nowhere: it tested the run's OWN card. A door measured the gap
-- live — a run on card A whose ancestry is a report living on card B,
-- with B's envelope shredded:
--
--     CROSS-CARD  withheld=false  claim={"paraphrase": "HER WORDS…"}
--                 prompt_hash=deadbeef
--
-- …and served straight out of `GET /api/console/cards/{A}/evidence` with
-- HTTP 200. **That is `0029`'s own P1-A harm, uncured for a cross-card
-- ancestry**: the model's paraphrase of erased words plus an unsalted
-- digest of the prompt that held them, in a table that forbids repair.
-- The witness only ever used `self._report_of(card)`, so the run's card
-- and its ancestor's card were always the same one — the fixture could
-- not tell the two questions apart, and neither could I.
--
-- **THE SHRED NOW FOLLOWS THE ANCESTRY, and the own-card test stays.**
-- Both are real: a card can be shredded while its ancestry is not (the
-- run's own content), and an ancestor can be shredded while this card is
-- not (a merge, a re-pointed report). Either means bytes a member
-- erased are behind this row.
--
-- Reachability, stated honestly: `record_step` takes `source_refs` from
-- its caller with nothing tying them to `card_id`, and there is still no
-- production caller of `run_pipeline` — so this is LATENT, exactly as
-- `0029`'s own `security_barrier` finding was latent, and cured for the
-- same reason. `merged` is a modelled card state; any merge that
-- re-points reports walks into it.
--
-- **THE ANCESTRY-SHRED TEST RIDES THE ARM THAT ALREADY WALKS THE
-- ARRAY**, after the non-array and empty guards, because
-- `jsonb_array_elements_text` raises on a non-array and the `CASE`
-- chain's order is what keeps that unreachable.

BEGIN;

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
        -- (3) any ref unparseable, unresolvable, ELEVATED, **or living
        --     on a card whose content was SHREDDED**. The last is the
        --     arm `0029` missed by asking about the run's card instead
        --     of the ancestor's.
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
WHERE a.tenant_id = spine.current_tenant();

ALTER VIEW console.card_evidence OWNER TO spine_console_owner;
-- `CREATE OR REPLACE VIEW` ERASES reloptions — a door re-verified that
-- live on PG 18.4 this pass (`{security_barrier,security_invoker}` →
-- NULL). Both re-issued, every time.
ALTER VIEW console.card_evidence SET (security_invoker = false);
ALTER VIEW console.card_evidence SET (security_barrier = true);

COMMENT ON VIEW console.card_evidence IS
    'WHY the system concluded what it did, per U-step. `claim` is the '
    'run''s `output` jsonb AS SEALED — there is no rendering step. The '
    'shield is NEVER stamped: `evidence_withheld` resolves at READ time '
    'and FAILS CLOSED when THIS card was crypto-shredded, when '
    '`source_refs` is not an array, when the ancestry is empty, or when '
    'any ancestor is unparseable, unresolvable, currently ELEVATED, or '
    'LIVES ON A SHREDDED CARD (X-2 read-time; the cross-card shred was '
    '0029''s own gap). `claim` and `prompt_hash` withhold together: a '
    'digest over withheld content is a confirmation oracle (AC-16). The '
    'row STAYS and is counted — absent is never shown as none. '
    '`security_barrier` keeps a caller''s leaky qual above the belt.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0030', '(computed by the apply harness at apply time)');

COMMIT;
