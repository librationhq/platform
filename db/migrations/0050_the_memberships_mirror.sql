-- 0050_the_memberships_mirror.sql — G-19 piece 1.
--
-- §5.5's criteria engine resolves entities → PEOPLE through memberships
-- valid in the impact window. This is that mirror, and it is the most
-- dangerous table in the system so far.
--
-- ── ① WHAT §5.5 ASKS FOR, AND WHAT IT REFUSES TO ASK FOR ────────────
--
-- *"membership relations from SIS adapters (residence, registration +
-- meeting times/locations, roles), each membership row carrying
-- **source + as-of freshness** (bitemporal: resolved
-- as-valid-in-the-impact-window)"*.
--
-- Two time axes, because one is a lie:
--   * VALID time (`valid_from`/`valid_to`) — when the membership is true
--     in the world. The engine resolves as-valid-in-the-window.
--   * ASSERTION time (`as_of` + `mirrored_at`) — when the SOURCE says
--     its answer was current, and when we wrote it down. **§5.5 makes
--     staleness its own doubt axis**: data stale past its freshness
--     threshold triggers inclusion-bias, and freshness is measurable
--     only if the row carries the source's own as-of.
--
-- **WHAT IS DELIBERATELY NOT MODELLED IN v1: meeting times/locations.**
-- §5.5 names them, and they are the gravest half of the
-- where-will-this-person-be map. The ruled scope line is *"criteria
-- engine v1 (deterministic, synthetic memberships incl. declared
-- dependencies)"*; a class-schedule model is a bigger thing than this
-- slice, and building a half of it would put a person's timetable in a
-- table before the guard that covers it was designed for timetables.
-- **Declared absent, not forgotten** — and
-- `test_THE_LOCATING_SET_COVERS_EVERY_COLUMN_THAT_COULD_LOCATE` asks the
-- CATALOG which text columns exist, so a schedule column cannot land
-- later outside the restraint.
--
-- ── ② THE ANTI-LOCATING GUARD, AND WHY ITS SHAPE DIFFERS FROM §5.4's ─
--
-- §5.5: *"residence + registration + meeting schedules are a
-- where-will-this-person-be map. Structurally: membership data is
-- queryable **only through the criteria engine's typed joins** (no
-- ad-hoc person-location query surface exists anywhere in the
-- system)"*.
--
-- `0048` learned the hard way that a law about persons stated over ONE
-- column gets applied to that column and not its sibling. **Here
-- NEITHER column locates anyone alone** — `member_ref` is a person,
-- `entity_ref` is a place — **the PAIR is the map.** So the law is:
--   * **no role a deployment creates may read either column** (there is
--     no console projection of this table and no reader role; the
--     criteria engine reaches it as the application), and
--   * **no view or rule anywhere may depend on BOTH**, asked of
--     `pg_depend` so an alias cannot hide it.
-- The residual is a DEPLOYMENT law, named rather than hidden:
-- PostgreSQL's `pg_read_all_data` holds table-level SELECT that no
-- schema can deny — **it must never be conferred on a campus login.**
--
-- ── ③ A SOURCE MAY NOT CLAIM FRESHNESS FROM THE FUTURE ──────────────
--
-- Freshness is `now - as_of`. An `as_of` later than the moment we
-- mirrored the row makes stale data look infinitely fresh and **silently
-- switches §5.5's doubt-expansion OFF** — the one direction that narrows
-- an audience with nobody deciding to. §5.5 forbids narrowing without an
-- operator act in every form, so this is refused at rest.
--
-- **INTERPRETIVE CHOICE, STATED, WITH ITS COST:** a source whose clock
-- runs ahead of ours is REFUSED at mirror time rather than tolerated
-- with a skew allowance. A tolerance would be a magic number nobody
-- ratified. The cost is real and belongs in the open: a campus SIS with
-- a fast clock fails to mirror, loudly, instead of quietly making stale
-- residence data look current. If the founder would rather absorb skew,
-- the allowance belongs HERE as a ratified value, not as a constant I
-- picked.

BEGIN;

