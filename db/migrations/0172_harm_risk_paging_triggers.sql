-- 0172_harm_risk_paging_triggers.sql — Phase 3 [P1] Automatic Harm-Risk Paging
-- Triggers (3_Engineering.md §8: automatic paging triggers on model-confidence
-- collapse / circuit-breaker open AND notify cap/freeze/dead-letter anomalies).
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.harm_risk_episodes: durable, tenant-scoped, FORCE-RLS'd ledger
--       of detected harm-risk episodes across Class A ('model': breaker_open,
--       model_confidence_collapse) and Class B ('notify': notify_send_freeze,
--       notify_cap_anomaly, notify_dead_letter_surge). One open episode per
--       (tenant_id, signal_kind, dedup_key) via a partial unique index keeps
--       repeated worker beats idempotent and deduplicated, while a resolved
--       episode that later recurs opens a fresh episode_id and pages anew.
--       Records structured, PII-free telemetry only (counts, rates, window
--       bounds, provider/scope tokens — never report text or person refs) and
--       preserves unconfigured/suppressed states explicitly when no on-call
--       contact or roster is configured or storm bounds apply.
--   (2) ENABLE ALWAYS guards keeping episode history intact (no DELETE or
--       TRUNCATE; identity fields immutable; resolved episodes never reopened
--       in place; page_id written at most once).
--   (3) widens spine.pages.subject_kind (restated whole from 0163) with
--       'harm_risk_model' and 'harm_risk_notify' so harm-risk pages ride the
--       real spine.pages + page_delivery + ack + stale-escalation machinery.
--
-- No event literal is added (pages reuse ratified page.sent / page.acknowledged
-- / page.stale_escalated with card_id IS NULL and scope = 'system'). No GRANT
-- is written: spine_app reaches spine.harm_risk_episodes through 0116's default
-- privileges.

BEGIN;

-- (1) durable harm-risk episode state (zero PII, tenant-isolated, FORCE RLS)
CREATE TABLE spine.harm_risk_episodes (
    episode_id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id          uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    signal_class       text NOT NULL,
    signal_kind        text NOT NULL,
    dedup_key          text NOT NULL,
    opened_at          timestamptz NOT NULL,
    last_observed_at   timestamptz NOT NULL,
    resolved_at        timestamptz,
    observation_count  integer NOT NULL DEFAULT 1,
    page_id            uuid,
    paged_at           timestamptz,
    suppression_reason text,
    metrics            jsonb NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT harm_risk_signal_class_check CHECK (
        signal_class IN ('model', 'notify')),
    CONSTRAINT harm_risk_signal_kind_check CHECK (
        signal_kind IN (
            'breaker_open',
            'model_confidence_collapse',
            'notify_send_freeze',
            'notify_cap_anomaly',
            'notify_dead_letter_surge')),
    CONSTRAINT harm_risk_class_kind_coherent CHECK (
        (signal_class = 'model'
            AND signal_kind IN ('breaker_open', 'model_confidence_collapse'))
        OR (signal_class = 'notify'
            AND signal_kind IN (
                'notify_send_freeze',
                'notify_cap_anomaly',
                'notify_dead_letter_surge'))),
    -- two comparisons, never BETWEEN (test_hardener_names_its_catalogs)
    CONSTRAINT harm_risk_dedup_key_nonempty CHECK (
        length(dedup_key) >= 1 AND length(dedup_key) <= 128
        AND btrim(dedup_key) <> ''),
    CONSTRAINT harm_risk_observation_positive CHECK (
        observation_count >= 1),
    CONSTRAINT harm_risk_times_ordered CHECK (
        last_observed_at >= opened_at
        AND (resolved_at IS NULL OR resolved_at >= opened_at)
        AND (paged_at IS NULL OR paged_at >= opened_at)),
    -- two comparisons, never BETWEEN (test_hardener_names_its_catalogs);
    -- finite + Python-representable bounds match 0142 so poisoned infinity
    -- or BC stamps can never break sweep deserialization.
    CONSTRAINT harm_risk_times_finite CHECK (
        pg_catalog.isfinite(opened_at)
        AND pg_catalog.isfinite(last_observed_at)
        AND (resolved_at IS NULL OR pg_catalog.isfinite(resolved_at))
        AND (paged_at IS NULL OR pg_catalog.isfinite(paged_at))
        AND opened_at >= '2000-01-01Z'
        AND opened_at < '2100-01-01Z'
        AND last_observed_at >= '2000-01-01Z'
        AND last_observed_at < '2100-01-01Z'
        AND (resolved_at IS NULL
             OR (resolved_at >= '2000-01-01Z' AND resolved_at < '2100-01-01Z'))
        AND (paged_at IS NULL
             OR (paged_at >= '2000-01-01Z' AND paged_at < '2100-01-01Z'))),
    CONSTRAINT harm_risk_page_and_paged_at_whole CHECK (
        (page_id IS NULL) = (paged_at IS NULL)),
    CONSTRAINT harm_risk_metrics_is_object CHECK (
        jsonb_typeof(metrics) = 'object'),
    CONSTRAINT harm_risk_suppression_nonempty CHECK (
        suppression_reason IS NULL
        OR (length(suppression_reason) >= 1
            AND length(suppression_reason) <= 128
            AND btrim(suppression_reason) <> '')),
    CONSTRAINT harm_risk_page_fkey FOREIGN KEY (tenant_id, page_id)
        REFERENCES spine.pages (tenant_id, page_id)
);

