-- 0083 — Q-25, RULED card 7 (2026-08-08): the kill switch keeps a named
-- human. The freeze rows recorded what/when; a throw overwrote and no one
-- was named. Now every freeze/unfreeze is an EPISODE: actor + reason +
-- moment, INSERT-only, never deletable — history, not state.
--
-- **AND THE EPISODE IS WRITTEN BY THE SCHEMA, NOT BY WHOEVER REMEMBERED
-- TO.** The first cut of this migration created the log and left the
-- writing to one Python function, so the sentence above was true of
-- `set_freeze` and false of the database: a bare `UPDATE
-- spine.send_policy SET value = '{"frozen": true}'` still threw the
-- gravest switch in the system anonymously, and "every freeze is an
-- EPISODE" was a claim about a caller. The door refused it. The
-- triggers below BIND the claim — both freeze stores read the named
-- human out of `app.freeze_actor` / `app.freeze_reason`, REFUSE the flip
-- when either is unset, and write the episode themselves. A flip that
-- names nobody does not happen, whoever holds the connection.
--
-- AND AN EPISODE IS A TRANSITION, NOT A STATEMENT. The re-door measured
-- the second cut writing TWO episodes for one campus throw (the upsert's
-- BEFORE INSERT fires, the conflict is found, the BEFORE UPDATE fires
-- again) and one more for every write that moved nothing at all (a
-- version bump, a re-stated reason). So the campus store's episode is
-- written by an AFTER trigger — which does not fire for the INSERT arm
-- that took the UPDATE path — guarded by an actual state change, and the
-- global trigger's WHEN clause now says the same thing about `frozen`.
--
-- The tenant switch also learns the ruling's named mechanism directly:
-- `thrown_by` NOT NULL beside a `reason` that may no longer be NULL, both
-- filled from the GUCs when the writer did not say them.
--
-- The log is TENANT-SCOPED with FORCE RLS like every table carrying a
-- tenant_id, plus ONE named second policy: a GLOBAL episode has no
-- tenant, and the platform's own freeze is not one campus's secret — it
-- governs all of them and every one of them may read it. That second
-- policy is a REVIEWED law change to the exact-policy census in
-- db/apply_harness.py (step 3b), recorded there in the same act. Because
-- a global episode IS cross-tenant readable, its `reason` is operational
-- words about a switch — never person-data. DISCLOSED IN THE SAME
-- BREATH, because a `WITH CHECK` is a WRITE grant and not only a read
-- one: that second policy lets any campus's session INSERT a
-- tenant-NULL episode — a platform-freeze record naming whoever it
-- likes — which is narrower than the alternative it replaced (no RLS on
-- the table at all, which unpoliced every campus's half too) and is the
-- known ceiling of publishing the global half this way. The tenant
-- reference is deliberately unFK'd: an episode must outlive anything it
-- names.

BEGIN;

-- ── the episode log ──────────────────────────────────────────────────
CREATE TABLE spine.send_freeze_episodes (
    episode_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    scope      text NOT NULL CHECK (scope IN ('global','tenant')),
    tenant_id  uuid,
    CHECK ((scope = 'global') = (tenant_id IS NULL)),
    action     text NOT NULL CHECK (action IN ('frozen','unfrozen')),
    -- the house register for a named seat (0048/0050/0054): printable,
    -- whitespace-free, capped. `length(actor_ref) > 0` was the first cut
    -- and it admits a single space — a name nobody can be held to.
    actor_ref  text NOT NULL CHECK (actor_ref ~ '^[!-~]{1,64}$'),
    -- a reason is a SENTENCE, so spaces are lawful and unicode is not
    -- worth refusing (a campus writes "café flooded"); what a recorded
    -- reason may not be is blank, unbounded, or carrying control
    -- characters that would break the line it is read on.
    reason     text NOT NULL CHECK (length(reason) BETWEEN 1 AND 512
                   AND btrim(reason) <> '' AND reason !~ '[[:cntrl:]]'),
    at         timestamptz NOT NULL DEFAULT now()
);
-- ponytail: no index. The log is written once per throw (a human act,
-- not a stream) and nothing reads it yet; a seq scan over a table this
-- size is free. Add (tenant_id, at) the day an episode READ matters.

ALTER TABLE spine.send_freeze_episodes ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.send_freeze_episodes FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.send_freeze_episodes
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());
-- THE ONE NAMED SECOND POLICY IN THE SYSTEM, and the reason it is not a
-- convenience: a global freeze stops every campus's sends, so hiding its
-- episode behind a tenant predicate would leave every campus governed by
-- a record none of them can read. Permissive policies OR together, so
-- this widens READ and WRITE to `tenant_id IS NULL` rows ONLY — a
-- tenant's episodes stay isolated by the policy above.
CREATE POLICY global_episodes_visible ON spine.send_freeze_episodes
    USING (tenant_id IS NULL) WITH CHECK (tenant_id IS NULL);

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

