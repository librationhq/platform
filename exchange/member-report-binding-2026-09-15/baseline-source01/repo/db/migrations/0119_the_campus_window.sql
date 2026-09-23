-- 0119_the_campus_window.sql — the clock the routing seam waited for
-- (R-3, ruled 2026-08-28: "Prep + on-call page", the founder in council
-- after a full-context reasoning round on his own mixed-model proposal).
--
-- 0032 ratified the WINDOW VOCABULARY (`business_hours`/`after_hours`;
-- seats declare which they answer) and the campus's actual hours lived
-- only as prose in a node label ("Weekdays 08:00-17:00") — so
-- `window_at`, the routing organ's seam, stayed honestly None and organ
-- 6 reported `unconfigured`: no ratified card has ever been ROUTED by
-- the production worker. THE RULING lands the clock: the campus answers
-- 08:00–18:00 tenant-local (0075's timezone), weekdays — HIS numbers,
-- from his own proposal ("Let's say they're available from 8 AM to
-- 6 PM. So that is what we put."). After hours the machine does ALL the
-- work and holds NONE of the authority (the ruling's whole sentence
-- lives in the door record this arc lands with); a card whose owning
-- chain has no after-hours seat lands `routing_exception` with the
-- honest rota-gap reason, timed by the M2 waiting clock.

BEGIN;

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
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('campus_window',
   '{"open_local": "08:00", "close_local": "18:00", "days": "weekdays"}',
   1,
   'founder RULED 2026-08-28 (in council, after a full-context reasoning '
   'round on his own mixed-model proposal): "Prep + on-call page" — the '
   'campus answers 08:00-18:00 tenant-local, weekdays (his own numbers: '
   '"Let''s say they''re available from 8 AM to 6 PM. So that is what we '
   'put."); after hours the machine does ALL the work and holds NONE of '
   'the authority; urgent breaches page the on-call human (the page lane '
   'is its own owed arc under this ruling).',
   '2026-08-28');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0119', '(computed by the apply harness at apply time)');

COMMIT;
