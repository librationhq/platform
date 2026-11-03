-- 0135_the_appeal_runs_two_clocks.sql — an unanswered appeal runs two clocks
-- from its receipt (packages/spine/appeal_clock.py): a pickup clock that pages
-- the on-call seat when no named human has acted on it, and an answer clock
-- that passes it to the roster's backup seat and pages, then counts it overdue
-- and pages again once per further answer period. No machine answers or closes
-- an appeal. The number is provisional; the hand re-keys it at landing.
--
-- WHAT THIS DOES:
--   (1) restates pages_subject_kind_check whole from its newest statement
--       (0127), adding exactly two subject kinds, 'appeal_pickup' and
--       'appeal_answer': two clocks are two subjects, because
--       page_one_per_subject (0120) admits one page per subject ever;
--   (2) restates send_policy_value_is_typed whole from its newest statement
--       (0120), every prior arm byte-identical, adding three shapes:
--       inbound_text_pickup_minutes {"minutes": n > 0},
--       appeal_after_hours_pickup {"rule": "at_once" | "next_opening"},
--       appeal_answer_hours {"hours": n > 0};
--   (3) seeds those three rows, each PROVISIONAL under ruling 72 as amended by
--       ruling 209 and awaiting his ratification at seating.
--
-- WHAT THIS DOES NOT DO: it adds no literal (appeal.routed and the page seals
-- are already in the closed table), no table, no column and no route; it
-- opens no escalation task and touches no stale_pending. send_policy is
-- platform-wide (policy_key is the bare primary key, 0067), so these rows
-- cannot differ by campus: per-campus seating is a later schema act.
--
-- THE DECISION RECORD: the design and the three provisional values were
-- decided on the founder's delegation and are recorded outside this
-- repository at the campaign path
-- STREAMS/QUESTIONS/Q-005-SUBSTITUTE-1.md (D3, D4, D9, D12). His number at
-- seating supersedes each by a version-2 row, never an edit.

BEGIN;

-- (1) the page subject kinds, restated whole (0127's form)
ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
 subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff','appeal_pickup','appeal_answer'));

-- (2) the clock rows' shapes — allowlist widened by three shapes, every
-- prior arm restated untouched (byte-copied from 0120's constraint).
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
    -- the appeal's clocks (0135): the business-hours pickup clock
    OR (policy_key = 'inbound_text_pickup_minutes'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'minutes'
        AND jsonb_typeof(value->'minutes') = 'number'
        AND (value->>'minutes')::numeric > 0)
    -- the after-hours pickup rule
    OR (policy_key = 'appeal_after_hours_pickup'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'rule'
        AND jsonb_typeof(value->'rule') = 'string'
        AND value->>'rule' IN ('at_once', 'next_opening'))
    -- the answer clock
    OR (policy_key = 'appeal_answer_hours'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'hours'
        AND jsonb_typeof(value->'hours') = 'number'
        AND (value->>'hours')::numeric > 0)
);

-- (3) the three PROVISIONAL rows (0120's ratified_by form)
INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('inbound_text_pickup_minutes', '{"minutes": 15}', 1,
   'PROVISIONAL under ruling 72 as amended by ruling 209, awaiting his '
   'ratification at seating: the business-hours pickup clock for an appeal '
   'no named human has acted on, 15 minutes, the shortest pickup clock the '
   'record already carries, chosen as the most protective provisional value. '
   'Decision record: STREAMS/QUESTIONS/Q-005-SUBSTITUTE-1.md (D3, D12), a '
   'campaign path outside this repository. His number supersedes by a '
   'version-2 row.',
   '2026-10-31'),
  ('appeal_after_hours_pickup', '{"rule": "at_once"}', 1,
   'PROVISIONAL under ruling 72 as amended by ruling 209, awaiting his '
   'ratification at seating: after hours an appeal no named human has acted '
   'on is paged on the next beat (at_once), the protective direction; the '
   'one other lawful value, next_opening, starts the pickup clock at the '
   'window''s opening. Decision record: '
   'STREAMS/QUESTIONS/Q-005-SUBSTITUTE-1.md (D3, D12), a campaign path '
   'outside this repository. His word supersedes by a version-2 row.',
   '2026-10-31'),
  ('appeal_answer_hours', '{"hours": 24}', 1,
   'PROVISIONAL under ruling 72 as amended by ruling 209, awaiting his '
   'ratification at seating: an appeal with no sealed answer 24 hours after '
   'its receipt passes to the roster''s backup seat and is paged; at two '
   'answer periods it is overdue. 24 hours is the shortest day-scale bound '
   'proposed, chosen as the most protective provisional value. Decision '
   'record: STREAMS/QUESTIONS/Q-005-SUBSTITUTE-1.md (D4, D12), a campaign '
   'path outside this repository. His number supersedes by a version-2 row.',
   '2026-10-31');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0135', '(computed by the apply harness at apply time)');

COMMIT;
