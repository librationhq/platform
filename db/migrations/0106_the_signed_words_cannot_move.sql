-- 0106 — THE SIGNED WORDS CANNOT MOVE: the operator's line enters the
--         store's vocabulary (notice-templates/v2), and a notice's CONTENT
--         is sealed the moment a named human signs it.
--
-- **THE AUTHORITY IS D-086 CLAUSE (2), his ruling of 2026-08-17, verbatim
-- in the ledger:** *"The body (or template-id + resolved slots) enters
-- `artifact_hash` BEFORE the signature, and `run_send` sources the wire
-- text FROM THAT SAME SIGNED ARTIFACT — so what the operator read and what
-- the phone carries cannot differ. Plus an immutability-after-approval
-- rule… This makes §5.6's 'any change to CONTENT after approval
-- invalidates it' true for the first time."* This file is the SCHEMA'S
-- half of that ruling; `notify/compose.py` (the binding) and
-- `notify/send.py` (the sourcing) are the code's half, landing with it.
--
-- ── (1) THE OPERATOR'S LINE — `spine.notices.instruction` ────────────
-- The A45 sitting (2026-08-20, vault 0fdd352) ruled Q1(a): a NAMED HUMAN
-- may type an instruction into a declared slot and sign for it. The
-- console field that takes the typing is piece-3/console work; the COLUMN
-- and its law land here, because the typed text must exist before the
-- binding can sign it. NULLABLE — the line is optional, and NULL (or the
-- empty slot) renders as OMITTED: the fifth council's ruling 4 (937dbb7),
-- *"an EMPTY slot renders NOTHING — the sentence is omitted entirely,
-- never a blank, and the body reads exactly as ratified in v1."*
--
-- THE CHECK IS 0083's COVENANT-POINT CLASS, ONE COLUMN OVER: a line a
-- human can be held to — it carries a visible character (`btrim` refuses
-- the spaces-only line the 0083 header calls "a name nobody can be held
-- to"), no control characters that would break the message it is read in,
-- and a bound (512, the 0083 reason bound; the store's own body bound is
-- 1000 and a rendered SMS pays per segment at the wire). Spaces are
-- lawful: an instruction is a SENTENCE.
--
-- ── (2) notice-templates/v2 — THE SLOT, PLACED WHERE HE RULED ────────
-- Seven FOUNDER_RATIFIED rows, bodies BYTE-EXACT from the ruled build
-- spec `A45_NOTICE_TEMPLATES_v2.md` (the A45 sitting's Q1(a) extended by
-- council 5 ruling 4: band-aware placement — the critical rows LEAD with
-- `{instruction}`; every other row carries it after the band clause and
-- before the link line). Cite `A45-RAT 2026-08-20` — the same sitting's
-- authority, extended by the council record. **The v1 words are
-- byte-identical; only the slot is added at the ruled position** — proven
-- 7/7 at spec time, RE-PROVED from these rows by
-- `test_notice_templates.py::Store::test_STRIP_IDENTITY…`.
--
-- A NEW RELEASE, NEVER AN UPDATE (taxonomy law 8; the store is INSERT-only
-- under 0103's `forbid_release_mutation`, ENABLE ALWAYS): v0's candidates
-- and his v1 stay exactly where they are forever. `release_in_force`
-- orders authority first, then `ratified_at`, then `release_id` — v1 and
-- v2 carry the same authority and the same ratification day (one sitting
-- plus its council, 2026-08-20), so the documented `release_id DESC`
-- tiebreak seats v2 with no code change. Said out loud rather than left
-- as an accident: the tiebreak is 0103's own rule, and the day a later
-- sitting rules v3, recency decides again.
--
-- Every row declares `instruction` in `slots` (the 0103 CHECK
-- `template_slots_declared` demands body↔slots equality both ways). The
-- fill is NOT a draft-time resolver: the line lives on the notice row
-- itself and fills at RENDER — `notify/templates.py::render_body` — as
-- the typed text plus ONE trailing space when non-empty, else the empty
-- string (the ruled fill; the trailing space is why `{instruction}Open`
-- carries no space of its own).
--
-- ── (3) THE IMMUTABILITY-AFTER-APPROVAL RULE — D-086 (2)'s second half ─
-- `spine.notices` is UPDATE-able by design (state moves, expiry lands,
-- bookkeeping breathes). What may NOT move, once a named human has signed,
-- is the CONTENT — the four columns that decide the words a person reads:
-- `template_release`, `template_id`, `template_slots`, `instruction`.
-- A row-level trigger refuses any UPDATE that would change one of them
-- while `state` is beyond the two pre-approval working states
-- (`draft`, `pending_approval`). State transitions and non-content
-- bookkeeping stay lawful; the reassess path (approved →
-- pending_approval, approval_id cleared — Q-19's ruled fresh gate) is the
-- one lawful way content changes after a signature: FIRST the approval is
-- invalidated, THEN the words may move, THEN a named human signs again.
-- ENABLE ALWAYS, the house discipline (0005/0006): the seal survives
-- `session_replication_role = replica`.
--
-- Fictional register only. No body below names a person, place or
-- institution; `{campus}` resolves to the tenant's own display name and
-- `{place}` to a ratified NAMEABLE node label at fill.

BEGIN;

ALTER TABLE spine.notices ADD COLUMN instruction text;

ALTER TABLE spine.notices ADD CONSTRAINT an_instruction_is_a_visible_line
    CHECK (instruction IS NULL OR (
        length(instruction) BETWEEN 1 AND 512
        AND btrim(instruction) <> ''
        AND instruction !~ '[[:cntrl:]]'));

COMMENT ON COLUMN spine.notices.instruction IS
    'The operator''s typed line (A45 Q1(a), ruled 2026-08-20): fills the '
    '{instruction} slot of a notice-templates/v2 body at render, as the '
    'typed text plus one trailing space when non-empty, or nothing at all '
    'when NULL (council 5 ruling 4: an empty slot renders NOTHING and the '
    'body reads exactly as ratified in v1). Typed by a NAMED HUMAN in the '
    'console''s draft well (piece 3); the machine never fills it. Sealed '
    'after approval by forbid_notice_content_change_after_approval, and '
    'bound into the approval''s artifact_hash by notify/compose.py (D-086 '
    'clause 2).';

INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note)
VALUES ('notice-templates/v2', 'notice_templates',
        'FOUNDER — the A45 sitting, 2026-08-20 (A45-RAT 2026-08-20), '
        'extended by the fifth council''s ruling 4 (937dbb7)',
        '2026-08-20',
        'The seven ratified bodies of notice-templates/v1 with the '
        'operator''s {instruction} slot placed per the council''s '
        'band-aware ruling: critical rows lead with it; every other row '
        'carries it after the band clause and before the link line; an '
        'empty slot renders nothing and the body reads exactly as v1. '
        'Bodies byte-exact from the ruled build spec '
        'A45_NOTICE_TEMPLATES_v2.md; strip-the-slot == v1 proven 7/7 at '
        'spec time and re-proved in the witness. Lands WITH D-086 piece 2 '
        '— never before it — because the typed text must enter '
        'artifact_hash before signature.');

INSERT INTO spine.notice_templates
  (release_id, template_id, urgency_key, harm_correction, slots, body,
   authority, cite)
VALUES
  ('notice-templates/v2', 'ordinary.critical', 'critical', false,
   ARRAY['instruction','campus','place'],
   '{instruction}Safety notice about {place}. Someone may be in danger '
   'there right now, or cut off from where they must be. Open the link '
   'in this message for what is known. If this is an emergency, call '
   '911. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v2', 'ordinary.urgent', 'urgent', false,
   ARRAY['campus','place','instruction'],
   'Campus notice about {place}. Someone is being harmed by this '
   'today. They cannot get in, get out, or get what they need. '
   '{instruction}Open the link in this message for what is known. If '
   'this is an emergency, call 911. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v2', 'ordinary.elevated', 'elevated', false,
   ARRAY['campus','place','instruction'],
   'Campus notice about {place}. This is degrading someone''s day, and '
   'it will get worse if it waits. {instruction}Open the link in this '
   'message for what is known. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v2', 'ordinary.routine', 'routine', false,
   ARRAY['campus','place','instruction'],
   'Campus notice about {place}. Something there should be fixed. '
   'Nobody is being hurt while it waits. {instruction}Open the link in '
   'this message for what is known. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v2', 'ordinary.unclassified', 'unclassified', false,
   ARRAY['campus','place','instruction'],
   'Campus notice about {place}. We have not classed how urgent this '
   'is, so we are telling you now rather than waiting. '
   '{instruction}Open the link in this message for what is known. If '
   'this is an emergency, call 911. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v2', 'correction.critical', 'critical', true,
   ARRAY['instruction','campus'],
   '{instruction}We told you something wrong, and this corrects it. '
   'Read this now. Someone may be in danger, or cut off from where '
   'they must be. Open the link in this message for what changed. If '
   'this is an emergency, call 911. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v2', 'correction.urgent', 'urgent', true,
   ARRAY['campus','instruction'],
   'We told you something wrong, and this corrects it. Read this '
   'today. Someone is being harmed by what we got wrong. '
   '{instruction}Open the link in this message for what changed. If '
   'this is an emergency, call 911. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20');

-- Plain CREATE, never OR REPLACE (0103's own rule: a replaceable body can
-- hijack a guard without touching its call site).
CREATE FUNCTION spine.forbid_notice_content_change_after_approval()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.state NOT IN ('draft', 'pending_approval') AND (
           NEW.template_release IS DISTINCT FROM OLD.template_release
        OR NEW.template_id      IS DISTINCT FROM OLD.template_id
        OR NEW.template_slots   IS DISTINCT FROM OLD.template_slots
        OR NEW.instruction      IS DISTINCT FROM OLD.instruction) THEN
        RAISE EXCEPTION 'any change to CONTENT after approval invalidates '
            'it (§5.6, made true by D-086 clause 2): notice % is %, and its '
            'content columns (template_release, template_id, '
            'template_slots, instruction) are what a named human signed — '
            'they may not move under the signature. The lawful path is '
            'invalidation first: reassess returns the notice to '
            'pending_approval with its approval cleared, the words move '
            'there, and a named human signs again.',
            OLD.notice_id, OLD.state;
    END IF;
    -- **THE POINTER IS CONTENT'S DOOR, SO THE POINTER IS SEALED TOO (a
    -- door's BLOCKING finding on this same unlanded act).** With the four
    -- columns frozen, ONE UPDATE re-pointing `approval_id` at any OTHER
    -- approval still swapped words AND audience under this notice's
    -- identity — the other artifact matches its OWN rendering_hash, so
    -- the wire's seal check passes by construction. A post-approval SWAP
    -- is therefore refused; clearing to NULL stays lawful because the
    -- clear IS the invalidation (reassess and the lifecycle acts write
    -- exactly that), and `record_approval` writes its pointer from the
    -- two pre-approval states only, so the fresh gate never meets this.
    IF OLD.state NOT IN ('draft', 'pending_approval')
       AND NEW.approval_id IS DISTINCT FROM OLD.approval_id
       AND NEW.approval_id IS NOT NULL THEN
        RAISE EXCEPTION 'a signed notice cannot be re-pointed at another '
            'approval (§5.6, D-086 clause 2): notice % is %, and swapping '
            'its approval_id would put a different approval''s words and '
            'audience under this notice''s identity — a forged seal made '
            'of two real ones. Clearing to NULL (the invalidation) is the '
            'one lawful move; a fresh signature lands from '
            'pending_approval.',
            OLD.notice_id, OLD.state;
    END IF;
    RETURN NEW;
END
$$;

COMMENT ON FUNCTION spine.forbid_notice_content_change_after_approval() IS
    'D-086 clause (2)''s immutability-after-approval rule — the half that '
    'refuses the change at rest. §5.6''s sentence "any change to CONTENT '
    'after approval invalidates it" is TRUE mechanically, by three guards '
    'together: (1) this trigger refuses a post-approval content UPDATE '
    'where the row lives — the four content columns AND a swap of '
    'approval_id itself, because re-pointing at another approval is a '
    'content change wearing a valid seal; (2) the send recomputes '
    'artifact_hash(artifact) against approvals.rendering_hash and refuses '
    'a tampered artifact at the wire; (3) the send ALSO holds the '
    'artifact''s four content fields to this notice''s own frozen columns '
    '(the belt), the independent layer that stands even where a trigger '
    'could be bypassed (notify/send.py, both). State transitions and '
    'non-content bookkeeping stay lawful, and clearing approval_id to '
    'NULL stays lawful — the clear IS the invalidation. Terminal rows '
    '(withdrawn/rejected/expired/notice_resolved) are sealed by the same '
    'predicate: a terminal record''s content is history, whether or not a '
    'signature ever landed on it.';

CREATE TRIGGER notices_content_sealed_after_approval
    BEFORE UPDATE ON spine.notices
    FOR EACH ROW
    EXECUTE FUNCTION spine.forbid_notice_content_change_after_approval();
ALTER TABLE spine.notices
    ENABLE ALWAYS TRIGGER notices_content_sealed_after_approval;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0106', '(computed by the apply harness at apply time)');

COMMIT;
