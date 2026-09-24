-- 0125 — THE RETURN READS A NOTICE'S SEALS BY ITS ID.
--
-- **THE NUMBER IS PROVISIONAL.** Under SR-3 (ruling 88 of 2026-09-24)
-- migration numbers are allocated at landing time by the landing hand; this
-- file is written as the next number on its own base (0124), and the hand
-- renumbers it if another landing takes 0125 first.
--
-- ── WHY ──────────────────────────────────────────────────────────────────
-- U11i's return (`notify/correction.py::correction_holds`, read by the
-- terminal organ every beat for each card reopened for correction, and by
-- `GET /cards/{id}/holds`) joins `spine.events` to `spine.notices` on a
-- notice's honest end: `e.payload->>'notice_id' = n.notice_id::text`. No
-- index covered that expression (the maker's own disclosure; door 4525 A5),
-- so the read walked the tenant's chain. This index is that expression,
-- tenant first, the predicate every read of this table carries.
--
-- ── WHAT IT IS NOT ───────────────────────────────────────────────────────
-- An index only: no row, no column, no constraint, no grant, no trigger and
-- no literal moves. `spine.events` stays INSERT-only (0002); an index is
-- maintained by the insert and changes nothing a seal says. Not measured at
-- scale: the planner's use of it on a long chain is asserted by nothing
-- here, and on a fictional T0 tenant a sequential scan is cheaper anyway.
BEGIN;

CREATE INDEX events_by_notice
    ON spine.events (tenant_id, (payload->>'notice_id'));

COMMENT ON INDEX spine.events_by_notice IS
    'U11i (door 4525 A5): the return from a correction reads a notice''s '
    'sealed end by its id (notify/correction.py::correction_holds).';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0125', '(computed by the apply harness at apply time)');

COMMIT;
