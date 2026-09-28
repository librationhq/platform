-- 0007_retention_and_residue.sql — migration zero CLOSES (G-5 slice 7).
-- The 0006-line residue tables + the retention/DEK machinery (D-022) + the
-- door residues R1/R4 decided.
--
-- N-1 (slice-2 door, carried in-file as the docket demands): under
-- session_replication_role=replica a superuser INSERT bypasses FK
-- constraint-triggers — the closed vocabulary and tenant FKs are
-- INSERT-bypassable by that actor class. The cure is NOT schema-local:
-- it is the D-014 chain VERIFIER slice (row hashes over JCS bytes, chain
-- recomputation, Merkle proofs) — detection physics, which that actor
-- cannot forge without breaking the chain the witness recomputes.
--
-- R4 DECIDED: ai_runs · routing_records · card_merkle · pipeline_claims
-- join the immutable-at-rest class (proof-envelope shapes; a re-route is a
-- new record; epistemic upgrades ride assertion_ratifications + events,
-- never row edits). R1: the shared trigger message goes class-generic.

BEGIN;

-- ── R1: one honest message for the whole immutable-at-rest class ────────────
CREATE OR REPLACE FUNCTION spine.forbid_release_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'INSERT-only at rest (the immutable-at-rest class: corrections and changes are new rows — releases, events, seals — never edits)';
END
$$;

-- ── the §5.4 assignment sub-machine (inside resolve's ack→in_progress) ─────
CREATE TABLE spine.assignment_states (
    assignment_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id       uuid NOT NULL,
    state         text NOT NULL DEFAULT 'unassigned' CHECK (state IN
                  ('unassigned','assigned','assignee_acknowledged')),
    assignee_ref  text,
    ack_deadline  timestamptz,
    mirrored_from_cmms boolean NOT NULL DEFAULT false,
    updated_at    timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)
);

ALTER TABLE spine.assignment_states ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.assignment_states FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.assignment_states
    USING (tenant_id = spine.current_tenant());

-- ── the living audience's deltas (§5.5: additions ride, removals ratify) ───
CREATE TABLE spine.impact_deltas (
    delta_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id     uuid NOT NULL,
    kind        text NOT NULL CHECK (kind IN ('reassessed','expanded')),
    direction   text NOT NULL CHECK (direction IN ('addition','removal')),
    delta       jsonb NOT NULL,
    cause       text NOT NULL,
    ratified_by text,
    created_at  timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id),
    -- "ratified_by mandatory on every removal" (B-2/D-026) — and S7-3:
    -- an EXPANSION beyond the rules is equally a claim the operator
    -- ratifies (impact.expanded{by, reason}, §5.5/W6-6); only rule-computed
    -- additions ride the standing approval unratified.
    CONSTRAINT removal_is_ratified CHECK (
        (direction <> 'removal' AND kind <> 'expanded')
        OR ratified_by IS NOT NULL)
);

ALTER TABLE spine.impact_deltas ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.impact_deltas FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.impact_deltas
    USING (tenant_id = spine.current_tenant());

