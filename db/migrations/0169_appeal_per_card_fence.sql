-- 0169_appeal_per_card_fence.sql — issue #814: per-card advisory fence and
-- statement-time `clock_timestamp()` dating for contested-seat determination.
--
-- WHY. Before this migration, `packages/spine/appeal.py::_settle()` polled
-- database-wide transaction start times before answering or taking over an
-- appeal, so an open transaction on another campus could refuse every seat's
-- answer across the entire cluster (`test_K11`). Any act on a card was dated
-- by `now()` (the start of its transaction), so an uncommitted transaction
-- that began before an appeal opened could later stage an act backdated before
-- `appeal.opened` without holding the card row.
--
-- WHAT THIS ADDS (expand-only, three `ENABLE ALWAYS` row triggers):
--   1. `spine.appeal_card_act_fence()` (`BEFORE INSERT` on `spine.event_staging`,
--      alphabetically after 0143's `an_appeal_act_follows_its_appeal`):
--      Gated strictly to contested-eligible acts matching
--      `appeal._contested_sql` / `appeal._NON_CONTESTED_ACTS` (`NEW.card_id IS
--      NOT NULL`, `NEW.literal NOT IN ('report.received', 'appeal.opened',
--      'verification.negative', 'access.export_generated',
--      'access.member_view')`, and `NEW.payload->'_actor'->>'type' = 'human' OR
--      NEW.literal = 'assign.assigned'`). Acquires the per-card shared advisory
--      lock `appeal.card_fence:<tenant_id>:<card_id>` and, after acquiring the
--      lock, advances `NEW.created_at` from transaction-start `now()` to
--      `clock_timestamp()` for every literal outside `('appeal.answered',
--      'appeal.routed')` whenever the session is non-`read committed` (closing
--      snapshot-isolation backdating) OR the campus already has a row in
--      `spine.appeals` (preserving same-transaction tied `now()` seals on
--      un-appealed campuses such as `test_override_work_order_says_where`).
--      System acts (such as `appeal.routed` by `system_job`,
--      `report.stale_escalated`, `page.sent`, or pipeline seals), member acts,
--      and read-only access seals never acquire the fence, preventing reverse
--      `appeals -> advisory(card_fence)` lock cycles and false `card_busy`
--      blocking while preserving 0143, `test_K7`, explicit loader/COPY
--      timestamps (`NEW.created_at <> now()`), and 0131's `BEFORE UPDATE`
--      fold guard.
--   2. `spine.appeal_card_escalation_fence()` (`BEFORE INSERT OR UPDATE` on
--      `spine.escalation_tasks`):
--      When a card-scoped task records or changes `resolved_by` / `resolved_at`,
--      acquires the per-card exclusive escalation fence
--      `appeal.esc_fence:<tenant_id>:<card_id>` (strictly before
--      `escalation.stale_pending` and `spine.cards` in `resolve_stale_task`,
--      leaving `resolve_stale_task`'s `escalation_tasks -> cards` lock order
--      untouched) and advances `NEW.resolved_at = now()` to
--      `GREATEST(clock_timestamp(), NEW.opened_at)`.
--   3. `spine.appeal_card_assignment_fence()` (`BEFORE INSERT OR UPDATE` on
--      `spine.assignment_states`):
--      When a card-scoped assignment records or changes `assignee_ref`,
--      `assigned_by`, `acknowledged_by`, `assigned_at`, or `acknowledged_at`,
--      acquires `appeal.card_fence:<tenant_id>:<card_id>` (shared) and advances
--      default `now()` timestamps via `clock_timestamp()` while keeping
--      `acknowledged_at >= assigned_at` and `escalated_at >= assigned_at`.
--
-- Paired with `packages/spine/appeal.py` acquiring locks in canonical total
-- order `operators -> operator_roles -> advisory_shared(appeal.esc_fence) ->
-- cards (FOR SHARE) -> reports (FOR SHARE) -> appeals (FOR UPDATE) ->
-- advisory_excl(appeal.card_fence)` and verifying all three triggers remain
-- `ENABLE ALWAYS`, every writer (including non-card-locking writers,
-- replication connections, and non-superuser roles) is fenced strictly per
-- card with zero cross-campus blocking and zero AB-BA deadlock cycles.

BEGIN;

CREATE FUNCTION spine.appeal_card_act_fence()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF NEW.card_id IS NOT NULL
       AND NEW.literal NOT IN (
           'report.received',
           'appeal.opened',
           'verification.negative',
           'access.export_generated',
           'access.member_view'
       )
       AND (NEW.payload->'_actor'->>'type' = 'human'
            OR NEW.literal = 'assign.assigned') THEN
        PERFORM pg_advisory_xact_lock_shared(
            hashtextextended(
                'appeal.card_fence:' || NEW.tenant_id::text || ':' || NEW.card_id::text,
                0
            )
        );
        IF NEW.created_at = now()
           AND NEW.literal NOT IN ('appeal.answered', 'appeal.routed')
           AND (current_setting('transaction_isolation') <> 'read committed'
                OR EXISTS (
                    SELECT 1 FROM spine.appeals a
                    WHERE a.tenant_id = NEW.tenant_id
                )) THEN
            NEW.created_at := clock_timestamp();
        END IF;
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.appeal_card_act_fence() FROM PUBLIC;

CREATE TRIGGER appeal_card_act_fence
    BEFORE INSERT ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.appeal_card_act_fence();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER appeal_card_act_fence;

CREATE FUNCTION spine.appeal_card_escalation_fence()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF NEW.card_id IS NOT NULL
       AND NEW.resolved_by IS NOT NULL
       AND (TG_OP = 'INSERT'
            OR OLD.resolved_by IS NULL
            OR NEW.resolved_by IS DISTINCT FROM OLD.resolved_by
            OR NEW.resolved_at IS DISTINCT FROM OLD.resolved_at) THEN
        PERFORM pg_advisory_xact_lock(
            hashtextextended(
                'appeal.esc_fence:' || NEW.tenant_id::text || ':' || NEW.card_id::text,
                0
            )
        );
        IF NEW.resolved_at = now() THEN
            NEW.resolved_at := GREATEST(clock_timestamp(), NEW.opened_at);
        END IF;
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.appeal_card_escalation_fence() FROM PUBLIC;

CREATE TRIGGER appeal_card_escalation_fence
    BEFORE INSERT OR UPDATE ON spine.escalation_tasks
    FOR EACH ROW EXECUTE FUNCTION spine.appeal_card_escalation_fence();
ALTER TABLE spine.escalation_tasks
    ENABLE ALWAYS TRIGGER appeal_card_escalation_fence;

CREATE FUNCTION spine.appeal_card_assignment_fence()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
DECLARE
    v_now timestamptz;
    v_cap timestamptz;
BEGIN
    IF NEW.card_id IS NOT NULL
       AND (TG_OP = 'INSERT'
            OR NEW.assignee_ref IS DISTINCT FROM OLD.assignee_ref
            OR NEW.assigned_by IS DISTINCT FROM OLD.assigned_by
            OR NEW.acknowledged_by IS DISTINCT FROM OLD.acknowledged_by
            OR NEW.assigned_at IS DISTINCT FROM OLD.assigned_at
            OR NEW.acknowledged_at IS DISTINCT FROM OLD.acknowledged_at) THEN
        PERFORM pg_advisory_xact_lock_shared(
            hashtextextended(
                'appeal.card_fence:' || NEW.tenant_id::text || ':' || NEW.card_id::text,
                0
            )
        );
        v_now := clock_timestamp();
        v_cap := v_now;
        IF NEW.acknowledged_at IS NOT NULL AND NEW.acknowledged_at <> now() THEN
            v_cap := LEAST(v_cap, NEW.acknowledged_at);
        END IF;
        IF NEW.escalated_at IS NOT NULL AND NEW.escalated_at <> now() THEN
            v_cap := LEAST(v_cap, NEW.escalated_at);
        END IF;
        IF NEW.assigned_at = now() AND v_cap >= NEW.assigned_at THEN
            NEW.assigned_at := v_cap;
        END IF;
        IF NEW.acknowledged_at = now() THEN
            NEW.acknowledged_at := GREATEST(v_now, COALESCE(NEW.assigned_at, v_now));
        END IF;
        IF NEW.escalated_at = now()
           AND NEW.assigned_at IS NOT NULL
           AND NEW.escalated_at < NEW.assigned_at THEN
            NEW.escalated_at := NEW.assigned_at;
        END IF;
    END IF;
    RETURN NEW;
END $$;
REVOKE ALL ON FUNCTION spine.appeal_card_assignment_fence() FROM PUBLIC;

CREATE TRIGGER appeal_card_assignment_fence
    BEFORE INSERT OR UPDATE ON spine.assignment_states
    FOR EACH ROW EXECUTE FUNCTION spine.appeal_card_assignment_fence();
ALTER TABLE spine.assignment_states
    ENABLE ALWAYS TRIGGER appeal_card_assignment_fence;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0169', '(computed by the apply harness at apply time)');

COMMIT;
