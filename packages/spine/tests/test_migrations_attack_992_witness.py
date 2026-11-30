"""THE MIGRATION LEDGER'S WITNESSES, ATTACKED (pull request #992, issue 990; the lens: the witnesses).

Every planted migration in `TestMigrationLedgerWitness` is named `NNNN_witness.sql`, and no migration of today's
corpus has "ledger" in its name, so nothing in the change runs the floor over a lawful migration whose slug says
"ledger", a word of this product's own vocabulary (the console's ledger, the spend ledger, the migrations ledger,
`test_ledger_as_recorded`). `_ledgers()` in `test_migrations.py` sends every entry of `db/migrations` whose name
holds "ledger" to the ledger-name check, a `.sql` included, and refuses that migration as "not a ledger name ...
rename it". Every floor test that reads the ledgers then goes red on a migration that the folder law
(`NNNN_slug.sql` in lowercase) and main's floor both admit.

FINDING BLOCKING: the next migration whose slug says "ledger" cannot land, and the floor's sentence tells its maker
to rename the migration as a ledger.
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

from packages.spine.tests import test_migrations as floor  # noqa: E402

_COPIED = ("packages/__init__.py", "packages/spine/__init__.py",
           "packages/spine/tests/__init__.py", "packages/spine/tests/sqltext.py",
           "packages/spine/tests/test_migrations.py", "db/apply_harness.py")


def _floor_over(plant: dict) -> tuple:
    """Copies the floor, its corpus and the harness to a temporary tree, writes `plant` there, and runs the floor's
    TestMigrationCorpus in a child, all but the tuple check, which imports the state model.
    -> (tests ran, the closing line, the whole output)."""
    targets = sorted(t for t in dir(floor.TestMigrationCorpus)
                     if t.startswith("test_") and t != "test_tuple_checks_match_the_model")
    with tempfile.TemporaryDirectory() as tmp:
        tree = pathlib.Path(tmp)
        for rel in _COPIED:
            (tree / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, tree / rel)
        shutil.copytree(ROOT / "db" / "migrations", tree / "db" / "migrations")
        for rel, text in plant.items():
            (tree / rel).write_text(text)
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", *(
                f"packages.spine.tests.test_migrations.TestMigrationCorpus.{t}" for t in targets)],
            cwd=tree, capture_output=True, text=True, timeout=600,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    out = proc.stdout + proc.stderr
    ran = re.search(r"^Ran (\d+) tests? in ", out, re.M)
    end = re.search(r"^(OK|FAILED \([^)]*\))$", out, re.M)
    return int(ran.group(1)) if ran else 0, end.group(1) if end else None, out


def _plain_migration(version: str) -> str:
    """A lawful migration that only records itself: no weakening, no widening, no count to declare."""
    return ("-- a migration planted by an attack on pull request #992, never applied\nBEGIN;\n"
            "INSERT INTO spine.schema_migrations (version, file_sha256)\n"
            f"VALUES ('{version}', 'attack');\nCOMMIT;\n")


class ALawfulMigrationIsReadAsAMigration(unittest.TestCase):

    def test_a_migration_whose_slug_says_ledger_is_admitted_like_any_other(self):
        """FINDING BLOCKING (#992, issue 990). The fault: `_ledgers()` in
        packages/spine/tests/test_migrations.py, at
        `if not (name.lower().endswith(".toml") or "ledger" in name.lower()):`,
        which takes a migration `NNNN_slug.sql` whose slug holds "ledger" for
        a misnamed ledger. The two plants differ in one word of the slug: the
        first is admitted, so the migration is lawful; the second must be
        admitted the same way. The planted version is the corpus's highest
        plus one. What it does to a person: a migration that carries a
        protection and is titled with the product's word cannot land until it
        is renamed, and the floor's sentence sends its maker the wrong cure."""
        version = f"{max(int(p.name.split('_')[0]) for p in floor.MIGRATIONS) + 1:04d}"
        ran, end, out = _floor_over(
            {f"db/migrations/{version}_the_record_shows_its_row.sql": _plain_migration(version)})
        self.assertTrue(ran >= 1 and end == "OK",
                        "precondition: the plain planted migration is not admitted, so "
                        "this test cannot say anything about its name:\n" + out[-3000:])
        name = f"{version}_the_ledger_shows_its_row.sql"
        ran, end, out = _floor_over({f"db/migrations/{name}": _plain_migration(version)})
        self.assertGreaterEqual(ran, 1, out[-3000:])
        refused = f"db/migrations/{name} is not a ledger name"
        self.assertFalse(
            refused in out,
            f"the floor printed {refused!r} and told its maker to rename the "
            "migration NNNN_slug.ledger.toml, in each of its "
            f"{out.count(refused)} tests that read the ledgers; the same migration "
            "named the_record_shows_its_row is admitted. A .sql is a migration "
            "whatever its slug says: the loader must not read it as a ledger "
            "candidate.")
        self.assertEqual("OK", end, out[-3000:])


if __name__ == "__main__":
    unittest.main()
