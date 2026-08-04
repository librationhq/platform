-- 0051_the_map_assembled_across_relations.sql
--
-- A door built §5.5's forbidden where-will-this-person-be map THREE ways
-- against `0050`'s guard, with the gate green. The guard caught exactly
-- the one shape I had tried myself, which is the worst possible outcome:
-- **a green gate that certifies "no ad-hoc person-location query surface
-- exists anywhere in the system" while two ordinary CREATE VIEW
-- statements build one.** The next reviewer reads the label and stops
-- looking.
--
-- ── ① WHAT IT BUILT, AND WHY MY PREDICATE COULD NOT SEE IT ──────────
--
--   (a) two sibling views — `v_person(membership_id, member_ref)` and
--       `v_place(membership_id, entity_ref)` — joined on
--       `membership_id`. Neither relation carries BOTH columns, so a
--       predicate asking "does one relation depend on both?" trips on
--       neither half. **`membership_id` is the join key I handed out.**
--   (b) a view built ON those two views. `pg_depend` rows against
--       `spine.memberships`: **zero** — my query asked only for DIRECT
--       dependents, so a second hop was invisible by construction.
--   (c) a `SECURITY INVOKER` function. Not a relation at all, and the
--       harness's only function guard sweeps `SECURITY DEFINER`.
--
-- **THE FIX IS THE SHAPE, NOT THE THREE INSTANCES.** §5.5 says the only
-- lawful path is *the criteria engine's typed joins* — application code.
-- **So NO RELATION ANYWHERE MAY DEPEND ON THIS TABLE AT ALL**, in any
-- schema, at any depth, on any column. Not "not both columns"; not "not
-- directly". That law needs no list of shapes, and (a), (b) and (c)'s
-- relational half all fail it. The witness computes the TRANSITIVE
-- closure of `pg_depend` rather than one hop.
--
-- ── ② THE `as_of` REFUSAL DID NOT REFUSE WHAT ITS COMMENT CLAIMED ───
--
-- `0050` wrote `CHECK (as_of <= mirrored_at)` and a header arguing the
-- cost of refusing a fast source clock. **Both values are supplied by
-- the writer**, so `as_of = mirrored_at = '2099-01-01'` LANDED — the
-- door measured it. The constraint is an internal-consistency rule; the
-- invariant the prose states is `as_of <= now()`. A "STATED, WITH ITS
-- COST" passage argued the cost of a restraint that was not there.
-- Enforced now by a trigger (this repo's at-rest idiom, and unlike a
-- `CHECK (… <= now())` it survives a dump/restore honestly).
--
-- ── ③ THE CATALOG WITNESS COVERED ONE TYPE ─────────────────────────
--
-- `0050`'s header promised *"a schedule column cannot land later outside
-- the restraint"* and named `meeting_at` / `room_ref` as the cases it
-- stopped. The witness filtered `format_type(...) = 'text'`, so
-- `meeting_at timestamptz`, `schedule jsonb`, `room_id uuid`,
-- `room_ref varchar(64)` and `rooms text[]` ALL landed clean — **both of
-- the docstring's own examples among them** — and
-- `SELECT member_ref, meeting_at FROM spine.memberships` passed both
-- guards. My sabotage had picked the one type the filter covered. The
-- witness is type-blind now.
--
-- ── ④ "BITEMPORAL" NAMED A PROPERTY THE SCHEMA DID NOT HAVE ────────
--
-- No uniqueness: the same membership mirrored twice made two rows, and
-- **a duplicate double-counts a recipient** — the magnitude-anomaly
-- bands §5.5 sets (>5% / >25 members) are counted against exactly this
-- data, and a re-run batch is the ordinary case for an SIS mirror.
-- No supersession: "the SIS changed its mind" had no representation, so
-- a correction could only overwrite or delete — destroying the belief
-- history the word BITEMPORAL promises and making
-- `spine.impact_snapshots.memberships_digest` (sealed immutable at
-- `0006`) unreproducible after any correction.

BEGIN;

-- ④ the natural key. A mirror re-run is the ordinary case; it must be
-- idempotent, not additive.
ALTER TABLE spine.memberships
    ADD CONSTRAINT memberships_one_assertion_per_source_and_window
        UNIQUE (tenant_id, member_ref, entity_ref, relation, valid_from,
                source);

-- ④ belief history: a correction SUPERSEDES, it does not overwrite.
ALTER TABLE spine.memberships
    ADD COLUMN superseded_at timestamptz;

