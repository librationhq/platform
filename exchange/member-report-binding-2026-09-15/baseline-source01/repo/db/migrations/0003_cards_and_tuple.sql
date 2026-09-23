-- 0003_cards_and_tuple.sql — the card tuple as tables (G-5 slice 3).
-- SOURCE OF TRUTH: packages/spine/statespec/model.py (H-5 — prose defers to
-- the model; a suite test asserts these CHECK lists match the enums
-- byte-for-byte, so schema and model cannot drift silently).
--
-- The DB floor vs the model: row-local invariants land here as CHECKs
-- (I2 overlay-blocks-terminals · I3 resolved-requires-verified · I4
-- closed_unverified honesty · I7 prior-terminal discipline). CROSS-TABLE
-- invariants (I1 discharge law over audiences · I5 terminals-clean over
-- notices · I6 guiding-holds) CANNOT be single-row CHECKs — they are the
-- orchestrator's law (it imports the statespec guards) with deferred
-- constraint triggers at a later slice; stated here so the floor never
-- claims the ceiling.
--
-- DOCKETED DECISIONS, decided here deliberately:
--   F-3 (slice-2 review): the card_scope exemption narrows from the whole
--     `access` namespace to the LITERAL-GRANULAR card-less set, and every
--     card-less event must carry a payload `scope` field (§5.9's own
--     "required scope" leg, now enforced).
--   F-4: un-anchored appeals (§5.7 — "requiring no object at all") seal
--     card-less with scope; anchored appeals may carry their card. The
--     appeal container object itself lands at 0004 with intake.
--   N-2 rides the harness (probes assert the refusing constraint's NAME).

BEGIN;

-- ── F-3 + F-4: the card_scope law, literal-granular ─────────────────────────
ALTER TABLE spine.events DROP CONSTRAINT card_scope;
ALTER TABLE spine.events ADD CONSTRAINT card_scope CHECK (
    (card_id IS NOT NULL AND split_part(literal, '.', 1) NOT IN ('degrade','restore','anchor'))
    OR (
        card_id IS NULL
        AND payload ? 'scope'
        AND (
            split_part(literal, '.', 1) IN ('degrade','restore','anchor')
            OR literal IN ('access.member_view','access.door_answered',
                           'access.holder_registered',
                           'appeal.opened','appeal.routed','appeal.answered')
        )
    )
);

-- ── the cards table — the H-5 tuple, row-local invariants as CHECKs ────────
CREATE TABLE spine.cards (
    card_id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id      uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    base           text NOT NULL DEFAULT 'received' CHECK (base IN (
        'received','understanding','triage_review','triaged',
        'routing_exception','active','resolved_pending_proof','resolved',
        'closed_unverified','closed_not_campus','merged',
        'reopened_for_correction')),
    resolve        text NOT NULL DEFAULT 'none' CHECK (resolve IN (
        'none','owner_assigned','acknowledged','in_progress','work_done',
        'verified_resolved','closed_unverified')),
    protect        text NOT NULL DEFAULT 'none' CHECK (protect IN (
        'none','impact_assessing','impact_estimated','guiding',
        'protect_complete')),
    overlay        text NOT NULL DEFAULT 'none' CHECK (overlay IN (
        'none','engaged','contact_attempted','handoff_confirmed')),
    prior_terminal text CHECK (prior_terminal IN (
        'resolved','resolved_pending_proof','closed_unverified',
        'closed_not_campus')),
    stale_pending  boolean NOT NULL DEFAULT false,
    created_at     timestamptz NOT NULL DEFAULT now(),
    -- I7: reopened knows its origin; nothing else carries one.
    CONSTRAINT prior_terminal_discipline CHECK (
        (base = 'reopened_for_correction') = (prior_terminal IS NOT NULL)),
    -- I2: a live overlay and a committed terminal cannot coexist.
    CONSTRAINT overlay_blocks_terminals CHECK (
        base NOT IN ('resolved','closed_unverified','closed_not_campus','merged')
        OR overlay NOT IN ('engaged','contact_attempted')),
    -- I3: the resolved path demands verified work + completed protect.
    CONSTRAINT resolved_requires_verified CHECK (
        base NOT IN ('resolved_pending_proof','resolved')
        OR (resolve = 'verified_resolved' AND protect = 'protect_complete')),
    -- I4: closed_unverified is never dressed as resolved.
    CONSTRAINT closed_unverified_honest CHECK (
        base <> 'closed_unverified' OR resolve = 'closed_unverified')
);

ALTER TABLE spine.cards ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.cards FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.cards
    USING (tenant_id = spine.current_tenant());

-- ── ratified audiences — THE DISCHARGE LAW's objects ───────────────────────
CREATE TABLE spine.audiences (
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id       uuid NOT NULL REFERENCES spine.cards (card_id),
    audience_idx  integer NOT NULL,
    status        text NOT NULL DEFAULT 'unserved'
                  CHECK (status IN ('unserved','served','discharged')),
    -- the per-audience seal protect.obligation_discharged{reason, ratified_by}
    discharge_reason text,
    discharged_by    text,
    created_at    timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, card_id, audience_idx),
    CONSTRAINT discharge_is_sealed CHECK (
        status <> 'discharged'
        OR (discharge_reason IS NOT NULL AND discharged_by IS NOT NULL))
);

ALTER TABLE spine.audiences ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.audiences FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.audiences
    USING (tenant_id = spine.current_tenant());

-- ── notices — the sub-object's lifecycle (approval_id's NOT-NULL triad law
--    lands WITH the approvals table at 0006; until then the column exists
--    nullable and the composition slice may not dispatch — stated, not
--    hidden) ─────────────────────────────────────────────────────────────────
CREATE TABLE spine.notices (
    notice_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id    uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id      uuid NOT NULL REFERENCES spine.cards (card_id),
    audience_idx integer NOT NULL,
    state        text NOT NULL DEFAULT 'draft' CHECK (state IN (
        'draft','pending_approval','approved','dispatching','notice_active',
        'withdrawn','rejected','expired','notice_resolved')),
    owner_ref    text NOT NULL,
    approval_id  uuid,
    expiry       timestamptz,
    created_at   timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id, audience_idx)
        REFERENCES spine.audiences (tenant_id, card_id, audience_idx)
);

ALTER TABLE spine.notices ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.notices FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.notices
    USING (tenant_id = spine.current_tenant());

-- ── the escalation axis — waiting tasks with clocks (W3-2 class) ───────────
CREATE TABLE spine.escalation_tasks (
    task_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id     uuid REFERENCES spine.cards (card_id),
    kind        text NOT NULL,
    opened_at   timestamptz NOT NULL DEFAULT now(),
    resolved_at timestamptz
);

ALTER TABLE spine.escalation_tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.escalation_tasks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.escalation_tasks
    USING (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0003', '(computed by the apply harness at apply time)');

COMMIT;
