-- 0129 — THE RECEIPT HOLDS A TOKEN (ruling 252, the appeal; door 5011's B1;
-- maker 4976, 2026-10-11).
--
-- NUMBER PROVISIONAL: other unlanded units also carry an 0129. Whichever
-- lands second renumbers at landing (SR-3, the decision brief of
-- 2026-09-24: "a package that carries a number rebases and renumbers").
--
-- Door 5011 drove the appeal's first anchor, the report's self-asserted
-- `reporter_ref`, as a public oracle: the open queue serves every report's
-- id, a guessed ref opened an appeal in the reporter's name, and the guess
-- then swallowed her own. An anchored appeal is now proved by an OPAQUE
-- PER-REPORT TOKEN that only her receipt carries (the F-009 (A) pattern the
-- read route's own ponytail names): minted at the web door when the report
-- is admitted, returned once in that receipt, and stored here as its
-- sha256 only, so the database holds nothing a reader could replay.
--
-- Nullable on purpose: a report that arrived by text, by the overflow
-- drain or by a named human's re-admission was given no receipt to hold,
-- and can be contested only by the un-anchored standing question.

-- AND THE APPEAL COUNT'S INDEX (door 5064's A9, round 4 of the same unit):
-- every `member_web` arrival now counts the window's appeals
-- (`intake/damper.py::_APPEAL_COUNT_SQL`, twice, under the per-channel lock),
-- and `spine.appeals` is permanent (0112), so without this the damper's own
-- cost grew with a table nothing may delete from (measured by that door:
-- a parallel seq scan, 1.57 ms at 0 rows, 23.88 ms at 400,000). It lives
-- HERE rather than in a migration of its own on purpose: this unit is
-- unlanded and already owns one provisional number; a second would double
-- the renumbering at landing for one index. `test_damper.py::
-- test_appeal_count_is_indexed_at_flood_scale` EXPLAINs the constant and
-- names this index.

BEGIN;

ALTER TABLE spine.reports ADD COLUMN receipt_token_sha256 bytea;

CREATE INDEX appeals_by_clock ON spine.appeals (tenant_id, created_at);

COMMENT ON COLUMN spine.reports.receipt_token_sha256 IS
    'sha256 of the opaque token returned once in the web receipt; proves an '
    'anchored appeal (ruling 252, 0129). NULL: no receipt was given.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
