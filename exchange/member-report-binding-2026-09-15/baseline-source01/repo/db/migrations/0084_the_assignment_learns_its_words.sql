-- 0084 — Q-18 ratified: the assignment vocabulary lands.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING (card 9, 2026-08-09).** §5.4
-- promises every resolve-track transition "clocked and sealed", but
-- 0002's closed table carried exactly one assign.* literal —
-- `assign.stale_escalated`, which means an assignment went STALE and
-- escalated — so the two transitions before it (a case handed to a
-- named human; that human saying "I have it") had no honest words, and
-- the door that searched all 75 literals could construct no substitute.
-- Until this ruling, the delay was itself a quiet veto on the resolve
-- track. The founder ratified the pair; `assign.stale_escalated` keeps
-- its existing meaning untouched.
--
-- `assign.*` is card-scoped (0002's card_scope CHECK) — both new words
-- seal beside the card they move, the same shape as their sibling.

BEGIN;

INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES
  ('assign.assigned', 'assign', 'v1-q18',
   'Q-18 ratified 2026-08-09 (card 9): a case was ASSIGNED to a named '
   'human — the first clocked transition of §5.4''s resolve track. '
   'Payload: card_id, assignee_ref, assigner_ref.'),
  ('assign.acknowledged', 'assign', 'v1-q18',
   'Q-18 ratified 2026-08-09 (card 9): the assigned human said "I have '
   'it" — the acknowledgment §5.4 clocks before the SLA ladder runs. '
   'Payload: card_id, assignee_ref.');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0084', '(computed by the apply harness at apply time)');

COMMIT;
