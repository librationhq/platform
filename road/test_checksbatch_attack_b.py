#!/usr/bin/env python3
"""road/test_checksbatch_attack_b.py: the checks batch without pull request 883 (head 77e14091), line B ("the party that
wants to land what it should not").

ONE FINDING (OPEN), marked an expected failure below: the 'weights' line of road/check-fast lets the FIRST measured
weights file be measured on any earlier main commit, including one before the timer its seconds need. While main's file
names no measured commit (today), rule (d) holds for every C; rule (c) then keeps the file to C's own modules, so the
tree under check can be far less covered than the line's 'under 5%' reads, and the seconds can be the old timer's, whose
misattribution (issue 1186) the batch exists to end.

TWO WITNESSES (not findings; green on the head): a worker that exits 0 inside a test, having printed no summary, fails
its suite job and check-fast's `tests` line. Each is red under the break that drops the `ran nothing` half of the pass
rule (road/suite.py `cmd_run`, road/check-fast `tests`), which every test of the batch survives (issue 1247).

Fictional data only (example.edu, `the-maker`); no network, no database, no wall clock.
    python3 road/test_checksbatch_attack_b.py"""
import contextlib, io, os, sys, tempfile, textwrap, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness: git, commit, put, the generator's header, check-fast as `fast`)

suite, fast = T.suite, T.fast
WEIGHTS = "road/suite_weights.tsv"


def rows(modules, seconds):
    return "".join(f"{m}\t{seconds}\n" for m in modules)


class TheFirstMeasuredFile(T.Tmp):
    """Main: `old` (twenty test modules, the old timer as road/suite.py, main's weights naming no measured commit, as
    main's own file does today) -> `timer` (road/suite.py replaced: the timer whose seconds the deal now needs) -> `tip`
    (ten more test modules). The change starts at `tip` and writes the weights file."""

    def main_with_a_new_timer(self):
        twenty = [f"test_m{i:02}" for i in range(20)]
        files = {f"{suite.TESTS}/{m}.py": "" for m in twenty}
        files["road/suite.py"] = "# the old timer: a module's seconds scraped from the lines it prints\n"
        files[WEIGHTS] = T.GENERATED_HEADER + rows(twenty, "1.0")
        T.git(self.dir, "init", "-q", "-b", "main")
        old = T.commit(self.dir, "main before the timer", **files)
        timer = T.commit(self.dir, "the timer: each module at its own unittest boundary",
                         **{"road/suite.py": "# the new timer: each module at its own boundary\n"})
        tip = T.commit(self.dir, "main grows", **{f"{suite.TESTS}/test_n{i}.py": "" for i in range(10)})
        T.git(self.dir, "update-ref", "refs/remotes/origin/main", tip)
        return twenty, old, timer, tip

    def line(self, text):
        T.put(self.dir, WEIGHTS, text)
        return fast.check_weights(self.dir, fast.change(self.dir, "origin/main"))

    def test_a_file_measured_after_the_timer_on_main_passes(self):
        """The near twin of the finding, green on the head: the same file measured for `tip`, every module weighted."""
        twenty, _old, _timer, tip = self.main_with_a_new_timer()
        verdict, words = self.line(T.GENERATED_HEADER + f"# measured for {tip}\n"
                                   + rows(twenty + [f"test_n{i}" for i in range(10)], "2.0"))
        self.assertEqual(verdict, "ok", words)

    @unittest.expectedFailure
    def test_a_first_measured_file_from_before_the_timer_it_needs_is_refused(self):
        """EXPECTED_FAILURE: #1280, the weights line of road/check-fast refuses a written weights file whose measured commit is older than the last change to road/suite.py (the timer that printed its seconds), also while main's file names no measured commit.
        EXPECTED_FAILURE_PATH: road/check-fast
        """
        twenty, old, _timer, _tip = self.main_with_a_new_timer()
        verdict, words = self.line(T.GENERATED_HEADER + f"# measured for {old}\n" + rows(twenty, "2.0"))
        # on the head: ("ok", "... 0 of that commit's 20 test modules have no weight, under 5% ...; main's weights name
        # no measured commit"), while 10 of the tree's 30 modules have none and every second is the old timer's
        self.assertEqual(verdict, "FAIL", words)


class AWorkerThatExitsZeroInsideATest(T.Tmp):
    """A test that ends its own process with exit status 0 before unittest prints its summary: the process's exit
    status is 0, and only 'it ran no test' tells the job it did not pass."""

    def tree(self):
        files = {
            "test_a": "import unittest\nclass A(unittest.TestCase):\n    def test_a(self): pass\n",
            "test_b": "import os, unittest\nclass B(unittest.TestCase):\n    def test_b(self): os._exit(0)\n",
            "test_c": "import unittest\nclass C(unittest.TestCase):\n    def test_c(self): pass\n",
        }
        for name, text in files.items():
            T.put(self.dir, f"{suite.TESTS}/{name}.py", textwrap.dedent(text))
        return self.dir

    def test_it_fails_its_suite_job(self):
        tree = self.tree()
        real, suite.WEIGHTS = suite.WEIGHTS, T.put(self.dir, "w.tsv", "test_a\t3.0\ntest_b\t2.0\ntest_c\t1.0\n")
        self.addCleanup(setattr, suite, "WEIGHTS", real)
        code, ran, _per, _kept = suite.run_group(tree, ["test_a", "test_b", "test_c"], echo=None)
        self.assertEqual((code, ran), (0, 0))  # the state the guard exists for: exit 0, no summary
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(suite.cmd_run(tree, "1/1", workers=1), 1)
        self.assertIn("exits=0 FAIL", out.getvalue())

    def test_it_fails_the_fast_checks_tests_line(self):
        tree = self.tree()
        verdict, words = fast.tests(tree, ["test_a", "test_b", "test_c"], 1)
        self.assertEqual(verdict, "FAIL", words)


if __name__ == "__main__":
    unittest.main()
