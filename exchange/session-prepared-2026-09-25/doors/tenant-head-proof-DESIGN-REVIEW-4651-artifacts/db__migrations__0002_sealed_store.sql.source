-- 0002_sealed_store.sql — the proof spine: events, literals, staging, outbox,
-- chains, checkpoints. ARCHITECTURE §5.7 as schema (G-5 slice 2; D-014/D-022
-- physics; the ATOMICITY LAW's tables; FX-4's authorization epoch).
--
-- Laws this file carries:
--   · events are INSERT-only — privilege-revoked AND trigger-guarded (belt
--     and suspenders; corrections are new events, never edits);
--   · person-data by REF only with salted commitments (D-022) — no inline
--     person-content column exists anywhere in this store;
--   · the CLOSED LITERAL TABLE is data, versioned — a literal not present
--     does not exist (X-16); THE VERSIONED SCHEMA ACT of this migration
--     admits `card.proof_finalized` (X-11's terminal-proof seal), the G-4
--     refinement map's disclosed proposal (D-079), landed here exactly as
--     proposed — the act is this row, this file, this commit;
--   · outbox claims pin the AUTHORIZATION EPOCH at claim time (FX-4):
--     stale-epoch claimants fail closed before the wire;
--   · poison staging rows quarantine and page — the chain never stalls
--     silently and never drops silently (B-19a).

BEGIN;

-- ── the closed literal table (GLOBAL — schema vocabulary, no tenant rows) ───
CREATE TABLE spine.event_literals (
    literal       text PRIMARY KEY,
    namespace     text NOT NULL,
    added_version text NOT NULL,
    note          text
);

INSERT INTO spine.event_literals (literal, namespace, added_version, note) VALUES
  ('report.received','report','v0',NULL),
  ('report.media_stored','report','v0',NULL),
  ('report.dispositioned','report','v0',NULL),
  ('report.stale_escalated','report','v0',NULL),
  ('understand.step_completed','understand','v0',NULL),
  ('understand.abstained','understand','v0',NULL),
  ('understand.pipeline_completed','understand','v0',NULL),
  ('understand.pipeline_degraded','understand','v0',NULL),
  ('route.resolved','route','v0',NULL),
  ('route.exception','route','v0',NULL),
  ('workorder.drafted','workorder','v0',NULL),
  ('workorder.pushed','workorder','v0',NULL),
  ('workorder.linked','workorder','v0',NULL),
  ('workorder.status_changed','workorder','v0',NULL),
  ('workorder.closed','workorder','v0',NULL),
  ('workorder.sync_degraded','workorder','v0',NULL),
  ('workorder.conflict_detected','workorder','v0',NULL),
  ('assign.stale_escalated','assign','v0',NULL),
  ('impact.assessed','impact','v0',NULL),
  ('impact.reassessed','impact','v0',NULL),
  ('impact.expanded','impact','v0',NULL),
  ('impact.danger_flagged','impact','v0',NULL),
  ('notice.drafted','notice','v0',NULL),
  ('notice.approved','notice','v0',NULL),
  ('notice.withdrawn','notice','v0',NULL),
  ('notice.rejected','notice','v0',NULL),
  ('notice.dispatched','notice','v0',NULL),
  ('notice.updated','notice','v0',NULL),
  ('notice.corrected','notice','v0',NULL),
  ('notice.expired','notice','v0',NULL),
  ('notice.resolved','notice','v0',NULL),
  ('notice.clarify_sent','notice','v0',NULL),
  ('notice.stale_escalated','notice','v0',NULL),
  ('notice.addition_dispatched','notice','v0',NULL),
  ('delivery.state_changed','delivery','v0',NULL),
  ('delivery.suppressed_shadow','delivery','v0',NULL),
  ('delivery.reconciled_send','delivery','v0',NULL),
  ('delivery.post_gap_attested','delivery','v0',NULL),
  ('delivery.resent_on_ambiguity','delivery','v0',NULL),
  ('delivery.endpoint_suppressed','delivery','v0',NULL),
  ('redirect.deflection_sealed','redirect','v0',NULL),
  ('redirect.contact_attempted','redirect','v0',NULL),
  ('redirect.handoff_confirmed','redirect','v0',NULL),
  ('protect.obligation_discharged','protect','v0',NULL),
  ('correction.issued','correction','v0',NULL),
  ('correction.reach_expired','correction','v0',NULL),
  ('claim.ratified','claim','v0',NULL),
  ('appeal.opened','appeal','v0',NULL),
  ('appeal.routed','appeal','v0',NULL),
  ('appeal.answered','appeal','v0',NULL),
  ('card.merged','card','v0',NULL),
  ('card.reopened','card','v0',NULL),
  ('card.reterminalized','card','v0',NULL),
  ('verification.class_selected','verification','v0',NULL),
  ('verification.ride_back_sent','verification','v0',NULL),
  ('verification.sample_sent','verification','v0',NULL),
  ('verification.confirmed','verification','v0',NULL),
  ('verification.unobtainable','verification','v0',NULL),
  ('retention.shredded','retention','v0',NULL),
  ('retention.exit_accounting','retention','v0',NULL),
  ('retention.clock_paused','retention','v0',NULL),
  ('retention.clock_resumed','retention','v0',NULL),
  ('retention.hold_placed','retention','v0',NULL),
  ('retention.hold_lifted','retention','v0',NULL),
  ('degrade.entered','degrade','v0',NULL),
  ('degrade.exited','degrade','v0',NULL),
  ('restore.performed','restore','v0',NULL),
  ('anchor.superseded','anchor','v0',NULL),
  ('access.member_view','access','v0',NULL),
  ('access.export_generated','access','v0',NULL),
  ('access.export_superseded','access','v0',NULL),
  ('access.audience_viewed','access','v0',NULL),
  ('access.door_answered','access','v0',NULL),
  ('access.holder_registered','access','v0',NULL),
  ('card.proof_finalized','card','act-2026-07-31',
   'THE VERSIONED SCHEMA ACT (X-16 path): X-11''s universal terminal-proof seal; proposed at G-4 (D-079, the refinement map''s one disclosed proposal), admitted by this migration''s act under the founder''s standing completion command; the office''s next report sees this row.');

-- ── the sealed event log (INSERT-only, hash-chained per tenant) ─────────────
CREATE TABLE spine.events (
    event_id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    seq             bigint NOT NULL,
    card_id         uuid,
    literal         text NOT NULL REFERENCES spine.event_literals (literal),
    actor_type      text NOT NULL CHECK (actor_type IN ('human','ai_run','system_job')),
    actor_ref       text NOT NULL,
    payload         jsonb NOT NULL,
    canonical_bytes bytea NOT NULL,
    prev_hash       bytea,
    row_hash        bytea NOT NULL,
    recorded_at     timestamptz NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, seq),
    -- card_id nullable ONLY for the enumerated system-scoped namespaces
    -- (§5.9); every card-scoped literal must carry its card.
    CONSTRAINT card_scope CHECK (
        card_id IS NOT NULL
        OR split_part(literal, '.', 1) IN ('degrade','restore','anchor','access')
    )
);

