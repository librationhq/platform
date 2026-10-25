-- 0133_a_page_reaches_the_named_seat.sql — PG-1: each page row is delivered
-- to the named primary seat of a fictional campus's on-call roster over the
-- SMS seam, crash-safe, and every attempt is sealed as
-- page.delivery_attempted. The number is provisional; the hand re-keys it at
-- landing.
--
-- THE WORD, AND WHO RATIFIED IT: page.delivery_attempted enters §5.7's closed
-- table by this versioned schema act. It was ratified 2026-10-25 (UTC) on the
-- founder's behalf by the substitute founder under founder directive A41
-- (question Q-002), not by the founder himself; his word replaces it. It is a
-- SYSTEM act: one seal per delivery attempt of a page to a named on-call seat
-- over the adapter's declared wire, written when the attempt's outcome is
-- known or declared unknown. The mirrors travel in this change: statespec's
-- CLOSED_LITERALS, ARCHITECTURE §5.7's page cell and card-free list, the
-- console lexicon (a null entry: no sentence is seated) and DESIGN §11-A35.
--
-- THE HONESTY CEILING (ruling 302; 0120's own seam paragraph): an accepted
-- attempt means the wire accepted the message, never that a human was told.
-- Every wire in this repository is a fake (A9); a fake seals its own declared
-- wire name, never a provider's.
--
-- STAFF ENDPOINTS ARE FICTIONAL ONLY: the roster route refuses a campus whose
-- synthetic flag is not true, and the delivery organ delivers nothing there.
-- Their retention class is unruled (the question is reserved), so no erase
-- clock exists for spine.oncall_roster; a real endpoint cannot be written
-- through any route at this head.
--
-- WHAT THIS DOES NOT CREATE: the backup/manual phase machine
-- (paging_deliveries) is PG-2's, created with its first producer by CREATE
-- TABLE, which is not a weakening. Nothing at this head would write backup or
-- manual_required. Dropped from the design this table reuses, each for want
-- of a producer or a reader at this head: the ready and cancelled states (no
-- producer), lookup leases (no lookup port), the prepared-ACK receipt and
-- root_binding_sha256 (no prepared acknowledgement), the purge and retention
-- fields (retention unruled), and the slot-bound ack CHECK (acknowledgement
-- is read from spine.pages.acked_at, never written here). slot admits backup
-- now, the roster's own domain, for PG-2; this head writes only primary.
--
-- 0120's oncall_contacts.channel CHECK is not versioned: the legacy page row
-- stays on the seam; the delivery claim lives on the attempt row and its
-- seal.

BEGIN;

-- (0) the word, as the database keeps §5.7's closed table (0120's form).
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES
  ('page.delivery_attempted', 'page', 'v1-page-delivery',
   'ratified 2026-10-25 (UTC) on the founder''s behalf by the substitute '
   'founder under founder directive A41 (question Q-002), not by the '
   'founder himself; his word replaces it. A system act: one seal per '
   'delivery attempt of a page to a named on-call seat over the adapter''s '
   'declared wire. An attempt and its outcome, never proof that a human '
   'was told (ruling 302).');

-- (0b) card scope, by 0120's discipline, restated whole from its newest form
-- (0127): every arm byte-identical, one token added to the card-free list. A
-- fold-quarantine page has no card, so its delivery seal must say scope.
-- Re-witnessed by name in db/apply_harness.py (probe_page_delivery_word).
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
                           'appeal.opened','appeal.routed','appeal.answered',
                           'page.sent','page.acknowledged',
                           'page.stale_escalated','page.delivery_attempted')
        )
    )
    OR (card_id IS NULL AND payload ? 'scope'
        AND literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked'))
);

-- (1) the on-call roster, append-only by revision: a new roster is a new
-- revision, never an edit. Insert-only by the house refusal function, as
-- 0005 made it and spine.releases uses it.
CREATE TABLE spine.oncall_roster (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    revision  bigint NOT NULL CHECK (revision > 0),
    slot      text NOT NULL CHECK (slot IN ('primary','backup')),
    seat_ref  text NOT NULL CHECK (seat_ref ~ '^[!-~]{1,64}$'),
    endpoint  text NOT NULL,
    set_by    text NOT NULL,
    set_at    timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, revision, slot)
);

CREATE TRIGGER oncall_roster_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.oncall_roster
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.oncall_roster ENABLE ALWAYS TRIGGER oncall_roster_insert_only;

ALTER TABLE spine.oncall_roster ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.oncall_roster FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.oncall_roster
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (2) the attempt machine: intent (submitting, leased) before the send, a
-- fenced result after it, unknown when the lease runs out. try_no 2 is the
-- one re-send on unknown, with try 1's attempt_id as its client_ref; the
-- bound lives here, never a third.
CREATE TABLE spine.page_delivery_attempts (
    tenant_id       uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    attempt_id      uuid NOT NULL DEFAULT gen_random_uuid(),
    page_id         uuid NOT NULL,
    slot            text NOT NULL CHECK (slot IN ('primary','backup')),
    try_no          integer NOT NULL CHECK (try_no IN (1, 2)),
    roster_revision bigint NOT NULL,
    client_ref      uuid NOT NULL,
    wire            text NOT NULL CHECK (wire ~ '^[a-z][a-z0-9_]{0,31}$'),
    state           text NOT NULL CHECK (state IN
                        ('submitting','unknown','accepted','refused')),
    lease_token     uuid,
    lease_until     timestamptz,
    created_at      timestamptz NOT NULL DEFAULT now(),
    observed_at     timestamptz,
    provider_ref    text,
    PRIMARY KEY (tenant_id, attempt_id),
    CONSTRAINT page_delivery_one_try UNIQUE (tenant_id, page_id, slot, try_no),
    FOREIGN KEY (tenant_id, page_id)
        REFERENCES spine.pages (tenant_id, page_id),
    FOREIGN KEY (tenant_id, roster_revision, slot)
        REFERENCES spine.oncall_roster (tenant_id, revision, slot),
    CHECK (try_no <> 1 OR client_ref = attempt_id),
    CHECK ((state = 'submitting') = (lease_token IS NOT NULL)),
    CHECK ((lease_token IS NULL) = (lease_until IS NULL)),
    CHECK ((state = 'submitting') = (observed_at IS NULL)),
    CHECK ((state = 'accepted') = (provider_ref IS NOT NULL))
);

ALTER TABLE spine.page_delivery_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.page_delivery_attempts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.page_delivery_attempts
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0133', '(computed by the apply harness at apply time)');

COMMIT;
