-- 0006_approvals_and_projections.sql — the named-human approval machinery
-- (§5.6's three locks, schema leg) + the projection tables (G-5 slice 6).
--
-- Laws carried: the approval row IS lock 2 (approver identity + recorded
-- reason + timestamp + the canonical rendering artifact's hash, the artifact
-- itself k-thresholded refs — never inline names, D-022/B-11); the triad
-- completes — notices.approval_id gains its tenant-coherent FK leg
-- (G5S3-2's second half, the 0006 docket); X-3's tagged union as token
-- rows (case binds the exact set; addition_policy binds the envelope);
-- the per-card CREATE LEASE is a primary key (one writer per card, ever —
-- B-15); delivery projections carry 5.6a's HONESTY CEILING as a CHECK
-- (email/SMS can never claim confirmed_read — the table refuses the lie);
-- impact snapshots pin their release + digests (SEC-3/B-6);
-- declared dependencies carry the dependency, NEVER the diagnosis.

BEGIN;

CREATE TABLE spine.approvals (
    approval_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id      uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id        uuid NOT NULL,
    approver_ref   text NOT NULL,
    reason         text NOT NULL,
    approved_at    timestamptz NOT NULL DEFAULT now(),
    rendering_hash bytea NOT NULL,
    -- count + criteria trace + k-thresholded sample BY REFERENCE only:
    artifact       jsonb NOT NULL,
    snapshot_digest bytea,
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)
);

ALTER TABLE spine.approvals ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.approvals FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.approvals
    USING (tenant_id = spine.current_tenant());

ALTER TABLE spine.approvals ADD CONSTRAINT approvals_tenant_approval_unique
    UNIQUE (tenant_id, approval_id);

-- the triad's FK leg (tenant-coherent; NULL for drafts — the row-local
-- approval_before_flight CHECK from 0004 already refuses in-flight NULLs):
ALTER TABLE spine.notices ADD CONSTRAINT notices_tenant_approval_fkey
    FOREIGN KEY (tenant_id, approval_id)
    REFERENCES spine.approvals (tenant_id, approval_id);

ALTER TABLE spine.notices ADD CONSTRAINT notices_tenant_notice_unique
    UNIQUE (tenant_id, notice_id);

CREATE TABLE spine.approval_tokens (
    token_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    approval_id uuid NOT NULL,
    kind        text NOT NULL CHECK (kind IN ('case','addition_policy')),
    digest      bytea NOT NULL,
    policy      jsonb,
    revoked_at  timestamptz,
    created_at  timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, approval_id)
        REFERENCES spine.approvals (tenant_id, approval_id),
    -- the addition token carries its bands/template/expiry; the case token
    -- carries none (its digest IS the frozen set):
    CONSTRAINT policy_shape CHECK (
        (kind = 'addition_policy') = (policy IS NOT NULL))
);

ALTER TABLE spine.approval_tokens ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.approval_tokens FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.approval_tokens
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.workorder_projections (
    projection_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id         uuid NOT NULL,
    state           text NOT NULL DEFAULT 'draft' CHECK (state IN (
        'draft','pushed','linked','status_synced','closed',
        'push_failed','sync_degraded')),
    external_ref    text,
    idempotency_key text NOT NULL,
    created_at      timestamptz NOT NULL DEFAULT now(),
    updated_at      timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)
);

ALTER TABLE spine.workorder_projections ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.workorder_projections FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.workorder_projections
    USING (tenant_id = spine.current_tenant());

-- B-15: the per-card create LEASE — the primary key IS the mutual exclusion
-- (one in-flight vendor create per card, ever).
CREATE TABLE spine.workorder_create_leases (
    tenant_id  uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id    uuid NOT NULL,
    claimed_by text NOT NULL,
    claimed_at timestamptz NOT NULL DEFAULT now(),
    expires_at timestamptz NOT NULL,
    PRIMARY KEY (tenant_id, card_id),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)
);