ALTER TABLE spine.events ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.events FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.events
    USING (tenant_id = spine.current_tenant());

REVOKE UPDATE, DELETE, TRUNCATE ON spine.events FROM PUBLIC;

CREATE FUNCTION spine.forbid_event_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'spine.events is INSERT-only (corrections are new events, never edits — ARCHITECTURE §5.7)';
END
$$;

CREATE TRIGGER events_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.events
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_event_mutation();

-- Door F-2 (slice-2 review, proven live): a default-ENABLE trigger is
-- silently skipped under session_replication_role=replica — a no-DDL
-- superuser edit path. ALWAYS closes it; until the D-014 chain verifier
-- slices land, this trigger is the only suspenders against that class.
ALTER TABLE spine.events ENABLE ALWAYS TRIGGER events_insert_only;

-- ── the atomicity law's staging + the poison quarantine (B-19a) ─────────────
CREATE TABLE spine.event_staging (
    staging_id  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id     uuid,
    literal     text NOT NULL REFERENCES spine.event_literals (literal),
    payload     jsonb NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    folded      boolean NOT NULL DEFAULT false
);

ALTER TABLE spine.event_staging ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.event_staging FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.event_staging
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.staging_quarantine (
    quarantine_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    staging_row   jsonb NOT NULL,
    reason        text NOT NULL,
    paged_at      timestamptz,
    reconciled_at timestamptz,
    created_at    timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE spine.staging_quarantine ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.staging_quarantine FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.staging_quarantine
    USING (tenant_id = spine.current_tenant());

-- ── the transactional outbox with the authorization epoch (FX-4) ────────────
CREATE TABLE spine.outbox (
    outbox_id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id        uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    side_effect_type text NOT NULL,
    payload_ref      jsonb NOT NULL,
    -- the epoch pinned at claim time: approval row + version, freeze-state
    -- version, policy-cap version, graph release. A claimant whose epoch is
    -- no longer CURRENT fails closed back to re-validation before the wire.
    claimed_epoch    jsonb,
    state            text NOT NULL DEFAULT 'pending'
                     CHECK (state IN ('pending','claimed','executed','acknowledged','dead_letter')),
    claimant         text,
    claimed_at       timestamptz,
    lease_expires_at timestamptz,
    attempt_count    integer NOT NULL DEFAULT 0,
    dead_lettered_at timestamptz,
    created_at       timestamptz NOT NULL DEFAULT now(),
    -- a claim is a single-claimant lease: claimed rows carry claimant+expiry
    CONSTRAINT lease_shape CHECK (
        state <> 'claimed'
        OR (claimant IS NOT NULL AND lease_expires_at IS NOT NULL AND claimed_epoch IS NOT NULL)
    )
);

ALTER TABLE spine.outbox ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.outbox FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.outbox
    USING (tenant_id = spine.current_tenant());

-- ── per-tenant chain heads · per-card merkle index · checkpoints · anchors ──
CREATE TABLE spine.chain_state (
    tenant_id uuid PRIMARY KEY REFERENCES spine.tenants (tenant_id),
    head_seq  bigint NOT NULL DEFAULT 0,
    head_hash bytea
);

ALTER TABLE spine.chain_state ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.chain_state FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.chain_state
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.card_merkle (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id   uuid NOT NULL,
    event_id  uuid NOT NULL REFERENCES spine.events (event_id),
    leaf_hash bytea NOT NULL,
    PRIMARY KEY (tenant_id, card_id, event_id)
);

ALTER TABLE spine.card_merkle ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.card_merkle FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.card_merkle
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.checkpoints (
    checkpoint_id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id            uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    seq_from             bigint NOT NULL,
    seq_to               bigint NOT NULL,
    root_hash            bytea NOT NULL,
    issued_at            timestamptz NOT NULL DEFAULT now(),
    institution_push_ref text,
    tsa1_ref             text,
    tsa2_ref             text
);

ALTER TABLE spine.checkpoints ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.checkpoints FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.checkpoints
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.anchor_supersessions (
    supersession_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    orphaned_ref    text NOT NULL,
    superseded_by   uuid NOT NULL REFERENCES spine.checkpoints (checkpoint_id),
    declared_gap    tstzrange,
    created_at      timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE spine.anchor_supersessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.anchor_supersessions FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.anchor_supersessions
    USING (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0002', '(computed by the apply harness at apply time)');

COMMIT;
