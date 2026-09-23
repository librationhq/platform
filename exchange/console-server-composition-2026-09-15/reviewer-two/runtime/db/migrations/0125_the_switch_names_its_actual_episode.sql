-- 0125 CANDIDATE ONLY — 2026-09-14 causal standing attribution cure.
-- No legacy backfill: a matching historical row is not causal proof.
-- 0083/0093 sources and episode history remain unchanged. UUID identity,
-- not transaction-start timestamp or rewritten legacy sequence, binds the
-- current switch to its actual AFTER-trigger episode. No new role, grant,
-- SECURITY DEFINER function, RLS policy, or global action is introduced.
BEGIN;

ALTER TABLE spine.send_policy ADD COLUMN current_episode_id uuid
    REFERENCES spine.send_freeze_episodes(episode_id)
    DEFERRABLE INITIALLY DEFERRED;
ALTER TABLE spine.send_policy ADD CONSTRAINT only_freeze_policy_names_episode
    CHECK (policy_key = 'global_send_freeze' OR current_episode_id IS NULL);
ALTER TABLE spine.tenant_send_freeze ADD COLUMN current_episode_id uuid
    REFERENCES spine.send_freeze_episodes(episode_id)
    DEFERRABLE INITIALLY DEFERRED;

-- Replace the existing function, preserving all human, non-flip, arrival,
-- and ALWAYS trigger seats. The only additions are forced pointer identity
-- and its use/verification by the existing AFTER episode insertion.
CREATE OR REPLACE FUNCTION spine.a_freeze_names_its_human() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    actor text := nullif(current_setting('app.freeze_actor', true), '');
    why   text := nullif(current_setting('app.freeze_reason', true), '');
    moved boolean;
    recorded_id uuid;
