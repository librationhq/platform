-- 0168 — PUBLIC-DOOR ACCESS-SEAL WINDOW INDEX (issue #1433).
--
-- Physical slot 0168 behind 0167_carrier_message_idempotency.sql.
--
-- WHY. `packages/spine/access.py::seal_page` bounds per-link unwitnessed
-- `access.member_view` seals at the public doors (`GET /r/{receipt}`,
-- `POST /r/{receipt}`, `GET /ask/{token}`) inside a rolling window over
-- `spine.event_staging` (folded and unfolded rows alike, since 0131 keeps
-- every staged row permanently). Before this migration, `spine.event_staging`
-- carried no index covering `created_at` on folded rows, so every public-door
-- read under a busy campus scanned all historical `access.member_view` rows
-- for the tenant.
--
-- WHY A PLAIN CHECK-CONSTRAINED MD5 KEY COLUMN, NOT A RAW JSONB EXPRESSION
-- INDEX AND NOT `GENERATED ALWAYS ... STORED`:
--   1. `spine.event_staging` enforces FORCE ROW LEVEL SECURITY
--      (`tenant_id = spine.current_tenant()`, security level 0). Under the
--      deploy's restricted role `spine_app` (NOSUPERUSER NOBYPASSRLS),
--      PostgreSQL only pushes user-level (`security_level > 0`) predicates
--      into partial-index matching or index scan conditions when every
--      operator/function is LEAKPROOF. `->`, `->>`, `?`, and `jsonb_eq` are
--      not leakproof, so a raw jsonb expression index cannot be pushed down
--      under `spine_app` RLS.
--   2. Console `access.member_view` reads (`GET /api/console/queue`,
--      `/escalations`, `/record-requests`) also have
--      `literal = 'access.member_view' AND card_id IS NULL` and can carry
--      large `payload->'subjects'` lists (> 2,704 bytes), which would exceed
--      PostgreSQL's `BTMaxItemSize` on an unfiltered B-tree expression index.
--   3. `spine.event_staging` carries `0131`'s `BEFORE UPDATE` row trigger
--      `staging_rows_are_kept`, which compares
--      `(to_jsonb(OLD) - 'folded')::text = (to_jsonb(NEW) - 'folded')::text`.
--      PostgreSQL runs `ExecBRUpdateTriggers` BEFORE `ExecComputeStoredGenerated`,
--      passing `NEW.<generated_col> = NULL` into `BEFORE UPDATE` triggers on
--      `UPDATE spine.event_staging SET folded = true` — which would mismatch
--      `OLD.<generated_col>` and fail every public-door fold with SQLSTATE
--      `23514`. A plain nullable `text` column preserves `OLD = NEW` across
--      `fold_staging`'s `SET folded = true` flip, while `0131`'s trigger
--      forbids mutating it after INSERT and this migration's `CHECK`
--      constraint enforces exact MD5 parity with `(route, subjects)` at INSERT.
--
-- Restricting non-NULL `public_door_seal_key` to the three public-door routes
-- and requiring exact equality with
-- `md5((payload->>'route') || '|' || (payload->'subjects')::text)`:
--   * keeps every console `access.member_view` row and every non-access
--     event with `public_door_seal_key IS NULL` (never enters the index);
--   * bounds every indexed key to exactly 32 ASCII hex bytes;
--   * keeps every predicate in both the partial index and `access.py`'s
--     lookup (`tenant_id = %s`, `public_door_seal_key IS NOT NULL`,
--     `public_door_seal_key = %s`, `created_at > %s`) 100% LEAKPROOF
--     (`uuid_eq`, `NullTest`, `texteq`, `timestamptz_gt`), enabling an O(1)
--     bounded `ORDER BY created_at DESC LIMIT %s` index scan under both
--     superuser and `spine_app` FORCE RLS;
--   * preserves `0131`'s `staging_rows_are_kept` trigger (`folded` flip keeps
--     `OLD.public_door_seal_key = NEW.public_door_seal_key` verbatim).
--
-- Expand-only: adds one nullable column, one CHECK constraint, one partial
-- B-tree index, their comments, and its own row in `spine.schema_migrations`,
-- and nothing else. `CREATE INDEX` runs inside this migration's transaction;
-- nothing is deployed and every row is fictional.

BEGIN;

ALTER TABLE spine.event_staging
    ADD COLUMN IF NOT EXISTS public_door_seal_key text;

ALTER TABLE spine.event_staging
    ADD CONSTRAINT event_staging_public_door_seal_key_check CHECK (
        public_door_seal_key IS NULL
        OR (
            literal = 'access.member_view'
            AND card_id IS NULL
            AND payload->>'route' IN (
                'GET /r/{receipt}',
                'POST /r/{receipt}',
                'GET /ask/{token}'
            )
            AND jsonb_typeof(payload->'subjects') = 'object'
            AND public_door_seal_key = md5((payload->>'route') || '|' || (payload->'subjects')::text)
        )
    );

CREATE INDEX event_staging_public_door_window
    ON spine.event_staging (tenant_id, public_door_seal_key, created_at DESC)
    WHERE public_door_seal_key IS NOT NULL;

COMMENT ON COLUMN spine.event_staging.public_door_seal_key IS
    '#1433: CHECK-constrained deterministic md5 key over (route, subjects) for '
    'unwitnessed public-door access.member_view rows (GET/POST /r/{receipt}, '
    'GET /ask/{token}); NULL for all console reads and other events so '
    'spine_app FORCE RLS uses a leakproof partial index while preserving '
    '0131 BEFORE UPDATE fold parity without risking B-tree item-size overflow.';

COMMENT ON INDEX spine.event_staging_public_door_window IS
    '#1433: leakproof partial B-tree index on (tenant_id, '
    'public_door_seal_key, created_at DESC) for bounded O(1) rolling-window '
    'public-door access.member_view restraint lookups under spine_app RLS.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0168', '(computed by the apply harness at apply time)');

COMMIT;
