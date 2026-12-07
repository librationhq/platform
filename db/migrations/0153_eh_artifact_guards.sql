-- 0153_eh_artifact_guards.sql — issue #2177: close the actor-binding,
-- staging-provenance, and uniqueness gap left by 0127 on the governed
-- emergency handoff artifact literals (`emergency_handoff.artifact_ratified`
-- and `emergency_handoff.artifact_revoked`).
--
-- WHAT THIS ADDS, expand-only (zero weakenings, zero drops, zero grants):
--   (1) Per-literal partial unique indexes on both `spine.event_staging` and
--       `spine.events` over `(tenant_id, (payload->>'artifact_id'))` and
--       `(tenant_id, (payload->>'request_id'))`. Separate indexes per literal
--       preserve artifact replacement (where 0127's `eh_artifact_record`
--       lawfully shares one `request_id` between the new ratification and
--       the auto-revocation of `replaces_artifact_id`) while eliminating the
--       1-row duplicate `eh_artifact_proof` DoS on both tables.
--   (2) `spine.eh_artifact_staging_guard()` (`SECURITY INVOKER`, pinned
--       `SET search_path = pg_catalog, spine, pg_temp`), attached BEFORE INSERT as
--       `zz_eh_artifact_staging_guard` (`ENABLE ALWAYS TRIGGER`) on
--       `spine.event_staging`. Running after 0127's `eh_staging_guard`, it
--       binds the staged payload including `_actor` byte-for-byte to the
--       authoritative row in `spine.emergency_handoff_artifacts` (and
--       `spine.emergency_handoff_revocations` for revocations).
--   (3) `spine.eh_artifact_event_guard()` (`SECURITY INVOKER`, pinned
--       `SET search_path = pg_catalog, spine, pg_temp`), attached AFTER INSERT as
--       `eh_artifact_event_guard` (`ENABLE ALWAYS TRIGGER`) on `spine.events`.
--       Running after `card_scope`, `eh_artifact_event_shape`, and the unique
--       indexes, it enforces `actor_type`, `actor_ref`, exact body equality,
--       and exact staged-row provenance in `spine.event_staging`.

BEGIN;

-- (1) Race-free per-literal uniqueness on staging and sealed events.
CREATE UNIQUE INDEX eh_staging_artifact_ratified_once
    ON spine.event_staging (tenant_id, (payload->>'artifact_id'))
    WHERE literal = 'emergency_handoff.artifact_ratified';

CREATE UNIQUE INDEX eh_staging_artifact_ratified_request_once
    ON spine.event_staging (tenant_id, (payload->>'request_id'))
    WHERE literal = 'emergency_handoff.artifact_ratified';

CREATE UNIQUE INDEX eh_staging_artifact_revoked_once
    ON spine.event_staging (tenant_id, (payload->>'artifact_id'))
    WHERE literal = 'emergency_handoff.artifact_revoked';

CREATE UNIQUE INDEX eh_staging_artifact_revoked_request_once
    ON spine.event_staging (tenant_id, (payload->>'request_id'))
    WHERE literal = 'emergency_handoff.artifact_revoked';

CREATE UNIQUE INDEX eh_events_artifact_ratified_once
    ON spine.events (tenant_id, (payload->>'artifact_id'))
    WHERE literal = 'emergency_handoff.artifact_ratified';

CREATE UNIQUE INDEX eh_events_artifact_ratified_request_once
    ON spine.events (tenant_id, (payload->>'request_id'))
    WHERE literal = 'emergency_handoff.artifact_ratified';

CREATE UNIQUE INDEX eh_events_artifact_revoked_once
    ON spine.events (tenant_id, (payload->>'artifact_id'))
    WHERE literal = 'emergency_handoff.artifact_revoked';

CREATE UNIQUE INDEX eh_events_artifact_revoked_request_once
    ON spine.events (tenant_id, (payload->>'request_id'))
    WHERE literal = 'emergency_handoff.artifact_revoked';

