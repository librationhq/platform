-- a_report_nobody_opened_pages_the_on_call — issue #892, slice one: the
-- unread-report clock. (Referred to everywhere by this stem, never by its
-- number: changes ahead of it in the queue carry migrations too, so the
-- number is taken at the landing and may move again. It was 0144 until
-- main's #885 landed its own 0144; it is 0145 now.)
--
-- THE PROMISE, NO WIDER THAN IT IS: within 15 minutes plus one beat of her
-- arrival, a member-door report that no signed-in seat has opened yields one
-- page to the on-call contact in force, at any hour, where a contact exists
-- and no send freeze stands. After a seat opens it, only the existing
-- 240-minute waiting clock runs, and it pages after hours only.
--
-- WHAT IS HERE, AND WHY NOTHING IS ON THE DOOR'S PATH. Her report's own
-- transaction gains no statement: no clock row is written at intake and no
-- trigger sits on `spine.reports`. The worker's `unread` organ
-- (`packages/spine/unread.py`) finds due reports by reading the reports
-- LEFT JOIN this clock, so a missing clock row is due like any other. A
-- guard on these tables can refuse a clock write, never her report (the
-- attack on the design measured both doors answering 500 when a clock
-- row's guard sat inside her transaction).
--
--   * spine.unread_batches — one row per page the organ writes: the cards
--     it covers (appended to only while its page has not yet been tried
--     on the wire: one page per beat, the founder's ruling), the queued
--     count, the clock that ran. Kept: no delete, a page named once, a
--     card list that only grows.
--   * spine.open_clocks — one row per member-door card the organ or a seat
--     has met: the seat's explicit open (once recorded, it stands) and the
--     newest batch that covered the card. Kept: no delete, no rewind.
--   * spine.pages gains the subject `unread_reports` (its subject is a
--     batch; the page is card-free, scope `system`, as 0120 admits).
--   * spine.send_policy gains `unread_report_page`, whole minutes from 1
--     to 240: the founder's number, "15 min, any hour" (issue #563, the
--     comment recording his sitting of 24 November), provisional under ruling 209. 240 is his ratified
--     waiting clock: this clock can never run later than that one.
--   * spine.event_literals gains `card.opened`: a witnessed seat opened a
--     member's card (a HUMAN act; `store/fold.py` refuses it unattributed).
--     It names the seat, never a class word about her.
BEGIN;

-- ── the batches ────────────────────────────────────────────────────────
CREATE TABLE spine.unread_batches (
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    batch_id      uuid NOT NULL DEFAULT gen_random_uuid(),
    -- the moment the row is written, under the organ's campus lock: never
    -- the transaction's start (now()), which a worker set aside between its
    -- start and that lock would make older than a batch written before it
    formed_at     timestamptz NOT NULL DEFAULT clock_timestamp(),
    card_ids      uuid[] NOT NULL DEFAULT '{}',
    queued_count  integer NOT NULL DEFAULT 0,
    clock_minutes integer NOT NULL,
    clock_version integer NOT NULL,
    page_id       uuid,
    -- round three of the attack: the moment its page ENDED because nothing
    -- it named still waits (every report opened or closed, and no queued
    -- report it counted still in line). Once set it stands; an ended page
    -- is owed nothing (no text, no stale seal, no backup, no manual path)
    -- and takes no report in.
    ended_at      timestamptz,
    PRIMARY KEY (batch_id),
    CONSTRAINT unread_batch_tenant_key UNIQUE (tenant_id, batch_id),
    CONSTRAINT unread_batch_queued_is_a_count CHECK (queued_count >= 0),
    -- two comparisons, never BETWEEN (a restored dump regroups BETWEEN)
    CONSTRAINT unread_batch_clock_in_bounds CHECK (
        clock_minutes >= 1 AND clock_minutes <= 240),
    CONSTRAINT unread_batch_ends_only_a_page CHECK (
        ended_at IS NULL OR page_id IS NOT NULL)
);

ALTER TABLE spine.unread_batches ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.unread_batches FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.unread_batches
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

CREATE INDEX unread_batches_newest ON spine.unread_batches (tenant_id, formed_at);

CREATE FUNCTION spine.an_unread_batch_is_kept()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an unread batch is kept: removing it would hide that '
                      'the on-call was paged about these reports (issue #892)';
    END IF;
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.batch_id IS DISTINCT FROM OLD.batch_id
       OR NEW.formed_at IS DISTINCT FROM OLD.formed_at
       OR NEW.clock_minutes IS DISTINCT FROM OLD.clock_minutes
       OR NEW.clock_version IS DISTINCT FROM OLD.clock_version
       OR (OLD.page_id IS NOT NULL
           AND NEW.page_id IS DISTINCT FROM OLD.page_id)
       OR (OLD.ended_at IS NOT NULL
           AND (NEW.ended_at IS DISTINCT FROM OLD.ended_at
                OR NEW.card_ids IS DISTINCT FROM OLD.card_ids
                OR NEW.queued_count IS DISTINCT FROM OLD.queued_count))
       OR NOT (NEW.card_ids @> OLD.card_ids) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an unread batch only grows: its cards are never '
                      'removed, its page, once named, never changes, and a '
                      'page that ended stands ended and takes nothing in';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER unread_batch_is_kept
    BEFORE UPDATE OR DELETE ON spine.unread_batches
    FOR EACH ROW EXECUTE FUNCTION spine.an_unread_batch_is_kept();
ALTER TABLE spine.unread_batches ENABLE ALWAYS TRIGGER unread_batch_is_kept;
CREATE TRIGGER unread_batch_is_not_truncated
    BEFORE TRUNCATE ON spine.unread_batches
    FOR EACH STATEMENT EXECUTE FUNCTION spine.an_unread_batch_is_kept();
ALTER TABLE spine.unread_batches ENABLE ALWAYS TRIGGER unread_batch_is_not_truncated;

-- ── the clocks ─────────────────────────────────────────────────────────
CREATE TABLE spine.open_clocks (
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id       uuid NOT NULL,
    first_seen_at timestamptz NOT NULL DEFAULT now(),
    opened_at     timestamptz,
    opened_by     text,
    batch_id      uuid,
    PRIMARY KEY (tenant_id, card_id),
    CONSTRAINT open_clocks_card_fkey FOREIGN KEY (tenant_id, card_id)
        REFERENCES spine.cards (tenant_id, card_id),
    CONSTRAINT open_clocks_batch_fkey FOREIGN KEY (tenant_id, batch_id)
        REFERENCES spine.unread_batches (tenant_id, batch_id),
    CONSTRAINT open_clock_open_is_whole CHECK (
        (opened_at IS NULL) = (opened_by IS NULL)),
    CONSTRAINT open_clock_opener_is_a_name CHECK (
        opened_by IS NULL OR opened_by ~ '^[!-~]{1,64}$')
);

ALTER TABLE spine.open_clocks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.open_clocks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.open_clocks
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

CREATE INDEX open_clocks_by_batch ON spine.open_clocks (tenant_id, batch_id);

CREATE FUNCTION spine.an_open_clock_is_kept()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an open clock is kept: removing it would return an '
                      'unopened report to silence (issue #892)';
    END IF;
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.card_id IS DISTINCT FROM OLD.card_id
       OR NEW.first_seen_at IS DISTINCT FROM OLD.first_seen_at
       OR (OLD.opened_at IS NOT NULL
           AND (NEW.opened_at IS DISTINCT FROM OLD.opened_at
                OR NEW.opened_by IS DISTINCT FROM OLD.opened_by)) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an open, once recorded, stands: the seat that opened '
                      'a report and when are never rewritten or taken back';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER open_clock_is_kept
    BEFORE UPDATE OR DELETE ON spine.open_clocks
    FOR EACH ROW EXECUTE FUNCTION spine.an_open_clock_is_kept();
ALTER TABLE spine.open_clocks ENABLE ALWAYS TRIGGER open_clock_is_kept;
CREATE TRIGGER open_clock_is_not_truncated
    BEFORE TRUNCATE ON spine.open_clocks
    FOR EACH STATEMENT EXECUTE FUNCTION spine.an_open_clock_is_kept();
ALTER TABLE spine.open_clocks ENABLE ALWAYS TRIGGER open_clock_is_not_truncated;

-- ── the page's subject ─────────────────────────────────────────────────
ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
 subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff','appeal_unanswered','unread_reports'));

-- ── the clock's number ─────────────────────────────────────────────────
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
    -- issue #892: the unread-report clock, whole minutes from 1 to 240, its
    -- one field alone (0142's form). 240 is the ratified waiting clock: no
    -- setting, written by any role, lets an unopened member report wait
    -- longer for its first page than that clock already allows.
    OR (policy_key = 'unread_report_page'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND value - 'minutes' = '{}'::jsonb
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric >= 1
        AND (value->>'minutes')::numeric <= 240
        AND scale((value->>'minutes')::numeric) = 0)
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('unread_report_page', '{"minutes": 15}', 1,
   'founder: "15 min, any hour" (issue #563, the comment recording his sitting of '
   '24 November; the clock '
   'on a member-door report no signed-in seat has opened, issue #892). '
   'PROVISIONAL under ruling 209: binds the fictional campus; a real campus '
   'sets and ratifies its own at seating.',
   '2026-11-24');

-- ── the open's word ────────────────────────────────────────────────────
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES
  ('card.opened', 'card', 'unread-report-clock/v1',
   'issue #892: a witnessed seat opened a member-door card (the explicit '
   'act, POST /api/console/cards/{id}/open); sealed in the seat''s name, '
   'never a word about the report or the reporter');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0145', '(computed by the apply harness at apply time)');

COMMIT;
