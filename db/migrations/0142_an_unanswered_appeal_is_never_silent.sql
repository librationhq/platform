-- 0142_an_unanswered_appeal_is_never_silent.sql — issue #634: an appeal that
-- nobody has answered is escalated on its own clock, and stays escalated until
-- a named human answers it. The number is the next free one on main today; the
-- lander re-keys this file, its schema_migrations row and test_migrations.py's
-- two entries for it together if another unit lands first.
--
-- WHAT THIS ADDS, expand-only, on a database that may already hold open
-- appeals and open escalation tasks:
--   (1) spine.appeal_clocks: the appeal's own clock, at most one row per
--       appeal. open_appeal writes it in her contest's own transaction, from
--       the moment the door received her contest; the worker's appeal_clock
--       organ writes the escalation into it once, when the clock runs out.
--       The sweep never needs the row to see an appeal (it reads
--       spine.appeals and LEFT JOINs this), so an appeal opened before this
--       file is clocked from its own created_at.
--       THERE IS NO CLOSE FIELD. An escalation is open exactly while
--       escalated_at is set and the appeal is unanswered (0004's state,
--       which 0112 makes permanent): her answer is the only road that ends
--       it, and no reader can disagree with another about whether it ended.
--       NO FOREIGN KEY INTO spine.appeals: one would make TRUNCATE of the
--       appeals refuse before 0112's own truncate guard speaks, and the
--       floor's own witness of the appeal's permanence asserts that guard.
--       The guard below checks instead that the appeal exists in the clock's
--       own campus; appeals are never removed (0112), so a clock cannot be
--       orphaned, and every reader starts from spine.appeals.
--   (2) the guard, ENABLE ALWAYS (so replica mode does not turn it off): a
--       clock row is never deleted or truncated, never re-keyed, its start
--       is never inserted after the database's clock and only moves
--       earlier, an escalation once written is never withdrawn or
--       rewritten, a first escalation is dated neither after the database's
--       clock nor before her start, and a clock names an appeal of its own
--       campus. Every instant lies in [2000-01-01, 2100-01-01) and the
--       recorded clock is a whole number of minutes from 1 to 1440: the
--       table admits only what every reader holds (round one of the
--       attack; the cure's ADMITTED-VALUES list names each column).
--   (3) the clock's value: send_policy_value_is_typed restated whole from its
--       newest statement (0136), every arm byte-identical, one arm added, its
--       value a whole number of minutes from 1 to 1440, so that no setting
--       keeps an unanswered appeal silent for more than a day; and its first
--       row, PROVISIONAL (exchange/PROVISIONAL_SETTINGS.md, PS-119).
--   (4) the page lane's subject list restated whole from its newest
--       statement (0127), one subject appended: a page for an unanswered
--       appeal names the appeal (subject_id = appeal_id).
-- It changes no existing row, column, trigger, literal or index:
-- spine.escalation_tasks, cards.stale_pending and stale_blocks_terminals are
-- untouched, so the appeal's escalation blocks no terminal of the card and a
-- closed case carries it. The seal reuses report.stale_escalated (0002); no
-- literal is added.

BEGIN;

-- (1)
CREATE TABLE spine.appeal_clocks (
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    appeal_id     uuid NOT NULL,
    started_at    timestamptz NOT NULL DEFAULT now(),
    escalated_at  timestamptz,
    clock_minutes numeric,
    clock_version integer,
    PRIMARY KEY (tenant_id, appeal_id),
    CONSTRAINT appeal_clock_escalation_is_whole CHECK (
        (escalated_at IS NULL) = (clock_minutes IS NULL)
        AND (escalated_at IS NULL) = (clock_version IS NULL)),
    -- (round one of the attack, D3) the clock that ran is the policy's own
    -- number, so it admits exactly what the policy admits: a WHOLE number
    -- of minutes from 1 to 1440. NaN (which numeric orders above every
    -- number, so `> 0` admitted it), ±Infinity, 1e-400, a fraction and
    -- 1441 are refused here as there.
    CONSTRAINT appeal_clock_minutes_in_bounds CHECK (
        clock_minutes IS NULL
        -- two comparisons, never BETWEEN: PostgreSQL regroups a BETWEEN on a
        -- logical restore, and the dump of a restored database must equal
        -- the dump of its source (test_hardener_names_its_catalogs).
        OR (clock_minutes >= 1
            AND clock_minutes <= 1440
            AND scale(clock_minutes) = 0)),
    -- (round one of the attack, D1) every instant inside the range every
    -- reader holds, in the form 0048 to 0054 give their instants: no
    -- contest predates the product, and a start moved earlier but above
    -- this floor only makes her appeal due sooner (never silent). Before,
    -- `isfinite` admitted a start before year one, which the sweep's fetch
    -- could not load: one row silenced every appeal on the campus.
    CONSTRAINT appeal_clock_instants_in_range CHECK (
        started_at >= '2000-01-01Z' AND started_at < '2100-01-01Z'
        AND (escalated_at IS NULL
             OR (escalated_at >= '2000-01-01Z'
                 AND escalated_at < '2100-01-01Z')))
);

ALTER TABLE spine.appeal_clocks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.appeal_clocks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.appeal_clocks
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

CREATE INDEX appeal_clocks_escalated
    ON spine.appeal_clocks (tenant_id) WHERE escalated_at IS NOT NULL;

-- (2)
CREATE FUNCTION spine.an_appeal_clock_runs_toward_her()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    first_escalation boolean;
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an appeal''s clock is kept: removing it would return '
                      'an unanswered appeal to silence (issue #634)';
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF NOT EXISTS (SELECT 1 FROM spine.appeals a
                       WHERE a.tenant_id = NEW.tenant_id
                         AND a.appeal_id = NEW.appeal_id) THEN
            RAISE EXCEPTION USING ERRCODE = 'foreign_key_violation',
                MESSAGE = 'an appeal''s clock names an appeal of its own '
                          'campus';
        END IF;
        -- (round one of the attack, D2) a clock never starts in the
        -- future, beyond the escalation's one second of skew: a start
        -- ahead of the database's clock kept an overdue appeal's
        -- escalation refused as "before her clock started", on every
        -- beat. The door writes the earlier of its own time and the
        -- database's clock (`escalation.start_appeal_clock`), so it is
        -- never refused here.
        IF NEW.started_at > clock_timestamp() + interval '1 second' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an appeal''s clock does not start after the '
                          'database''s clock: started in the future, it '
                          'would keep her waiting longer than her clock';
        END IF;
        first_escalation := NEW.escalated_at IS NOT NULL;
    ELSE
        IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
           OR NEW.appeal_id IS DISTINCT FROM OLD.appeal_id THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an appeal''s clock is not re-keyed';
        END IF;
        IF NEW.started_at > OLD.started_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an appeal''s clock never starts later: moved '
                          'later, it would keep her waiting longer than her '
                          'clock';
        END IF;
        IF OLD.escalated_at IS NOT NULL
           AND (NEW.escalated_at IS DISTINCT FROM OLD.escalated_at
                OR NEW.clock_minutes IS DISTINCT FROM OLD.clock_minutes
                OR NEW.clock_version IS DISTINCT FROM OLD.clock_version) THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an appeal''s escalation is not withdrawn or '
                          'rewritten: only her answer ends it';
        END IF;
        first_escalation := NEW.escalated_at IS NOT NULL
                            AND OLD.escalated_at IS NULL;
    END IF;
    -- A FIRST escalation (a row written escalated, or one escalated where it
    -- was not) is dated by the database's clock: never after it, beyond one
    -- second of skew between the writer's reading of the clock and this
    -- statement's (the sweep writes now(), which is never after
    -- clock_timestamp()), and never before her clock started. A row dated in
    -- the future would be listed and paged with no clock run out. That the
    -- sweep's seal accompanies it is not the schema's to know: a write dated
    -- now by the application's role still opens an unsealed escalation
    -- (listed and paged, never silent).
    IF first_escalation THEN
        IF NEW.escalated_at > clock_timestamp() + interval '1 second' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an appeal''s escalation is not dated after the '
                          'database''s clock: no clock has run out in the '
                          'future';
        END IF;
        IF NEW.escalated_at < NEW.started_at THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'an appeal''s escalation is not dated before her '
                          'clock started';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER an_appeal_clock_runs_toward_her
    BEFORE INSERT OR UPDATE OR DELETE ON spine.appeal_clocks
    FOR EACH ROW EXECUTE FUNCTION spine.an_appeal_clock_runs_toward_her();
