-- 0095 — THE LAST INCH GETS CLOSED BY A NAME.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING R4a (FRONTIER COUNCIL,
-- 2026-08-12), verbatim:** *"(a) the RESOLVE act behind require_operator
-- (named human closes the last inch, reasoned, sealed — the withdraw
-- precedent)."*
--
-- 0091 opened the task and 0094 gave the opening its word. Nothing has
-- ever CLOSED one: `resolved_at` has sat on this table since 0007
-- (migration zero) as a bare nullable timestamp, and every reader in the
-- repo treats `resolved_at IS NULL` as "still open" — `escalation_read.
-- py`'s `_OPEN`, and 0091's partial unique index that makes the sweep
-- idempotent. So the column that ENDS a person's last inch is already
-- load-bearing in two places and carries no account of who ended it or
-- why. This migration is that account, and the seal for it.
--
-- ── (1) THE MINTED LITERAL — the closing half of 0094's word ──────────
-- `restore_reach.opened` (0094) says the machine could not reach a
-- person. Nothing says a human did. Minting vocabulary is a founder act
-- — the 0076 / 0079 / 0084 / 0094 precedent, each one a ruling — and R4a
-- is that ruling for this word: the act he named is *"reasoned, sealed"*,
-- and a seal needs a literal the closed allowlist admits.
--
-- It is `restore_reach.resolved`, in the namespace 0094 opened, and it is
-- CARD-SCOPED for exactly 0094's reason: `restore_reach` is not one of
-- 0002's four system-scoped namespaces, so `card_scope` refuses a
-- card-free seal and the act carries the NOTICE'S OWN CARD — the same
-- card `restore_reach.opened` sealed against, so the opening and the
-- closing of one person's last inch sit on one card's chain.
--
-- **DELIBERATELY NOT `notice.resolved`-shaped and not retention's
-- `restore.performed`:** this closes a TASK about one person, not a
-- notice and not a service. Borrowing either would file a named human's
-- walk under machinery about something else.
--
-- ── (2) THE ROW LEARNS WHO CLOSED IT AND WHY ─────────────────────────
-- Two columns, NULLABLE — because an OPEN task has neither, and that is
-- the majority state of every row this table will ever hold. What makes
-- them honest is the CHECK below, not a NOT NULL they cannot carry.
--
-- ── (3) THE THREE MOVE TOGETHER OR NOT AT ALL ────────────────────────
-- `_end_notice` (notify/lifecycle.py:92-99) refuses in PYTHON an ending
-- signed by nobody — *"an ending signed by nobody is a false record of
-- who was in the loop"* — and an ending with no reason — *"an ending
-- nobody can explain is an ending nobody can appeal"*. That is the right
-- law and the wrong place for it to live ALONE: the Python refusal binds
-- one caller, and `resolved_at` is a column any future sweeper, backfill
-- or hand-run `UPDATE` can set. A task that reads RESOLVED with no human
-- behind it drops a person off the last-inch queue with nobody
-- accountable for the walk — the quietest possible failure on the one
-- surface whose whole job is to not lose a person.
--
-- So the law is a CHECK: all three or none, and neither text may be
-- blank or whitespace (the same one-space-over falsehood
-- `console_api.py` refuses at the edge, refused here where every writer
-- meets it). **MEASURED CONSEQUENCE, named rather than discovered:** the
-- two bare `UPDATE … SET resolved_at = now()` statements in
-- `db/apply_harness.py` (0091's and 0094's re-open probes) and the one in
-- `test_console_escalations.py` were the only writers in the repo, and
-- all three are moved in the same act to carry a resolver and a reason.
-- Nothing else in `packages/` writes this column.
--
-- The columns are TEXT and not a registry FK for the same reason
-- `notices.owner_ref` and `approvals.approver_ref` are: there is no
-- operator FK anywhere in the schema, and inventing one here would make
-- this table the first to demand a directory row for a handle that,
-- since 0092, the SESSION already witnessed at the edge.

BEGIN;

