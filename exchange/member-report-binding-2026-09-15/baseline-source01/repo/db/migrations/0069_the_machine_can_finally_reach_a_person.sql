-- 0069 — G-23 slice D1: the machine can finally reach a person, honestly.
--
-- Two tables. `member_contacts` is a MIRRORED BELIEF like memberships
-- (0050's law): where the institution believes a member can be reached.
-- Supersede-only — a contact that changes gets a new row and a
-- superseded_at, never a rewrite, because sealed sends reference the
-- endpoint they actually used. `opted_out` rides the row (a STOP is a new
-- superseding row with opted_out=true — D4 wires the webhook; the flag is
-- honored from day one).
--
-- `deliveries` is the per-recipient×channel HONEST-STATE machine §5.6a
-- demands — the record of what the machine actually did toward each
-- person: queued → sending → provider_accepted → carrier_delivered /
-- failed, with `outcome_ambiguous` for §5.7's provider-boundary crash
-- (bytes-left-then-death cannot be distinguished from never-arrived; a
-- row must say so, never guess) and `suppressed` for a person the machine
-- could NOT reach (no consented endpoint) — a recorded fact, never a
-- silent skip. Coherence law: both FKs carry tenancy in the key; notices
-- gains the UNIQUE (tenant_id, notice_id) the composite edge needs.

BEGIN;

CREATE TABLE spine.member_contacts (
    contact_id    uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    member_ref    text NOT NULL,
    channel       text NOT NULL CHECK (channel IN ('sms','email')),
    endpoint      text NOT NULL,
    opted_out     boolean NOT NULL DEFAULT false,
    source        text NOT NULL,
    as_of         timestamptz NOT NULL,
    mirrored_at   timestamptz NOT NULL,
    superseded_at timestamptz
);

ALTER TABLE spine.member_contacts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.member_contacts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.member_contacts
    USING (tenant_id = spine.current_tenant());

CREATE FUNCTION spine.a_contact_belief_is_not_deleted() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'a mirrored contact is a recorded BELIEF and is not '
        'deletable: sealed deliveries reference the endpoint they actually '
        'used. Supersede it instead (a new row + superseded_at)';
END $$;

CREATE TRIGGER member_contacts_no_delete
    BEFORE DELETE ON spine.member_contacts
    FOR EACH ROW EXECUTE FUNCTION spine.a_contact_belief_is_not_deleted();
ALTER TABLE spine.member_contacts ENABLE ALWAYS TRIGGER member_contacts_no_delete;

-- (the UNIQUE (tenant_id, notice_id) this FK needs already exists —
--  0006:46 built it; the composite edge was anticipated.)

CREATE TABLE spine.deliveries (
    delivery_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    notice_id     uuid NOT NULL,
    member_ref    text NOT NULL,
    channel       text NOT NULL CHECK (channel IN ('sms','email')),
    endpoint      text,
    state         text NOT NULL DEFAULT 'queued' CHECK (state IN (
        'queued','sending','provider_accepted','carrier_delivered',
        'failed','outcome_ambiguous','suppressed')),
    detail        text,
    provider_ref  text,
    attempt_count integer NOT NULL DEFAULT 0,
    created_at    timestamptz NOT NULL DEFAULT now(),
    updated_at    timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, notice_id)
        REFERENCES spine.notices (tenant_id, notice_id),
    -- one row per person per channel per notice: the honest-state machine
    -- moves ONE row; retries bump attempt_count rather than minting
    -- parallel truths.
    UNIQUE (tenant_id, notice_id, member_ref, channel)
);

ALTER TABLE spine.deliveries ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.deliveries FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.deliveries
    USING (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0069', '(computed by the apply harness at apply time)');

COMMIT;
