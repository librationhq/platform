"""The attack on #1186 (road/suite_weights.tsv regenerated from the ROAD-SECONDS lines of one hosted run).
    python3 road/test_attack_1186.py

The deal reads each row as one module's seconds. `run_group` (road/suite.py) times a module as "the time before a
line that names a module": a line that names no module adds its time to the module named last. The test helper
prints such lines inside a module's class set-up, after the work they report (packages/spine/tests/db_util.py:
"db_util: warm template reuse ..." once the database is cloned; "db_util: bootstrap captured ..." midway through a
cold build; a "rebuilding" line on stderr, which run_group merges into the stream, before a rebuild). So a module's
database set-up is written down as the seconds of the module that ran before it in the measured run, and the
module itself can read near nothing: the change's file weighs `test_page_ack_seat_attack_1087r2_f6`, whose class
set-up calls start_db(), at 0.0 s, and 47 modules that call start_db() themselves at 0.5 s or less (counted on head
404fb18f, 1 December 2026). A deal by those rows balances the misattributed seconds, not the modules: on the head's
own hosted checks run (46634713187, 1 December 2026) the eight suite jobs it deals at 419-421 s each took 298-825 s.

OPEN, not blocking: the fault is road/suite.py's, which was there before #1186 and which #1186 does not touch;
main's own weights were measured the same way. The test holds its state by construction: an injected wait in a
set-up that then prints the helper's line."""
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
    @unittest.expectedFailure
    def test_a_set_up_that_prints_a_line_is_timed_to_its_own_module(self):
        """EXPECTED_FAILURE: road/suite.py's run_group times a module's class set-up to that module even when the
        set-up prints a line that names no module (or the test helper's set-up lines are made to name it).
        EXPECTED_FAILURE_PATH: road/suite.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/db_util.py
        """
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
