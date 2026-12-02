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
--       provider, and model_id.
--   (3) SECURITY INVOKER ENABLE ALWAYS AFTER INSERT trigger on spine.ai_runs
--       that upserts NEW.tokens_in / NEW.tokens_out into the matching bucket.
--       Runs inside the same transaction as the ai_runs INSERT (so rolled-back
--       transactions never drift) and rides 0116's default privileges for
--       spine_app (SELECT, INSERT, UPDATE on spine tables; USAGE, SELECT on
--       spine sequences; EXECUTE on spine functions).
--   (4) ENABLE ALWAYS monotonicity + no-delete/no-truncate guards on
--       spine.ai_monthly_usage so recorded platform usage can never be lowered
--       or erased to reset the monthly spend breaker.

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
    'spine.ai_runs so spine_app (NOSUPERUSER NOBYPASSRLS) can evaluate the '
    'platform ceiling without SECURITY DEFINER or cross-tenant row reads.';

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
    v_month := pg_catalog.to_char(NEW.created_at AT TIME ZONE 'UTC', 'YYYY-MM');
    v_in    := coalesce(NEW.tokens_in, 0)::bigint;
    v_out   := coalesce(NEW.tokens_out, 0)::bigint;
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
    RETURN NEW;
END $$;

CREATE TRIGGER ai_monthly_usage_is_monotone
    BEFORE UPDATE OR DELETE ON spine.ai_monthly_usage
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
