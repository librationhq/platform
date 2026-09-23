-- 0094 — THE LAST INCH GETS ITS WORD AND ITS SEAL.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING R6 (FRONTIER COUNCIL,
-- 2026-08-12)**, taken across the restore-reach flags:
--   * *"(2) a wire-refused send opens the task IMMEDIATELY"*
--   * *"(3) task-opening seals a minted `restore_reach.opened` event"*
--   * *"(5) a hard-failed SMS fast-paths"*
--   * *"(6) high_need == declared until criteria-engine v2"*
-- (6) needs no schema — it is pinned as a witness. (2), (3) and (5) need
-- exactly what is here: one minted word for the chain, and one widened
-- arm on the task's reason allowlist.
--
-- ── (1) THE MINTED LITERAL — the flag the queue carried as "yours" ────
-- 0091 said it plainly and refused to guess: *"NO EVENT LITERAL.
-- `spine.event_literals` is a closed, insert-only allowlist and carries
-- no word for opening this task … Minting vocabulary is a founder act —
-- the 0076/0079/0084 precedent, each one a ruling — so the task ROW is
-- the record and the seal awaits his word."* He gave the word, spelled
-- it, and this is that same declared act one more time.
--
-- `restore_reach.*` is a NEW NAMESPACE and it is CARD-SCOPED by 0002's
-- own `card_scope` CHECK: only `degrade`/`restore`/`anchor`/`access` may
-- seal without a card, and `split_part('restore_reach.opened','.',1)`
-- is none of those. So every seal carries the NOTICE'S OWN CARD, read
-- from `spine.notices` — the card the whole incident hangs off, the same
-- one `notice.drafted` and `delivery.endpoint_suppressed` already seal
-- beside. **It is deliberately NOT `restore.*`.** That namespace is
-- retention's (`restore.performed`) and is system-scoped; borrowing it
-- would have bought a card-free seal by filing a person's last-inch task
-- under a namespace about restoring service.
--
-- ── (2) THE REASON ALLOWLIST WIDENS BY ONE, AND ONLY ONE ─────────────
-- 0091 gave the task a reason CHECK over exactly two facts, because
-- canon opened it from exactly two: a channel timeout that elapsed
-- (ARCH:803-807) and the endpoint-invalidation law's surviving
-- obligation (ARCH:462-475). R6 opens it from a THIRD fact that is
-- neither: **a channel the machine KNOWS is dead.** Two shapes, one
-- fact — the provider refused the send at the wire (`sending → failed`,
-- no accept moment ever, R6's flag 2), or the carrier/ESP failed it
-- after accepting (`gateway_accepted → failed`, R6's flag 5). In both
-- the bytes will never arrive on that channel and no clock will change
-- that, which is exactly why R6 says the task must not wait one.
--
-- Recording either as `unreached_timeout` would tell the human working
-- the last inch that a clock ran out. No clock ran out. That word is
-- what the reason column exists to prevent, so the allowlist widens
-- rather than the meaning of an existing word stretching quietly.
--
-- **ONE WORD FOR BOTH SHAPES, said plainly rather than discovered
-- later:** a wire refusal and a post-accept hard failure are different
-- mechanisms and the same last-inch work — this channel is dead, find
-- the person another way — and the delivery row's own `detail` carries
-- the provider's exact words for whoever needs the mechanism. **IT IS
-- FOUNDER-SHAPED, on 0091's own terms** (*"if the founder wants a
-- different shape … this migration is the one place to change"*): if he
-- wants the wire refusal and the dead carrier told apart on the row,
-- that is one more arm here and a two-line change in the worker.
--
-- `DROP CONSTRAINT` + re-ADD in the same BEGIN is the declared act
-- 0075/0076/0080/0091 each made on the policy allowlist; the TWO prior
-- arms are byte-identical (verified against 0091), nothing refused
-- before is admitted now, and the constraint keeps its name so the live
-- probe that re-witnesses it (`named="restore_reach_tasks_reason_check"`
-- in db/apply_harness.py) still names the thing that refuses.
--
-- ── (3) AND 0091'S COMMENT IS BROUGHT TRUE IN THE SAME ACT ───────────
-- It says opening a task is NOT sealed. That was true when it was
-- written and is false the moment this migration applies, and a stale
-- comment on a table is a lie a reader has no way to catch.

BEGIN;

-- ── (1) the minted word ──────────────────────────────────────────────
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES ('restore_reach.opened', 'restore_reach', 'v1-r6',
        'R6 ratified 2026-08-12 (frontier council): a RESTORE-REACH task '
        'was opened for a person the machine did not reach and who is '
        'still owed the notice — the last inch waiting for a named human. '
        'Sealed by notify/restore_reach.py in the SAME transaction as '
        'the task row it records, one seal per task actually opened (an '
        'idempotent re-sweep that opens nothing seals nothing). '
        'Card-scoped: the seal carries the notice''s own card. Payload: '
        'task_id, notice_id, member_ref, reason, high_need.');

-- ── (2) the reason allowlist widens by one arm ───────────────────────
ALTER TABLE spine.restore_reach_tasks
    DROP CONSTRAINT restore_reach_tasks_reason_check;
ALTER TABLE spine.restore_reach_tasks
    ADD CONSTRAINT restore_reach_tasks_reason_check CHECK (reason IN (
        -- the channel timeout elapsed from ACTUAL DISPATCH with no
        -- projection at gateway-accepted-or-better (ARCH:803-807)
        'unreached_timeout',
        -- the endpoint-invalidation law: the obligation SURVIVES the
        -- suppression and the person is still owed the notice (ARCH:471)
        'endpoint_suppressed',
        -- R6 (2026-08-12): a channel the machine KNOWS is dead — the
        -- wire refused it (flag 2) or it hard-failed after accept
        -- (flag 5). No clock is waited, because no clock can help.
        'channel_failed'));

-- ── (3) the table's own words, brought true ──────────────────────────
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
    'row somebody wrote outside the worker.';
COMMENT ON COLUMN spine.restore_reach_tasks.reason IS
    'WHY this person is last-inch work, in the words a human working it '
    'needs: a ratified clock ran out (unreached_timeout), the endpoint '
    'is gone but the obligation survives (endpoint_suppressed), or a '
    'channel is DEAD and no clock will fix it (channel_failed — R6 '
    '2026-08-12, covering both the wire refusal that never left and the '
    'carrier failure after accept). Never free text: a third fact was a '
    'founder question and a fourth still is.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0094', '(computed by the apply harness at apply time)');

COMMIT;
