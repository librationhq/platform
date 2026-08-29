-- 0123_the_second_ratification_names_the_first.sql — the supersession
-- word (the founder's ruling on the road-walk door's F-T1, 2026-08-29:
-- "Supersession — the honest shape", and his ratification of the
-- vocabulary word `claim.reratified` in the same sitting).
--
-- WHAT THIS ENDS, MEASURED BEFORE IT WAS CURED. The 2026-08-29 widen put
-- `triaged` into `operator_ratify`'s statespec guard so the unratified
-- limbo card would have a human lever. Correct and measured — 7144
-- reachable states unchanged, 28664 → 29452 transitions, 44 actions, 0
-- dead. But `TRIAGED → TRIAGED` is a SELF-LOOP, and a compare-and-swap
-- cannot refuse a self-loop: `UPDATE spine.cards SET base='triaged' …
-- WHERE base='triaged'` returns rowcount 1. Driven live on a throwaway
-- database against the real fixture:
--
--     after ratify #1: triaged ['claim.ratified']
--     SECOND RATIFY SUCCEEDED (no refusal)
--     after ratify #2: triaged ['claim.ratified', 'claim.ratified']
--     organ 6 routes with (newest wins):
--         {'urgency': 'routine', 'safety_adjacent': False}
--
-- Operator A's `urgency='critical', safety_adjacent=True` was SILENTLY
-- overwritten by operator B's `routine/False`. `safety_adjacent` is the
-- Q-38 column `triage/ratify.py` says exists so "a person in danger is
-- still reached" — it overrides a member's ROUTINE opt-out. Both events
-- survived in the chain; nothing in either of them said the second had
-- replaced the first, and `worker.py::_ratified_claims` (ORDER BY seq
-- DESC LIMIT 1) had no way to know it should ask.
--
-- HIS RULING, over two alternatives he was given (refuse the second;
-- revert the widen): allow the second, but make it EXPLICIT — a new
-- event literal that points back at the ratification it supersedes, the
-- way `notice_withdraw_approved` already does. `_ratified_claims` keeps
-- newest-wins, because newest-wins is right; what changes is that the
-- record now says WHAT it replaced and WHY, instead of the older claim
-- vanishing silently.
--
-- THE VOCABULARY, RATIFIED (0084's own form; ~~0122's law~~ **0120's
-- law** that a word and its table row travel together — the Python
-- mirror in statespec/model.py moves in this same change).
-- MISATTRIBUTION CORRECTED 2026-08-29, the arc's own door F4, old words
-- struck: the law is STATED at 0120:19 — "The mirror in
-- statespec/model.py's CLOSED_LITERALS lands in the same change; a word
-- and its table row travel together" — and 0122:18-19 only RESTATES it,
-- crediting 0120 by name in the same breath ("a word and its table row
-- travel together, 0120's law"). This file took the restatement for the
-- statute; so did `test_triage_exits.py`'s docstring, whose own
-- assertion message twenty lines below it already said "0120's law".
-- The witness disagreed with itself before any reader did:
--     claim.reratified   a NAMED HUMAN's second (or later) ratification
--                        of the same card: the claims it now carries, a
--                        typed reason, and `supersedes_seq` — the CHAIN
--                        POSITION of the ratification it replaces.
--
-- WHY THE POINTER IS `seq` AND NOT `event_id`. `verifier/EXPORT_FORMAT.md`
-- is explicit that the canonical envelope is
-- `{actor, card_id, literal, payload, seq, tenant_id}` — `seq` is INSIDE
-- the hashed bytes, and `event_id` is "not part of the canonical bytes,
-- and it is hashed nowhere else either… a transport identifier", where
-- "a relabel applied consistently to both tables is invisible to the
-- proof". A pointer a reader-side verifier cannot resolve against the
-- proof-bound content is decoration. `seq` it is, and NO NEW COLUMN: the
-- payload carries it, exactly as the founder's ruling ② (THE THIRTEENTH
-- COUNCIL, 2026-08-27) put the ratified claims there — "the chain IS the
-- record". ~~The one honest gap~~ THE COMMON CASE is named rather than
-- papered over (RE-SIZED 2026-08-29, the arc's own door F1, old words
-- struck): `seq` is assigned at FOLD time (store/fold.py), so a
-- supersession staged while the act it replaces is ITSELF still
-- staged-and-unfolded carries `supersedes_seq: null` — the chain has not
-- placed that act yet, and inventing a number for it would be the false
-- record this arc exists to refuse. The fold runs on a 30-second beat
-- (worker.py's BEAT_SECONDS = 30), so EVERY self-correction inside one
-- beat carries a null pointer. It was called a gap while the code was
-- not even taking it: `triage/ratify.py` sealed `supersedes_seq =
-- sealed_seq`, the max `seq` over FOLDED ratifications only, so a card
-- with one FOLDED ratification and a second act staged-and-unfolded
-- sealed its THIRD act pointing at its FIRST. Driven, no concurrency:
--     seq 1  claim.ratified    operator-A  routine  /false
--     seq 2  claim.reratified  operator-B  critical /TRUE   -> 1
--     seq 3  claim.reratified  operator-C  routine  /false  -> 1
-- The record said C superseded A; C superseded B, the act that set
-- safety_adjacent = true. A wrong number is trusted where a null invites
-- the rescue rule, so that is this arc's own harm one layer in. Cured in
-- the same change as this correction; the null is now honest and common.
--
-- ~~Fold order preserves stage order (ORDER BY created_at, staging_seq),
-- so the superseded act is still the card's immediately-preceding
-- ratification event by `seq` in every bundle that carries both.~~
-- — CORRECTED 2026-08-29 (the same door), old words struck, because it
-- promises more than the data supports. `created_at` DEFAULTs to `now()`
-- = TRANSACTION START, so the fold preserves stage order WITHIN one
-- transaction and only within one. Two operators correcting one card
-- concurrently both BEGIN before either takes the ratify path's row
-- lock, so the fold can seat the SECOND operator's act at a LOWER `seq`
-- than the first's — measured. The immediately-preceding-ratification
-- rule is a RESCUE, sound on the single-writer path that produces almost
-- every null, and NOT a guarantee under concurrency. The reader-side
-- spec (verifier/EXPORT_FORMAT.md) states the rule and this limit
-- together, because a rule that lives only in a producer's comment is
-- not a rule any reader of a bundle can apply.
--
-- `claim.*` IS CARD-SCOPED and stays that way — `claim` is not one of
-- 0002's four card-free namespaces (degrade/restore/anchor/access), so
-- 0002's `card_scope` CHECK already refuses a card-free seal of this
-- word. NOTHING is dropped, widened or re-added here: the statespec
-- guard is untouched (7144 / 29452 / 44 hold), no CHECK's arms move, and
-- this migration is the 0084 form — one word into the closed table.

BEGIN;

-- the word itself — §5.7's closed table AS THE DATABASE KEEPS IT
-- (spine.event_literals, the FK every staged seal must pass).
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES
  ('claim.reratified', 'claim', 'v1-supersession',
   'founder RATIFIED 2026-08-29 (his ruling on the road-walk door''s '
   'F-T1 — "Supersession — the honest shape", chosen over refusing the '
   'second ratification and over reverting the widen): a NAMED HUMAN''s '
   'second or later ratification of the same card. The widened '
   'operator_ratify guard makes TRIAGE_REVIEW|TRIAGED -> TRIAGED, and a '
   'self-loop is structurally invisible to a compare-and-swap, so the '
   'second act is LAWFUL and must SAY SO. Points back the way '
   'notice_withdraw_approved points at its superseded approval. '
   'Payload: issue_class, entities, urgency, safety_adjacent, '
   'ratification_reason (the typed reason the supersession owes, sealed '
   'AS TYPED), supersedes_seq (the chain position of the ratification '
   'this one replaces — seq, never event_id: EXPORT_FORMAT.md puts seq '
   'inside the canonical bytes and calls event_id a transport '
   'identifier the proof does not bind; null only while the prior act '
   'is staged and not yet folded). A named human''s act — the fold '
   'refuses it with no human to attribute it to.');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0123', '(computed by the apply harness at apply time)');

COMMIT;
