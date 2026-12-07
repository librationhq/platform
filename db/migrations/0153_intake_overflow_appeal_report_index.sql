-- 0153 — INDEX WAITING TRIPWIRE CONTEST ROWS BY REPORT ID (issue #841,
-- attack on #826 round one, R5).
--
-- NUMBER PROVISIONAL: physical 0153 off 47db9384 (logical slot 0172 per
-- #564 Option A). If another unit lands 0153 first, re-key this file, its
-- sibling .ledger.toml, the version recorded below, and the path named in
-- packages/spine/tests/test_alarm_waiting_holds_index.py together.
--
-- WHY. Under the web door's channel lock (SHARED), `route/apply.py`'s
-- `_ALARM_WAITS_SQL` checks whether a member's tripwire appeal naming a
-- report on the card is waiting in `spine.intake_overflow`. Previously it
-- joined `r.report_id::text = o.payload->'appeal'->>'report_id'` with
-- `o.payload ? 'appeal'` and no index on the contested report id, scanning
-- every waiting tripwire row of the campus while every member's web report
-- and alarm waited for the lock.
--
-- WHY A GENERATED STORED UUID COLUMN, NOT A RAW JSONB EXPRESSION INDEX.
-- `spine.intake_overflow` enforces FORCE ROW LEVEL SECURITY
-- (`tenant_id = spine.current_tenant()`, security level 0). When the
-- application connects as `spine_app` (NOSUPERUSER NOBYPASSRLS), PostgreSQL
-- only pushes user-level (`security_level > 0`) predicates and join clauses
-- into partial-index matching or index scan conditions when every function
-- and operator in the clause is LEAKPROOF. `jsonb_exists` (`?`),
-- `jsonb_object_field` (`->`), `jsonb_object_field_text` (`->>`), and
-- `uuid::text` (`CoerceViaIO` via `uuid_out`) are not leakproof, so a raw
-- jsonb expression index or `::text` join cannot be pushed down under
-- `spine_app` RLS.
--
-- Following 0010's `source_channel` pattern, `contested_report_id uuid` is
-- `GENERATED ALWAYS AS (...) STORED` directly from `payload`:
--   * single source of truth — writers never supply it and cannot put it
--     out of step with `payload`;
--   * malformed, non-UUID, or un-anchored payloads evaluate to NULL (CASE
--     guards the `::uuid` cast with a strict 8-4-4-4-12 hex regex);
--   * when a drained row is marked done and its `payload` is scrubbed to
--     `{'source_channel': ...}` or `{}` (ruling 160), `contested_report_id`
--     is automatically cleared to NULL in the same UPDATE and leaves the
--     partial index;
--   * every predicate of the partial index (`drained_at IS NULL`,
--     `priority = 'tripwire_lexicon'`, `contested_report_id IS NOT NULL`)
--     and every join/filter operator in `_ALARM_WAITS_SQL` (`uuid_eq`,
--     `texteq`, `IS NULL`, `IS NOT NULL`) is LEAKPROOF, so PostgreSQL uses
--     an index lookup on `(tenant_id, contested_report_id)` under `spine_app`.
--
-- This file adds one generated stored column, one partial index, their
-- comments, and its own row in `spine.schema_migrations`, and nothing else.
-- CREATE INDEX runs inside this file's transaction (CONCURRENTLY cannot), so
-- writes to `spine.intake_overflow` wait while the index builds; nothing is
-- deployed and every row is fictional.

BEGIN;

ALTER TABLE spine.intake_overflow ADD COLUMN contested_report_id uuid
    GENERATED ALWAYS AS (
        CASE WHEN (payload->'appeal'->>'report_id') ~ '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
             THEN (payload->'appeal'->>'report_id')::uuid
        END) STORED;

CREATE INDEX intake_overflow_waiting_contested_report
    ON spine.intake_overflow (tenant_id, contested_report_id)
    WHERE drained_at IS NULL
      AND priority = 'tripwire_lexicon'
      AND contested_report_id IS NOT NULL;

COMMENT ON COLUMN spine.intake_overflow.contested_report_id IS
    '#841: report UUID named by a queued appeal (derived from '
    'payload->''appeal''->>''report_id''); NULL for non-appeals, '
    'un-anchored or malformed rows, and scrubbed done rows.';

COMMENT ON INDEX spine.intake_overflow_waiting_contested_report IS
    '#841: waiting tripwire anchored-appeal rows by (tenant_id, '
    'contested_report_id) so _ALARM_WAITS_SQL reads only rows naming the '
    'card''s reports under spine_app RLS.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
