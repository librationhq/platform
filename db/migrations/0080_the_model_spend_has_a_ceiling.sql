-- 0080 — D5 piece 1: the AI model spend gets a ceiling (slate I).
--
-- **THE LEDGER ALREADY EXISTS — MEASURE-FIRST FOUND IT.** `spine.ai_runs`
-- records `tokens_in` / `tokens_out` per run with `created_at`, and it is
-- immutable-at-rest (0007 R4, `ai_runs_insert_only` ENABLE ALWAYS). It IS
-- the spend ledger; no new table is needed, and the D5 spec's fear of a
-- new immutable table was the depth talking. The spend for a month is a
-- SUM over that immutable record — nothing to store, nothing to drift.
--
-- **THE CEILING IS PLATFORM POLICY, SO IT LIVES WHERE THE OTHER PLATFORM
-- POLICY LIVES.** `spine.send_policy` (0067) is the GLOBAL platform-policy
-- KV store — the freeze and the blast-radius cap already live there. The
-- $200/mo model-spend ceiling is the same kind of thing: one global knob
-- a named human rules. The allowlist (`send_policy_value_is_typed`, 0068)
-- must widen to admit the key — the same DECLARED L6 act as 0075/0076,
-- with the same two-valued `?` presence discipline (a NULL CHECK admits
-- the row), and the numbers additionally pinned `>= 0`.
--
-- **WHAT IS HIS AND WHAT IS A SEED.** The founder ruled the CEILING:
-- $200/month (slate I). He did NOT rule the token→USD conversion, and a
-- price is a fact about the provider that changes — so the two rates are
-- SUPPLIED VISIBLY as seeds (order-of-magnitude for a mid Claude model,
-- per MTok), marked as such in `ratified_by`, exactly like the cascade
-- and quiet windows were seeded before he ratified them. Nothing is a
-- hidden default: the ceiling, the two rates, and their authorship are
-- all on the row.
--
-- **PER-TENANT BY THE LEDGER'S OWN GRAIN.** `ai_runs` is RLS
-- tenant-scoped, so the spend a breaker reads is THIS tenant's month. For
-- the single-campus pilot that IS the platform's spend; a platform-wide
-- ceiling across many tenants would need a privileged cross-tenant read
-- and is a distinct question if the platform ever runs more than one
-- paying campus (docketed, not built — a comment, not a guess).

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
);

INSERT INTO spine.send_policy (policy_key, value, version, ratified_by,
                               ratified_at) VALUES
  ('ai_spend_ceiling',
   '{"usd_month": 200, "usd_per_mtok_in": 3.0, "usd_per_mtok_out": 15.0}',
   1,
   'founder RULED the ceiling $200/mo (slate I, 2026-08-08); the two '
   'token->USD rates are SEEDS AWAITING RATIFICATION (order-of-magnitude '
   'for a mid Claude model, per MTok) — a provider price is his to '
   'confirm, not mine to fix',
   '2026-08-08');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0080', '(computed by the apply harness at apply time)');

COMMIT;
