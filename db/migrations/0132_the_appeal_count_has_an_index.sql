-- 0132 — THE APPEAL COUNT HAS AN INDEX (ruling 252, the appeal; maker 4976).
-- ~~0129 — THE APPEAL COUNT HAS AN INDEX~~ — RE-KEYED 2026-10-13 (the
-- appeals' round 11): main took 0129 for HARDENER-1 (`659efeedd`), AC-10
-- re-keyed to 0130, and STAGING-1 is being re-keyed to 0131; the appeals
-- land after both, so this file is 0132 (class 7 of ruling 259: the
-- contiguity rule and a dated reason). The paragraphs below keep 0129
-- where they tell the number as it then stood.
-- ~~0129 — THE RECEIPT HOLDS A TOKEN (ruling 252, the appeal; door 5011's
-- B1; maker 4976, 2026-10-11).~~ — round 5b, 2026-10-12: the token is
-- dropped (below), and the file is renamed for what it still carries.
--
-- NUMBER PROVISIONAL: other unlanded units also carry an 0129. Whichever
-- lands second renumbers at landing (SR-3, the decision brief of
-- 2026-09-24: "a package that carries a number rebases and renumbers").
-- Round 5b, 2026-10-12: HARDENER-1 lands as 0129, and AC-10 and this unit
-- re-key then; this file keeps 0129 until that landing.
--
-- ~~Door 5011 drove the appeal's first anchor, the report's self-asserted
-- `reporter_ref`, as a public oracle … An anchored appeal is now proved by
-- an OPAQUE PER-REPORT TOKEN that only her receipt carries …, and stored
-- here as its sha256 only. Nullable on purpose: a report that arrived by
-- text, by the overflow drain or by a named human's re-admission was given
-- no receipt to hold.~~ — round 5b, 2026-10-12 (the founder's batch, the
-- addendum to item 38): an anchored appeal is proved by MB-1's receipt
-- (ruling 144, `packages/spine/api/receipt_door.py`), the one capability her
-- report has, an HMAC the server recomputes and stores nowhere. So
-- `spine.reports.receipt_token_sha256` is never added: one report, one
-- capability. A report MB-1 hands no receipt (texted, queued, drained,
-- re-admitted, or on a campus that is not fictional) is contested only by
-- the un-anchored standing question, as before.

-- THE APPEAL COUNT'S INDEX (door 5064's A9, round 4 of the same unit):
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

CREATE INDEX appeals_by_clock ON spine.appeals (tenant_id, created_at);

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0132', '(computed by the apply harness at apply time)');

COMMIT;