CREATE TABLE spine.memberships (
    membership_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),

    -- THE PAIR THAT IS THE MAP. Neither locates anyone alone.
    member_ref    text NOT NULL,
    -- A plain ref, NOT a foreign key into `spine.graph_nodes` — the
    -- sibling `spine.declared_dependencies.target_ref` (0006) is the
    -- incumbent idiom and it is right: graph nodes are RELEASE-scoped,
    -- so an FK would orphan every membership the day a release is
    -- ratified. The engine resolves refs against the PINNED release at
    -- assessment time, which is what §5.5's B-6 cure already records in
    -- `spine.impact_snapshots.graph_release_ref`.
    entity_ref    text NOT NULL,

    relation      text NOT NULL,
    valid_from    timestamptz NOT NULL,
    valid_to      timestamptz,                     -- NULL = still true
    source        text NOT NULL,
    as_of         timestamptz NOT NULL,
    mirrored_at   timestamptz NOT NULL DEFAULT now(),

    -- §5.5 names the SIS relations. `meeting` is absent BY DECISION;
    -- see the header.
    CONSTRAINT memberships_relation_is_a_named_sis_relation
        CHECK (relation IN ('residence', 'registration', 'role')),

    CONSTRAINT memberships_member_ref_is_a_name
        CHECK (member_ref ~ '^[!-~]{1,64}$'),
    CONSTRAINT memberships_entity_ref_is_a_name
        CHECK (entity_ref ~ '^[!-~]{1,64}$'),
    CONSTRAINT memberships_source_is_a_name
        CHECK (source ~ '^[!-~]{1,64}$'),

    -- A closed window runs forward. An open one is the common case.
    CONSTRAINT memberships_validity_runs_forward
        CHECK (valid_to IS NULL OR valid_to > valid_from),

    -- ③ above: freshness cannot be claimed from the future.
    CONSTRAINT memberships_as_of_precedes_the_mirroring
        CHECK (as_of <= mirrored_at),

    CONSTRAINT memberships_valid_from_is_a_real_world_clock
        CHECK (valid_from >= '2000-01-01Z' AND valid_from < '2100-01-01Z'),
    CONSTRAINT memberships_valid_to_is_a_real_world_clock
        CHECK (valid_to IS NULL
               OR (valid_to >= '2000-01-01Z' AND valid_to < '2100-01-01Z')),
    CONSTRAINT memberships_as_of_is_a_real_world_clock
        CHECK (as_of >= '2000-01-01Z' AND as_of < '2100-01-01Z'),
    CONSTRAINT memberships_mirrored_at_is_a_real_world_clock
        CHECK (mirrored_at >= '2000-01-01Z' AND mirrored_at < '2100-01-01Z')
);

ALTER TABLE spine.memberships ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.memberships FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.memberships
    USING (tenant_id = spine.current_tenant());

-- **NO GRANT.** Deliberate and load-bearing: there is no console
-- projection of this table and no reader role, because §5.5 says the
-- only lawful path is the criteria engine's typed joins. The absence is
-- the mechanism, and `test_memberships` proves it over every role the
-- cluster has rather than over a list.

-- The engine's own access shape: resolve a card's entities to people,
-- as-valid-in-the-window. Indexed for the join the engine actually
-- makes, not for an ad-hoc person lookup.
CREATE INDEX memberships_by_entity_in_window
    ON spine.memberships (tenant_id, entity_ref, valid_from);

COMMENT ON TABLE spine.memberships IS
    'The SIS mirror §5.5 resolves entities → PEOPLE through. BITEMPORAL: '
    '`valid_from`/`valid_to` is when the membership is true in the '
    'world; `as_of`/`mirrored_at` is when the SOURCE claimed currency '
    'and when we wrote it — §5.5 makes staleness its own DOUBT AXIS, and '
    'freshness is measurable only from the row. **Meeting '
    'times/locations are NOT modelled in v1, by decision** (see 0050''s '
    'header): they are the gravest half of the where-will-this-person-be '
    'map. **No role is granted anything on this table** — the only '
    'lawful reader is the criteria engine''s typed joins, and the '
    'residual is a DEPLOYMENT law: `pg_read_all_data` must never be '
    'conferred on a campus login. (That sentence avoids the verb on '
    'purpose — L6 reads migration text and flags the token even inside '
    'a comment string, which is a tripwire being correctly '
    'conservative. Do not "improve" the wording back.)';

COMMENT ON COLUMN spine.memberships.as_of IS
    'The SOURCE''s own currency stamp — what the adapter says its answer '
    'was true as of. Freshness is `now - as_of`, and §5.5 turns staleness '
    'into inclusion-bias, so a future `as_of` would make stale data look '
    'infinitely fresh and switch that bias OFF silently. Refused at rest '
    'by `memberships_as_of_precedes_the_mirroring`.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0050', '(computed by the apply harness at apply time)');

COMMIT;
