-- 0103 — THE WORDS A PERSON READS HAVE A RELEASE.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING D-086 (2026-08-17), verbatim:**
-- *"Ratified templates + the record's facts — the machine SELECTS a ratified
-- template and FILLS it from the card; it never authors member-facing
-- prose."* He REFUSED the ninth-U-step reading with its reason: it would put
-- a model's prose in front of a frightened person, the one place this
-- architecture has always refused to let a model speak.
--
-- ── (1) WHAT THE WIRE CARRIES TODAY, MEASURED ────────────────────────
-- `spine.notices` has 13 columns and not one is text a person reads. ONE
-- wire call site exists (`notify/send.py::_drive_queued`) and it sends a
-- LITERAL: *"Campus notice from your institution: {base}/n/{page_token}"*.
-- Two consequences follow from one f-string with no urgency and no card in
-- it: a CRITICAL EVACUATION and a ROUTINE notice are BYTE-IDENTICAL on the
-- wire, and a CONFESSION is BYTE-IDENTICAL to the notice it corrects. The
-- member's page says so in its own voice — *"The notice's own content is
-- not published here yet."* A named human signs, the machine reaches a real
-- person's phone, and the person is told only THAT they were told
-- something.
--
-- ── (2) THE PATTERN IS 0005's, INHERITED AND NOT INVENTED ────────────
-- The taxonomy is the proof that this shape works for a vocabulary he
-- ratifies: a release row in `spine.releases`, its content in a
-- release-scoped table, an INSERT-only trigger so *"changes are releases:
-- new version + migration map … never repurposed strings"* (taxonomy law
-- 8), and a runtime reader that REFUSES a value the release does not carry
-- (`understand/taxonomy.py::load_release`). Sentences are a vocabulary the
-- same way leaves are. This table is `spine.taxonomy_leaves`' shape with a
-- body and its slots.
--
-- ── (3) THE SELECTION KEY, AND WHERE IT WAS DERIVED FROM ─────────────
-- `(urgency_key, harm_correction)`. NOT chosen for tidiness — derived:
--
--   ① They are the only two content-bearing facts a notice ALREADY
--      carries. `urgency` (0075) and `harm_correction` (0086) are columns
--      on `spine.notices`, written at draft because — in
--      `notify/compose.py`'s own words — *"it is a fact about the notice,
--      decided when it is drafted, not re-derived at approval or send time
--      where nobody is looking."* The template selection is exactly that
--      kind of fact and rides the same law.
--   ② They are the two collapses F-D measured. Critical-vs-routine is the
--      first byte-identity; confession-vs-notice is the second. A key that
--      did not carry both would leave one of the two findings standing.
--   ③ HIS OWN DRAWING DISTINGUISHES THEM AND NOTHING ELSE. The locked
--      candidate carries three member-facing bodies: L297-299 (urgent —
--      *"Water service to Cadwell Commons is interrupted…"*, fact first,
--      Facilities signature), L392-394 (critical — *"Leave Halvorsen Hall
--      now by the nearest stairwell exit…"*, imperative first, Safety
--      signature), and L458-461 (the ledger's correction — *"We wrote the
--      wrong range; this corrects the record."*). Three registers, two
--      axes. He drew no per-issue-class variation and no
--      safety_adjacent variation.
--
-- **`safety_adjacent` IS EXCLUDED, AND THE EXCLUSION IS MEASURED.** It is a
-- DELIVERY fact, not a content fact: Q-38's ratified carve-out reads it to
-- decide whether a member's routine opt-out may be overridden. It answers
-- "may we reach them", never "what do they need to be told". The danger
-- axis is already carried by `urgency`, whose four bands are his ratified
-- words. Including it would double the sitting with no drawn distinction.
--
-- **`issue_class` (the taxonomy leaf) IS EXCLUDED, AND THIS ONE IS A
-- LIMIT, NOT A DESIGN.** It is not at the drafting seam — `walk.py` returns
-- it, `worker.py` drops it, `assess_and_draft` never takes it, and no
-- column or table anywhere carries a card's resolved entity or leaf
-- (measured across 0001-0102). Threading it is production surface in four
-- files AND a leaf→member-facing-noun map, which is 37 more of HIS
-- sentences — a second sitting. So piece 1's bodies name the PLACE and the
-- BAND and cannot name the thing ("water service", "a gas odor"). Said out
-- loud on the sheet as flag F-A45-2, never designed around.
--
-- ── (4) THE REACHABLE PRODUCT IS SEVEN, NOT TEN ──────────────────────
-- Five urgency values (0075's four bands + NULL, which the column's own
-- COMMENT defines as *"unclassified, which is NOT held at quiet hours"*)
-- times two lineages is ten. Three of them cannot be reached:
-- `compose_notice` refuses `harm_correction` below `URGENCY_FLOOR`
-- (`('urgent','critical')`, ARCHITECTURE.md:636-641's safety floor), so
-- routine·correction, elevated·correction and unclassified·correction
-- raise before any row is written. SEVEN templates cover every notice this
-- system can lawfully draft, and the UNIQUE below makes the selection
-- deterministic at the schema rather than by an ORDER BY someone must
-- remember.
--
-- ── (5) RATIFIED vs CANDIDATE LIVES ON THE ROW, AND IT CANNOT BE
--        FLIPPED ─────────────────────────────────────────────────────
-- Every row here ships `BUILD_AUTHORED` with a NULL cite. **The texts are
-- HIS** (D-086: *"the template TEXTS are HIS (a sitting, like A35 / the
-- prompts); the machinery is mine"*), and `A45_NOTICE_TEMPLATES.md` carries
-- all seven for his hand. `notify/templates.py::render_body` REFUSES a
-- BUILD_AUTHORED row.
--
-- **THE CLAIM IS NARROWED TO WHAT A WITNESS PROVES (door F4).** This said
-- "so no candidate can become member-facing bytes ANYWHERE — not on a wire,
-- not on a console, not in a signed artifact", which was wider than the
-- code: `templates.render` is a PUBLIC pure function with no authority check
-- (it is the substitution primitive, and the witnesses call it on candidate
-- bodies to compare two of them). What IS held, by a source scan in
-- `test_notice_templates.py::OnlyReader`: **no production module other than
-- `notify/templates.py` may name this table or read a template `body`** — so
-- every production path to member-facing bytes goes through `render_body`
-- and meets the refusal. The scan's own residual (dynamically assembled SQL,
-- a view, the exempt test package) is disclosed in that class's docstring.
--
-- The mechanism is deliberately NOT a flippable flag: the INSERT-only
-- trigger below means `authority` can never be UPDATEd from
-- BUILD_AUTHORED to FOUNDER_RATIFIED. His ruling arrives as a NEW RELEASE
-- (`notice-templates/v1`, rows carrying `A45-RAT <date>`), which is taxonomy
-- law 8 applied to sentences: *"changes are releases … never repurposed
-- strings"*.
--
-- **THE READER'S RULE, IN BOTH HALVES — and the second half is a door's
-- finding, not a refinement (F1).** This comment used to say only *"the
-- reader picks the most recently ratified release, so the day his lands, it
-- wins with no code change"*. The first half is true and the SECOND HALF WAS
-- MISSING, and its absence was a real defect: `release_in_force` ordered by
-- date alone, so the NEXT candidate sitting after A45 returns — a `v2` of
-- unruled words — would have outranked his ratified `v1` and DEMOTED every
-- sentence he had ruled. Driven. `notify/templates.py::release_in_force` now
-- orders **authority first**: a release holding at least one
-- FOUNDER_RATIFIED row outranks EVERY release holding none, and recency
-- decides only within a class. So (a) the day his release lands it wins with
-- no code change, AND (b) no candidate release can ever un-seat it —
-- which is what D-086 says in its own words.
--
-- **THE ONE TENSION, DECLARED RATHER THAN HIDDEN.** 0005 calls
-- `spine.releases` *"the build-start contracts as RATIFIED VERSIONED
-- DATA"*, and this migration puts an UNRATIFIED release row in it.
-- `ratified_by` is honest about it (`'BUILD (unratified — the A45
-- candidates await the founder)'`) and `understand/taxonomy.py` already
-- states the reading this leans on: *"`ratified_by` is a recorded
-- attribution, not a credential this function can verify, and it is not
-- treated as one."* The machine-checkable fact is `authority` on the ROW,
-- where the words are. **This stopped being a tidiness question the moment a
-- door drove F1** — because the registry holds both classes and only the ROW
-- knows which, `release_in_force` had no way to tell them apart and ordered
-- by date alone. Cured above. Whether ratification should instead live on
-- `spine.releases` itself is A45's flag **F-A45-8**, with the fork stated
-- and costed; it is his call, not a schema detail.
--
-- ── (6) TENANCY: GLOBAL, LIKE THE TAXONOMY ───────────────────────────
-- These are the founder's sentences, not a campus's content — platform
-- vocabulary exactly as 0005's six release tables are. The one per-campus
-- word in every body, the institution's own name, is a SLOT
-- (`{campus}` ← `spine.tenants.display_name`), which is what keeps the
-- table global and the notice local. Enumerated in BOTH
-- `packages/spine/tests/test_migrations.py::GLOBAL_TABLES` and
-- `db/apply_harness.py::GLOBALS` with this reason, per their own law that
-- additions are reviewed and never convenient.
--
-- ── (7) THE SLOT CHECK IS THE SCHEMA'S, NOT A LINT'S ─────────────────
-- A body naming a slot its row does not declare would be a template the
-- fill can never complete — and the failure would land as a literal
-- `{place}` in a frightened person's message. `spine.template_slots_
-- declared` extracts every `{…}` run from the body and holds it EQUAL to
-- the declared array. Equality, not containment: a declared-but-unused slot
-- is a row claiming a fill nobody reads, and the equality costs the same
-- expression. A second CHECK refuses a stray brace, because a lone `{` is
-- invisible to the extraction and would render raw.
--
-- ── (8) WHAT THIS MIGRATION DOES NOT DO, NAMED FOR PIECE 2 ───────────
-- The body does not enter `approvals.rendering_hash` and `run_send` does
-- not source the wire text from it — that is D-086 piece 2, and until it
-- lands the wire still sends `send.py`'s literal. `spine.notices` is
-- UPDATE-able for state, so the three columns added below owe an
-- immutability-after-approval rule, which is piece 2's (D-086 names it).
-- And the per-recipient capability URL cannot live in a ONE-per-notice
-- signed body: every `delivery_projections` row carries its own
-- `page_token`. Piece 2 decides how the signed body and the personal link
-- compose. Nothing here pretends otherwise.

BEGIN;

-- ---------------------------------------------------------------- kind
-- The registry's vocabulary was closed at four (0031 opened it from three
-- for the graph). A ratified body of member-facing sentences is the fifth,
-- and it is a release for exactly the reasons the taxonomy is one.
-- Enumerated in ALLOWED_WEAKENINGS with this reason, naming the added word
-- (`notice_templates`), per C5-10's ruling that a vocabulary WIDENING owes
-- an explicit justification.
ALTER TABLE spine.releases DROP CONSTRAINT releases_kind_check;
ALTER TABLE spine.releases ADD CONSTRAINT releases_kind_check
    CHECK (kind IN ('taxonomy','ontology','verification','graph',
                    'notice_templates'));

INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note)
VALUES ('notice-templates/v0', 'notice_templates',
        'BUILD (unratified — the A45 candidates await the founder)',
        '2026-08-17',
        'seven BUILD_AUTHORED candidates, one per reachable (urgency, '
        'lineage) shape. Not one of them may become member-facing bytes: '
        'notify/templates.py::render_body refuses a BUILD_AUTHORED row. '
        'His ruling arrives as notice-templates/v1.');

-- ------------------------------------------------- the slot law, as SQL
-- IMMUTABLE and STRICT so a CHECK may call it. `regexp_matches(…, 'g')` is
-- set-returning and cannot sit in a CHECK directly, which is the whole
-- reason this is a function rather than an expression. Plain CREATE, never
-- OR REPLACE: a replaceable body can hijack a guard without touching its
-- call site, and this file mints no such hazard.
CREATE FUNCTION spine.template_slots_declared(body text, slots text[])
RETURNS boolean LANGUAGE sql IMMUTABLE STRICT AS $$
  SELECT (SELECT coalesce(array_agg(DISTINCT m[1] ORDER BY m[1]), '{}'::text[])
          FROM regexp_matches(body, '\{([^{}]*)\}', 'g') AS m)
       = (SELECT coalesce(array_agg(DISTINCT x ORDER BY x), '{}'::text[])
          FROM unnest(slots) AS x);
$$;

COMMENT ON FUNCTION spine.template_slots_declared(text, text[]) IS
    'Every `{…}` run in the body is a declared slot, and every declared '
    'slot is named in the body. Equality both ways: a body naming an '
    'undeclared slot ships a literal `{place}` to a frightened person, and '
    'a declared slot the body never names is a row claiming a fill nobody '
    'reads. The extraction is `[^{}]*`, not `[a-z_]+`, so a mis-cased or '
    'oddly spelled slot cannot slip past by failing to match. '
    'TWO RESIDUALS, DISCLOSED (door F9). (1) ASCII BRACES ONLY: a FULLWIDTH '
    'pair (U+FF5B/U+FF5D) is invisible to this function AND to '
    'notify/templates.py::render, which substitutes the same `[^{}]*` — so '
    'such a run is never treated as a slot and renders to the member '
    'LITERALLY, as the founder typed it. That is fail-closed rather than '
    'fail-open (nothing is substituted, no slot is silently dropped, no '
    'value is injected), and it is named here rather than papered over with '
    'a widened character class that would be whack-a-mole across every '
    'brace-like codepoint. (2) A DUPLICATE DECLARATION IS ACCEPTED: both '
    'sides are DISTINCT-ed, so slots = {campus,campus} passes. Harmless and '
    'known — the fill is keyed by name and resolves each slot once.';

-- ------------------------------------------------------------ the store
CREATE TABLE spine.notice_templates (
    release_id      text NOT NULL REFERENCES spine.releases (release_id),
    template_id     text NOT NULL,
    -- 0075's four bands plus the NULL its own COMMENT names "unclassified".
    -- A null cannot key a row, so the absence gets a word — and the word is
    -- the column's own documented meaning, not a new one.
    urgency_key     text NOT NULL CHECK (urgency_key IN
                    ('unclassified','routine','elevated','urgent','critical')),
    harm_correction boolean NOT NULL,
    slots           text[] NOT NULL,
    body            text NOT NULL,
    -- **THE SHEETS' OWN LAW, CITED DIRECTLY — NOT A CODE CLASS (door
    -- F10).** This comment used to say these were "the lexicon's own
    -- classes, one module over (web/src/console/lexicon.ts)". They are not:
    -- `BUILD_AUTHORED` was DELETED from that file when A35 seated, and its
    -- own guard demanded the deletion rather than an emptying. Citing a
    -- class that no longer exists points the next reader at nothing. The
    -- real authority is A35/A43/A44's shared law, which this store carries
    -- one surface over: the build's words are MARKED as the build's until
    -- his hand touches one, and a ratified sentence carries the sitting
    -- that ratified it in the same place a drawn sentence carries its
    -- `L<n>`. The WORD `BUILD_AUTHORED` is kept deliberately — it is the
    -- house term for "the build wrote this, he has not ruled it", and the
    -- lexicon has none left to mark only because he ruled them all.
    authority       text NOT NULL CHECK (authority IN
                    ('BUILD_AUTHORED','FOUNDER_RATIFIED')),
    cite            text,
    PRIMARY KEY (release_id, template_id),
    -- **THE SELECTION IS DETERMINISTIC AT THE SCHEMA.** Two rows for one
    -- shape would make "which template serves this notice" an ORDER BY
    -- somebody has to remember, and the answer would be arbitrary on the
    -- day it mattered.
    CONSTRAINT one_template_per_reachable_shape
        UNIQUE (release_id, urgency_key, harm_correction),
    CONSTRAINT a_ratified_text_carries_its_cite CHECK (
        (authority = 'FOUNDER_RATIFIED') = (cite IS NOT NULL)),
    -- **AND THE CITE IS A SHAPE, NOT FREE TEXT (door F3).** The paired
    -- CHECK above only demands that SOMETHING is there, so `cite = 'x'`
    -- satisfied it and a ratified row could carry an unfalsifiable
    -- attribution. The console sentence guard already holds its cites to a
    -- shape (`A\d+-RAT <date>` / `L\d{2,3}`) on the CHROME; these are the
    -- words a frightened person reads, so the graver surface gets at least
    -- the same discipline. A sitting and a date, or nothing.
    CONSTRAINT a_cite_names_a_sitting_and_a_date CHECK (
        cite IS NULL OR cite ~ '^A[0-9]+-RAT [0-9]{4}-[0-9]{2}-[0-9]{2}$'),
    CONSTRAINT every_slot_the_body_names_is_declared CHECK (
        spine.template_slots_declared(body, slots)),
    CONSTRAINT the_body_carries_no_stray_brace CHECK (
        regexp_replace(body, '\{[^{}]*\}', '', 'g') !~ '[{}]'),
    -- **A BOUND, STATED RATHER THAN LEFT OPEN (door F9).** `text` is
    -- unbounded, and the first wire this store feeds is SMS. 1000 is a
    -- sanity bound and not a wire law: the longest candidate here renders to
    -- ~230 characters, a concatenated SMS runs to roughly 1600, and the
    -- segmentation the carrier actually performs is not modelled anywhere in
    -- this repo. **ITS CEILING, NAMED:** this bounds the BODY, and a
    -- pathological slot VALUE can still push the rendered message past it —
    -- a runtime fact that belongs to piece 2's wire, where the segments are
    -- counted and paid for.
    CONSTRAINT the_body_is_bounded CHECK (length(body) <= 1000)
);

COMMENT ON TABLE spine.notice_templates IS
    'THE SENTENCES A MEMBER READS, as a ratified release (founder ruling '
    'D-086, 2026-08-17: "the machine SELECTS a ratified template and FILLS '
    'it from the card; it never authors member-facing prose"). GLOBAL like '
    'the taxonomy: these are the founder''s sentences, not a campus''s '
    'content — the institution''s own name is the `{campus}` slot. '
    'INSERT-only, so his ruling arrives as notice-templates/v1 and never '
    'as an UPDATE to a word already sent.';

COMMENT ON COLUMN spine.notice_templates.urgency_key IS
    'The selection key''s first half: `spine.notices.urgency`, with NULL '
    'spelled `unclassified` because a null cannot key a row. 0075''s own '
    'COMMENT is the definition being carried, not a new reading.';

COMMENT ON COLUMN spine.notice_templates.harm_correction IS
    'The selection key''s second half: 0086''s lineage. A confession is not '
    'a louder notice — it says we told you something wrong — so it is a '
    'different sentence, not a different tone on the same one. This is the '
    'second of F-D''s two byte-identities (2026-08-17), closed at the key.';

COMMENT ON COLUMN spine.notice_templates.slots IS
    'The slot names this body fills, held EQUAL to the `{…}` runs in the '
    'body by spine.template_slots_declared. The correction rows declare '
    '`{campus}` alone and no `{place}`, and that is measured rather than '
    'lazy: notify/confession.py mints a confession from a HUMAN NAMING THE '
    'HARMED and holds no entity at all, so a place slot there could only '
    'be filled by the machine inventing one.';

COMMENT ON COLUMN spine.notice_templates.authority IS
    'BUILD_AUTHORED = mine, unratified, and notify/templates.py::render_body '
    'REFUSES it — a candidate cannot become member-facing bytes anywhere. '
    'FOUNDER_RATIFIED = his, and the cite says which sitting. The value can '
    'never be flipped: the INSERT-only trigger makes ratification a NEW '
    'RELEASE, which is taxonomy law 8 applied to sentences.';

-- Law 8 ENFORCED, not declared — the house function 0005 wrote and every
-- later migration reused. ENABLE ALWAYS because a superuser needing no DDL
-- at all can otherwise set session_replication_role = replica and walk
-- straight through it (0034/0035's lesson).
CREATE TRIGGER notice_templates_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.notice_templates
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.notice_templates ENABLE ALWAYS TRIGGER
    notice_templates_insert_only;

-- ---------------------------------------------- the seven candidates
-- **EVERY ONE OF THESE IS MINE AND NONE OF THEM MAY SHIP.** They exist so
-- the machinery can be built and driven against real rows, and so the
-- founder has something to strike, rewrite or ratify rather than a blank
-- sheet. `A45_NOTICE_TEMPLATES.md` carries all seven with their derivation.
--
-- **THE BAND CLAUSE IN EACH BODY IS HIS OWN RATIFIED SENTENCE, TURNED INTO
-- THE MEMBER'S VOICE** — `understand/prompts.py`'s U4 block (`A40-PROMPT-RAT
-- 2026-08-15`, drift-guarded), which defines the four bands as facts about
-- a person: critical — "someone is in danger, or cut off from where they
-- must be, now"; urgent — "someone is being harmed by this today: cannot
-- get in, cannot get out, cannot get what they need"; elevated — "it is
-- degrading someone's day and will get worse if it waits"; routine — "it
-- should be fixed, and nobody is being hurt while it waits". So the
-- register of each candidate is not invented: it is the band definition he
-- already ruled, said to the person the band is about.
--
-- **NOTHING HERE INSTRUCTS.** His drawn evacuation body says "Leave
-- Halvorsen Hall now by the nearest stairwell exit… Gather at the Quad
-- flagpole" — and the record holds no evacuation instruction, no muster
-- point and no restoration time. A template that said it would be the
-- machine asserting a fact nobody gave it, which is worse than saying less.
-- Who may type an instruction is the sheet's first question (F-A45-1).
INSERT INTO spine.notice_templates
  (release_id, template_id, urgency_key, harm_correction, slots, body,
   authority, cite)
VALUES
  ('notice-templates/v0', 'ordinary.critical', 'critical', false,
   ARRAY['campus','place'],
   'Safety notice about {place}. Someone may be in danger there right now, '
   'or cut off from where they must be. Open the link in this message for '
   'what is known. If this is an emergency, call 911. — {campus}',
   'BUILD_AUTHORED', NULL),

  ('notice-templates/v0', 'ordinary.urgent', 'urgent', false,
   ARRAY['campus','place'],
   'Campus notice about {place}. Someone is being harmed by this today. '
   'They cannot get in, get out, or get what they need. Open the link in '
   'this message for what is known. If this is an emergency, call 911. '
   '— {campus}',
   'BUILD_AUTHORED', NULL),

  ('notice-templates/v0', 'ordinary.elevated', 'elevated', false,
   ARRAY['campus','place'],
   'Campus notice about {place}. This is degrading someone''s day, and it '
   'will get worse if it waits. Open the link in this message for what is '
   'known. — {campus}',
   'BUILD_AUTHORED', NULL),

  ('notice-templates/v0', 'ordinary.routine', 'routine', false,
   ARRAY['campus','place'],
   'Campus notice about {place}. Something there should be fixed. Nobody '
   'is being hurt while it waits. Open the link in this message for what '
   'is known. — {campus}',
   'BUILD_AUTHORED', NULL),

  ('notice-templates/v0', 'ordinary.unclassified', 'unclassified', false,
   ARRAY['campus','place'],
   'Campus notice about {place}. We have not classed how urgent this is, '
   'so we are telling you now rather than waiting. Open the link in this '
   'message for what is known. If this is an emergency, call 911. '
   '— {campus}',
   'BUILD_AUTHORED', NULL),

  ('notice-templates/v0', 'correction.critical', 'critical', true,
   ARRAY['campus'],
   'We told you something wrong, and this corrects it. Read this now. '
   'Someone may be in danger, or cut off from where they must be. Open the '
   'link in this message for what changed. If this is an emergency, call '
   '911. — {campus}',
   'BUILD_AUTHORED', NULL),

  ('notice-templates/v0', 'correction.urgent', 'urgent', true,
   ARRAY['campus'],
   'We told you something wrong, and this corrects it. Read this today. '
   'Someone is being harmed by what we got wrong. Open the link in this '
   'message for what changed. If this is an emergency, call 911. '
   '— {campus}',
   'BUILD_AUTHORED', NULL);

-- ------------------------------------- the notice remembers its selection
-- Three columns, moving together or not at all. They ride the DRAFT for
-- the same reason `urgency` and `harm_correction` do — `notify/compose.py`:
-- *"a fact about the notice, decided when it is drafted, not re-derived at
-- approval or send time where nobody is looking."* The BODY is not stored:
-- (release, template, slots) renders to one string deterministically, the
-- release is immutable, and a second copy of the text is a second thing to
-- keep true.
ALTER TABLE spine.notices
    ADD COLUMN template_release text,
    ADD COLUMN template_id      text,
    ADD COLUMN template_slots   jsonb;

-- MATCH SIMPLE (the default) is what is wanted: a notice drafted before
-- this migration carries all three NULL and satisfies the FK, while a
-- notice that names a template must name one that EXISTS in an immutable
-- release — so a sealed selection stays resolvable forever, which is the
-- same property taxonomy law 8 gives a historical card.
ALTER TABLE spine.notices ADD CONSTRAINT notices_template_fkey
    FOREIGN KEY (template_release, template_id)
    REFERENCES spine.notice_templates (release_id, template_id);

ALTER TABLE spine.notices ADD CONSTRAINT the_selection_is_whole CHECK (
    num_nonnulls(template_release, template_id, template_slots) IN (0, 3));

COMMENT ON COLUMN spine.notices.template_release IS
    'The notice_templates release this notice''s words come from (D-086 '
    'piece 1). Immutable by FK into an INSERT-only release, so what a '
    'signature covered can still be rendered byte-identically years later.';

COMMENT ON COLUMN spine.notices.template_id IS
    'WHICH ratified sentence serves this notice, selected by '
    'notify/templates.py from (urgency, harm_correction) — never by a '
    'caller. NULL only on a notice drafted before 0103; nothing writes NULL '
    'today, because compose_notice refuses a notice it cannot give words.';

COMMENT ON COLUMN spine.notices.template_slots IS
    'The RESOLVED slot values, frozen at draft: {campus} from '
    'spine.tenants.display_name, {place} from graph.nodes.label for the '
    'card''s resolved entity. Person-data-clean by two independent facts — '
    'the NAMEABLE partition (understand/prompts.py) keeps member_ref and '
    'every other furniture type out of the label read, and pii.non_'
    'fictional_pii runs over the values before they are written. PIECE 2 '
    'OWES THIS COLUMN AN IMMUTABILITY-AFTER-APPROVAL RULE: spine.notices '
    'is UPDATE-able for state, and §5.6''s "any change to CONTENT after '
    'approval invalidates it" cannot be true until the body enters '
    'rendering_hash and this column stops moving.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0103', '(computed by the apply harness at apply time)');

COMMIT;
