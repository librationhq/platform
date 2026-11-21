-- 0140 — AN APPEAL'S RECORDED HIT IS FOUND BY ITS ID.
--
-- NUMBER: the next free ordinal on main 2320cf0a, whose migrations end at
-- 0139. This unit (AP1, issue #481) carried the same three indexes as an
-- unlanded 0135 on main ee6dc5920 and then as an unlanded 0136 on main
-- 4f1b8157; main has since landed its own 0135 to 0139, so it is re-keyed
-- here. If main takes 0140 first, this file is re-keyed again on its
-- branch. This file changes only three indexes.
--
-- F-AP1's anchored true-hit collapse checks the prior appeal.opened act in
-- retained staging, the sealed chain, and quarantine under one statement
-- snapshot. Same-ID evidence on another card must remain visible: a card
-- filter could hide a contradictory record and falsely allow collapse.
-- Tenant and appeal ID are therefore the lookup keys. These indexes are
-- nonunique: duplicate historical evidence remains readable and makes the
-- current hit open its own appeal. No row, column, grant, trigger, payload,
-- literal, or history is changed. A small fictional tenant does not measure
-- the planner's latency on a long chain.
BEGIN;

CREATE INDEX appeal_opened_staging_by_id
    ON spine.event_staging (tenant_id, (payload->>'appeal_id'))
    WHERE literal = 'appeal.opened';

CREATE INDEX appeal_opened_events_by_id
    ON spine.events (tenant_id, (payload->>'appeal_id'))
    WHERE literal = 'appeal.opened';

CREATE INDEX appeal_opened_quarantine_by_id
    ON spine.staging_quarantine
    (tenant_id, ((staging_row->'payload')->>'appeal_id'))
    WHERE staging_row->>'literal' = 'appeal.opened';

COMMENT ON INDEX spine.appeal_opened_staging_by_id IS
    'F-AP1: retained appeal.opened staging by tenant and appeal ID.';
COMMENT ON INDEX spine.appeal_opened_events_by_id IS
    'F-AP1: sealed appeal.opened verdict by tenant and appeal ID.';
COMMENT ON INDEX spine.appeal_opened_quarantine_by_id IS
    'F-AP1: quarantined appeal.opened staging by tenant and appeal ID.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0140', '(computed by the apply harness at apply time)');

COMMIT;
