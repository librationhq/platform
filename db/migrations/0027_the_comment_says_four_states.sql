-- 0027_the_comment_says_four_states.sql — the LIVE view told a DBA a
-- vocabulary that was missing a state (the fourth door's P2-8).
--
-- `0026` added `declined` as a fourth `assist_state` and re-issued the
-- view with `CREATE OR REPLACE VIEW`. **`CREATE OR REPLACE VIEW`
-- PRESERVES the existing comment** — it does not clear it, and `0026`
-- never issued its own `COMMENT ON VIEW`. So the installed comment is
-- still `0025`'s, and `\d+ console.queue` has been telling anyone who
-- looked:
--
--     `assist_state` is understood / raw_degraded / not_run
--
-- Four states, three named. **In the migration whose own header argues
-- that collapsing states is the lie this slice exists to refuse.** A
-- DBA reading the object's own documentation would conclude a card the
-- model DECLINED cannot be distinguished — which is exactly the belief
-- `0026` was written to destroy.
--
-- The correction is a forward migration, never an edit to `0026`: an
-- applied migration is a fact about what ran, and rewriting it would
-- make the record disagree with every database that already has it.
--
-- **AND THE COMMENT NOW HAS A WITNESS.** Prose about a column drifts
-- from the column silently — that is the whole of this finding. The
-- guard in `test_console.py` reads `obj_description` from the LIVE
-- catalog and requires every state the `CASE` can actually return to
-- be named in it, so the next state added without a comment fails
-- rather than misinforms.

BEGIN;

COMMENT ON VIEW console.queue IS
    'THE OPERATOR WORK QUEUE — one row per non-terminal card, through a '
    'DEFINER view owned by an unprivileged role that cannot read '
    'reporter_ref or person_ref. `assist_state` is one of FOUR: '
    'understood / declined / raw_degraded / not_run — read from what was '
    'SEALED and never from live breaker health. `declined` is a run the '
    'model COMPLETED and handed back (needs_operator, or gated at U1); '
    '`raw_degraded` is a run it could not answer at all and it wins over '
    'both, because the operator is looking at a card whose understanding '
    'is in doubt and the doubt is the fact that governs. Presumed is '
    'never shown as confirmed.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0027', '(computed by the apply harness at apply time)');

COMMIT;