ALTER TABLE spine.appeal_clocks
    ENABLE ALWAYS TRIGGER an_appeal_clock_runs_toward_her;
CREATE TRIGGER an_appeal_clock_runs_toward_her_by_truncate
    BEFORE TRUNCATE ON spine.appeal_clocks
    FOR EACH STATEMENT EXECUTE FUNCTION spine.an_appeal_clock_runs_toward_her();
ALTER TABLE spine.appeal_clocks
    ENABLE ALWAYS TRIGGER an_appeal_clock_runs_toward_her_by_truncate;

-- (3) the typed-value allowlist, restated whole from its newest statement
-- (0136), every prior arm byte-identical, one arm added in
-- waiting_card_escalation's shape; then its first row, PROVISIONAL (ruling 72;
-- exchange/PROVISIONAL_SETTINGS.md, PS-119).
ALTER TABLE spine.send_policy DROP CONSTRAINT send_policy_value_is_typed;
ALTER TABLE spine.send_policy ADD CONSTRAINT send_policy_value_is_typed CHECK (
    (policy_key = 'global_send_freeze'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'frozen'
        AND jsonb_typeof(value->'frozen') = 'boolean')
    OR (policy_key = 'blast_radius_cap'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'cap'
        AND jsonb_typeof(value->'cap') = 'number')
    OR (policy_key = 'fallback_cascade_window'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric >= 0)
    OR (policy_key = 'quiet_hours'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'start' AND value ? 'end'
        AND jsonb_typeof(value->'start') = 'string'
        AND jsonb_typeof(value->'end') = 'string'
        AND value->>'start' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'
        AND value->>'end' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$')
    OR (policy_key = 'page_fetch_suppression'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'seconds'
        AND jsonb_typeof(value->'seconds') = 'number'
        AND (value->>'seconds')::numeric >= 0)
    OR (policy_key = 'ai_spend_ceiling'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'usd_month'
        AND value ? 'usd_per_mtok_in'
        AND value ? 'usd_per_mtok_out'
        AND jsonb_typeof(value->'usd_month') = 'number'
        AND jsonb_typeof(value->'usd_per_mtok_in') = 'number'
        AND jsonb_typeof(value->'usd_per_mtok_out') = 'number'
        AND (value->>'usd_month')::numeric >= 0
        AND (value->>'usd_per_mtok_in')::numeric >= 0
        AND (value->>'usd_per_mtok_out')::numeric >= 0)
    OR (policy_key IN ('channel_timeout_sms', 'channel_timeout_email')
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric > 0)
    OR (policy_key IN ('restore_reach_opens_at_timeout',
                       'high_need_pages_at_timeout')
        AND jsonb_typeof(value) = 'object'
        AND value ? 'immediate'
        AND jsonb_typeof(value->'immediate') = 'boolean')
    OR (policy_key = 'approval_escalation'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'urgent_minutes'
        AND value ? 'routine_minutes'
        AND jsonb_typeof(value->'urgent_minutes') = 'number'
        AND jsonb_typeof(value->'routine_minutes') = 'number'
        AND (value->>'urgent_minutes')::numeric > 0
        AND (value->>'routine_minutes')::numeric > 0)
    OR (policy_key = 'waiting_card_escalation'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric > 0)    -- R-3 (2026-08-28): the campus's answering window — HIS numbers.
    OR (policy_key = 'campus_window'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'open_local' AND value ? 'close_local'
        AND value ? 'days'
        AND jsonb_typeof(value->'open_local') = 'string'
        AND jsonb_typeof(value->'close_local') = 'string'
        AND value->>'open_local' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'
        AND value->>'close_local' ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'
        AND jsonb_typeof(value->'days') = 'string'
        AND value->>'days' IN ('weekdays', 'every_day'))
    -- the page lane (0120): the on-call ack clock
    OR (policy_key = 'oncall_page_ack'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric > 0)
    -- PG-2: the named backup's ack clock (register row PS-118)
    OR (policy_key = 'oncall_backup_ack'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric > 0)
    -- #634: the appeal's answer clock (register row PS-119), bounded ABOVE
    -- by one day (1440 minutes): no setting, written by any role, keeps an
    -- unanswered appeal silent for more than a day. A longer clock is a new
    -- migration, a visible act, never a row edit (decided 2026-11-22 under
    -- the founder's standing delegation: it widens a protection).
    -- (Round one of the attack, D3: and BELOW by one whole minute, in whole
    -- minutes only, its one field alone. 1e-400 was admitted and read as
    -- 0.0; a fraction passes through a float in every seal's fold, so the
    -- seal would not record the number that ran.)
    OR (policy_key = 'appeal_answer_escalation'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND value - 'minutes' = '{}'::jsonb
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric >= 1
        AND (value->>'minutes')::numeric <= 1440
        AND scale((value->>'minutes')::numeric) = 0)
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('appeal_answer_escalation', '{"minutes": 240}', 1,
   'PROVISIONAL (issue #634; register row PS-119; fictional campuses only, '
   'ruling 209): the waiting-card clock''s 240 minutes '
   '(waiting_card_escalation, founder RATIFIED 2026-08-28) borrowed for the '
   'appeal''s answer clock. Ruling 349 has the clock for an appeal settled '
   'inside rulings 340 and 359; his own number supersedes this by a new '
   'version of this row before real use.',
   '2026-11-22');

-- (4) the page lane's subject list, restated whole from its newest statement
-- (0127), one value appended.
ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
 subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff','appeal_unanswered'));

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0142', '(computed by the apply harness at apply time)');

COMMIT;
