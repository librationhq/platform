-- 0129_the_shield_officer_and_the_named_backup.sql — AC-16's seat (unit
-- AC-16, leg 4): the shield officer and the NAMED BACKUP, on the fictional
-- campus only.
--
-- WHOSE, AND UNDER WHAT. The founder's ruling 140 of 2026-09-30 (Q19,
-- `exchange/RULINGS_2026-09-30.md`): "On the fictional campus the hand
-- seeds a fictional shield officer and a fictional named backup ... On any
-- real campus both seats are created by you and by no one else; the build
-- refuses to seed them outside the fictional enclosure." The seat's
-- definition is ARCHITECTURE.md §5.0: "visible only to a designated shield
-- officer in the tenant registry — who has a named backup (an elevated
-- report never deadlocks when the officer is out)". Written by maker 5007
-- (Claude Opus 5.5); none of these sentences is the founder's.
--
-- COLLISION CLASS, NAMED: this file takes the number after main's last
-- (0128). Any other unlanded 0129 collides with it by NUMBER only — the
-- gapless law in test_migrations — and the later landing renumbers. It
-- touches `spine.operators` alone (one column, one CHECK, one UNIQUE, one
-- trigger and its function, two seed rows) and adds no table or view, so
-- no surface census moves.
-- WIDENED 2026-10-11 (round 2; doors 5028 A7, 5029 A7 — the paragraph
-- above understated it and stays as written). Other unlanded 0129 files
-- exist; how many is a moving count that depends on the machine, so it is
-- given as its command, never as a number:
--     git log --all --format= --name-only --diff-filter=A \
--         -- 'db/migrations/0129_*' | sort -u
-- The landed number is the hand's to assign at integration; this file's
-- 0129 is provisional until then (round 3; doors 5028 A2, 5029 A2). A
-- landing beside any of them also collides on (a) test_migrations' ALWAYS
-- anchor, which this file moves 106 → 107 and which any other 0129 that
-- carries an `ENABLE ALWAYS TRIGGER` statement moves too — whichever lands
-- second re-measures it; (b) ARCHITECTURE_MAP.md's regenerated totals;
-- and (c) the checker-change register's entry number (this unit's entry
-- 32 is provisional).
--
-- WHY A COLUMN ON THE DIRECTORY AND NOT A TABLE. `spine.operators` is the
-- tenant registry of witnessed seats (0092) and the authority every acting
-- route resolves against; a seat that is a shield seat is one more fact of
-- that row (0099's precedent: "no table, no FK, no trigger" moves no RI
-- census — this file adds one trigger, which is not an RI trigger).
--
-- THE TWO LAWS. (1) One officer and one backup per campus: the UNIQUE over
-- `(tenant_id, shield_seat)`, NULLS DISTINCT, so every ordinary seat stays
-- unconstrained. (2) THE ENCLOSURE: the trigger refuses a shield seat on
-- any tenant that is not `synthetic` — the refusal ruling 140 names. It
-- refuses everyone, the founder included, because his path to a real seat
-- does not exist yet; building it is his act (a later migration).
--
-- THE ENCLOSURE'S CEILINGS, NAMED (door 5029 A7, door 5028 A4). The
-- trigger fires only on a write of `shield_seat` — `BEFORE INSERT OR
-- UPDATE OF shield_seat`. It does not fire when a seated row's
-- `tenant_id` is moved, nor when `spine.tenants.synthetic` is flipped
-- after a seat exists (a synthetic tenant flipped to false keeps its
-- seats), and the app role holds UPDATE on both columns (0116:50). That is
-- the house pattern for the enclosure (0127:455 and :496 read the flag;
-- `ride_back.py::_fictional` reads the same flag at the act); it is named
-- here, not closed.
--
-- WHAT THIS DOES NOT DO. It gives the seat no new read: no surface shows
-- an elevated report's content or reporter to a shield seat yet. It
-- refuses no placement: whether only the seat's holder may place an
-- elevated card (§7.1 "only the tenant's designated shield officer
-- resolves them") against 0038's "the HUMAN override path is untouched BY
-- DESIGN" is a fork for the founder, named in the maker's report.

BEGIN;

ALTER TABLE spine.operators
    ADD COLUMN shield_seat text,
    ADD CONSTRAINT operators_shield_seat_is_officer_or_backup
        CHECK (shield_seat IN ('officer', 'backup')),
    ADD CONSTRAINT operators_one_shield_seat_each_per_tenant
        UNIQUE (tenant_id, shield_seat);

COMMENT ON COLUMN spine.operators.shield_seat IS
    'AC-16 (0129, ruling 140): officer | backup | NULL. The designated '
    'shield officer and the named backup of this campus (ARCHITECTURE '
    '§5.0); one of each per tenant; seated only inside the fictional '
    'enclosure (trigger operators_shield_seat_fictional_only).';

CREATE FUNCTION spine.shield_seat_only_in_the_fictional_enclosure()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.shield_seat IS NOT NULL AND (
            SELECT t.synthetic FROM spine.tenants t
            WHERE t.tenant_id = NEW.tenant_id) IS NOT TRUE THEN
        RAISE EXCEPTION USING
            ERRCODE = 'check_violation',
            MESSAGE = 'a shield seat outside the fictional enclosure is the '
                      'founder''s to create (ruling 140); the build refuses '
                      'to seat one';
    END IF;
    RETURN NEW;
END
$$;

CREATE TRIGGER operators_shield_seat_fictional_only
    BEFORE INSERT OR UPDATE OF shield_seat ON spine.operators
    FOR EACH ROW EXECUTE FUNCTION spine.shield_seat_only_in_the_fictional_enclosure();
ALTER TABLE spine.operators ENABLE ALWAYS TRIGGER operators_shield_seat_fictional_only;

-- ── the two fictional seats (D-019: fictional data only, forever) ──────────
-- Role names, not invented people. The sandbox sign-in password is 0092's,
-- documented there; each row carries its own bcrypt salt.
SET LOCAL app.tenant_id = '00000000-0000-4000-8000-000000000001';
INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash,
                             shield_seat)
VALUES
    ('00000000-0000-4000-8000-000000000001', 'shield-officer',
     'Shield Officer (fictional seat)',
     crypt('meridian-sandbox', gen_salt('bf')), 'officer'),
    ('00000000-0000-4000-8000-000000000001', 'shield-backup',
     'Shield Officer Backup (fictional seat)',
     crypt('meridian-sandbox', gen_salt('bf')), 'backup');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
