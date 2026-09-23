-- 0004_intake_and_cures.sql — the intake surface (§5.0–§5.2) + the slice-3
-- door's cures (G-5 slice 4).
--
-- CURES FIRST (G5S3-1, proven live by the slice-3 checker): single-column
-- FKs let a T1 session attach obligation rows to T2's card — RI checks
-- bypass RLS by design, so tenant-coherence must live IN the key. cards
-- gains UNIQUE (tenant_id, card_id); audiences/escalation_tasks/notices
-- re-key composite. G5S3-2: the row-local half of §5.6's triad lands NOW
-- (in-flight notice ⇒ approval_id NOT NULL); only the FK leg waits for
-- 0006's approvals table. G5S3-3 (recorded decision): card-less appeal
-- events KEEP the stricter payload-scope requirement — an ARCHITECTURE
-- conforming note rides the next canon touch; the ledger row carries it.
--
-- THE SEQUESTRATION LAW (§5.0 step 3, Data-Gov §3 — structural, not
-- procedural): intake metadata (device, IP) lives in its OWN SCHEMA
-- (intake_meta), used for verification/de-dup only, on a short clock,
-- and NEVER joined to any view outside that purpose — the schema boundary
-- is the wall; no spine.* view may reference intake_meta.*.

BEGIN;

-- ── G5S3-1: tenant-coherent keys ────────────────────────────────────────────
ALTER TABLE spine.cards ADD CONSTRAINT cards_tenant_card_unique
    UNIQUE (tenant_id, card_id);
ALTER TABLE spine.audiences DROP CONSTRAINT audiences_card_id_fkey;
ALTER TABLE spine.audiences ADD CONSTRAINT audiences_tenant_card_fkey
    FOREIGN KEY (tenant_id, card_id)
    REFERENCES spine.cards (tenant_id, card_id);
ALTER TABLE spine.escalation_tasks DROP CONSTRAINT escalation_tasks_card_id_fkey;
ALTER TABLE spine.escalation_tasks ADD CONSTRAINT escalation_tenant_card_fkey
    FOREIGN KEY (tenant_id, card_id)
    REFERENCES spine.cards (tenant_id, card_id);
ALTER TABLE spine.notices DROP CONSTRAINT notices_card_id_fkey;
ALTER TABLE spine.notices ADD CONSTRAINT notices_tenant_card_fkey
    FOREIGN KEY (tenant_id, card_id)
    REFERENCES spine.cards (tenant_id, card_id);

