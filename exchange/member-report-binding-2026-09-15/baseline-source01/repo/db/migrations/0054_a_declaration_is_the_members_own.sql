-- 0054_a_declaration_is_the_members_own.sql — G-19 step 4's precondition.
--
-- **THE DECISION DOCKETED SINCE PIECE 1, MADE.** A door found that
-- `spine.declared_dependencies` (`0006`) carries **the same person↔place
-- pair as the memberships mirror** — `member_ref` + `target_ref` — with
-- **no guard at all**, while `0051` forbids any relation anywhere from
-- depending on the mirror. Measured before deciding: the table has no
-- reader, no writer, no view, no grant, and **not one CHECK** — only its
-- RLS policy.
--
-- **THE SAME LAW APPLIES, AND FOR A GRAVER REASON.** `0006`'s own
-- comment states D-047: *"the dependency, NEVER the diagnosis — no
-- reason/condition/diagnosis column exists by design"*. That restraint
-- is real, and it is exactly why the PAIR matters more here than in the
-- mirror: a declaration that a person depends on a particular elevator
-- is a disability signal by implication, held minimally on purpose. A
-- pair the system refuses to explain is not a pair it may leave lying
-- around. The relation-dependency and no-role laws are witnessed in
-- `test_criteria_declared.py`, exactly as `0051`'s are.
--
-- **AND THE PROMISE `0006` MADE WITH NOTHING ENFORCING IT.** Its comment
-- says *"member-visible and revocable (E10.6) via `revoked_at`"* — and
-- nothing stopped a revocation being silently undone, or the
-- declaration itself being rewritten under the member. E10.6 makes this
-- the MEMBER'S OWN; a promise that only a comment keeps is the defect
-- class this campaign has paid for more than any other.
--
-- **`relation` GETS NO SHAPE LAW AT ALL, AND THE FIRST DRAFT OF THIS
-- MIGRATION PROVED WHY.** I gave it the identifier alphabet
-- `[!-~]{1,64}` — and it immediately REFUSED D-047's own example,
-- *"I depend on this elevator"*, because that sentence contains SPACES.
-- **A member's declaration is their own words, not an identifier.**
-- `0050`'s header already draws this line: *"Labels, notes and content
-- are not affected — they are text meant for people and carry no shape
-- law."* I drew it on the wrong side of the field, and the fixture that
-- caught it was a phrase the architecture itself supplies.
--
-- Nor is the set CLOSED: **no ratified relation vocabulary for
-- declarations exists anywhere in this repo** (measured). Closing it
-- would invent a vocabulary the founder never ratified and would
-- silently refuse a member's true declaration — a guard that indicts a
-- lawful design is a guard that gets loosened, and this one would have
-- indicted the person it exists to protect.

BEGIN;

ALTER TABLE spine.declared_dependencies
    ADD CONSTRAINT declared_member_ref_is_a_name
        CHECK (member_ref ~ '^[!-~]{1,64}$'),
    ADD CONSTRAINT declared_target_ref_is_a_name
        CHECK (target_ref ~ '^[!-~]{1,64}$'),
    ADD CONSTRAINT declared_placed_at_is_a_real_world_clock
        CHECK (placed_at >= '2000-01-01Z' AND placed_at < '2100-01-01Z'),
    ADD CONSTRAINT declared_revoked_at_is_a_real_world_clock
        CHECK (revoked_at IS NULL
               OR (revoked_at >= '2000-01-01Z'
                   AND revoked_at < '2100-01-01Z')),
    ADD CONSTRAINT declared_revocation_follows_the_placing
        CHECK (revoked_at IS NULL OR revoked_at >= placed_at);

CREATE FUNCTION spine.a_declaration_is_the_members_own()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'a declared dependency is a MEMBER''S OWN '
            'statement and is revoked, never deleted: deleting it '
            'destroys the record that they ever told us, which is the '
            'half an audit needs when someone was not warned';
    END IF;
    IF OLD.revoked_at IS NOT NULL AND NEW.revoked_at IS NULL THEN
        RAISE EXCEPTION 'a revocation is the member''s own act (E10.6) '
            'and cannot be undone by the system: un-revoking would put '
            'a person back into an audience they removed themselves '
            'from';
    END IF;
    IF (NEW.dep_id, NEW.tenant_id, NEW.member_ref, NEW.target_ref,
        NEW.relation, NEW.placed_at)
       IS DISTINCT FROM
       (OLD.dep_id, OLD.tenant_id, OLD.member_ref, OLD.target_ref,
        OLD.relation, OLD.placed_at) THEN
        RAISE EXCEPTION 'what a member DECLARED is not rewritable — only '
            'their own revocation may change. Rewriting it leaves a row '
            'saying they asked for something they never asked for';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER declared_dependencies_are_the_members_own
    BEFORE UPDATE OR DELETE ON spine.declared_dependencies
    FOR EACH ROW EXECUTE FUNCTION spine.a_declaration_is_the_members_own();
ALTER TABLE spine.declared_dependencies
    ENABLE ALWAYS TRIGGER declared_dependencies_are_the_members_own;

COMMENT ON TABLE spine.declared_dependencies IS
    'D-047 / Goal §4.6: a member''s OWN standing declaration that they '
    'depend on something — held minimally, THE DEPENDENCY AND NEVER THE '
    'DIAGNOSIS, no reason column by design. **It carries the same '
    'person↔place pair as the memberships mirror and is governed the '
    'same way**: no relation anywhere may depend on it, and no '
    'deployment role holds its person columns (witnessed in '
    'test_criteria_declared.py). Revoked, never deleted; a revocation '
    'is the member''s act and the system cannot undo it (E10.6).';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0054', '(computed by the apply harness at apply time)');

COMMIT;
