-- 0129 — THE LIVING AUDIENCE IS COMPARED (RA-1; ledger row G-A14-a).
--
-- **THE NUMBER IS PROVISIONAL.** Under SR-3 (ruling 88 of 2026-09-24)
-- migration numbers are allocated at landing time by the landing hand. This
-- file takes the next free number on its own base (the r17 integration
-- branch, whose last is 0128); another unit's builder holds a 0129 on its
-- own branch too, and the stack renumbers at integration.
--
-- ── WHY ──────────────────────────────────────────────────────────────────
-- A standing (`notice_active`) notice's living audience is compared, by
-- identity, with the audience its approval bound; a change beyond GROUNDWORK
-- §7d row 6 parks for a named human, and nothing is applied or sent
-- (`packages/spine/notify/living_audience.py`; the hand's plan RA-1 under
-- its Errata 1, §1.1; the founder's rulings of 2026-09-30 and 2026-10-01,
-- recorded on the records branch). Two facts it needs had no home:
--   * the §5.5 step-1 entities a first look expanded from — so a second look
--     can use the SAME seeds instead of guessing them;
--   * the last delta recorded against a notice's approval — so one delta is
--     recorded (and parked) once, not every beat.
--
-- ── WHAT IT IS NOT ───────────────────────────────────────────────────────
-- Two nullable columns and their comments. No table, trigger, policy, FK,
-- CHECK, grant or literal. `spine.impact_snapshots` stays INSERT-only under
-- its ENABLE ALWAYS trigger (ADD COLUMN rewrites no row and fires no row
-- trigger); every snapshot sealed before this file reads NULL, which the
-- comparison refuses by name (`seeds_unrecorded`) rather than guessing.
-- `spine.notices` keeps 0106's content fence: the digest is not one of the
-- four content columns and not `approval_id`.
BEGIN;

ALTER TABLE spine.impact_snapshots ADD COLUMN seeds text[];
COMMENT ON COLUMN spine.impact_snapshots.seeds IS
    'The §5.5 step-1 entities this assessment expanded from, as `_assess` '
    'received them. NULL on a snapshot sealed before this migration and on a '
    'confession (named, not computed). Name-shaped entity refs only.';

ALTER TABLE spine.notices ADD COLUMN living_delta_digest bytea;
COMMENT ON COLUMN spine.notices.living_delta_digest IS
    'sha256 over a JSON list of this notice''s approval id and the sorted '
    'member references added to and dropped from its living audience, as '
    'last recorded by `notify/living_audience.py`. A ONE-WAY DIGEST OVER '
    'MEMBER REFERENCES: person-derived, and on a small campus enumerable by '
    'anyone who can already read the membership mirror. Operational only: '
    'never sealed, never exported, never logged. NOT reached by any shred '
    'clock (the membership shred clock is unbuilt; see '
    '`compose.py::rendering_artifact`''s note) — a shred of the mirror leaves '
    'this digest unreadable, not erased. NULL means nothing recorded since '
    'approval.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
