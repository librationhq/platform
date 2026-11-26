-- 0147_anyone_can_ask_a_named_human.sql — issue #528 (slice 0 of #504): any
-- person may ask the campus's named shield officer what the campus holds or
-- did about her, and is answered by a named human on a clock. The number is
-- TAKEN AT THE LANDING, in the migration order: 0144 went to #885, 0145 to
-- #962 and 0146 to #957, so this one is 0147 (renumbered 0144 → 0145 on
-- 2026-11-26, and 0145 → 0147 at its turn in the order). If another
-- migration lands first it is renumbered again: the lander re-keys this
-- file, its schema_migrations row below and test_migrations.py's entries
-- for it (`ALLOWED_WEAKENINGS` and `KNOWN_WIDENINGS`, each keyed by the
-- number) together. Everything else names it by its stem.
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.record_requests: one row per question asked at `/ask`. It
--       holds the sha256 of her link's 32 random bytes and never the link;
--       her words until the scrub; the damper's content key of her words
--       while they are held (identical words inside the window are GROUPED
--       with an open request in the seats' list, `folded_into`, and nothing
--       else reads the group: round two, decision B);
--       whether her words tripped the wire (recorded, never acted on: no
--       report is filed from a question); which shield seat it is routed to;
--       the clock's escalation; the officer's recorded pass to the backup;
--       the interim and the final class and who gave each; the flood mark;
--       and the seal's salt: 32 random bytes, the key of every commitment a
--       seal or a page carries in this request's place (never its id, whose
--       first 8 hex are her short reference), held only here and removed with
--       her words (Buildout's decision on #528, 2026-11-25).
--       No contact is collected, so none is stored.
--   (2) the guard, ENABLE ALWAYS (so replica mode does not turn it off): a
--       row is never deleted or truncated and never re-keyed; the token hash,
--       the tripwire flag, the fold and the flood mark are written once, at
--       insert; the start only moves earlier; a request routed to the backup
--       never returns to the officer; an escalation, a pass, an interim and a
--       final answer are each written once (a final answer's moment may only
--       move earlier, which only removes her words sooner); her words may
--       only be removed, never rewritten, and only at the earlier of a final
--       answer plus 30 days and her request plus 90 days (both PROVISIONAL,
--       ruling 209; `packages/spine/record_requests.py` holds the same two
--       numbers and its witness drives both). The row and its state are kept.
--       The salt is written once, at insert, never rewritten, and removed
--       only by the scrub, at the same time; a CHECK holds it present exactly
--       while the row is unscrubbed, so the words never go without it and it
--       never goes while they are kept.
--   (3) the clock's value: send_policy_value_is_typed restated whole from its
--       newest statement (0142's an_unanswered_appeal_is_never_silent), every
--       arm byte-identical, one arm added in appeal_answer_escalation's
--       shape, and its first row, PROVISIONAL (ruling 209): 240 minutes.
--   (4) the page lane's subject list restated whole from its newest statement
--       (0142), two subjects appended: `record_request_unanswered` and
--       `record_request_flood`, whose subject_id is a commitment under the
--       request's salt (to the request; to the request that opened the flood
--       episode), never the request's id.
-- RESTATED LISTS, IN FLIGHT (named in the pull request): issue #892 restates
-- the same two lists (`unread_reports`, `unread_report_page`); whichever lands
-- second must carry the other's entries.
-- It changes no existing row, column, trigger, literal or index. The answer's
-- seal is `access.door_answered` (0002), card-less under card_scope's
-- existing arm (0136); no literal is added.

BEGIN;

-- (1)
CREATE TABLE spine.record_requests (
    tenant_id        uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    request_id       uuid NOT NULL DEFAULT gen_random_uuid(),
    token_hash       bytea NOT NULL,
    words            text,
    words_key        bytea,
    tripwire         boolean NOT NULL,
    created_at       timestamptz NOT NULL DEFAULT now(),
    routed_to        text NOT NULL DEFAULT 'shield_officer',
    escalated_at     timestamptz,
    clock_minutes    numeric,
    clock_version    integer,
    passed_at        timestamptz,
    passed_by        text,
    pass_reason      text,
    interim_class    text,
    interim_by       text,
    interim_at       timestamptz,
    final_class      text,
    final_by         text,
    final_at         timestamptz,
    folded_into      uuid,
    flood_of         uuid,
    flood_opens      boolean NOT NULL DEFAULT false,
    flood_closed_at  timestamptz,
    flood_closed_by  text,
    words_scrubbed_at timestamptz,
    seal_salt        bytea,
    PRIMARY KEY (tenant_id, request_id),
    CONSTRAINT record_request_token_is_unique UNIQUE (token_hash),
    CONSTRAINT record_request_token_is_a_sha256 CHECK (
        octet_length(token_hash) = 32),
    CONSTRAINT record_request_folds_into_its_campus FOREIGN KEY
        (tenant_id, folded_into)
        REFERENCES spine.record_requests (tenant_id, request_id),
    CONSTRAINT record_request_flood_is_its_campus FOREIGN KEY
        (tenant_id, flood_of)
        REFERENCES spine.record_requests (tenant_id, request_id),
    -- two comparisons, never BETWEEN: PostgreSQL regroups a BETWEEN on a
    -- logical restore (test_hardener_names_its_catalogs)
    CONSTRAINT record_request_words_are_bounded CHECK (
        words IS NULL
        OR (char_length(words) >= 1 AND char_length(words) <= 2000)),
    CONSTRAINT record_request_key_goes_with_the_words CHECK (
        (words IS NULL) = (words_key IS NULL)),
    CONSTRAINT record_request_scrub_removed_the_words CHECK (
        words_scrubbed_at IS NULL OR words IS NULL),
    -- the salt is held exactly while the row is unscrubbed: filed with it,
    -- and the scrub takes it (Buildout's decision on #528, 2026-11-25)
    CONSTRAINT record_request_salt_goes_with_the_scrub CHECK (
        (seal_salt IS NULL) = (words_scrubbed_at IS NOT NULL)),
    CONSTRAINT record_request_salt_is_32_bytes CHECK (
        seal_salt IS NULL OR octet_length(seal_salt) = 32),
    CONSTRAINT record_request_routed_to_a_shield_seat CHECK (
        routed_to IN ('shield_officer', 'shield_backup')),
    CONSTRAINT record_request_escalation_is_whole CHECK (
        (escalated_at IS NULL) = (clock_minutes IS NULL)
        AND (escalated_at IS NULL) = (clock_version IS NULL)),
    CONSTRAINT record_request_clock_in_bounds CHECK (
        clock_minutes IS NULL
        OR (clock_minutes >= 1
            AND clock_minutes <= 1440
            AND scale(clock_minutes) = 0)),
    CONSTRAINT record_request_pass_is_whole CHECK (
        (passed_at IS NULL) = (passed_by IS NULL)
        AND (passed_at IS NULL) = (pass_reason IS NULL)),
    CONSTRAINT record_request_pass_reason_is_known CHECK (
        pass_reason IS NULL
        OR pass_reason IN ('may_concern_me', 'conflict_of_interest',
                           'cannot_answer_in_time')),
    -- a pass goes to the backup; the clock goes to the backup only when an
    -- active seat holds the role (round two, decision A), so an escalated
    -- request may stay with the officer
    CONSTRAINT record_request_backup_holds_it CHECK (
        passed_at IS NULL OR routed_to = 'shield_backup'),
    CONSTRAINT record_request_interim_is_whole CHECK (
        (interim_class IS NULL) = (interim_by IS NULL)
        AND (interim_class IS NULL) = (interim_at IS NULL)),
    CONSTRAINT record_request_interim_class_is_known CHECK (
        interim_class IS NULL OR interim_class = 'proofing_needed'),
    CONSTRAINT record_request_final_is_whole CHECK (
        (final_class IS NULL) = (final_by IS NULL)
        AND (final_class IS NULL) = (final_at IS NULL)),
    CONSTRAINT record_request_final_class_is_known CHECK (
        final_class IS NULL
        OR final_class IN ('answered_after_proof', 'not_proved',
                           'not_a_record_request')),
    CONSTRAINT record_request_seats_are_names CHECK (
        (passed_by IS NULL OR passed_by ~ '^[!-~]{1,64}$')
        AND (interim_by IS NULL OR interim_by ~ '^[!-~]{1,64}$')
        AND (final_by IS NULL OR final_by ~ '^[!-~]{1,64}$')
        AND (flood_closed_by IS NULL OR flood_closed_by ~ '^[!-~]{1,64}$')),
    CONSTRAINT record_request_flood_close_is_whole CHECK (
        (flood_closed_at IS NULL) = (flood_closed_by IS NULL)
        AND (flood_closed_at IS NULL OR flood_opens)),
    CONSTRAINT record_request_flood_opener_is_its_own CHECK (
        NOT flood_opens OR flood_of = request_id),
    CONSTRAINT record_request_instants_in_range CHECK (
        created_at >= '2000-01-01Z' AND created_at < '2100-01-01Z'
        AND (escalated_at IS NULL
             OR (escalated_at >= '2000-01-01Z'
                 AND escalated_at < '2100-01-01Z'))
        AND (passed_at IS NULL
             OR (passed_at >= '2000-01-01Z' AND passed_at < '2100-01-01Z'))
        AND (interim_at IS NULL
             OR (interim_at >= '2000-01-01Z' AND interim_at < '2100-01-01Z'))
        AND (final_at IS NULL
             OR (final_at >= '2000-01-01Z' AND final_at < '2100-01-01Z')))
);

ALTER TABLE spine.record_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.record_requests FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.record_requests
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- the beat's two reads: the unanswered ones, and the words still held
CREATE INDEX record_requests_unanswered
    ON spine.record_requests (tenant_id, created_at)
    WHERE final_class IS NULL AND interim_class IS NULL;
CREATE INDEX record_requests_words_held
    ON spine.record_requests (tenant_id, created_at)
    WHERE words IS NOT NULL;
-- one open flood episode per campus at a time
CREATE UNIQUE INDEX record_requests_one_open_flood
    ON spine.record_requests (tenant_id)
    WHERE flood_opens AND flood_closed_at IS NULL;

-- (2)
CREATE FUNCTION spine.a_record_request_is_kept()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a record request is kept: removing it would erase '
                      'that a person asked a named human (issue #528)';
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF NEW.created_at > clock_timestamp() + interval '1 second' THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a record request does not start after the '
                          'database''s clock';
        END IF;
        IF NEW.routed_to <> 'shield_officer'
           OR NEW.escalated_at IS NOT NULL OR NEW.passed_at IS NOT NULL
           OR NEW.interim_class IS NOT NULL OR NEW.final_class IS NOT NULL
           OR NEW.flood_closed_at IS NOT NULL
           OR NEW.words_scrubbed_at IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a record request is filed waiting, with the '
                          'officer, unanswered';
        END IF;
        IF NEW.words IS NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a record request is filed with her words';
        END IF;
        RETURN NEW;
    END IF;
    -- UPDATE
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.request_id IS DISTINCT FROM OLD.request_id
       OR NEW.token_hash IS DISTINCT FROM OLD.token_hash
       OR NEW.tripwire IS DISTINCT FROM OLD.tripwire
       OR NEW.folded_into IS DISTINCT FROM OLD.folded_into
       OR NEW.flood_of IS DISTINCT FROM OLD.flood_of
       OR NEW.flood_opens IS DISTINCT FROM OLD.flood_opens THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a record request is not re-keyed, and its link, its '
                      'tripwire flag, its fold and its flood mark are written '
                      'once';
    END IF;
    IF NEW.created_at > OLD.created_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a record request never starts later: moved later, it '
                      'would keep her waiting longer than her clock';
    END IF;
    IF NEW.routed_to IS DISTINCT FROM OLD.routed_to
       AND NOT (OLD.routed_to = 'shield_officer'
                AND NEW.routed_to = 'shield_backup') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a request passed to the backup never returns to the '
                      'officer';
    END IF;
    IF OLD.escalated_at IS NOT NULL
       AND (NEW.escalated_at IS DISTINCT FROM OLD.escalated_at
            OR NEW.clock_minutes IS DISTINCT FROM OLD.clock_minutes
            OR NEW.clock_version IS DISTINCT FROM OLD.clock_version) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a record request''s escalation is not withdrawn or '
                      'rewritten';
    END IF;
    IF OLD.escalated_at IS NULL AND NEW.escalated_at IS NOT NULL
       AND (NEW.escalated_at > clock_timestamp() + interval '1 second'
            OR NEW.escalated_at < NEW.created_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a record request''s escalation is dated by the '
                      'database''s clock, after her request';
    END IF;
    IF OLD.passed_at IS NOT NULL
       AND (NEW.passed_at IS DISTINCT FROM OLD.passed_at
            OR NEW.passed_by IS DISTINCT FROM OLD.passed_by
            OR NEW.pass_reason IS DISTINCT FROM OLD.pass_reason) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a pass to the backup is recorded once';
    END IF;
    IF OLD.interim_class IS NOT NULL
       AND (NEW.interim_class IS DISTINCT FROM OLD.interim_class
            OR NEW.interim_by IS DISTINCT FROM OLD.interim_by
            OR NEW.interim_at IS DISTINCT FROM OLD.interim_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an interim answer is recorded once';
    END IF;
    IF OLD.interim_class IS NULL AND NEW.interim_class IS NOT NULL
       AND OLD.final_class IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'an interim answer does not follow a final one';
    END IF;
    IF OLD.final_class IS NOT NULL
       AND (NEW.final_class IS DISTINCT FROM OLD.final_class
            OR NEW.final_by IS DISTINCT FROM OLD.final_by
            OR NEW.final_at > OLD.final_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a final answer is recorded once (its moment may only '
                      'move earlier)';
    END IF;
    IF NEW.final_at IS NOT NULL AND NEW.final_at < NEW.created_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a final answer is not dated before her request';
    END IF;
    IF OLD.flood_closed_at IS NOT NULL
       AND (NEW.flood_closed_at IS DISTINCT FROM OLD.flood_closed_at
            OR NEW.flood_closed_by IS DISTINCT FROM OLD.flood_closed_by) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a flood episode is closed once';
    END IF;
    IF OLD.words_scrubbed_at IS NOT NULL
       AND NEW.words_scrubbed_at IS DISTINCT FROM OLD.words_scrubbed_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a scrub is recorded once';
    END IF;
    IF NEW.words IS DISTINCT FROM OLD.words
       OR NEW.words_key IS DISTINCT FROM OLD.words_key THEN
        IF NEW.words IS NOT NULL OR NEW.words_key IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'her words are never rewritten: they may only be '
                          'removed';
        END IF;
        -- PROVISIONAL (ruling 209): the earlier of a final answer plus 30
        -- days and her request plus 90 days (record_requests.py, the same
        -- two numbers)
        IF NOT ((NEW.final_at IS NOT NULL
                 AND NEW.final_at + interval '30 days' <= clock_timestamp())
                OR NEW.created_at + interval '90 days' <= clock_timestamp())
        THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'her words are removed at the earlier of a final '
                          'answer plus its retention and her request plus its '
                          'maximum age, not before';
        END IF;
        IF OLD.words IS NOT NULL AND NEW.words_scrubbed_at IS NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a scrub records its moment';
        END IF;
    END IF;
    IF NEW.seal_salt IS DISTINCT FROM OLD.seal_salt THEN
        IF NEW.seal_salt IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a record request''s salt is written once, at '
                          'insert: it may only be removed';
        END IF;
        -- the words' time (PROVISIONAL, ruling 209; the same two numbers)
        IF NOT ((NEW.final_at IS NOT NULL
                 AND NEW.final_at + interval '30 days' <= clock_timestamp())
                OR NEW.created_at + interval '90 days' <= clock_timestamp())
        THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a record request''s salt is removed with her '
                          'words, at their time, not before';
        END IF;
    END IF;
    IF OLD.words_scrubbed_at IS NULL AND NEW.words_scrubbed_at IS NOT NULL
       AND NEW.words_scrubbed_at > clock_timestamp() + interval '1 second' THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a scrub is dated by the database''s clock';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER a_record_request_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.record_requests
    FOR EACH ROW EXECUTE FUNCTION spine.a_record_request_is_kept();
ALTER TABLE spine.record_requests
    ENABLE ALWAYS TRIGGER a_record_request_is_kept;
CREATE TRIGGER a_record_request_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.record_requests
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_record_request_is_kept();
ALTER TABLE spine.record_requests
    ENABLE ALWAYS TRIGGER a_record_request_is_kept_by_truncate;

-- (3) the typed-value allowlist, restated whole from its newest statement
-- (0142's an_unanswered_appeal_is_never_silent), every prior arm
-- byte-identical, one arm added in appeal_answer_escalation's shape; then its
-- first row, PROVISIONAL (ruling 209).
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
    -- #528: the record request's answer clock, in the appeal clock's shape
    -- and bounds (a whole number of minutes from 1 to 1440, its one field):
    -- no setting keeps an unanswered request with the officer alone for more
    -- than a day.
    OR (policy_key = 'record_request_answer_escalation'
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
  ('record_request_answer_escalation', '{"minutes": 240}', 1,
   'PROVISIONAL (issue #528; fictional campuses only, ruling 209): the '
   'appeal''s answer clock''s 240 minutes (appeal_answer_escalation, itself '
   'the waiting-card clock''s, founder RATIFIED 2026-08-28) borrowed for a '
   'record request''s first answer. Identity proof and the response clock '
   'follow founder-approved policy (#528 Scope); his own number supersedes '
   'this by a new version of this row before real use.',
   '2026-11-25');

-- (4) the page lane's subject list, restated whole from its newest statement
-- (0142's an_unanswered_appeal_is_never_silent), two values appended.
ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
 subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff','appeal_unanswered','record_request_unanswered','record_request_flood'));

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0147', '(computed by the apply harness at apply time)');

COMMIT;
