-- 0083 — Q-25, RULED card 7 (2026-08-08): the kill switch keeps a named
-- human. The freeze rows recorded what/when; a throw overwrote and no one
-- was named. Now every freeze/unfreeze is an EPISODE: actor + reason +
-- moment, INSERT-only, never deletable — history, not state. GLOBAL table
-- (like send_policy): a global episode has no tenant, so RLS would hide
-- it; tenant-scoped episodes carry the tenant loosely (a log's reference,
-- deliberately unFK'd — an episode must outlive anything, and the census
-- counts stay still).
BEGIN;
CREATE TABLE spine.send_freeze_episodes (
    episode_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    scope      text NOT NULL CHECK (scope IN ('global','tenant')),
    tenant_id  uuid,
    CHECK ((scope = 'global') = (tenant_id IS NULL)),
    action     text NOT NULL CHECK (action IN ('frozen','unfrozen')),
    actor_ref  text NOT NULL CHECK (length(actor_ref) > 0),
    reason     text NOT NULL CHECK (length(reason) > 0),
    at         timestamptz NOT NULL DEFAULT now()
);
CREATE FUNCTION spine.a_freeze_episode_is_history() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'a freeze episode is history: the gravest switch''s '
        'record is never edited, deleted, or truncated';
END $$;
CREATE TRIGGER freeze_episodes_no_update BEFORE UPDATE
    ON spine.send_freeze_episodes FOR EACH ROW
    EXECUTE FUNCTION spine.a_freeze_episode_is_history();
ALTER TABLE spine.send_freeze_episodes
    ENABLE ALWAYS TRIGGER freeze_episodes_no_update;
CREATE TRIGGER freeze_episodes_no_delete BEFORE DELETE
    ON spine.send_freeze_episodes FOR EACH ROW
    EXECUTE FUNCTION spine.a_freeze_episode_is_history();
ALTER TABLE spine.send_freeze_episodes
    ENABLE ALWAYS TRIGGER freeze_episodes_no_delete;
CREATE TRIGGER freeze_episodes_no_truncate BEFORE TRUNCATE
    ON spine.send_freeze_episodes FOR EACH STATEMENT
    EXECUTE FUNCTION spine.a_freeze_episode_is_history();
ALTER TABLE spine.send_freeze_episodes
    ENABLE ALWAYS TRIGGER freeze_episodes_no_truncate;
INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0083', '(computed by the apply harness at apply time)');
COMMIT;
