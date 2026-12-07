-- 0153_appeal_answered_requires_sealed_event.sql — issue #696 (logical slot
-- 0170; physical number 0153 is the next free one on this change's base and
-- is re-keyed at landing together with its ledger and schema_migrations row if
-- another migration lands first).
--
-- WHY. An appeal cannot be marked answered without its matching sealed human
-- `appeal.answered` act: "The refusal is the schema's, so that code which
-- forgets cannot do it either" (issue #696). Without this trigger, a bare
-- `UPDATE spine.appeals SET state = 'answered', answer_class = ...,
-- answered_by = ...` commits and is then frozen forever by 0112
-- (`an_appeal_is_not_removed`), trapping the appeal as an unclosable zombie
-- escalation (`open_appeals` hides it, `/answer` returns 409, while the appeal
-- clock keeps it escalated and paged).
--
-- WHAT THIS ADDS, expand-only:
--   spine.an_appeal_answer_requires_sealed_event(), an AFTER INSERT OR UPDATE
--   row trigger on spine.appeals, ENABLE ALWAYS (so replica mode does not
--   bypass it), invoker on a pinned search_path (`pg_catalog, pg_temp`), with
--   PUBLIC execution revoked.
--   Using AFTER INSERT OR UPDATE guarantees table CHECK constraints
--   (`answered_is_sealed`, `appeals_answer_class_check`) and 0112's BEFORE
--   trigger (`an_appeal_is_not_removed`) fire first with their own names.
--   When a row enters `state = 'answered'` (INSERT with `state = 'answered'`
--   or UPDATE from a non-answered state), the trigger refuses with ERRCODE
--   23514 (check_violation) naming `appeal_answered_requires_sealed_event`
--   unless:
--     1. `answered_by` names a seat in `spine.operators` for `NEW.tenant_id`;
--     2. a matching, foldable, due, non-quarantined human `appeal.answered`
--        event exists in `spine.event_staging` for `(NEW.tenant_id,
--        NEW.appeal_id::text)` matching `NEW.card_id`, `NEW.answer_class`,
--        exact `_actor` keys `{"type", "ref"}` with `type = 'human'` and
--        visible `ref = NEW.answered_by`, finite `created_at` that is either
--        due (`<= clock_timestamp()`) or inherited verbatim via 0143's
--        monotonic drag from a prior non-quarantined, unfolded staging row on
--        the same appeal and card (`card_id IS NOT DISTINCT FROM NEW.card_id`,
--        `literal IN ('appeal.opened', 'appeal.routed',
--        'report.stale_escalated')`, `NOT folded`, `staging_seq <
--        _ans.staging_seq`, finite `created_at <= clock_timestamp() +
--        interval '2 days'`; read-side `escalation.sealed_appeal_answer_sql`
--        still keeps strict `<= clock_timestamp()` so no future-dated row
--        closes escalation, silences paging, or renders on her receipt until
--        it is due to fold),
--        `(card_id IS NOT NULL OR payload ? 'scope')`, visible `reason`, and
--        (for `record_expired`) visible `policy`;
--     3. if that staging row already has `folded = true`, a matching sealed
--        human `appeal.answered` row exists in `spine.events` bound to the
--        same `reason` and (for `record_expired`) visible `policy`.
--
-- No existing constraint, policy, trigger, or privilege is weakened or
-- widened. Existing answered rows are not rewritten.

BEGIN;

