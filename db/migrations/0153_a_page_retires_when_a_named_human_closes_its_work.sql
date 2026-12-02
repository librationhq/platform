-- 0153_a_page_retires_when_a_named_human_closes_its_work.sql: issue #1066,
-- first slice (DD-011, DD-020); renumbered at landing with its ledger if
-- needed. Expand-only: retirement columns and CHECKs on spine.pages; a guard
-- (born open; keeps the identity it was born with; retired once from open, as
-- it stands, in a named human's name on its own closed high-need follow-up,
-- stamped after the row lock, then fixed but for its deadline); a belt refusing
-- a retired page any new attempt, escalation row or phase (settling one stays
-- allowed). Both read a pinned search path, so a session's cannot change them.

BEGIN;

-- (1)
ALTER TABLE spine.pages
    ADD COLUMN retired_at  timestamptz,
    ADD COLUMN retired_by  text,
    ADD COLUMN retired_act text;

-- (2)
ALTER TABLE spine.pages ADD CONSTRAINT pages_retired_together CHECK (
    (retired_at IS NULL AND retired_by IS NULL AND retired_act IS NULL)
    OR (retired_at IS NOT NULL AND retired_by IS NOT NULL
        AND retired_act IS NOT NULL));

ALTER TABLE spine.pages ADD CONSTRAINT pages_not_acked_and_retired CHECK (
    acked_at IS NULL OR retired_at IS NULL);

ALTER TABLE spine.pages ADD CONSTRAINT pages_retired_act_is_its_kinds CHECK (
    retired_act IS NULL
    OR (subject_kind = 'restore_reach_high_need' AND retired_act = 'restore_reach.resolved')
    OR (subject_kind = 'escalation_task' AND retired_act = 'escalation.stale_resolved')
    OR (subject_kind = 'appeal_unanswered' AND retired_act = 'appeal.answered')
    OR (subject_kind = 'record_request_unanswered' AND retired_act = 'record_request.answered')
    OR (subject_kind = 'record_request_flood' AND retired_act = 'record_request.flood_closed')
    OR (subject_kind = 'fold_quarantine' AND retired_act = 'quarantine.readmitted')
    OR (subject_kind = 'emergency_handoff' AND retired_act = 'emergency_handoff.human_confirmed'));

-- (3)
CREATE FUNCTION spine.a_page_retires_only_on_closed_work()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
DECLARE
    kept spine.pages;
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.retired_at IS NOT NULL OR NEW.retired_by IS NOT NULL
           OR NEW.retired_act IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', MESSAGE =
                'a page is born open: it carries no retirement (issue #1066)';
        END IF;
        RETURN NEW;
    END IF;
    -- Every column but these seven, and any column added later, is the page's
    -- identity: what it was sent about, to whom, and when.
    kept := NEW;
    kept.ack_deadline := OLD.ack_deadline;
    kept.acked_at := OLD.acked_at;
    kept.acked_by := OLD.acked_by;
    kept.stale_sealed_at := OLD.stale_sealed_at;
    kept.retired_at := OLD.retired_at;
    kept.retired_by := OLD.retired_by;
    kept.retired_act := OLD.retired_act;
    IF kept IS DISTINCT FROM OLD THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', MESSAGE =
            'a page keeps the subject, card, seat, channel and send time it '
            'was born with (issue #1066)';
    END IF;
    IF OLD.retired_at IS NOT NULL THEN
        IF (NEW.retired_at, NEW.retired_by, NEW.retired_act, NEW.acked_at,
            NEW.acked_by, NEW.stale_sealed_at) IS DISTINCT FROM
           (OLD.retired_at, OLD.retired_by, OLD.retired_act, OLD.acked_at,
            OLD.acked_by, OLD.stale_sealed_at) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation', MESSAGE =
                'a retired page stays as it was retired: its retirement, '
                'acknowledgement and stale stamp do not change (issue #1066)';
        END IF;
        RETURN NEW;
    END IF;
    IF NEW.retired_at IS NULL AND NEW.retired_by IS NULL
       AND NEW.retired_act IS NULL THEN
        RETURN NEW;
    END IF;
    IF OLD.acked_at IS NOT NULL OR NEW.acked_at IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', MESSAGE =
            'an acknowledged page is not retired (issue #1066)';
    END IF;
    IF (NEW.ack_deadline, NEW.stale_sealed_at) IS DISTINCT FROM
       (OLD.ack_deadline, OLD.stale_sealed_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', MESSAGE =
            'a page retires as it stands: its deadline, acknowledgement and '
            'stale stamp do not move in the retiring update (issue #1066)';
    END IF;
    IF spine.is_visible_text(NEW.retired_by) IS NOT TRUE THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', MESSAGE =
            'a page is retired in a named human''s name (issue #1066)';
    END IF;
    IF NEW.subject_kind <> 'restore_reach_high_need' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', MESSAGE =
            'no closing act is wired for this kind yet (issue #1066)';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM spine.restore_reach_tasks r
                   WHERE r.tenant_id = NEW.tenant_id
                     AND r.task_id = NEW.subject_id
                     AND r.high_need
                     AND r.resolved_at IS NOT NULL
                     AND r.resolved_by = NEW.retired_by) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', MESSAGE =
            'a high-need page is retired only once its follow-up is closed, '
            'in the name of the human who closed it (issue #1066)';
    END IF;
    NEW.retired_at := pg_catalog.clock_timestamp();
    RETURN NEW;
END $$;

CREATE TRIGGER a_page_retires_only_on_closed_work
    BEFORE INSERT OR UPDATE ON spine.pages
    FOR EACH ROW EXECUTE FUNCTION spine.a_page_retires_only_on_closed_work();
ALTER TABLE spine.pages
    ENABLE ALWAYS TRIGGER a_page_retires_only_on_closed_work;

-- (4)
CREATE FUNCTION spine.a_retired_page_is_not_delivered()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF NEW.phase IS NOT DISTINCT FROM OLD.phase THEN
            RETURN NEW;
        END IF;
    END IF;
    IF EXISTS (SELECT 1 FROM spine.pages p
               WHERE p.tenant_id = NEW.tenant_id AND p.page_id = NEW.page_id
                 AND p.retired_at IS NOT NULL) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation', MESSAGE =
            'a retired page is not delivered, escalated or moved: a named '
            'human closed its work (issue #1066)';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER a_retired_page_gets_no_attempt
    BEFORE INSERT ON spine.page_delivery_attempts
    FOR EACH ROW EXECUTE FUNCTION spine.a_retired_page_is_not_delivered();
ALTER TABLE spine.page_delivery_attempts
    ENABLE ALWAYS TRIGGER a_retired_page_gets_no_attempt;

CREATE TRIGGER a_retired_page_is_not_escalated
    BEFORE INSERT OR UPDATE OF phase ON spine.page_deliveries
    FOR EACH ROW EXECUTE FUNCTION spine.a_retired_page_is_not_delivered();
ALTER TABLE spine.page_deliveries
    ENABLE ALWAYS TRIGGER a_retired_page_is_not_escalated;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
