-- 0153_inbound_sms_carrier_idempotency.sql — issue #486 (D-09; F1-005,
-- F4-033): deduplicate inbound SMS deliveries by carrier message identity
-- within the retention window. The number is the next free one on this
-- change's base; if another migration lands first, re-key this file, its
-- ledger file (0153_inbound_sms_carrier_idempotency.ledger.toml), and the
-- schema_migrations row below together.
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.sms_inbound_deliveries: keyed by (tenant_id,
--       carrier_message_id), storing the recorded SmsInboundOut outcome
--       (reply, disposition, emergency_redirect) with recorded_at and
--       expires_at. Tenant-scoped with ENABLE and FORCE ROW LEVEL SECURITY
--       and tenant_isolation policy on spine.current_tenant(). Holds no
--       phone number, member ref, or raw inbound text.
--   (2) spine.sms_inbound_deliveries_expiry index on (tenant_id, expires_at)
--       for bounded expiry reads.
--   (3) its own guard function spine.an_sms_inbound_delivery_is_guarded()
--       with row (BEFORE INSERT OR UPDATE OR DELETE) and statement
--       (BEFORE TRUNCATE) triggers, each ENABLE ALWAYS:
--       - on INSERT (and on renewal of an expired row), expires_at must be
--         strictly after recorded_at;
--       - never re-keyed (tenant_id, carrier_message_id immutable);
--       - while active (OLD.expires_at > pg_catalog.now()), its recorded
--         outcome (reply, disposition, emergency_redirect) is immutable and
--         recorded_at / expires_at may only move earlier (allowing expiry
--         tests without wall-clock sleeps, the 0142/0151 pattern);
--       - once expired (OLD.expires_at <= pg_catalog.now()), renewal with a
--         fresh outcome and future expiry is permitted;
--       - never deleted while active and never truncated.
-- No GRANT: spine_app reaches the table through 0116's default privileges
-- (SELECT, INSERT, UPDATE on spine.*). No existing table, column, trigger,
-- literal or index is changed.

BEGIN;

-- (1)
CREATE TABLE spine.sms_inbound_deliveries (
    tenant_id          uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    carrier_message_id text NOT NULL,
    reply              text NOT NULL,
    disposition        text NOT NULL,
    emergency_redirect boolean NOT NULL DEFAULT false,
    recorded_at        timestamptz NOT NULL DEFAULT now(),
    expires_at         timestamptz NOT NULL,
    PRIMARY KEY (tenant_id, carrier_message_id),
    CONSTRAINT sms_inbound_deliveries_message_id_shape CHECK (
        pg_catalog.char_length(carrier_message_id) >= 1
        AND pg_catalog.char_length(carrier_message_id) <= 256
        AND carrier_message_id !~ '[[:space:][:cntrl:]]'),
    CONSTRAINT sms_inbound_deliveries_disposition_is_known CHECK (
        disposition IN ('admitted', 'queued', 'consent', 'help'))
);

COMMENT ON TABLE spine.sms_inbound_deliveries IS
    'Recorded inbound SMS webhook outcomes keyed by (tenant_id, '
    'carrier_message_id) for carrier retry idempotency within the retention '
    'window (issue #486). Carries only the returned outcome fields and '
    'window timestamps; never a phone number or raw message body.';

-- (2)
CREATE INDEX sms_inbound_deliveries_expiry
    ON spine.sms_inbound_deliveries (tenant_id, expires_at);

ALTER TABLE spine.sms_inbound_deliveries ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.sms_inbound_deliveries FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.sms_inbound_deliveries
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (3)
CREATE FUNCTION spine.an_sms_inbound_delivery_is_guarded()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'TRUNCATE' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an inbound SMS delivery record is not truncated '
                      '(issue #486)';
    END IF;
    IF TG_OP = 'DELETE' THEN
        IF OLD.expires_at > pg_catalog.now() THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an active inbound SMS delivery record is not '
                          'deleted before its retention window expires '
                          '(issue #486)';
        END IF;
        RETURN OLD;
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF NEW.expires_at <= NEW.recorded_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an inbound SMS delivery record must expire after '
                          'it is recorded (issue #486)';
        END IF;
        RETURN NEW;
    END IF;
    -- UPDATE
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.carrier_message_id IS DISTINCT FROM OLD.carrier_message_id THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an inbound SMS delivery record is not re-keyed '
                      '(issue #486)';
    END IF;
    IF OLD.expires_at > pg_catalog.now() THEN
        IF NEW.reply IS DISTINCT FROM OLD.reply
           OR NEW.disposition IS DISTINCT FROM OLD.disposition
           OR NEW.emergency_redirect IS DISTINCT FROM OLD.emergency_redirect THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an active inbound SMS delivery outcome is '
                          'immutable within its retention window (issue #486)';
        END IF;
        IF NEW.recorded_at > OLD.recorded_at
           OR NEW.expires_at > OLD.expires_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an active inbound SMS delivery retention clock '
                          'only moves earlier (issue #486)';
        END IF;
    ELSE
        IF NEW.expires_at <= NEW.recorded_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a renewed inbound SMS delivery record must expire '
                          'after it is recorded (issue #486)';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER an_sms_inbound_delivery_is_guarded
    BEFORE INSERT OR UPDATE OR DELETE ON spine.sms_inbound_deliveries
    FOR EACH ROW EXECUTE FUNCTION spine.an_sms_inbound_delivery_is_guarded();
ALTER TABLE spine.sms_inbound_deliveries
    ENABLE ALWAYS TRIGGER an_sms_inbound_delivery_is_guarded;

CREATE TRIGGER an_sms_inbound_delivery_is_guarded_by_truncate
    BEFORE TRUNCATE ON spine.sms_inbound_deliveries
    FOR EACH STATEMENT EXECUTE FUNCTION spine.an_sms_inbound_delivery_is_guarded();
ALTER TABLE spine.sms_inbound_deliveries
    ENABLE ALWAYS TRIGGER an_sms_inbound_delivery_is_guarded_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
