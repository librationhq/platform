-- 0153_subject_access_direct_road.sql — issue #504 (phase 3, logical slot
-- 0169, physical gapless slot 0153 off 47db9384): Libration-direct subject-
-- access fulfillment road when an institution refuses, stalls past its
-- statutory or policy deadline, or is unavailable (no active shield seat or
-- under Gate-7 refusal/suspension).
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.subject_access_direct_fulfillments: append-only audit trail for
--       Libration-direct subject-access handovers. Holds only commitments and
--       verification metadata (requester_commitment 32-byte HMAC,
--       bundle_sha256 32-byte SHA-256, trigger_kind, Libration-direct actor,
--       causal timestamps, redaction_count, counts-only redaction_summary) —
--       ZERO PII at rest. Composite FK (tenant_id, request_id) into
--       spine.record_requests obeys the tenant-coherence law.
--   (2) ENABLE + FORCE ROW LEVEL SECURITY with tenant_isolation USING + WITH
--       CHECK. No explicit GRANT (spine_app rides 0116 default privileges).
--   (3) Append-only guard spine.subject_access_direct_is_append_only() with
--       SET search_path = pg_catalog, pg_temp, attached as ENABLE ALWAYS row
--       and TRUNCATE triggers so an institution cannot edit, delete, hide, or
--       truncate a direct fulfillment record, even in replica mode.

BEGIN;

CREATE TABLE spine.subject_access_direct_fulfillments (
    fulfillment_id       uuid NOT NULL DEFAULT gen_random_uuid(),
    tenant_id            uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    request_id           uuid NOT NULL,
    requester_commitment bytea NOT NULL,
    trigger_kind         text NOT NULL,
    fulfilled_by         text NOT NULL,
    requested_at         timestamptz NOT NULL,
    fulfilled_at         timestamptz NOT NULL,
    deadline_minutes     integer,
    bundle_sha256        bytea NOT NULL,
    redaction_count      integer NOT NULL,
    redaction_summary    jsonb NOT NULL,
    recorded_at          timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, fulfillment_id),
    CONSTRAINT subject_access_direct_one_per_request UNIQUE (tenant_id, request_id),
    CONSTRAINT subject_access_direct_request_fkey FOREIGN KEY
        (tenant_id, request_id)
        REFERENCES spine.record_requests (tenant_id, request_id),
    CONSTRAINT subject_access_direct_commitment_is_32_bytes CHECK (
        octet_length(requester_commitment) = 32),
    CONSTRAINT subject_access_direct_bundle_sha256_is_32_bytes CHECK (
        octet_length(bundle_sha256) = 32),
    CONSTRAINT subject_access_direct_trigger_is_known CHECK (
        trigger_kind IN (
            'institutional_refusal',
            'institutional_deadline_elapsed',
            'institution_unavailable')),
    CONSTRAINT subject_access_direct_actor_is_libration CHECK (
        char_length(fulfilled_by) >= 18
        AND char_length(fulfilled_by) <= 81
        AND fulfilled_by ~ '^libration-direct:[A-Za-z0-9._-]+$'),
    CONSTRAINT subject_access_direct_deadline_matches_trigger CHECK (
        (trigger_kind = 'institutional_deadline_elapsed') = (deadline_minutes IS NOT NULL)
        AND (deadline_minutes IS NULL
             OR (deadline_minutes >= 1 AND deadline_minutes <= 525600))),
    CONSTRAINT subject_access_deadline_elapsed_bound CHECK (
        trigger_kind <> 'institutional_deadline_elapsed'
        OR fulfilled_at >= requested_at + (deadline_minutes * interval '1 minute')),
    CONSTRAINT subject_access_direct_causal_time CHECK (
        fulfilled_at >= requested_at),
    CONSTRAINT subject_access_direct_instants_in_range CHECK (
        requested_at >= '2000-01-01Z' AND requested_at < '2100-01-01Z'
        AND fulfilled_at >= '2000-01-01Z' AND fulfilled_at < '2100-01-01Z'),
    CONSTRAINT subject_access_direct_redaction_count_nonneg CHECK (
        redaction_count >= 0),
    CONSTRAINT subject_access_direct_summary_is_object CHECK (
        jsonb_typeof(redaction_summary) = 'object')
);

ALTER TABLE spine.subject_access_direct_fulfillments ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.subject_access_direct_fulfillments FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.subject_access_direct_fulfillments
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

CREATE INDEX subject_access_direct_by_trigger
    ON spine.subject_access_direct_fulfillments (tenant_id, trigger_kind, fulfilled_at);

CREATE FUNCTION spine.subject_access_direct_is_append_only()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    req_created timestamptz;
BEGIN
    IF TG_OP IN ('UPDATE', 'DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'direct subject-access fulfillments are append-only: '
                      'an institution may not edit, delete, or hide a direct '
                      'fulfillment record (issue #504)';
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF NEW.fulfilled_at < NEW.requested_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'direct subject-access fulfillment cannot predate '
                          'requested_at (issue #504)';
        END IF;
        req_created := (
            SELECT r.created_at
            FROM spine.record_requests r
            WHERE r.tenant_id = NEW.tenant_id
              AND r.request_id = NEW.request_id
        );
        IF req_created IS NOT NULL
           AND (NEW.requested_at < req_created OR NEW.fulfilled_at < req_created) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'direct subject-access fulfillment cannot predate '
                          'the underlying record request (issue #504)';
        END IF;
        RETURN NEW;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER subject_access_direct_is_append_only
    BEFORE INSERT OR UPDATE OR DELETE ON spine.subject_access_direct_fulfillments
    FOR EACH ROW EXECUTE FUNCTION spine.subject_access_direct_is_append_only();
ALTER TABLE spine.subject_access_direct_fulfillments
    ENABLE ALWAYS TRIGGER subject_access_direct_is_append_only;

CREATE TRIGGER subject_access_direct_is_append_only_truncate
    BEFORE TRUNCATE ON spine.subject_access_direct_fulfillments
    FOR EACH STATEMENT EXECUTE FUNCTION spine.subject_access_direct_is_append_only();
ALTER TABLE spine.subject_access_direct_fulfillments
    ENABLE ALWAYS TRIGGER subject_access_direct_is_append_only_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
