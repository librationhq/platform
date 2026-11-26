"""Attack on pull request #992 (issue 990, the migration ledger, slice 1), the floor's lens.

The ledger loader `_ledgers()` in `test_migrations.py` promises: "Refuses, naming the file and the cure, every
ledger it cannot read whole ... A refusal is an AssertionError, so every test that reads the ledgers fails rather
than errors." The change's own witnesses hold the same line: "an ERROR is not a refusal".

Each case here copies the module, its helper and the migration corpus into a temporary tree, plants one migration
numbered after the copied corpus's highest (a plain one, with no weakening) and its ledger, and calls `_ledgers()` in
a child process run in that tree. The child reports only the type of what was raised and whether its message names
the ledger's path; nothing of the tree is printed. Fictional data only; no database.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
_COPIED = ("packages/__init__.py", "packages/spine/__init__.py", "packages/spine/tests/__init__.py",
           "packages/spine/tests/sqltext.py", "packages/spine/tests/test_migrations.py")
_CHILD = """
import json, sys
sys.path.insert(0, ".")
from packages.spine.tests import test_migrations as floor
path = sys.argv[1]
try:
    floor._ledgers()
except Exception as exc:
    print(json.dumps({"raised": type(exc).__name__, "names_the_file": path in str(exc)}))
else:
    print(json.dumps({"raised": None, "names_the_file": False}))
"""


def _plant_and_load(ledger_text: str) -> dict:
    """-> what `_ledgers()` raised over a copy of the corpus holding one planted ledger."""
    with tempfile.TemporaryDirectory() as tmp:
        tree = pathlib.Path(tmp) / "tree"
        for rel in _COPIED:
            (tree / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, tree / rel)
        shutil.copytree(ROOT / "db/migrations", tree / "db/migrations", symlinks=True)
        n = f"{max(int(p.name.split('_')[0]) for p in (tree / 'db/migrations').glob('*.sql')) + 1:04d}"
        stem = f"{n}_attack"
        (tree / f"db/migrations/{stem}.sql").write_text(
            "-- an attack migration, never applied\nBEGIN;\n"
            "INSERT INTO spine.schema_migrations (version, file_sha256)\n"
            f"VALUES ('{n}', 'attack');\nCOMMIT;\n")
        (tree / f"db/migrations/{stem}.ledger.toml").write_text(ledger_text)
        path = f"db/migrations/{stem}.ledger.toml"
        proc = subprocess.run([sys.executable, "-c", _CHILD, path], cwd=tree, capture_output=True, text=True,
                              timeout=300, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    lines = proc.stdout.strip().splitlines()
    if proc.returncode != 0 or not lines:
        raise AssertionError(f"the child did not report (exit {proc.returncode}): {proc.stderr[-1500:]}")
    return {**json.loads(lines[-1]), "path": path}


class TheLedgerLoaderRefusesByName(unittest.TestCase):
    def test_control_a_ledger_that_does_not_parse_is_refused_by_name(self):
        """The probe's own control: the case the change witnesses (L1) reaches the refusal through this probe,
        so the open case below is not failing for a reason of the probe's own."""
        got = _plant_and_load("weakenings = [\n")
        self.assertEqual(("AssertionError", True), (got["raised"], got["names_the_file"]), got)

    @unittest.expectedFailure
    def test_OPEN_a_ledger_tomllib_cannot_finish_is_refused_by_name_not_raised(self):
        """OPEN. A ledger whose integer has more digits than Python converts (the 4300-digit limit), or whose
        arrays nest past the recursion limit, is not refused as the loader promises: `tomllib.loads` raises
        ValueError or RecursionError, and `_ledgers()` catches only TOMLDecodeError
        (packages/spine/tests/test_migrations.py, `_ledgers`, the `try: data = tomllib.loads(text)` block). Every
        test that reads the ledgers then ERRORS with a traceback that names no file, which the change's own
        witnesses call "not a refusal". OPEN, not blocking: the floor stays red and admits nothing, so nobody is
        worse off than on main; the condition (a ledger written to defeat the parser) is one nobody supports.
        EXPECTED_FAILURE: issue 990, `_ledgers()` turns every exception that parsing a ledger raises into its named refusal (an AssertionError whose message names the ledger's path and its cure)
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_migrations.py
        """
        cases = {
            "an integer of 5001 digits": "always_triggers = 1" + "0" * 5000 + "\n",
            "arrays nested 3000 deep": "weakenings = " + "[" * 3000 + "]" * 3000 + "\n",
        }
        got = {label: _plant_and_load(text) for label, text in cases.items()}
        self.assertEqual(
            {label: ("AssertionError", True) for label in cases},
            {label: (g["raised"], g["names_the_file"]) for label, g in got.items()},
            "a ledger the parser cannot finish raised something other than the loader's named refusal: "
            f"{ {label: g['raised'] for label, g in got.items()} }")


if __name__ == "__main__":
    unittest.main()