-- ── (1) the minted word ──────────────────────────────────────────────
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES ('restore_reach.resolved', 'restore_reach', 'v1-r4a',
        'R4a ratified 2026-08-12 (frontier council): a NAMED HUMAN closed '
        'a restore-reach task — they reached the person by hand and said '
        'why. The closing half of restore_reach.opened. Sealed by '
        'notify/restore_reach.py::resolve_restore_reach_task in the SAME '
        'transaction as the row it records, one seal per task actually '
        'closed (a second resolve moves nothing and seals nothing). '
        'Card-scoped: the seal carries the notice''s own card, the same '
        'card the opening sealed against. Payload: task_id, notice_id, '
        'member_ref, opened_reason, high_need, resolved_by, '
        'resolved_reason. It records a HUMAN''S CLAIM to have reached '
        'someone, not a delivery the wire proved — presumed, not '
        'confirmed, and the word "resolved" means the task is closed, '
        'never that a receipt exists.');

-- ── (2) the row learns who closed it and why ─────────────────────────
ALTER TABLE spine.restore_reach_tasks
    ADD COLUMN resolved_by     text,
    ADD COLUMN resolved_reason text;

-- ── (3) the three move together or not at all ────────────────────────
ALTER TABLE spine.restore_reach_tasks
    ADD CONSTRAINT restore_reach_resolved_together CHECK (
        (resolved_at IS NULL
         AND resolved_by IS NULL AND resolved_reason IS NULL)
     OR (resolved_at IS NOT NULL
         AND resolved_by IS NOT NULL AND btrim(resolved_by) <> ''
         AND resolved_reason IS NOT NULL AND btrim(resolved_reason) <> ''));

COMMENT ON TABLE spine.restore_reach_tasks IS
    'The waiting task canon''s endpoint-invalidation law and unreached '
    'law both open (ARCHITECTURE.md:462-475 and :803-807): a person who '
    'is still OWED this notice and whom the machine did not reach. '
    'Extended by 0091 (founder ruling 4, 2026-08-11) — 0007 minted it '
    'with no notice link, no reason, no high-need mark and no '
    'uniqueness, none of which can express the law it exists for. '
    'SEALED since 0094 (founder ruling R6, 2026-08-12): opening one '
    'stages spine.event_literals'' restore_reach.opened beside the row, '
    'in the same transaction, carrying task_id/notice_id/member_ref/'
    'reason/high_need. A task that exists with no seal behind it is a '
    'row somebody wrote outside the worker. CLOSED BY A NAME since 0095 '
    '(founder ruling R4a, same council): resolving one sets resolved_at, '
    'resolved_by and resolved_reason TOGETHER (the CHECK admits no other '
    'shape) and stages restore_reach.resolved in the same transaction. '
    'resolved_at IS NULL is the OPEN predicate every reader uses and '
    '0091''s partial unique index rests on it.';
COMMENT ON COLUMN spine.restore_reach_tasks.resolved_by IS
    'THE NAMED HUMAN WHO WALKED THE LAST INCH (0095, founder ruling R4a '
    '2026-08-12). The session-witnessed operator handle from '
    'spine.operators (0092), fed by the acting route from the signed '
    'cookie — never a string a client supplied. NULL exactly while the '
    'task is open; restore_reach_resolved_together refuses a resolution '
    'signed by nobody, because a task that closes with no human behind '
    'it drops a person off the queue with nobody accountable for the '
    'walk. TEXT and not an FK, the owner_ref/approver_ref precedent: no '
    'operator FK exists anywhere in this schema.';
COMMENT ON COLUMN spine.restore_reach_tasks.resolved_reason IS
    'WHAT THE HUMAN DID, in their own words — how they reached this '
    'person, or why the obligation is closed. Free text (unlike `reason`, '
    'which is a ratified allowlist) because the machine opened the task '
    'from a fact it knows and the human closes it from a fact only they '
    'can state. Never blank: restore_reach_resolved_together refuses '
    'whitespace one space over from empty, the same falsehood the acting '
    'route refuses at the edge.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0095', '(computed by the apply harness at apply time)');

COMMIT;