COMMENT ON TABLE spine.harm_risk_episodes IS
    'Detected harm-risk paging episodes (model confidence collapse / breaker '
    'open; notify freeze / cap anomaly / dead-letter surge). Tenant-scoped, '
    'FORCE RLS, structured PII-free metrics only.';

CREATE UNIQUE INDEX harm_risk_one_open_episode
    ON spine.harm_risk_episodes (tenant_id, signal_kind, dedup_key)
    WHERE resolved_at IS NULL;

CREATE INDEX harm_risk_episodes_tenant_signal_opened
    ON spine.harm_risk_episodes (tenant_id, signal_kind, opened_at DESC);

CREATE INDEX harm_risk_episodes_tenant_signal_paged
    ON spine.harm_risk_episodes (tenant_id, signal_kind, paged_at DESC)
    WHERE paged_at IS NOT NULL;

ALTER TABLE spine.harm_risk_episodes ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.harm_risk_episodes FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.harm_risk_episodes
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- (2) history-keeping guard (pinned search_path, ENABLE ALWAYS)
CREATE FUNCTION spine.a_harm_risk_episode_is_kept()
RETURNS trigger LANGUAGE plpgsql
SET search_path = pg_catalog, pg_temp AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a_harm_risk_episode_is_kept: removing a harm-risk '
                      'episode would erase the audit record of a harm-risk trigger';
    END IF;
    IF TG_OP = 'INSERT' THEN
        RETURN NEW;
    END IF;
    IF NEW.episode_id IS DISTINCT FROM OLD.episode_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.signal_class IS DISTINCT FROM OLD.signal_class
       OR NEW.signal_kind IS DISTINCT FROM OLD.signal_kind
       OR NEW.dedup_key IS DISTINCT FROM OLD.dedup_key
       OR NEW.opened_at IS DISTINCT FROM OLD.opened_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a_harm_risk_episode_is_kept: episode identity is immutable once opened';
    END IF;
    IF OLD.resolved_at IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a_harm_risk_episode_is_kept: a resolved episode is closed; '
                      'a recurrence must open a new episode';
    END IF;
    IF (OLD.page_id IS NOT NULL AND NEW.page_id IS DISTINCT FROM OLD.page_id)
       OR (OLD.paged_at IS NOT NULL AND NEW.paged_at IS DISTINCT FROM OLD.paged_at) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a_harm_risk_episode_is_kept: page_id and paged_at are written once';
    END IF;
    IF NEW.observation_count < OLD.observation_count THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a_harm_risk_episode_is_kept: observation_count never decreases';
    END IF;
    IF NEW.last_observed_at < OLD.last_observed_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a_harm_risk_episode_is_kept: last_observed_at never moves backward';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER a_harm_risk_episode_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.harm_risk_episodes
    FOR EACH ROW EXECUTE FUNCTION spine.a_harm_risk_episode_is_kept();
ALTER TABLE spine.harm_risk_episodes
    ENABLE ALWAYS TRIGGER a_harm_risk_episode_is_kept;
CREATE TRIGGER a_harm_risk_episode_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.harm_risk_episodes
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_harm_risk_episode_is_kept();
ALTER TABLE spine.harm_risk_episodes
    ENABLE ALWAYS TRIGGER a_harm_risk_episode_is_kept_by_truncate;

-- (3) the page lane's subject list, restated whole from 0163, two values appended
ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
 subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff','appeal_unanswered','record_request_unanswered','record_request_flood','stopped_beat','observer_silent','harm_risk_model','harm_risk_notify'));

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0172', '(computed by the apply harness at apply time)');

COMMIT;
