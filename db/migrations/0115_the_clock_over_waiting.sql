-- 0115_the_clock_over_waiting.sql — E5.3 floor 4 gets its engine
-- (THE THIRTEENTH COUNCIL, Movement 2, 2026-08-27).
--
-- THE GAP, MEASURED: floor 4's operative clause — "approval delay cannot
-- become a quiet veto: guidance blocked beyond the policy SLA forces a
-- visible, logged escalation" — had NO engine. `spine.escalation_tasks`
-- (0003) had zero writers and zero readers since it was created;
-- `spine.cards.stale_pending` (0003) had zero writers, so the one bit that
-- makes an open escalation block every terminal had never once been true;
-- and the model's `terminals_unblocked` reads `stale_pending` while the
-- STORE enforced only the overlay's half (0003's I2) — so the blocking
-- law existed in the statespec and nowhere a write could feel it. A
-- gas-leak card drafted at 2:14 AM with the approver asleep sat in
-- `draft` forever; no one was told, and no one was told that no one was
-- told.
--
-- FOUR PIECES, one clock:
--   (1) the escalation task learns WHO answered it — `resolved_by`, with
--       a both-or-neither CHECK: a resolution with no name on it is the
--       anonymous gravity the console's own law refuses;
--   (2) ONE OPEN TASK per (tenant, card, kind) — the sweep runs every
--       beat and must be idempotent, never a duplicate task per tick;
--   (3) `stale_blocks_terminals` — the store-level mirror of 0003's I2,
--       on the stale axis. The statespec's guard is vacuous inside the
--       CAS engine (`commit_action` evaluates guards on a default-axes
--       state, disclosed in its own docstring), so the DATABASE is this
--       law's enforcement layer, exactly as it is for the overlay;
--   (4) the policy rows the sweep reads. THE NUMBERS ARE BORROWED, AND
--       SAY SO: the founder's D-048 wholesale ratification (2026-07-28)
--       ratified seed #12 (assignment ack: 30 min urgent / 4 h routine)
--       and seed #17 (last-inch stale clock: 4 h). No approval-SLA number
--       was ever ratified — so per THE THIRTEENTH COUNCIL's H1 interim
--       authorization (a minimal fail-loud floor now, refined under Q-18
--       and his own numbers later), the approval clock borrows #12's pair and the
--       waiting-card clock borrows #17's four hours, each row's
--       ratified_by naming the borrow out loud. His numbers at the window
--       hour supersede these by a version-2 row, not an edit.
--       Seed #16 (held harm-correction, 15 min) is deliberately NOT
--       seeded here: its lane's sweep does not exist yet, and a policy
--       row nothing reads is a half-handshake — the exact shape this
--       campaign exists to end.
--
-- An unclassified draft (urgency NULL — 0075's "unclassified is NOT
-- HELD") gets the URGENT clock, not the routine one: floor 4 exists so
-- silence is escalated, and the direction of error on an unknown band
-- must be toward the person waiting.

BEGIN;

-- (1) the resolver's name AND their reason — all-or-none with the
-- timestamp. A resolution with no name is anonymous gravity; a reason
-- validated at the edge and stored nowhere would be a lie wearing a
-- refusal's shape.
ALTER TABLE spine.escalation_tasks
    ADD COLUMN resolved_by text,
    ADD COLUMN resolution_note text,
    ADD CONSTRAINT escalation_resolution_is_named CHECK (
        ((resolved_at IS NULL) = (resolved_by IS NULL))
        AND ((resolved_at IS NULL) = (resolution_note IS NULL)));

-- (2) idempotence: one OPEN task per (tenant, card, kind)
CREATE UNIQUE INDEX escalation_one_open_per_kind
    ON spine.escalation_tasks (tenant_id, card_id, kind)
    WHERE resolved_at IS NULL;

-- the sweep's own read path (open tasks by tenant), and the card join
CREATE INDEX escalation_open_by_tenant
    ON spine.escalation_tasks (tenant_id)
    WHERE resolved_at IS NULL;

-- (3) the stale axis blocks terminals AT THE STORE (mirror of 0003's I2)
ALTER TABLE spine.cards
    ADD CONSTRAINT stale_blocks_terminals CHECK (
        base NOT IN ('resolved','closed_unverified','closed_not_campus','merged')
        OR stale_pending = false);

-- (4) the two clocks the sweep reads — allowlist widened by two shapes,
-- every prior arm restated untouched (0091's own discipline).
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
        AND (value->>'minutes')::numeric > 0)
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('approval_escalation',
   '{"urgent_minutes": 30, "routine_minutes": 240}', 1,
   'BORROWED INTERIM (Thirteenth Council H1 fail-loud authorization, '
   '2026-08-27): the pair is founder seed #12''s RATIFIED ack clock '
   '(D-048, 2026-07-28) borrowed for the approval clock — no approval-SLA '
   'number was ever ratified, and a machine may not invent one. His '
   'number at the window hour supersedes by a version-2 row.',
   '2026-08-27'),
  ('waiting_card_escalation', '{"minutes": 240}', 1,
   'BORROWED INTERIM (Thirteenth Council H1 fail-loud authorization, '
   '2026-08-27): founder seed #17''s RATIFIED last-inch stale clock '
   '(4 h, D-048) borrowed for the waiting-card clock. His number at the '
   'window hour supersedes by a version-2 row.',
   '2026-08-27');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0115', '(computed by the apply harness at apply time)');

COMMIT;
