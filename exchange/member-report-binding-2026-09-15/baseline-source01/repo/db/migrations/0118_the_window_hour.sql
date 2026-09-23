-- 0118_the_window_hour.sql — the sitting the borrowed rows promised
-- (2026-08-28, ruled by the founder in council, one decision at a time).
--
-- 0115 seeded both escalation clocks BORROWED-AND-DISCLOSED: the approval
-- clock wore seed #12's ratified ack pair (30 min urgent/unclassified,
-- 240 min routine) and the waiting-card clock wore seed #17's ratified
-- 4 h — each row's ratified_by naming the borrow and promising "his
-- number at the window hour supersedes by a version-2 row." THE WINDOW
-- HOUR CAME. His ruling: the borrowed numbers are RATIFIED AS HIS OWN —
-- the values do not move; the authority does. In the same sitting he
-- ratified the breakers' 20,000 ms latency line (see pipeline.py's
-- BREAKER, updated in this arc's code half) and the book deltas
-- (sheets/BOOK_DELTAS_FOR_RATIFICATION.md §A-§D, applied to the crucible
-- books in this same arc).
--
-- The values are UNCHANGED; `send_policy_bump` (0068, ENABLE ALWAYS)
-- moves each version 1→2 on the UPDATE — the exact version-2 rows the
-- seeds promised.

BEGIN;

UPDATE spine.send_policy SET
    ratified_by = 'founder RATIFIED 2026-08-28 (the window-hour sitting, '
        'in council): the pair 0115 borrowed from seed #12 — 30 min for '
        'urgent/critical/unclassified, 240 min routine — is HIS OWN for '
        'the approval clock. The numbers stood; the authority moved. '
        'Revisited with real volume at Gate B.',
    ratified_at = '2026-08-28'
WHERE policy_key = 'approval_escalation';

UPDATE spine.send_policy SET
    ratified_by = 'founder RATIFIED 2026-08-28 (the window-hour sitting, '
        'in council): the 240 min 0115 borrowed from seed #17 is HIS OWN '
        'for the waiting-card clock. The numbers stood; the authority '
        'moved. Revisited with real volume at Gate B.',
    ratified_at = '2026-08-28'
WHERE policy_key = 'waiting_card_escalation';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0118', '(computed by the apply harness at apply time)');

COMMIT;
