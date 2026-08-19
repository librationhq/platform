-- 0104 — THE WORDS A FRIGHTENED PERSON READS ARE HIS: notice-templates/v1
--
-- THE A45 SITTING, 2026-08-20 (vault record
-- `1_Truth/decisions/2026-08-20-A45-sitting-the-words-a-frightened-person-
-- reads.md`, commit 0fdd352): the founder ruled on the sheet's own round
-- plan — ten selections — and ratified ALL SEVEN candidate bodies AS BUILT,
-- VERBATIM. Not one word here is new. What changes is WHOSE they are:
-- 0103's seven rows were BUILD_AUTHORED with a NULL cite, and
-- `notify/templates.py::render_body` REFUSED to turn any of them into
-- member-facing bytes. These seven are FOUNDER_RATIFIED, cite
-- `A45-RAT 2026-08-20`, and render_body will render them.
--
-- THIS IS A NEW RELEASE, NEVER AN UPDATE — taxonomy law 8 applied to
-- sentences. `spine.notice_templates` is INSERT-only (0103's
-- `forbid_release_mutation`, ENABLE ALWAYS), so v0's candidates stay
-- exactly where they are forever, beside the words he ruled. The record of
-- what the build proposed and what the founder ratified stands side by
-- side, which is the taxonomy's own property.
--
-- `release_in_force` MOVES BY ITSELF: it orders AUTHORITY FIRST (a release
-- holding any FOUNDER_RATIFIED row outranks every release holding none —
-- 0103's door-driven cure), so v1 takes over with no code change, and no
-- later candidate sitting can ever un-seat it.
--
-- THE SEATING IS A CLAIM UNTIL IT IS VERIFIED AGAINST THE RECORD. A test
-- reads the vault record's seven fenced blocks and these seven rows and
-- asserts byte equality (the A35 precedent: 18/18 exact). A migration that
-- says "his words" and carries a byte he did not ratify is the defect this
-- campaign exists to refuse — presumed shown as confirmed — one layer in.
--
-- THE HONEST CONSEQUENCE OF HIS Q1(a), NOT SMUGGLED: he ruled that a NAMED
-- HUMAN may type an instruction into a declared slot and sign for it. The
-- seven bodies below ratify WITHOUT an `{instruction}` slot, because WHERE
-- it sits in each body, what an EMPTY slot renders, and the guard on a
-- human's typed text are wordings he has not seen (the sheet's own law 6:
-- flagged, not guessed). That is `notice-templates/v2`, one follow-on page,
-- and it lands WITH D-086 piece 2 — the typed text must enter
-- `artifact_hash` before signature, and that binding does not exist yet.
--
-- Fictional register only. The `{campus}` slot resolves to the tenant's own
-- display name at fill; no body below names a person, place or institution.

BEGIN;

INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note)
VALUES ('notice-templates/v1', 'notice_templates',
        'FOUNDER — the A45 sitting, 2026-08-20 (A45-RAT 2026-08-20)',
        '2026-08-20',
        'The seven candidate bodies of notice-templates/v0, ratified AS '
        'BUILT, VERBATIM, by the founder in session 2026-08-20 on the '
        'sheet''s own round plan. Key (urgency, harm_correction) ratified. '
        'Record: 1_Truth/decisions/2026-08-20-A45-sitting-the-words-a-'
        'frightened-person-reads.md (vault 0fdd352). The instruction slot '
        'he ruled (Q1(a)) is v2, with D-086 piece 2.');

INSERT INTO spine.notice_templates
  (release_id, template_id, urgency_key, harm_correction, slots, body,
   authority, cite)
VALUES
  ('notice-templates/v1', 'ordinary.critical', 'critical', false,
   ARRAY['campus','place'],
   'Safety notice about {place}. Someone may be in danger there right now, '
   'or cut off from where they must be. Open the link in this message for '
   'what is known. If this is an emergency, call 911. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v1', 'ordinary.urgent', 'urgent', false,
   ARRAY['campus','place'],
   'Campus notice about {place}. Someone is being harmed by this today. '
   'They cannot get in, get out, or get what they need. Open the link in '
   'this message for what is known. If this is an emergency, call 911. '
   '— {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v1', 'ordinary.elevated', 'elevated', false,
   ARRAY['campus','place'],
   'Campus notice about {place}. This is degrading someone''s day, and it '
   'will get worse if it waits. Open the link in this message for what is '
   'known. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v1', 'ordinary.routine', 'routine', false,
   ARRAY['campus','place'],
   'Campus notice about {place}. Something there should be fixed. Nobody '
   'is being hurt while it waits. Open the link in this message for what '
   'is known. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v1', 'ordinary.unclassified', 'unclassified', false,
   ARRAY['campus','place'],
   'Campus notice about {place}. We have not classed how urgent this is, '
   'so we are telling you now rather than waiting. Open the link in this '
   'message for what is known. If this is an emergency, call 911. '
   '— {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v1', 'correction.critical', 'critical', true,
   ARRAY['campus'],
   'We told you something wrong, and this corrects it. Read this now. '
   'Someone may be in danger, or cut off from where they must be. Open the '
   'link in this message for what changed. If this is an emergency, call '
   '911. — {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20'),

  ('notice-templates/v1', 'correction.urgent', 'urgent', true,
   ARRAY['campus'],
   'We told you something wrong, and this corrects it. Read this today. '
   'Someone is being harmed by what we got wrong. Open the link in this '
   'message for what changed. If this is an emergency, call 911. '
   '— {campus}',
   'FOUNDER_RATIFIED', 'A45-RAT 2026-08-20');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0104', '(computed by the apply harness at apply time)');

COMMIT;