ALTER TABLE spine.memberships
    ADD CONSTRAINT memberships_superseded_at_is_a_real_world_clock
        CHECK (superseded_at IS NULL
               OR (superseded_at >= '2000-01-01Z'
                   AND superseded_at < '2100-01-01Z')),
    ADD CONSTRAINT memberships_supersession_follows_the_mirroring
        CHECK (superseded_at IS NULL OR superseded_at >= mirrored_at);

CREATE FUNCTION spine.a_mirrored_belief_is_not_rewritten()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'a mirrored membership is a recorded BELIEF and '
            'is not deletable: `impact_snapshots.memberships_digest` is '
            'sealed immutable, so deleting the rows it digested makes a '
            'sealed audience unreproducible. Supersede it instead';
    END IF;
    -- ② the source's own clock, checked against OURS.
    IF TG_OP = 'INSERT' AND NEW.as_of > now() THEN
        RAISE EXCEPTION 'a source cannot claim freshness from the '
            'future: as_of % is later than now(). Freshness is '
            '`now - as_of`, so this would make stale data look '
            'infinitely fresh and switch §5.5''s doubt-expansion OFF — '
            'the one direction that narrows an audience with nobody '
            'deciding to', NEW.as_of;
    END IF;
    IF TG_OP = 'UPDATE' THEN
        IF OLD.superseded_at IS NOT NULL THEN
            RAISE EXCEPTION 'this belief was already superseded and is '
                'closed';
        END IF;
        IF (NEW.membership_id, NEW.tenant_id, NEW.member_ref,
            NEW.entity_ref, NEW.relation, NEW.valid_from, NEW.valid_to,
            NEW.source, NEW.as_of, NEW.mirrored_at)
           IS DISTINCT FROM
           (OLD.membership_id, OLD.tenant_id, OLD.member_ref,
            OLD.entity_ref, OLD.relation, OLD.valid_from, OLD.valid_to,
            OLD.source, OLD.as_of, OLD.mirrored_at) THEN
            RAISE EXCEPTION 'a mirrored membership records WHAT A SOURCE '
                'SAID AND WHEN. Rewriting it in place destroys the '
                'belief history that makes a sealed audience '
                'reproducible — supersede it and mirror the correction '
                'as a new row';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER memberships_are_beliefs_not_scratch
    BEFORE INSERT OR UPDATE OR DELETE ON spine.memberships
    FOR EACH ROW EXECUTE FUNCTION spine.a_mirrored_belief_is_not_rewritten();
ALTER TABLE spine.memberships
    ENABLE ALWAYS TRIGGER memberships_are_beliefs_not_scratch;

COMMENT ON COLUMN spine.memberships.superseded_at IS
    'When a later mirroring replaced this belief. A correction is a NEW '
    'row plus a supersession stamp — never an in-place rewrite — because '
    '`impact_snapshots.memberships_digest` is sealed immutable and an '
    'audience must stay reproducible against what we BELIEVED at the '
    'time. §5.5''s doubt machinery (sync_degraded, freshness anomalies, '
    'the removals-freeze) is meaningless without that history.';

-- ② the migration's own claim, corrected where a DBA reads it.
COMMENT ON COLUMN spine.memberships.as_of IS
    'The SOURCE''s own currency stamp. Freshness is `now - as_of`, and '
    '§5.5 turns staleness into inclusion-bias, so a FUTURE as_of would '
    'make stale data look infinitely fresh and switch that bias off '
    'silently. 0050 enforced `as_of <= mirrored_at` and claimed that '
    'refused it — but BOTH values are writer-supplied, so a door landed '
    'as_of = mirrored_at = 2099. The real law is `as_of <= now()`, in '
    'the trigger above.';

-- ① the claim `0050` made about roles was FALSE and is corrected here
-- rather than left to be re-read as true.
COMMENT ON TABLE spine.memberships IS
    'The SIS mirror §5.5 resolves entities → PEOPLE through. BITEMPORAL '
    'AND NOW ACTUALLY SO: valid_from/valid_to is world-time, '
    'as_of/mirrored_at is belief-time, and superseded_at closes a belief '
    'without erasing it. **NO RELATION ANYWHERE MAY DEPEND ON THIS '
    'TABLE, AT ANY DEPTH, ON ANY COLUMN** — §5.5''s only lawful path is '
    'the criteria engine''s typed joins, which is application code, not '
    'a view. 0050 said "no role is granted anything on this table" and '
    'that was FALSE of a real deployment: the application role holds '
    'SELECT on every table in this schema, which is how the engine '
    'reads it. The honest law is that no PROJECTION exists and no human '
    'reaches it ad hoc; `pg_read_all_data` must never be conferred on a '
    'campus login. Meeting times/locations are still NOT modelled, by '
    'decision.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0051', '(computed by the apply harness at apply time)');

COMMIT;
