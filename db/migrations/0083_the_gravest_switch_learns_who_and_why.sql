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
-- AND AN EPISODE IS A TRANSITION, NOT A STATEMENT — ON BOTH STORES, BY
-- THE SAME MECHANISM. The re-door measured the second cut writing TWO
-- episodes for one campus throw (the upsert's BEFORE INSERT fires, the
-- conflict is found, the BEFORE UPDATE fires again) and one more for
-- every write that moved nothing at all (a version bump, a re-stated
-- reason). The campus store's episode moved to an AFTER trigger for it.
-- The THIRD door then found the PLATFORM store still writing its episode
-- from the BEFORE seats — the same defect, one table over: an `INSERT …
-- ON CONFLICT DO UPDATE` on `spine.send_policy` wrote two episodes for
-- one flip, and an `ON CONFLICT DO NOTHING` wrote one for a flip that
-- never landed at all. So both stores carry the SAME SPLIT now: the
-- BEFORE seats refuse an anonymous flip (and, on the campus row, stamp
-- the named human), and ONE AFTER seat per store writes the episode —
-- after the row has landed, and only when the switch actually moved.
--
-- The tenant switch also learns the ruling's named mechanism directly:
-- `thrown_by` NOT NULL beside a `reason` that may no longer be NULL, both
-- ASSIGNED from the GUCs — and assigned ONLY when the switch moves. A
-- write that leaves `frozen` where it found it leaves the TRUE THROWER
-- STANDING: the row keeps naming the human of the act the log last
-- recorded, rather than being re-signed by whoever wrote past it.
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
-- AND THE OTHER HALF OF THE CEILING, DISCLOSED BESIDE IT: everywhere else
-- in this schema a session with NO tenant context sees NOTHING — the
-- anchor returns NULL, `tenant_id = NULL` is never true, and the harness
-- re-proves that fail-closed law on `spine.reports` ("no context sees
-- NOTHING"). `tenant_id IS NULL` is not a comparison to the anchor, so
-- the GLOBAL episodes are THE ONE EXCEPTION IN THE SYSTEM: a connection
-- that has set no tenant at all can read them, and write them. That is
-- the same publication decided above rather than a second one, and it is
-- written here so a reader who comes looking for the fail-closed law
-- finds the exception where the exception lives.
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
    moved boolean;
BEGIN
    -- THE TRANSITION TEST, asked once, of whichever store this seat
    -- rides: the campus switch keeps `frozen` in a column, the
    -- platform's in one jsonb key. Branches rather than one `OR`
    -- expression because reading OLD under TG_OP = 'INSERT' is an error
    -- in plpgsql and SQL's OR is not required to short-circuit.
    IF TG_OP = 'INSERT' THEN
        -- a landed INSERT is a transition by arrival — and "landed" is
        -- the AFTER seat's guarantee, not this line's claim (see the
        -- ON CONFLICT lesson below the triggers).
        moved := true;
    ELSIF TG_TABLE_NAME = 'tenant_send_freeze' THEN
        moved := NEW.frozen IS DISTINCT FROM OLD.frozen;
    ELSE
        -- IS DISTINCT FROM, not <>, for 0068's own reason — a NULL test
        -- ADMITS what it was written to refuse.
        moved := NEW.value -> 'frozen' IS DISTINCT FROM OLD.value -> 'frozen';
    END IF;

    -- ── THE AFTER SEATS: THE EPISODE, after the row LANDS and only on a
    -- transition (see the header) — the same shape on both stores. One
    -- act is one episode, and a write that leaves the switch where it
    -- found it is not an act. On the campus row the names come off the
    -- ROW the BEFORE seat just stamped, so the row and its episode
    -- cannot name two different humans for one throw.
    IF TG_WHEN = 'AFTER' THEN
        -- the store is asked FIRST and the state second, because plpgsql
        -- evaluates an ELSIF whenever the IF above it was false: a
        -- `moved AND TG_TABLE_NAME = …` pair put `NEW.value` in front of
        -- a campus row that has no such column, and the campus's
        -- no-op writes died on it. (Measured, red, then fixed.)
        IF moved THEN
            IF TG_TABLE_NAME = 'tenant_send_freeze' THEN
                INSERT INTO spine.send_freeze_episodes
                    (scope, tenant_id, action, actor_ref, reason)
                VALUES ('tenant', NEW.tenant_id,
                        CASE WHEN NEW.frozen THEN 'frozen'
                             ELSE 'unfrozen' END,
                        NEW.thrown_by, NEW.reason);
            -- the guard that used to sit in the BEFORE seat, kept where it
            -- now belongs: it is what the episode's `action` is computed
            -- off. 0068's CHECK has already passed by the time an AFTER
            -- trigger runs, so this is unreachable today — it is the belt
            -- for the day that CHECK stops covering this key, and it costs
            -- one comparison. (`= 'boolean'` is NULL when the key is
            -- absent, which takes NO branch: a shape we cannot read is
            -- never recorded as a freeze.)
            ELSIF jsonb_typeof(NEW.value -> 'frozen') = 'boolean' THEN
                INSERT INTO spine.send_freeze_episodes
                    (scope, tenant_id, action, actor_ref, reason)
                VALUES ('global', NULL,
                        CASE WHEN (NEW.value->>'frozen')::boolean
                             THEN 'frozen' ELSE 'unfrozen' END, actor, why);
            END IF;
        END IF;
        RETURN NULL;  -- an AFTER row trigger's return value is ignored
    END IF;

    -- ── THE BEFORE SEATS: REFUSAL (and, on the campus row, the stamp).
    IF actor IS NULL OR why IS NULL THEN
        RAISE EXCEPTION 'the gravest switch is never anonymous: a freeze '
            'moves only with app.freeze_actor and app.freeze_reason set '
            '(packages/spine/notify/freeze.py sets both, LOCAL to its own '
            'transaction) — a bare-SQL flip names no human';
    END IF;
    IF TG_TABLE_NAME = 'tenant_send_freeze' THEN
        IF moved THEN
            -- the ruling's named mechanism on the row itself — ASSIGNED,
            -- not coalesced. `coalesce(NEW.thrown_by, actor)` let a
            -- writer state one human on the row while the GUCs named
            -- another on the episode, and two names for one act is the
            -- defect this migration exists to close. The declared human
            -- wins; a writer who disagrees with it is refused a way to
            -- say so.
            NEW.thrown_by := actor;
            NEW.reason := why;
        ELSE
            -- AND ONLY ON A TRANSITION, for the same reason the episode
            -- is: a write that moves nothing is not an act, so it may not
            -- re-sign one. Held from OLD rather than merely left alone,
            -- because the upsert's `DO UPDATE SET thrown_by =
            -- EXCLUDED.thrown_by` (and any bare UPDATE) would otherwise
            -- put a new name on the row while the log still named the
            -- human who actually threw it — the row and its own history
            -- disagreeing about who did the thing.
            NEW.thrown_by := OLD.thrown_by;
            NEW.reason := OLD.reason;
        END IF;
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
-- trigger's WHEN condition cannot reference OLD values").
-- **RETRACTED, AND THE THIRD DOOR IS WHY.** This comment used to finish
-- that sentence with "and it is right to: an arriving row has no prior
-- state, so its arrival IS the transition and there is nothing to compare
-- it to" — and then wrote the episode from this seat on the strength of
-- it. The claim is FALSE, and `ON CONFLICT` is the counterexample: a
-- BEFORE INSERT fires for a row that may never arrive at all. `DO UPDATE`
-- takes the row down the UPDATE path (so this seat fires, the BEFORE
-- UPDATE fires too, and one flip was recorded TWICE), and `DO NOTHING`
-- drops it entirely (so this seat recorded a freeze that never happened
-- and left the state exactly where it was). An INSERT ATTEMPT is not a
-- transition. Only a landed row is one — which is what an AFTER seat, and
-- nothing before it, can know. This half now REFUSES and nothing else.
CREATE TRIGGER send_policy_freeze_names_its_human_on_insert BEFORE INSERT
    ON spine.send_policy FOR EACH ROW
    WHEN (NEW.policy_key = 'global_send_freeze')
    EXECUTE FUNCTION spine.a_freeze_names_its_human();
ALTER TABLE spine.send_policy
    ENABLE ALWAYS TRIGGER send_policy_freeze_names_its_human_on_insert;
-- the platform store's episode half, the campus store's shape exactly:
-- ONE AFTER seat for both events, its WHEN clause naming only the switch
-- row (a WHEN may not read OLD or TG_OP here either, so the transition
-- test lives in the function beside the refusal a reviewer greps it with).
CREATE TRIGGER send_policy_freeze_is_an_episode AFTER INSERT OR UPDATE
    ON spine.send_policy FOR EACH ROW
    WHEN (NEW.policy_key = 'global_send_freeze')
    EXECUTE FUNCTION spine.a_freeze_names_its_human();
ALTER TABLE spine.send_policy
    ENABLE ALWAYS TRIGGER send_policy_freeze_is_an_episode;
-- INSERT too, because a campus's FIRST throw is an INSERT (the upsert's
-- other arm) — guarding only UPDATE would leave the first freeze in a
-- campus's history the one nobody signed. This half REFUSES, and STAMPS
-- the named human ON A TRANSITION; it no longer writes the episode.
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

-- ── the ruling's last leg: an unfreeze is an UPDATE, never a DELETE ───
-- Q-25 ruled the freeze→unfreeze history is "never DELETE", and that was
-- true of the LOG and false of the SWITCH: `DELETE FROM
-- spine.tenant_send_freeze` lifted a campus's freeze with no episode, no
-- thrower and no trace, because the fence reads a MISSING campus row as
-- NOT FROZEN (send.py's `COALESCE(…, false)`) — the deletion IS the lift,
-- and a silent one. The episode log's own history-refusal idiom, one
-- table over.
-- The GLOBAL row deliberately gets no such guard, and the asymmetry is
-- the fence's own shape: a missing `global_send_freeze` row reads FROZEN
-- (send.py's `COALESCE(…, true)`) and every epoch read refuses outright
-- ("the send-policy rows (0067) are missing"), so deleting it fails
-- CLOSED and loudly. Deleting the campus row fails OPEN and silently,
-- which is the one that needs stopping.
CREATE FUNCTION spine.a_freeze_is_lifted_not_deleted() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'an unfreeze is an UPDATE to false, never a DELETE: '
        'the fence reads a missing campus row as NOT FROZEN, so dropping '
        'it lifts the gravest switch with no episode and erases the human '
        'who threw it';
END $$;
CREATE TRIGGER tenant_send_freeze_no_delete BEFORE DELETE
    ON spine.tenant_send_freeze FOR EACH ROW
    EXECUTE FUNCTION spine.a_freeze_is_lifted_not_deleted();
ALTER TABLE spine.tenant_send_freeze
    ENABLE ALWAYS TRIGGER tenant_send_freeze_no_delete;
CREATE TRIGGER tenant_send_freeze_no_truncate BEFORE TRUNCATE
    ON spine.tenant_send_freeze FOR EACH STATEMENT
    EXECUTE FUNCTION spine.a_freeze_is_lifted_not_deleted();
ALTER TABLE spine.tenant_send_freeze
    ENABLE ALWAYS TRIGGER tenant_send_freeze_no_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0083', '(computed by the apply harness at apply time)');
COMMIT;
