-- 0153_shared_ai_monthly_usage_rollup.sql — issue #463 (shared UTC-month
-- AI spend breaker under the shipped spine_app NOSUPERUSER NOBYPASSRLS role).
--
-- WHY THIS EXISTS:
--   spine.ai_runs (0004) is FORCE ROW LEVEL SECURITY so no tenant session
--   can ever read another campus's model runs. Under spine_app (0116,
--   NOSUPERUSER NOBYPASSRLS), a direct cross-tenant SUM over spine.ai_runs
--   cannot observe other campuses' spend, and db/apply_harness.py forbids
--   SECURITY DEFINER functions in every non-system schema.
--
-- WHAT THIS ADDS (expand-only, zero SECURITY DEFINER, zero GRANT):
--   (1) spine.ai_monthly_usage: a global, tenant-free aggregate token rollup
--       keyed by (utc_month, provider, model_id) using UNIQUE NULLS NOT
--       DISTINCT so legacy NULL-provider rows stay distinct from any named
--       provider. Carries zero tenant_id, zero card_id, zero report_id, and
--       zero person data — the same platform-breaker class as
--       spine.provider_health (0066, Q-14) and spine.ai_model_prices (0105,
--       D-094). Enumerated in db/apply_harness.py::GLOBALS and
--       packages/spine/tests/test_migrations.py::GLOBAL_TABLES.
--   (2) Backfill from existing spine.ai_runs rows grouped by UTC month,
--       provider, and model_id (skipping zero-token buckets).
--   (3) SECURITY INVOKER ENABLE ALWAYS AFTER INSERT trigger on spine.ai_runs
--       that rejects negative token counts, short-circuits zero-token rows
--       (so tripped-breaker abstention storms never serialize global hot-row
--       locks), and upserts positive NEW.tokens_in / NEW.tokens_out into the
--       matching bucket inside the same transaction as the ai_runs INSERT.
--       Rides 0116's default privileges for spine_app (SELECT, INSERT, UPDATE
--       on spine tables; USAGE, SELECT on spine sequences; EXECUTE on spine
--       functions).
--   (4) ENABLE ALWAYS origin + monotonicity + no-delete/no-truncate guards on
--       spine.ai_monthly_usage (BEFORE INSERT OR UPDATE OR DELETE + BEFORE
--       TRUNCATE): direct INSERT/UPDATE with pg_trigger_depth() < 2 is
--       refused so spine_app cannot forge unaudited spend or brick the rollup
--       with INT8_MAX, and recorded totals can never be lowered, rekeyed,
--       deleted, or truncated.
--
-- HONEST OPERATIONAL CEILINGS (disclosed, not hidden):
--   * DB-layer read inference: HTTP surfaces return only the caller's campus
--     subtotal plus the boolean spend_ceiling_reached, whereas DB role
--     spine_app holds SELECT on spine.ai_monthly_usage (0116) and can subtract
--     its own spine.ai_runs rows to infer aggregate other-campus token totals.
--   * SECURITY INVOKER pg_temp-trigger ceiling: because db/apply_harness.py
--     forbids SECURITY DEFINER in non-system schemas and test_access_matrix.py
--     pins spine_app's S/I/U grant on spine.*, pg_trigger_depth() < 2 closes
--     all direct DML while a compromised DB session with CREATE ON TEMP could
--     still invoke INSERT/UPDATE from a pg_temp table trigger at trigger depth
--     2 unless TEMP creation is revoked or an isolated writer role is added.
--   * ENABLE ALWAYS pg_restore / logical-replication double-count ceiling:
--     because ai_runs_record_monthly_usage is ENABLE ALWAYS, replaying both
--     spine.ai_runs and spine.ai_monthly_usage data dumps under
--     session_replication_role = replica would both re-fire the ai_runs trigger
--     and fail/double-count on ai_monthly_usage. Exclude spine.ai_monthly_usage
--     from data-only restores and let replayed spine.ai_runs inserts rebuild it.

BEGIN;