-- ── FX-6: the endpoint-invalidation law's objects ───────────────────────────
CREATE TABLE spine.endpoint_suppressions (
    suppression_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id      uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    member_ref     text NOT NULL,
    handle_ref     text NOT NULL,
    reason         text NOT NULL CHECK (reason IN
                   ('reassigned','closed','confirmed_departed','channel_opt_out')),
    suppressed_at  timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE spine.endpoint_suppressions ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.endpoint_suppressions FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.endpoint_suppressions
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.restore_reach_tasks (
    task_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    member_ref  text NOT NULL,
    opened_at   timestamptz NOT NULL DEFAULT now(),
    resolved_at timestamptz
);

ALTER TABLE spine.restore_reach_tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.restore_reach_tasks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.restore_reach_tasks
    USING (tenant_id = spine.current_tenant());

-- ── X-4: per-assertion ratification (claim.ratified's rows) ────────────────
CREATE TABLE spine.assertion_ratifications (
    ratification_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    approval_id     uuid NOT NULL,
    assertion_refs  jsonb NOT NULL,
    ratified_by     text NOT NULL,
    sealed_at       timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, approval_id)
        REFERENCES spine.approvals (tenant_id, approval_id)
);

ALTER TABLE spine.assertion_ratifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.assertion_ratifications FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.assertion_ratifications
    USING (tenant_id = spine.current_tenant());

-- ── B-17/W14-1 + B-12/W4-1: coherence holds + the witness's sealed ack ─────
CREATE TABLE spine.coherence_tasks (
    task_id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id                uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    recipient_ref            text NOT NULL,
    conflicting_notice_refs  jsonb NOT NULL,
    involves_harm_correction boolean NOT NULL DEFAULT false,
    opened_at                timestamptz NOT NULL DEFAULT now(),
    resolved_at              timestamptz
);

ALTER TABLE spine.coherence_tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.coherence_tasks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.coherence_tasks
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.witness_acks (
    ack_id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id      uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    correction_ref text NOT NULL,
    witness_ref    text NOT NULL,
    summary_hash   bytea NOT NULL,
    channel_ref    text NOT NULL,
    acked_at       timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE spine.witness_acks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.witness_acks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.witness_acks
    USING (tenant_id = spine.current_tenant());

-- ── D-022: the DEK envelope registry (per person × class × card) ───────────
CREATE TABLE spine.dek_registry (
    dek_id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id          uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    person_ref         text NOT NULL,
    data_class         text NOT NULL,
    card_id            uuid,
    wrapped_dek        bytea NOT NULL,
    salt_commitment    bytea NOT NULL,
    hold_scoped_rewrap boolean NOT NULL DEFAULT false,
    created_at         timestamptz NOT NULL DEFAULT now(),
    shredded_at        timestamptz,
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id),
    -- S7-1: NULLS NOT DISTINCT — card-less content (un-anchored appeals) is
    -- architecture-real, and two live envelopes for one person×class×NULL
    -- slice would make crypto-shred provability ambiguous (D-022.3).
    CONSTRAINT dek_envelope_unique
        UNIQUE NULLS NOT DISTINCT (tenant_id, person_ref, data_class, card_id)
);

ALTER TABLE spine.dek_registry ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.dek_registry FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.dek_registry
    USING (tenant_id = spine.current_tenant());

-- ── retention clocks + the pause/hold primitive (W7-1/W4-2/W8-1) ───────────
CREATE TABLE spine.retention_clocks (
    clock_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    subject_ref text NOT NULL,
    data_class  text NOT NULL,
    policy_ref  text NOT NULL,
    expires_at  timestamptz NOT NULL,
    state       text NOT NULL DEFAULT 'running'
                CHECK (state IN ('running','paused')),
    CONSTRAINT clocks_tenant_clock_unique UNIQUE (tenant_id, clock_id)
);

ALTER TABLE spine.retention_clocks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.retention_clocks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.retention_clocks
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.retention_pauses (
    pause_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id  uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    clock_id   uuid NOT NULL,
    cause      text NOT NULL CHECK (cause IN ('hold','discovery','restore','exit')),
    paused_at  timestamptz NOT NULL DEFAULT now(),
    resumed_at timestamptz,
    -- S7-2: coherence-in-the-key on a safety-bearing edge — a pause can
    -- never attach to another tenant's clock (the recurring class, cured
    -- with the house composite pattern).
    CONSTRAINT pauses_tenant_clock_fkey
        FOREIGN KEY (tenant_id, clock_id)
        REFERENCES spine.retention_clocks (tenant_id, clock_id)
);

ALTER TABLE spine.retention_pauses ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.retention_pauses FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.retention_pauses
    USING (tenant_id = spine.current_tenant());

CREATE TABLE spine.legal_holds (
    hold_id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id         uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    scope             jsonb NOT NULL,
    placed_by         text NOT NULL,
    two_person_review jsonb,
    placed_at         timestamptz NOT NULL DEFAULT now(),
    lifted_at         timestamptz
);

ALTER TABLE spine.legal_holds ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.legal_holds FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.legal_holds
    USING (tenant_id = spine.current_tenant());

-- ── R4: the sweep's four join the immutable-at-rest class ───────────────────
CREATE TRIGGER ai_runs_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.ai_runs
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.ai_runs ENABLE ALWAYS TRIGGER ai_runs_insert_only;
CREATE TRIGGER routing_records_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.routing_records
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.routing_records ENABLE ALWAYS TRIGGER routing_records_insert_only;
CREATE TRIGGER card_merkle_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.card_merkle
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.card_merkle ENABLE ALWAYS TRIGGER card_merkle_insert_only;
CREATE TRIGGER pipeline_claims_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.pipeline_claims
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.pipeline_claims ENABLE ALWAYS TRIGGER pipeline_claims_insert_only;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0007', '(computed by the apply harness at apply time)');

COMMIT;
