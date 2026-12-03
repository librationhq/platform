-- 0153 — THE WAITING-ALARM READ IS SCOPED TO THE CARD'S REPORTS (issue #841).
--
-- NUMBER PROVISIONAL: 0153 is the next free number on main today (93c6aeac,
-- after 0152). Sequential slot 0160 is reserved on #829; re-key all three
-- sites together at landing:
--   1. this file name (`db/migrations/0153_waiting_alarm_by_report.sql` -> `0160_...`),
--   2. its ledger file (`db/migrations/0153_waiting_alarm_by_report.ledger.toml` -> `0160_...`),
--   3. the `version` recorded in `spine.schema_migrations` below (`'0153'` -> `'0160'`).
--
-- WHY. `route/apply.py::_ALARM_WAITS_SQL` checks, under the web door's
-- channel lock SHARED, whether a tripwire-lane appeal row naming any report
-- of the card waits in `spine.intake_overflow`. No existing index on
-- `spine.intake_overflow` indexed the report named inside `payload`, so the
-- read scanned every waiting tripwire row of the tenant while every web door
-- submission waited for the lock (`test_alarm_waiting_holds_attack_r1.py`,
-- R5, issue #841).
--
-- WHY A GENERATED STORED UUID COLUMN, NOT A JSONB EXPRESSION INDEX.
-- `spine.intake_overflow` has FORCE ROW LEVEL SECURITY (`tenant_id =
-- spine.current_tenant()`), and the application runs as `spine_app`
-- (`NOSUPERUSER NOBYPASSRLS`, 0116). Under RLS, PostgreSQL's planner refuses
-- to push non-leakproof user quals (`security_level > 0`) into index scan
-- conditions or partial-index predicate proofs. JSONB extraction (`->`,
-- `->>`) and `uuid::text` (`CoerceViaIO`) have `proleakproof = false`, so an
-- expression index on `(payload->'appeal'->>'report_id')` still scanned all
-- 20,000 waiting rows as `spine_app`.
--
-- Deriving `contested_report_id uuid GENERATED ALWAYS AS (...) STORED`
-- (0010's `source_channel` precedent: derived from the payload, never a
-- second source of truth, automatically NULL once `_FINISH_SQL` scrubs the
-- payload) lets `_ALARM_WAITS_SQL` join on native `uuid` equality (`uuid_eq`,
-- leakproof) and filter on `IS NOT NULL` (`NullTest` on a plain column,
-- leakproof) alongside `drained_at IS NULL` and `priority =
-- 'tripwire_lexicon'` (`texteq`, leakproof).
--
-- WHAT IT COSTS. One stored generated `uuid` column (NULL for every non-appeal
-- or drained row) and one narrow partial index on the queue's write path; only
-- waiting tripwire-lane anchored contest rows enter the index, and a row
-- leaves it when marked drained and scrubbed (0141's precedent). CREATE INDEX
-- runs inside this file's transaction (CONCURRENTLY cannot); nothing is
-- deployed and every row is fictional (see 0008's DEFERRED note).
--
-- This file adds one stored generated column, one partial index, their
-- comments and its own row in spine.schema_migrations, and nothing else:
-- zero new tables, zero RLS changes, zero triggers, zero drops, zero
-- widenings.

BEGIN;

ALTER TABLE spine.intake_overflow
    ADD COLUMN contested_report_id uuid
    GENERATED ALWAYS AS (
        CASE
            WHEN jsonb_typeof(payload -> 'appeal') = 'object'
             AND (payload -> 'appeal' ->> 'report_id') ~ '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
            THEN (payload -> 'appeal' ->> 'report_id')::uuid
            ELSE NULL
        END
    ) STORED;

CREATE INDEX intake_overflow_waiting_alarm_by_report
    ON spine.intake_overflow (tenant_id, contested_report_id)
    WHERE drained_at IS NULL
      AND priority = 'tripwire_lexicon'
      AND contested_report_id IS NOT NULL;

COMMENT ON COLUMN spine.intake_overflow.contested_report_id IS
    '#841: DERIVED from payload->''appeal''->>''report_id'' (0010''s '
    'GENERATED ALWAYS precedent), never copied — NULL for non-appeal rows, '
    'un-anchored contests, malformed ids, and drained/scrubbed rows; lets '
    'route/apply.py::_ALARM_WAITS_SQL join on leakproof uuid equality under '
    'FORCE RLS.';

COMMENT ON INDEX spine.intake_overflow_waiting_alarm_by_report IS
    '#841: waiting tripwire-lane contest rows by tenant and '
    'contested_report_id, so route/apply.py::_ALARM_WAITS_SQL reads only '
    'queue rows that can name the card''s reports under spine_app RLS.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
