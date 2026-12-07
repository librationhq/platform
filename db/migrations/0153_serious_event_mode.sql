-- 0153_serious_event_mode.sql — Phase 3 [P1] Notify Channel Serious-Event Mode
-- (3_Engineering.md §7 line 242: "The notify channel: signed sends, caps, a
-- kill switch, a serious-event mode").
-- Physical gapless slot 0153 off base 47db9384 (logical slot 0167 per #564
-- Option A; re-keyed at landing if another migration lands first).
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.serious_event_modes: durable per-tenant append-only record of
--       every serious-event mode episode. Each row records the authorizing
--       campus seat (activated_by), explicit visible reason, optional zone
--       scope (NULL = campus-wide), explicit causal activated_at timestamp,
--       strictly bounded ttl_minutes (5..240), exact expires_at, optional
--       supersedes_mode_id for explicit renewals, and one-time ending facts
--       (ended_at, ended_reason IN ('stood_down', 'expired', 'renewed'),
--       ended_by, end_reason_text).
--       Staff seats and operational reasons only: no member, no endpoint.
--   (2) Partial unique index allowing at most one live (ended_at IS NULL)
--       episode per (tenant_id, COALESCE(scope_zone, '')) scope at a time
--       (so distinct zones and campus-wide posture do not lock each other
--       out), plus linear supersession and tenant audit ordering indexes.
--   (3) ENABLE + FORCE ROW LEVEL SECURITY with tenant_isolation USING and
--       WITH CHECK on spine.current_tenant().
--   (4) Immutability guard spine.a_serious_event_mode_is_kept() (with pinned
--       SET search_path = pg_catalog, pg_temp) bound as ENABLE ALWAYS row and
--       TRUNCATE triggers: DELETE and TRUNCATE are always refused; INSERT must
--       arrive live (forged pre-ended rows are refused) and any
--       supersedes_mode_id must target a 'renewed' episode in the same
--       (tenant_id, COALESCE(scope_zone, '')); UPDATE may only end a
--       currently-live row once and may never rewrite any activation field or
--       any already-ended row.
-- No existing row, column, constraint, trigger, or vocabulary is modified.
-- No explicit GRANT is written: spine_app reaches the table through 0116's
-- DEFAULT PRIVILEGES (SELECT/INSERT/UPDATE, never DELETE).

BEGIN;

CREATE TABLE spine.serious_event_modes (
    tenant_id           uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    mode_id             uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    activated_by        text NOT NULL,
    reason              text NOT NULL,
    scope_zone          text,
    activated_at        timestamptz NOT NULL,
    ttl_minutes         integer NOT NULL,
    expires_at          timestamptz NOT NULL,
    supersedes_mode_id  uuid,
    ended_at            timestamptz,
    ended_reason        text,
    ended_by            text,
    end_reason_text     text,
    CONSTRAINT serious_event_modes_is_its_campus
        UNIQUE (tenant_id, mode_id),
    CONSTRAINT serious_event_modes_activator_is_a_seat
        FOREIGN KEY (tenant_id, activated_by)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT serious_event_modes_ender_is_a_seat
        FOREIGN KEY (tenant_id, ended_by)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT serious_event_modes_supersedes_its_campus
        FOREIGN KEY (tenant_id, supersedes_mode_id)
        REFERENCES spine.serious_event_modes (tenant_id, mode_id),
    CONSTRAINT serious_event_modes_not_self_supersede
        CHECK (supersedes_mode_id IS NULL OR supersedes_mode_id <> mode_id),
    CONSTRAINT serious_event_modes_scope_zone_is_a_name
        CHECK (scope_zone IS NULL OR scope_zone ~ '^[!-~]{1,64}$'),
    CONSTRAINT serious_event_modes_reason_is_visible
        CHECK (
            length(reason) >= 1 AND length(reason) <= 512
            AND spine.is_visible_text(reason)
            AND reason !~ '[\u061C\u200E\u200F\u202A-\u202E\u2066-\u2069]'
            AND regexp_replace(
                reason,
                '[\u0000-\u0020\u007F-\u00A0\u00AD\u034F\u0600-\u0605\u061C\u06DD\u070F\u0890-\u0891\u08E2\u115F\u1160\u1680\u17B4\u17B5\u180B-\u180F\u2000-\u200F\u2028-\u202F\u205F-\u2064\u2066-\u206F\u2800\u3000\u3164\uE000-\uF8FF\uFE00-\uFE0F\uFEFF\uFFA0\uFFF9-\uFFFB\U000110BD\U000110CD\U00013430-\U0001343F\U0001BCA0-\U0001BCA3\U0001D173-\U0001D17A\U000E0001\U000E0020-\U000E007F\U000E0100-\U000E01EF\U000F0000-\U000FFFFD\U00100000-\U0010FFFD]',
                '',
                'g'
            ) <> ''
        ),
    CONSTRAINT serious_event_modes_ttl_in_bounds
        CHECK (ttl_minutes >= 5 AND ttl_minutes <= 240),
    CONSTRAINT serious_event_modes_expires_matches_ttl
        CHECK (
            expires_at > activated_at
            AND expires_at = activated_at + ttl_minutes * interval '1 minute'
        ),
    CONSTRAINT serious_event_modes_ended_reason_is_known
        CHECK (
            ended_reason IS NULL
            OR ended_reason IN ('stood_down', 'expired', 'renewed')
        ),
    CONSTRAINT serious_event_modes_end_is_whole
        CHECK ((ended_at IS NULL) = (ended_reason IS NULL)),
    CONSTRAINT serious_event_modes_end_is_causal
        CHECK (
            ended_at IS NULL
            OR (
                ended_at >= activated_at
                AND ended_at <= expires_at
                AND (ended_reason <> 'expired' OR ended_at = expires_at)
                AND (ended_reason <> 'renewed' OR ended_at > activated_at)
                AND (ended_reason NOT IN ('stood_down', 'renewed') OR ended_at < expires_at)
            )
        ),
    CONSTRAINT serious_event_modes_end_attribution
        CHECK (
            ended_reason IS NULL
            OR (ended_reason = 'expired' AND ended_by IS NULL AND end_reason_text IS NULL)
            OR (ended_reason IN ('stood_down', 'renewed') AND ended_by IS NOT NULL AND end_reason_text IS NOT NULL)
        ),
    CONSTRAINT serious_event_modes_end_reason_is_visible
        CHECK (
            end_reason_text IS NULL
            OR (
                length(end_reason_text) >= 1 AND length(end_reason_text) <= 512
                AND spine.is_visible_text(end_reason_text)
                AND end_reason_text !~ '[\u061C\u200E\u200F\u202A-\u202E\u2066-\u2069]'
                AND regexp_replace(
                    end_reason_text,
                    '[\u0000-\u0020\u007F-\u00A0\u00AD\u034F\u0600-\u0605\u061C\u06DD\u070F\u0890-\u0891\u08E2\u115F\u1160\u1680\u17B4\u17B5\u180B-\u180F\u2000-\u200F\u2028-\u202F\u205F-\u2064\u2066-\u206F\u2800\u3000\u3164\uE000-\uF8FF\uFE00-\uFE0F\uFEFF\uFFA0\uFFF9-\uFFFB\U000110BD\U000110CD\U00013430-\U0001343F\U0001BCA0-\U0001BCA3\U0001D173-\U0001D17A\U000E0001\U000E0020-\U000E007F\U000E0100-\U000E01EF\U000F0000-\U000FFFFD\U00100000-\U0010FFFD]',
                    '',
                    'g'
                ) <> ''
            )
        )
);

COMMENT ON TABLE spine.serious_event_modes IS
    'Append-only history of per-tenant notify-channel serious-event mode '
    'episodes (3_Engineering.md §7 line 242). Each activation requires an '
    'authorized campus approver seat (Ruling 140 excludes shield seats), a '
    'visible reason, and a strictly bounded TTL (5..240 minutes). Ordinary '
    'notices stay strictly bounded; serious-event mode never overrides a '
    'Gate-6 send freeze, R1 harm-correction STOP, or ordinary-notice STOP. '
    'Staff seats and operational reasons only.';

CREATE UNIQUE INDEX serious_event_modes_one_live_per_scope
    ON spine.serious_event_modes (tenant_id, COALESCE(scope_zone, ''))
    WHERE ended_at IS NULL;

CREATE UNIQUE INDEX serious_event_modes_linear_supersession
    ON spine.serious_event_modes (tenant_id, supersedes_mode_id)
    WHERE supersedes_mode_id IS NOT NULL;

CREATE INDEX serious_event_modes_tenant_activated
    ON spine.serious_event_modes (tenant_id, activated_at DESC, mode_id DESC);

ALTER TABLE spine.serious_event_modes ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.serious_event_modes FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.serious_event_modes
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

CREATE FUNCTION spine.a_serious_event_mode_is_kept()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp
AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a serious-event mode episode is kept: removing it would '
                      'erase who activated serious-event mode and why';
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF NEW.ended_at IS NOT NULL
           OR NEW.ended_reason IS NOT NULL
           OR NEW.ended_by IS NOT NULL
           OR NEW.end_reason_text IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a serious-event mode episode must be inserted live: '
                          'forging a pre-ended historical row is refused';
        END IF;
        IF EXISTS (
            SELECT 1
            FROM spine.operator_roles r
            WHERE r.tenant_id = NEW.tenant_id
              AND r.handle = NEW.activated_by
              AND r.role IN ('shield_officer', 'shield_backup')
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'shield seats (shield_officer, shield_backup) are '
                          'excluded from serious-event mode authority (Ruling 140)';
        END IF;
        IF NOT EXISTS (
            SELECT 1
            FROM spine.operator_roles r
            JOIN spine.operators o
              ON o.tenant_id = r.tenant_id AND o.handle = r.handle
            WHERE r.tenant_id = NEW.tenant_id
              AND o.tenant_id = NEW.tenant_id
              AND r.handle = NEW.activated_by
              AND o.active IS TRUE
              AND r.role = 'approver'
              AND (
                  r.zone IS NULL
                  OR (NEW.scope_zone IS NOT NULL AND r.zone = NEW.scope_zone)
              )
        ) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'activated_by must be an active campus seat holding '
                          'approver authority for the requested scope_zone';
        END IF;
        IF NEW.supersedes_mode_id IS NOT NULL THEN
            PERFORM 1
            FROM spine.serious_event_modes prev
            WHERE prev.tenant_id = NEW.tenant_id
              AND prev.mode_id = NEW.supersedes_mode_id
              AND prev.ended_reason = 'renewed'
              AND prev.ended_at > prev.activated_at
              AND NEW.activated_at = prev.ended_at
              AND COALESCE(prev.scope_zone, '') = COALESCE(NEW.scope_zone, '');
            IF NOT FOUND THEN
                RAISE EXCEPTION USING ERRCODE = 'check_violation',
                    MESSAGE = 'supersedes_mode_id must reference a renewed '
                              'serious-event mode episode in the same tenant '
                              'and scope_zone with prev.ended_at > prev.activated_at '
                              'and NEW.activated_at = prev.ended_at';
            END IF;
        END IF;
        RETURN NEW;
    END IF;
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.mode_id IS DISTINCT FROM OLD.mode_id
       OR NEW.activated_by IS DISTINCT FROM OLD.activated_by
       OR NEW.reason IS DISTINCT FROM OLD.reason
       OR NEW.scope_zone IS DISTINCT FROM OLD.scope_zone
       OR NEW.activated_at IS DISTINCT FROM OLD.activated_at
       OR NEW.ttl_minutes IS DISTINCT FROM OLD.ttl_minutes
       OR NEW.expires_at IS DISTINCT FROM OLD.expires_at
       OR NEW.supersedes_mode_id IS DISTINCT FROM OLD.supersedes_mode_id THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a serious-event mode episode is not rewritten: its '
                      'activator, reason, scope, clock and TTL are written once';
    END IF;
    IF OLD.ended_at IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an ended serious-event mode episode is frozen forever';
    END IF;
    IF NEW.ended_at IS NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an update of a serious-event mode episode may only end it';
    END IF;
    IF NEW.ended_by IS NOT NULL AND EXISTS (
        SELECT 1
        FROM spine.operator_roles r
        WHERE r.tenant_id = NEW.tenant_id
          AND r.handle = NEW.ended_by
          AND r.role IN ('shield_officer', 'shield_backup')
    ) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'shield seats (shield_officer, shield_backup) are '
                      'excluded from serious-event mode authority (Ruling 140)';
    END IF;
    IF NEW.ended_by IS NOT NULL AND NOT EXISTS (
        SELECT 1
        FROM spine.operator_roles r
        JOIN spine.operators o
          ON o.tenant_id = r.tenant_id AND o.handle = r.handle
        WHERE r.tenant_id = NEW.tenant_id
          AND o.tenant_id = NEW.tenant_id
          AND r.handle = NEW.ended_by
          AND o.active IS TRUE
          AND r.role = 'approver'
          AND (
              r.zone IS NULL
              OR (OLD.scope_zone IS NOT NULL AND r.zone = OLD.scope_zone)
          )
    ) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'ended_by must be an active campus seat holding '
                      'approver authority for the episode scope_zone';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER a_serious_event_mode_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.serious_event_modes
    FOR EACH ROW EXECUTE FUNCTION spine.a_serious_event_mode_is_kept();
ALTER TABLE spine.serious_event_modes
    ENABLE ALWAYS TRIGGER a_serious_event_mode_is_kept;
CREATE TRIGGER a_serious_event_mode_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.serious_event_modes
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_serious_event_mode_is_kept();
ALTER TABLE spine.serious_event_modes
    ENABLE ALWAYS TRIGGER a_serious_event_mode_is_kept_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
