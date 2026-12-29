-- 0176 — INDEX THE SEALED EVENTS BY CARD.
--
-- WHY. `spine.events` is insert-only (0002) and never trimmed, and no index
-- on it starts with the card. Some thirty reads ask for the events of ONE card
-- and visit every event the campus ever sealed, so their cost grows with the
-- age of the system. Among them:
--   * the claim of an emergency hand-off: 0127's `eh_predecessor` asks five
--     times in one statement, and the claim has two seconds for a statement;
--   * the appeal clock (`escalation.py`), every worker beat, once for each
--     appeal ever answered;
--   * the waiting, triaged and reopened cards (`worker.py`), every beat;
--   * the checkpoint and the close of a card (`store/anchor.py`,
--     `worker.py`, `notify/correction.py`);
--   * the over-cap check before a notice goes out (`notify/aggregate_cap.py`),
--     once for each delivery it weighs;
--   * the console's holds, late disposition and open escalations.
--
-- WHY PLAIN COLUMNS. The table enforces FORCE ROW LEVEL SECURITY. Under
-- `spine_app` PostgreSQL pushes a caller's predicate into an index condition
-- only when its operator is LEAKPROOF. `uuid_eq` and `texteq` are; the
-- `payload->>…` tests of these reads are not, and stay a filter on the few
-- events of the card.
--
-- WHY `literal`, AND NOT `seq`. Nearly every one of these reads names one or
-- a few literals, and a card with a large notice has hundreds of
-- `delivery.*` events. The few that want the card in order sort its own
-- events. Equal keys fold together, which keeps the index small; `seq` would
-- make every key different.
--
-- WHAT IT COSTS. One more index entry for every event sealed, written once:
-- the table takes no UPDATE. Only the fold writes here, so no report, text or
-- approval pays it. CREATE INDEX runs inside this file's transaction
-- (CONCURRENTLY cannot), so the fold waits while it builds, and it waits for
-- a fold that is running; nothing is deployed and every row is fictional.
--
-- This file adds one index, its comment, and its own row in
-- `spine.schema_migrations`, and nothing else.

BEGIN;

CREATE INDEX events_by_card ON spine.events (tenant_id, card_id, literal);

COMMENT ON INDEX spine.events_by_card IS
    'One card''s sealed events, by kind: what every read of the chain for a '
    'single card asks.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0176', '(computed by the apply harness at apply time)');

COMMIT;