-- ── the same class, swept whole (slice-4 door F-1 + its (d) note): the
--    coherence-in-the-key law applies to EVERY cross-row edge, not only
--    card edges — report_media→reports (born this file, caught landing
--    against a foreign tenant's report by the door), card_merkle→events
--    and anchor_supersessions→checkpoints (0002's pre-existing members) ──
ALTER TABLE spine.events ADD CONSTRAINT events_tenant_event_unique
    UNIQUE (tenant_id, event_id);
ALTER TABLE spine.card_merkle DROP CONSTRAINT card_merkle_event_id_fkey;
ALTER TABLE spine.card_merkle ADD CONSTRAINT card_merkle_tenant_event_fkey
    FOREIGN KEY (tenant_id, event_id)
    REFERENCES spine.events (tenant_id, event_id);
ALTER TABLE spine.checkpoints ADD CONSTRAINT checkpoints_tenant_checkpoint_unique
    UNIQUE (tenant_id, checkpoint_id);
ALTER TABLE spine.anchor_supersessions
    DROP CONSTRAINT anchor_supersessions_superseded_by_fkey;
ALTER TABLE spine.anchor_supersessions
    ADD CONSTRAINT supersessions_tenant_checkpoint_fkey
    FOREIGN KEY (tenant_id, superseded_by)
    REFERENCES spine.checkpoints (tenant_id, checkpoint_id);

-- ── G5S3-2: the triad's row-local half ─────────────────────────────────────
ALTER TABLE spine.notices ADD CONSTRAINT approval_before_flight CHECK (
    state NOT IN ('approved','dispatching','notice_active')
    OR approval_id IS NOT NULL);

-- ── reports — every path lands in one typed Report (§5.0) ──────────────────
CREATE TABLE spine.reports (
    report_id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id         uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id           uuid NOT NULL,
    source_channel    text NOT NULL CHECK (source_channel IN (
        'member_web','operator_console','coordinator_relay','campus_email',
        'outage_page','perception_self_report')),
    reporter_ref      text,
    verification_tier text NOT NULL CHECK (verification_tier IN (
        'authenticated_member','operator','coordinator_relay',
        'email_domain_verified','unverified')),
    shield_level      text NOT NULL DEFAULT 'default'
                      CHECK (shield_level IN ('default','elevated')),
    content_text      text NOT NULL,
    occurred_at       timestamptz,
    received_at       timestamptz NOT NULL DEFAULT now(),
    provenance        jsonb NOT NULL,
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)
);

ALTER TABLE spine.reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.reports FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.reports
    USING (tenant_id = spine.current_tenant());

ALTER TABLE spine.reports ADD CONSTRAINT reports_tenant_report_unique
    UNIQUE (tenant_id, report_id);

-- ── report media — refs + commitments only; quarantine on ingest (§5.0) ────
CREATE TABLE spine.report_media (
    media_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    report_id   uuid NOT NULL,
    content_ref text NOT NULL,
    commitment  bytea NOT NULL,
    scan_state  text NOT NULL DEFAULT 'pending'
                CHECK (scan_state IN ('pending','cleared','quarantined')),
    created_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT report_media_tenant_report_fkey
        FOREIGN KEY (tenant_id, report_id)
        REFERENCES spine.reports (tenant_id, report_id)
);

ALTER TABLE spine.report_media ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.report_media FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.report_media
    USING (tenant_id = spine.current_tenant());

-- ── the sequestered short-clock store — ITS OWN SCHEMA, the wall ───────────
CREATE SCHEMA intake_meta;

CREATE TABLE intake_meta.report_meta (
    report_id   uuid PRIMARY KEY,
    tenant_id   uuid NOT NULL,
    device_meta jsonb NOT NULL,
    expires_at  timestamptz NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE intake_meta.report_meta ENABLE ROW LEVEL SECURITY;
ALTER TABLE intake_meta.report_meta FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON intake_meta.report_meta
    USING (tenant_id = spine.current_tenant());

-- ── the intake overflow queue (SEC-5; W14-2's age alarm fields) ────────────
CREATE TABLE spine.intake_overflow (
    overflow_id  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id    uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    payload      jsonb NOT NULL,
    priority     text NOT NULL DEFAULT 'normal'
                 CHECK (priority IN ('tripwire_lexicon','lep_low_confidence','normal')),
    enqueued_at  timestamptz NOT NULL DEFAULT now(),
    drained_at   timestamptz
);

ALTER TABLE spine.intake_overflow ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.intake_overflow FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.intake_overflow
    USING (tenant_id = spine.current_tenant());

-- ── ai_runs — the U-pipeline's envelope, shield-scoped (§5.1/§5.0) ─────────
CREATE TABLE spine.ai_runs (
    run_id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id       uuid NOT NULL,
    step          text NOT NULL CHECK (step IN
                  ('u1','u2','u3','u4','u5','u6','u7','u8')),
    model_id      text NOT NULL,
    model_version text NOT NULL,
    prompt_hash   bytea NOT NULL,
    input_refs    jsonb NOT NULL,
    output        jsonb NOT NULL,
    confidence    real,
    tokens_in     integer,
    tokens_out    integer,
    latency_ms    integer,
    -- read-time shield resolution (X-2): every copy-producing row records
    -- its source refs; render resolves the CURRENT shield of every ancestor.
    source_refs   jsonb NOT NULL DEFAULT '[]',
    created_at    timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)
);

ALTER TABLE spine.ai_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.ai_runs FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.ai_runs
    USING (tenant_id = spine.current_tenant());

-- ── pipeline claims — claims-not-facts with epistemic type (E6.1/X-4) ──────
CREATE TABLE spine.pipeline_claims (
    claim_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id  uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id    uuid NOT NULL,
    step       text NOT NULL,
    claim      jsonb NOT NULL,
    epistemic  text NOT NULL DEFAULT 'claim'
               CHECK (epistemic IN ('claim','corroborated','ratified')),
    created_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)
);

ALTER TABLE spine.pipeline_claims ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.pipeline_claims FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.pipeline_claims
    USING (tenant_id = spine.current_tenant());

-- ── routing records — explainable, replayable (§5.2) ───────────────────────
CREATE TABLE spine.routing_records (
    routing_id      uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id         uuid NOT NULL,
    release_ref     text NOT NULL,
    rule_path       jsonb NOT NULL,
    owner_ref       text,
    accepted_sla    interval,
    ack_deadline    timestamptz,
    override_reason text,
    created_at      timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id)
);

ALTER TABLE spine.routing_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.routing_records FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.routing_records
    USING (tenant_id = spine.current_tenant());

-- ── appeals — the container (F-4; §5.7's door: anchored OR un-anchored) ────
CREATE TABLE spine.appeals (
    appeal_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id    uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id      uuid,  -- NULL = the un-anchored standing question
    opened_by    text NOT NULL,
    concerns     jsonb NOT NULL,
    state        text NOT NULL DEFAULT 'opened'
                 CHECK (state IN ('opened','routed','answered')),
    routed_to    text,
    answer_class text CHECK (answer_class IN (
        'covered','should_have_been','correctly_not_covered','record_expired')),
    answered_by  text,
    created_at   timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id),
    CONSTRAINT answered_is_sealed CHECK (
        state <> 'answered'
        OR (answer_class IS NOT NULL AND answered_by IS NOT NULL))
);

ALTER TABLE spine.appeals ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.appeals FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.appeals
    USING (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0004', '(computed by the apply harness at apply time)');

COMMIT;
