"""M-3 — the architecture map's drift guard, and the teeth behind it.

`ARCHITECTURE_MAP.md` is GENERATED from the tree by `tools/archmap.py` (THE
MEASURING SYSTEM §2.5). The ways it fails, written before the code, each with
its witness:

  F1 THE MAP GOES STALE — the tree moves and the committed file does not.
     -> `test_the_committed_map_is_the_tree`: regenerate in memory, demand
        byte equality, name the first differing line.
  F2 NONDETERMINISM — dict/set/filesystem order, a clock, the locale, Mac vs
     Linux line endings or separators. The generator sorts, writes `\\n` and
     `as_posix()`, and stamps nothing; F1's test is the cross-machine witness
     (CI regenerates on Linux / 3.12 against bytes committed elsewhere).
  F3 THE GENERATOR READS A WALLED PATH.
     -> `test_the_generator_reads_only_its_walk`.
  F4 A PRIVATE SYMBOL, A PERSON-SHAPED VALUE, AN ABSOLUTE PATH OR A STAMP
     LEAKS INTO THE MAP.
     -> `test_the_map_leaks_no_private_symbol_person_shape_path_or_stamp`.
  F5 IMPORT SIDE EFFECTS — importing `api/app.py` pulls in psycopg and
     FastAPI and depends on a console build on disk; the map reads by `ast`.
     -> `test_only_the_explorer_is_imported`.
  F6 THE EXPLORER'S COST — measured at under a second at its defaults; not
     a test.

No database, no network. A failure message names a line NUMBER and a shape's
CLASS, never the matched text: a person-data leak is not repeated into a log.
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import unittest
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
TOOL = REPO / "tools" / "archmap.py"
MAP = REPO / "ARCHITECTURE_MAP.md"
REGEN = "regenerate: python3 tools/archmap.py > ARCHITECTURE_MAP.md"


def _archmap():
    spec = importlib.util.spec_from_file_location("_archmap_under_test", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ArchitectureMapTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.am = _archmap()
        cls.text = cls.am.generate()

    def test_the_committed_map_is_the_tree(self):
        """F1: the committed bytes ARE a fresh regeneration, or RED."""
        self.assertTrue(MAP.is_file(), f"{MAP.name} is missing. {REGEN}")
        committed = MAP.read_bytes().decode("utf-8")
        if committed == self.text:
            return
        a, b = committed.splitlines(), self.text.splitlines()
        i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y),
                 min(len(a), len(b)))
        self.fail(f"{MAP.name} differs from the tree at line {i + 1}:\n"
                  f"  committed: {a[i] if i < len(a) else '<end of file>'}\n"
                  f"  generated: {b[i] if i < len(b) else '<end of file>'}\n"
                  f"{REGEN}")

    def test_the_generator_reads_only_its_walk(self):
        """F3: every file read during a generation is inside the walk, and
        `_read` refuses a walled path even inside it."""
        self.assertEqual(self.am.WALK, ("packages/spine", "db/migrations"))
        real = pathlib.Path.read_text
        with mock.patch.object(pathlib.Path, "read_text", autospec=True,
                               side_effect=real) as spy:
            self.am.generate()
        read = [pathlib.Path(c.args[0]).resolve().relative_to(REPO).as_posix()
                for c in spy.call_args_list]
        self.assertTrue(read, "the spy saw no read at all — it is blind")
        outside = [p for p in read
                   if not p.startswith(tuple(w + "/" for w in self.am.WALK))]
        self.assertEqual(outside, [], "the generator read outside its walk")
        for walled in ("sheets/x.md", "exchange/founder-lane/x.md",
                       "exchange/sealed-lane/x.md", "crucible/ANSWERS.md",
                       ".env", "evidence/x.md", "packages/spine/.env",
                       "packages/spine/X_DOSSIER.md", "START_HERE.md"):
            with self.assertRaises(PermissionError, msg=walled):
                self.am._read(walled)

    def test_the_map_leaks_no_private_symbol_person_shape_path_or_stamp(self):
        """F4, by the map's own bytes."""
        lines = self.text.splitlines()
        shapes = {
            "an email address": re.compile(r"[\w.%+-]+@[\w-]+\.[\w.-]*[A-Za-z]"),
            "a phone number": re.compile(
                r"555-01\d\d|\+\d{7,15}\b|\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"),
            "an absolute path": re.compile(
                r"(?<![\w.])/(?:Users|home|private|tmp|var|opt|root|etc)/"
                r"|\b[A-Za-z]:\\"),
        }
        here = (str(REPO), str(pathlib.Path.home()))
        for n, line in enumerate(lines, 1):
            for cls, rx in shapes.items():
                self.assertFalse(bool(rx.search(line)), f"map line {n} carries {cls}")
            self.assertFalse(any(h in line for h in here),
                             f"map line {n} carries this machine's path")
            sym = re.match(r"- `(?:class|def|async def) (\w+)`", line)
            self.assertFalse(sym and sym.group(1).startswith("_"),
                             f"map line {n} lists a private symbol")
        head = self.text.split("\n## ", 1)[0]
        self.assertFalse(bool(re.search(r"\d{4}-\d{2}-\d{2}|\b[0-9a-f]{7,40}\b", head)),
                          "the header carries a date or a sha — the map must "
                          "record neither, or it fights its own drift test")

    def test_only_the_explorer_is_imported(self):
        """F5: a generation in a fresh interpreter imports no project module
        but the state-model explorer, and no database or web framework."""
        probe = (
            "import importlib.util, json, sys\n"
            f"spec = importlib.util.spec_from_file_location('a', {str(TOOL)!r})\n"
            "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
            "m.generate()\n"
            "print(json.dumps(sorted(k for k in sys.modules if k.split('.')[0] "
            "in ('packages', 'psycopg', 'fastapi', 'starlette', 'pydantic'))))\n")
        out = subprocess.run([sys.executable, "-c", probe], cwd=REPO,
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr[-2000:])
        self.assertEqual(json.loads(out.stdout), [
            "packages", "packages.spine", "packages.spine.statespec",
            "packages.spine.statespec.explore", "packages.spine.statespec.model"])


if __name__ == "__main__":
    unittest.main()
