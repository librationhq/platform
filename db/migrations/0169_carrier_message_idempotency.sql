-- 0169_carrier_message_idempotency.sql — issue #486: inbound SMS carrier
-- message idempotency receipts behind the intake_meta sequestration wall.
--
-- WHAT THIS ADDS, expand-only:
--   (1) intake_meta.carrier_message_receipts: tenant-scoped, FORCE-RLS'd
--       short-clock replay table keyed on (tenant_id, channel,
--       carrier_message_id). Records the exact product HTTP outcome
--       (status_code, disposition, reply_text, emergency_redirect) and its
--       retention-window deadline (expires_at, with optional policy_ref when
--       set from spine.retention_policies). Carries zero member contact,
--       phone number, or report plaintext.
--   (2) intake_meta privileges: 0116's ALTER DEFAULT PRIVILEGES IN SCHEMA
--       intake_meta grants SELECT, INSERT, UPDATE, DELETE to spine_app with
--       no GRANT statement needed here.
--   (3) spine.guard_carrier_message_receipts() + two ENABLE ALWAYS triggers
--       (row guard and TRUNCATE guard, SECURITY INVOKER, pinned to
--       SET search_path = pg_catalog, pg_temp):
--         - TRUNCATE is refused unconditionally.
--         - Non-superuser DELETE is refused while a receipt is active
--           (OLD.expires_at > clock_timestamp()); expired receipts
--           (OLD.expires_at <= clock_timestamp()) may be swept by spine_app,
--           and superuser cleanup is permitted (matching db/field_purposes.toml
--           retention_basis = ephemeral_operational).
--         - INSERT / UPDATE enforce visible trimmed carrier_message_id,
--           bounded non-blank reply_text, finite in-range clocks, and
--           expires_at strictly after received_at up to the 10-year
--           retention_policies ceiling (315360000 seconds).
--         - UPDATE freezes (tenant_id, channel, carrier_message_id), refuses
--           non-superuser mutation while active (OLD.expires_at >
--           clock_timestamp()), and permits lawful replacement once expired
--           (OLD.expires_at <= clock_timestamp()).

BEGIN;

-- (1)
CREATE TABLE intake_meta.carrier_message_receipts (
    tenant_id          uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    channel            text NOT NULL,
    carrier_message_id text NOT NULL,
    status_code        integer NOT NULL,
    disposition        text NOT NULL,
    reply_text         text NOT NULL,
    emergency_redirect boolean NOT NULL DEFAULT false,
    received_at        timestamptz NOT NULL DEFAULT pg_catalog.clock_timestamp(),
    expires_at         timestamptz NOT NULL,
    policy_ref         text,
    PRIMARY KEY (tenant_id, channel, carrier_message_id),
    CONSTRAINT carrier_message_receipts_channel_known CHECK (
        channel IN ('member_sms')),
    CONSTRAINT carrier_message_receipts_id_bounds CHECK (
        char_length(carrier_message_id) >= 1
        AND char_length(carrier_message_id) <= 256
        AND carrier_message_id !~ '^[[:space:]]'
        AND carrier_message_id !~ '[[:space:]]$'),
    CONSTRAINT carrier_message_receipts_status_ok CHECK (
        status_code = 200),
    CONSTRAINT carrier_message_receipts_disposition_known CHECK (
        disposition IN ('admitted', 'queued', 'consent', 'help')),
    CONSTRAINT carrier_message_receipts_reply_bounds CHECK (
        char_length(reply_text) >= 1
        AND char_length(reply_text) <= 4096),
    CONSTRAINT carrier_message_receipts_policy_ref_is_name CHECK (
        policy_ref IS NULL OR policy_ref ~ '^[!-~]{1,128}$'),
    CONSTRAINT carrier_message_receipts_window_valid CHECK (
        received_at >= '2000-01-01Z'
        AND received_at < '2100-01-01Z'
        AND expires_at > received_at
        AND expires_at <= received_at + interval '315360000 seconds')
);

COMMENT ON TABLE intake_meta.carrier_message_receipts IS
    'Short-clock inbound carrier delivery idempotency receipts (issue #486). '
    'Keyed on (tenant_id, channel, carrier_message_id) behind the intake_meta '
    'sequestration wall so provider retries within the retention window replay '
    'the recorded product outcome without creating a second report, consent '
    'act, or follow-up. Holds zero phone numbers or report plaintext.';

