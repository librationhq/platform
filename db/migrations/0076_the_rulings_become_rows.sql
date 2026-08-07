-- 0076 — THE RULINGS BECOME ROWS. On 2026-08-07 the founder answered
-- eight questions (fix_plan.md's ⚡ block, commit cfb4c71); this migration
-- is the four that are schema-shaped, each implemented EXACTLY as ruled —
-- never wider, never narrower.
--
-- (1) SLATES G AND H ARE RATIFIED AS SEEDED. The two windows have run
--     since 0075 with `ratified_by` saying in words that nobody had ruled
--     them. Now someone has. The VALUES do not change — 15 minutes,
--     21:00–08:00 — only the authority does, and 0068's version-bump
--     trigger records the change as it records every policy change.
--
-- (2) `delivery.page_fetched` IS RATIFIED (Q-27). The notice page has
--     recorded fetches on the row since D2 and sealed NOTHING, because
--     0002's vocabulary had no honest word. The founder ratified mine:
--     a fetch — never an open, never a read. The band rode the ruling:
--     the payload carries delivery_id, fetch_count, first_fetched_at,
--     and NO user-agent, NO IP, NO geo — none of those make the fact
--     truer.
--
-- (3) THE PREFETCH WINDOW IS 10 SECONDS (Q-28). Handsets fetch link
--     previews ON RECEIPT, with no human present, so a fetch inside the
--     first seconds is expected for essentially every delivery and must
--     not fill the record. The founder named N = 10. It is a policy row
--     like its siblings — the mechanism is law, the number is his, and
--     changing it is a versioned policy act, not a code edit.
--     The allowlist (`send_policy_value_is_typed`) must widen to admit
--     the new key — the same DECLARED L6 act as 0075's, with the same
--     hard-won shape: the `?` presence test is TWO-VALUED where
--     `jsonb_typeof` of an absent key is NULL, and a NULL CHECK ADMITS
--     the row (how `{"forzen": true}` once slipped). The old arms are
--     byte-identical; nothing refused before is admitted now.
--
-- (4) THE CAMPUS CLOCK JOINS THE ACTIVATION CONSTRAINTS (Q-31). 0001
--     documented `activated_at` as "NULL until the activation constraints
--     hold (handoff channel · after-hours approvers · shield officer +
--     backup)". That comment is a specification, and it lives in a sealed
--     migration — so the extension is recorded HERE, the append-only way:
--     the ruled list now includes the campus timezone. The runtime
--     refusal (run_send's Q-31 backstop) stays as defense-in-depth for
--     the state the constraint makes impossible.

BEGIN;

UPDATE spine.send_policy SET
    ratified_by = 'founder (slate G ruled 2026-08-07 — ratified as seeded)',
    ratified_at = '2026-08-07'
    WHERE policy_key = 'fallback_cascade_window';
UPDATE spine.send_policy SET
    ratified_by = 'founder (slate H ruled 2026-08-07 — ratified as seeded)',
    ratified_at = '2026-08-07'
    WHERE policy_key = 'quiet_hours';

INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES ('delivery.page_fetched', 'delivery', 'v1-d3',
        'Q-27 ratified 2026-08-07: a FETCH of the notice page — never an '
        'open, never a read (a handset prefetch fetches with no human '
        'present). Payload band, ruled with the word: delivery_id, '
        'fetch_count, first_fetched_at; NO user-agent, NO IP, NO geo. '
        'Sealed on the FIRST counted fetch only: a per-fetch seal would '
        'hand any stranger holding the URL an unbounded chain-append '
        'primitive.');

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
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('page_fetch_suppression', '{"seconds": 10}', 1,
   'founder (Q-28 ruled 2026-08-07: fetches within 10s of the gateway '
   'accept are the handset-prefetch window and do not count)',
   '2026-08-07');

COMMENT ON COLUMN spine.tenants.activated_at IS
    'NULL until the activation constraints hold: handoff channel · '
    'after-hours approvers · shield officer + backup (0001) · the campus '
    'timezone (Q-31, ruled 2026-08-07 — a quiet-hours window cannot be '
    'evaluated without a clock, and a guessed clock fails silently '
    'per-tenant).';
COMMENT ON COLUMN spine.tenants.timezone IS
    'IANA zone for this campus — an ACTIVATION CONSTRAINT since the Q-31 '
    'ruling (2026-08-07), validated on write by '
    'spine.a_timezone_must_be_real(). NULL = not configured: quiet hours '
    'then REFUSE-AND-RECORD rather than guess (run_send''s backstop).';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0076', '(computed by the apply harness at apply time)');

COMMIT;
