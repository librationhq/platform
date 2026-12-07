-- 0153_guard_six_untriggered_tenant_tables.sql — issue #2338 (logical slot
-- 0163 under #564 Option A, numbered 0153 on this base; re-keyed at landing
-- if another migration lands first).
--
-- WHAT THIS CLOSES, EXPAND-ONLY:
-- Six active tenant tables (`spine.ai_prose`, `spine.report_media`,
-- `spine.intake_overflow`, `spine.oncall_contacts`,
-- `spine.workorder_projections`, `spine.workorder_create_leases`) sat under
-- `0116`'s blanket `GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA
-- spine TO spine_app` with ZERO database triggers enforcing their row
-- invariants, state machines, or identity immutability.
--
-- This migration installs an `ENABLE ALWAYS` row trigger (`BEFORE INSERT OR
-- UPDATE OR DELETE`) and an `ENABLE ALWAYS` statement trigger (`BEFORE
-- TRUNCATE`) on each of the six tables — twelve triggers total — backed by
-- six `SECURITY INVOKER` PL/pgSQL functions pinned to
-- `SET search_path = pg_catalog, pg_temp`:
--
--   1. `spine.ai_prose`:
--      - INSERT: `prose` is a jsonb object, `created_at` is finite, and when
--        the parent `spine.ai_runs` row exists, `card_id` matches either
--        `ai_runs.card_id` or an ancestor report's `card_id` named in
--        `ai_runs.source_refs` (preserving 0030's cross-card ancestry while
--        closing `console.card_evidence` detachment).
--      - UPDATE: freezes `(run_id, tenant_id, card_id, person_ref,
--        created_at)`; permits updating `prose` ONLY to `'{}'::jsonb`
--        (one-way erasure matching `envelope.shred_envelope`, including
--        idempotent slice re-shredding, while blocking rewrites and
--        resurrection).
--      - DELETE / TRUNCATE: refused unconditionally.
--
--   2. `spine.report_media`:
--      - INSERT: when the parent `spine.reports` row exists (letting
--        `report_media_tenant_report_fkey` answer orphan inserts by name),
--        enforces `scan_state = 'pending'`, visible `content_ref`
--        (`spine.is_visible_text`), 32-byte `commitment`, and finite
--        `created_at`.
--      - UPDATE: freezes `(media_id, tenant_id, report_id, content_ref,
--        commitment, created_at)`; permits `scan_state` to move once from
--        `'pending'` to `'cleared'` or `'quarantined'`.
--      - DELETE: refused unconditionally for every role.
--      - TRUNCATE: refused unconditionally for every non-superuser role
--        and whenever row security is active or any `spine.report_media`
--        row exists (preserving `TRUNCATE spine.reports CASCADE` on an
--        empty table per 0128's precedent while ensuring zero media rows
--        can ever be truncated, including under replica mode).
--
--   3. `spine.intake_overflow`:
--      - INSERT: `payload` is a jsonb object; `enqueued_at`, `not_before`,
--        and `drained_at` (when non-null) are finite; non-superuser roles
--        cannot insert pre-drained rows (`drained_at IS NOT NULL`).
--      - UPDATE (all roles): freezes `(overflow_id, tenant_id, priority)`,
--        enforces jsonb-object `payload` and finite clocks, and forbids
--        un-stamping `drained_at` (`OLD.drained_at IS NOT NULL` -> NULL).
--      - UPDATE (all non-superuser roles, including `spine_app`): also
--        freezes `enqueued_at` and `not_before`, locks drained rows against
--        any further update, requires an active row's update to stamp
--        `drained_at`, and restricts `payload` changes on drain to exact
--        top-level key scrubbing (every surviving key must exist in
--        `OLD.payload` with an identical JSONB value).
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
--      - INSERT: visible `idempotency_key` (and visible `external_ref` when
--        set), `external_ref IS NOT NULL` when `state IN ('linked',
--        'status_synced')`, finite `created_at` / `updated_at`,
--        `updated_at >= created_at`.
--      - UPDATE: freezes `(projection_id, tenant_id, card_id,
--        idempotency_key, created_at)`, locks terminal `state = 'closed'`,
--        refuses regressing `state` back to `'draft'`, freezes
--        `external_ref` once bound, enforces `external_ref IS NOT NULL` for
--        `'linked'` / `'status_synced'`, and enforces finite monotonic
--        `updated_at >= OLD.updated_at`.
--      - DELETE / TRUNCATE: refused unconditionally.
--
--   6. `spine.workorder_create_leases`:
--      - INSERT: visible `claimed_by`, finite `claimed_at` and
--        `expires_at`, and `expires_at > claimed_at`.
--      - UPDATE: freezes `(tenant_id, card_id)`, enforces visible
--        `claimed_by`, finite timestamps, `expires_at > claimed_at`; while
--        active (`OLD.expires_at > now()`), freezes `claimed_by` and
--        `claimed_at` and forbids shortening `expires_at`; once expired
--        (`OLD.expires_at <= now()`), permits any claimant (including
--        `OLD.claimed_by`) to re-acquire with `NEW.claimed_at >= OLD.expires_at`.
--      - DELETE / TRUNCATE: refused unconditionally.
--
-- No table, column, constraint, policy, view, or grant is dropped, replaced,
-- or widened.

BEGIN;

-- ── 1. spine.ai_prose ──────────────────────────────────────────────────────
CREATE FUNCTION spine.guard_ai_prose() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.ai_prose rows are never deleted or truncated (issue #2338)';
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF NEW.prose IS NULL OR pg_catalog.jsonb_typeof(NEW.prose) <> 'object' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.ai_prose.prose must be a jsonb object';
        END IF;
        IF NEW.created_at IS NULL OR NOT pg_catalog.isfinite(NEW.created_at) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.ai_prose.created_at must be finite';
        END IF;
        -- Verify card_id belongs to the parent run's card or an ancestor
        -- report's card in source_refs (preserving 0030 cross-card ancestry
        -- while ensuring console.card_evidence always covers p.card_id).
        -- When the parent run does not exist, defer to the composite FK.
        IF EXISTS (
            SELECT 1
            FROM spine.ai_runs a
            WHERE a.tenant_id = NEW.tenant_id
              AND a.run_id = NEW.run_id
        ) AND NOT EXISTS (
            SELECT 1
            FROM spine.ai_runs a
            WHERE a.tenant_id = NEW.tenant_id
              AND a.run_id = NEW.run_id
              AND (
                  NEW.card_id = a.card_id
                  OR (
                      pg_catalog.jsonb_typeof(a.source_refs) = 'array'
                      AND EXISTS (
                          SELECT 1
                          FROM pg_catalog.jsonb_array_elements_text(a.source_refs) AS r(ref)
                          JOIN spine.reports rp
                            ON rp.tenant_id = a.tenant_id
                           AND rp.report_id = spine.try_uuid(
                                   CASE WHEN r.ref LIKE 'report:%'
                                        THEN pg_catalog.substr(r.ref, 8) END)
                          WHERE rp.card_id = NEW.card_id
                      )
                  )
              )
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.ai_prose.card_id must match ai_runs.card_id or an ancestor report card';
        END IF;
        RETURN NEW;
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

CREATE TRIGGER ai_prose_guard
    BEFORE INSERT OR UPDATE OR DELETE ON spine.ai_prose
    FOR EACH ROW EXECUTE FUNCTION spine.guard_ai_prose();
ALTER TABLE spine.ai_prose
    ENABLE ALWAYS TRIGGER ai_prose_guard;

CREATE TRIGGER ai_prose_no_truncate
    BEFORE TRUNCATE ON spine.ai_prose
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_ai_prose();
ALTER TABLE spine.ai_prose
    ENABLE ALWAYS TRIGGER ai_prose_no_truncate;

-- ── 2. spine.report_media ──────────────────────────────────────────────────
CREATE FUNCTION spine.guard_report_media() RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    is_super boolean;
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.report_media rows are never deleted (issue #2338)';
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

    IF TG_OP = 'INSERT' THEN
        -- Let report_media_tenant_report_fkey reject orphan report_ids by name.
        IF NOT EXISTS (
            SELECT 1
            FROM spine.reports r
            WHERE r.tenant_id = NEW.tenant_id
              AND r.report_id = NEW.report_id
        ) THEN
            RETURN NEW;
        END IF;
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
        RETURN NEW;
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

CREATE TRIGGER report_media_guard
    BEFORE INSERT OR UPDATE OR DELETE ON spine.report_media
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
    is_super := EXISTS (
        SELECT 1
        FROM pg_catalog.pg_roles r
        WHERE r.rolname = CURRENT_USER
          AND r.rolsuper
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
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': runtime updates to spine.intake_overflow may only drain an active row';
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
        is_super := EXISTS (
            SELECT 1
            FROM pg_catalog.pg_roles r
            WHERE r.rolname = CURRENT_USER
              AND r.rolsuper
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
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections rows are never deleted or truncated (issue #2338)';
    END IF;

    IF TG_OP = 'INSERT' THEN
        IF NEW.idempotency_key IS NULL OR NOT spine.is_visible_text(NEW.idempotency_key) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections.idempotency_key must be visible text';
        END IF;
        IF NEW.external_ref IS NOT NULL AND NOT spine.is_visible_text(NEW.external_ref) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections.external_ref must be visible text';
        END IF;
        IF NEW.state IN ('linked', 'status_synced') AND NEW.external_ref IS NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': spine.workorder_projections in linked or status_synced state requires external_ref';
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

    -- UPDATE: identity frozen, terminal 'closed' locked, no draft regression, external_ref write-once.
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
    IF OLD.state <> 'draft' AND NEW.state = 'draft' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections.state may not regress to draft';
    END IF;
    IF OLD.external_ref IS NOT NULL AND NEW.external_ref IS DISTINCT FROM OLD.external_ref THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections.external_ref is immutable once bound';
    END IF;
    IF NEW.external_ref IS NOT NULL AND NOT spine.is_visible_text(NEW.external_ref) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections.external_ref must be visible text';
    END IF;
    IF NEW.state IN ('linked', 'status_synced') AND NEW.external_ref IS NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_projections in linked or status_synced state requires external_ref';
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
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', CONSTRAINT = TG_NAME,
            MESSAGE = TG_NAME || ': spine.workorder_create_leases rows are never deleted or truncated (issue #2338)';
    END IF;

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

    IF TG_OP = 'UPDATE' THEN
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
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
