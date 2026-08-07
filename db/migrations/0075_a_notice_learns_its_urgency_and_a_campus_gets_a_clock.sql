-- 0075 — G-23 D3: the class the class-dependent cascade depends on, the
-- clock a quiet-hours window is measured against, and the two windows
-- themselves — each put where a named human ratifies it.
--
-- **THE CLASS WAS NEVER ON THE NOTICE.** ARCHITECTURE.md:631 states it
-- flatly: "each notice carries an urgency class; a routine notice honors
-- the tenant's configured quiet-hours window (held for morning, not pushed
-- to 400 phones at 2:14 AM), while an urgent/safety notice overrides it."
-- No notice carried one. The enum is not invented here — it is canon's U4
-- (ARCHITECTURE.md:261), already ratified and already built in
-- `understand/contracts.py`: routine | elevated | urgent | critical, plus
-- the safety-adjacent flag. `walk.py` produces it and hands it to
-- `route/resolve.py` for the SLA clocks, and then it dies with the call:
-- persisted on no card, no routing decision, and no notice.
--
-- **WHY `urgency` IS NULLABLE AND WHY AN UNCLASSIFIED NOTICE IS NOT
-- HELD.** Existing notices have no class and inventing one for them would
-- be a claim about notices nobody classified. So NULL is legal and means
-- exactly "unclassified". The interesting question is what an
-- unclassified notice does at 2 AM, and unlike the notice page's unknown
-- STATE — where neither guess was safe and the page therefore claims
-- neither — the two harms here are NOT symmetric:
--   * hold an unclassified notice that was actually urgent → a person is
--     not told about a gas leak until morning;
--   * send an unclassified notice that was actually routine → a person's
--     phone lights up at 2 AM.
-- Canon settles it in the same breath it creates the feature: a
-- harm_correction "is urgency-classed at issuance with a safety floor,
-- overriding the window regardless of the original notice's class — the
-- confession outranks the comfort feature, always." Quiet hours are a
-- comfort feature. So an unclassified notice is NOT HELD, and the fact
-- that it was unclassified is recorded rather than hidden.
--
-- **A CAMPUS GETS A CLOCK, AND WE REFUSE TO GUESS IT (Q-31).** Canon says
-- "the tenant's CONFIGURED quiet-hours window". `spine.tenants` carried no
-- timezone and neither did anything else, so a tenant-local window could
-- not be evaluated at all. A default would have been worse than the gap:
-- a window is one number the whole product shares until it is ratified,
-- but a timezone is a fact about ONE institution, and a wrong one fails
-- silently and per-tenant — seed UTC and a California campus holds every
-- routine notice until 1 AM local and releases the morning batch at 4 PM,
-- looking correct from the inside the entire time. So: nullable, never
-- defaulted, and VALIDATED on write — a typo'd zone
-- ('America/New_Yrok') is worse than NULL, because NULL is a gap the
-- sender can see and refuse on, while a typo raises during an incident.
--
-- **THE TWO WINDOWS GO WHERE THE CAP WENT.** 0067 built `send_policy` for
-- exactly this and seeded `global_send_freeze` with the honest ratifier
-- "mechanism seeded unfrozen; throwing it is his POLICY — Q-22". The
-- cascade window (slate G) and the quiet window (slate H) follow that
-- precedent verbatim: seeded so the mechanism is real and testable, with
-- `ratified_by` saying in words that they are SEEDS AWAITING RATIFICATION
-- and not decisions anyone made.
--
-- **A HELD DELIVERY IS STILL `queued`, WHICH IS TRUE**, so no state is
-- invented for it. `deferred_until` says when it may go, and `detail`
-- says why it waits. This also preserves canon's "the unreached timer
-- runs from actual dispatch, so a held routine notice is never falsely
-- counted unreached": `mark_ambiguous` sweeps only `sending`, so a held
-- row is outside it by construction — witnessed, not assumed.

BEGIN;

ALTER TABLE spine.notices
    ADD COLUMN urgency text CHECK (urgency IN
        ('routine', 'elevated', 'urgent', 'critical')),
    ADD COLUMN safety_adjacent boolean NOT NULL DEFAULT false;

COMMENT ON COLUMN spine.notices.urgency IS
    'Canon U4''s ratified enum. NULL = unclassified, which is NOT held at '
    'quiet hours: the confession outranks the comfort feature.';

ALTER TABLE spine.tenants ADD COLUMN timezone text;

COMMENT ON COLUMN spine.tenants.timezone IS
    'IANA zone for this campus. NULL = not configured, and quiet hours '
    'then REFUSE-AND-RECORD rather than guess (Q-31).';

-- Plain CREATE, not CREATE OR REPLACE: nothing exists to replace, and
-- claiming the replacing shape would enter an L6 weakening that did not
-- happen. The spelling is part of the record.
CREATE FUNCTION spine.a_timezone_must_be_real() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.timezone IS NOT NULL THEN
        -- A typo'd zone is worse than no zone: NULL is a gap the sender
        -- sees and refuses on, while 'America/New_Yrok' raises in the
        -- middle of an incident. Fail at write time, where a human is.
        BEGIN
            PERFORM now() AT TIME ZONE NEW.timezone;
        EXCEPTION WHEN OTHERS THEN
            RAISE EXCEPTION 'tenant %: % is not a timezone this server '
                'knows — a campus clock is checked when it is set, not '
                'when someone is waiting to be told something',
                NEW.tenant_id, NEW.timezone;
        END;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER tenant_timezone_is_real
    BEFORE INSERT OR UPDATE ON spine.tenants
    FOR EACH ROW EXECUTE FUNCTION spine.a_timezone_must_be_real();
