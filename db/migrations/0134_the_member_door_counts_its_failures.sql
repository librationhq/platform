-- The member door's attempts (unit MD-2): one row per attempt at the
-- door, so `packages/spine/api/member_door.py` can bound guessing on its
-- handle+source key. The throttle reads failed rows inside its window;
-- `record()` writes each attempt and deletes the campus's rows older than
-- its retention clock.
--
-- WHY `intake_meta` AND NOT `spine`: the runtime role never DELETEs in
-- `spine`, and 0116 gives `intake_meta` DELETE for short-clock stores
-- "where a window reset deletes by design" (the 0116 rule as
-- `packages/spine/tests/test_migrations.py:515-516` states it; 0116:56-61
-- grants it). A retention clock in
-- `spine` could only be a column nobody enforces, which 0011's header
-- records as a defect doors already refused.
--
-- WHAT A ROW HOLDS: the campus, a 32-byte HMAC of the normalized handle and
-- the source (never the handle, never an address, never the source), the
-- outcome, and the time. Nothing here can name a person to someone holding
-- only this table.
--
-- THE CLOCK, AND ITS CEILING: `record()` prunes on the write path, so
-- between attempts nothing deletes and on a quiet door rows outlive the
-- clock until the next attempt. A standing-worker sweep is owed (the
-- register's row for the retention clock says so).
--
-- No GRANT: 0116's default privileges for `intake_meta` give the runtime
-- role S/I/U/D (0116:77-78). No trigger, function, view or seed.

BEGIN;

CREATE TABLE intake_meta.member_door_attempts (
    attempt_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id    uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    throttle_key bytea NOT NULL,
    outcome      text NOT NULL,
    attempted_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT member_door_attempts_key_is_32_bytes
        CHECK (octet_length(throttle_key) = 32),
    CONSTRAINT member_door_attempts_outcome_known
        CHECK (outcome IN ('failed', 'passed', 'throttled'))
);

-- the throttle's count and the prune's delete both seek on this
CREATE INDEX member_door_attempts_by_key
    ON intake_meta.member_door_attempts (tenant_id, throttle_key, attempted_at);

ALTER TABLE intake_meta.member_door_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE intake_meta.member_door_attempts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON intake_meta.member_door_attempts
    USING (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0134', '(computed by the apply harness at apply time)');

COMMIT;