CREATE FUNCTION spine.an_appeal_answer_requires_sealed_event()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF NEW.state = 'answered'
       AND (TG_OP = 'INSERT' OR OLD.state IS DISTINCT FROM 'answered') THEN
        IF NEW.answer_class IS NULL
           OR NEW.answered_by IS NULL
           OR NOT EXISTS (
               SELECT 1
               FROM spine.operators _ans_op
               WHERE _ans_op.tenant_id = NEW.tenant_id
                 AND _ans_op.handle = NEW.answered_by
           )
           OR NOT EXISTS (
               SELECT 1
               FROM spine.event_staging _ans
               WHERE _ans.tenant_id = NEW.tenant_id
                 AND _ans.card_id IS NOT DISTINCT FROM NEW.card_id
                 AND _ans.literal = 'appeal.answered'
                 AND pg_catalog.isfinite(_ans.created_at)
                 AND (_ans.created_at <= pg_catalog.clock_timestamp()
                      OR EXISTS (
                          SELECT 1
                          FROM spine.event_staging _prior
                          WHERE _prior.tenant_id = _ans.tenant_id
                            AND _prior.card_id IS NOT DISTINCT FROM NEW.card_id
                            AND _prior.payload->>'appeal_id' = NEW.appeal_id::text
                            AND _prior.staging_seq < _ans.staging_seq
                            AND _prior.literal IN ('appeal.opened', 'appeal.routed', 'report.stale_escalated')
                            AND NOT _prior.folded
                            AND pg_catalog.isfinite(_prior.created_at)
                            AND _prior.created_at <= pg_catalog.clock_timestamp() + interval '2 days'
                            AND _ans.created_at = _prior.created_at
                            AND NOT EXISTS (
                                SELECT 1
                                FROM spine.staging_quarantine _pq
                                WHERE _pq.tenant_id = _prior.tenant_id
                                  AND _pq.staging_row->>'staging_id' = _prior.staging_id::text
                            )
                      ))
                 AND (_ans.card_id IS NOT NULL OR (_ans.payload ? 'scope'))
                 AND pg_catalog.jsonb_typeof(_ans.payload->'appeal_id') = 'string'
                 AND _ans.payload->>'appeal_id' = NEW.appeal_id::text
                 AND pg_catalog.jsonb_typeof(_ans.payload->'outcome') = 'string'
                 AND _ans.payload->>'outcome' = NEW.answer_class
                 AND pg_catalog.jsonb_typeof(_ans.payload->'_actor') = 'object'
                 AND ((_ans.payload->'_actor') - 'type' - 'ref') = '{}'::jsonb
                 AND pg_catalog.jsonb_typeof(_ans.payload->'_actor'->'type') = 'string'
                 AND _ans.payload->'_actor'->>'type' = 'human'
                 AND pg_catalog.jsonb_typeof(_ans.payload->'_actor'->'ref') = 'string'
                 AND _ans.payload->'_actor'->>'ref' = NEW.answered_by
                 AND spine.is_visible_text(_ans.payload->'_actor'->>'ref')
                 AND pg_catalog.jsonb_typeof(_ans.payload->'reason') = 'string'
                 AND spine.is_visible_text(_ans.payload->>'reason')
                 AND (NEW.answer_class <> 'record_expired'
                      OR (pg_catalog.jsonb_typeof(_ans.payload->'policy') = 'string'
                          AND spine.is_visible_text(_ans.payload->>'policy')))
                 AND NOT EXISTS (
                     SELECT 1
                     FROM spine.staging_quarantine _ans_q
                     WHERE _ans_q.tenant_id = _ans.tenant_id
                       AND _ans_q.staging_row->>'staging_id' = _ans.staging_id::text
                 )
                 AND (NOT _ans.folded OR EXISTS (
                     SELECT 1
                     FROM spine.events _ans_ev
                     WHERE _ans_ev.tenant_id = _ans.tenant_id
                       AND _ans_ev.card_id IS NOT DISTINCT FROM _ans.card_id
                       AND _ans_ev.literal = 'appeal.answered'
                       AND _ans_ev.actor_type = 'human'
                       AND _ans_ev.actor_ref = NEW.answered_by
                       AND spine.is_visible_text(_ans_ev.actor_ref)
                       AND pg_catalog.jsonb_typeof(_ans_ev.payload->'appeal_id') = 'string'
                       AND _ans_ev.payload->>'appeal_id' = NEW.appeal_id::text
                       AND pg_catalog.jsonb_typeof(_ans_ev.payload->'outcome') = 'string'
                       AND _ans_ev.payload->>'outcome' = NEW.answer_class
                       AND pg_catalog.jsonb_typeof(_ans_ev.payload->'reason') = 'string'
                       AND spine.is_visible_text(_ans_ev.payload->>'reason')
                       AND _ans_ev.payload->>'reason' = _ans.payload->>'reason'
                       AND (NEW.answer_class <> 'record_expired'
                            OR (pg_catalog.jsonb_typeof(_ans_ev.payload->'policy') = 'string'
                                AND spine.is_visible_text(_ans_ev.payload->>'policy')
                                AND _ans_ev.payload->>'policy' = _ans.payload->>'policy'))
                 ))
           ) THEN
            RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = TG_NAME,
                MESSAGE = TG_NAME || ': an appeal may be marked answered only '
                    'together with a matching, due, non-quarantined human '
                    'appeal.answered event by a named seat of this campus '
                    '(issue #696)';
        END IF;
    END IF;
    RETURN NULL;
END $$;

REVOKE ALL ON FUNCTION spine.an_appeal_answer_requires_sealed_event() FROM PUBLIC;

CREATE TRIGGER appeal_answered_requires_sealed_event
    AFTER INSERT OR UPDATE ON spine.appeals
    FOR EACH ROW EXECUTE FUNCTION spine.an_appeal_answer_requires_sealed_event();
ALTER TABLE spine.appeals
    ENABLE ALWAYS TRIGGER appeal_answered_requires_sealed_event;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
