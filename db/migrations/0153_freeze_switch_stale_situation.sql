-- 0153_freeze_switch_stale_situation.sql — issue #1180 ("Refuse the lift,
-- never the stop", founder ruling of 1 December 2026 beside R2).
--
-- WHAT THIS ADDS, expand-only (zero weakening shapes, zero grants):
--   (1) spine.send_freeze_episodes.situation_changed (boolean NOT NULL DEFAULT
--       false): records durably when a campus stop landed after the campus's
--       open period changed since the operator typed her reason (a colleague
--       froze and lifted meanwhile). Restricted by CHECK to tenant `frozen`
--       episodes only, stamped at INSERT time by one new ENABLE ALWAYS BEFORE
--       INSERT trigger reading transaction-local `app.freeze_situation_changed`
--       (set by `packages/spine/notify/freeze.py::set_freeze`). Every 0083
--       immutability trigger (no UPDATE, no DELETE, no TRUNCATE) stays
--       untouched — ADD COLUMN DDL does not fire row triggers (0093 precedent).
--   (2) UNIQUE (tenant_id, episode_id) on spine.send_freeze_episodes so the
--       append-only reason-review table carries a composite tenancy-preserving
--       foreign key (0152 precedent).
--   (3) spine.send_freeze_reason_reviews: append-only record of an operator's
--       post-stop confirmation or replacement of a stale-situation freeze's
--       reason, without ever unfreezing. FORCE RLS (`tenant_isolation`),
--       at most one review per `(tenant_id, episode_id)`, `spine.is_visible_text`
--       on `reason`, one ENABLE ALWAYS BEFORE INSERT guard verifying the
--       target episode is a tenant `frozen` episode with
--       `situation_changed = true`, and two ENABLE ALWAYS immutability
--       triggers refusing UPDATE, DELETE, and TRUNCATE.
--       Staff handles and operational freeze reasons only — never member data.
--       No GRANT is written: spine_app reaches the table and sequence through
--       0116's default privileges.

BEGIN;

-- (1) + (2)
ALTER TABLE spine.send_freeze_episodes
    ADD COLUMN situation_changed boolean NOT NULL DEFAULT false,
    ADD CONSTRAINT send_freeze_episodes_situation_changed_scope
        CHECK (NOT situation_changed OR (scope = 'tenant' AND action = 'frozen')),
    ADD CONSTRAINT send_freeze_episodes_tenant_episode
        UNIQUE (tenant_id, episode_id);

COMMENT ON COLUMN spine.send_freeze_episodes.situation_changed IS
    'Issue #1180 (founder ruling 2026-12-01, "Refuse the lift, never the '
    'stop"): true when a campus stop froze immediately even though another '
    'campus freeze/lift occurred after the operator''s screen read the open '
    'period she typed her reason in. Immutable once inserted.';

CREATE FUNCTION spine.a_freeze_episode_notes_situation_change()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.scope = 'tenant'
       AND NEW.action = 'frozen'
       AND current_setting('app.freeze_situation_changed', true) = 'true' THEN
        NEW.situation_changed := true;
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER freeze_episode_notes_situation_change
    BEFORE INSERT ON spine.send_freeze_episodes
    FOR EACH ROW
    EXECUTE FUNCTION spine.a_freeze_episode_notes_situation_change();
ALTER TABLE spine.send_freeze_episodes
    ENABLE ALWAYS TRIGGER freeze_episode_notes_situation_change;

-- (3)
CREATE TABLE spine.send_freeze_reason_reviews (
    review_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    episode_id  uuid NOT NULL,
    decision    text NOT NULL CHECK (decision IN ('confirmed', 'replaced')),
    actor_ref   text NOT NULL CHECK (actor_ref ~ '^[!-~]{1,64}$'),
    -- two comparisons, never BETWEEN (test_hardener_names_its_catalogs),
    -- plus spine.is_visible_text (0107/0109) rejecting zero-width and bidi chars
    reason      text NOT NULL CHECK (
                    length(reason) >= 1 AND length(reason) <= 512
                    AND btrim(reason) <> '' AND reason !~ '[[:cntrl:]]'
                    AND spine.is_visible_text(reason)),
    at          timestamptz NOT NULL DEFAULT now(),
    review_seq  bigserial NOT NULL,
    CONSTRAINT send_freeze_reason_reviews_one_per_episode
        UNIQUE (tenant_id, episode_id),
    CONSTRAINT send_freeze_reason_reviews_episode_fk FOREIGN KEY
        (tenant_id, episode_id)
        REFERENCES spine.send_freeze_episodes (tenant_id, episode_id)
);

COMMENT ON TABLE spine.send_freeze_reason_reviews IS
    'Issue #1180 (founder ruling 2026-12-01): append-only operator '
    'confirmation or replacement of the reason recorded on a campus freeze '
    'episode whose situation changed while the reason was being typed. '
    'Never unfreezes and never edits spine.send_freeze_episodes. Staff '
    'handles and operational freeze reasons only.';

ALTER TABLE spine.send_freeze_reason_reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.send_freeze_reason_reviews FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.send_freeze_reason_reviews
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

CREATE FUNCTION spine.a_freeze_reason_review_targets_stale_stop()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM spine.send_freeze_episodes e
        WHERE e.tenant_id = NEW.tenant_id
          AND e.episode_id = NEW.episode_id
          AND e.scope = 'tenant'
          AND e.action = 'frozen'
          AND e.situation_changed = true
    ) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a freeze reason review must target a tenant frozen '
                      'episode recorded with situation_changed = true';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER freeze_reason_reviews_targets_stale_stop
    BEFORE INSERT ON spine.send_freeze_reason_reviews
    FOR EACH ROW
    EXECUTE FUNCTION spine.a_freeze_reason_review_targets_stale_stop();
ALTER TABLE spine.send_freeze_reason_reviews
    ENABLE ALWAYS TRIGGER freeze_reason_reviews_targets_stale_stop;

CREATE FUNCTION spine.a_freeze_reason_review_is_history()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'a freeze reason review is history: the gravest '
        'switch''s confirmation or replacement record is never edited, '
        'deleted, or truncated';
END $$;

CREATE TRIGGER freeze_reason_reviews_no_mutation
    BEFORE UPDATE OR DELETE ON spine.send_freeze_reason_reviews
    FOR EACH ROW
    EXECUTE FUNCTION spine.a_freeze_reason_review_is_history();
ALTER TABLE spine.send_freeze_reason_reviews
    ENABLE ALWAYS TRIGGER freeze_reason_reviews_no_mutation;

CREATE TRIGGER freeze_reason_reviews_no_truncate
    BEFORE TRUNCATE ON spine.send_freeze_reason_reviews
    FOR EACH STATEMENT
    EXECUTE FUNCTION spine.a_freeze_reason_review_is_history();
ALTER TABLE spine.send_freeze_reason_reviews
    ENABLE ALWAYS TRIGGER freeze_reason_reviews_no_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0153', '(computed by the apply harness at apply time)');

COMMIT;