-- (2) Staging guard binding full payload and _actor to authoritative rows.
CREATE FUNCTION spine.eh_artifact_staging_guard()
RETURNS trigger
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = pg_catalog, spine, pg_temp
AS $$
DECLARE
    a spine.emergency_handoff_artifacts;
    r spine.emergency_handoff_revocations;
    actor_kind pg_catalog.text;
    expected_payload pg_catalog.jsonb;
BEGIN
    IF NEW.literal NOT IN (
        'emergency_handoff.artifact_ratified',
        'emergency_handoff.artifact_revoked'
    ) THEN
        RETURN NEW;
    END IF;

    IF NEW.card_id IS NOT NULL
       OR NEW.payload IS NULL
       OR pg_catalog.jsonb_typeof(NEW.payload) <> 'object'
       OR coalesce(
           NEW.payload->>'artifact_id'
           OPERATOR(pg_catalog.~) '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
           false
       ) IS DISTINCT FROM true
    THEN
        PERFORM spine.eh_refuse('eh_artifact_staging_guard');
    END IF;

    a := (
        SELECT x
        FROM spine.emergency_handoff_artifacts x
        WHERE x.tenant_id = NEW.tenant_id
          AND x.artifact_id = (NEW.payload->>'artifact_id')::pg_catalog.uuid
    );

    actor_kind := a.ratification_proof->'_actor'->>'type';
    IF a.artifact_id IS NULL
       OR actor_kind IS NULL
       OR a.ratification_proof->'_actor'->>'ref' IS DISTINCT FROM a.ratified_by
    THEN
        PERFORM spine.eh_refuse('eh_artifact_staging_guard');
    END IF;

    IF NEW.literal = 'emergency_handoff.artifact_ratified' THEN
        IF NEW.payload::pg_catalog.text IS DISTINCT FROM a.ratification_proof::pg_catalog.text THEN
            PERFORM spine.eh_refuse('eh_artifact_staging_guard');
        END IF;
        RETURN NEW;
    END IF;

    r := (
        SELECT x
        FROM spine.emergency_handoff_revocations x
        WHERE x.tenant_id = NEW.tenant_id
          AND x.artifact_id = a.artifact_id
    );

    IF r.artifact_id IS NULL THEN
        PERFORM spine.eh_refuse('eh_artifact_staging_guard');
    END IF;

    expected_payload := pg_catalog.jsonb_build_object(
        'schema', 'emergency-handoff/v1',
        'scope', 'tenant',
        'simulation', true,
        'artifact_id', a.artifact_id,
        'request_id', r.request_id,
        'artifact_sha256', a.artifact_sha256,
        'replacement_artifact_id', r.replacement_artifact_id,
        'revoked_at', spine.eh_time(r.revoked_at),
        'reason', r.reason,
        '_actor', pg_catalog.jsonb_build_object(
            'type', actor_kind,
            'ref', r.revoked_by
        )
    );

    IF NEW.payload::pg_catalog.text IS DISTINCT FROM expected_payload::pg_catalog.text THEN
        PERFORM spine.eh_refuse('eh_artifact_staging_guard');
    END IF;

    RETURN NEW;
END $$;

CREATE TRIGGER zz_eh_artifact_staging_guard
    BEFORE INSERT ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.eh_artifact_staging_guard();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER zz_eh_artifact_staging_guard;

-- (3) Sealed-event guard binding actor_type, actor_ref, payload, and staging.
CREATE FUNCTION spine.eh_artifact_event_guard()
RETURNS trigger
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = pg_catalog, spine, pg_temp
AS $$
DECLARE
    a spine.emergency_handoff_artifacts;
    r spine.emergency_handoff_revocations;
    actor_kind pg_catalog.text;
    expected_body pg_catalog.jsonb;
    expected_staged pg_catalog.jsonb;