-- ── the tenant switch learns WHO threw it ────────────────────────────
-- NOT NULL with no backfill because there is nothing to backfill: 0067
-- seeds no rows and no writer has ever made one. Naming a human for a
-- throw that predates the column would be inventing the exact fact this
-- migration exists to record.
ALTER TABLE spine.tenant_send_freeze
    ADD COLUMN thrown_by text NOT NULL CHECK (thrown_by ~ '^[!-~]{1,64}$'),
    ALTER COLUMN reason SET NOT NULL,
    ADD CONSTRAINT tenant_send_freeze_reason_is_stated
        CHECK (length(reason) BETWEEN 1 AND 512
               AND btrim(reason) <> '' AND reason !~ '[[:cntrl:]]');

-- ── the bind: a freeze names a human, or it does not happen ──────────
-- ONE function for both stores, the way 0068's bump is one function for
-- both: the refusal sentence exists in exactly one place, so a probe can
-- cite it and a reviewer can grep it.
CREATE FUNCTION spine.a_freeze_names_its_human() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    actor text := nullif(current_setting('app.freeze_actor', true), '');
    why   text := nullif(current_setting('app.freeze_reason', true), '');
BEGIN
    -- THE CAMPUS EPISODE, AFTER THE ROW LANDS AND ONLY ON A TRANSITION
    -- (see the header): one act is one episode, and a write that leaves
    -- `frozen` where it found it is not an act. The names come off the
    -- ROW the BEFORE half just stamped, so the row and its episode
    -- cannot name two different humans for one throw.
    IF TG_WHEN = 'AFTER' THEN
        IF TG_OP = 'INSERT' OR NEW.frozen IS DISTINCT FROM OLD.frozen THEN
            INSERT INTO spine.send_freeze_episodes
                (scope, tenant_id, action, actor_ref, reason)
            VALUES ('tenant', NEW.tenant_id,
                    CASE WHEN NEW.frozen THEN 'frozen' ELSE 'unfrozen' END,
                    NEW.thrown_by, NEW.reason);
        END IF;
        RETURN NULL;  -- an AFTER row trigger's return value is ignored
    END IF;
    IF actor IS NULL OR why IS NULL THEN
        RAISE EXCEPTION 'the gravest switch is never anonymous: a freeze '
            'moves only with app.freeze_actor and app.freeze_reason set '
            '(packages/spine/notify/freeze.py sets both, LOCAL to its own '
            'transaction) — a bare-SQL flip names no human';
    END IF;
    IF TG_TABLE_NAME = 'tenant_send_freeze' THEN
        -- the ruling's named mechanism on the row itself — ASSIGNED, not
        -- coalesced. `coalesce(NEW.thrown_by, actor)` let a writer state
        -- one human on the row while the GUCs named another on the
        -- episode, and two names for one act is the defect this
        -- migration exists to close. The declared human wins; a writer
        -- who disagrees with it is refused a way to say so.
        NEW.thrown_by := actor;
        NEW.reason := why;
    ELSE
        -- a malformed value is 0068's typed CHECK to refuse, and a CHECK
        -- fires AFTER this trigger: recording an episode for a row that
        -- will not land would claim a flip that never happened. (IS
        -- DISTINCT FROM, not <>, for 0068's own reason — a NULL test
        -- ADMITS what it was written to refuse.)
        IF jsonb_typeof(NEW.value -> 'frozen') IS DISTINCT FROM 'boolean'
        THEN
            RETURN NEW;
        END IF;
        INSERT INTO spine.send_freeze_episodes
            (scope, tenant_id, action, actor_ref, reason)
        VALUES ('global', NULL,
                CASE WHEN (NEW.value->>'frozen')::boolean THEN 'frozen'
                     ELSE 'unfrozen' END, actor, why);
    END IF;
    RETURN NEW;
