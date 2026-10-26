-- The member door's codes (unit MD-3): one row per code the code door
-- (`packages/spine/api/member_code.py`) issues, so `verify()` can judge a
-- submitted code once, before it expires, within its attempt cap.
--
-- WHY `intake_meta` AND NOT `spine`: a code is proofing evidence, verified
-- and discarded, so it must be deletable, and the runtime role never
-- DELETEs in `spine` (0116). 0116's default privileges give `intake_meta`
-- DELETE (0134's header states the same rule for the attempts table).
--
-- WHAT A ROW HOLDS: the campus, a 32-byte HMAC of (campus, contact row), a
-- 32-byte HMAC of (campus, contact row, code), the expiry, the time it was
-- spent, and the count of wrong tries. Never the code, a handle, an
-- address, a `contact_id` or a `member_ref`: nothing here can name a person
-- to someone holding only this table.
--
-- ONE LIVE CODE PER CONTACT: the partial unique index below decides it in
-- the database, concurrency included. A code that reached its attempt cap
-- keeps `spent_at` NULL, so it holds the index until `issue()` prunes it
-- after `expires_at`.
--
-- THE CLOCK, AND ITS CEILING: `issue()` prunes expired rows on the write
-- path only, so on a quiet door expired rows wait for the next request. A
-- standing-worker sweep is owed (0134's ceiling, now for two tables).
--
-- No GRANT: 0116's default privileges for `intake_meta` give the runtime
-- role S/I/U/D. No trigger, function, view or seed.

BEGIN;

CREATE TABLE intake_meta.member_door_codes (
    code_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    contact_mac bytea NOT NULL,
    code_mac    bytea NOT NULL,
    expires_at  timestamptz NOT NULL,
    spent_at    timestamptz,
    attempts    integer NOT NULL DEFAULT 0,
    CONSTRAINT member_door_codes_contact_mac_is_32_bytes
        CHECK (octet_length(contact_mac) = 32),
    CONSTRAINT member_door_codes_code_mac_is_32_bytes
        CHECK (octet_length(code_mac) = 32),
    CONSTRAINT member_door_codes_attempts_not_negative
        CHECK (attempts >= 0)
);

-- one live code per contact; `issue()`'s ON CONFLICT DO NOTHING reads it
CREATE UNIQUE INDEX member_door_codes_one_live_per_contact
    ON intake_meta.member_door_codes (tenant_id, contact_mac)
    WHERE spent_at IS NULL;

ALTER TABLE intake_meta.member_door_codes ENABLE ROW LEVEL SECURITY;
ALTER TABLE intake_meta.member_door_codes FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON intake_meta.member_door_codes
    USING (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0135', '(computed by the apply harness at apply time)');

COMMIT;
