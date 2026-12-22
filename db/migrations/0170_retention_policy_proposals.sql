-- 0170_retention_policy_proposals.sql — issue #3743 (Founder Ruling B3):
-- two-human dual-control proposal workflow for institutional retention
-- schedules (`spine.retention_policies`).
--
-- Physical slot: 0170 (0167..0169 landed on main).
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.retention_policy_proposals: immutable-append FORCE-RLS table
--       recording two-human retention schedule proposals (`pending` ->
--       `approved` | `refused` | `revoked`) with deterministic 32-byte SHA-256
--       `action_commitment`, bounded TTL (60..86400s), distinct operator
--       enforcement (`co_signed_operator_id <> proposed_operator_id` and
--       case-insensitive handle distinctness), visible single-line reasons
--       (`spine.is_visible_text`, 0107/0109), and composite tenant-scoped FKs
--       into `spine.operators` and `spine.retention_policies`.
--   (2) ENABLE ALWAYS row + TRUNCATE triggers (`spine.a_retention_policy_proposal_is_kept`)
--       with pinned `SET search_path = pg_catalog, pg_temp`: refuses DELETE
--       and TRUNCATE, admits INSERT only in `pending` under ordinary roles
--       (allowing historical logical restore under `session_replication_role = 'replica'`),
--       freezes all proposal initiation columns, and permits monotonic
--       `pending -> approved | refused | revoked` transitions before expiry
--       with operator `(operator_id, handle)` binding verified against
--       `spine.operators`.
--   (3) Nullable immutable columns `co_signed_by text` and `proposal_id uuid`
--       on `spine.retention_policies` with composite FKs, whole-pair CHECK,
--       distinct-signer CHECK, partial unique index (`proposal_id` establishes
--       at most one policy), and an additive ENABLE ALWAYS UPDATE guard
--       (`spine.a_retention_policy_dual_control_is_kept`) freezing both
--       columns once recorded while leaving `0156`'s trigger and direct
--       `establish_retention_policy()` callers backwards-compatible.
--
-- No existing table, column, constraint, trigger, or privilege is dropped,
-- replaced, or widened; `spine_app`'s SELECT/INSERT/UPDATE reach rides 0116's
-- DEFAULT PRIVILEGES (no DELETE).

BEGIN;

