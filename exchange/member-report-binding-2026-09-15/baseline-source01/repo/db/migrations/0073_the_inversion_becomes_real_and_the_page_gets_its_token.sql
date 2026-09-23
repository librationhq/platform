-- 0073 — G-23 D2: the notice landing page's token + open record, and the
-- inversion 0072 CLAIMED but did not implement.
--
-- **0072's COMMENT PROMISED A PROPERTY ITS CODE DID NOT HAVE.** It said:
-- "the list is INVERTED … this names what MAY change — every other column
-- is immutable by construction, and a column added later is immutable
-- until someone deliberately widens this list." The body then ENUMERATED
-- THE FROZEN COLUMNS (delivery_id, tenant_id, notice_id, recipient_ref,
-- channel, endpoint, created_at) — so a column added later was in fact
-- freely mutable, which is the opposite of the claim. A door probed the
-- seven named columns and found them frozen; the INVERSION itself was
-- untestable because no new column existed. D2 adds three, and the
-- convenient reading (they are silently mutable, which is what the open
-- recording wants) is exactly why the discrepancy had to be found before
-- the columns landed rather than after. A comment is a specification.
--
-- So the guard now compares THE WHOLE ROW MINUS THE MUTABLE KEYS, in
-- jsonb. Every column that is not named mutable is frozen — including
-- every column anyone adds after today, until they deliberately widen the
-- list in a migration a reviewer reads.
--
-- THE PAGE (D2), whose design canon already ruled (§5.6a: SMS
-- confirmed-read is "never — link-tap proxy only"): each delivery row
-- carries its own capability token — the page IS per person per channel
-- per notice, which is exactly this row's identity, so a separate table
-- would buy a join and nothing else. The open is recorded ON THE ROW as a
-- FIRST-PARTY PROXY FACT and never as a state move:
--   * `page_token`      — minted once, FROZEN (a capability is not a field);
--   * `first_opened_at` — fills ONCE (the first open is the fact; later
--                         opens do not move it);
--   * `open_count`      — increments (a tap is a tap, not a read).
-- The token expires WITH the notice — the notice's own `expiry` is the
-- single source of truth, so no second clock can disagree with it.

BEGIN;

ALTER TABLE spine.delivery_projections
    ADD COLUMN page_token uuid NOT NULL DEFAULT gen_random_uuid(),
    ADD COLUMN first_opened_at timestamptz,
    ADD COLUMN open_count integer NOT NULL DEFAULT 0;

CREATE UNIQUE INDEX delivery_page_token_unique
    ON spine.delivery_projections (page_token);

CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    mutable text[] := ARRAY['state', 'detail', 'receipt_ref',
                            'attempt_count', 'updated_at',
                            'first_opened_at', 'open_count'];
BEGIN
    -- THE INVERSION, FOR REAL: the whole row minus the mutable keys must
    -- be identical. A column added next year is frozen the day it exists.
    IF (to_jsonb(NEW) - mutable) IS DISTINCT FROM (to_jsonb(OLD) - mutable)
    THEN
        RAISE EXCEPTION 'delivery %: who was messaged, on what channel, at '
            'what address, under which notice, and the capability token '
            'that addresses their page — all history, not fields. Only '
            'state (through the edge list), detail, the once-filled '
            'receipt, the open record, and the mover''s bookkeeping may '
            'change', OLD.delivery_id;
    END IF;
    IF OLD.receipt_ref IS NOT NULL
       AND NEW.receipt_ref IS DISTINCT FROM OLD.receipt_ref THEN
        RAISE EXCEPTION 'delivery %: the provider receipt is what a '
            'carrier answer is matched against — it fills once and never '
            'moves', OLD.delivery_id;
    END IF;
    -- The FIRST open is a fact about a moment; later opens are counted,
    -- never re-dated.
    IF OLD.first_opened_at IS NOT NULL
       AND NEW.first_opened_at IS DISTINCT FROM OLD.first_opened_at THEN
        RAISE EXCEPTION 'delivery %: the first open already happened at % '
            '— a later tap is counted, never re-dated', OLD.delivery_id,
            OLD.first_opened_at;
    END IF;
    IF NEW.open_count < OLD.open_count THEN
        RAISE EXCEPTION 'delivery %: opens are counted forward only',
            OLD.delivery_id;
    END IF;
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

-- D1's docketed residual, carried (the re-door's P3): 0072 built the now()
-- half of 0050's freshness law and not the mirrored_at half.
CREATE OR REPLACE FUNCTION spine.a_contact_is_born_present() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.superseded_at IS NOT NULL AND NEW.superseded_at > now() THEN
        RAISE EXCEPTION 'a contact cannot be born superseded in the '
            'FUTURE: it would hide a live belief now and claim it closed '
            'later';
    END IF;
    IF NEW.as_of > now() THEN
        RAISE EXCEPTION 'a mirrored contact cannot be as-of the FUTURE: a '
            'belief the source has not yet formed is not a belief';
    END IF;
    IF NEW.as_of > NEW.mirrored_at THEN
        RAISE EXCEPTION 'a contact cannot be as-of after it was mirrored: '
            'the source cannot have told us something it had not yet '
            'believed';
    END IF;
    RETURN NEW;
END $$;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0073', '(computed by the apply harness at apply time)');

COMMIT;
