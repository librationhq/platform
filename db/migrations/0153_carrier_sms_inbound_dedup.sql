-- 0153_carrier_sms_inbound_dedup.sql — issue #486 (Sitting 3 S3-B2-6 safe
-- non-narrowing R9 D+E default): deduplicate inbound carrier SMS webhooks
-- strictly by carrier message identity (`message_sid`) across STOP, STOP ALL,
-- START, INFO, HELP, and reports, keeping distinct messages with identical
-- words separate.
--
-- Provisional migration number: 0152 is the latest migration on base commit;
-- if another migration lands first, re-key this filename, its
-- `schema_migrations` row below, and its `.ledger.toml` filename together.
--
-- WHAT THIS ADDS (expand-only, Data-Gov §3 minimized):
--   intake_meta.sms_inbound_dedup: per-tenant recorded webhook response for
--   each seen carrier `message_sid` (`(tenant_id, message_sid)`). Holds no
--   phone number, member reference, or report text — only the tenant, carrier
--   message identity, disposition, recorded reply payload, and expiry
--   timestamp (`expires_at`, provisional 72-hour retention under ruling 209
--   pending walled rulings 196, 3 of 2 Sep (c), and 186 (c) before real use).
--   Stored in `intake_meta` so `spine_app` receives its 0116 default
--   privileges (`SELECT, INSERT, UPDATE, DELETE`) including bounded expiry
--   sweeps without touching member contact data or `spine.*` DELETE walls.
--
-- It changes no existing table, column, trigger, literal, or index.

BEGIN;

CREATE TABLE intake_meta.sms_inbound_dedup (
    tenant_id          uuid        NOT NULL REFERENCES spine.tenants (tenant_id),
    message_sid        text        NOT NULL,
    disposition        text        NOT NULL DEFAULT 'admitted'
                       CHECK (disposition IN ('admitted', 'queued', 'consent', 'help')),
    reply              text        NOT NULL,
    emergency_redirect boolean     NOT NULL DEFAULT false,
    created_at         timestamptz NOT NULL DEFAULT now(),
    expires_at         timestamptz NOT NULL DEFAULT (now() + interval '72 hours'),
    PRIMARY KEY (tenant_id, message_sid),
    CHECK (char_length(message_sid) >= 1 AND char_length(message_sid) <= 256),
    CHECK (expires_at > created_at)
);

CREATE INDEX sms_inbound_dedup_expiry_idx
    ON intake_meta.sms_inbound_dedup (tenant_id, expires_at);

ALTER TABLE intake_meta.sms_inbound_dedup ENABLE ROW LEVEL SECURITY;
ALTER TABLE intake_meta.sms_inbound_dedup FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON intake_meta.sms_inbound_dedup
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