-- (1)
CREATE TABLE spine.retention_policy_proposals (
    proposal_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id            uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    data_class           text NOT NULL,
    policy_ref           text NOT NULL,
    retention_seconds    bigint NOT NULL,
    action_commitment    bytea NOT NULL,
    state                text NOT NULL DEFAULT 'pending',
    proposed_by          text NOT NULL,
    proposed_operator_id uuid NOT NULL,
    proposal_reason      text NOT NULL,
    proposed_at          timestamptz NOT NULL DEFAULT now(),
    ttl_seconds          integer NOT NULL,
    expires_at           timestamptz NOT NULL,
    co_signed_by         text,
    co_signed_operator_id uuid,
    co_sign_reason       text,
    co_signed_at         timestamptz,
    decided_by           text,
    decided_operator_id  uuid,
    decision_reason      text,
    decided_at           timestamptz,
    resulting_policy_id  uuid,
    CONSTRAINT retention_policy_proposals_tenant_proposal_unique
        UNIQUE (tenant_id, proposal_id),
    CONSTRAINT retention_policy_proposals_proposed_by_seat
        FOREIGN KEY (tenant_id, proposed_by)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT retention_policy_proposals_proposed_operator_seat
        FOREIGN KEY (tenant_id, proposed_operator_id)
        REFERENCES spine.operators (tenant_id, operator_id),
    CONSTRAINT retention_policy_proposals_co_signed_by_seat
        FOREIGN KEY (tenant_id, co_signed_by)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT retention_policy_proposals_co_signed_operator_seat
        FOREIGN KEY (tenant_id, co_signed_operator_id)
        REFERENCES spine.operators (tenant_id, operator_id),
    CONSTRAINT retention_policy_proposals_decided_by_seat
        FOREIGN KEY (tenant_id, decided_by)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT retention_policy_proposals_decided_operator_seat
        FOREIGN KEY (tenant_id, decided_operator_id)
        REFERENCES spine.operators (tenant_id, operator_id),
    CONSTRAINT retention_policy_proposals_resulting_policy
        FOREIGN KEY (tenant_id, resulting_policy_id)
        REFERENCES spine.retention_policies (tenant_id, policy_id),
    CONSTRAINT retention_policy_proposals_data_class_known CHECK (
        data_class = 'report_content'),
    CONSTRAINT retention_policy_proposals_ref_is_name CHECK (
        policy_ref ~ '^[!-~]{1,128}$'),
    -- two comparisons, never BETWEEN (test_hardener_names_its_catalogs)
    CONSTRAINT retention_policy_proposals_seconds_in_bounds CHECK (
        retention_seconds >= 60 AND retention_seconds <= 315360000),
    CONSTRAINT retention_policy_proposals_commitment_is_sha256 CHECK (
        octet_length(action_commitment) = 32),
    CONSTRAINT retention_policy_proposals_state_known CHECK (
        state IN ('pending', 'approved', 'refused', 'revoked')),
    CONSTRAINT retention_policy_proposals_ttl_in_bounds CHECK (
        ttl_seconds >= 60 AND ttl_seconds <= 86400),
    CONSTRAINT retention_policy_proposals_reason_present CHECK (
        spine.is_visible_text(proposal_reason) AND length(proposal_reason) <= 2000),
    CONSTRAINT retention_policy_proposals_no_invisible_fillers CHECK (
        proposal_reason !~ '[\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\U000E0100-\U000E01EF]'
        AND (co_sign_reason IS NULL OR co_sign_reason !~ '[\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\U000E0100-\U000E01EF]')
        AND (decision_reason IS NULL OR decision_reason !~ '[\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\U000E0100-\U000E01EF]')
    ),
    CONSTRAINT retention_policy_proposals_timestamps_finite CHECK (
        isfinite(proposed_at)
        AND proposed_at >= '2000-01-01Z'
        AND proposed_at < '2100-01-01Z'
        AND isfinite(expires_at)
        AND (co_signed_at IS NULL OR isfinite(co_signed_at))
        AND (decided_at IS NULL OR isfinite(decided_at))
    ),
    CONSTRAINT retention_policy_proposals_expiry_after_proposal CHECK (
        expires_at = proposed_at + (ttl_seconds * interval '1 second')),
    CONSTRAINT retention_policy_proposals_distinct_co_signer_id CHECK (
        co_signed_operator_id IS NULL OR co_signed_operator_id <> proposed_operator_id),
    CONSTRAINT retention_policy_proposals_distinct_co_signer_handle CHECK (
        co_signed_by IS NULL OR lower(co_signed_by) <> lower(proposed_by)),
    CONSTRAINT retention_policy_proposals_distinct_refuser CHECK (
        state <> 'refused'
        OR (decided_operator_id IS NOT NULL
            AND decided_operator_id <> proposed_operator_id
            AND decided_by IS NOT NULL
            AND lower(decided_by) <> lower(proposed_by))),
    CONSTRAINT retention_policy_proposals_pending_shape CHECK (
        state <> 'pending'
        OR (co_signed_by IS NULL AND co_signed_operator_id IS NULL
            AND co_sign_reason IS NULL AND co_signed_at IS NULL
            AND decided_by IS NULL AND decided_operator_id IS NULL
            AND decision_reason IS NULL AND decided_at IS NULL
            AND resulting_policy_id IS NULL)),
    CONSTRAINT retention_policy_proposals_approved_shape CHECK (
        state <> 'approved'
        OR (co_signed_by IS NOT NULL AND co_signed_operator_id IS NOT NULL
            AND co_sign_reason IS NOT NULL
            AND spine.is_visible_text(co_sign_reason)
            AND length(co_sign_reason) <= 2000
            AND co_signed_at IS NOT NULL
            AND decided_by IS NOT NULL AND decided_by = co_signed_by
            AND decided_operator_id IS NOT NULL AND decided_operator_id = co_signed_operator_id
            AND decision_reason IS NOT NULL AND decision_reason = co_sign_reason
            AND decided_at IS NOT NULL AND decided_at = co_signed_at
            AND resulting_policy_id IS NOT NULL)),
    CONSTRAINT retention_policy_proposals_refused_shape CHECK (
        state <> 'refused'
        OR (co_signed_by IS NULL AND co_signed_operator_id IS NULL
            AND co_sign_reason IS NULL AND co_signed_at IS NULL
            AND resulting_policy_id IS NULL
            AND decided_by IS NOT NULL AND decided_operator_id IS NOT NULL
            AND decision_reason IS NOT NULL
            AND spine.is_visible_text(decision_reason)
            AND length(decision_reason) <= 2000
            AND decided_at IS NOT NULL)),
    CONSTRAINT retention_policy_proposals_revoked_shape CHECK (
        state <> 'revoked'
        OR (co_signed_by IS NULL AND co_signed_operator_id IS NULL
            AND co_sign_reason IS NULL AND co_signed_at IS NULL
            AND resulting_policy_id IS NULL
            AND decided_by IS NOT NULL AND decided_operator_id IS NOT NULL
            AND decision_reason IS NOT NULL
            AND spine.is_visible_text(decision_reason)
            AND length(decision_reason) <= 2000
            AND decided_at IS NOT NULL))
);

