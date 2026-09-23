-- 0090 — `endpoint_suppressions` IS DEAD. `channel_suppressions` IS THE STORE.
--
-- **FOUNDER RULING 5 (2026-08-11):** *"BOUNCE STORE: channel_suppressions
-- (source='bounce'); 0007's endpoint_suppressions declared DEAD by a
-- migration that says so loudly — one store for one law."*
--
-- 0007 minted `spine.endpoint_suppressions` as FX-6's sketch of canon's
-- endpoint-invalidation law, keyed on `(member_ref, handle_ref)` with a
-- four-word reason CHECK. Nothing has ever written it. 0081 then built
-- the store the law actually needs — `spine.channel_suppressions`, keyed
-- on `(channel, endpoint)`, because a suppression is a fact about a PHONE
-- OR A MAILBOX and is true whether or not we know whose it is (Q-37: an
-- unmatched STOP had nowhere to live, and a later roster sync could text
-- a number that already said STOP). It carries the five immutability laws
-- 0069-0072 taught: undeletable, untruncatable, supersession-only, born
-- present, one live row per endpoint.
--
-- TWO TABLES FOR ONE LAW IS THE DEFECT, NOT THE TIDINESS PROBLEM. The
-- suppression store is consulted at the send mint before every routine
-- message to a person. A second table that LOOKS like the store is a
-- reader that consults the wrong one — and the wrong one is empty, so the
-- failure mode is not an error, it is a routine notice reaching an
-- endpoint that said STOP. That is the one TCPA promise this system must
-- not break, and it fails silently.
--
-- **WHAT THIS MIGRATION DOES, AND WHAT IT DELIBERATELY DOES NOT.** It
-- DECLARES, in the one place a reader of the LIVE database will meet the
-- table — `\d+`, `obj_description`, every schema dump — that this table is
-- dead and where the live law is. It revokes nothing, drops nothing,
-- guards nothing:
--   * DROPPING it is a founder-shaped act on a MIGRATION ZERO table (the
--     ratified baseline), and a drop is the one change that cannot be
--     walked back by reading the record;
--   * a REFUSE-ALL-WRITES trigger would be a guard against a caller that
--     does not exist — nothing in `db/`, `packages/` or `evals/` writes
--     this table (grepped, not assumed), and inventing a guard for an
--     empty room is how a repo grows machinery nobody can retire.
-- If a writer ever appears, the honest next step is the drop, with the
-- founder's word on it. Until then the declaration is the whole cure, and
-- it is machine-held: `db/apply_harness.py` re-reads this comment on every
-- apply, so a later migration that quietly replaces it fails the gate
-- rather than restoring the ambiguity.

BEGIN;

COMMENT ON TABLE spine.endpoint_suppressions IS
    'DEAD (founder ruling 5, 2026-08-11). Never written. THE live '
    'suppression store is spine.channel_suppressions (0081): endpoint-'
    'keyed, supersession-only, one live row per (channel, endpoint), read '
    'by the send mint. One store for one law — do not write here, do not '
    'read here, and do not build a second reader of a table that has '
    'always been empty.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0090', '(computed by the apply harness at apply time)');

COMMIT;
