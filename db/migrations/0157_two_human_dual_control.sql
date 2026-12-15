-- 0157_two_human_dual_control.sql — Phase 3 [P0] Two-Human Dual Control for
-- Gravest Powers (3_Engineering.md section 7 & section 8; Ruling 184).
--
-- Physical slot: 0157 (next gapless version after 0156; logical slot 0166 per
-- #564 Option A; re-keyed at landing if another migration lands first).
--
-- WHY A DEDICATED TABLE INSTEAD OF 0007's `spine.witness_acks`:
--   `spine.witness_acks` (0007) holds life-safety freeze correction witness
--   acknowledgments (correction_ref, witness_ref, summary_hash, channel_ref,
--   acked_at). It lacks power_kind, target_ref, lifecycle state, first/second
--   operator identity columns, explicit refusal tracking, TTL/expiry bounds,
--   single-use consumption state, operator FKs, distinct-actor CHECKs, and a
--   row-keeper immutability trigger. This additive migration adds
--   `spine.dual_control_requests` cleanly without altering any landed table.
--
-- WHAT THIS ADDS (expand-only):
--   (1) spine.dual_control_requests: one row per dual-control authorization
--       request for the closed set of four gravest powers:
--         - over_cap_send
--         - structural_graph_edit
--         - bulk_person_export
--         - privileged_capability_grant
--       Carries deterministic 32-byte SHA-256 `action_commitment`, canonical
--       JSONB `action_payload`, optional `zone`, bounded TTL (1..86400s),
--       first/second/refusing/revoking operator handles + UUIDs (composite FKs
--       into spine.operators(tenant_id, handle) and spine.operators(tenant_id,
--       operator_id) plus trigger verification of (operator_id, handle)
--       binding), explicit visible reasons (`spine.is_visible_text`, 0107/0109),
--       and monotonic state machine (`pending` -> `countersigned` | `refused` |
--       `revoked`, `countersigned` -> `consumed` | `revoked`).
--   (2) ENABLE + FORCE ROW LEVEL SECURITY with `tenant_isolation` policy.
--   (3) Row-keeper + TRUNCATE `ENABLE ALWAYS` triggers with pinned
--       `SET search_path = pg_catalog, pg_temp`: refuses DELETE/TRUNCATE,
--       refuses INSERT outside `pending`, refuses rewriting initiation fields,
--       and admits only the exact monotonic state transitions before expiry.
--
-- No existing table, column, constraint, or privilege is modified; spine_app's
-- SELECT/INSERT/UPDATE reach rides 0116's DEFAULT PRIVILEGES (no DELETE).

BEGIN;

CREATE TABLE spine.dual_control_requests (
    request_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id           uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    power_kind          text NOT NULL,
    target_ref          text NOT NULL,
    action_commitment   bytea NOT NULL,
    action_payload      jsonb NOT NULL,
    zone                text,
    state               text NOT NULL DEFAULT 'pending',
    first_actor_ref     text NOT NULL,
    first_operator_id   uuid NOT NULL,
    reason              text NOT NULL,
    created_at          timestamptz NOT NULL,
    ttl_seconds         integer NOT NULL,
    expires_at          timestamptz NOT NULL,
    second_actor_ref    text,
    second_operator_id  uuid,
    second_reason       text,
    countersigned_at    timestamptz,
    refused_by_ref      text,
    refused_operator_id uuid,
    refusal_reason      text,
    refused_at          timestamptz,
    consumed_at         timestamptz,
    consumed_by_ref     text,
    revoked_by_ref      text,
    revoked_operator_id uuid,
    revoked_reason      text,
    revoked_at          timestamptz,
    CONSTRAINT dual_control_tenant_request_unique
        UNIQUE (tenant_id, request_id),
    CONSTRAINT dual_control_first_actor_seat
        FOREIGN KEY (tenant_id, first_actor_ref)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT dual_control_first_operator_seat
        FOREIGN KEY (tenant_id, first_operator_id)
        REFERENCES spine.operators (tenant_id, operator_id),
    CONSTRAINT dual_control_second_actor_seat
        FOREIGN KEY (tenant_id, second_actor_ref)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT dual_control_second_operator_seat
        FOREIGN KEY (tenant_id, second_operator_id)
        REFERENCES spine.operators (tenant_id, operator_id),
    CONSTRAINT dual_control_refused_by_seat
        FOREIGN KEY (tenant_id, refused_by_ref)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT dual_control_refused_operator_seat
        FOREIGN KEY (tenant_id, refused_operator_id)
        REFERENCES spine.operators (tenant_id, operator_id),
    CONSTRAINT dual_control_revoked_by_seat
        FOREIGN KEY (tenant_id, revoked_by_ref)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT dual_control_revoked_operator_seat
        FOREIGN KEY (tenant_id, revoked_operator_id)
        REFERENCES spine.operators (tenant_id, operator_id),
    CONSTRAINT dual_control_power_kind_known CHECK (
        power_kind IN (
            'over_cap_send',
            'structural_graph_edit',
            'bulk_person_export',
            'privileged_capability_grant'
        )),
    CONSTRAINT dual_control_state_known CHECK (
        state IN ('pending', 'countersigned', 'refused', 'revoked', 'consumed')),
    CONSTRAINT dual_control_commitment_is_sha256 CHECK (
        octet_length(action_commitment) = 32),
    CONSTRAINT dual_control_payload_is_object CHECK (
        jsonb_typeof(action_payload) = 'object'),
    CONSTRAINT dual_control_target_ref_present CHECK (
        spine.is_visible_text(target_ref)
        AND target_ref !~ '\s'
        AND length(target_ref) <= 256),
    CONSTRAINT dual_control_zone_is_a_name CHECK (
        zone IS NULL OR zone ~ '^[!-~]{1,64}$'),
    CONSTRAINT dual_control_campus_wide_has_no_zone CHECK (
        zone IS NULL OR power_kind = 'privileged_capability_grant'),
    CONSTRAINT dual_control_reason_present CHECK (
        spine.is_visible_text(reason) AND length(reason) <= 1024),
    CONSTRAINT dual_control_no_invisible_fillers CHECK (
        target_ref !~ '[\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\U000E0100-\U000E01EF]'
        AND reason !~ '[\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\U000E0100-\U000E01EF]'
        AND (second_reason IS NULL OR second_reason !~ '[\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\U000E0100-\U000E01EF]')
        AND (refusal_reason IS NULL OR refusal_reason !~ '[\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\U000E0100-\U000E01EF]')
        AND (revoked_reason IS NULL OR revoked_reason !~ '[\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\U000E0100-\U000E01EF]')
        AND (consumed_by_ref IS NULL OR consumed_by_ref !~ '[\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\U000E0100-\U000E01EF]')
    ),
    -- two comparisons, never BETWEEN (test_hardener_names_its_catalogs)
    CONSTRAINT dual_control_ttl_in_bounds CHECK (
        ttl_seconds >= 1 AND ttl_seconds <= 86400),
    CONSTRAINT dual_control_timestamps_finite CHECK (
        isfinite(created_at)
        AND isfinite(expires_at)
        AND (countersigned_at IS NULL OR isfinite(countersigned_at))
        AND (refused_at IS NULL OR isfinite(refused_at))
        AND (revoked_at IS NULL OR isfinite(revoked_at))
        AND (consumed_at IS NULL OR isfinite(consumed_at))
    ),
    CONSTRAINT dual_control_expiry_after_creation CHECK (
        expires_at = created_at + (ttl_seconds * interval '1 second')),
    CONSTRAINT dual_control_distinct_countersigner CHECK (
        second_actor_ref IS NULL
        OR (lower(second_actor_ref) <> lower(first_actor_ref)
            AND second_operator_id IS NOT NULL
            AND second_operator_id <> first_operator_id)),
    CONSTRAINT dual_control_distinct_refuser CHECK (
        refused_by_ref IS NULL
        OR (lower(refused_by_ref) <> lower(first_actor_ref)
            AND refused_operator_id IS NOT NULL
            AND refused_operator_id <> first_operator_id)),
    CONSTRAINT dual_control_pending_shape CHECK (
        state <> 'pending'
        OR (second_actor_ref IS NULL AND second_operator_id IS NULL
            AND second_reason IS NULL AND countersigned_at IS NULL
            AND refused_by_ref IS NULL AND refused_operator_id IS NULL
            AND refusal_reason IS NULL AND refused_at IS NULL
            AND revoked_by_ref IS NULL AND revoked_operator_id IS NULL
            AND revoked_reason IS NULL AND revoked_at IS NULL
            AND consumed_at IS NULL AND consumed_by_ref IS NULL)),
    CONSTRAINT dual_control_countersigned_shape CHECK (
        state <> 'countersigned'
        OR (second_actor_ref IS NOT NULL AND second_operator_id IS NOT NULL
            AND second_reason IS NOT NULL AND spine.is_visible_text(second_reason)
            AND length(second_reason) <= 1024
            AND countersigned_at IS NOT NULL
            AND refused_by_ref IS NULL AND refused_operator_id IS NULL
            AND refusal_reason IS NULL AND refused_at IS NULL
            AND revoked_by_ref IS NULL AND revoked_operator_id IS NULL
            AND revoked_reason IS NULL AND revoked_at IS NULL
            AND consumed_at IS NULL AND consumed_by_ref IS NULL)),
    CONSTRAINT dual_control_refused_shape CHECK (
        state <> 'refused'
        OR (refused_by_ref IS NOT NULL AND refused_operator_id IS NOT NULL
            AND refusal_reason IS NOT NULL AND spine.is_visible_text(refusal_reason)
            AND length(refusal_reason) <= 1024
            AND refused_at IS NOT NULL
            AND second_actor_ref IS NULL AND second_operator_id IS NULL
            AND second_reason IS NULL AND countersigned_at IS NULL
            AND revoked_by_ref IS NULL AND revoked_operator_id IS NULL
            AND revoked_reason IS NULL AND revoked_at IS NULL
            AND consumed_at IS NULL AND consumed_by_ref IS NULL)),
    CONSTRAINT dual_control_revoked_shape CHECK (
        state <> 'revoked'
        OR (revoked_by_ref IS NOT NULL AND revoked_operator_id IS NOT NULL
            AND revoked_reason IS NOT NULL AND spine.is_visible_text(revoked_reason)
            AND length(revoked_reason) <= 1024
            AND revoked_at IS NOT NULL
            AND refused_by_ref IS NULL AND refused_operator_id IS NULL
            AND refusal_reason IS NULL AND refused_at IS NULL
            AND consumed_at IS NULL AND consumed_by_ref IS NULL
            AND (
                (second_actor_ref IS NULL AND second_operator_id IS NULL
                 AND second_reason IS NULL AND countersigned_at IS NULL)
                OR
                (second_actor_ref IS NOT NULL AND second_operator_id IS NOT NULL
                 AND second_reason IS NOT NULL AND spine.is_visible_text(second_reason)
                 AND length(second_reason) <= 1024 AND countersigned_at IS NOT NULL)
            ))),
    CONSTRAINT dual_control_consumed_shape CHECK (
        state <> 'consumed'
        OR (second_actor_ref IS NOT NULL AND second_operator_id IS NOT NULL
            AND second_reason IS NOT NULL AND spine.is_visible_text(second_reason)
            AND length(second_reason) <= 1024
            AND countersigned_at IS NOT NULL
            AND consumed_at IS NOT NULL AND consumed_by_ref IS NOT NULL
            AND spine.is_visible_text(consumed_by_ref)
            AND length(consumed_by_ref) <= 256
            AND refused_by_ref IS NULL AND refused_operator_id IS NULL
            AND refusal_reason IS NULL AND refused_at IS NULL
            AND revoked_by_ref IS NULL AND revoked_operator_id IS NULL
            AND revoked_reason IS NULL AND revoked_at IS NULL))
);

COMMENT ON TABLE spine.dual_control_requests IS
    'Two-human dual-control authorization records for the four gravest powers '
    '(over_cap_send, structural_graph_edit, bulk_person_export, '
    'privileged_capability_grant). Staff handles, commitments, and reasons only; '
    'no member PII.';

CREATE INDEX dual_control_requests_tenant_power_target_idx
    ON spine.dual_control_requests (tenant_id, power_kind, target_ref, created_at DESC);

ALTER TABLE spine.dual_control_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.dual_control_requests FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.dual_control_requests
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

CREATE FUNCTION spine.a_dual_control_request_is_kept()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a dual-control request is kept: removing it would '
                      'erase who authorized or refused a gravest power';
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF pg_catalog.current_setting('session_replication_role', true) = 'replica' THEN
            RETURN NEW;
        END IF;
        IF pg_catalog.lower(NEW.target_ref) = 'policy:global_send_freeze'
           OR pg_catalog.lower(COALESCE(NEW.action_payload->>'policy_key', '')) = 'global_send_freeze' THEN
            IF current_user = 'spine_app'
               OR NOT COALESCE(
                   (SELECT r.rolsuper FROM pg_catalog.pg_roles r WHERE r.rolname = current_user),
                   false
               ) THEN
                RAISE EXCEPTION USING ERRCODE = 'insufficient_privilege',
                    MESSAGE = 'global_send_freeze dual-control requests require a platform superuser role';
            END IF;
        END IF;
        IF NEW.state <> 'pending' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a dual-control request must be initiated in pending state';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM spine.operators o
            WHERE o.tenant_id = NEW.tenant_id
              AND o.operator_id = NEW.first_operator_id
              AND o.handle = NEW.first_actor_ref
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'dual-control first_operator_id does not match first_actor_ref in spine.operators';
        END IF;
        RETURN NEW;
    END IF;
    -- UPDATE: platform-wide global_send_freeze requests require a platform superuser role
    IF pg_catalog.lower(OLD.target_ref) = 'policy:global_send_freeze'
       OR pg_catalog.lower(COALESCE(OLD.action_payload->>'policy_key', '')) = 'global_send_freeze' THEN
        IF current_user = 'spine_app'
           OR NOT COALESCE(
               (SELECT r.rolsuper FROM pg_catalog.pg_roles r WHERE r.rolname = current_user),
               false
           ) THEN
            RAISE EXCEPTION USING ERRCODE = 'insufficient_privilege',
                MESSAGE = 'global_send_freeze dual-control requests require a platform superuser role';
        END IF;
    END IF;
    -- UPDATE: initiation columns are immutable at rest
    IF NEW.request_id IS DISTINCT FROM OLD.request_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.power_kind IS DISTINCT FROM OLD.power_kind
       OR NEW.target_ref IS DISTINCT FROM OLD.target_ref
       OR NEW.action_commitment IS DISTINCT FROM OLD.action_commitment
       OR NEW.action_payload IS DISTINCT FROM OLD.action_payload
       OR NEW.zone IS DISTINCT FROM OLD.zone
       OR NEW.first_actor_ref IS DISTINCT FROM OLD.first_actor_ref
       OR NEW.first_operator_id IS DISTINCT FROM OLD.first_operator_id
       OR NEW.reason IS DISTINCT FROM OLD.reason
       OR NEW.created_at IS DISTINCT FROM OLD.created_at
       OR NEW.ttl_seconds IS DISTINCT FROM OLD.ttl_seconds
       OR NEW.expires_at IS DISTINCT FROM OLD.expires_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'dual-control initiation fields are immutable once recorded';
    END IF;
    -- Transition 1: pending -> countersigned (causal, strictly before expiry, operator-bound)
    IF OLD.state = 'pending' AND NEW.state = 'countersigned' THEN
        IF NOT EXISTS (
            SELECT 1 FROM spine.operators o
            WHERE o.tenant_id = NEW.tenant_id
              AND o.operator_id = NEW.second_operator_id
              AND o.handle = NEW.second_actor_ref
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'dual-control second_operator_id does not match second_actor_ref in spine.operators';
        END IF;
        IF NEW.countersigned_at < OLD.created_at
           OR NEW.countersigned_at >= OLD.expires_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'countersignature timestamp must lie within [created_at, expires_at)';
        END IF;
        RETURN NEW;
    END IF;
    -- Transition 2: pending -> refused (causal, strictly before expiry, operator-bound)
    IF OLD.state = 'pending' AND NEW.state = 'refused' THEN
        IF NOT EXISTS (
            SELECT 1 FROM spine.operators o
            WHERE o.tenant_id = NEW.tenant_id
              AND o.operator_id = NEW.refused_operator_id
              AND o.handle = NEW.refused_by_ref
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'dual-control refused_operator_id does not match refused_by_ref in spine.operators';
        END IF;
        IF NEW.refused_at < OLD.created_at
           OR NEW.refused_at >= OLD.expires_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'refusal timestamp must lie within [created_at, expires_at)';
        END IF;
        RETURN NEW;
    END IF;
    -- Transition 3: pending -> revoked (retraction: causal, strictly before expiry, operator-bound, no fabricated co-sign)
    IF OLD.state = 'pending' AND NEW.state = 'revoked' THEN
        IF NEW.second_actor_ref IS NOT NULL
           OR NEW.second_operator_id IS NOT NULL
           OR NEW.second_reason IS NOT NULL
           OR NEW.countersigned_at IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'revoking a pending dual-control request cannot fabricate countersignature fields';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM spine.operators o
            WHERE o.tenant_id = NEW.tenant_id
              AND o.operator_id = NEW.revoked_operator_id
              AND o.handle = NEW.revoked_by_ref
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'dual-control revoked_operator_id does not match revoked_by_ref in spine.operators';
        END IF;
        IF NEW.revoked_at < OLD.created_at
           OR NEW.revoked_at >= OLD.expires_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'revocation timestamp must lie within [created_at, expires_at)';
        END IF;
        RETURN NEW;
    END IF;
    -- Transition 4: countersigned -> revoked (countersigned authorization revocation: causal, co-sign immutable, operator-bound)
    IF OLD.state = 'countersigned' AND NEW.state = 'revoked' THEN
        IF NEW.second_actor_ref IS DISTINCT FROM OLD.second_actor_ref
           OR NEW.second_operator_id IS DISTINCT FROM OLD.second_operator_id
           OR NEW.second_reason IS DISTINCT FROM OLD.second_reason
           OR NEW.countersigned_at IS DISTINCT FROM OLD.countersigned_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'dual-control countersignature is immutable once recorded';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM spine.operators o
            WHERE o.tenant_id = NEW.tenant_id
              AND o.operator_id = NEW.revoked_operator_id
              AND o.handle = NEW.revoked_by_ref
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'dual-control revoked_operator_id does not match revoked_by_ref in spine.operators';
        END IF;
        IF NEW.revoked_at < OLD.countersigned_at
           OR NEW.revoked_at < OLD.created_at
           OR NEW.revoked_at >= OLD.expires_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'revocation timestamp must lie within [countersigned_at, expires_at)';
        END IF;
        RETURN NEW;
    END IF;
    -- Transition 5: countersigned -> consumed (causal, strictly before expiry, co-sign immutable)
    IF OLD.state = 'countersigned' AND NEW.state = 'consumed' THEN
        IF NEW.second_actor_ref IS DISTINCT FROM OLD.second_actor_ref
           OR NEW.second_operator_id IS DISTINCT FROM OLD.second_operator_id
           OR NEW.second_reason IS DISTINCT FROM OLD.second_reason
           OR NEW.countersigned_at IS DISTINCT FROM OLD.countersigned_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'dual-control countersignature is immutable once recorded';
        END IF;
        IF NEW.consumed_at < OLD.countersigned_at
           OR NEW.consumed_at < OLD.created_at
           OR NEW.consumed_at >= OLD.expires_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'consumption timestamp must lie within [countersigned_at, expires_at)';
        END IF;
        RETURN NEW;
    END IF;
    RAISE EXCEPTION USING ERRCODE = 'check_violation',
        MESSAGE = 'illegal dual-control state transition';
END $$;

CREATE TRIGGER a_dual_control_request_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.dual_control_requests
    FOR EACH ROW EXECUTE FUNCTION spine.a_dual_control_request_is_kept();
ALTER TABLE spine.dual_control_requests
    ENABLE ALWAYS TRIGGER a_dual_control_request_is_kept;

CREATE TRIGGER a_dual_control_request_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.dual_control_requests
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_dual_control_request_is_kept();
ALTER TABLE spine.dual_control_requests
    ENABLE ALWAYS TRIGGER a_dual_control_request_is_kept_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0157', '(computed by the apply harness at apply time)');

COMMIT;