COMMENT ON TABLE spine.retention_policy_proposals IS
    'Two-human dual-control proposals for institutional content retention '
    'schedules (issue #3743, Founder Ruling B3). Staff seat handles, policy '
    'parameters, commitments, and reasons only; no member PII.';

CREATE INDEX retention_policy_proposals_tenant_state_idx
    ON spine.retention_policy_proposals (tenant_id, data_class, state, proposed_at DESC);

ALTER TABLE spine.retention_policy_proposals ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.retention_policy_proposals FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.retention_policy_proposals
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (2)
CREATE FUNCTION spine.a_retention_policy_proposal_is_kept()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = 'a retention policy proposal is kept: removing it would '
                      'erase who proposed, co-signed, refused, or revoked an '
                      'institutional retention schedule (issue #3743)';
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF current_setting('session_replication_role', true) = 'replica' THEN
            RETURN NEW;
        END IF;
        IF NEW.state <> 'pending' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = 'a retention policy proposal must enter in pending state';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM spine.operators o
            WHERE o.tenant_id = NEW.tenant_id
              AND o.operator_id = NEW.proposed_operator_id
              AND o.handle = NEW.proposed_by
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = 'proposed_operator_id does not match proposed_by in spine.operators';
        END IF;
        RETURN NEW;
    END IF;
    -- UPDATE: proposal initiation columns are immutable at rest
    IF NEW.proposal_id IS DISTINCT FROM OLD.proposal_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.data_class IS DISTINCT FROM OLD.data_class
       OR NEW.policy_ref IS DISTINCT FROM OLD.policy_ref
       OR NEW.retention_seconds IS DISTINCT FROM OLD.retention_seconds
       OR NEW.action_commitment IS DISTINCT FROM OLD.action_commitment
       OR NEW.proposed_by IS DISTINCT FROM OLD.proposed_by
       OR NEW.proposed_operator_id IS DISTINCT FROM OLD.proposed_operator_id
       OR NEW.proposal_reason IS DISTINCT FROM OLD.proposal_reason
       OR NEW.proposed_at IS DISTINCT FROM OLD.proposed_at
       OR NEW.ttl_seconds IS DISTINCT FROM OLD.ttl_seconds
       OR NEW.expires_at IS DISTINCT FROM OLD.expires_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = 'retention policy proposal initiation fields are immutable once recorded';
    END IF;
    IF OLD.state <> 'pending'
       OR NEW.state NOT IN ('approved', 'refused', 'revoked') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = 'a retention policy proposal may transition once from pending to approved, refused, or revoked';
    END IF;
    IF NEW.state = 'approved' THEN
        IF NEW.co_signed_by IS NULL
           OR NEW.co_signed_operator_id IS NULL
           OR NEW.co_sign_reason IS NULL
           OR NEW.co_signed_at IS NULL
           OR NEW.decided_by IS DISTINCT FROM NEW.co_signed_by
           OR NEW.decided_operator_id IS DISTINCT FROM NEW.co_signed_operator_id
           OR NEW.decision_reason IS DISTINCT FROM NEW.co_sign_reason
           OR NEW.decided_at IS DISTINCT FROM NEW.co_signed_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = 'approved retention policy proposal must record non-null decision fields matching co-sign fields';
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM spine.operators o
            WHERE o.tenant_id = NEW.tenant_id
              AND o.operator_id = NEW.co_signed_operator_id
              AND o.handle = NEW.co_signed_by
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = 'co_signed_operator_id does not match co_signed_by in spine.operators';
        END IF;
        IF NEW.co_signed_at < OLD.proposed_at
           OR NEW.co_signed_at >= OLD.expires_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = 'co-signature timestamp must lie within [proposed_at, expires_at)';
        END IF;
        IF NEW.resulting_policy_id IS NULL OR NOT EXISTS (
            SELECT 1 FROM spine.retention_policies rp
            WHERE rp.tenant_id = OLD.tenant_id
              AND rp.policy_id = NEW.resulting_policy_id
              AND rp.proposal_id = OLD.proposal_id
              AND rp.data_class = OLD.data_class
              AND rp.policy_ref = OLD.policy_ref
              AND rp.retention_seconds = OLD.retention_seconds
              AND rp.established_by = OLD.proposed_by
              AND rp.co_signed_by = NEW.co_signed_by
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = 'approved retention policy proposal must link to a matching dual-control retention_policies row';
        END IF;
        RETURN NEW;
    END IF;
    -- refused or revoked
    IF EXISTS (
        SELECT 1 FROM spine.retention_policies rp
        WHERE rp.tenant_id = OLD.tenant_id
          AND rp.proposal_id = OLD.proposal_id
    ) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = 'cannot refuse or revoke a retention policy proposal that already established a policy';
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM spine.operators o
        WHERE o.tenant_id = NEW.tenant_id
          AND o.operator_id = NEW.decided_operator_id
          AND o.handle = NEW.decided_by
    ) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = 'decided_operator_id does not match decided_by in spine.operators';
    END IF;
    IF NEW.decided_at < OLD.proposed_at
       OR NEW.decided_at >= OLD.expires_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = 'decision timestamp must lie within [proposed_at, expires_at)';
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.a_retention_policy_proposal_is_kept() FROM PUBLIC;

