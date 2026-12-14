"""The scheduler must preserve a module's ordinary imported load_tests hook."""
import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import patch

ROOT = str(Path(__file__).resolve().parents[1])
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from road import suite  # noqa: E402


HANDOFF = "test_governed_handoff"
LADDER_CLASS = "GovernedHandoffCutCDiscoveryAndLadder"
LADDER_METHOD = "test_C_W2_two_contact_ladder_advances_from_entry_then_exhausts"


class SharedDiscovery(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.folder = self.root / suite.TESTS
        self.folder.mkdir(parents=True)
        for package in (self.folder, self.folder.parent, self.folder.parent.parent):
            (package / "__init__.py").touch()
        for name in ("test_journal", "test_clock", "test_routes"):
            (self.folder / (name + ".py")).write_text(
                "import unittest\nclass Ordinary(unittest.TestCase):\n"
                "    def test_ready(self): self.assertTrue(True)\n")
        weights = self.root / "weights.tsv"
        weights.write_text(f"{HANDOFF}\t360.0\ntest_journal\t250.0\n"
                           "test_clock\t210.0\ntest_routes\t200.0\n")
        self.enterContext(patch.object(suite, "WEIGHTS", str(weights)))

    def ordinary_module(self, count):
        run = subprocess.run([sys.executable, "-m", "unittest", "-v",
                              f"{suite.PKG}.{HANDOFF}"],
                             cwd=self.root, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(f"Ran {count} test", run.stderr)

    def matrix(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            statuses = [suite.cmd_run(self.root, f"{k}/2", workers=2) for k in (1, 2)]
        self.assertEqual(statuses, [0, 0], out.getvalue())
        self.assertEqual(out.getvalue().count(LADDER_METHOD + " ("), 1)
        return out.getvalue()

    def test_shared_module_suite_runs_its_discovered_cases(self):
        # A module may import the standard load_tests protocol from a common fixture.
        # The suite records its lifetime, without changing the IDs or selection.
        (self.folder / "group_fixture.py").write_text(textwrap.dedent("""
            import unittest
            from pathlib import Path

            class GroupFixture(unittest.TestSuite):
                def run(self, result, debug=False):
                    with Path("group-lifetime.txt").open("a") as log:
                        log.write("open\\n")
                        try:
                            return super().run(result, debug)
                        finally:
                            log.write("close\\n")

            def load_tests(loader, standard_tests, pattern):
                return GroupFixture(standard_tests)
        """))
        (self.folder / (HANDOFF + ".py")).write_text(textwrap.dedent(f"""
            import unittest
            from .group_fixture import load_tests

            active = False

            def setUpModule():
                global active
                active = True

            def tearDownModule():
                global active
                active = False

            class {LADDER_CLASS}(unittest.TestCase):
                @classmethod
                def setUpClass(cls):
                    cls.ready = active

                @classmethod
                def tearDownClass(cls):
                    cls.ready = False

                def {LADDER_METHOD}(self):
                    self.assertTrue(self.ready and active)

                def test_the_other_handoff(self):
                    self.assertTrue(self.ready and active)
        """))
        self.ordinary_module(2)
        lifetime = self.root / "group-lifetime.txt"
        self.assertEqual(lifetime.read_text().splitlines(), ["open", "close"])
        lifetime.write_text("")
        self.assertEqual(self.matrix().count("test_the_other_handoff ("), 1)
        self.assertEqual(lifetime.read_text().splitlines(), ["open", "close"])

    def test_a_module_with_only_the_ladder_keeps_a_whole_module_job(self):
        (self.folder / (HANDOFF + ".py")).write_text(textwrap.dedent(f"""
            import unittest
            class {LADDER_CLASS}(unittest.TestCase):
                def {LADDER_METHOD}(self):
                    self.assertEqual(2 + 2, 4)
        """))
        self.ordinary_module(1)
        self.matrix()
