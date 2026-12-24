"""Regression guard adopted from the attack on #1186 (road/suite_weights.tsv weight attribution).
    python3 road/test_attack_1186.py

The deal reads each row as one module's seconds. Previously, `run_group` (road/suite.py) timed a module as "the time
before a line that names a module": a line that named no module added its time to the module named last. The test
helper prints such lines inside a module's class set-up, after the work they report (packages/spine/tests/db_util.py:
"db_util: warm template reuse ..." once the database is cloned; "db_util: bootstrap captured ..." midway through a
cold build; a "rebuilding" line on stderr, which run_group merges into the stream, before a rebuild). So a module's
database set-up was written down as the seconds of the module that ran before it in the measured run, and the module
itself could read near nothing (47 DB modules weighed 0.5 s or less on head 404fb18f, skewing hosted suite jobs to
298-825 s on checks run 46634713187).

Now cured in road/suite.py by timing each module at its real unittest boundary in the worker process. The test holds
its state by construction: an injected wait in a set-up that then prints the helper's line."""
import os, sys, tempfile, textwrap, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import suite  # noqa: E402

SETUP = 1.0  # seconds the second module's class set-up takes before it prints, as the helper does

FIRST = """
import unittest
class A(unittest.TestCase):
    def test_quick(self):
        pass
"""
SECOND = f"""
import time, unittest
class B(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        time.sleep({SETUP})
        print("db_util: warm template reuse 0000; no new cold bridge execution", flush=True)
    def test_quick(self):
        pass
"""


class SetUpSecondsBelongToTheirModule(unittest.TestCase):
    def test_a_set_up_that_prints_a_line_is_timed_to_its_own_module(self):
        """Regression guard: road/suite.py's run_group must time a module's class set-up to that module even when
        the set-up prints a line that names no module."""
        with tempfile.TemporaryDirectory() as tree:
            folder = os.path.join(tree, *suite.TESTS.split("/"))
            os.makedirs(folder)
            for name, text in (("test_first", FIRST), ("test_second", SECOND)):
                with open(os.path.join(folder, name + ".py"), "w", encoding="utf-8") as fh:
                    fh.write(textwrap.dedent(text))
            code, ran, per, _kept = suite.run_group(tree, ["test_first", "test_second"], echo=None)
        self.assertEqual((code, ran), (0, 2))
        self.assertGreaterEqual(per["test_second"][0], SETUP * 0.9,
                                f"test_second's own set-up of {SETUP} s was written down as {per['test_second'][0]:.2f} s "
                                f"and test_first's as {per['test_first'][0]:.2f} s")
        self.assertLess(per["test_first"][0], per["test_second"][0], "test_first was given test_second's set-up")


if __name__ == "__main__":
    unittest.main()
