-- 0091 — THE RESTORE-REACH SLATE BECOMES ROWS, AND THE RATIFIED TASK
-- LEARNS WHICH NOTICE IT IS ABOUT.
--
-- **FOUNDER RULING 4 (2026-08-11, the full-autonomy sitting), verbatim:**
-- *"RESTORE-REACH SLAs RATIFIED (my slate as law): SMS channel-timeout 30
-- min from dispatch · email 60 min · restore-reach task opens IMMEDIATELY
-- at timeout · unreached HIGH-NEED pages the named human immediately at
-- timeout. Seed as send_policy rows with his ratified_by per the
-- Q-28/slate-I pattern."*
--
-- Canon is what the ruling gives numbers to. ARCHITECTURE.md:803-807: *"a
-- recipient with no projection at gateway-accepted-or-better within the
-- channel-timeout (a §18 Registry value, founder-ratified with the SLOs)
-- is unreached — a failure to drive, logged as such; an unreached
-- high-need recipient opens an escalation task routed to a named human
-- who works the last inch"*. ARCHITECTURE.md:634: *"the unreached timer
-- runs from actual dispatch"* — which is why the timer's anchor is
-- `delivery_projections.accepted_at` (0089), the moment the bytes left,
-- and never `created_at`: a routine notice held for quiet hours has not
-- been dispatched and must never be counted unreached.
--
-- ── (1) THE FOUR ROWS ────────────────────────────────────────────────
-- Two carry NUMBERS he ruled. Two carry BEHAVIOUR he ruled, and they are
-- booleans rather than `{"minutes": 0}` on purpose: a delay knob whose
-- only lawful value is zero is a knob, and a knob nobody can honor is the
-- lie this repo hunts. There is no delayed-open mechanism and no delayed
-- page anywhere in `packages/`, so the rows say IMMEDIATE and
-- `notify/restore_reach.py` REFUSES any other value by name rather than
-- silently ignoring a number an operator typed in good faith.
--
-- The allowlist (`send_policy_value_is_typed`) must widen to admit four
-- new keys — the same DECLARED L6 act as 0075's and 0076's, with the same
-- hard-won shape: the `?` presence test is TWO-VALUED where `jsonb_typeof`
-- of an absent key is NULL, and a NULL CHECK ADMITS the row (how
-- `{"forzen": true}` once slipped). **The SIX prior arms are byte-
-- identical with 0080's — the incumbent, not 0076's, and the difference
-- is not academic: this migration's first draft copied the FIVE arms of
-- 0076 and PostgreSQL refused to re-add the constraint because the live
-- `ai_spend_ceiling` row violated it. The allowlist caught a real
-- narrowing that no prose review had, which is the argument for the whole
-- shape.** Nothing refused before is admitted now. The two new arms
-- carry IN-lists rather than one arm per key because the four keys are
-- exactly two SHAPES — spelling four near-identical arms would be four
-- places for the next widening to disagree with itself.
--
-- ── (2) THE RATIFIED TASK TABLE GAINS WHAT THE LAW ASKS IT TO CARRY ──
-- **THIS IS THE FOUNDER-SHAPED PART OF THIS MIGRATION AND IT IS FLAGGED
-- AS SUCH.** `spine.restore_reach_tasks` was minted by 0007 (migration
-- zero, the ratified baseline) with five columns — `task_id`, `tenant_id`,
-- `member_ref`, `opened_at`, `resolved_at` — and has never been written by
-- anything (grepped, not assumed). As ratified it cannot express the law
-- the founder just gave numbers to:
--
--   * NO NOTICE LINK. "One open task per person" across all notices means
--     a person unreached on Tuesday's evacuation notice BLOCKS the task
--     for Thursday's — the second failure to reach them is invisible.
--     That is a silent drop of a safety obligation, which is the one
--     trade canon refuses ("a duplicate is a tolerated harm, a drop is
--     not", ARCHITECTURE.md:783).
--   * NO REASON. Canon opens this task from TWO different facts — the
--     channel timeout (ARCHITECTURE.md:803-807) and the endpoint-
--     invalidation law (ARCHITECTURE.md:462-475, *"the audience
--     obligation survives suppression untouched and opens a restore-reach
--     waiting task"*). A human working the last inch needs to know which.
--   * NO HIGH-NEED MARK. His ruling's fourth clause has nowhere to land.
--   * NO UNIQUENESS. Nothing makes "one open task" true; a sweep that
--     re-runs every five minutes would mint a task per pass.
--
-- 0007's FILE is not edited — migrations are append-only and its rows and
-- laws are untouched. The extension is recorded HERE, the append-only way,
-- which is exactly what 0089 did to 0006's `delivery_projections` (a
-- migration-zero table gaining `accepted_at`) and what 0076 did to 0001's
-- `activated_at` specification. **If the founder wants a different shape —
-- a link to the DELIVERY row rather than the notice, a per-channel task,
-- a resolution vocabulary — this migration is the one place to change and
-- nothing downstream has hardened yet.**
--
-- WHAT IS DELIBERATELY NOT HERE:
--   * NO EVENT LITERAL. `spine.event_literals` is a closed, insert-only
--     allowlist and carries no word for opening this task (`restore.
--     performed` is retention's; the three `*.stale_escalated` literals
--     are other machinery's). Minting vocabulary is a founder act — the
--     0076/0079/0084 precedent, each one a ruling — so the task ROW is
--     the record and the seal awaits his word. Named, not smuggled.
--   * NO `paged_at`. `spine.staging_quarantine.paged_at` (0002) is
--     permanently NULL because no pager is wired to this process, and a
--     second column with the same fate would be the same defect twice.
--     No paging channel exists anywhere in `packages/` (measured: every
--     outbound seam is a bare `typing.Protocol`), so the high-need PAGE
--     is the `high_need` MARK on a recorded row and canon's own §8.4
--     says the honest thing about that: *"the 2:14 AM promise is safe
--     degradation and honest visibility, never a pretended NOC."*

BEGIN;

-- ── (1) the allowlist widens by two SHAPES, five prior arms untouched ──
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
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('channel_timeout_sms', '{"minutes": 30}', 1,
   'founder (restore-reach slate ruled 2026-08-11: "SMS channel-timeout '
   '30 min from dispatch")', '2026-08-11'),
  ('channel_timeout_email', '{"minutes": 60}', 1,
   'founder (restore-reach slate ruled 2026-08-11: "email 60 min")',
   '2026-08-11'),
  ('restore_reach_opens_at_timeout', '{"immediate": true}', 1,
   'founder (restore-reach slate ruled 2026-08-11: "restore-reach task '
   'opens IMMEDIATELY at timeout")', '2026-08-11'),
  ('high_need_pages_at_timeout', '{"immediate": true}', 1,
   'founder (restore-reach slate ruled 2026-08-11: "unreached HIGH-NEED '
   'pages the named human immediately at timeout")', '2026-08-11');

-- ── (2) the task learns its notice, its reason, and its urgency ───────
-- NOT NULL with no DEFAULT, on all three, on a table that has never held
-- a row: a caller must SAY which notice, SAY why, and SAY whether this is
-- the most-at-risk person. A DEFAULT false on `high_need` would make the
-- silent downgrade of a high-need person the cheapest thing to write, and
-- this is the one column where presumed-vs-confirmed costs the most.
ALTER TABLE spine.restore_reach_tasks
    ADD COLUMN notice_id uuid    NOT NULL,
    ADD COLUMN reason    text    NOT NULL CHECK (reason IN (
        -- the channel timeout elapsed from ACTUAL DISPATCH with no
        -- projection at gateway-accepted-or-better (ARCH:803-807)
        'unreached_timeout',
        -- the endpoint-invalidation law: the obligation SURVIVES the
        -- suppression and the person is still owed the notice (ARCH:471)
        'endpoint_suppressed')),
    ADD COLUMN high_need boolean NOT NULL;

ALTER TABLE spine.restore_reach_tasks
    ADD CONSTRAINT restore_reach_tasks_notice_fkey
    FOREIGN KEY (tenant_id, notice_id)
    REFERENCES spine.notices (tenant_id, notice_id);

-- ONE OPEN TASK PER PERSON PER NOTICE — the shape that makes a re-running
-- sweep idempotent without the worker having to remember anything (0081's
-- one-live-row-per-endpoint precedent). A RESOLVED task stops blocking:
-- the same person unreached again on the same notice is a new fact and
-- gets a new task, which is why the index is partial and not a plain
-- UNIQUE.
CREATE UNIQUE INDEX restore_reach_one_open_task_per_person_notice
    ON spine.restore_reach_tasks (tenant_id, notice_id, member_ref)
    WHERE resolved_at IS NULL;

COMMENT ON TABLE spine.restore_reach_tasks IS
    'The waiting task canon''s endpoint-invalidation law and unreached '
    'law both open (ARCHITECTURE.md:462-475 and :803-807): a person who '
    'is still OWED this notice and whom the machine did not reach. '
    'Extended by 0091 (founder ruling 4, 2026-08-11) — 0007 minted it '
    'with no notice link, no reason, no high-need mark and no '
    'uniqueness, none of which can express the law it exists for. '
    'Opening one is NOT sealed: spine.event_literals carries no ratified '
    'word for it, and minting vocabulary is a founder act.';
COMMENT ON COLUMN spine.restore_reach_tasks.high_need IS
    'THIS MARK IS THE WHOLE PAGE. The founder ruled that an unreached '
    'high-need person "pages the named human immediately at timeout", '
    'and no paging channel exists anywhere in this repo — every outbound '
    'seam is a bare typing.Protocol with no provider behind it. So the '
    'page is a recorded, urgent MARK on a row a human must come look at, '
    'exactly what canon §8.4 promises for the pilot ("honest visibility, '
    'never a pretended NOC") and no more. Do not read it as "someone was '
    'told."';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0091', '(computed by the apply harness at apply time)');

COMMIT;
