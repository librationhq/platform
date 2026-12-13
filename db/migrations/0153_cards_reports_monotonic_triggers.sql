-- 0153_cards_reports_monotonic_triggers.sql — issue #2176 (Floor-2 [P0]):
-- DB-level monotonicity, shield, and state-machine triggers on spine.reports
-- and spine.cards.
--
-- WHAT WAS OPEN:
--   0116 granted spine_app broad SELECT/INSERT/UPDATE across spine.* while
--   spine.reports carried zero triggers and spine.cards carried zero BEFORE
--   UPDATE triggers. Under spine_app, an UPDATE could:
--     (1) downgrade spine.reports.shield_level from 'elevated' to 'default'
--         (stripping W6-3 reporter shielding) or tamper with report content,
--         card_id, reporter_ref, provenance, or timestamps;
--     (2) erase (NULL / '{}') or shrink spine.cards.implicated_refs (stripping
--         W6-3 existence-scoping in console.queue);
--     (3) clear an emergency overlay back to 'none' or skip contact_attempted,
--         downgrade absorbing terminal resolve states, reopen a 'merged' card,
--         silently reopen a terminal card outside reopened_for_correction, or
--         forge prior_terminal / card identity / birth-clock columns.
--
-- WHAT THIS ADDS (expand-only; zero DDL changes to tables, columns, or grants):
--   (1) spine.reports_monotonic_shield_guard (BEFORE UPDATE, ENABLE ALWAYS,
--       SECURITY INVOKER, SET search_path = pg_catalog, pg_temp):
--       Under every non-superuser role (fail-closed via pg_catalog.pg_roles
--       rolsuper; never pg_has_role(..., 'MEMBER')):
--         - shield_level is strictly monotonic ('elevated' never -> 'default');
--         - content_text may only remain unchanged or be shredded to ''
--           (packages/spine/store/envelope.py);
--         - all other columns (report_id, tenant_id, card_id, source_channel,
--           reporter_ref, verification_tier, occurred_at, received_at,
--           provenance, intake_priority) are immutable;
--         - no-op UPDATEs stay permitted; DELETE/TRUNCATE are untouched (spine_app
--           already holds no DELETE privilege per 0116).
--   (2) spine.cards_monotonic_state_guard (BEFORE UPDATE, ENABLE ALWAYS,
--       SECURITY INVOKER, SET search_path = pg_catalog, pg_temp):
--         - implicated_refs is unconditionally monotonic for every role: once
--           non-NULL, it can never become NULL or drop any recorded ref
--           (superset widening stays permitted);
--         - under every non-superuser role (fail-closed via pg_catalog.pg_roles):
--           * card_id, tenant_id, and created_at are immutable;
--           * stale_pending cannot be cleared while any open
--             spine.escalation_tasks row (resolved_at IS NULL) remains;
--           * overlay follows §5.8/§5.9 (none -> engaged -> contact_attempted ->
--             handoff_confirmed -> engaged; engage only on non-terminals);
--           * resolve follows §5.9 + ruling 134 (verified_resolved and
--             closed_unverified are absorbing outside verdict-error re-routing);
--           * protect follows §5.9 + notify/draft.py + U11f confession;
--           * base and prior_terminal follow statespec/model.py ('merged' is
--             strictly absorbing; prior_terminal pins the reopened origin and
--             cannot be rewritten while reopened; every transition into the
--             four terminals or resolved_pending_proof requires OLD and NEW
--             stale_pending = false; every transition into the four terminals
--             requires OLD and NEW overlay not live);
--           * no-op UPDATEs (including 0126's SET protect = protect touch)
--             remain permitted.
--
-- Both triggers are ENABLE ALWAYS so session_replication_role = replica cannot
-- bypass them. No existing table, column, constraint, policy, or grant is
-- weakened or dropped.

BEGIN;

-- (1) spine.reports BEFORE UPDATE monotonicity & shield guard
CREATE FUNCTION spine.reports_monotonic_shield_guard()
RETURNS trigger
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    caller_is_super pg_catalog.bool := false;
BEGIN
    -- Fail-closed role check: bind every non-superuser role (spine_app and any
    -- future non-superuser role, regardless of BYPASSRLS or role memberships).
    caller_is_super := EXISTS (
        SELECT 1
          FROM pg_catalog.pg_roles r
         WHERE r.rolname = current_user
           AND r.rolsuper
    );
    IF caller_is_super THEN
        RETURN NEW;
    END IF;

    -- W6-3 reporter shield monotonicity: 'elevated' never downgrades (or NULLs).
    IF OLD.shield_level = 'elevated'
       AND NEW.shield_level IS DISTINCT FROM 'elevated' THEN
        RAISE EXCEPTION USING
            ERRCODE = '23514',
            CONSTRAINT = 'reports_monotonic_shield_guard',
            MESSAGE = 'spine.reports.shield_level is monotonic: an elevated '
                      'report cannot be downgraded to default (W6-3, #2176)';
    END IF;

    -- Content shredding only: content_text may stay unchanged or be erased
    -- to '' (envelope.py shred_envelope), never rewritten to non-empty or NULL.
    IF NEW.content_text IS DISTINCT FROM OLD.content_text
       AND NEW.content_text IS DISTINCT FROM '' THEN
        RAISE EXCEPTION USING
            ERRCODE = '23514',
            CONSTRAINT = 'reports_monotonic_shield_guard',
            MESSAGE = 'spine.reports.content_text may only be shredded to '
                      'empty text, never rewritten (#2176)';
    END IF;

    -- Every other column on spine.reports is immutable under non-superuser roles.
    -- Explicit pg_catalog types & operators prevent pg_temp shadowing.
    IF (pg_catalog.to_jsonb(OLD)
        OPERATOR(pg_catalog.-) 'shield_level'::pg_catalog.text
        OPERATOR(pg_catalog.-) 'content_text'::pg_catalog.text)::pg_catalog.text
       IS DISTINCT FROM
       (pg_catalog.to_jsonb(NEW)
        OPERATOR(pg_catalog.-) 'shield_level'::pg_catalog.text
        OPERATOR(pg_catalog.-) 'content_text'::pg_catalog.text)::pg_catalog.text THEN
        RAISE EXCEPTION USING
            ERRCODE = '23514',
            CONSTRAINT = 'reports_monotonic_shield_guard',
            MESSAGE = 'spine.reports identity and metadata columns are '
                      'immutable under non-superuser roles; only upward '
                      'shield elevation and content shredding are permitted '
                      '(#2176)';
    END IF;

    RETURN NEW;
END $$;

CREATE TRIGGER reports_monotonic_shield_guard
    BEFORE UPDATE ON spine.reports
    FOR EACH ROW EXECUTE FUNCTION spine.reports_monotonic_shield_guard();

ALTER TABLE spine.reports
    ENABLE ALWAYS TRIGGER reports_monotonic_shield_guard;

-- (2) spine.cards BEFORE UPDATE monotonicity & state-machine guard
CREATE FUNCTION spine.cards_monotonic_state_guard()
RETURNS trigger
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = pg_catalog, pg_temp
AS $$
DECLARE
    caller_is_super pg_catalog.bool := false;
BEGIN
    -- W6-3 existence-scoping monotonicity (unconditional across all roles):
    -- once implicated_refs is non-NULL, it can never become NULL or drop any
    -- previously recorded ref. Superset widening remains permitted.
    IF OLD.implicated_refs IS NOT NULL THEN
        IF NEW.implicated_refs IS NULL
           OR EXISTS (
               SELECT 1
                 FROM pg_catalog.unnest(OLD.implicated_refs) AS old_ref
                WHERE old_ref IS NOT NULL
                  AND NOT EXISTS (
                      SELECT 1
                        FROM pg_catalog.unnest(NEW.implicated_refs) AS new_ref
                       WHERE new_ref = old_ref
                  )
           ) THEN
            RAISE EXCEPTION USING
                ERRCODE = '23514',
                CONSTRAINT = 'cards_monotonic_state_guard',
                MESSAGE = 'spine.cards.implicated_refs is monotonic: recorded '
                          'implicated refs cannot be erased or dropped '
                          '(W6-3, #2176)';
        END IF;
    END IF;

    -- Fail-closed role check: bind every non-superuser role.
    caller_is_super := EXISTS (
        SELECT 1
          FROM pg_catalog.pg_roles r
         WHERE r.rolname = current_user
           AND r.rolsuper
    );
    IF caller_is_super THEN
        RETURN NEW;
    END IF;

    -- Immutable identity and birth-clock columns under non-superuser roles.
    IF NEW.card_id IS DISTINCT FROM OLD.card_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
        RAISE EXCEPTION USING
            ERRCODE = '23514',
            CONSTRAINT = 'cards_monotonic_state_guard',
            MESSAGE = 'spine.cards identity columns (card_id, tenant_id, '
                      'created_at) are immutable under non-superuser roles '
                      '(#2176)';
    END IF;

    -- Escalation clock honesty: stale_pending cannot be cleared while any
    -- open spine.escalation_tasks row (resolved_at IS NULL) remains on the card.
    IF OLD.stale_pending AND NEW.stale_pending IS DISTINCT FROM true THEN
        IF EXISTS (
            SELECT 1
              FROM spine.escalation_tasks t
             WHERE t.tenant_id = NEW.tenant_id
               AND t.card_id = NEW.card_id
               AND t.resolved_at IS NULL
        ) THEN
            RAISE EXCEPTION USING
                ERRCODE = '23514',
                CONSTRAINT = 'cards_monotonic_state_guard',
                MESSAGE = 'spine.cards.stale_pending cannot be cleared while '
                          'an open spine.escalation_tasks row remains (#2176)';
        END IF;
    END IF;

    -- Emergency overlay sub-machine (§5.8 / §5.9): an overlay can never be
    -- cleared back to 'none' or skip contact_attempted.
    IF NEW.overlay IS DISTINCT FROM OLD.overlay THEN
        IF NOT (
            (OLD.overlay = 'none'
             AND NEW.overlay = 'engaged'
             AND OLD.base NOT IN ('resolved', 'closed_unverified',
                                  'closed_not_campus', 'merged')
             AND NEW.base NOT IN ('resolved', 'closed_unverified',
                                  'closed_not_campus', 'merged'))
            OR (OLD.overlay = 'engaged'
                AND NEW.overlay = 'contact_attempted')
            OR (OLD.overlay = 'contact_attempted'
                AND NEW.overlay = 'handoff_confirmed')
            OR (OLD.overlay = 'handoff_confirmed'
                AND NEW.overlay = 'engaged'
                AND OLD.base NOT IN ('resolved', 'closed_unverified',
                                     'closed_not_campus', 'merged')
                AND NEW.base NOT IN ('resolved', 'closed_unverified',
                                     'closed_not_campus', 'merged'))
        ) THEN
            RAISE EXCEPTION USING
                ERRCODE = '23514',
                CONSTRAINT = 'cards_monotonic_state_guard',
                MESSAGE = 'illegal spine.cards.overlay transition under '
                          'non-superuser role: ' || OLD.overlay || ' -> ' ||
                          COALESCE(NEW.overlay, '<NULL>') ||
                          ' (base=' || OLD.base || ', #2176)';
        END IF;
    END IF;

    -- Resolve track transitions (§5.9 + ruling 134).
    IF NEW.resolve IS DISTINCT FROM OLD.resolve THEN
        IF NOT (
            (OLD.base IN ('triaged', 'routing_exception')
             AND NEW.base = 'active'
             AND OLD.resolve <> 'closed_unverified'
             AND NEW.resolve = 'owner_assigned')
            OR (OLD.base = 'active' AND NEW.base = 'active'
                AND (
                    (OLD.resolve = 'owner_assigned' AND NEW.resolve = 'acknowledged')
                    OR (OLD.resolve = 'acknowledged' AND NEW.resolve = 'in_progress')
                    OR (OLD.resolve = 'in_progress' AND NEW.resolve = 'work_done')
                    OR (OLD.resolve = 'work_done' AND NEW.resolve = 'in_progress')
                    OR (OLD.resolve = 'work_done' AND NEW.resolve = 'verified_resolved')
                ))
            OR (OLD.base = 'active'
                AND NEW.base = 'closed_unverified'
                AND OLD.resolve = 'work_done'
                AND NEW.resolve = 'closed_unverified')
        ) THEN
            RAISE EXCEPTION USING
                ERRCODE = '23514',
                CONSTRAINT = 'cards_monotonic_state_guard',
                MESSAGE = 'illegal spine.cards.resolve transition under '
                          'non-superuser role: ' || OLD.resolve || ' -> ' ||
                          COALESCE(NEW.resolve, '<NULL>') || ' (#2176)';
        END IF;
    END IF;

    -- Protect track transitions (§5.9 + notify/draft.py + U11f confession).
    IF NEW.protect IS DISTINCT FROM OLD.protect THEN
        IF NOT (
            (OLD.base IN ('triaged', 'routing_exception')
             AND NEW.base = 'active'
             AND NEW.protect = 'impact_assessing')
            OR (OLD.base = 'active' AND NEW.base = 'active'
                AND (
                    (OLD.protect = 'impact_assessing'
                     AND NEW.protect IN ('impact_estimated', 'guiding'))
                    OR (OLD.protect = 'impact_estimated'
                        AND NEW.protect IN ('guiding', 'protect_complete'))
                    OR (OLD.protect = 'guiding'
                        AND NEW.protect = 'protect_complete')
                    OR (OLD.protect = 'protect_complete'
                        AND NEW.protect = 'guiding')
                ))
        ) THEN
            RAISE EXCEPTION USING
                ERRCODE = '23514',
                CONSTRAINT = 'cards_monotonic_state_guard',
                MESSAGE = 'illegal spine.cards.protect transition under '
                          'non-superuser role: ' || OLD.protect || ' -> ' ||
                          COALESCE(NEW.protect, '<NULL>') || ' (#2176)';
        END IF;
    END IF;

    -- Base phase & prior_terminal transitions (packages/spine/statespec/model.py).
    IF NEW.base IS DISTINCT FROM OLD.base THEN
        -- Every transition into any terminal or resolved_pending_proof requires
        -- the escalation axis to be clear before and after the statement
        -- (statespec/model.py terminals_unblocked, resolve_pending_proof,
        -- reterminalize).
        IF NEW.base IN ('resolved', 'closed_unverified', 'closed_not_campus',
                        'merged', 'resolved_pending_proof')
           AND (OLD.stale_pending OR NEW.stale_pending IS DISTINCT FROM false) THEN
            RAISE EXCEPTION USING
                ERRCODE = '23514',
                CONSTRAINT = 'cards_monotonic_state_guard',
                MESSAGE = 'cannot enter ' || NEW.base || ' while stale_pending '
                          'is set on OLD or NEW (#2176)';
        END IF;

        -- Every transition into the four terminals requires the emergency
        -- overlay hold to be clear before and after the statement
        -- (statespec/model.py terminals_unblocked, reterminalize), forbidding
        -- single-statement live-overlay release + terminal close.
        IF NEW.base IN ('resolved', 'closed_unverified', 'closed_not_campus',
                        'merged')
           AND (OLD.overlay IN ('engaged', 'contact_attempted')
                OR NEW.overlay IN ('engaged', 'contact_attempted')
                OR NEW.overlay IS NULL) THEN
            RAISE EXCEPTION USING
                ERRCODE = '23514',
                CONSTRAINT = 'cards_monotonic_state_guard',
                MESSAGE = 'cannot enter terminal ' || NEW.base || ' while '
                          'emergency overlay hold is live on OLD (' ||
                          OLD.overlay || ') or NEW (' ||
                          COALESCE(NEW.overlay, '<NULL>') || ') (#2176)';
        END IF;

        IF NOT (
            (OLD.base = 'received'
             AND NEW.base IN ('understanding', 'closed_not_campus', 'merged'))
            OR (OLD.base = 'understanding'
                AND NEW.base IN ('triage_review', 'triaged',
                                 'closed_not_campus', 'merged'))
            OR (OLD.base = 'triage_review'
                AND NEW.base IN ('triaged', 'closed_not_campus', 'merged'))
            OR (OLD.base = 'triaged'
                AND ((NEW.base = 'active'
                      AND NEW.resolve = 'owner_assigned'
                      AND NEW.protect = 'impact_assessing')
                     OR NEW.base IN ('routing_exception', 'closed_not_campus',
                                     'merged')))
            OR (OLD.base = 'routing_exception'
                AND ((NEW.base = 'active'
                      AND NEW.resolve = 'owner_assigned'
                      AND NEW.protect = 'impact_assessing')
                     OR NEW.base = 'merged'))
            OR (OLD.base = 'active'
                AND ((NEW.base = 'resolved_pending_proof'
                      AND OLD.resolve = 'verified_resolved'
                      AND OLD.protect = 'protect_complete'
                      AND NOT OLD.stale_pending
                      AND NOT NEW.stale_pending)
                     OR (NEW.base = 'closed_unverified'
                         AND OLD.resolve = 'work_done'
                         AND NEW.resolve = 'closed_unverified'
                         AND OLD.protect = 'protect_complete'
                         AND NOT OLD.stale_pending
                         AND NOT NEW.stale_pending)
                     OR NEW.base IN ('closed_not_campus', 'merged')))
            OR (OLD.base = 'resolved_pending_proof'
                AND (NEW.base = 'resolved'
                     OR (NEW.base = 'reopened_for_correction'
                         AND NEW.prior_terminal = 'resolved_pending_proof')))
            OR (OLD.base IN ('resolved', 'closed_unverified',
                             'closed_not_campus')
                AND NEW.base = 'reopened_for_correction'
                AND NEW.prior_terminal = OLD.base)
            OR (OLD.base = 'reopened_for_correction'
                AND NEW.prior_terminal IS NULL
                AND ((NEW.base = OLD.prior_terminal
                      AND NOT OLD.stale_pending
                      AND NOT NEW.stale_pending)
                     OR (OLD.prior_terminal = 'closed_not_campus'
                         AND NEW.base = 'triaged')))
        ) THEN
            RAISE EXCEPTION USING
                ERRCODE = '23514',
                CONSTRAINT = 'cards_monotonic_state_guard',
                MESSAGE = 'illegal spine.cards.base transition under '
                          'non-superuser role: ' || OLD.base || ' -> ' ||
                          COALESCE(NEW.base, '<NULL>') || ' (#2176)';
        END IF;
    ELSIF OLD.base = 'reopened_for_correction'
          AND NEW.prior_terminal IS DISTINCT FROM OLD.prior_terminal THEN
        RAISE EXCEPTION USING
            ERRCODE = '23514',
            CONSTRAINT = 'cards_monotonic_state_guard',
            MESSAGE = 'spine.cards.prior_terminal is immutable while '
                      'reopened_for_correction (#2176)';
    END IF;

    RETURN NEW;
END $$;

CREATE TRIGGER cards_monotonic_state_guard
    BEFORE UPDATE ON spine.cards
    FOR EACH ROW EXECUTE FUNCTION spine.cards_monotonic_state_guard();

ALTER TABLE spine.cards
    ENABLE ALWAYS TRIGGER cards_monotonic_state_guard;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
