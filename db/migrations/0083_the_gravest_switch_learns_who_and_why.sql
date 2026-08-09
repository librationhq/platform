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
-- AND "MOVED" IS THE FENCE'S WORD, NOT THE WRITER'S — the FOURTH door's
-- finding. The cut before it said an arriving row is a transition *by
-- arriving*, so the first row a campus ever gets recorded a freeze
-- episode no matter what it said: seating a brand-new campus at
-- `frozen = false` — which changes nothing about that campus — entered
-- the history as an UNFREEZE that never happened. A store with no row is
-- not a store with no STATE. The FENCE reads the absence (send.py's two
-- COALESCEs), and it reads the two stores in OPPOSITE directions: a
-- campus with no row is NOT FROZEN, the platform with no row is FROZEN.
-- So the arrival test is the fence's own reading — a campus row that
-- arrives `true` is the throw, and one that arrives `false` moves
-- nothing and is REFUSED for it exactly like any other non-act (from
-- the AFTER seat, which is the only one that can tell an arrival from
-- an upsert on its way to the UPDATE path — see the fifth door below).
--
-- AND THE FIFTH DOOR ASKED THE QUESTION THE FOURTH ANSWERED AROUND:
-- WHO SAYS THE PLATFORM ROW MAY BE ABSENT? The cure above read the
-- platform store's absence as FROZEN and then judged an arriving row
-- against it — sound reasoning about an absence that could be
-- MANUFACTURED. `spine.send_policy` carried NONE of the three guards
-- `spine.tenant_send_freeze` carries, so `DELETE FROM spine.send_policy
-- WHERE policy_key = 'global_send_freeze'` — or a TRUNCATE, or an
-- UPDATE re-keying that row to any other name — produced a world with
-- no switch in it, and the next INSERT walked in as a "lift" that
-- nobody threw and the log recorded in a named human's name. That the
-- deletion failed CLOSED (every epoch read refuses outright when the
-- 0067 rows are missing) made it SAFE and never made it TRUE. So the
-- platform row now carries the same three refusals, by the same
-- function: ITS ABSENCE IS UNMANUFACTURABLE. 0067 seeds it, nothing may
-- drop it, nothing may truncate the table under it, and no policy row
-- may be re-keyed at all — a key IS a policy row's identity, and moving
-- one is one row's disappearance and another's arrival in a single
-- write.
-- Which makes the PLATFORM half of the arrival test dead code, and it
-- is DELETED rather than kept as a comforting belt (a guard nothing can
-- reach is a claim, and this migration has spent five doors learning
-- the difference): the only INSERT that can now reach that row is one
-- landing on a row already there, and the primary key is what answers
-- it. The campus store keeps its arrival test — a campus legitimately
-- has no row until its first throw, and that is the last store where
-- "moved" has to be read off the fence.
--
-- The tenant switch also learns the ruling's named mechanism directly:
-- `thrown_by` NOT NULL beside a `reason` that may no longer be NULL,
-- both ASSIGNED from the GUCs. And a write that leaves the switch where
-- it found it no longer has to be *passed over* carefully, on either
-- store OR EITHER ARM: IT IS REFUSED, BY NAME — the UPDATE before it
-- lands (so 0068's version cannot move under it), the ARRIVAL after it
-- does (because a BEFORE INSERT fires for rows that never arrive, and
-- refusing there refused lawful LIFTS: measured, red, moved). Holding
-- the old name and dropping the new one kept the row honest and threw a
-- human's words away without telling them — the writer stated an actor
-- and a reason for an act that never happened, and the system said
-- nothing. The TRUE THROWER still stands on the row, for a stronger
-- reason than before: the re-statement never lands at all.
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
-- known ceiling of publishing the global half this way. AND THE FIRST
-- POLICY'S `WITH CHECK` IS THE SAME CLASS ONE ROW OVER, said here so the
-- ceiling reads whole: `tenant_isolation` lets a campus's own session
-- INSERT an episode for ITSELF, so this log is sealed against other
-- campuses and against erasure — never against a campus writing its own
-- history. The tenant reference is deliberately unFK'd: an episode must
-- outlive anything it names.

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
        -- AN ARRIVING ROW IS READ THE WAY THE FENCE READS ITS ABSENCE
        -- (the fourth door; see the header). The prior state of a store
        -- with no row is not "nothing" — it is whatever send.py's
        -- COALESCE says. So the campus row moved iff it arrives FROZEN.
        -- ("Landed" is still the AFTER seat's guarantee and not this
        -- line's claim — the ON CONFLICT lesson below the triggers —
        -- which is exactly why only that seat may trust this answer.)
        -- ONLY THE CAMPUS STORE REACHES THIS BRANCH, and that is a
        -- property now rather than a hope (the fifth door; see the
        -- header): the platform row's absence is unmanufacturable, so no
        -- INSERT can land on it, so no seat of this function on
        -- `spine.send_policy` fires for INSERT at all. Its arm here —
        -- which read the platform's absence as FROZEN — is deleted with
        -- the trigger that reached it.
        moved := NEW.frozen;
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
        -- AND THE ARRIVAL THAT MOVED NOTHING IS REFUSED **HERE** — the
        -- fifth door's second half, seated where the third door's lesson
        -- says it has to be. The refusal below (in the BEFORE seats)
        -- covers the UPDATE arm; putting the INSERT arm there too was
        -- MEASURED RED, and the reason is the one this migration has
        -- already written down twice: a BEFORE INSERT fires for a row
        -- that may never arrive, so `set_freeze`'s upsert LIFTING a live
        -- freeze — an INSERT of `false` that the conflict routes to the
        -- UPDATE path — was refused as a "non-act" before postgres ever
        -- looked for the conflict. Only a LANDED row can be judged, and
        -- an AFTER seat is the only one that sees one: `DO NOTHING`
        -- never reaches here, `DO UPDATE` reaches here as an UPDATE, and
        -- what is left is a row that really did arrive. An exception
        -- from an AFTER trigger takes the whole statement with it, so
        -- nothing lands and nothing is recorded.
        IF TG_OP = 'INSERT' AND NOT moved THEN
            RAISE EXCEPTION 'this switch is already where you are putting '
                'it: a freeze that moves nothing is not an act, and this '
                'write would have recorded no episode and discarded the '
                'reason you gave — a store with no row is not a store '
                'with no state, and the fence already reads a missing '
                'campus row as NOT FROZEN, so a first row seated OPEN '
                'moves nothing at all';
        END IF;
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
    -- AND THE SECOND REFUSAL, BOTH STORES: a write that moves nothing is
    -- not an act, so it does not get to happen. The cut before this one
    -- passed such a write over — the episode was skipped and the campus
    -- row held its old `thrown_by` from OLD — which kept the record
    -- honest and threw a NAMED HUMAN'S WORDS AWAY IN SILENCE: they
    -- declared an actor and a reason, the switch did not move, and
    -- nothing anywhere said so. UPDATE only in THIS seat, and since the
    -- fifth door that is a division of labour rather than a gap: the
    -- INSERT arm's non-flip is refused in the AFTER seat above, because
    -- a BEFORE INSERT fires for rows that never arrive and refusing them
    -- here refuses lawful lifts. Here it stays for a reason of its own —
    -- refusing an UPDATE BEFORE it lands is what keeps 0068's version
    -- bump from moving under a write that never happened. The anonymity
    -- refusal above comes first, because a write that names nobody is
    -- refused for that before it is told what its words would have said.
    IF TG_OP = 'UPDATE' AND NOT moved THEN
        RAISE EXCEPTION 'this switch is already where you are putting it: '
            'a freeze that moves nothing is not an act, and this write '
            'would have recorded no episode and discarded the reason you '
            'gave — read the state first and write only what moves it';
    END IF;
    IF TG_TABLE_NAME = 'tenant_send_freeze' THEN
        -- the ruling's named mechanism on the row itself — ASSIGNED, not
        -- coalesced. `coalesce(NEW.thrown_by, actor)` let a writer state
        -- one human on the row while the GUCs named another on the
        -- episode, and two names for one act is the defect this
        -- migration exists to close. The declared human wins; a writer
        -- who disagrees with it is refused a way to say so. Unconditional
        -- now, and it is the refusal above that makes it safe: past that
        -- line every write here MOVED the switch, arrivals included.
        NEW.thrown_by := actor;
        NEW.reason := why;
    END IF;
    RETURN NEW;
END $$;

-- the GLOBAL switch is ONE row of a policy table, so the trigger is
-- scoped to it by a WHEN clause: the cap and the windows are ordinary
-- ratified policy and are not the kill switch. That clause used to carry
-- a second half — `AND NEW.value->'frozen' IS DISTINCT FROM OLD…` — so a
-- write that moved nothing never reached this seat at all. It has to
-- reach it now, because a re-statement is REFUSED rather than skipped
-- (see the second refusal in the function), and the known cost is
-- written down here: on THIS ONE ROW the other columns — `ratified_by`,
-- `ratified_at` — can no longer be rewritten ON THEIR OWN; only in the
-- same statement as a flip of the switch itself. The kill switch's row
-- is the switch and nothing else; anything wanting to re-word its
-- ratification alone is doing something this migration wants to see.
-- AND THE FIFTH DOOR PRICED THAT COST AND LEFT IT STANDING, WITH THE
-- ESCAPE HATCH NAMED: re-wording the ratification of a RATIFIED row is a
-- MIGRATION's job, not a writer's — a numbered file, reviewed, in the
-- record — which is the same discipline 0076/0080/0082 already use to
-- move every other policy row's words. Today's only in-band spelling
-- (flip and flip back) would enter the history as TWO freezes that never
-- happened, so it is not a workaround, it is the reason the hatch is a
-- migration.
CREATE TRIGGER send_policy_freeze_names_its_human BEFORE UPDATE
    ON spine.send_policy FOR EACH ROW
    WHEN (NEW.policy_key = 'global_send_freeze')
    EXECUTE FUNCTION spine.a_freeze_names_its_human();
ALTER TABLE spine.send_policy
    ENABLE ALWAYS TRIGGER send_policy_freeze_names_its_human;
-- **AND THE INSERT ARM IS GONE — THE FIFTH DOOR'S CURE, AND THE PART OF
-- IT THAT IS A DELETION.** It existed because DELETE-then-INSERT threw
-- the same switch and would have signed it with nobody; the third door
-- then stripped it to a refusal (an INSERT ATTEMPT is not a transition —
-- `ON CONFLICT DO NOTHING` fires a BEFORE INSERT for a row that never
-- lands), and the fourth left it there. The fifth door closed the door
-- it was standing at instead: the platform row can no longer be DELETEd,
-- TRUNCATEd or re-keyed away, so it is always there, so no INSERT can
-- ever land on it and the DELETE-then-INSERT throw is refused at the
-- DELETE — by name, before any of this. What is left for that seat to
-- refuse is an INSERT that was going to die on `send_policy_pkey`
-- anyway. A guard nothing can reach is a claim, so it is deleted rather
-- than kept: the refusals that remain are the ones that can fire.
--
-- the platform store's episode half. ONE AFTER seat, its WHEN clause
-- naming only the switch row (a WHEN may not read OLD or TG_OP here, so
-- the transition test lives in the function beside the refusal a
-- reviewer greps it with) — and UPDATE only, for the same reason the
-- INSERT arm above is gone: on this store there is no arrival left to
-- witness, and `AFTER INSERT` here would be an event that cannot happen.
CREATE TRIGGER send_policy_freeze_is_an_episode AFTER UPDATE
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
-- AND THE PLATFORM ROW GETS THE SAME THREE — the FIFTH door's cure. The
-- cut before it left them off and wrote the asymmetry down as the
-- fence's own shape: a missing `global_send_freeze` row reads FROZEN
-- (send.py's `COALESCE(…, true)`) and every epoch read refuses outright
-- ("the send-policy rows (0067) are missing"), so deleting it fails
-- CLOSED and loudly, while deleting the campus row fails OPEN and
-- silently. Every clause of that is TRUE and it was the wrong question.
-- Failing closed is what the deletion does to SENDS; what it does to the
-- RECORD is manufacture an absence — and the write after it, arriving
-- into a store the fence reads as FROZEN, entered the log as a LIFT that
-- no human threw, signed with whatever name the writer declared. So both
-- stores now say the same thing: the switch's row is never dropped,
-- never truncated away under it, and never re-keyed.
-- AND ON THIS TABLE THE RE-KEY GUARD IS TOTAL — every policy row, not
-- only the switch. A key is a policy row's IDENTITY (`policy_key` is the
-- primary key, and every reader in the system — the fence, the cap, the
-- windows, the ceiling — asks for a row BY it), so an UPDATE that moves
-- one is one row vanishing and another appearing in a single statement,
-- which is exactly the fabrication this cure exists to stop. Nothing in
-- 0067–0083, in the harness, or in the tests re-keys a policy row; the
-- migrations that re-word one (0076, 0080, 0082) all write `value` and
-- `ratified_by` under the key they found.
CREATE FUNCTION spine.a_freeze_is_lifted_not_deleted() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'an unfreeze is an UPDATE to false, never a DELETE '
        'and never a re-key: the fence reads a missing campus row as NOT '
        'FROZEN and a missing platform row as FROZEN, so dropping either '
        'switch — or moving it to another campus or another policy key, '
        'which is the same deletion wearing an UPDATE — moves the gravest '
        'switch in the system with no episode, erases the human who threw '
        'it, and leaves an absence the next arriving row is recorded '
        'against';
END $$;
-- and the DELETE wearing an UPDATE's clothes: `SET tenant_id = <other>`
-- moves the row off the campus it governs, which the fence then reads as
-- NOT FROZEN — the deletion this guard exists to stop, spelled another
-- way, plus a freeze appearing on a campus that never threw one. Named
-- `is_never_rekeyed` and not `no_rekey` ON PURPOSE: postgres fires row
-- triggers in NAME order, and this one has to run ahead of
-- `..._names_its_human` so a re-key is refused for BEING a re-key —
-- whatever else the write says, or leaves unsaid.
CREATE TRIGGER tenant_send_freeze_is_never_rekeyed BEFORE UPDATE
    ON spine.tenant_send_freeze FOR EACH ROW
    WHEN (NEW.tenant_id IS DISTINCT FROM OLD.tenant_id)
    EXECUTE FUNCTION spine.a_freeze_is_lifted_not_deleted();
ALTER TABLE spine.tenant_send_freeze
    ENABLE ALWAYS TRIGGER tenant_send_freeze_is_never_rekeyed;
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

-- ── and the same three on the PLATFORM store (the fifth door) ─────────
-- Named `a_key_is_its_identity` for the campus guard's reason, and the
-- name has to sort EARLIER here than it does there: postgres fires row
-- triggers in NAME order, `send_policy_freeze_names_its_human` fires on
-- `NEW.policy_key = 'global_send_freeze'`, and a re-key INTO the switch's
-- key satisfies that clause — so without the `a_` this refusal would be
-- answered by the anonymity one and the re-key would be refused for
-- something it is not.
CREATE TRIGGER send_policy_a_key_is_its_identity BEFORE UPDATE
    ON spine.send_policy FOR EACH ROW
    WHEN (NEW.policy_key IS DISTINCT FROM OLD.policy_key)
    EXECUTE FUNCTION spine.a_freeze_is_lifted_not_deleted();
ALTER TABLE spine.send_policy
    ENABLE ALWAYS TRIGGER send_policy_a_key_is_its_identity;
-- the DELETE guard names the ONE row it protects, because the other
-- policy rows are ordinary ratified policy: `spine.send_policy` is where
-- the cap, the windows, the suppression clock and the spend ceiling live,
-- and a test that seats a world without a ceiling row (test_spend's
-- rolled-back probe) is doing something lawful. Only the kill switch's
-- row may never be absent.
CREATE TRIGGER send_policy_freeze_no_delete BEFORE DELETE
    ON spine.send_policy FOR EACH ROW
    WHEN (OLD.policy_key = 'global_send_freeze')
    EXECUTE FUNCTION spine.a_freeze_is_lifted_not_deleted();
ALTER TABLE spine.send_policy
    ENABLE ALWAYS TRIGGER send_policy_freeze_no_delete;
-- TRUNCATE takes no WHERE and fires no row trigger (0055's lesson, and
-- 0054's before it), so the whole statement is refused: there is no
-- truncation of this table that leaves the switch's row standing.
CREATE TRIGGER send_policy_no_truncate BEFORE TRUNCATE
    ON spine.send_policy FOR EACH STATEMENT
    EXECUTE FUNCTION spine.a_freeze_is_lifted_not_deleted();
ALTER TABLE spine.send_policy
    ENABLE ALWAYS TRIGGER send_policy_no_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0083', '(computed by the apply harness at apply time)');
COMMIT;
