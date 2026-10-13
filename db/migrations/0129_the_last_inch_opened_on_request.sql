-- 0129 — THE LAST INCH OPENED ON REQUEST: A FOURTH REASON WORD.
--
-- **PROVISIONAL NUMBER.** Every unlanded unit claims 0129. The landing
-- re-keys this file to the next free number, re-keys its entries in
-- `packages/spine/tests/test_migrations.py` (ALLOWED_WEAKENINGS and
-- KNOWN_WIDENINGS), re-counts every anchor the corpus carries, and keeps
-- the corpus contiguous. This migration moves no trigger, no policy and no
-- grant, so no ALWAYS, RLS or access anchor should move with it.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING 273 (2026-10-13, batch 4,
-- `exchange/RULINGS_2026-10-13.md`), selected as offered:** *"Mint a fourth
-- reason word — A migration adds `opened_on_request` to 0094's CHECK with
-- its own DRAFT sentence ("A named seat opened this person's last inch and
-- gave the reason."), locked at your weekly review. One honest word in the
-- chain."* Written by maker 5056 (Claude Opus 5.5); none of these comment
-- sentences is the founder's.
--
-- **WHY A WORD.** TERM-1's last-inch act (item 42, decided by the hand
-- under ruling 265) lets a named seat open the last inch for people three
-- correction holds stand on — `never_sent`, `no_last_inch` and a tied
-- `reach_unreadable` — whom the machine's sweep never tasks. None of
-- 0094's three words is true of them: nothing was dispatched, so no clock
-- ran out (`unreached_timeout`); no suppression left them owed
-- (`endpoint_suppressed`); no channel is known dead (`channel_failed`).
-- Sealing any of the three would tell the human working the last inch a
-- fact that is false, which is what the column exists to prevent (0094's
-- own words). So the allowlist widens by one, and only one.
--
-- **THE WORD SAYS WHO OPENED IT, NOT WHAT THE CHANNELS DID.** The seal
-- (`restore_reach.opened`) still carries the seat's name and reason
-- (`requested_by`, `request_reason`), the hold word, and, for the record,
-- the reason the reach derivation finds true of the person's deliveries
-- (`derived_reason`, or null where none is). The sweep's own tasks keep
-- their three words.
--
-- `DROP CONSTRAINT` + re-ADD in the same BEGIN is the declared act 0094
-- made on this same constraint; the THREE prior arms are byte-identical
-- (verified against 0094), nothing refused before is admitted now beyond
-- the one word, and the constraint keeps its name so the live probe that
-- re-witnesses it (`named="restore_reach_tasks_reason_check"` in
-- db/apply_harness.py) still names the thing that refuses.

BEGIN;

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
        'channel_failed',
        -- ruling 273 (2026-10-13): a named seat opened this person's
        -- last inch and gave the reason (TERM-1's last-inch act).
        'opened_on_request'));

COMMENT ON COLUMN spine.restore_reach_tasks.reason IS
    'WHY this person is last-inch work, in the words a human working it '
    'needs: a ratified clock ran out (unreached_timeout), the endpoint '
    'is gone but the obligation survives (endpoint_suppressed), a '
    'channel is DEAD and no clock will fix it (channel_failed — R6 '
    '2026-08-12), or a named seat opened it and gave the reason '
    '(opened_on_request — ruling 273, 2026-10-13; the seat''s name and '
    'reason ride the restore_reach.opened seal). Never free text: a '
    'fifth fact is a founder question.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