CREATE TRIGGER a_retention_policy_proposal_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.retention_policy_proposals
    FOR EACH ROW EXECUTE FUNCTION spine.a_retention_policy_proposal_is_kept();
ALTER TABLE spine.retention_policy_proposals
    ENABLE ALWAYS TRIGGER a_retention_policy_proposal_is_kept;

CREATE TRIGGER a_retention_policy_proposal_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.retention_policy_proposals
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_retention_policy_proposal_is_kept();
ALTER TABLE spine.retention_policy_proposals
    ENABLE ALWAYS TRIGGER a_retention_policy_proposal_is_kept_by_truncate;

-- (3) Expand-only dual-control linkage on spine.retention_policies
ALTER TABLE spine.retention_policies ADD COLUMN co_signed_by text;
ALTER TABLE spine.retention_policies ADD COLUMN proposal_id uuid;

ALTER TABLE spine.retention_policies
    ADD CONSTRAINT retention_policies_co_signed_by_seat
        FOREIGN KEY (tenant_id, co_signed_by)
        REFERENCES spine.operators (tenant_id, handle),
    ADD CONSTRAINT retention_policies_proposal_ref
        FOREIGN KEY (tenant_id, proposal_id)
        REFERENCES spine.retention_policy_proposals (tenant_id, proposal_id),
    ADD CONSTRAINT retention_policies_dual_control_is_whole CHECK (
        (co_signed_by IS NULL) = (proposal_id IS NULL)),
    ADD CONSTRAINT retention_policies_co_signer_distinct CHECK (
        co_signed_by IS NULL OR lower(co_signed_by) <> lower(established_by));

CREATE UNIQUE INDEX retention_policies_proposal_unique
    ON spine.retention_policies (tenant_id, proposal_id)
    WHERE proposal_id IS NOT NULL;

CREATE FUNCTION spine.a_retention_policy_dual_control_is_kept()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF current_setting('session_replication_role', true) = 'replica' THEN
            RETURN NEW;
        END IF;
        IF NEW.proposal_id IS NOT NULL OR NEW.co_signed_by IS NOT NULL THEN
            IF NEW.proposal_id IS NULL OR NEW.co_signed_by IS NULL THEN
                RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                    MESSAGE = 'retention policy dual-control columns (co_signed_by, proposal_id) must be provided together';
            END IF;
            IF NOT EXISTS (
                SELECT 1 FROM spine.retention_policy_proposals p
                WHERE p.tenant_id = NEW.tenant_id
                  AND p.proposal_id = NEW.proposal_id
                  AND p.state = 'pending'
                  AND NEW.established_at >= p.proposed_at
                  AND NEW.established_at < p.expires_at
                  AND p.data_class = NEW.data_class
                  AND p.policy_ref = NEW.policy_ref
                  AND p.retention_seconds = NEW.retention_seconds
                  AND p.proposed_by = NEW.established_by
            ) THEN
                RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                    MESSAGE = 'retention policy proposal_id must reference an unexpired pending proposal with matching parameters';
            END IF;
        END IF;
        RETURN NEW;
    END IF;
    IF NEW.co_signed_by IS DISTINCT FROM OLD.co_signed_by
       OR NEW.proposal_id IS DISTINCT FROM OLD.proposal_id THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = 'retention policy dual-control columns (co_signed_by, proposal_id) are immutable once established';
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.a_retention_policy_dual_control_is_kept() FROM PUBLIC;

CREATE TRIGGER a_retention_policy_dual_control_is_kept
    BEFORE INSERT OR UPDATE ON spine.retention_policies
    FOR EACH ROW EXECUTE FUNCTION spine.a_retention_policy_dual_control_is_kept();
ALTER TABLE spine.retention_policies
    ENABLE ALWAYS TRIGGER a_retention_policy_dual_control_is_kept;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0170', '(computed by the apply harness at apply time)');

COMMIT;
