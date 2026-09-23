-- 0055_a_revocation_can_be_made_but_not_moved.sql
--
-- A door refused `0054` on two counts, and both are about a member's
-- own record.
--
-- ── ① `target_kind` WAS NOT IN THE IMMUTABILITY TUPLE ───────────────
--
-- `0054`'s trigger lists `(dep_id, tenant_id, member_ref, target_ref,
-- relation, placed_at)` and **omits `target_kind`** — which `0006` calls
-- *"D-047's descended type domain"*, i.e. HALF of the member's target.
-- Measured: `UPDATE … SET target_kind = 'space'` landed.
--
-- **AND THE COMMIT THAT SHIPPED IT CONFESSED THE EXACT LESSON IT WAS
-- BREAKING**: *"I MISSED AN INCUMBENT AGAIN — an ALTER in the same
-- migration. GREP FOR THE INCUMBENT MEANS THE ALTERs TOO."* I found the
-- column for the column-list witness and did not carry it four lines
-- into the trigger. The trigger's own message — *"rewriting it leaves a
-- row saying they asked for something they never asked for"* — is
-- precisely what that UPDATE produces.
--
-- ── ② A REVOCATION COULD NOT BE UNDONE, BUT IT COULD BE MOVED ───────
--
-- `0054` refused only `NOT NULL → NULL`. Measured: a revocation moved
-- BACKWARD in time; moved to 2099; stamped 2099 at INSERT; and
-- re-stamped freely on an already-revoked row. `0051` closes a
-- superseded belief outright; `0054` copied the constraint idiom and
-- not that cure.
--
-- **BOTH DIRECTIONS ARE HARMS, AND THE BACKWARD ONE IS THE GRAVER.**
-- `0054`'s DELETE branch exists because the record is *"the half an
-- audit needs when someone was not warned"* — and moving a revocation
-- BACKWARD manufactures exactly the alibi it was protecting against:
-- the row now says the member had already withdrawn before the incident
-- where nobody warned them. Forward is the mirror harm: the reader
-- filters `revoked_at IS NULL`, so **a revocation dated 2099 removes a
-- person from TODAY's audience** — a narrowing with nobody deciding to,
-- which §5.5 forbids in every form.
--
-- So: a revocation may be MADE and never MOVED, it may not be dated in
-- the future, and once made the declaration is CLOSED.
--
-- ── ③ AND TRUNCATE ERASED EVERY DECLARATION WITHOUT A WORD ──────────
--
-- `0054`'s trigger is `FOR EACH ROW`, which TRUNCATE does not fire.
-- `0006` already guards its immutable class with a STATEMENT-level
-- `OR TRUNCATE` companion; `0054` claimed "revoked, never deleted" with
-- that half missing. Measured: 6 rows → 0.

BEGIN;

CREATE OR REPLACE FUNCTION spine.a_declaration_is_the_members_own()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'a declared dependency is a MEMBER''S OWN '
            'statement and is revoked, never deleted: deleting it '
            'destroys the record that they ever told us, which is the '
            'half an audit needs when someone was not warned';
    END IF;
    IF OLD.revoked_at IS NOT NULL THEN
        RAISE EXCEPTION 'this declaration was already revoked and is '
            'CLOSED. A revocation may be MADE and never MOVED: moving '
            'it backward manufactures the alibi that the member had '
            'already withdrawn before an incident they were not warned '
            'about, and moving it forward removes them from today''s '
            'audience with nobody deciding to';
    END IF;
    IF NEW.revoked_at IS NOT NULL AND NEW.revoked_at > now() THEN
        RAISE EXCEPTION 'a revocation is an act, not a schedule: a '
            'future-dated one (%) would drop this member from TODAY''s '
            'audience, which is a narrowing §5.5 forbids in every form',
            NEW.revoked_at;
    END IF;
    -- `target_kind` IS in the tuple now: it is half of D-047's target.
    IF (NEW.dep_id, NEW.tenant_id, NEW.member_ref, NEW.target_ref,
        NEW.target_kind, NEW.relation, NEW.placed_at)
       IS DISTINCT FROM
       (OLD.dep_id, OLD.tenant_id, OLD.member_ref, OLD.target_ref,
        OLD.target_kind, OLD.relation, OLD.placed_at) THEN
        RAISE EXCEPTION 'what a member DECLARED is not rewritable — only '
            'their own revocation may change. Rewriting it leaves a row '
            'saying they asked for something they never asked for';
    END IF;
    RETURN NEW;
END $$;

-- ③ the statement-level half `0006` already knew to write.
CREATE FUNCTION spine.declarations_are_not_truncated()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'declared dependencies are revoked, never erased: '
        'TRUNCATE would remove every member''s standing request with no '
        'record that they ever made one';
END $$;

CREATE TRIGGER declared_dependencies_are_never_truncated
    BEFORE TRUNCATE ON spine.declared_dependencies
    FOR EACH STATEMENT
    EXECUTE FUNCTION spine.declarations_are_not_truncated();
ALTER TABLE spine.declared_dependencies
    ENABLE ALWAYS TRIGGER declared_dependencies_are_never_truncated;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0055', '(computed by the apply harness at apply time)');

COMMIT;