ALTER TABLE spine.workorder_create_leases ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.workorder_create_leases FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.workorder_create_leases
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.delivery_projections (
    delivery_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    notice_id     uuid NOT NULL,
    recipient_ref text NOT NULL,
    channel       text NOT NULL CHECK (channel IN
                  ('in_app','sms','push','email','voice')),
    state         text NOT NULL DEFAULT 'dispatched' CHECK (state IN (
        'dispatched','gateway_accepted','confirmed_read',
        'outcome_ambiguous','endpoint_suppressed','failed')),
    receipt_ref   text,
    updated_at    timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, notice_id)
        REFERENCES spine.notices (tenant_id, notice_id),
    -- 5.6a's HONESTY CEILING (states never coerce upward): read does not
    -- exist on SMS; email opens are structurally corrupted — only the
    -- channels with real first-party evidence may ever claim it.
    CONSTRAINT delivery_honesty_ceiling CHECK (
        state <> 'confirmed_read' OR channel IN ('in_app','push','voice'))
);

ALTER TABLE spine.delivery_projections ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.delivery_projections FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.delivery_projections
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.impact_snapshots (
    snapshot_id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id          uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id            uuid NOT NULL,
    criteria_version   text NOT NULL,
    graph_release_ref  text NOT NULL REFERENCES spine.releases (release_id),
    memberships_digest bytea NOT NULL,
    threshold_versions jsonb NOT NULL,
    recipient_count    integer NOT NULL,
    inclusion_traces   jsonb NOT NULL DEFAULT '[]',
    created_at         timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)
);

ALTER TABLE spine.impact_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.impact_snapshots FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.impact_snapshots
    USING (tenant_id = spine.current_tenant());

-- Goal §4.6 descended (D-047): the dependency, NEVER the diagnosis — no
-- reason/condition/diagnosis column exists by design; member-visible and
-- revocable (E10.6) via revoked_at.
CREATE TABLE spine.declared_dependencies (
    dep_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id  uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    member_ref text NOT NULL,
    target_ref text NOT NULL,
    relation   text NOT NULL,
    placed_at  timestamptz NOT NULL DEFAULT now(),
    revoked_at timestamptz
);

ALTER TABLE spine.declared_dependencies ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.declared_dependencies FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.declared_dependencies
    USING (tenant_id = spine.current_tenant());

-- ── the triad's THIRD leg (slice-6 door G5S6-2): a live notice always
--    carries its expiry/next-update — E5.1's NOT-NULL law enforced at the
--    state where people are reached (drafts lawfully carry none yet) ──────
ALTER TABLE spine.notices ADD CONSTRAINT expiry_in_flight CHECK (
    state <> 'notice_active' OR expiry IS NOT NULL);

-- ── D-047's descended type domain (G5S6-3): a dependency target is an
--    asset|route|space|service — a person is not a representable target ───
ALTER TABLE spine.declared_dependencies ADD COLUMN target_kind text NOT NULL
    CHECK (target_kind IN ('asset','route','space','service'));

-- ── the immutable-at-rest class, sealed (G5S6-1): rows the architecture
--    makes row-immutable get the house INSERT-only ENABLE ALWAYS trigger —
--    an approval is never edited (invalidation opens a FRESH gate); a
--    sealed snapshot's digests never move; the closed literal vocabulary,
--    issued checkpoints, and supersession records are versioned-append
--    surfaces. DECIDED MUTABLE, with the mutating columns named: reports
--    (shield_level re-evaluates at route — §5.0/B-16) and report_media
--    (scan_state advances pending→cleared|quarantined); their record-grade
--    truth rides the proof events, not row history. ──────────────────────
CREATE TRIGGER approvals_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.approvals
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.approvals ENABLE ALWAYS TRIGGER approvals_insert_only;
CREATE TRIGGER impact_snapshots_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.impact_snapshots
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.impact_snapshots ENABLE ALWAYS TRIGGER impact_snapshots_insert_only;
CREATE TRIGGER event_literals_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.event_literals
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.event_literals ENABLE ALWAYS TRIGGER event_literals_insert_only;
CREATE TRIGGER checkpoints_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.checkpoints
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.checkpoints ENABLE ALWAYS TRIGGER checkpoints_insert_only;
CREATE TRIGGER anchor_supersessions_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.anchor_supersessions
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.anchor_supersessions ENABLE ALWAYS TRIGGER anchor_supersessions_insert_only;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0006', '(computed by the apply harness at apply time)');

COMMIT;
