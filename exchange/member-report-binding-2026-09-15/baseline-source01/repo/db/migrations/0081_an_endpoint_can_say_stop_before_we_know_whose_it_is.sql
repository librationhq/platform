-- 0081 — Q-37: `channel_suppressions`, the endpoint's own opt-out.
--
-- **THE HOLE THIS CLOSES.** `_sms_consent` records a STOP by superseding
-- the matching `member_contacts` row — but an UNMATCHED number (one the
-- SIS mirror does not yet know) has no member row to supersede, so today
-- its opt-out is heard and then DROPPED. A later roster sync that finally
-- learns the number could then text an endpoint that already said STOP —
-- the one TCPA promise the system must not break. The D4 door named this
-- BLOCKING before any real wire.
--
-- **THE FIX IS AN ENDPOINT-KEYED SUPPRESSION, NOT A MEMBER-KEYED ONE.** A
-- suppression is a fact about a PHONE (or mailbox), true whether or not we
-- know whose it is. So this table drops `member_ref` and keys on
-- `(channel, endpoint)`. It mirrors `member_contacts`' five immutability
-- laws exactly (0069/0070/0071/0072), because a suppression is the same kind of
-- recorded belief a sealed delivery may later have to answer for:
--   * NOT deletable and NOT truncatable — a belief a delivery relied on;
--   * changes by SUPERSESSION only (a new row + `superseded_at`), never an
--     in-place rewrite that would silently un-say a STOP;
--   * born present (not superseded in the future, not as-of the future);
--   * ONE LIVE row per `(tenant, channel, endpoint)`.
-- `suppressed` is the endpoint's current state: a STOP inserts `true`, a
-- START `false`, each superseding the live row. The send mint (0081's
-- consumer, next commit) reads the LIVE row and suppresses the endpoint
-- when it is `true` — alongside `member_contacts.opted_out`, and under the
-- same emergency carve-out (Q-38/canon 833): an opt-out never silences an
-- evacuation.

BEGIN;

CREATE TABLE spine.channel_suppressions (
    suppression_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    channel       text NOT NULL CHECK (channel IN ('sms','email')),
    endpoint      text NOT NULL,
    suppressed    boolean NOT NULL,
    source        text NOT NULL,
    as_of         timestamptz NOT NULL,
    superseded_at timestamptz
);

ALTER TABLE spine.channel_suppressions ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.channel_suppressions FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.channel_suppressions
    USING (tenant_id = spine.current_tenant());

-- NOT deletable, NOT truncatable — a delivery may have relied on it.
CREATE FUNCTION spine.a_suppression_is_not_deleted() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'a channel suppression is a recorded opt-out and is '
        'not deletable: a later sync must still see that this endpoint '
        'said STOP. Supersede it instead (a new row + superseded_at)';
END $$;

CREATE TRIGGER channel_suppressions_no_delete
    BEFORE DELETE ON spine.channel_suppressions
    FOR EACH ROW EXECUTE FUNCTION spine.a_suppression_is_not_deleted();
ALTER TABLE spine.channel_suppressions
    ENABLE ALWAYS TRIGGER channel_suppressions_no_delete;

CREATE TRIGGER channel_suppressions_no_truncate
    BEFORE TRUNCATE ON spine.channel_suppressions
    FOR EACH STATEMENT
    EXECUTE FUNCTION spine.a_suppression_is_not_deleted();
ALTER TABLE spine.channel_suppressions
    ENABLE ALWAYS TRIGGER channel_suppressions_no_truncate;

-- Changes by SUPERSESSION only: an UPDATE may set `superseded_at` and
-- nothing else, so a live STOP can never be rewritten into a START in
-- place — the change is always a new, separately-sourced row.
-- The FULL 0071 shape, not the 0070 one: a door proved the 0070-era
-- supersede-only (whole-row DISTINCT-FROM alone) was WEAKER than the
-- sibling and let a direct UPDATE un-say a live STOP. All three of 0071's
-- hardenings are ported: the PK is guarded, a superseded row cannot be
-- RESURRECTED, and a supersession cannot be POST-DATED into the future
-- (which would read as not-live to the mint's `superseded_at IS NULL`
-- filter now and claim the STOP lifted later — on the one table whose job
-- is immutably holding a STOP, that gap is the thing to close).
CREATE FUNCTION spine.a_suppression_changes_by_supersession()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.suppression_id IS DISTINCT FROM OLD.suppression_id
       OR NEW.tenant_id   IS DISTINCT FROM OLD.tenant_id
       OR NEW.channel     IS DISTINCT FROM OLD.channel
       OR NEW.endpoint    IS DISTINCT FROM OLD.endpoint
       OR NEW.suppressed  IS DISTINCT FROM OLD.suppressed
       OR NEW.source      IS DISTINCT FROM OLD.source
       OR NEW.as_of       IS DISTINCT FROM OLD.as_of THEN
        RAISE EXCEPTION 'a channel suppression changes by SUPERSESSION '
            'only (a new row + superseded_at on the old): an in-place '
            'rewrite of endpoint or suppressed is a silently un-said STOP';
    END IF;
    IF OLD.superseded_at IS NOT NULL THEN
        RAISE EXCEPTION 'suppression % is already superseded and is closed: '
            'a resurrected opt-out is one the endpoint never re-made',
            OLD.suppression_id;
    END IF;
    IF NEW.superseded_at IS NOT NULL AND NEW.superseded_at > now() THEN
        RAISE EXCEPTION 'a suppression cannot be superseded in the FUTURE: '
            'a post-dated supersession un-says a live STOP now and claims '
            'it was lifted later';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER channel_suppressions_supersede_only
    BEFORE UPDATE ON spine.channel_suppressions
    FOR EACH ROW
    EXECUTE FUNCTION spine.a_suppression_changes_by_supersession();
ALTER TABLE spine.channel_suppressions
    ENABLE ALWAYS TRIGGER channel_suppressions_supersede_only;

-- Born present: not superseded in the future, not as-of the future.
CREATE FUNCTION spine.a_suppression_is_born_present() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.superseded_at IS NOT NULL AND NEW.superseded_at > now() THEN
        RAISE EXCEPTION 'a suppression cannot be born superseded in the '
            'FUTURE: it would hide a live opt-out now and claim it closed '
            'later';
    END IF;
    IF NEW.as_of > now() THEN
        RAISE EXCEPTION 'a suppression cannot be as-of the FUTURE: an '
            'opt-out the endpoint has not yet made is not an opt-out';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER channel_suppressions_born_present
    BEFORE INSERT ON spine.channel_suppressions
    FOR EACH ROW EXECUTE FUNCTION spine.a_suppression_is_born_present();
ALTER TABLE spine.channel_suppressions
    ENABLE ALWAYS TRIGGER channel_suppressions_born_present;

-- ONE LIVE row per endpoint per channel: the current opt-out state is
-- unambiguous, and supersede-then-insert is enforced (a second live row
-- for the same endpoint cannot exist).
CREATE UNIQUE INDEX suppressions_one_live_per_endpoint
    ON spine.channel_suppressions (tenant_id, channel, endpoint)
    WHERE superseded_at IS NULL;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0081', '(computed by the apply harness at apply time)');

COMMIT;
