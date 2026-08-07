-- 0070 — the D1 door's cure at the schema: ONE delivery truth, guarded.
--
-- F5 (the incumbent I never found): 0006 already ratified
-- `spine.delivery_projections` — per notice×recipient×channel WITH §5.6a's
-- honesty ceiling (confirmed_read ONLY where first-party evidence exists:
-- in_app/push/voice — SMS and email may NEVER claim read). 0069's
-- `spine.deliveries` stood beside it as a parallel truth for exactly one
-- commit. CONSOLIDATION: the incumbent gains the worker's pre-wire states
-- and operational columns; the parallel table is DROPPED before any real
-- row ever lived in it.
--
-- THE CHECK WIDENING IS A DECLARED L6 ACT (ALLOWED_WEAKENINGS['0070'] +
-- the named= re-witness in db/apply_harness.py): the state list gains
-- `queued`/`sending` (pre-wire honesty: bytes move only after
-- queued→sending COMMITS, so a crash leaves evidence, never a guess) and
-- `carrier_delivered` (the DLR's hand-off fact — DISTINCT from
-- confirmed_read: a carrier's "delivered" is not eyes). The ceiling is
-- RE-STATED VERBATIM — nothing about who may claim `confirmed_read`
-- changes.
--
-- F4 (the guard shape carried, per 0051/0054/0055/0056):
--   * delivery_projections: an UPDATE may only walk the worker's lawful
--     edges (the honest-state machine IS the schema now); no DELETE; no
--     TRUNCATE. INSERTs stay free — the incumbent's own harness inserts
--     terminal in_app states directly, and creation-state freedom is its
--     ratified grain.
--   * member_contacts: supersede-ENFORCED (an UPDATE may ONLY set
--     superseded_at — endpoint/opted_out rewrites are refused; a STOP or
--     a new number is a NEW row); one LIVE contact per (member, channel)
--     (the 0056 shape — no planner-chosen endpoint); no TRUNCATE.

BEGIN;

-- ── F5: extend the incumbent ─────────────────────────────────────────
ALTER TABLE spine.delivery_projections
    ADD COLUMN endpoint      text,
    ADD COLUMN detail        text,
    ADD COLUMN attempt_count integer NOT NULL DEFAULT 0,
    ADD COLUMN created_at    timestamptz NOT NULL DEFAULT now();

ALTER TABLE spine.delivery_projections
    DROP CONSTRAINT delivery_projections_state_check;
ALTER TABLE spine.delivery_projections ADD CONSTRAINT
    delivery_projections_state_check CHECK (state IN (
        'queued','sending','dispatched','gateway_accepted',
        'carrier_delivered','confirmed_read','outcome_ambiguous',
        'endpoint_suppressed','failed'));

-- one row per person per channel per notice — retries move ONE row.
ALTER TABLE spine.delivery_projections ADD CONSTRAINT
    delivery_one_row_per_person_channel
    UNIQUE (tenant_id, notice_id, recipient_ref, channel);

-- ── F4: the honest-state machine IS the schema ───────────────────────
CREATE FUNCTION spine.delivery_moves_are_lawful() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF (OLD.state, NEW.state) IN (
        ('queued','sending'),
        ('sending','gateway_accepted'), ('sending','failed'),
        ('sending','outcome_ambiguous'),
        ('gateway_accepted','carrier_delivered'),
        ('gateway_accepted','failed'),
        ('gateway_accepted','confirmed_read'),
        ('carrier_delivered','confirmed_read'),
        ('dispatched','gateway_accepted'), ('dispatched','failed'),
        ('dispatched','confirmed_read'), ('dispatched','outcome_ambiguous')
    ) OR OLD.state = NEW.state THEN
        RETURN NEW;
    END IF;
    RAISE EXCEPTION 'delivery % may not move % → %: the honest-state '
        'machine has no such edge — a record that walked it would be '
        'dressing one fact as another', OLD.delivery_id, OLD.state,
        NEW.state;
END $$;

CREATE TRIGGER delivery_moves_are_lawful
    BEFORE UPDATE OF state ON spine.delivery_projections
    FOR EACH ROW EXECUTE FUNCTION spine.delivery_moves_are_lawful();
ALTER TABLE spine.delivery_projections
    ENABLE ALWAYS TRIGGER delivery_moves_are_lawful;

CREATE FUNCTION spine.a_per_person_record_is_kept() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'a delivery row is the per-person record of what the '
        'machine did toward a human — it is never deleted';
END $$;

CREATE TRIGGER delivery_projections_no_delete
    BEFORE DELETE ON spine.delivery_projections
    FOR EACH ROW EXECUTE FUNCTION spine.a_per_person_record_is_kept();
ALTER TABLE spine.delivery_projections
    ENABLE ALWAYS TRIGGER delivery_projections_no_delete;

CREATE TRIGGER delivery_projections_no_truncate
    BEFORE TRUNCATE ON spine.delivery_projections
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_per_person_record_is_kept();
ALTER TABLE spine.delivery_projections
    ENABLE ALWAYS TRIGGER delivery_projections_no_truncate;

-- ── F4: contacts — supersede-ENFORCED, one live, no truncate ─────────
CREATE FUNCTION spine.a_contact_changes_by_supersession() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.member_ref IS DISTINCT FROM OLD.member_ref
       OR NEW.channel IS DISTINCT FROM OLD.channel
       OR NEW.endpoint IS DISTINCT FROM OLD.endpoint
       OR NEW.opted_out IS DISTINCT FROM OLD.opted_out
       OR NEW.source IS DISTINCT FROM OLD.source
       OR NEW.as_of IS DISTINCT FROM OLD.as_of
       OR NEW.mirrored_at IS DISTINCT FROM OLD.mirrored_at THEN
        RAISE EXCEPTION 'a mirrored contact changes by SUPERSESSION only '
            '(a new row + superseded_at on the old): an in-place rewrite '
            'of endpoint or opted_out is a silently changed belief';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER member_contacts_supersede_only
    BEFORE UPDATE ON spine.member_contacts
    FOR EACH ROW EXECUTE FUNCTION spine.a_contact_changes_by_supersession();
ALTER TABLE spine.member_contacts
    ENABLE ALWAYS TRIGGER member_contacts_supersede_only;

CREATE TRIGGER member_contacts_no_truncate
    BEFORE TRUNCATE ON spine.member_contacts
    FOR EACH STATEMENT
    EXECUTE FUNCTION spine.a_contact_belief_is_not_deleted();
ALTER TABLE spine.member_contacts
    ENABLE ALWAYS TRIGGER member_contacts_no_truncate;

CREATE UNIQUE INDEX contacts_one_live_per_member_channel
    ON spine.member_contacts (tenant_id, member_ref, channel)
    WHERE superseded_at IS NULL;

-- ── F5: the parallel truth dies before any real row lived in it ──────
DROP TABLE spine.deliveries;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0070', '(computed by the apply harness at apply time)');

COMMIT;