-- (1)
CREATE TABLE spine.ai_monthly_usage (
    usage_id    bigserial PRIMARY KEY,
    utc_month   text NOT NULL
                CHECK (utc_month ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'),
    provider    text,
    model_id    text NOT NULL,
    tokens_in   bigint NOT NULL DEFAULT 0 CHECK (tokens_in >= 0),
    tokens_out  bigint NOT NULL DEFAULT 0 CHECK (tokens_out >= 0),
    CONSTRAINT ai_monthly_usage_bucket_key
        UNIQUE NULLS NOT DISTINCT (utc_month, provider, model_id)
);

COMMENT ON TABLE spine.ai_monthly_usage IS
    'Shared UTC-month platform token totals per (utc_month, provider, '
    'model_id) for the monthly AI spend breaker (#463). Global, tenant-free, '
    'no person data: maintained atomically by an AFTER INSERT trigger on '
    'spine.ai_runs so HTTP surfaces return caller subtotal + boolean without '
    'SECURITY DEFINER (DB role spine_app still holds SELECT per 0116).';

-- (2)
INSERT INTO spine.ai_monthly_usage
    (utc_month, provider, model_id, tokens_in, tokens_out)
SELECT
    pg_catalog.to_char(created_at AT TIME ZONE 'UTC', 'YYYY-MM'),
    provider,
    model_id,
    coalesce(pg_catalog.sum(coalesce(tokens_in, 0)::bigint)::bigint, 0),
    coalesce(pg_catalog.sum(coalesce(tokens_out, 0)::bigint)::bigint, 0)
FROM spine.ai_runs
GROUP BY 1, 2, 3
HAVING coalesce(pg_catalog.sum(coalesce(tokens_in, 0)::bigint)::bigint, 0) > 0
    OR coalesce(pg_catalog.sum(coalesce(tokens_out, 0)::bigint)::bigint, 0) > 0
ON CONFLICT (utc_month, provider, model_id) DO UPDATE SET
    tokens_in  = spine.ai_monthly_usage.tokens_in  + EXCLUDED.tokens_in,
    tokens_out = spine.ai_monthly_usage.tokens_out + EXCLUDED.tokens_out;

-- (3)
CREATE FUNCTION spine.record_ai_monthly_usage()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog
AS $$
DECLARE
    v_month text;
    v_in    bigint;
    v_out   bigint;
BEGIN
    v_in  := coalesce(NEW.tokens_in, 0)::bigint;
    v_out := coalesce(NEW.tokens_out, 0)::bigint;
    IF v_in < 0 OR v_out < 0 THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'spine.ai_runs token counts cannot be negative';
    END IF;
    IF v_in = 0 AND v_out = 0 THEN
        RETURN NEW;
    END IF;
    v_month := pg_catalog.to_char(NEW.created_at AT TIME ZONE 'UTC', 'YYYY-MM');
    INSERT INTO spine.ai_monthly_usage
        (utc_month, provider, model_id, tokens_in, tokens_out)
    VALUES (v_month, NEW.provider, NEW.model_id, v_in, v_out)
    ON CONFLICT (utc_month, provider, model_id) DO UPDATE SET
        tokens_in  = spine.ai_monthly_usage.tokens_in  + EXCLUDED.tokens_in,
        tokens_out = spine.ai_monthly_usage.tokens_out + EXCLUDED.tokens_out;
    RETURN NEW;
END $$;

CREATE TRIGGER ai_runs_record_monthly_usage
    AFTER INSERT ON spine.ai_runs
    FOR EACH ROW EXECUTE FUNCTION spine.record_ai_monthly_usage();
ALTER TABLE spine.ai_runs
    ENABLE ALWAYS TRIGGER ai_runs_record_monthly_usage;

-- (4)
CREATE FUNCTION spine.guard_ai_monthly_usage()
RETURNS trigger
LANGUAGE plpgsql
SET search_path = pg_catalog
AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'spine.ai_monthly_usage cannot be deleted or truncated: '
                      'monthly platform spend totals are kept';
    END IF;
    IF TG_OP IN ('INSERT', 'UPDATE') AND pg_catalog.pg_trigger_depth() < 2 THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'spine.ai_monthly_usage is maintained solely by spine.ai_runs inserts';
    END IF;
    IF TG_OP = 'UPDATE' THEN
        IF NEW.usage_id IS DISTINCT FROM OLD.usage_id
           OR NEW.utc_month IS DISTINCT FROM OLD.utc_month
           OR NEW.provider IS DISTINCT FROM OLD.provider
           OR NEW.model_id IS DISTINCT FROM OLD.model_id THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'spine.ai_monthly_usage bucket keys cannot be rewritten';
        END IF;
        IF NEW.tokens_in < OLD.tokens_in OR NEW.tokens_out < OLD.tokens_out THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'spine.ai_monthly_usage token totals are monotone non-decreasing';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER ai_monthly_usage_is_monotone
    BEFORE INSERT OR UPDATE OR DELETE ON spine.ai_monthly_usage
    FOR EACH ROW EXECUTE FUNCTION spine.guard_ai_monthly_usage();
ALTER TABLE spine.ai_monthly_usage
    ENABLE ALWAYS TRIGGER ai_monthly_usage_is_monotone;

CREATE TRIGGER ai_monthly_usage_no_truncate
    BEFORE TRUNCATE ON spine.ai_monthly_usage
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_ai_monthly_usage();
ALTER TABLE spine.ai_monthly_usage
    ENABLE ALWAYS TRIGGER ai_monthly_usage_no_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
