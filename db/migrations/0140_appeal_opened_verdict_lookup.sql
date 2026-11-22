-- 0140 — AN APPEAL'S RECORDED HIT IS FOUND BY ITS ID (AP1, issue #481).
--
-- An anchored appeal whose words trip the wire collapses into an earlier
-- appeal of the same receipt only when that appeal's own appeal.opened act
-- recorded a true hit (`packages/spine/appeal.py`, `_recorded_appeal_hit`).
-- The reader looks for that act in retained staging, the sealed chain and
-- quarantine, by tenant and appeal ID, in one statement. Same-ID evidence on
-- another card must remain visible: a card filter could hide a
-- contradictory record and falsely allow a collapse. Tenant and appeal ID
-- are therefore the lookup keys, one partial expression index per source.
-- The indexes are nonunique: duplicate historical evidence remains readable
-- and makes the current hit open its own appeal.
--
-- This file adds three indexes, their comments and its own row in
-- spine.schema_migrations, and nothing else. No other row, and no column,
-- grant, trigger, payload, literal, or history, is changed.
-- CREATE INDEX runs inside this file's transaction (CONCURRENTLY cannot), so
-- writes to the three tables wait while each index builds. A small fictional
-- tenant does not measure the planner's latency or choice on a long chain.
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
