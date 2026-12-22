-- 0162_guard_six_untriggered_tenant_tables.sql — issue #2338.
--
-- WHAT THIS CLOSES, EXPAND-ONLY:
-- Six active tenant tables (`spine.ai_prose`, `spine.report_media`,
-- `spine.intake_overflow`, `spine.oncall_contacts`,
-- `spine.workorder_projections`, `spine.workorder_create_leases`) sat under
-- `0116`'s blanket `GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA
-- spine TO spine_app` with ZERO database triggers enforcing their row
-- invariants, state machines, or identity immutability.
--
-- This migration installs `ENABLE ALWAYS` triggers across all six tables —
-- fourteen triggers total — backed by eight `SECURITY INVOKER` PL/pgSQL
-- functions pinned to `SET search_path = pg_catalog, pg_temp`:
--
--   1. `spine.ai_prose`:
--      - AFTER INSERT (`ai_prose_after_insert_guard`, lowercase so it fires
--        after `RI_ConstraintTrigger_c_*` and sees wCTE-inserted rows with no
--        `NOT EXISTS` escape hatch): enforces `prose` is a jsonb object,
--        `created_at` is finite, and `(NEW.card_id, NEW.person_ref)` matches
--        every resolved ancestor report `(rp.card_id, rp.reporter_ref)` named
--        in the parent `spine.ai_runs.source_refs` (at least one, with no
--        distinct-slice ancestor report; preserving 0030/0124 cross-card
--        ancestry while preventing card/person detachment and multi-slice
--        erasure bypass).
--      - BEFORE UPDATE OR DELETE (`ai_prose_guard`): freezes `(run_id,
--        tenant_id, card_id, person_ref, created_at)`; permits updating
--        `prose` ONLY to `'{}'::jsonb` (one-way erasure matching
--        `envelope.shred_envelope`, including idempotent slice re-shredding,
--        while blocking rewrites and resurrection); non-superuser DELETE
--        refused; superuser DELETE permitted per `db/field_purposes.toml`
--        `retention_basis` (`member_record_redacted_on_deletion`).
--      - BEFORE TRUNCATE (`ai_prose_no_truncate`): refused unconditionally.
--
--   2. `spine.report_media`:
--      - AFTER INSERT (`report_media_after_insert_guard`, lowercase so it
--        fires after `RI_ConstraintTrigger_c_*`, keeping orphan FK refusals
--        named `report_media_tenant_report_fkey` while eliminating any
--        `BEFORE INSERT` wCTE visibility escape hatch): enforces
--        `scan_state = 'pending'`, visible `content_ref`
--        (`spine.is_visible_text`), 32-byte `commitment`, and finite
--        `created_at`.
--      - BEFORE UPDATE OR DELETE (`report_media_guard`): freezes `(media_id,
--        tenant_id, report_id, content_ref, commitment, created_at)`; permits
--        `scan_state` to move once from `'pending'` to `'cleared'` or
--        `'quarantined'`; non-superuser DELETE refused; superuser DELETE
--        permitted per `db/field_purposes.toml` `retention_basis`
--        (`member_record_redacted_on_deletion`).
--      - BEFORE TRUNCATE (`report_media_no_truncate`): refused
--        unconditionally for every non-superuser role and whenever row
--        security is active or any `spine.report_media` row exists
--        (preserving `TRUNCATE spine.reports CASCADE` on an empty table per
--        0128's precedent while ensuring zero media rows can ever be
--        truncated, including under replica mode).
--
--   3. `spine.intake_overflow`:
--      - INSERT: `payload` is a jsonb object (and `_w6_3_shield`, if present,
--        is a jsonb object); `enqueued_at`, `not_before`, and `drained_at`
--        (when non-null) are finite; non-superuser roles cannot insert
--        pre-drained rows (`drained_at IS NOT NULL`).
--      - UPDATE (all roles): freezes `(overflow_id, tenant_id, priority)`,
--        enforces jsonb-object `payload` and finite clocks, and forbids
--        un-stamping `drained_at` (`OLD.drained_at IS NOT NULL` -> NULL).
--      - UPDATE (all non-superuser roles, including `spine_app`): also
--        freezes `enqueued_at` and `not_before`, locks drained rows against
--        any further update; on an active row (`NEW.drained_at IS NULL`),
--        permits attaching the `_w6_3_shield` JSON object key ONCE (write-
--        once, refusing overwrite when `OLD.payload` already carries
--        `_w6_3_shield`, while keeping all other keys/values byte-identical);
--        on drain (`NEW.drained_at IS NOT NULL`), forbids retaining
--        `_w6_3_shield` and restricts `payload` to exact top-level key
--        scrubbing (every surviving key must exist in `OLD.payload` with an
--        identical JSONB value).
--      - DELETE / TRUNCATE: refused for all non-superuser roles (while
--        maintenance/superuser cleanup remains outside schema guards).
--
--   4. `spine.oncall_contacts`:
--      - INSERT / UPDATE: enforces printable non-space ASCII `contact_ref`
--        (`^[!-~]{1,64}$`) and finite `created_at`; UPDATE freezes
--        `(tenant_id, channel, created_at)` while permitting lawful
--        `contact_ref` rotation via `oncall_roster`.
--      - TRUNCATE: refused unconditionally.
--      - DELETE: refused for all non-superuser roles.
--
--   5. `spine.workorder_projections`:
--      - INSERT: refuses direct `'closed'` insert, refuses `'draft'` or
--        `'push_failed'` with `external_ref IS NOT NULL`, requires visible
--        `idempotency_key` (and visible `external_ref` when set), requires
--        `external_ref IS NOT NULL` when `state IN ('linked',
--        'status_synced', 'sync_degraded')`, finite `created_at` /
--        `updated_at`, `updated_at >= created_at`.
--      - UPDATE: freezes `(projection_id, tenant_id, card_id,
--        idempotency_key, created_at)`, locks terminal `state = 'closed'`,
--        enforces legal forward/recovery state transitions (refusing
--        regressions such as `status_synced -> pushed` or `* -> draft`),
--        refuses `'draft'` or `'push_failed'` carrying any `external_ref` and
--        refuses binding a new `external_ref` on transition to `'closed'`,
--        freezes `external_ref` once bound,
--        requires visible `external_ref IS NOT NULL` for `'linked'`,
--        `'status_synced'`, and `'sync_degraded'`, and enforces finite
--        monotonic `updated_at >= OLD.updated_at`.
--      - TRUNCATE: refused unconditionally.
--      - DELETE: non-superuser DELETE refused; superuser DELETE permitted per
--        `db/field_purposes.toml` `retention_basis` (`case_lifecycle`).
--
--   6. `spine.workorder_create_leases`:
--      - INSERT: visible `claimed_by`, finite `claimed_at` and `expires_at`,
--        `expires_at > claimed_at`, `expires_at <= claimed_at + 1 day`,
--        `claimed_at <= now() + 5 minutes`; non-superuser roles cannot
--        insert pre-expired leases (`expires_at <= now()`).
--      - UPDATE: freezes `(tenant_id, card_id)`, enforces visible
--        `claimed_by`, finite timestamps, `expires_at > claimed_at`,
--        `expires_at <= claimed_at + 1 day`, `claimed_at <= now() + 5
--        minutes`; while active (`OLD.expires_at > now()`), freezes
--        `claimed_by` and `claimed_at` and forbids shortening `expires_at`;
--        once expired (`OLD.expires_at <= now()`), permits any claimant
--        (including `OLD.claimed_by`) to re-acquire with
--        `NEW.claimed_at >= OLD.expires_at` and (for non-superusers)
--        `NEW.expires_at > now()`.
--      - TRUNCATE: refused unconditionally.
--      - DELETE: non-superuser DELETE refused; superuser DELETE permitted per
--        `db/field_purposes.toml` `retention_basis` (`ephemeral_operational`).
--
-- No table, column, constraint, policy, view, or grant is dropped, replaced,
-- or widened.

BEGIN;

-- ── 1. spine.ai_prose ──────────────────────────────────────────────────────
CREATE FUNCTION spine.guard_ai_prose_insert() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF NEW.prose IS NULL OR pg_catalog.jsonb_typeof(NEW.prose) <> 'object' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.ai_prose.prose must be a jsonb object';
    END IF;
    IF NEW.created_at IS NULL OR NOT pg_catalog.isfinite(NEW.created_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.ai_prose.created_at must be finite';
    END IF;
    -- Runs AFTER INSERT (after RI_ConstraintTrigger_c_*), so both parent
    -- spine.ai_runs and any wCTE-inserted spine.reports rows are visible
    -- with zero NOT EXISTS escape hatch.
    IF NOT EXISTS (
        SELECT 1
        FROM spine.ai_runs a
        WHERE a.tenant_id = NEW.tenant_id
          AND a.run_id = NEW.run_id
          AND pg_catalog.jsonb_typeof(a.source_refs) = 'array'
          AND EXISTS (
              SELECT 1
              FROM pg_catalog.jsonb_array_elements_text(a.source_refs) AS r(ref)
              JOIN spine.reports rp
                ON rp.tenant_id = a.tenant_id
               AND rp.report_id = spine.try_uuid(
                       CASE WHEN r.ref LIKE 'report:%'
                            THEN pg_catalog.substr(r.ref, 8) END)
              WHERE rp.card_id = NEW.card_id
                AND rp.reporter_ref IS NOT DISTINCT FROM NEW.person_ref
          )
          AND NOT EXISTS (
              SELECT 1
              FROM pg_catalog.jsonb_array_elements_text(a.source_refs) AS r(ref)
              JOIN spine.reports rp
                ON rp.tenant_id = a.tenant_id
               AND rp.report_id = spine.try_uuid(
                       CASE WHEN r.ref LIKE 'report:%'
                            THEN pg_catalog.substr(r.ref, 8) END)
              WHERE rp.card_id IS DISTINCT FROM NEW.card_id
                 OR rp.reporter_ref IS DISTINCT FROM NEW.person_ref
          )
    ) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.ai_prose (card_id, person_ref) must match every resolved ancestor report in ai_runs.source_refs';
    END IF;
    RETURN NULL;
END $$;

CREATE FUNCTION spine.guard_ai_prose() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    is_super boolean;
BEGIN
    IF TG_OP = 'TRUNCATE' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.ai_prose rows are never truncated (issue #2338)';
    END IF;

    IF TG_OP = 'DELETE' THEN
        is_super := COALESCE(
            (SELECT r.rolsuper
             FROM pg_catalog.pg_roles AS r
             WHERE r.rolname = CURRENT_USER),
            false
        );
        IF NOT is_super THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': non-superuser roles may not delete spine.ai_prose rows (issue #2338)';
        END IF;
        RETURN OLD;
    END IF;

    -- UPDATE: identity columns are frozen; prose may only be erased to '{}'.
    IF NEW.run_id IS DISTINCT FROM OLD.run_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.card_id IS DISTINCT FROM OLD.card_id
       OR NEW.person_ref IS DISTINCT FROM OLD.person_ref
       OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.ai_prose identity columns are immutable';
    END IF;
    IF NEW.prose IS NULL
       OR pg_catalog.jsonb_typeof(NEW.prose) <> 'object'
       OR NEW.prose IS DISTINCT FROM '{}'::pg_catalog.jsonb THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.ai_prose.prose may only be scrubbed to empty object on erasure';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER ai_prose_after_insert_guard
    AFTER INSERT ON spine.ai_prose
    FOR EACH ROW EXECUTE FUNCTION spine.guard_ai_prose_insert();
ALTER TABLE spine.ai_prose
    ENABLE ALWAYS TRIGGER ai_prose_after_insert_guard;

CREATE TRIGGER ai_prose_guard
    BEFORE UPDATE OR DELETE ON spine.ai_prose
    FOR EACH ROW EXECUTE FUNCTION spine.guard_ai_prose();
ALTER TABLE spine.ai_prose
    ENABLE ALWAYS TRIGGER ai_prose_guard;

CREATE TRIGGER ai_prose_no_truncate
    BEFORE TRUNCATE ON spine.ai_prose
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_ai_prose();
ALTER TABLE spine.ai_prose
    ENABLE ALWAYS TRIGGER ai_prose_no_truncate;

-- ── 2. spine.report_media ──────────────────────────────────────────────────
CREATE FUNCTION spine.guard_report_media_insert() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    -- Runs AFTER INSERT (after RI_ConstraintTrigger_c_*), so orphan report_id
    -- inserts still fail with report_media_tenant_report_fkey while wCTE
    -- inserts have zero visibility escape hatch.
    IF NEW.scan_state IS DISTINCT FROM 'pending'::pg_catalog.text THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.report_media rows must enter in scan_state pending';
    END IF;
    IF NEW.content_ref IS NULL OR NOT spine.is_visible_text(NEW.content_ref) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.report_media.content_ref must be visible text';
    END IF;
    IF NEW.commitment IS NULL OR pg_catalog.octet_length(NEW.commitment) <> 32 THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.report_media.commitment must be 32 bytes';
    END IF;
    IF NEW.created_at IS NULL OR NOT pg_catalog.isfinite(NEW.created_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.report_media.created_at must be finite';
    END IF;
    RETURN NULL;
END $$;

CREATE FUNCTION spine.guard_report_media() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    is_super boolean;
BEGIN
    IF TG_OP = 'DELETE' THEN
        is_super := COALESCE(
            (SELECT r.rolsuper
             FROM pg_catalog.pg_roles AS r
             WHERE r.rolname = CURRENT_USER),
            false
        );
        IF NOT is_super THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': non-superuser roles may not delete spine.report_media rows (issue #2338)';
        END IF;
        RETURN OLD;
    END IF;

    IF TG_OP = 'TRUNCATE' THEN
        is_super := COALESCE(
            (SELECT r.rolsuper
             FROM pg_catalog.pg_roles AS r
             WHERE r.rolname = CURRENT_USER),
            false
        );
        IF NOT is_super
           OR pg_catalog.row_security_active('spine.report_media'::pg_catalog.regclass)
           OR EXISTS (SELECT 1 FROM spine.report_media) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.report_media rows are never truncated (issue #2338)';
        END IF;
        RETURN NULL;
    END IF;

    -- UPDATE: every column except scan_state is frozen; scan_state is one-way.
    IF NEW.media_id IS DISTINCT FROM OLD.media_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.report_id IS DISTINCT FROM OLD.report_id
       OR NEW.content_ref IS DISTINCT FROM OLD.content_ref
       OR NEW.commitment IS DISTINCT FROM OLD.commitment
       OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.report_media identity and commitment columns are immutable';
    END IF;
    IF NOT (OLD.scan_state = 'pending' AND NEW.scan_state IN ('cleared', 'quarantined')) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.report_media.scan_state may transition once from pending to cleared or quarantined';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER report_media_after_insert_guard
    AFTER INSERT ON spine.report_media
    FOR EACH ROW EXECUTE FUNCTION spine.guard_report_media_insert();
ALTER TABLE spine.report_media
    ENABLE ALWAYS TRIGGER report_media_after_insert_guard;

CREATE TRIGGER report_media_guard
    BEFORE UPDATE OR DELETE ON spine.report_media
    FOR EACH ROW EXECUTE FUNCTION spine.guard_report_media();
ALTER TABLE spine.report_media
    ENABLE ALWAYS TRIGGER report_media_guard;

CREATE TRIGGER report_media_no_truncate
    BEFORE TRUNCATE ON spine.report_media
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_report_media();
ALTER TABLE spine.report_media
    ENABLE ALWAYS TRIGGER report_media_no_truncate;

-- ── 3. spine.intake_overflow ───────────────────────────────────────────────
CREATE FUNCTION spine.guard_intake_overflow() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    is_super boolean;
BEGIN
    is_super := COALESCE(
        (SELECT r.rolsuper
         FROM pg_catalog.pg_roles AS r
         WHERE r.rolname = CURRENT_USER),
        false
    );

    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        IF NOT is_super THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': non-superuser roles may not delete or truncate spine.intake_overflow (issue #2338)';
        END IF;
        IF TG_OP = 'DELETE' THEN
            RETURN OLD;
        END IF;
        RETURN NULL;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF NEW.payload IS NULL OR pg_catalog.jsonb_typeof(NEW.payload) <> 'object' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.intake_overflow.payload must be a jsonb object';
        END IF;
        IF (NEW.payload OPERATOR(pg_catalog.?) '_w6_3_shield'::pg_catalog.text)
           AND pg_catalog.jsonb_typeof(NEW.payload OPERATOR(pg_catalog.->) '_w6_3_shield'::pg_catalog.text) <> 'object' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.intake_overflow.payload._w6_3_shield must be a jsonb object';
        END IF;
        IF NEW.enqueued_at IS NULL OR NOT pg_catalog.isfinite(NEW.enqueued_at) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.intake_overflow.enqueued_at must be finite';
        END IF;
        IF NEW.not_before IS NOT NULL AND NOT pg_catalog.isfinite(NEW.not_before) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.intake_overflow.not_before must be finite';
        END IF;
        IF NEW.drained_at IS NOT NULL AND NOT pg_catalog.isfinite(NEW.drained_at) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.intake_overflow.drained_at must be finite';
        END IF;
        IF NOT is_super AND NEW.drained_at IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': non-superuser roles may not insert pre-drained spine.intake_overflow rows';
        END IF;
        RETURN NEW;
    END IF;

    -- UPDATE: unconditional invariants across every role.
    IF NEW.overflow_id IS DISTINCT FROM OLD.overflow_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.priority IS DISTINCT FROM OLD.priority THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.intake_overflow identity and priority columns are immutable';
    END IF;
    IF NEW.payload IS NULL OR pg_catalog.jsonb_typeof(NEW.payload) <> 'object' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.intake_overflow.payload must be a jsonb object';
    END IF;
    IF NEW.enqueued_at IS NULL OR NOT pg_catalog.isfinite(NEW.enqueued_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.intake_overflow.enqueued_at must be finite';
    END IF;
    IF NEW.not_before IS NOT NULL AND NOT pg_catalog.isfinite(NEW.not_before) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.intake_overflow.not_before must be finite';
    END IF;
    IF NEW.drained_at IS NOT NULL AND NOT pg_catalog.isfinite(NEW.drained_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.intake_overflow.drained_at must be finite';
    END IF;
    IF OLD.drained_at IS NOT NULL AND NEW.drained_at IS NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.intake_overflow.drained_at is write-once and may not be cleared';
    END IF;

    -- Strict runtime transition law for every non-superuser role (`spine_app`).
    IF NOT is_super THEN
        IF NEW.enqueued_at IS DISTINCT FROM OLD.enqueued_at
           OR NEW.not_before IS DISTINCT FROM OLD.not_before THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.intake_overflow queue clocks are immutable to runtime roles';
        END IF;
        IF OLD.drained_at IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': drained spine.intake_overflow rows are terminal and immutable';
        END IF;
        IF NEW.drained_at IS NULL THEN
            -- Active-row runtime update: only one-time attachment of the
            -- `_w6_3_shield` JSON object key is permitted (write-once); every
            -- other key/value in payload must remain identical to OLD.payload.
            IF (OLD.payload OPERATOR(pg_catalog.?) '_w6_3_shield'::pg_catalog.text)
               OR NOT (NEW.payload OPERATOR(pg_catalog.?) '_w6_3_shield'::pg_catalog.text)
               OR pg_catalog.jsonb_typeof(NEW.payload OPERATOR(pg_catalog.->) '_w6_3_shield'::pg_catalog.text) <> 'object'
               OR (NEW.payload OPERATOR(pg_catalog.-) '_w6_3_shield'::pg_catalog.text)
                  IS DISTINCT FROM
                  (OLD.payload OPERATOR(pg_catalog.-) '_w6_3_shield'::pg_catalog.text) THEN
                RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                    MESSAGE = TG_NAME || ': active spine.intake_overflow rows may only attach _w6_3_shield once or drain';
            END IF;
        ELSE
            -- Drain transition: `_w6_3_shield` must be scrubbed and every
            -- surviving top-level key must exist in OLD.payload with an
            -- identical JSONB value.
            IF (NEW.payload OPERATOR(pg_catalog.?) '_w6_3_shield'::pg_catalog.text) THEN
                RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                    MESSAGE = TG_NAME || ': drained spine.intake_overflow rows may not retain _w6_3_shield';
            END IF;
            IF EXISTS (
                SELECT 1
                FROM pg_catalog.jsonb_each(NEW.payload) AS e(k, v)
                WHERE NOT (OLD.payload OPERATOR(pg_catalog.?) e.k)
                   OR (OLD.payload OPERATOR(pg_catalog.->) e.k) IS DISTINCT FROM e.v
            ) THEN
                RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                    MESSAGE = TG_NAME || ': spine.intake_overflow.payload may only scrub top-level keys on drain, never inject or alter values';
            END IF;
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER intake_overflow_guard
    BEFORE INSERT OR UPDATE OR DELETE ON spine.intake_overflow
    FOR EACH ROW EXECUTE FUNCTION spine.guard_intake_overflow();
ALTER TABLE spine.intake_overflow
    ENABLE ALWAYS TRIGGER intake_overflow_guard;

CREATE TRIGGER intake_overflow_no_truncate
    BEFORE TRUNCATE ON spine.intake_overflow
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_intake_overflow();
ALTER TABLE spine.intake_overflow
    ENABLE ALWAYS TRIGGER intake_overflow_no_truncate;

-- ── 4. spine.oncall_contacts ───────────────────────────────────────────────
CREATE FUNCTION spine.guard_oncall_contacts() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    is_super boolean;
BEGIN
    IF TG_OP = 'TRUNCATE' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.oncall_contacts may never be truncated (issue #2338)';
    END IF;

    IF TG_OP = 'DELETE' THEN
        is_super := COALESCE(
            (SELECT r.rolsuper
             FROM pg_catalog.pg_roles AS r
             WHERE r.rolname = CURRENT_USER),
            false
        );
        IF NOT is_super THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': non-superuser roles may not delete spine.oncall_contacts rows (issue #2338)';
        END IF;
        RETURN OLD;
    END IF;

    IF NEW.contact_ref IS NULL
       OR NOT (NEW.contact_ref OPERATOR(pg_catalog.~) '^[!-~]{1,64}$') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.oncall_contacts.contact_ref must match ^[!-~]{1,64}$';
    END IF;
    IF NEW.created_at IS NULL OR NOT pg_catalog.isfinite(NEW.created_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.oncall_contacts.created_at must be finite';
    END IF;

    IF TG_OP = 'UPDATE' THEN
        IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
           OR NEW.channel IS DISTINCT FROM OLD.channel
           OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.oncall_contacts identity and clock columns are immutable';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER oncall_contacts_guard
    BEFORE INSERT OR UPDATE OR DELETE ON spine.oncall_contacts
    FOR EACH ROW EXECUTE FUNCTION spine.guard_oncall_contacts();
ALTER TABLE spine.oncall_contacts
    ENABLE ALWAYS TRIGGER oncall_contacts_guard;

CREATE TRIGGER oncall_contacts_no_truncate
    BEFORE TRUNCATE ON spine.oncall_contacts
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_oncall_contacts();
ALTER TABLE spine.oncall_contacts
    ENABLE ALWAYS TRIGGER oncall_contacts_no_truncate;

-- ── 5. spine.workorder_projections ─────────────────────────────────────────
CREATE FUNCTION spine.guard_workorder_projections() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    is_super boolean;
BEGIN
    IF TG_OP = 'TRUNCATE' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections rows are never truncated (issue #2338)';
    END IF;

    IF TG_OP = 'DELETE' THEN
        is_super := COALESCE(
            (SELECT r.rolsuper
             FROM pg_catalog.pg_roles AS r
             WHERE r.rolname = CURRENT_USER),
            false
        );
        IF NOT is_super THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': non-superuser roles may not delete spine.workorder_projections rows (issue #2338)';
        END IF;
        RETURN OLD;
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF NEW.state = 'closed' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections may not be inserted directly in closed state';
        END IF;
        IF NEW.idempotency_key IS NULL OR NOT spine.is_visible_text(NEW.idempotency_key) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections.idempotency_key must be visible text';
        END IF;
        IF NEW.external_ref IS NOT NULL AND NOT spine.is_visible_text(NEW.external_ref) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections.external_ref must be visible text';
        END IF;
        IF NEW.state IN ('draft', 'push_failed') AND NEW.external_ref IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections in ' || NEW.state || ' state may not carry external_ref';
        END IF;
        IF NEW.state IN ('linked', 'status_synced', 'sync_degraded') AND NEW.external_ref IS NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections in linked, status_synced, or sync_degraded state requires external_ref';
        END IF;
        IF NEW.created_at IS NULL OR NOT pg_catalog.isfinite(NEW.created_at) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections.created_at must be finite';
        END IF;
        IF NEW.updated_at IS NULL OR NOT pg_catalog.isfinite(NEW.updated_at) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections.updated_at must be finite';
        END IF;
        IF NEW.updated_at < NEW.created_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections.updated_at may not precede created_at';
        END IF;
        RETURN NEW;
    END IF;

    -- UPDATE: identity frozen, terminal 'closed' locked, explicit state machine, external_ref write-once.
    IF NEW.projection_id IS DISTINCT FROM OLD.projection_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.card_id IS DISTINCT FROM OLD.card_id
       OR NEW.idempotency_key IS DISTINCT FROM OLD.idempotency_key
       OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections identity columns are immutable';
    END IF;
    IF OLD.state = 'closed' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': closed spine.workorder_projections rows are terminal and immutable';
    END IF;
    IF NOT (
        (OLD.state = 'draft' AND NEW.state IN ('draft', 'pushed', 'push_failed', 'closed'))
        OR (OLD.state = 'pushed' AND NEW.state IN ('pushed', 'linked', 'push_failed', 'closed'))
        OR (OLD.state = 'push_failed' AND NEW.state IN ('push_failed', 'pushed', 'linked', 'closed'))
        OR (OLD.state = 'linked' AND NEW.state IN ('linked', 'status_synced', 'sync_degraded', 'closed'))
        OR (OLD.state = 'status_synced' AND NEW.state IN ('status_synced', 'sync_degraded', 'closed'))
        OR (OLD.state = 'sync_degraded' AND NEW.state IN ('sync_degraded', 'status_synced', 'closed'))
    ) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': illegal spine.workorder_projections state transition from ' || OLD.state || ' to ' || NEW.state;
    END IF;
    IF OLD.external_ref IS NOT NULL AND NEW.external_ref IS DISTINCT FROM OLD.external_ref THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections.external_ref is immutable once bound';
    END IF;
    IF NEW.external_ref IS NOT NULL AND NOT spine.is_visible_text(NEW.external_ref) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections.external_ref must be visible text';
    END IF;
    IF NEW.state IN ('draft', 'push_failed') AND NEW.external_ref IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections in ' || NEW.state || ' state may not carry external_ref';
    END IF;
    IF OLD.external_ref IS NULL
       AND NEW.external_ref IS NOT NULL
       AND NEW.state = 'closed' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections may not bind external_ref on transition to closed';
    END IF;
    IF NEW.state IN ('linked', 'status_synced', 'sync_degraded') AND NEW.external_ref IS NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections in linked, status_synced, or sync_degraded state requires external_ref';
    END IF;
    IF NEW.updated_at IS NULL OR NOT pg_catalog.isfinite(NEW.updated_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections.updated_at must be finite';
    END IF;
    IF NEW.updated_at < OLD.updated_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections.updated_at must not regress';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER workorder_projections_guard
    BEFORE INSERT OR UPDATE OR DELETE ON spine.workorder_projections
    FOR EACH ROW EXECUTE FUNCTION spine.guard_workorder_projections();
ALTER TABLE spine.workorder_projections
    ENABLE ALWAYS TRIGGER workorder_projections_guard;

CREATE TRIGGER workorder_projections_no_truncate
    BEFORE TRUNCATE ON spine.workorder_projections
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_workorder_projections();
ALTER TABLE spine.workorder_projections
    ENABLE ALWAYS TRIGGER workorder_projections_no_truncate;

-- ── 6. spine.workorder_create_leases ───────────────────────────────────────
CREATE FUNCTION spine.guard_workorder_create_leases() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    is_super boolean;
BEGIN
    IF TG_OP = 'TRUNCATE' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_create_leases rows are never truncated (issue #2338)';
    END IF;

    IF TG_OP = 'DELETE' THEN
        is_super := COALESCE(
            (SELECT r.rolsuper
             FROM pg_catalog.pg_roles AS r
             WHERE r.rolname = CURRENT_USER),
            false
        );
        IF NOT is_super THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': non-superuser roles may not delete spine.workorder_create_leases rows (issue #2338)';
        END IF;
        RETURN OLD;
    END IF;

    is_super := COALESCE(
        (SELECT r.rolsuper
         FROM pg_catalog.pg_roles AS r
         WHERE r.rolname = CURRENT_USER),
        false
    );

    IF NEW.claimed_by IS NULL OR NOT spine.is_visible_text(NEW.claimed_by) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_create_leases.claimed_by must be visible text';
    END IF;
    IF NEW.claimed_at IS NULL OR NOT pg_catalog.isfinite(NEW.claimed_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_create_leases.claimed_at must be finite';
    END IF;
    IF NEW.expires_at IS NULL OR NOT pg_catalog.isfinite(NEW.expires_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_create_leases.expires_at must be finite';
    END IF;
    IF NEW.expires_at <= NEW.claimed_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_create_leases.expires_at must be strictly after claimed_at';
    END IF;
    IF NEW.expires_at > NEW.claimed_at + pg_catalog.make_interval(days => 1) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_create_leases.expires_at may not exceed 1 day past claimed_at';
    END IF;
    IF NEW.claimed_at > pg_catalog.now() + pg_catalog.make_interval(mins => 5) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_create_leases.claimed_at may not be far in the future';
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF NOT is_super AND NEW.expires_at <= pg_catalog.now() THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': non-superuser roles may not insert pre-expired spine.workorder_create_leases rows';
        END IF;
        RETURN NEW;
    END IF;

    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.card_id IS DISTINCT FROM OLD.card_id THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_create_leases identity columns are immutable';
    END IF;
    IF OLD.expires_at > pg_catalog.now() THEN
        IF NEW.claimed_by IS DISTINCT FROM OLD.claimed_by
           OR NEW.claimed_at IS DISTINCT FROM OLD.claimed_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': an active spine.workorder_create_leases row cannot change claimant or claimed_at before expiry';
        END IF;
        IF NEW.expires_at < OLD.expires_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': an active spine.workorder_create_leases.expires_at may not be shortened before expiry';
        END IF;
    ELSE
        IF NEW.claimed_at < OLD.expires_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': re-acquiring an expired spine.workorder_create_leases row requires claimed_at >= prior expires_at';
        END IF;
        IF NOT is_super AND NEW.expires_at <= pg_catalog.now() THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': re-acquiring an expired spine.workorder_create_leases row requires expires_at > now()';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER workorder_create_leases_guard
    BEFORE INSERT OR UPDATE OR DELETE ON spine.workorder_create_leases
    FOR EACH ROW EXECUTE FUNCTION spine.guard_workorder_create_leases();
ALTER TABLE spine.workorder_create_leases
    ENABLE ALWAYS TRIGGER workorder_create_leases_guard;

CREATE TRIGGER workorder_create_leases_no_truncate
    BEFORE TRUNCATE ON spine.workorder_create_leases
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_workorder_create_leases();
ALTER TABLE spine.workorder_create_leases
    ENABLE ALWAYS TRIGGER workorder_create_leases_no_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0162', '(computed by the apply harness at apply time)');

COMMIT;