END $$;

-- the GLOBAL switch is ONE row of a policy table, so the trigger is
-- scoped to it by a WHEN clause: the cap and the windows are ordinary
-- ratified policy and are not the kill switch. The second half of that
-- clause is the transition: a bump of `version` or `ratified_by` on this
-- row is not a freeze and does not get an episode.
CREATE TRIGGER send_policy_freeze_names_its_human BEFORE UPDATE
    ON spine.send_policy FOR EACH ROW
    WHEN (NEW.policy_key = 'global_send_freeze'
          AND NEW.value -> 'frozen' IS DISTINCT FROM OLD.value -> 'frozen')
    EXECUTE FUNCTION spine.a_freeze_names_its_human();
ALTER TABLE spine.send_policy
    ENABLE ALWAYS TRIGGER send_policy_freeze_names_its_human;
-- and the INSERT arm, because DELETE-then-INSERT throws the same switch
-- and would have signed it with nobody. A SECOND trigger rather than one
-- more word in the event list above, because postgres refuses a WHEN
-- clause that reads OLD the moment INSERT is in the list ("INSERT
-- trigger's WHEN condition cannot reference OLD values") — and it is
-- right to: an arriving row has no prior state, so its arrival IS the
-- transition and there is nothing to compare it to.
CREATE TRIGGER send_policy_freeze_names_its_human_on_insert BEFORE INSERT
    ON spine.send_policy FOR EACH ROW
    WHEN (NEW.policy_key = 'global_send_freeze')
    EXECUTE FUNCTION spine.a_freeze_names_its_human();
ALTER TABLE spine.send_policy
    ENABLE ALWAYS TRIGGER send_policy_freeze_names_its_human_on_insert;
-- INSERT too, because a campus's FIRST throw is an INSERT (the upsert's
-- other arm) — guarding only UPDATE would leave the first freeze in a
-- campus's history the one nobody signed. This half REFUSES and STAMPS;
-- it no longer writes the episode.
CREATE TRIGGER tenant_send_freeze_names_its_human BEFORE INSERT OR UPDATE
    ON spine.tenant_send_freeze FOR EACH ROW
    EXECUTE FUNCTION spine.a_freeze_names_its_human();
ALTER TABLE spine.tenant_send_freeze
    ENABLE ALWAYS TRIGGER tenant_send_freeze_names_its_human;
-- the episode half — AFTER, so the upsert's conflict path writes ONE
-- episode instead of two, and with no WHEN clause because the condition
-- it needs (TG_OP, and OLD on a trigger that also fires for INSERT) is
-- exactly what a WHEN clause may not read; it lives in the function's
-- first branch instead, where a reviewer greps it beside the refusal.
CREATE TRIGGER tenant_send_freeze_is_an_episode AFTER INSERT OR UPDATE
    ON spine.tenant_send_freeze FOR EACH ROW
    EXECUTE FUNCTION spine.a_freeze_names_its_human();
ALTER TABLE spine.tenant_send_freeze
    ENABLE ALWAYS TRIGGER tenant_send_freeze_is_an_episode;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0083', '(computed by the apply harness at apply time)');
COMMIT;