BEGIN
    -- THE TRANSITION TEST, asked once, of whichever store this seat
    -- rides: the campus switch keeps `frozen` in a column, the
    -- platform's in one jsonb key. Branches rather than one `OR`
    -- expression because reading OLD under TG_OP = 'INSERT' is an error
    -- in plpgsql and SQL's OR is not required to short-circuit.
    IF TG_OP = 'INSERT' THEN
        -- AN ARRIVING ROW IS READ THE WAY THE FENCE READS ITS ABSENCE
        -- (the fourth door; see the header). The prior state of a store
        -- with no row is not "nothing" — it is whatever send.py's
        -- COALESCE says. So the campus row moved iff it arrives FROZEN.
        -- ("Landed" is still the AFTER seat's guarantee and not this
        -- line's claim — the ON CONFLICT lesson below the triggers —
        -- which is exactly why only that seat may trust this answer.)
        -- ONLY THE CAMPUS STORE REACHES THIS BRANCH, and that is a
        -- property now rather than a hope (the fifth door; see the
        -- header): the platform row's absence is unmanufacturable, so no
        -- INSERT can land on it, so no seat of this function on
        -- `spine.send_policy` fires for INSERT at all. Its arm here —
        -- which read the platform's absence as FROZEN — is deleted with
        -- the trigger that reached it.
        moved := NEW.frozen;
    ELSIF TG_TABLE_NAME = 'tenant_send_freeze' THEN
        moved := NEW.frozen IS DISTINCT FROM OLD.frozen;
    ELSE
        -- IS DISTINCT FROM, not <>, for 0068's own reason — a NULL test
        -- ADMITS what it was written to refuse.
        moved := NEW.value -> 'frozen' IS DISTINCT FROM OLD.value -> 'frozen';
    END IF;

    -- ── THE AFTER SEATS: THE EPISODE, after the row LANDS and only on a
    -- transition (see the header) — the same shape on both stores. One
    -- act is one episode, and a write that leaves the switch where it
    -- found it is not an act. On the campus row the names come off the
    -- ROW the BEFORE seat just stamped, so the row and its episode
    -- cannot name two different humans for one throw.
    IF TG_WHEN = 'AFTER' THEN
        -- AND THE ARRIVAL THAT MOVED NOTHING IS REFUSED **HERE** — the
        -- fifth door's second half, seated where the third door's lesson
        -- says it has to be. The refusal below (in the BEFORE seats)
        -- covers the UPDATE arm; putting the INSERT arm there too was
        -- MEASURED RED, and the reason is the one this migration has
        -- already written down twice: a BEFORE INSERT fires for a row
        -- that may never arrive, so `set_freeze`'s upsert LIFTING a live
        -- freeze — an INSERT of `false` that the conflict routes to the
        -- UPDATE path — was refused as a "non-act" before postgres ever
        -- looked for the conflict. Only a LANDED row can be judged, and
        -- an AFTER seat is the only one that sees one: `DO NOTHING`
        -- never reaches here, `DO UPDATE` reaches here as an UPDATE, and
        -- what is left is a row that really did arrive. An exception
        -- from an AFTER trigger takes the whole statement with it, so
        -- nothing lands and nothing is recorded.
        IF TG_OP = 'INSERT' AND NOT moved THEN
            RAISE EXCEPTION 'this switch is already where you are putting '
                'it: a freeze that moves nothing is not an act, and this '
                'write would have recorded no episode and discarded the '
                'reason you gave — a store with no row is not a store '
                'with no state, and the fence already reads a missing '
                'campus row as NOT FROZEN, so a first row seated OPEN '
                'moves nothing at all';
        END IF;
        -- the store is asked FIRST and the state second, because plpgsql
        -- evaluates an ELSIF whenever the IF above it was false: a
        -- `moved AND TG_TABLE_NAME = …` pair put `NEW.value` in front of
        -- a campus row that has no such column, and the campus's
        -- no-op writes died on it. (Measured, red, then fixed.)
        IF moved THEN
            IF TG_TABLE_NAME = 'tenant_send_freeze' THEN
                INSERT INTO spine.send_freeze_episodes
                    (episode_id, scope, tenant_id, action, actor_ref, reason)
                VALUES (NEW.current_episode_id, 'tenant', NEW.tenant_id,
                        CASE WHEN NEW.frozen THEN 'frozen'
                             ELSE 'unfrozen' END,
                        NEW.thrown_by, NEW.reason)
                RETURNING episode_id INTO recorded_id;
            -- the guard that used to sit in the BEFORE seat, kept where it
            -- now belongs: it is what the episode's `action` is computed
            -- off. 0068's CHECK has already passed by the time an AFTER
            -- trigger runs, so this is unreachable today — it is the belt
            -- for the day that CHECK stops covering this key, and it costs
            -- one comparison. (`= 'boolean'` is NULL when the key is
            -- absent, which takes NO branch: a shape we cannot read is
            -- never recorded as a freeze.)
            ELSIF jsonb_typeof(NEW.value -> 'frozen') = 'boolean' THEN
                INSERT INTO spine.send_freeze_episodes
                    (episode_id, scope, tenant_id, action, actor_ref, reason)
                VALUES (NEW.current_episode_id, 'global', NULL,
                        CASE WHEN (NEW.value->>'frozen')::boolean
                             THEN 'frozen' ELSE 'unfrozen' END, actor, why)
                RETURNING episode_id INTO recorded_id;
            END IF;
            IF recorded_id IS NULL OR recorded_id IS DISTINCT FROM NEW.current_episode_id THEN
                RAISE EXCEPTION 'the switch must name the actual freeze episode it recorded';
            END IF;
        END IF;
        RETURN NULL;  -- an AFTER row trigger's return value is ignored
    END IF;

    -- ── THE BEFORE SEATS: REFUSAL (and, on the campus row, the stamp).
    IF actor IS NULL OR why IS NULL THEN
        RAISE EXCEPTION 'the gravest switch is never anonymous: a freeze '
            'moves only with app.freeze_actor and app.freeze_reason set '
            '(packages/spine/notify/freeze.py sets both, LOCAL to its own '
            'transaction) — a bare-SQL flip names no human';
    END IF;
    -- AND THE SECOND REFUSAL, BOTH STORES: a write that moves nothing is
    -- not an act, so it does not get to happen. The cut before this one
    -- passed such a write over — the episode was skipped and the campus
    -- row held its old `thrown_by` from OLD — which kept the record
    -- honest and threw a NAMED HUMAN'S WORDS AWAY IN SILENCE: they
    -- declared an actor and a reason, the switch did not move, and
    -- nothing anywhere said so. UPDATE only in THIS seat, and since the
    -- fifth door that is a division of labour rather than a gap: the
    -- INSERT arm's non-flip is refused in the AFTER seat above, because
    -- a BEFORE INSERT fires for rows that never arrive and refusing them
    -- here refuses lawful lifts. Here it stays for a reason of its own —
    -- refusing an UPDATE BEFORE it lands is what keeps 0068's version
    -- bump from moving under a write that never happened. The anonymity
    -- refusal above comes first, because a write that names nobody is
    -- refused for that before it is told what its words would have said.
    IF TG_OP = 'UPDATE' AND NOT moved THEN
        RAISE EXCEPTION 'this switch is already where you are putting it: '
            'a freeze that moves nothing is not an act, and this write '
            'would have recorded no episode and discarded the reason you '
            'gave — read the state first and write only what moves it';
    END IF;
    IF TG_TABLE_NAME = 'tenant_send_freeze' THEN
        -- the ruling's named mechanism on the row itself — ASSIGNED, not
        -- coalesced. `coalesce(NEW.thrown_by, actor)` let a writer state
        -- one human on the row while the GUCs named another on the
        -- episode, and two names for one act is the defect this
        -- migration exists to close. The declared human wins; a writer
        -- who disagrees with it is refused a way to say so. Unconditional
        -- now, and it is the refusal above that makes it safe: past that
        -- line every write here MOVED the switch, arrivals included.
        NEW.thrown_by := actor;
        NEW.reason := why;
    END IF;
    -- A real transition owns this identity. Caller-supplied pointers are
    -- never adopted; UPSERT's landed UPDATE gets its own fresh identity.
    IF moved THEN
        NEW.current_episode_id := pg_catalog.gen_random_uuid();
    END IF;
    RETURN NEW;
END $$;

INSERT INTO spine.schema_migrations(version,file_sha256)
VALUES ('0125','(computed by the apply harness at apply time)');
COMMIT;
