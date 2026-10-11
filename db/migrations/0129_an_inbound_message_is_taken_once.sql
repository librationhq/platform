-- 0129_an_inbound_message_is_taken_once.sql — THE TWILIO WIRE'S REPLAY
-- MEMORY (the wire unit, round 3; doors 5053 A3, 5055 A6 and A8).
--
-- **THE NUMBER IS PROVISIONAL, AND IT COLLIDES ON PURPOSE.** `test_migrations`
-- (L3) holds this branch's files gapless, so the file is the next after
-- `main`'s 0128. Sibling branches not yet on `main` claim 0129 too — the
-- activation STORE (ruling 239), FD1c's member web attempts, the chain head,
-- the flood queue, the living audience, the reconcile, the bitemporal
-- window, the render token, the receipt token, the shield officer, Gate A's
-- console grant, the mind's role ceiling — and the mind's branch also claims
-- 0130. The hand assigns the landed number at integration; the version
-- string below moves with the file name.
--
-- WHY A ROW. Twilio's request signature carries no timestamp, so a captured,
-- validly signed request can be sent again. The wire's guard
-- (`notify/sms.py`'s `TwilioInbound`) refuses a `MessageSid` it has seen;
-- held only in a process's memory, that refusal died with a restart, a
-- second uvicorn worker, or ten thousand newer messages — and a replayed
-- START would opt a member back in after their own STOP. The memory is this
-- table now, shared by every process on the campus's database.
--
-- HOW IT IS CLAIMED (`api/app.py`'s `_claim_inbound`). The guard INSERTs the
-- sid inside a transaction it holds open while the route runs, and COMMITs
-- only when the route took the message; on any other answer it ROLLS BACK,
-- so a message the route did not take (J1's 503: nothing saved) may come
-- again. A second copy in flight waits on the first's uncommitted row, then
-- finds it committed (refused 409) or rolled back (handled). So the table is
-- INSERT-only: nothing here is ever updated or deleted, and a "release" is a
-- rollback, never a DELETE.
--
-- WHAT IT HOLDS. The campus, Twilio's message id and the moment it was first
-- taken. No telephone number, no body: a MessageSid names a message, not a
-- person.
--
-- THE HOUSE RULES. Tenant-scoped with its own FK to the registry, RLS
-- ENABLED and FORCED under the one tenant_isolation policy, and 0007's
-- immutable-at-rest class by its shared function `forbid_release_mutation`
-- (no new function, no SECURITY DEFINER), ENABLE ALWAYS so replica mode does
-- not switch it off. No GRANT: `spine_app`'s reach rides 0116's DEFAULT
-- PRIVILEGES as every table since.

BEGIN;

CREATE TABLE spine.sms_inbound_seen (
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    message_sid   text NOT NULL
                  CHECK (message_sid ~ '^[A-Za-z0-9]{1,64}$'),
    first_seen_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, message_sid)
);

ALTER TABLE spine.sms_inbound_seen ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.sms_inbound_seen FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.sms_inbound_seen
    USING (tenant_id = spine.current_tenant());

CREATE TRIGGER sms_inbound_seen_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.sms_inbound_seen
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.sms_inbound_seen ENABLE ALWAYS TRIGGER sms_inbound_seen_insert_only;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