BEGIN
    IF NEW.literal NOT IN (
        'emergency_handoff.artifact_ratified',
        'emergency_handoff.artifact_revoked'
    ) THEN
        RETURN NULL;
    END IF;

    IF NEW.card_id IS NOT NULL
       OR NEW.payload IS NULL
       OR pg_catalog.jsonb_typeof(NEW.payload) <> 'object'
       OR coalesce(
           NEW.payload->>'artifact_id'
           OPERATOR(pg_catalog.~) '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$',
           false
       ) IS DISTINCT FROM true
    THEN
        PERFORM spine.eh_refuse('eh_artifact_event_guard');
    END IF;

    a := (
        SELECT x
        FROM spine.emergency_handoff_artifacts x
        WHERE x.tenant_id = NEW.tenant_id
          AND x.artifact_id = (NEW.payload->>'artifact_id')::pg_catalog.uuid
    );

    actor_kind := a.ratification_proof->'_actor'->>'type';
    IF a.artifact_id IS NULL
       OR actor_kind IS NULL
       OR a.ratification_proof->'_actor'->>'ref' IS DISTINCT FROM a.ratified_by
    THEN
        PERFORM spine.eh_refuse('eh_artifact_event_guard');
    END IF;

    IF NEW.literal = 'emergency_handoff.artifact_ratified' THEN
        expected_body := a.ratification_proof - '_actor';
        expected_staged := a.ratification_proof;
        IF NEW.actor_type IS DISTINCT FROM actor_kind
           OR NEW.actor_ref IS DISTINCT FROM a.ratified_by
           OR NEW.payload::pg_catalog.text IS DISTINCT FROM expected_body::pg_catalog.text
        THEN
            PERFORM spine.eh_refuse('eh_artifact_event_guard');
        END IF;
    ELSE
        r := (
            SELECT x
            FROM spine.emergency_handoff_revocations x
            WHERE x.tenant_id = NEW.tenant_id
              AND x.artifact_id = a.artifact_id
        );
        IF r.artifact_id IS NULL THEN
            PERFORM spine.eh_refuse('eh_artifact_event_guard');
        END IF;
        expected_body := pg_catalog.jsonb_build_object(
            'schema', 'emergency-handoff/v1',
            'scope', 'tenant',
            'simulation', true,
            'artifact_id', a.artifact_id,
            'request_id', r.request_id,
            'artifact_sha256', a.artifact_sha256,
            'replacement_artifact_id', r.replacement_artifact_id,
            'revoked_at', spine.eh_time(r.revoked_at),
            'reason', r.reason
        );
        expected_staged := expected_body || pg_catalog.jsonb_build_object(
            '_actor', pg_catalog.jsonb_build_object(
                'type', actor_kind,
                'ref', r.revoked_by
            )
        );
        IF NEW.actor_type IS DISTINCT FROM actor_kind
           OR NEW.actor_ref IS DISTINCT FROM r.revoked_by
           OR NEW.payload::pg_catalog.text IS DISTINCT FROM expected_body::pg_catalog.text
        THEN
            PERFORM spine.eh_refuse('eh_artifact_event_guard');
        END IF;
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM spine.event_staging s
        WHERE s.tenant_id = NEW.tenant_id
          AND s.card_id IS NULL
          AND s.literal = NEW.literal
          AND s.payload::pg_catalog.text IS NOT DISTINCT FROM expected_staged::pg_catalog.text
    ) THEN
        PERFORM spine.eh_refuse('eh_artifact_event_guard');
    END IF;

    RETURN NULL;
END $$;

CREATE TRIGGER eh_artifact_event_guard
    AFTER INSERT ON spine.events
    FOR EACH ROW EXECUTE FUNCTION spine.eh_artifact_event_guard();
ALTER TABLE spine.events
    ENABLE ALWAYS TRIGGER eh_artifact_event_guard;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
