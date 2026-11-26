"""The attack on pull request #992 (issue 990, the migration ledger, slice 1), composition lens.

A ledger file lives in db/migrations, beside its migration, and every other reader of that folder meets it
there. Each test here builds a fictional migration-carrying change in a temporary copy of the corpus, shows
that the floor (test_migrations.py) admits it, and drives another reader of the folder over the same copy.
No migration of today is named: the planted version is the copied corpus's highest plus one.
"""
from __future__ import annotations

import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

_COPIED = ("packages/__init__.py", "packages/spine/__init__.py", "packages/spine/tests/__init__.py",
           "packages/spine/tests/sqltext.py", "packages/spine/tests/test_migrations.py",
           "db/apply_harness.py")


def _corpus(dest: pathlib.Path) -> str:
    """Copy the floor, its helpers and the corpus to `dest`; return the next free version."""
    for rel in _COPIED:
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, dest / rel)
    shutil.copytree(ROOT / "db" / "migrations", dest / "db" / "migrations", symlinks=True)
    versions = [int(p.name[:4]) for p in (dest / "db" / "migrations").glob("*.sql")]
    return f"{max(versions) + 1:04d}"


def _actor_kind_widening(n: str) -> tuple[str, str, str]:
    """A fictional migration N and its ledger: its own tenant table, RLS forced, one ENABLE ALWAYS guard,
    and an actor-kind vocabulary stated as ('system_job') and restated with 'human' added (a DROP CONSTRAINT
    and a widening). -> (stem, the migration's text, the ledger's text)."""
    stem = f"{n}_zz_attack_actor_kind"
    table = f"spine.zz_attack_actor_kind_{n}"
    sql = f"""-- {stem}.sql: fictional, the attack on issue 990. Never applied outside a test.
BEGIN;
CREATE TABLE {table} (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    item_id   uuid NOT NULL,
    actor     text NOT NULL,
    PRIMARY KEY (tenant_id, item_id),
    CONSTRAINT zz_attack_actor CHECK (actor IN ('system_job'))
);
ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON {table}
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());
ALTER TABLE {table} DROP CONSTRAINT zz_attack_actor;
ALTER TABLE {table} ADD CONSTRAINT zz_attack_actor CHECK (actor IN ('system_job', 'human'));
CREATE FUNCTION spine.zz_attack_guard_{n}() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RETURN NEW;
END $$;
CREATE TRIGGER zz_attack_guard BEFORE INSERT OR UPDATE ON {table}
    FOR EACH ROW EXECUTE FUNCTION spine.zz_attack_guard_{n}();
ALTER TABLE {table} ENABLE ALWAYS TRIGGER zz_attack_guard;
INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('{n}', '(computed by the apply harness at apply time)');
COMMIT;
"""
    ledger = f"""# {n} (fictional): zz_attack_actor is dropped and re-added with one actor kind
# appended, human; re-witnessed by named="pages_subject_kind_check".
weakenings = ["DROP CONSTRAINT"]
always_triggers = 1
enable_rls = 1

[[widening]]
vocabulary = "{table}.actor"
stated_at = "{n}"
added = ["human"]
"""
    return stem, sql, ledger


def _floor(tree: pathlib.Path) -> tuple[int, str | None, str]:
    """Run the floor's corpus tests (all but the tuple check, which needs the state model) over `tree` in a
    child process. -> (tests ran, the closing line, the whole output)."""
    from packages.spine.tests.test_migrations import TestMigrationCorpus
    names = [t for t in unittest.TestLoader().getTestCaseNames(TestMigrationCorpus)
             if t != "test_tuple_checks_match_the_model"]
    proc = subprocess.run(
        [sys.executable, "-m", "unittest",
         *(f"packages.spine.tests.test_migrations.TestMigrationCorpus.{t}" for t in names)],
        cwd=tree, capture_output=True, text=True, timeout=600,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    out = proc.stdout + proc.stderr
    ran = re.search(r"^Ran (\d+) tests? in ", out, re.M)
    end = re.search(r"^(OK|FAILED \([^)]*\))$", out, re.M)
    return int(ran.group(1)) if ran else 0, end.group(1) if end else None, out


class ALedgerIsNotReadAsAMigration(unittest.TestCase):
    """FINDING BLOCKING (#992, composition, another reader of db/migrations).

    The fault: packages/spine/tests/test_ledger_withholds_member_contact.py, `_sql_sites` (lines 884-892 at
    #992's head), reads EVERY regular file in db/migrations and counts `'human'`, `"human"` and the staging
    INSERTs in it. #992 puts ledger files in that folder. A ledger the floor admits, whose widening adds the
    word human (the format requires `added = ["human"]`) or whose `#` lines quote 'human' or an INSERT INTO
    spine.events, is then counted by E4 as "a migration [that] names the human actor type", and E4 is red
    until the LEDGER is pinned in SQL_HUMAN_ACTOR_SITES, a promise test's registry every such change shares.

    What it does to a person: none directly; a maker who follows the ledger is told to record a ledger file
    as a migration that seals with a human actor, in the census that keeps the member-contact ledger honest,
    and two such changes collide in that shared registry: the collision #992 exists to remove comes back.
    Cure: `_sql_sites` reads `*.sql` only (one line, its own small change, landed before or with #992)."""

    def test_E4_reads_only_migrations_not_a_ledger_the_floor_admits(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = pathlib.Path(tmp)
            n = _corpus(tree)
            stem, sql, ledger = _actor_kind_widening(n)
            folder = tree / "db" / "migrations"
            (folder / f"{stem}.sql").write_text(sql)
            (folder / f"{stem}.ledger.toml").write_text(ledger)

            ran, end, out = _floor(tree)
            self.assertGreaterEqual(ran, 1, out[-3000:])
            self.assertEqual("OK", end, "the floor must admit the planted ledger, or this test shows "
                                        "nothing: " + out[-3000:])

            from packages.spine.tests.test_ledger_withholds_member_contact import (
                SQL_HUMAN_ACTOR_SITES, _sql_sites)
            found = _sql_sites(folder)
            self.assertIn(f"{stem}.sql", found,
                          "the planted migration names 'human', so E4's reader must find it: the plant is wrong")
            # The maker pins the migration itself, as E4 asks of any migration that names the actor type.
            unpinned = sorted(set(found) - set(SQL_HUMAN_ACTOR_SITES) - {f"{stem}.sql"})
            self.assertEqual(
                [], unpinned,
                f"E4 reads {unpinned} as a migration that names the human actor type or stages an event, "
                "and is red until it is pinned in SQL_HUMAN_ACTOR_SITES: a ledger file is not a migration. "
                "Narrow _sql_sites in test_ledger_withholds_member_contact.py to *.sql.")


if __name__ == "__main__":
    unittest.main()