ALTER TABLE spine.tenants
    ENABLE ALWAYS TRIGGER tenant_timezone_is_real;

-- **THE POLICY TABLE REFUSED THESE ROWS AND IT WAS RIGHT TO.** 0068's
-- `send_policy_value_is_typed` is an ALLOWLIST: it enumerates every
-- policy_key together with the SHAPE of its value, so a key nobody has
-- typed cannot be written at all. I wrote the two seeds without reading
-- it, and the gate refused them — which is the guard doing precisely its
-- job, since an untyped policy row is a number the send worker reads and
-- nothing checks. Extending the allowlist is the lawful path, and it is a
-- DECLARED L6 act (a DROP CONSTRAINT), not a silent widening.
--
-- The new shapes are typed as strictly as the old ones, and carry 0068's
-- own hard-won lesson forward: the `?` key-presence test is TWO-VALUED,
-- while `jsonb_typeof(value->'k')` is NULL when the key is absent — and a
-- CHECK that evaluates to NULL ADMITS the row, which is how `{"forzen":
-- true}` once slipped past. Both new keys test presence with `?` first.
-- The times are additionally REGEX-PINNED to a real 24-hour clock: the
-- same reasoning as the tenant timezone one screen up — `{"start":
-- "9pm"}` would parse to nothing and raise inside the send worker, at
-- the one moment nobody can afford it.
ALTER TABLE spine.send_policy DROP CONSTRAINT send_policy_value_is_typed;
ALTER TABLE spine.send_policy ADD CONSTRAINT send_policy_value_is_typed CHECK (
    (policy_key = 'global_send_freeze'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'frozen'
        AND jsonb_typeof(value->'frozen') = 'boolean')
    OR (policy_key = 'blast_radius_cap'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'cap'
        AND jsonb_typeof(value->'cap') = 'number')
    OR (policy_key = 'fallback_cascade_window'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric >= 0)
    OR (policy_key = 'quiet_hours'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'start' AND value ? 'end'
        AND jsonb_typeof(value->'start') = 'string'
        AND jsonb_typeof(value->'end') = 'string'
        AND value->>'start' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'
        AND value->>'end' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$')
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('fallback_cascade_window',
   '{"minutes": 15}', 1,
   'SEED AWAITING RATIFICATION (slate G) — the mechanism is real and '
   'witnessed; the NUMBER is the founder''s and nobody has ruled it',
   '2026-08-07'),
  ('quiet_hours',
   '{"start": "21:00", "end": "08:00"}', 1,
   'SEED AWAITING RATIFICATION (slate H) — the mechanism is real and '
   'witnessed; the WINDOW is the founder''s and nobody has ruled it. '
   'Evaluated in the TENANT''s timezone, which is Q-31',
   '2026-08-07');

ALTER TABLE spine.delivery_projections ADD COLUMN deferred_until timestamptz;

CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    mutable text[] := ARRAY['state', 'detail', 'receipt_ref',
                            'attempt_count', 'updated_at',
                            'first_fetched_at', 'fetch_count',
                            'deferred_until'];
BEGIN
    -- THE INVERSION (0073's, unchanged): the whole row minus the mutable
    -- keys must be identical. A column added next year is frozen the day
    -- it exists.
    IF (to_jsonb(NEW) - mutable) IS DISTINCT FROM (to_jsonb(OLD) - mutable)
    THEN
        RAISE EXCEPTION 'delivery %: who was messaged, on what channel, at '
            'what address, under which notice, and the capability token '
            'that addresses their page — all history, not fields. Only '
            'state (through the edge list), detail, the once-filled '
            'receipt, the fetch record, the deferral clock, and the '
            'mover''s bookkeeping may change', OLD.delivery_id;
    END IF;
    IF OLD.receipt_ref IS NOT NULL
       AND NEW.receipt_ref IS DISTINCT FROM OLD.receipt_ref THEN
        RAISE EXCEPTION 'delivery %: the provider receipt is what a '
            'carrier answer is matched against — it fills once and never '
            'moves', OLD.delivery_id;
    END IF;
    IF OLD.first_fetched_at IS NOT NULL
       AND NEW.first_fetched_at IS DISTINCT FROM OLD.first_fetched_at THEN
        RAISE EXCEPTION 'delivery %: the first fetch already happened at % '
            '— a later tap is counted, never re-dated', OLD.delivery_id,
            OLD.first_fetched_at;
    END IF;
    IF NEW.fetch_count < OLD.fetch_count THEN
        RAISE EXCEPTION 'delivery %: fetches are counted forward only',
            OLD.delivery_id;
    END IF;
    -- A DEFERRAL MAY BE LIFTED OR SHORTENED, NEVER LENGTHENED. Otherwise
    -- a loop that re-defers on every pass is an indefinite hold wearing a
    -- clock's clothes, and canon calls that what it is: "an indefinite
    -- visible hold is a drop with a dashboard entry".
    IF OLD.deferred_until IS NOT NULL AND NEW.deferred_until IS NOT NULL
       AND NEW.deferred_until > OLD.deferred_until THEN
        RAISE EXCEPTION 'delivery %: a deferral may be lifted or brought '
            'forward, never pushed back — a hold that can always be '
            'extended is a drop with a clock on it', OLD.delivery_id;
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

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0075', '(computed by the apply harness at apply time)');

COMMIT;