CREATE INDEX carrier_message_receipts_expiry
    ON intake_meta.carrier_message_receipts (tenant_id, expires_at);

ALTER TABLE intake_meta.carrier_message_receipts ENABLE ROW LEVEL SECURITY;
ALTER TABLE intake_meta.carrier_message_receipts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON intake_meta.carrier_message_receipts
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (3)
CREATE FUNCTION spine.guard_carrier_message_receipts() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    is_super boolean;
    now_ts   timestamptz := pg_catalog.clock_timestamp();
BEGIN
    IF TG_OP = 'TRUNCATE' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': intake_meta.carrier_message_receipts rows are never truncated (issue #486)';
    END IF;

    is_super := COALESCE(
        (SELECT r.rolsuper
         FROM pg_catalog.pg_roles AS r
         WHERE r.rolname = CURRENT_USER),
        false
    );

    IF TG_OP = 'DELETE' THEN
        IF NOT is_super AND OLD.expires_at > now_ts THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': active intake_meta.carrier_message_receipts rows cannot be deleted before expiry (issue #486)';
        END IF;
        RETURN OLD;
    END IF;

    IF NEW.carrier_message_id IS NULL
       OR NOT spine.is_visible_text(NEW.carrier_message_id)
       OR NEW.carrier_message_id ~ '^[[:space:]]'
       OR NEW.carrier_message_id ~ '[[:space:]]$' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': carrier_message_id must be visible trimmed single-line text';
    END IF;
    IF NEW.reply_text IS NULL
       OR pg_catalog.char_length(NEW.reply_text) < 1
       OR pg_catalog.char_length(NEW.reply_text) > 4096
       OR pg_catalog.regexp_replace(NEW.reply_text, '[[:space:]]+', '', 'g') = '' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': reply_text must be bounded non-blank product reply text';
    END IF;
    IF NEW.received_at IS NULL OR NOT pg_catalog.isfinite(NEW.received_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': received_at must be finite';
    END IF;
    IF NEW.expires_at IS NULL OR NOT pg_catalog.isfinite(NEW.expires_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': expires_at must be finite';
    END IF;
    IF NEW.expires_at <= NEW.received_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': expires_at must be strictly after received_at';
    END IF;
    IF NEW.expires_at > NEW.received_at + pg_catalog.make_interval(secs => 315360000) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': expires_at exceeds maximum retention window bound';
    END IF;
    IF NEW.received_at > now_ts + pg_catalog.make_interval(mins => 5) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': received_at may not be far in the future';
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF NOT is_super AND NEW.expires_at <= now_ts THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': non-superuser roles may not insert pre-expired carrier_message_receipts rows';
        END IF;
        RETURN NEW;
    END IF;

    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.channel IS DISTINCT FROM OLD.channel
       OR NEW.carrier_message_id IS DISTINCT FROM OLD.carrier_message_id THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': carrier_message_receipts identity columns are immutable';
    END IF;
    IF OLD.expires_at > now_ts THEN
        IF NOT is_super THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': an active carrier_message_receipts row is immutable before expiry';
        END IF;
        RETURN NEW;
    END IF;
    IF NEW.received_at < OLD.expires_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': replacing an expired carrier_message_receipts row requires received_at >= prior expires_at';
    END IF;
    IF NOT is_super AND NEW.expires_at <= now_ts THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': replacing an expired carrier_message_receipts row requires expires_at > clock_timestamp()';
    END IF;
    RETURN NEW;
END $$;

REVOKE ALL ON FUNCTION spine.guard_carrier_message_receipts() FROM PUBLIC;

CREATE TRIGGER carrier_message_receipts_guard
    BEFORE INSERT OR UPDATE OR DELETE ON intake_meta.carrier_message_receipts
    FOR EACH ROW EXECUTE FUNCTION spine.guard_carrier_message_receipts();
ALTER TABLE intake_meta.carrier_message_receipts
    ENABLE ALWAYS TRIGGER carrier_message_receipts_guard;

CREATE TRIGGER carrier_message_receipts_no_truncate
    BEFORE TRUNCATE ON intake_meta.carrier_message_receipts
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_carrier_message_receipts();
ALTER TABLE intake_meta.carrier_message_receipts
    ENABLE ALWAYS TRIGGER carrier_message_receipts_no_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0169', '(computed by the apply harness at apply time)');

COMMIT;
