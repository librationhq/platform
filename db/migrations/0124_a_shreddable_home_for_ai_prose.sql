-- 0124_a_shreddable_home_for_ai_prose.sql — G-14's first door, the P0 the
-- founder ruled ahead of docket item 1 — ruling 25 of 2026-09-13,
-- recorded in `exchange/STANDING_AUTHORITY.md` among the session rulings
-- the hand wrote down, not among the six he was asked closed questions on.
--
-- WHAT WENT WRONG, IN THE LEDGER'S OWN WORDS. `spine.ai_runs` joined the
-- immutable-at-rest class in `0007` (R4): UPDATE and DELETE both RAISE.
-- `envelope.shred_envelope` scrubbed exactly `spine.reports.content_text`.
-- So a model's paraphrase — §5.0's W5-1, *"a model's paraphrase is new
-- bytes"* — landed in a row physically incapable of accepting a scrub,
-- and a door watched a member's erasure report SUCCESS while the
-- paraphrase naming her supervisor sat there permanently.
--
-- THE INTERIM CURE, ALREADY LANDED, AND WHAT IT COST. `record_step`
-- withholds prose entirely and records WHICH fields it withheld; nothing
-- unerasable is written, and nothing is hashed either, because an
-- unsalted digest of a paraphrase is guessable and the house primitive
-- (`envelope.content_commitment`) is salted for exactly that reason. The
-- stated price: **an operator in `triage_review` cannot be shown a
-- step's rationale**, because there is nowhere shreddable to put it.
--
-- THIS FILE IS THAT HOME, AND IT IS DELIBERATELY NOT IN THE IMMUTABLE
-- CLASS. `spine.ai_prose` carries NO insert-only trigger and joins none
-- of `0007` R4's four. That is the whole point and it must be read as a
-- decision, not an omission: the table exists precisely so a scrub can
-- reach it, and a proof-envelope shape that forbids UPDATE would
-- re-create the P0 one table over. What holds the prose honest is not
-- immutability but a SALTED commitment sealed into `spine.ai_runs.output`
-- — E10.3's "content gone, proof intact", the same shape D-022 already
-- gives `spine.reports` — and the commitment's salt dies with the
-- envelope, so a sealed digest of erased bytes stops being
-- dictionary-attackable at the moment the member's erasure lands.
--
-- WHOSE SLICE THE PROSE BELONGS TO. `card_id` + `person_ref` name the
-- ANCESTOR REPORT's slice, not the run's card: `0030` measured that the
-- two can differ (a run on card A whose ancestry is a report on card B)
-- and taught the read-time shield to follow the ancestry. The store
-- follows the same ancestry, resolved once at WRITE time by
-- `runs._prose_slice` from the same `source_refs` the shield walks, so
-- the store and the shield can never disagree about whose content sits
-- behind the row. `person_ref` is `spine.reports.reporter_ref` VERBATIM
-- and therefore NULLABLE like its source — which is what lets the
-- `ai_prose` scrub be the SAME rule as `report_content`'s, sentinel
-- branch and all, rather than a second rule that could drift from it.
--
-- WHEN THE ANCESTRY DOES NOT RESOLVE TO EXACTLY ONE SLICE, `record_step`
-- WITHHOLDS, exactly as it did before this file. A paraphrase of two
-- people stored under one person's envelope would let one member's
-- erasure report SUCCESS while the other's words stayed — the P0 again,
-- one degree turned. The single-slice case is the only live one today:
-- `worker.py::_pending_cards` states, measured, that *"no writer here
-- builds a card with two reports… so today every card reaching this
-- queue carries exactly one"*.
--
-- THE ACT IS ONE ACT. `envelope.shred_envelope` now erases the whole
-- (tenant × person × card) SLICE — every envelope in it, each through
-- its own registered scrub — instead of the single envelope it was
-- handed. The registry is "per person × class × card" (D-022); a
-- member's erasure is about the PERSON's content on the card, not about
-- one class of it. So the act that erases the report erases the
-- paraphrase of the report, with no second call for a caller to
-- remember. A class in the slice with no registered content location
-- still RAISES, unchanged and now reaching further: if the whole slice
-- cannot be erased, no shred is reported.
--
-- FORWARD-ONLY, SAID PLAINLY. This repository has no down-migrations —
-- 123 forward files and no reverse of any of them — and 0124 is not an
-- exception. **It is NOT reversible.** The honest undo is a later
-- forward migration that drops `spine.ai_prose` and removes the
-- `ai_prose` entry from `envelope._CONTENT_OF_CLASS` in the SAME change
-- (0120's law: a word and its table row travel together), because a
-- registered class with no table would make every shred of a live prose
-- envelope raise, and a table with no class would make it unerasable —
-- which is the defect this file exists to end.

BEGIN;

-- **COHERENCE IN THE KEY, AND THE PARENT SIDE IT NEEDS.**
-- `test_tenant_coherence.py`'s class law: RI checks bypass RLS by design,
-- so ANY foreign key into a tenant-scoped table must carry tenancy IN THE
-- KEY. `spine.ai_runs` carries `tenant_id`, so the edge below must be
-- composite — and a composite edge needs a matching unique on the parent.
-- `ai_runs_pkey` is `(run_id)` alone, so this adds the (tenant_id, run_id)
-- key the reference resolves against. ADDITIVE ONLY: `run_id` stays the
-- primary key, no column changes, and `0007` R4's immutability is about
-- UPDATE and DELETE on rows, not about DDL that adds a constraint.
ALTER TABLE spine.ai_runs
    ADD CONSTRAINT ai_runs_tenant_run_key UNIQUE (tenant_id, run_id);

-- ── the shreddable home (§5.1's rationale, where a scrub can reach it) ─────
CREATE TABLE spine.ai_prose (
    -- `run_id` is still the primary key — one prose row per run — but the
    -- EDGE into `spine.ai_runs` is the composite below, not this column.
    -- A single-column `REFERENCES spine.ai_runs (run_id)` is the exact
    -- shape `0004` was written to destroy: it would let a session in one
    -- campus hang a prose row on another campus's run.
    run_id     uuid PRIMARY KEY,
    tenant_id  uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    -- the ANCESTOR report's card and reporter — the envelope's own key.
    card_id    uuid NOT NULL,
    person_ref text,
    -- the withheld fields in the SHAPE they were removed from, so what an
    -- operator is shown is what the model said, nested as it said it.
    prose      jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id),
    FOREIGN KEY (tenant_id, run_id) REFERENCES spine.ai_runs (tenant_id, run_id)
);

ALTER TABLE spine.ai_prose ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.ai_prose FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.ai_prose
    USING (tenant_id = spine.current_tenant());

-- The shred's CARD predicate — the scrub's WHERE also constrains
-- `person_ref`, so this index covers the card half and not the whole
-- clause. A member's erasure is a person waiting on an answer; a
-- sequential scan of every paraphrase on the campus is the wrong thing
-- to make her wait for.
CREATE INDEX ai_prose_slice ON spine.ai_prose (tenant_id, card_id);

COMMENT ON TABLE spine.ai_prose IS
    'A model''s paraphrase, kept where a shred can reach it. NOT '
    'immutable-at-rest and that is the design: 0007 R4''s class forbids '
    'UPDATE, and prose in such a row is prose a member can never erase. '
    'Integrity rides a SALTED commitment in spine.ai_runs.output whose '
    'salt dies with the envelope (E10.3, D-022), never immutability. '
    'card_id and person_ref name the ANCESTOR REPORT''s slice — 0030 '
    'measured that a run''s card and its ancestor''s can differ.';

-- The DEFINER's reach, column by column, on the same rule 0028 set for
-- `spine.ai_runs`: `person_ref` and `card_id` are DELIBERATELY ABSENT.
-- `person_ref` is reporter identity, which the minimization shield exists
-- to keep off this surface, and `card_id` can name a card the viewer may
-- not see. A column the owner cannot select is unreachable from the view
-- by anyone rather than merely unselected by it.
GRANT SELECT (run_id, tenant_id, prose) ON spine.ai_prose TO spine_console_owner;

-- ── the operator gets the rationale back (the interim cure's stated cost) ──
-- `claim` is still `spine.ai_runs.output` AS SEALED; the prose the seal
-- withheld is folded back under `_prose`, in the shape it was removed
-- from. The concatenation happens ONLY where a prose row exists, because
-- `output` is `jsonb` with no object constraint — an array or scalar
-- output concatenated with an object would silently become an array, and
-- `0028`'s own EvidenceRow note records that a non-object output already
-- cost this surface an HTTP 500 forever on an unrepairable row.
--
-- NOTHING ABOUT THE SHIELD MOVES. All four withholding arms are byte for
-- byte `0030`'s, and `_prose` rides inside the arm they already gate: on
-- a shred the whole claim is NULL, and the prose underneath it is '{}'
-- as well, so the two answers cannot disagree.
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
-- `CREATE OR REPLACE VIEW` ERASES reloptions — `0030` re-verified that
-- live on PG 18.4 (`{security_barrier,security_invoker}` → NULL). Both
-- re-issued, every time.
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
    'withheld content is a confirmation oracle (AC-16). The row STAYS '
    'and is counted — absent is never shown as none. `security_barrier` '
    'keeps a caller''s leaky qual above the belt.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0124', '(computed by the apply harness at apply time)');

COMMIT;
