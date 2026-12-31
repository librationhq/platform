#!/usr/bin/env python3
"""road/test_checks.py: tests of road/check-fast, road/suite.py, road/scan.py, road/codeowners.py,
road/attack_status.py, road/decide.py, road/clone-for-agents, and of the workflow files as text. No network;
small git repositories and small trees in a temporary folder.     python3 road/test_checks.py"""
import collections, contextlib, hashlib, importlib.machinery, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, textwrap
import tomllib, types, unittest
from pathlib import Path
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import attack_status, codeowners, decide, fast_parts, scan, suite, tier, weekly  # noqa: E402
import clocks  # noqa: E402
from test_suite_annotations import ReceiptHardening, SuiteAnnotations  # noqa: E402,F401

_loader = importlib.machinery.SourceFileLoader("check_fast", os.path.join(HERE, "check-fast"))
fast = importlib.util.module_from_spec(importlib.util.spec_from_loader("check_fast", _loader))
_loader.exec_module(fast)

KEY = "AK" + "IA" + "ABCDEFGHIJKLMNOP"  # a key shape, never written whole
SHA = "0123456789abcdef0123456789abcdef01234567"
OTHER = "f" * 40  # an older commit of the same pull request
ANY, NOBODY, BOT = ("", True), ("", False), ("reviewer-bot", False)  # the three states of road/attack_identity.toml


def status(state, words="d", creator="someone", commit=SHA, context="attack"):
    """One entry of GitHub's list of a commit's statuses."""
    return {"context": context, "state": state, "description": words, "creator": {"login": creator},
            "url": f"https://api.github.com/repos/o/r/statuses/{commit}"}


def approval(state, words="approved by an approver", creator="someone", commit=SHA):
    """One entry of that list from road/approval_status.py (#959)."""
    return status(state, words, creator, commit, "approval")


def put(root, rel, text=""):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def own_env():
    """The environment of a git command a test runs on a repository it made itself: the surrounding one without
    GIT_NO_LAZY_FETCH. A test's own partial clone of its own `file://` origin must be able to fill its work tree,
    whatever guard the session that runs the tests is under."""
    return {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH"}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
                           "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
                          capture_output=True, text=True, check=True, env=own_env()).stdout.strip()


def road_copy(folder, since, widen_after=2, narrow_for=2):
    """A copy of the road's deciding programs whose map starts trust at `since` with small numbers, to run as a
    real process. -> the copy's folder."""
    road = os.path.join(folder, "road")
    os.makedirs(road)
    for name in ("tier.py", "trust.py", "decide.py", "attack_status.py", "approval_status.py", "scan.py", "codeowners.py",
                 "attack_identity.toml", "approval_identity.toml"):
        if os.path.exists(os.path.join(HERE, name)):  # (before #959's code exists the copy is the old road's)
            shutil.copy(os.path.join(HERE, name), road)
    with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
        text = fh.read()
    trust = tier.load_map()["trust"]
    for old, new in (("widening = false", "widening = true"),  # the ladder is driven with its switch on
                     (f'since = "{trust["since"]}"', f'since = "{since}"'),
                     (f'widen_after = {trust["widen_after"]}', f"widen_after = {widen_after}"),
                     (f'narrow_for = {trust["narrow_for"]}', f"narrow_for = {narrow_for}")):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    put(road, "path_map.toml", text)
    return road


def commit(repo, message, **files):
    """Write the files (a name's `__` is a `/`), commit everything, -> the commit."""
    for name, text in files.items():
        put(repo, name, text)
    git(repo, "add", "-A"); git(repo, "commit", "-qm", message)
    return git(repo, "rev-parse", "HEAD")


def a_path_of(n, name=255):
    """A relative path of exactly n bytes: names of `name` bytes, the last one ending in `.md`."""
    segs, left = [], n
    while left > name:
        segs.append("b" * name); left -= name + 1
    if left < 4:
        k = 4 - left; segs[-1] = segs[-1][:-k]; left += k
    return "/".join(segs + ["c" * (left - 3) + ".md"])


def owned(folder, paths):
    """The paths the code-owner file owns, by git's own matcher (GitHub reads the file as gitignore patterns)."""
    os.makedirs(folder, exist_ok=True)
    git(folder, "init", "-q")
    with open(os.path.join(folder, ".git", "info", "exclude"), "w", encoding="utf-8") as fh:
        fh.writelines(line.split()[0] + "\n" for line in codeowners.render(tier.load_map()).splitlines() if not line.startswith("#"))
    done = subprocess.run(["git", "-C", folder, "-c", "core.ignorecase=false", "check-ignore", "--no-index", "--stdin", "-z"],
                          input=b"\0".join(os.fsencode(p) for p in paths), capture_output=True)
    return {os.fsdecode(p) for p in done.stdout.split(b"\0") if p}


class Tmp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = os.path.realpath(self._tmp.name)


class Suite(Tmp):
    def make(self, **files):
        for name, text in files.items():
            put(self.dir, f"{suite.TESTS}/{name}.py", textwrap.dedent(text))
        return self.dir

    def test_a_module_has_no_database_unless_db_util_is_among_its_imports_at_any_remove(self):
        tree = self.make(
            db_util="def start_db(): pass\n",
            helper="from packages.spine.tests import db_util\n",
            plain_helper="X = 1\n",
            test_direct="from packages.spine.tests import db_util\n",
            test_from="from packages.spine.tests.db_util import start_db\n",
            test_dotted="import packages.spine.tests.db_util as d\n",
            test_relative="from . import db_util\n",
            test_inherits="from packages.spine.tests.test_direct import Base\n",
            test_through_helper="from packages.spine.tests import helper\n",
            test_inside_a_function="def f():\n    from packages.spine.tests import helper\n",
            test_clean="import os\nfrom packages.spine.tests import plain_helper\n",
            test_names_it_in_words="'''says db_util and start_db() in a string only'''\n",
            test_loop_a="from packages.spine.tests import test_loop_b\n",
            test_loop_b="from packages.spine.tests import test_loop_a\n")
        self.assertEqual(suite.no_database(tree),
                         ["test_clean", "test_loop_a", "test_loop_b", "test_names_it_in_words"])
        self.assertEqual(len(suite.discover(tree)), 11)

    def test_discovery_refuses_tests_the_flat_glob_cannot_see(self):
        tree = self.make(test_a="")
        put(tree, f"{suite.TESTS}/__init__.py", "'''a guard, no test'''\nimport socket\n")
        self.assertEqual(suite.discover(tree), ["test_a"])
        put(tree, f"{suite.TESTS}/deeper/__init__.py")
        self.assertRaises(SystemExit, suite.discover, tree)
        os.remove(os.path.join(tree, suite.TESTS, "deeper", "__init__.py"))
        for hidden in ("def load_tests(*a): pass\n", "load_tests = None\n", "class T:\n    def test_x(self): pass\n"):
            put(tree, f"{suite.TESTS}/__init__.py", hidden)
            self.assertRaises(SystemExit, suite.discover, tree)

    def test_the_deal_is_longest_first_to_the_lightest_and_a_module_without_a_weight_goes_to_the_lightest(self):
        weights = {"a": 100.0, "b": 60.0, "c": 50.0, "d": 5.0}
        self.assertEqual(suite.deal(list("dcba"), weights, 2), [["a", "d"], ["b", "c"]])
        self.assertEqual(suite.deal(["new"] + list("abcd"), weights, 2), [["a", "d", "new"], ["b", "c"]])
        self.assertEqual(suite.deal(list("abc") + ["new"], weights, 2), [["a", "new"], ["b", "c"]])
        self.assertEqual(suite.deal(["x", "y"], {}, 3), [["x"], ["y"], []])
        groups = suite.deal(list("abcd"), weights, 3)
        self.assertEqual(sorted(m for g in groups for m in g), list("abcd"))  # each module exactly once

    def test_the_real_tree_eight_groups_hold_every_module_once_and_the_slowest_is_the_heaviest_module(self):
        modules, weights = suite.discover(ROOT), suite.read_weights()
        groups = suite.deal(modules, weights, 8)
        self.assertEqual(sorted(m for g in groups for m in g), modules)
        present = [weights[m] for m in modules if m in weights]
        loads = [sum(weights.get(m, 0) for m in g) for g in groups]
        self.assertAlmostEqual(max(loads), max(max(present, default=0), sum(present) / 8), delta=5)
        lanes = suite.deal(modules, weights, 32)
        self.assertEqual(sorted(m for g in lanes for m in g), modules)
        lane_loads = [sum(weights.get(m, 0) for m in g) for g in lanes]
        self.assertAlmostEqual(max(lane_loads), max(max(present, default=0), sum(present) / 32), delta=5)
        # test_pii starts a database in one class; test_fictional_register is the fictional-data scanner
        self.assertEqual(suite.no_database(ROOT, ["test_pii", "test_fictional_register"]), ["test_fictional_register"])

    def test_the_weights_file_is_what_its_program_writes(self):
        with open(suite.WEIGHTS, encoding="utf-8") as fh:
            checked_in = fh.read()
        real, suite.WEIGHTS = suite.WEIGHTS, put(self.dir, "w.tsv", checked_in)
        self.addCleanup(setattr, suite, "WEIGHTS", real)
        none = f"{suite.START_MARK}\ttest_new\t0.0\t0.0\n"  # it paid for no database, whether or not the file has the row of a start
        log = put(self.dir, "job.log", f"2026 suite 3 of 8\t{suite.MARK}\ttest_new\t4.0\t2\n{none}{suite.MARK}\ttest_new\t6.0\t2\n{none}")
        with contextlib.redirect_stdout(io.StringIO()):
            suite.cmd_weights(None, [])
            with open(suite.WEIGHTS, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), checked_in)
            suite.cmd_weights(None, [log])
        self.assertEqual(suite.read_weights()["test_new"], 5.0)  # the mean of its two measurements
        self.assertEqual(len(suite.read_weights()), sum(not line.startswith("#") for line in checked_in.splitlines()) + 1)

    def test_a_group_runs_in_one_process_and_every_module_is_timed(self):
        self.enterContext(clocks.stepped_worker())
        tree = self.make(
            test_slow="""
                import time, unittest
                class A(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls): time.sleep(0.3)
                    def test_one(self):
                        '''a docstring changes what unittest prints'''
                    def test_two(self): pass
                """,
            test_quick="""
                import os, unittest
                class B(unittest.TestCase):
                    def test_worker(self): self.assertEqual(os.environ["SPINE_TEST_WORKER"], "7")
                """)
        code, ran, per, kept = suite.run_group(tree, ["test_slow", "test_quick"], worker=7, echo=None)
        self.assertEqual((code, ran, per["test_slow"][1], per["test_quick"][1]), (0, 3, 2, 1))
        self.assertAlmostEqual(per["test_slow"][0], 0.3)  # its set-up's, on the worker's stepped clock
        self.assertEqual(per["test_quick"][0], 0.0)
        self.make(test_red="import unittest\nclass C(unittest.TestCase):\n    def test_no(self): self.fail('x')\n")
        code, ran, _per, kept = suite.run_group(tree, ["test_red"], echo=None)
        self.assertNotEqual(code, 0)
        self.assertTrue(any(line.startswith("FAIL: test_no") for line in kept))
        real, suite.WEIGHTS = suite.WEIGHTS, put(self.dir, "w.tsv", "test_slow\t9.0\ntest_red\t5.0\ntest_quick\t1.0\n")
        self.addCleanup(setattr, suite, "WEIGHTS", real)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(suite.cmd_run(tree, "1/1", workers=2), 1)  # a red module fails its job
        said = out.getvalue()
        self.assertIn("process 1 of 2: 1 modules: test_slow", said)       # two processes at once, each its own worker
        self.assertIn("process 2 of 2: 2 modules: test_red test_quick", said)
        self.assertIn("[2] FAIL: test_no", said)
        self.assertIn(f"{suite.MARK}\ttest_quick\t", said)
        self.assertIn("exits=0,1 FAIL", said)
        self.assertNotIn("test_worker (packages.spine.tests.test_quick.B.test_worker) ... ok", said)  # its worker is 2, not 7
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(suite.cmd_run(tree, "1/3", workers=1), 0)        # test_slow alone: green
        self.assertRaises(SystemExit, suite.cmd_run, tree, "4/4", 1)          # four groups, three modules: nothing to run
        self.assertRaises(SystemExit, suite.job, "9/8")
        self.assertRaises(SystemExit, suite.job, "0/8")

    def test_noisy_setup_and_teardown_are_attributed_to_their_own_module_and_weights(self):
        # Reproduces the db_util startup-before-first-test-line bleed (#564 on #1186), plus
        # tearDownClass attribution, fake module-name stdout lines, single-shot fixtures, and weights refresh.
        self.enterContext(clocks.stepped_worker())  # the sleeps below cost nothing and are measured exactly
        lifecycle = os.path.join(self.dir, "lifecycle.log")
        tree = self.make(
            test_first=f"""
                import os, pathlib, sys, unittest
                LOG = pathlib.Path({lifecycle!r})
                def _log(msg):
                    with LOG.open("a", encoding="utf-8") as fh:
                        fh.write(msg + "\\n")
                def setUpModule(): _log("m1:setUpModule")
                def tearDownModule(): _log("m1:tearDownModule")
                class A(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls): _log("m1:setUpClass")
                    @classmethod
                    def tearDownClass(cls): _log("m1:tearDownClass")
                    def test_fast_with_deceptive_output(self):
                        print("fake (packages.spine.tests.test_second.B.test_db) ... ok", flush=True)
                        self.assertNotIn({HERE!r}, [os.path.abspath(p) for p in sys.path])
                """,
            test_second=f"""
                import pathlib, sys, time, unittest
                LOG = pathlib.Path({lifecycle!r})
                def _log(msg):
                    with LOG.open("a", encoding="utf-8") as fh:
                        fh.write(msg + "\\n")
                def setUpModule(): _log("m2:setUpModule")
                def tearDownModule(): _log("m2:tearDownModule")
                class B(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls):
                        _log("m2:setUpClass")
                        print("db_util: starting test postgres container", flush=True)
                        time.sleep(2.0)
                        print("db_util: applying migrations to template", file=sys.stderr, flush=True)
                        time.sleep(1.5)
                        print("db_util: database ready", flush=True)
                    @classmethod
                    def tearDownClass(cls): _log("m2:tearDownClass")
                    def test_db(self): pass
                """,
            test_third="""
                import time, unittest
                class C(unittest.TestCase):
                    @classmethod
                    def tearDownClass(cls):
                        print("cleaning up fixture", flush=True)
                        time.sleep(3.0)
                    def test_fast_body(self): pass
                """,
            test_fourth="""
                import unittest
                class D(unittest.TestCase):
                    def test_instant(self): pass
                """)
        order = ["test_first", "test_second", "test_third", "test_fourth"]
        code, ran, per, _kept = suite.run_group(tree, order, worker=3, echo=None)
        self.assertEqual((code, ran), (0, 4))
        self.assertEqual([per[m][1] for m in order], [1, 1, 1, 1])
        self.assertEqual([per[m][0] for m in order], [0.0, 3.5, 3.0, 0.0])
        with open(lifecycle, encoding="utf-8") as fh:
            events = fh.read().splitlines()
        self.assertEqual(events, [
            "m1:setUpModule", "m1:setUpClass", "m1:tearDownClass", "m1:tearDownModule",
            "m2:setUpModule", "m2:setUpClass", "m2:tearDownClass", "m2:tearDownModule",
        ])

        real, suite.WEIGHTS = suite.WEIGHTS, put(self.dir, "weights.tsv",
            "test_first\t10.0\ntest_second\t9.0\ntest_third\t8.0\ntest_fourth\t7.0\n")
        self.addCleanup(setattr, suite, "WEIGHTS", real)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(suite.cmd_run(tree, "1/1", workers=1), 0)
        log = put(self.dir, "suite.log", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            suite.cmd_weights(None, [log])
        measured = suite.read_weights()
        self.assertEqual(measured, {"test_first": 0.0, "test_second": 3.5, "test_third": 3.0, "test_fourth": 0.0})

    def test_first_module_noisy_setup_and_setup_class_error_keep_their_own_duration(self):
        self.enterContext(clocks.stepped_worker())
        tree = self.make(
            test_noisy_first="""
                import time, unittest
                class First(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls):
                        print("db_util: booting container before first test line", flush=True)
                        time.sleep(0.30)
                        print("db_util: ready", flush=True)
                    def test_ok(self): pass
                """,
            test_broken_setup="""
                import time, unittest
                class Broken(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls):
                        print("db_util: starting before failure", flush=True)
                        time.sleep(0.30)
                        raise RuntimeError("fictional db boot failure")
                    def test_never_runs(self): pass
                """,
            test_after_broken="""
                import unittest
                class After(unittest.TestCase):
                    def test_ok(self): pass
                """)
        order = ["test_noisy_first", "test_broken_setup", "test_after_broken"]
        code, ran, per, kept = suite.run_group(tree, order, worker=4, echo=None)
        self.assertEqual((code, ran), (1, 2))
        self.assertEqual([per[m][1] for m in order], [1, 0, 1])
        self.assertAlmostEqual(per["test_noisy_first"][0], 0.30)
        self.assertAlmostEqual(per["test_broken_setup"][0], 0.30)
        self.assertEqual(per["test_after_broken"][0], 0.0)
        self.assertTrue(any("ERROR: setUpClass" in line for line in kept), kept)

    def test_per_module_timing_works_with_receipt_dir_and_split_remainder(self):
        import unittest_receipt
        self.enterContext(clocks.stepped_worker())
        tree = self.make(
            test_fast="""
                import unittest
                class Fast(unittest.TestCase):
                    def test_one(self): pass
                """,
            test_slow_setup="""
                import time, unittest
                class Slow(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls):
                        time.sleep(0.30)
                        print("db_util: warm template reuse 0000", flush=True)
                    def test_two(self): pass
                """,
            **{
                "test_split": """
                    import time, unittest
                    class Ladder(unittest.TestCase):
                        @classmethod
                        def setUpClass(cls):
                            time.sleep(0.25)
                            print("db_util: remainder setup", flush=True)
                        def test_step(self): pass
                        def test_other(self): pass
                    """
            },
        )
        rest, splits = "test_split" + suite.REST, {"test_split": ["Ladder.test_step"]}
        # Path 3: receipt_dir without a split
        rdir1 = Path(self.dir) / "r_plain"
        with unittest_receipt.prepare(
            rdir1, [(1, [f"{suite.PKG}.test_fast", f"{suite.PKG}.test_slow_setup"])], 1000
        ) as pinned:
            code, ran, per, _kept = suite.run_group(
                tree, ["test_fast", "test_slow_setup"], worker=1, echo=None, receipt_dir=pinned
            )
        self.assertEqual((code, ran), (0, 2))
        self.assertEqual((per["test_fast"][1], per["test_slow_setup"][1]), (1, 1))
        self.assertEqual(per["test_fast"][0], 0.0)
        self.assertAlmostEqual(per["test_slow_setup"][0], 0.30)

        # Path 2: the rest of a split module without receipt_dir
        code, ran, per, _kept = suite.run_group(tree, ["test_fast", rest], worker=1, echo=None, splits=splits)
        self.assertEqual((code, ran), (0, 2))
        self.assertEqual((per["test_fast"][1], per[rest][1]), (1, 1))
        self.assertEqual(per["test_fast"][0], 0.0)
        self.assertAlmostEqual(per[rest][0], 0.25)

        # Path 4: the rest with receipt_dir
        rdir2 = Path(self.dir) / "r_rem"
        with unittest_receipt.prepare(
            rdir2, [(1, [f"{suite.PKG}.test_fast", f"{suite.PKG}.test_split"])], 1001
        ) as pinned:
            code, ran, per, _kept = suite.run_group(
                tree, ["test_fast", rest], worker=1, echo=None, receipt_dir=pinned, splits=splits
            )
        self.assertEqual((code, ran), (0, 2))
        self.assertEqual((per["test_fast"][1], per[rest][1]), (1, 1))
        self.assertEqual(per["test_fast"][0], 0.0)
        self.assertAlmostEqual(per[rest][0], 0.25)

    def test_the_suite_receipt_names_outer_tests_without_copying_test_output(self):
        tree = self.make(
            test_receipt_a="""
                import sys, unittest

                class Outer(unittest.TestCase):
                    def test_nested_failure_is_expected_here(self):
                        class Inner(unittest.TestCase):
                            def runTest(self):
                                self.fail("FICTIONAL_NESTED_ONLY")

                        result = unittest.TextTestRunner(stream=sys.stdout).run(
                            unittest.TestSuite([Inner()])
                        )
                        self.assertFalse(result.wasSuccessful())

                    def test_real_failure(self):
                        self.assertEqual(
                            1, 2, "FICTIONAL_ASSERTION_PAYLOAD"
                        )

                    def test_ordinary_error(self):
                        raise ValueError("FICTIONAL_EXCEPTION_PAYLOAD")

                    def test_repeated_failure(self):
                        for note in ("FICTIONAL_SUBTEST_A", "FICTIONAL_SUBTEST_B"):
                            with self.subTest(note=note):
                                self.assertEqual(1, 2)
                """,
            test_receipt_b="""
                import unittest

                class BrokenFixture(unittest.TestCase):
                    @classmethod
                    def setUpClass(cls):
                        raise RuntimeError("FICTIONAL_SETUP_PAYLOAD")

                    def test_never_ran(self):
                        pass

                class Control(unittest.TestCase):
                    def test_passes(self):
                        pass
                """,
        )
        output, workers = self.run_receipt(tree, workers=2, exit_code=1)
        self.assertIn("exits=1,1 FAIL", output)
        for name in ("test_receipt_a", "test_receipt_b"):
            self.assertIn(f"{suite.MARK}\t{name}\t", output)
        for worker in workers:
            self.assertEqual(worker[-1], {"event": "exit", "code": 1})

        failures = [[row for row in worker if row["event"] == "failure"] for worker in workers]
        by_test = {row["test"]: row for row in failures[0]}
        prefix = "packages.spine.tests.test_receipt_a.Outer."
        self.assertEqual(sorted(by_test), [prefix + method for method in
                         ("test_ordinary_error", "test_real_failure", "test_repeated_failure")])
        self.assertIsNone(by_test[prefix + "test_ordinary_error"]["assertion"])
        self.assertEqual(by_test[prefix + "test_ordinary_error"]["kind"], "error")
        source = f"{suite.TESTS}/test_receipt_a.py"
        self.assertEqual(by_test[prefix + "test_real_failure"]["assertion"], {"path": source, "line": 16})
        self.assertEqual(by_test[prefix + "test_repeated_failure"]["assertion"], {"path": source, "line": 26})
        self.assertEqual(len(failures[0]), 3)
        self.assertEqual(failures[1], [{
            "event": "failure", "kind": "error", "test": None,
            "module": "packages.spine.tests.test_receipt_b", "assertion": None,
        }])

    def test_the_suite_receipt_distinguishes_exit_without_a_result_from_an_empty_run(self):
        tree = self.make(
            test_receipt_a="""
                import os, sys, unittest

                class Stops(unittest.TestCase):
                    def test_run_one(self):
                        class Inner(unittest.TestCase):
                            def runTest(self):
                                pass

                        unittest.TextTestRunner(stream=sys.stdout).run(unittest.TestSuite([Inner()]))
                        os._exit(0)
                """,
            test_receipt_b="import unittest\n",
            test_receipt_c="""
                import os, signal, unittest

                class Interrupts(unittest.TestCase):
                    def test_run_one(self):
                        os.kill(os.getpid(), signal.SIGTERM)
                """,
        )
        output, workers = self.run_receipt(tree, workers=3, exit_code=1)
        self.assertRegex(output, r"tests=0 .* exits=1,\d+,-15 FAIL")
        stopped, empty, interrupted = workers
        self.assertIn({"event": "module", "module": "packages.spine.tests.test_receipt_a", "phase": "test"}, stopped)
        self.assertEqual(stopped[-1], {"event": "exit", "code": 0})
        self.assertFalse(any(row["event"] in ("failure", "result") for row in stopped))
        self.assertIn({"event": "result", "tests": 0, "success": True}, empty)
        self.assertEqual(interrupted[-1], {"event": "exit", "code": -15})
        self.assertFalse(any(row["event"] in ("failure", "result") for row in interrupted))

    def run_receipt(self, tree, *, workers, exit_code):
        receipt = os.path.join(tree, "receipts")
        result = subprocess.run(
            [sys.executable, os.path.join(HERE, "suite.py"), "run", "--tree", tree, "--job", "1/1",
             "--workers", str(workers), "--receipt-dir", receipt],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, exit_code, result.stderr)
        self.assertEqual(result.stderr, "")
        names = [f"worker-{w}.jsonl" for w in range(1, workers + 1)]
        self.assertEqual(sorted(os.listdir(receipt)), ["lanes.json", *names])
        with open(os.path.join(receipt, "lanes.json"), encoding="ascii") as stream:
            plan = json.load(stream)
        reports = []
        for name in names:
            with open(os.path.join(receipt, name), encoding="utf-8") as fh:
                data = fh.read()
            self.assertNotRegex(data, r"FICTIONAL_|Traceback|test_never_ran")
            reports.append([json.loads(line) for line in data.splitlines()])
        self.assertGreater(plan["started_at"], 0)
        self.assertEqual(plan["lanes"], [f"{rows[0]['worker']}:" + ",".join(rows[0]["modules"]) for rows in reports])
        self.assertNotRegex(result.stdout, r"FICTIONAL_|Traceback")
        return result.stdout, reports

    def test_every_module_is_in_exactly_one_process_of_exactly_one_job(self):
        modules, weights, lean = suite.discover(ROOT), suite.read_weights(), set(suite.no_database(ROOT))
        for n, workers in ((8, 2), (8, 1), (3, 4)):
            jobs = [suite.job_groups(modules, weights, k, n, workers, lean) for k in range(1, n + 1)]
            dealt = sorted(m for job in jobs for group in job for m in group)  # which test a unit holds: test_suite_units.py
            whole = {m for m in modules if m in dealt}  # a split module is dealt whole or in all its units
            self.assertEqual(dealt, sorted([*whole, *suite.units([m for m in modules if m not in whole], weights, 10**6)]), (n, workers))
            self.assertTrue(all(len(j) == workers for j in jobs))

    def test_the_database_image_is_read_from_the_test_helper(self):
        actual = suite.image(ROOT)
        self.assertRegex(actual, r"^pgvector/pgvector:pg18@sha256:[0-9a-f]{64}$")
        references = subprocess.check_output(
            [sys.executable, "-c", "from db.apply_harness import IMAGE; from packages.spine.tests import db_util; "
             "print(IMAGE); print(db_util.IMAGE)"], cwd=ROOT, text=True,
        ).splitlines()
        self.assertEqual(references, [actual, actual])
        tree = self.make(db_util='import os\nOTHER = "x"\nIMAGE = "example/pg:9"\n\ndef f():\n    IMAGE = "inner"\n')
        self.assertEqual(suite.image(tree), "example/pg:9")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(suite.main(["image", "--tree", tree]), 0)
        self.assertEqual(out.getvalue(), "example/pg:9\n")
        self.make(db_util='IMAGE = os.environ["X"]\n')
        self.assertRaises(SystemExit, suite.image, tree)

    def pull(self, *answers, digest="@sha256:" + "a" * 64):
        """`suite.py pull` where docker gives these answers in turn (an exit code, or None: it hangs).
        -> its own exit code, the seconds it waited between the tries, its output, the job's summary."""
        tree, summary = self.make(db_util=f'IMAGE = "example/pg:9{digest}"\n'), put(self.dir, "summary")
        left, pauses = list(answers), []

        def docker(command, stderr, text, errors, timeout):
            self.assertEqual((command, timeout), (["docker", "pull", f"example/pg:9{digest}"], 90))
            code, said = left.pop(0), "began " + "x" * 900 + "\nfailed: https://hub/x?X-Amz-Signature=SECRET 100%\r::error::<b>502\n"
            if code is None:
                raise subprocess.TimeoutExpired(command, timeout, stderr=said.encode() + b"\xff")  # as POSIX gives it
            return subprocess.CompletedProcess(command, code, stderr=said)

        with patch.object(suite.subprocess, "run", docker), patch.object(suite.time, "sleep", pauses.append), \
                patch.dict(os.environ, GITHUB_STEP_SUMMARY=summary), contextlib.redirect_stdout(io.StringIO()) as out:
            code = suite.main(["pull", "--tree", tree])
        self.assertEqual(left, [])
        return code, pauses, out.getvalue(), Path(summary).read_text(encoding="utf-8")

    def test_the_image_is_fetched_in_at_most_three_tries_and_each_failed_one_is_told(self):
        """A second try may hide nothing: the run says every one that failed, with its reason, in the log and in the summary."""
        self.assertEqual(self.pull(0), (0, [], "", ""))
        # -9: killed by a signal. With these pauses and the 90 s above, the longest wait is 290 s.
        for answers, code, pauses in (((1, 0), 0, [10]), ((None, -9, 0), 0, [10, 10]), ((1, 125, -9), 1, [10, 10]), ((None,) * 3, 1, [10, 10])):
            with self.subTest(answers):
                got, waited, out, summary = self.pull(*answers)
                self.assertEqual((got, waited), (code, pauses))
                failed = [n for n, answer in enumerate(answers, 1) if answer != 0]
                self.assertEqual((out.count("\n::warning"), summary.count("\n\n")), (len(failed),) * 2)  # each begins a line of its own
                for text, start in ((out, "::warning title=Image fetch failed::"), (summary, "")):
                    lines = [line for line in text.splitlines() if line]
                    self.assertEqual(len(lines), len(failed), text)  # a reason of two lines stays one, so it can give the runner no order
                    for n, line in zip(failed, lines):
                        self.assertRegex(line, f"^{start}suite: fetch {n} of 3 of the test database's image failed after [0-9]+ s, no test had begun: ")
                        self.assertIn(": stopped after 90 s: " if answers[n - 1] is None else f": exit {answers[n - 1]}: ", line)
                        self.assertIn(" failed: https://hub/x " + ("100% " if text is summary else "100%25 "), line)
                        self.assertNotIn("SECRET", line)
                        self.assertNotIn("began", line)  # a long reason keeps its end
                self.assertNotIn("<b>", summary)

    def test_an_image_without_a_digest_is_not_fetched(self):
        """Its second try could bring another image than the first one began."""
        for digest in ("", "@sha256:" + "a" * 63, "@sha256:" + "a" * 64 + "0", "@sha256:" + "a" * 64 + "\\n"):
            with self.subTest(digest), self.assertRaisesRegex(SystemExit, "no digest"):
                self.pull(digest=digest)

    def test_the_fetch_starts_the_real_program_named_docker(self):
        """The cases above stand in for docker; here one runs: red, then green."""
        put(self.dir, "bin/docker", '#!/bin/sh\necho "$@" >> "$TOLD"\n[ "$(wc -l < "$TOLD")" -ge 2 ] || { printf "502\\377" >&2; exit 1; }\n')
        os.chmod(os.path.join(self.dir, "bin", "docker"), 0o755)
        tree, told = self.make(db_util='IMAGE = "example/pg:9@sha256:' + "b" * 64 + '"\n'), os.path.join(self.dir, "told")
        with patch.dict(os.environ, PATH=os.path.join(self.dir, "bin") + os.pathsep + os.environ["PATH"], TOLD=told), \
                patch.object(suite, "PULL_PAUSE", 0), contextlib.redirect_stdout(io.StringIO()) as out:
            os.environ.pop("GITHUB_STEP_SUMMARY", None)
            self.assertEqual(suite.main(["pull", "--tree", tree]), 0)
        self.assertEqual(Path(told).read_text(encoding="utf-8"), ("pull example/pg:9@sha256:" + "b" * 64 + "\n") * 2)
        self.assertRegex(out.getvalue(), "fetch 1 of 3 .*: exit 1: 502\ufffd\n")
        with patch.dict(os.environ, PATH=os.path.join(self.dir, "empty")), self.assertRaises(FileNotFoundError):
            suite.main(["pull", "--tree", tree])  # no docker at all: red at once

    def test_fixed_runs_the_oracles_other_rows_and_refuses_a_gate_check_the_groups_do_not_run(self):
        tree = self.make(test_a="")
        oracle = ("GATES = [('canon-pins', 'false'), ('spine-statespec', 'false'), ('db-apply', {cmd!r})]\n"
                  "GATE_CHECKS = [('one', 'python3 -m unittest packages.spine.tests.{mod}'), ('waived', '<owed>')]\n"
                  "GATE_CHECK_WAIVERS = {{'waived': 'dated'}}\n")
        for cmd, mod, want in (("true", "test_a", 0), ("false", "test_a", 1), ("true", "test_gone", 1)):
            put(tree, "evals/run_evals.py", oracle.format(cmd=cmd, mod=mod))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(suite.cmd_fixed(tree), want, (cmd, mod))


class Scan(Tmp):
    def test_a_key_shape_is_found_by_file_and_line_and_never_shown(self):
        put(self.dir, "a/b.txt", f"one\ntoken = {KEY}\n")
        put(self.dir, "clean.txt", "nothing here\n")
        found = scan.scan_change(self.dir, [("M", "a/b.txt"), ("A", "clean.txt"), ("D", "gone.txt")],
                                 ["a message", f"a message with {KEY}"])
        self.assertEqual(found, ["key shape at a/b.txt:2", "key shape at commit message 2:1"])
        self.assertNotIn(KEY, " ".join(found))

    def test_only_a_path_the_caller_calls_his_is_left_unopened(self):
        put(self.dir, "sheets/x.md", KEY)
        for path in ("sheets/x.md", "exchange/founder-lane/q.md", "x/THE_DOSSIER.md", "a\nsheets/x"):
            self.assertEqual(scan.scan_change(self.dir, [("M", path)], (), lambda p: True), [], path)  # his: nothing at all
        # with nobody's word for it, a name decides nothing: the file is opened like any other
        self.assertEqual(scan.scan_change(self.dir, [("M", "sheets/x.md")]), ["key shape at sheets/x.md:1"])
        self.assertEqual(scan.scan_change(self.dir, [("M", "sheets/x.md"), ("M", "sheets/y.md")], (), lambda p: p.endswith("x.md")), [])
        for path in ("tab\there", "a\nsheets/x", "sheets/a\x7fb"):
            self.assertEqual(scan.scan_change(self.dir, [("A", path)]), ["control character in a path name (changed path 1 of 1)"])
        self.assertEqual(scan.scan_change(self.dir, [("M", "worksheets/x.md"), ("M", "docs/env.md")]), [])
        self.assertFalse(hasattr(scan, "walled") or hasattr(scan, "WALLED"))  # no rule here reads a wall from a name

    def test_a_link_is_not_followed(self):
        put(self.dir, "real.txt", KEY)
        os.symlink("real.txt", os.path.join(self.dir, "link.txt"))
        self.assertEqual(scan.scan_change(self.dir, [("A", "link.txt")]), [])


class CodeOwners(Tmp):
    def test_each_glob_form_of_the_map_has_its_pattern(self):
        for glob, want in (("sheets/**", "/sheets/"), ("**DOSSIER**", "*DOSSIER*"), ("crucible/ANSWERS**", "/crucible/ANSWERS*"),
                           ("**/.env*", "**/.env*"), ("**/.env*/**", "**/.env*/"), ("REVIEW.md", "/REVIEW.md"),
                           ("web/vitest.config.*", "/web/vitest.config.*"), ("**/CLAUDE.md", "**/CLAUDE.md"),
                           ("a/*/b/**", "/a/*/b/")):
            self.assertEqual(codeowners.pattern(glob), want)
        for glob in ("a?b", "a[bc]", "!a", "#a", "a b", "a/**/b", "**a", "**a/b**", "**", "", "a\\b"):
            self.assertRaises(ValueError, codeowners.pattern, glob)

    def test_the_file_in_the_tree_is_the_generators_output_and_names_one_team_and_no_person(self):
        m = tier.load_map()
        text = codeowners.render(m)
        with open(os.path.join(ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), text)
        lines = [line for line in text.splitlines() if not line.startswith("#")]
        self.assertEqual(len(lines), len(codeowners.wall_rules(m)))  # one line per rule that asks for him, as on main
        self.assertTrue(all(line.split()[1:] == ["@librationhq/keepers"] for line in lines))  # one team on every line
        self.assertEqual(text.count("@"), len(lines))
        self.assertTrue(all("founder" in tier.NEEDS[r["class"]] for r in codeowners.wall_rules(m)))
        self.assertEqual([line.split()[0] for line in lines], [codeowners.pattern(r["glob"]) for r in codeowners.wall_rules(m)])
        self.assertIn("/road/", [line.split()[0] for line in lines])
        self.assertIn("# Every path that asks for the founder", text)

    def test_the_file_asks_him_for_his_paths_the_law_and_the_rule_and_for_nothing_handed_over(self):
        """#959: the generator, run as the program, prints the file in the tree; it holds a pattern for every file
        that says who must approve and every law file, and none for the checks, his words or the probes, which
        ask for an approver's status instead (road/decide.py `approval`)."""
        done = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "codeowners.py")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(os.path.join(ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), done.stdout)
        patterns = [line.split()[0] for line in done.stdout.splitlines() if not line.startswith("#")]
        for want in ("/road/tier.py", "/road/decide.py", "/road/path_map.toml", "/road/codeowners.py", "/road/attack_status.py",
                     "/road/approval_status.py", "/.github/workflows/road.yml", "/.github/CODEOWNERS", "/CODEOWNERS",
                     "/docs/CODEOWNERS", "/REVIEW.md", "/APPROVAL.md", "/road/approval_identity.toml",
                     "/road/attack_identity.toml", "/1_Vision.md", "/3_Engineering.md", "/GOAL.md", "/OPERATIONS.md",
                     "**/CLAUDE.md", "**/AGENTS.md", "/sheets/", "*DOSSIER*"):
            self.assertIn(want, patterns)
        for want in ("/road/scan.py", "/road/trust.py", "/.claude/", "**/.claude/", "**/.mcp.json", "**/.codex/"):
            self.assertIn(want, patterns)
        self.assertIn("/road/", patterns)  # #959, the attacks' lines A and C: all of road/ is his
        for gone in ("/.github/", "/evals/run_evals.py", "**/.gitignore", "/PROMPTS_RATIFICATION.md",
                     "/packages/spine/tests/test_prompts.py", "/db/apply_harness.py",
                     "/packages/spine/tests/test_policy_floors.py", "/design/console/DESIGN.md"):
            self.assertNotIn(gone, patterns)

    def test_gits_own_matcher_reads_the_file_as_the_map_reads_its_walls(self):
        """GitHub says the file follows gitignore's rules, that the LAST matching line decides, and that a line with a
        pattern and no owner leaves its paths owned by nobody. Git's own matcher (in exact letter case, as GitHub
        reads) is asked which paths each line's pattern matches; the last matching line then decides, as GitHub's
        documentation says. Every tracked path and a list of made ones must be owned exactly when the tier asks for
        the founder, unless the founder's twin guard fails it (a name the file cannot see). What this cannot show:
        GitHub's own reading of an owner-less line, which only GitHub can."""
        m = tier.load_map()
        paths = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, check=True).stdout.split(b"\0")
        paths = [os.fsdecode(p) for p in paths if p and b"\n" not in p]
        made = ["sheets/a/b.md", "x/sheets/a.md", "a/b/MY_DOSSIER_2/c.txt", "crucible/ANSWERS_9/deep/x", "crucible/x/ANSWERS",
                "a/.env", "a/.env.d/b/c", ".envrc", "a/b/.gitignore", ".gitignore", "road/x/y.py", "a/road/x.py",
                "docs/CODEOWNERS", "x/docs/CODEOWNERS", "web/vitest.config.mts", "web/a/vitest.config.ts",
                "a/b/CLAUDE.md", "AGENTS.md", "a/REVIEW.md", ".github/workflows/road.yml", "x/.github/a",
                "packages/spine/tests/test_policy_floors.py", "AGENTS.override.md", "CLAUDE.local.md",
                "docs/claude-notes.md", "AGENTS.override.txt", "road/attack_identity.toml", "APPROVAL.md",
                "road/approval_identity.toml", "road/approval_status.py", "road/suite.py", ".github/workflows/checks.yml",
                ".github/actions/x/action.yml", ".github/workflows/new.yml",
                # #959, road/: all of it his, the runner's folder too (the second attack)
                "road/new.py", "road/scan/__init__.py", "road/__pycache__/scan.cpython-312.pyc", "road/json.py",
                "road/suite.py/x", "road/suite.pyc", "road/suite/__init__.py", "road/runner.py", "road/runner/x.py",
                "road/runner/guest-image/x/y.sh", "road/runner/.gitattributes", "road/runner/CLAUDE.md",
                "road/runner/x_DOSSIER.py", "road/runner/.env", "road/runner/.claude/settings.json", "road/runner/x/.mcp.json",
                "road/weekly.py", "road/test_road.py", "road/check-fast/x", "road/before_959/tier.py.txt"]
        paths = sorted(set(paths + made))
        owner = codeowners_reading(codeowners.render(m), paths, self.dir)
        blind = set(codeowners.unseen(paths, m))
        wrong = [p for p in paths if owner[p] != ("founder" in tier.measure(p, m)[2]) and p not in blind]
        self.assertEqual(wrong, [], "owned and not his, or his and not owned")
        self.assertGreater(sum(owner.values()), 60)
        for path, his in (("road/suite.py", True), ("road/suite.py/x", True), ("road/runner/x.py", True),
                          ("road/runner/.gitattributes", True), ("road/runner/CLAUDE.md", True), ("road/runner/x_DOSSIER.py", True),
                          ("road/new.py", True), ("road/scan/__init__.py", True), ("road/weekly.py", True), ("road/tier.py", True),
                          ("road/check-fast/x", True), (".github/workflows/checks.yml", True), ("APPROVAL.md", True),
                          (".github/workflows/new.yml", True), (".github/actions/x/action.yml", False)):
            self.assertEqual(owner[path], his, path)
        # the reading sees what it is for: without its line, a path of his is nobody's
        text = codeowners.render(m)
        no_mcp = "\n".join(l for l in text.splitlines() if l.split()[:1] != ["**/.mcp.json"]) + "\n"
        self.assertFalse(codeowners_reading(no_mcp, ["x/.mcp.json"], self.dir)["x/.mcp.json"])

    def test_whenever_the_tier_names_the_founder_the_file_owns_the_path_or_the_guard_fails_it(self):
        """The invariant road/codeowners.py `unseen` keeps (the second attack, A2.1 and C4), over generated names: for
        each rule that asks for him, its name in other letter cases and Unicode forms of each segment (full width,
        a zero-width space, a trailing dot); as a file (a symbolic link is one to git and to GitHub) and as a folder;
        nested three deep under road/, road/runner/, .github/, .github/workflows/, packages/ and tools/. Each path the
        tier gives the founder is owned by a line of the code-owner file (git's own matcher, exact letter case) or
        failed by `unseen`, which road.yml's tier job and the fast checks run."""
        m = tier.load_map()
        def forms(seg):
            out = {seg, seg.lower(), seg.upper(), seg.swapcase(), seg.title(), seg + ".", seg[:1] + "\u200b" + seg[1:]}
            letters = [i for i, c in enumerate(seg) if c.isascii() and c.isalpha()]
            if letters:
                i = letters[0]
                out.add(seg[:i] + chr(ord(seg[i].lower()) - ord("a") + 0xFF41) + seg[i + 1:])  # a full-width letter
            return out
        paths = set()
        for r in codeowners.wall_rules(m):
            segs = [seg.replace("**", "x").replace("*", "x") for seg in r["glob"].split("/") if seg != "**"] or ["x"]
            for i, seg in enumerate(segs):
                for f in forms(seg):
                    name = "/".join(segs[:i] + [f] + segs[i + 1:])
                    for base in ("", "road/", "road/runner/", ".github/", ".github/workflows/", "packages/", "tools/",
                                 "road/runner/a/b/", ".github/a/b/", "packages/a/b/"):
                        paths |= {base + name, base + name + "/f"}
        paths = sorted(p for p in paths if "founder" in tier.measure(p, m)[2])
        self.assertGreater(len(paths), 2000)
        owner = codeowners_reading(codeowners.render(m), paths, self.dir)
        blind = set(codeowners.unseen(paths, m))
        lost = [p for p in paths if not owner[p] and p not in blind]
        self.assertEqual(lost, [], "his by the tier, owned by no line, passed by the guard:\n" + "\n".join(lost[:30]))
        for path in ("road/runner/claude.md", "road/runner/agents.md", "road/runner/a/b/agents.override.md", "road/runner/.claude",
                     "road/runner/x/.codex", "x/claude.md"):  # the second attack's own paths
            self.assertTrue(owner.get(path, codeowners_reading(codeowners.render(m), [path], self.dir)[path])
                            or path in codeowners.unseen([path], m), path)

    def test_a_wall_path_in_another_letter_case_is_one_the_file_cannot_see(self):
        m = tier.load_map()
        self.assertEqual(codeowners.unseen([".github/workflows/road.yml", "road/tier.py", "README.md", "1_Vision.md"], m), [])
        self.assertEqual(codeowners.unseen([".GitHub/workflows/x.yml", "Road/tier.py", "a/claude.md", "README.md"], m),
                         [".GitHub/workflows/x.yml", "Road/tier.py", "a/claude.md"])
        # #959: a twin of a handed-over path needs no pattern (`road` asks for the approval by the tier's own reading of
        # any case); a twin of a folder that holds a file he keeps still fails, as does a twin of such a file
        self.assertEqual(codeowners.unseen(["EVALS/run_evals.py", "PROMPTS_ratification.md", "DB/apply_harness.py"], m), [])
        self.assertEqual(codeowners.unseen(["ROAD/suite.py", "Approval.md", "road/Approval_Identity.toml", ".github/Codeowners"], m),
                         ["ROAD/suite.py", "Approval.md", "road/Approval_Identity.toml", ".github/Codeowners"])


class Attack(Tmp):
    def findings(self, text):
        return put(self.dir, "findings.md", text)

    def run_main(self, text, *more, statuses=None, fail=False, who=ANY):
        calls = []

        def run(call):
            calls.append(call)
            return types.SimpleNamespace(returncode=1 if fail else 0, stdout=json.dumps(statuses or []))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = attack_status.main(["--repo", "o/r", "--commit", SHA, "--findings", self.findings(text), *more],
                                      run=run, who=who)
        return code, calls, out.getvalue()

    def test_the_first_line_is_the_verdict(self):
        self.assertEqual(attack_status.read_findings("VERDICT: PASS\n"), ("PASS", 0, "no reason given"))
        self.assertEqual(attack_status.read_findings("VERDICT: BLOCK\nFINDING 1: x\ntext\nFINDING 2: y\n")[:2], ("BLOCK", 2))
        self.assertEqual(attack_status.read_findings("VERDICT: CANNOT JUDGE\n\n  the suite\twould  not start \nmore\n"),
                         ("CANNOT JUDGE", 0, "the suite would not start"))  # the reason: the first line that is not blank
        self.assertEqual(attack_status.read_findings("VERDICT: CANNOT JUDGE\n" + "x\x1b" * 200)[2], "x?" * 50)
        for bad in ("", "PASS\n", "VERDICT: pass\n", "VERDICT: PASSED\n", "\nVERDICT: PASS\n", "VERDICT: BLOCK\nno finding line\n"):
            self.assertRaises(ValueError, attack_status.read_findings, bad)

    def test_each_verdict_has_its_state_and_its_words(self):
        self.assertEqual(attack_status.decide("PASS", 0, "r")[0], "success")
        self.assertEqual(attack_status.decide("BLOCK", 1, "r"), ("failure", "1 finding"))
        self.assertEqual(attack_status.decide("BLOCK", 3, "r"), ("failure", "3 findings"))
        self.assertEqual(attack_status.decide("CANNOT JUDGE", 0, "the suite would not start"),
                         ("pending", "cannot judge: the suite would not start"))

    def test_a_reviewer_that_cannot_judge_is_never_a_pass(self):
        """The recorder posts pending the first time and every later time, and reads nothing to decide it; in the
        workflow no row of cannot-judges, after nothing, after a failure or after each other, is a pass."""
        for earlier in ([], [status("pending", "cannot judge: x")], [status("pending", "cannot judge: x")] * 5,
                        [status("failure", "2 findings")], [status("pending", "second reviewer owed")]):
            code, calls, out = self.run_main("VERDICT: CANNOT JUDGE\nno runner\n", "--apply", statuses=earlier)
            self.assertEqual((code, len(calls)), (0, 1))  # one call, the write: the commit's statuses are not read
            self.assertIn("state=pending", calls[0]); self.assertIn("description=cannot judge: no runner", calls[0])
            self.assertNotIn("state=success", " ".join(calls[0]))
        cannot = status("pending", "cannot judge: no runner")
        for row in ([cannot], [cannot, cannot], [cannot] * 6, [cannot, cannot, status("failure", "2 findings")],
                    [cannot, status("success")], [status("pending", "second reviewer owed")] * 2):
            self.assertFalse(decide.attack(True, False, row, ANY, SHA)[0], row)
        # a failure on the head stays the answer until a PASS on that same head; the words name it behind a pending
        failed = [cannot, cannot, status("failure", "2 findings")]
        self.assertIn("behind it a failure stands (2 findings)", decide.attack(True, False, failed, ANY, SHA)[1])
        self.assertFalse(decide.attack(True, False, [status("success", commit=OTHER)] + failed, ANY, SHA)[0])
        self.assertTrue(decide.attack(True, False, [status("success")] + failed, ANY, SHA)[0])
        for name in ("attack_status.py", "decide.py", "check-fast", "suite.py", "scan.py", "codeowners.py"):
            with open(os.path.join(HERE, name), encoding="utf-8") as fh:
                self.assertNotIn("not judged", fh.read().lower(), name)  # the old words have left the programs

    def test_the_identity_file_has_three_states_and_a_missing_or_unreadable_one_counts_nothing(self):
        # The file in the tree is read as what it says, WHICHEVER of its three states it is in: it was built closed,
        # and the founder's choice (a reviewer named, or any token allowed) is a change to that file alone, which no test
        # here may turn red, since curing a test would be a second change, and an attacked one.
        with open(os.path.join(HERE, "attack_identity.toml"), "rb") as fh:
            raw = tomllib.load(fh)
        self.assertEqual((set(raw), type(raw["creator"]), type(raw["unbound_allowed"])), ({"creator", "unbound_allowed"}, str, bool))
        self.assertEqual(attack_status.identity(), (raw["creator"].strip(), raw["unbound_allowed"]))
        write = lambda text: put(self.dir, "i.toml", text)  # noqa: E731
        self.assertEqual(attack_status.identity(write('creator = " reviewer-bot "\nunbound_allowed = false\n')), BOT)
        self.assertEqual(attack_status.identity(write('creator = ""\nunbound_allowed = true\n')), ANY)
        self.assertEqual(attack_status.identity(write('creator = ""\nunbound_allowed = false\n')), NOBODY)
        self.assertEqual(attack_status.identity(os.path.join(self.dir, "no-such-file.toml")), NOBODY)
        for bad in ("", 'creator = ""\n', "unbound_allowed = true\n", 'creator = 3\nunbound_allowed = true\n',
                    'creator = ""\nunbound_allowed = "true"\n', 'creator = ""\nunbound_allowed = 1\n',
                    'creator = ""\nunbound_allowed = true\nother = 1\n', "not toml ="):
            self.assertEqual(attack_status.identity(write(bad)), NOBODY, bad)

    def test_without_apply_it_prints_the_call_and_makes_none(self):
        for text, state in (("VERDICT: PASS\n", "success"), ("VERDICT: BLOCK\nFINDING: x\n", "failure"),
                            ("VERDICT: CANNOT JUDGE\n", "pending")):
            code, calls, out = self.run_main(text)
            self.assertEqual((code, calls), (0, []))
            self.assertIn("NOT APPLIED", out)
            self.assertIn(f"gh api -X POST repos/o/r/statuses/{SHA} -f state={state} -f context=attack", out)
            self.assertEqual(out.count("gh api"), 1)

    def test_with_apply_it_makes_exactly_the_call_it_prints(self):
        code, calls, _ = self.run_main("VERDICT: PASS\n", "--apply")
        self.assertEqual((code, len(calls)), (0, 1))
        self.assertEqual(calls[0][:5] + calls[0][5:7], ["gh", "api", "-X", "POST", f"repos/o/r/statuses/{SHA}", "-f", "state=success"])
        self.assertIn("context=attack", calls[0])
        code, calls, _ = self.run_main("VERDICT: BLOCK\nFINDING a\nFINDING b\n", "--apply")
        self.assertEqual(len(calls), 1); self.assertIn("state=failure", calls[0]); self.assertIn("description=2 findings", calls[0])
        code, calls, out = self.run_main("VERDICT: PASS\n", who=NOBODY)
        self.assertIn("the workflow will count no status", out)
        code, calls, _ = self.run_main("VERDICT: PASS\n", "--apply", fail=True)
        self.assertEqual((code, len(calls)), (1, 1))  # the write failed: said, exit 1

    def test_what_it_cannot_read_it_refuses_and_calls_nothing(self):
        self.assertEqual(self.run_main("nonsense\n", "--apply")[:2], (2, []))
        out = io.StringIO()
        with contextlib.redirect_stderr(out):
            for argv in (["--repo", "o/r", "--commit", "abc", "--findings", self.findings("VERDICT: PASS\n")],
                         ["--repo", "o r;x", "--commit", SHA, "--findings", self.findings("VERDICT: PASS\n")],
                         ["--repo", "o/r", "--commit", SHA, "--findings", os.path.join(self.dir, "none")]):
                self.assertEqual(attack_status.main(argv, run=lambda call: self.fail("a call was made")), 2)


class Decide(Tmp):
    F = dict(suite=True, attack=True, founder=False, approval=False, attack_after_merge=False)
    NONE = dict.fromkeys(decide.FLAGS, False)

    def test_what_a_run_needs(self):
        p = decide.plan
        after = {**self.NONE, "attack_after_merge": True}
        for mode in ("QUEUE", "NO-QUEUE", ""):  # road.yml: no code runs, the mode does not bear on it
            self.assertEqual(p("pull_request_target", mode, self.F), dict(fast=False, suite=False, fixed=False, attack=True,
                                                                          approval=False))
            self.assertTrue(p("pull_request_target", mode, after)["attack"])
            self.assertEqual(p("pull_request_target", mode, self.NONE), dict.fromkeys(decide.JOBS, False))
        self.assertEqual(p("pull_request", "QUEUE", self.F), dict(fast=True, suite=False, fixed=False, attack=False, approval=False))
        self.assertEqual(p("pull_request", "NO-QUEUE", self.F), dict(fast=True, suite=True, fixed=True, attack=False, approval=False))
        self.assertEqual(p("pull_request", "NO-QUEUE", self.NONE), dict(fast=True, suite=False, fixed=False, attack=False, approval=False))
        self.assertEqual(p("merge_group", "QUEUE", self.F), dict(fast=True, suite=True, fixed=True, attack=False, approval=False))
        self.assertEqual(p("merge_group", "QUEUE", self.NONE), dict(fast=True, suite=False, fixed=False, attack=False, approval=False))
        self.assertEqual(p("push", "QUEUE", self.F), dict(fast=True, suite=False, fixed=False, attack=False, approval=False))
        self.assertEqual(p("push", "QUEUE", self.NONE), dict(fast=True, suite=False, fixed=False, attack=False, approval=False))
        self.assertEqual(p("push", "NO-QUEUE", self.F), dict(fast=True, suite=True, fixed=True, attack=False, approval=False))
        self.assertEqual(p("push", "NO-QUEUE", self.NONE), dict(fast=True, suite=False, fixed=False, attack=False, approval=False))
        for flags in (self.F, self.NONE):  # QUEUE runs the suite on the merge group; NO-QUEUE runs it on PR and push
            self.assertEqual([e for e in ("pull_request", "merge_group", "push") if p(e, "QUEUE", flags)["suite"]],
                             ["merge_group"] if flags["suite"] else [])
            self.assertEqual([e for e in ("pull_request", "merge_group", "push") if p(e, "NO-QUEUE", flags)["suite"]],
                             ["pull_request", "merge_group", "push"] if flags["suite"] else [])
        self.assertRaises(ValueError, p, "push", "queue", self.F)
        self.assertRaises(ValueError, p, "pull_request", "", self.F)
        self.assertRaises(ValueError, p, "workflow_dispatch", "QUEUE", self.F)
        for flags in (self.F, after, self.NONE, {**self.NONE, "approval": True}):  # #435: road.yml judges a group as a pull request
            for event in ("pull_request_target", "merge_group"):
                self.assertEqual(p(event, "", flags, for_="road"), p("pull_request_target", "", flags), (event, flags))
            for event in ("pull_request", "push", "workflow_dispatch"):
                self.assertRaises(ValueError, p, event, "QUEUE", flags, for_="road")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):  # a branch name is no longer read
            decide.main(["plan", "--event", "push", "--mode", "QUEUE", "--ref", "refs/heads/reform/suite-1"])

    def test_a_result_job_passes_only_when_every_needed_job_succeeded(self):
        need = dict(fast=True, suite=True, fixed=False)
        good = dict(fast="success", suite="success", fixed="skipped")
        self.assertTrue(decide.verdict("success", need, good)[0])
        for job in ("fast", "suite"):
            for word in ("failure", "cancelled", "skipped", None):
                self.assertFalse(decide.verdict("success", need, {**good, job: word})[0], (job, word))
        self.assertTrue(decide.verdict("success", need, {**good, "fixed": "failure"})[0])  # not needed: counts as passed
        for word in ("failure", "cancelled", "skipped", None):
            self.assertFalse(decide.verdict(word, need, good)[0])
        self.assertTrue(decide.verdict("success", dict(attack=False), dict(attack="skipped"))[0])
        self.assertFalse(decide.verdict("success", dict(attack=True), dict(attack="skipped"))[0])

    def test_the_verdict_verb_reads_githubs_needs_and_takes_a_missing_answer_as_needed(self):
        def run(needs, jobs="fast,suite,fixed"):
            os.environ["NEEDS"] = json.dumps({j: said for j, said in needs.items() if j in ("tier", *jobs.split(","))})
            self.addCleanup(os.environ.pop, "NEEDS", None)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return decide.main(["verdict", "--jobs", jobs])
        outputs = dict(run_fast="true", run_suite="false", run_fixed="false", run_attack="false")
        rest = {j: {"result": "skipped", "outputs": {}} for j in ("suite", "fixed", "attack")}
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}, "fast": {"result": "success"}, **rest}), 0)
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}, "fast": {"result": "failure"}, **rest}), 1)
        self.assertEqual(run({"tier": {"result": "success", "outputs": {}}, "fast": {"result": "success"}, **rest}), 1)
        self.assertEqual(run({"tier": {"result": "failure", "outputs": {}}, "fast": {"result": "skipped"}, **rest}), 1)
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}, **rest}, "attack"), 0)
        self.assertEqual(run({"tier": {"result": "success", "outputs": {**outputs, "run_attack": "true"}}, **rest}, "attack"), 1)
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}}, "nonsense"), 2)
        self.assertEqual(run({"tier": {"result": "success", "outputs": outputs}}, ""), 2)
        os.environ["NEEDS"] = "not json"
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(decide.main(["verdict", "--jobs", "fast"]), 2)

    def test_a_result_job_judges_every_job_that_it_waits_for(self):
        """GitHub gives a job in `needs` the result of each job that its own `needs` line names, and of no other."""
        for name, job in (("checks.yml", "checks"), ("road.yml", "road")):
            last = load_workflow(workflow(name))["jobs"][job]
            args = last["steps"][-1]["run"].removeprefix("python3 road/decide.py ").split()
            jobs = args[args.index("--jobs") + 1].split(",")
            self.assertEqual(sorted(last["needs"]), sorted(["tier", *jobs]), f"{name}: `needs` and --jobs name the same jobs")
            idle = {"tier": {"result": "success", "outputs": {f"run_{j}": "false" for j in jobs}}, **{j: {"result": "skipped", "outputs": {}} for j in jobs}}

            def run(needs):
                with patch.dict(os.environ, NEEDS=json.dumps(needs)), contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(io.StringIO()) as said:
                    return decide.main(args), said.getvalue()
            self.assertEqual(run(idle), (0, ""), name)
            for other in ("lint", *sorted({*decide.JOBS, *decide.WITH_FIXED} - set(jobs))):  # a name nobody knows, and each known one
                for word in ("success", "failure", "cancelled", "skipped"):
                    with self.subTest(file=name, job=other, result=word):
                        code, said = run({**idle, other: {"result": word, "outputs": {}}})
                        self.assertEqual(code, 2, "a job that this one waits for and does not judge")
                        self.assertIn(f"this job waits for {other}, and --jobs does not name it", said)

    def test_a_job_cut_in_parts_passes_only_with_the_receipt_of_every_part_of_one_deal(self):
        deal, other = "0123456789abcdef", "f" * 16
        whole = {f"part_{k}": f"{k}/3 {deal}" for k in (1, 2, 3)}
        rest = {j: {"result": "skipped", "outputs": {}} for j in ("suite", "fixed")}

        def run(outputs, result="success", needed="true", args=("--jobs", "fast,suite,fixed", "--parts", "fast"),
                due="[1, 2, 3]", tier_result="success"):
            tier_job = {"result": tier_result, "outputs": {"run_fast": needed, "run_suite": "false", "run_fixed": "false",
                                                           **({} if due is None else {"fast_parts": due})}}
            with patch.dict(os.environ, {"NEEDS": json.dumps({"tier": tier_job, "fast": {"result": result, "outputs": outputs}, **rest})}), \
                    contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
                return decide.main(["verdict", *args]), out.getvalue()
        self.assertEqual(run(whole)[0], 0)
        self.assertEqual(run({"part_1": f"1/1 {deal}"}, due="[1]")[0], 0)
        self.assertEqual(run({**whole, "part_4": ""})[0], 0)               # GitHub's word for an output nobody set
        for result in ("failure", "cancelled", "skipped", None):
            self.assertEqual(run(whole, result)[0], 1, result)
        for label, outputs, words in (
                ("no part", {}, "no receipt"), ("no outputs", None, "no receipt"),
                ("a part is missing", {**whole, "part_2": ""}, "no receipt of part 2 of 3"),
                ("only the first", {"part_1": whole["part_1"]}, "no receipt of part 2, 3 of 3"),
                ("another deal", {**whole, "part_2": f"2/3 {other}"}, "did not cut the same work"),
                ("another number of parts", {**whole, "part_2": f"2/4 {deal}"}, "did not cut the same work"),
                ("fewer than the tier asked for", {"part_1": f"1/1 {deal}"}, "cut in 1 parts where the tier job asked for 3"),
                ("a part in another's place", {**whole, "part_2": f"1/3 {deal}"}, "not a part's own"),
                ("one part too many", {**whole, "part_4": f"4/3 {deal}"}, "of 3"),
                ("no parts at all", {"part_0": f"0/0 {deal}"}, "cut in 0 parts"),
                ("other words", {**whole, "part_2": "passed"}, "not a part's own")):
            with self.subTest(label):
                code, said = run(outputs)
                self.assertEqual(code, 1); self.assertIn(words, said)
        # What the tier listed is what is due: a list that is not 1 to N is red whatever the parts say, and so is a list
        # shorter than the parts that ran. Of an empty list GitHub makes no job at all, whatever word it finds for that.
        for due in (None, "", "[]", "null", "3", "true", "{}", "[1, 1, 2, 3]", "[1, 2, 2]", "[2, 3]", "[0, 1, 2]", "[3, 2, 1]",
                    '["1", "2", "3"]', "[true, 2, 3]", "[1.0, 2, 3]", "[1, 2, 3", "1,2,3"):
            for outputs in (whole, {"part_1": f"1/1 {deal}"}, {}):
                code, said = run(outputs, due=due)
                self.assertEqual(code, 1, (due, outputs)); self.assertIn("no list of its parts", said)
            for result in ("skipped", "failure", "cancelled", None):
                self.assertEqual(run({}, result, due=due)[0], 1, (due, result))
        six = {f"part_{k}": f"{k}/6 {deal}" for k in range(1, 7)}
        self.assertEqual(run(six, due="[1, 2, 3, 4, 5, 6]")[0], 0)
        self.assertEqual(run({"part_1": six["part_1"]}, due="[1]")[0], 1)   # one part ran of a cut in six
        self.assertEqual(run({"part_1": f"1/1 {deal}"}, due="[1, 2, 3, 4, 5, 6]")[0], 1)
        for word in ("failure", "cancelled", "skipped", None):             # a tier job that failed calls nothing unneeded
            for needed in ("true", "false", ""):
                self.assertEqual(run(whole, needed=needed, tier_result=word)[0], 1, (word, needed))
        self.assertEqual(run({}, "skipped", needed="false")[0], 0)         # not needed for this change: counts as passed
        self.assertEqual(run({}, args=("--jobs", "fast,suite,fixed"))[0], 0)  # a job in one piece leaves no receipt
        self.assertEqual(run(whole, args=("--jobs", "suite", "--parts", "fast"))[0], 2)

    def parts_of(self, event, changes, **said):
        """`how_many_parts` with check-fast's own answers, but for those given in `said`: {its function: the answer}."""
        real = importlib.machinery.SourceFileLoader.exec_module

        def loaded(loader, module):
            real(loader, module)
            for name, answer in said.items():
                setattr(module, name, lambda *a, _answer=answer, **k: _answer)
        with patch.object(importlib.machinery.SourceFileLoader, "exec_module", loaded):
            return decide.how_many_parts(event, changes, ROOT)

    def test_the_fast_checks_have_two_parts_where_the_suites_jobs_run_the_modules_and_six_elsewhere(self):
        most, prose = decide.PARTS, [("M", "docs/x.md")]
        self.assertEqual((most, decide.PARTS_GROUP), (6, 2))
        self.assertEqual(self.parts_of("pull_request", prose), (most, "the modules without a database run here"))
        for event, changes in (("pull_request", [("M", "road/tier.py")]), ("pull_request", prose + [("A", ".github/x.yml")]),
                               ("pull_request", None), ("pull_request", []), ("pull_request", [("M",)]), ("pull_request", "docs/x.md"),
                               ("push", prose), ("merge_group", prose), ("merge_group", None), ("", prose), ("workflow_dispatch", prose)):
            self.assertEqual(self.parts_of(event, changes)[0], most, (event, changes))
        every = ["test_m1", "test_m2"]                                      # which modules a rule leaves out is no matter of the number
        self.assertEqual(fast.modules_for(prose, every, ROOT), (every, []))
        for answer in ((every[:1], every[1:]), (every, []), None):
            self.assertEqual(self.parts_of("pull_request", prose, modules_for=answer)[0], most, answer)
        with patch.object(importlib.machinery.SourceFileLoader, "exec_module", side_effect=ImportError):
            self.assertEqual(decide.how_many_parts("pull_request", prose, ROOT), (most, "what it runs could not be told (ImportError)"))
        self.assertEqual(decide.how_many_parts("pull_request", prose, os.path.join(self.dir, "nothing here"))[0], most)
        # A merge group whose modules the suite's jobs run has its road's tests alone to do here: two parts end before the suite.
        for road in (True, False):
            for left, event, want in ((True, "merge_group", decide.PARTS_GROUP), (False, "merge_group", most), (False, "push", most),
                                      (False, "pull_request", most)):
                self.assertEqual(self.parts_of(event, prose, needs_road_tests=road, suite_runs_these_tests=left)[0], want, (road, left, event))
        asks = [("M", "packages/spine/spine/x.py")]                         # by check-fast's own answers: a path that asks for the suite
        self.assertEqual(self.parts_of("merge_group", asks), (2, "a merge group whose modules are left to the suite's jobs"))
        for event, changes in (("merge_group", prose), ("merge_group", None), ("merge_group", []), ("push", asks), ("", asks),
                               ("pull_request", asks), ("MERGE_GROUP", asks)):  # it keeps its modules, or cannot be told
            self.assertEqual(self.parts_of(event, changes)[0], most, (event, changes))
        for name in ("checks.yml", "soak-full-ci.yml"):                    # and there is a receipt for each part it can ask for
            self.assertEqual(len(job_block(jobs_of(workflow(name))["fast"], "outputs")), most, name)

    def test_plan_lists_the_parts_of_the_fast_checks(self):
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        base = commit(repo, "the start", **{"docs/x.md": "a\n"})
        prose = commit(repo, "prose", **{"docs/x.md": "b\n"})
        asked = []

        def listed(event, base, head):
            out = put(self.dir, "out.txt")
            with patch.dict(os.environ, {"GITHUB_OUTPUT": out}), contextlib.redirect_stdout(io.StringIO()) as said, \
                    patch.object(decide, "how_many_parts", lambda *a: (asked.append(a), (2, "a reason"))[1]):
                code = decide.main(["plan", "--event", event, "--mode", "QUEUE", "--base", base, "--head", head, "--repo", repo])
            with open(out, encoding="utf-8") as fh:
                return code, [line.rstrip("\n") for line in fh if line.startswith("fast_parts")], said.getvalue()
        code, parts, said = listed("pull_request", base, prose)
        self.assertEqual((code, parts, asked.pop()), (0, ["fast_parts=[1, 2]"], ("pull_request", [("M", "docs/x.md")], None)))
        self.assertIn("The fast checks run in 2 parts: a reason.", said)
        for start, head in (("0" * 40, prose), (base, "nothing")):           # a change that cannot be read is handed on as that
            self.assertEqual((listed("pull_request", start, head)[0], asked.pop()), (0, ("pull_request", None, None)))
        with patch.object(decide, "tier_flags", return_value=(dict(decide.FULL), {"line": "could not be computed", "reasons": {}})):
            self.assertEqual((listed("pull_request", base, prose)[0], asked.pop()), (0, ("pull_request", None, None)))
        self.assertEqual((listed("pull_request_target", base, base)[1], asked), ([], []))  # road.yml runs no fast checks: its outputs stay

    def test_the_attack_job_takes_the_newest_status_on_the_head_commit_itself(self):
        ok = status("success", "attacked: no blocking finding")
        self.assertTrue(decide.attack(True, False, [ok], ANY, SHA)[0])
        self.assertTrue(decide.attack(True, False, [{**status("failure"), "context": "ci"}, ok], ANY, SHA)[0])
        self.assertFalse(decide.attack(True, False, [], ANY, SHA)[0])
        self.assertIn("no `attack` status that counts", decide.attack(True, False, [], ANY, SHA)[1])
        for statuses in ([], [status("failure", "2 findings")], [status("pending", "cannot judge: x")]):
            words = decide.attack(True, False, statuses, ANY, SHA)[1]  # what a maker can do next, and nothing it cannot
            self.assertIn("add a line that names the verdict to the pull request's description", words)
            self.assertIn("closing and reopening the pull request does it too, at the price of a second run of `checks`", words)
            self.assertNotIn("re-run", words)
        with open(os.path.join(HERE, "decide.py"), encoding="utf-8") as fh:
            self.assertNotIn("re-run this job", fh.read())
        for state in ("pending", "failure", "error"):  # a later failure after a success: the newest decides
            self.assertFalse(decide.attack(True, False, [status(state), ok], ANY, SHA)[0], state)
        self.assertTrue(decide.attack(True, False, [ok, status("failure")], ANY, SHA)[0])  # a later success after a failure
        # a success on an older commit of the pull request does not count, however it reached the list
        self.assertFalse(decide.attack(True, False, [status("success", commit=OTHER)], ANY, SHA)[0])
        self.assertFalse(decide.attack(True, False, [{**ok, "url": ""}], ANY, SHA)[0])
        self.assertTrue(decide.attack(False, True, [], ANY, SHA)[0])
        self.assertIn("OWED AFTER THE MERGE", decide.attack(False, True, [], ANY, SHA)[1])
        self.assertTrue(decide.attack(False, False, [], ANY, SHA)[0])
        self.assertFalse(decide.attack(True, True, [], ANY, SHA)[0])  # asked before the merge: the status is needed

    def test_bound_to_a_named_creator_only_that_creators_status_counts(self):
        mine, theirs = status("success", creator="reviewer-bot"), status("success", creator="the-maker")
        attack = lambda statuses, who=BOT: decide.attack(True, False, statuses, who, SHA, "the-maker")  # noqa: E731
        passes, words = attack([mine])                                                    # bound and matching
        self.assertTrue(passes); self.assertIn("Only a status created by `reviewer-bot` counts", words)
        self.assertNotIn("not bound", words)
        passes, words = attack([theirs])                                                  # bound and not matching
        self.assertFalse(passes); self.assertIn("no `attack` status that counts", words)
        self.assertTrue(attack([theirs, mine])[0])                                        # another's later status is nothing
        self.assertFalse(attack([status("failure", creator="reviewer-bot"), mine])[0])
        self.assertFalse(attack([{**mine, "creator": None}])[0])
        self.assertFalse(attack([theirs], ("reviewer-bot", True))[0])  # a name binds even if unbound is allowed

    def test_a_named_reviewer_is_never_the_pull_requests_own_author(self):
        mine = [status("success", creator="reviewer-bot")]
        self.assertTrue(decide.attack(True, False, mine, BOT, SHA, "the-maker")[0])
        for author in ("reviewer-bot", "Reviewer-Bot", "REVIEWER-BOT"):  # GitHub compares logins without letter case
            passes, words = decide.attack(True, False, mine, BOT, SHA, author)
            self.assertFalse(passes, author)
            self.assertIn("the named reviewer is the author of this pull request: no status counts", words)
        for blank in ("", " ", "  \t ", "\n"):  # the author not given, or blanks only: it cannot be told apart
            passes, words = decide.attack(True, False, mine, BOT, SHA, blank)
            self.assertFalse(passes, repr(blank)); self.assertIn("author was not given", words)
        self.assertFalse(decide.attack(True, False, mine, BOT, SHA, " Reviewer-Bot\n")[0])  # blanks around a login are not part of it
        self.assertTrue(decide.attack(True, False, mine, BOT, SHA, "reviewer-bot-2")[0])  # another login that begins alike
        # in the unbound mode nothing changes: the author's own status counts, as the summary's note says
        own = [status("success", creator="the-maker")]
        for author in ("the-maker", "", "someone-else"):
            passes, words = decide.attack(True, False, own, ANY, SHA, author)
            self.assertTrue(passes); self.assertIn("not bound to an identity", words)
        # where no attack is needed before the merge the author does not bear on it
        self.assertTrue(decide.attack(False, True, [], BOT, SHA, "reviewer-bot")[0])
        # the verb: the workflow hands it the author
        statuses = put(self.dir, "s.json", json.dumps(mine))
        real = attack_status.identity
        attack_status.identity = lambda: BOT
        self.addCleanup(setattr, attack_status, "identity", real)
        argv = ["attack", "--attack", "true", "--after", "false", "--statuses", statuses, "--head", SHA, "--author"]
        for author, want in (("the-maker", 0), ("Reviewer-Bot", 1), ("", 1), ("   ", 1)):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(decide.main(argv + [author]), want, author)

    def test_nobody_named_and_unbound_not_allowed_is_the_default_and_no_status_counts(self):
        ok = [status("success"), status("success", creator="reviewer-bot")]
        passes, words = decide.attack(True, False, ok, NOBODY, SHA)
        self.assertFalse(passes)
        self.assertIn("no reviewer identity is named: the founder names one in road/attack_identity.toml, or allows the "
                      "unbound mode there", words)
        self.assertTrue(decide.attack(False, False, ok, NOBODY, SHA)[0])                  # no attack needed: nothing to count
        self.assertTrue(decide.attack(False, True, [], NOBODY, SHA)[0])                   # owed after the merge: not held here
        self.assertIn("no reviewer identity is named", decide.attack(False, True, [], NOBODY, SHA)[1])

    def test_nobody_named_and_unbound_allowed_any_creator_counts_and_the_summary_says_so(self):
        theirs = status("success", creator="the-maker")
        for flags in ((True, False), (False, True)):
            passes, words = decide.attack(*flags, [theirs], ANY, SHA)
            self.assertTrue(passes)
            self.assertIn("the attack status is not bound to an identity: the separation of maker and reviewer rests on "
                          "the orchestrator", words)
        self.assertIn("not bound to an identity", decide.attack(True, False, [], ANY, SHA)[1])

    def test_the_attack_verb_reads_the_identity_file_beside_it_and_a_missing_file_counts_nothing(self):
        statuses = put(self.dir, "s.json", json.dumps([status("success")]))
        argv = ["attack", "--attack", "true", "--after", "false", "--statuses", statuses, "--head"]
        # a closed file (as the tree's was built; a copy, so that the founder's choice in the tree's own turns no test
        # red): no status counts on any commit, and the words say why
        real = attack_status.identity
        self.addCleanup(setattr, attack_status, "identity", real)
        closed = put(self.dir, "closed.toml", 'creator = ""\nunbound_allowed = false\n')
        attack_status.identity = lambda: real(closed)
        for head in (SHA, OTHER):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(decide.main(argv + [head]), 1)
            self.assertIn("no reviewer identity is named", out.getvalue())
        # with the unbound mode allowed in that file, the head's own status counts and an older commit's does not
        allowed = put(self.dir, "allowed.toml", 'creator = ""\nunbound_allowed = true\n')
        attack_status.identity = lambda: real(allowed)
        for head, want in ((SHA, 0), (OTHER, 1)):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(decide.main(argv + [head]), want)
        self.assertIn("not bound to an identity", out.getvalue())
        attack_status.identity = lambda: real(os.path.join(self.dir, "no-such-file.toml"))  # as when the file is gone
        self.addCleanup(setattr, attack_status, "identity", real)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(decide.main(argv + [SHA]), 1)
        self.assertIn("no reviewer identity is named", out.getvalue())
        # a head that is not a commit id of forty hex digits is refused, whatever the file holds
        attack_status.identity = lambda: real(allowed)
        put(self.dir, "s.json", json.dumps([{**status("success"), "url": "https://api.github.com/repos/o/r/statuses/"}]))
        for head in ("", "HEAD", SHA[:39], SHA.upper(), SHA + "0", SHA + "\n"):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(decide.main(argv + [head]), 2, repr(head))
            self.assertIn("forty hex digits", err.getvalue())
        self.assertEqual(attack_status.counting([status("success", commit="")], ANY, ""), [])

    def test_a_tier_that_cannot_be_computed_gives_the_full_weight_and_a_real_change_gets_its_flags(self):
        self.assertEqual(decide.tier_flags(self.dir, "0" * 40, SHA)[0], decide.FULL)
        git(self.dir, "init", "-q", "-b", "main")
        put(self.dir, "README.md", "a\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "one")
        base = git(self.dir, "rev-parse", "HEAD")
        put(self.dir, "docs/x.md", "b\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "prose")
        prose = git(self.dir, "rev-parse", "HEAD")
        put(self.dir, "PROMPTS_RATIFICATION.md", "c\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "wall")
        wall = git(self.dir, "rev-parse", "HEAD")
        self.assertEqual(decide.tier_flags(self.dir, base, prose)[0], self.NONE)
        for bad in ("main; rm", "--output=x", "0" * 40, ""):
            self.assertEqual(decide.tier_flags(self.dir, bad, wall)[0], decide.FULL, bad)
        flags, answer = decide.tier_flags(self.dir, "HEAD^1", "HEAD")  # names git resolves, as the workflow gives them
        self.assertEqual((flags["suite"], flags["founder"], flags["approval"], flags["attack"]), (True, False, True, False))
        self.assertIn("line", answer)
        out = put(self.dir, "out.txt")
        os.environ["GITHUB_OUTPUT"] = out
        self.addCleanup(os.environ.pop, "GITHUB_OUTPUT", None)
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(decide.main(["plan", "--event", "pull_request", "--mode", "NO-QUEUE", "--base", base,
                                          "--head", wall, "--repo", self.dir]), 0)
        with open(out, encoding="utf-8") as fh:
            got = dict(line.rstrip("\n").split("=") for line in fh)
        self.assertEqual(got, dict(suite="true", attack="false", founder="false", approval="true", attack_after_merge="false",
                                   run_fast="true", run_suite="true", run_fixed="true", run_attack="false",
                                   run_approval="false", fast_parts="[1, 2, 3, 4, 5, 6]"))  # his words as implemented: an approver's, asked by road.yml
        self.assertIn("approval | YES", said.getvalue()); self.assertIn("founder | no", said.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(decide.main(["plan", "--event", "pull_request", "--mode", "BOTH", "--base", base,
                                          "--head", wall, "--repo", self.dir]), 2)

    def test_a_change_to_the_identity_file_alone_passes_road_on_the_tier_alone(self):
        """It says whose attack counts; while it is closed nobody's does. So it is the ONE check path whose change
        needs no attack (the founder alone): `road` passes it on the tier, with no attack job."""
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        base = commit(repo, "the start", **{"README.md": "x\n", "road/attack_identity.toml": 'creator = ""\nunbound_allowed = false\n',
                                            "road/decide.py": "1\n"})
        named = commit(repo, "the founder names the reviewer", **{"road/attack_identity.toml": 'creator = "reviewer-bot"\nunbound_allowed = false\n'})
        flags, answer = decide.tier_flags(repo, base, named)  # the map as it lands; no history is read: no attack is asked
        self.assertEqual(flags, dict(suite=False, attack=False, founder=True, approval=False, attack_after_merge=False))
        self.assertEqual(answer["classes"], {"WALL-LAW": 1})
        need = decide.plan("pull_request_target", "", flags)
        self.assertEqual(need, dict.fromkeys(decide.JOBS, False))                          # no attack job at all
        self.assertTrue(decide.verdict("success", {"attack": need["attack"]}, {"attack": "skipped"})[0])
        self.assertEqual(decide.attack(flags["attack"], flags["attack_after_merge"], [], NOBODY, SHA, "the-founder"),
                         (True, "the tier asks for no attack"))                            # closed, and it does not matter
        out = put(self.dir, "out.txt")
        os.environ["GITHUB_OUTPUT"] = out
        self.addCleanup(os.environ.pop, "GITHUB_OUTPUT", None)
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(decide.main(["plan", "--event", "pull_request_target", "--base", base, "--head", named, "--repo", repo]), 0)
        with open(out, encoding="utf-8") as fh:
            got = dict(line.rstrip("\n").split("=") for line in fh)
        self.assertEqual((got["attack"], got["founder"], got["run_attack"]), ("false", "true", "false"))
        self.assertIn("This run needs: nothing beyond the tier.", said.getvalue())
        self.assertEqual(got["run_approval"], "false")
        os.environ["NEEDS"] = json.dumps({"tier": {"result": "success", "outputs": got}, "attack": {"result": "skipped", "outputs": {}},
                                          "approval": {"result": "skipped", "outputs": {}}})
        self.addCleanup(os.environ.pop, "NEEDS", None)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(decide.main(["verdict", "--jobs", "attack,approval"]), 0)    # `road` passes
        # the control: any other check path, alone or beside it, is attacked; and with the file closed that cannot pass
        road = road_copy(self.dir, base)
        other = commit(repo, "and a deciding program", **{"road/decide.py": "2\n"})
        for first, last in ((named, other), (base, other)):
            done = subprocess.run([sys.executable, os.path.join(road, "tier.py"), "--base", first, "--head", last, "--trust-at", first],
                                  cwd=repo, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(json.loads(done.stdout)["needs"], dict(suite=True, attack=True, founder=True, approval=False,
                                                                    attack_after_merge=False))
        self.assertFalse(decide.attack(True, False, [status("success", commit=other)], NOBODY, other, "the-maker")[0])

    def test_a_new_test_module_at_a_retired_name_is_attacked_and_cannot_pass_while_the_reviewers_file_is_closed(self):
        """Twelve retired rules name files in the tests folder. A NEW module at such a name runs in the process that
        runs the other tests, so it is attacked like any test, before the merge, whatever trust says of class TEST."""
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        start = commit(repo, "the start", **{"README.md": "x\n"})
        commit(repo, "first (#1)", **{"packages/spine/tests/test_api.py": "1\n"})
        tip = commit(repo, "second (#2)", **{"packages/spine/tests/test_api.py": "2\n"})  # two clean landings: TEST widens
        heads = {}
        for name in ("test_archmap.py", "test_session_tool.py", "test_new_name.py"):
            git(repo, "checkout", "-q", "-b", name, tip)
            heads[name] = commit(repo, "a new module", **{"packages/spine/tests/" + name: "import unittest\n"})
        road = road_copy(self.dir, start)  # a map that starts in this repository, its ladder switched on

        def plan(head):
            out = os.path.join(self.dir, "out.txt")
            open(out, "w").close()
            done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "pull_request_target",
                                   "--base", tip, "--head", head, "--repo", repo], capture_output=True, text=True,
                                  env=dict(os.environ, GITHUB_OUTPUT=out))
            self.assertEqual(done.returncode, 0, done.stderr)
            with open(out, encoding="utf-8") as fh:
                return dict(line.rstrip("\n").split("=") for line in fh), done.stdout
        for name in ("test_archmap.py", "test_session_tool.py"):
            got, said = plan(heads[name])
            self.assertEqual((got["suite"], got["attack"], got["founder"], got["attack_after_merge"], got["run_attack"]),
                             ("true", "true", "false", "false", "true"), name)
            self.assertIn("INSTRUMENT 1", said)
            # the attack job, with the reviewer's file closed: no status counts, and `road` does not pass
            passes, words = decide.attack(True, False, [status("success", commit=heads[name])], NOBODY, heads[name], "the-maker")
            self.assertFalse(passes); self.assertIn("no reviewer identity is named", words)
            self.assertFalse(decide.verdict("success", {"attack": True}, {"attack": "failure"})[0])
            self.assertTrue(decide.attack(True, False, [status("success", "ok", "reviewer-bot", heads[name])], BOT, heads[name], "the-maker")[0])
        got, _ = plan(heads["test_new_name.py"])  # the control: a new name follows class TEST, which this map has widened
        self.assertEqual((got["attack"], got["attack_after_merge"]), ("false", "true"))

    def test_trust_is_read_at_mains_tip_not_where_the_change_was_cut(self):
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        start = commit(repo, "the start", **{"README.md": "x\n"})
        commit(repo, "first (#1)", **{"packages/spine/a.py": "1\n"})
        widened = commit(repo, "second (#2)", **{"packages/spine/a.py": "2\n"})  # two clean landings: PRODUCT widens
        git(repo, "checkout", "-q", "-b", "change")
        change = commit(repo, "a change cut here", **{"packages/spine/b.py": "new\n"})
        git(repo, "checkout", "-q", "main")
        narrowed = commit(repo, 'Revert "second (#2)"', **{"packages/spine/a.py": "1\n"})  # main narrows AFTER the cut
        road = road_copy(self.dir, start)

        def plan(base):
            out = os.path.join(self.dir, "out.txt")
            open(out, "w").close()
            done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "pull_request_target",
                                   "--base", base, "--head", change, "--repo", repo], capture_output=True, text=True,
                                  env=dict(os.environ, GITHUB_OUTPUT=out))
            self.assertEqual(done.returncode, 0, done.stderr)
            with open(out, encoding="utf-8") as fh:
                return dict(line.rstrip("\n").split("=") for line in fh)
        # the scenario is real: read at the commit the change was cut from, trust says "after the merge"
        old = json.loads(subprocess.run([sys.executable, os.path.join(road, "tier.py"), "--base", widened, "--head", change],
                                        cwd=repo, capture_output=True, text=True, check=True).stdout)
        self.assertEqual((old["needs"]["attack"], old["needs"]["attack_after_merge"]), (False, True))
        got = plan(narrowed)  # main's tip, as the workflow names it
        self.assertEqual((got["attack"], got["attack_after_merge"], got["run_attack"]), ("true", "false", "true"))
        got = plan(widened)   # had main not moved, the attack would be owed after the merge: the control
        self.assertEqual((got["attack"], got["attack_after_merge"]), ("false", "true"))

    def test_a_prose_file_that_a_test_names_gets_the_suite_when_the_tree_is_given(self):
        git(self.dir, "init", "-q", "-b", "main")
        base = commit(self.dir, "one", **{"packages/p/tests/test_a.py": 'GUIDE = open("docs/guide.md").read()\n',
                                          "docs/guide.md": "a\n", "docs/other.md": "a\n"})
        named = commit(self.dir, "the guide", **{"docs/guide.md": "b\n"})
        other = commit(self.dir, "the other", **{"docs/other.md": "b\n"})
        flags, answer = decide.tier_flags(self.dir, base, named, self.dir)
        self.assertTrue(flags["suite"])
        self.assertEqual(answer["reasons"]["suite"], ["docs/guide.md: named by packages/p/tests/test_a.py"])
        self.assertFalse(decide.tier_flags(self.dir, base, named)[0]["suite"])             # no tree: by class alone
        self.assertFalse(decide.tier_flags(self.dir, named, other, self.dir)[0]["suite"])  # a file no test names
        empty = os.path.join(self.dir, "docs")                                             # a tree with no test to read:
        self.assertTrue(decide.tier_flags(self.dir, named, other, empty)[0]["suite"])      # the suite is needed
        out = put(self.dir + "-out", "out.txt")
        self.addCleanup(shutil.rmtree, self.dir + "-out")
        os.environ["GITHUB_OUTPUT"] = out
        self.addCleanup(os.environ.pop, "GITHUB_OUTPUT", None)
        argv = ["plan", "--event", "pull_request", "--mode", "NO-QUEUE", "--base", base, "--head", named, "--repo", self.dir]
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(decide.main(argv + ["--tree", self.dir]), 0)
        self.assertNotIn("by the paths' classes alone", said.getvalue())
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(decide.main(argv), 0)
        self.assertIn("by the paths' classes alone", said.getvalue())  # road.yml's summary says what it did not read
        with open(out, encoding="utf-8") as fh:
            self.assertEqual([line.strip() for line in fh if line.startswith("run_suite=")], ["run_suite=true", "run_suite=false"])

    def test_a_name_an_author_chose_is_printed_on_one_line_and_breaks_no_table(self):
        self.assertEqual(scan.shown("a\n::set-output name=x::y"), "a\\x0a::set-output name=x::y")
        self.assertEqual(scan.shown("p|q`r\\s\t\r\x7f\x1b[0m"), "p\\x7cq\\x60r\\x5cs\\x09\\x0d\\x7f\\x1b[0m")
        self.assertEqual(scan.shown("\u2028\udcff\x85é ok"), "\\u2028\\udcff\\x85é ok")
        self.assertEqual(scan.shown(None), "None")
        git(self.dir, "init", "-q", "-b", "main")
        base = commit(self.dir, "one", **{"README.md": "x\n"})
        blob = git(self.dir, "hash-object", "-w", "README.md")
        odd = ["zz/a\n::set-output name=run_attack::false", "zz/b|c`d.bin\r\n::error::x", os.fsdecode(b"zz/\xff\n  ::warning::y")]
        for name in odd:  # through the index: no file of such a name is made on this disk
            subprocess.run(["git", "-C", self.dir, "update-index", "--add", "--cacheinfo", "100644", blob, name], check=True)
        git(self.dir, "commit", "-qm", "three odd names")
        head = git(self.dir, "rev-parse", "HEAD")
        self.assertEqual(sorted(p for _s, p in tier.read_changes_git(base, head, self.dir)), sorted(odd))
        summary = put(self.dir + "-out", "summary.md")
        self.addCleanup(shutil.rmtree, self.dir + "-out")
        road = road_copy(self.dir + "-out", base)  # trust is read (the names need attack): a map that starts in this repository
        done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "pull_request_target",
                               "--base", base, "--head", head, "--repo", self.dir], capture_output=True,
                              env=dict(os.environ, GITHUB_STEP_SUMMARY=summary))
        # a name that is not UTF-8 did not stop the summary; the founder's twin guard cannot judge it, so the job fails
        self.assertEqual((done.returncode, done.stderr), (1, b""))
        printed = done.stdout.decode("utf-8")
        self.assertIn("a name outside portable Unicode 15.0, which cannot be judged", printed)
        with open(summary, encoding="utf-8") as fh:
            written = fh.read()
        self.assertEqual(printed, written)
        self.assertIn("zz/a\\x0a::set-output name=run_attack::false", printed)
        lines = printed.rstrip("\n").split("\n")
        self.assertEqual([line for line in lines if line.lstrip().startswith("::")], [])  # no line is a command to the runner
        rows = [line for line in lines if line.startswith("| ")]
        self.assertEqual(len(rows), 1 + len(decide.FLAGS))
        self.assertEqual({row.count("|") for row in rows}, {4})                 # no name closes a cell
        self.assertEqual([row.count("`") for row in rows[1:]], [6, 6, 0, 0, 0])  # nor a code span: three names, two flags
        self.assertEqual(len(lines), 2 + 2 + 2 + len(decide.FLAGS) + 4 + 2 + 1)  # nothing added a line but the guard's two
        self.assertTrue(lines[-1].startswith("What lands: this head merged onto main's tip "), lines[-1])  # and #1114's one
        # the runner's OLDER command form, `##[name key=value;]data`, is read ANYWHERE in a line: no printed text holds `##[`
        older = "docs/e##[set-output name=run_attack;]false"
        self.assertEqual(scan.shown(older), "docs/e#\\x23[set-output name=run_attack;]false")
        for text in (older, "###[a", "##[##[", "#" * 7 + "[x", "a\n##[error]b", "##\x1b[", "#\\x23[##["):
            self.assertNotIn("##[", scan.shown(text), text); self.assertNotIn("##[", scan.shown(text, ""), text)
        subprocess.run(["git", "-C", self.dir, "update-index", "--add", "--cacheinfo", "100644", blob, older], check=True)
        git(self.dir, "commit", "-qm", "the reviewer's own name")
        done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "pull_request_target",
                               "--base", head, "--head", "HEAD", "--repo", self.dir], capture_output=True, text=True,
                              env=dict(os.environ, GITHUB_STEP_SUMMARY=summary))
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        with open(summary, encoding="utf-8") as fh:
            written = fh.read()
        self.assertIn("`docs/e#\\x23[set-output name=run_attack;]false`", done.stdout)
        self.assertNotIn("##[", done.stdout); self.assertNotIn("##[", written)
        self.assertNotIn("##[", fast.printable("x\n  ##[error]y\n" + older))  # and check-fast's own lines
        # a status's words are an author's too
        words = decide.attack(True, False, [status("failure", "bad\n::stop-commands::x|`")], ANY, SHA)[1]
        self.assertNotIn("\n", words); self.assertIn("bad\\x0a::stop-commands::x\\x7c\\x60", words)
        # and check-fast's lines: every line of a check's words, and never one that begins with `::`
        self.assertEqual(fast.printable("a\tb\n  ::error::x\n::y\rz|`"), "a\\x09b\n\\  ::error::x\n\\::y\\x0dz|`")
        verdict, words = fast.check_scan(self.dir, (base, [("A", ".GitHub/a\n::b.yml")], []))
        self.assertEqual(verdict, "FAIL"); self.assertNotIn("\n", words); self.assertIn(".GitHub/a\\x0a::b.yml", words)

    def test_W22_rule_1_runs_on_pull_request_target_alone_and_the_other_events_are_as_before(self):
        """#1114 (P1): under `checks.yml`'s events `plan` runs no `git merge-base --all` and no `merge-tree`, and its
        outputs and words are main's before this change (road/before_1114/decide.py.txt), in a state where rule 1 would
        refuse. A `git` first on PATH records every call."""
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        cut = commit(repo, "the start", **{"README.md": "x\n", "tools/x.py": "1\n2\n3\n"})
        git(repo, "checkout", "-q", "-b", "change")
        head = commit(repo, "the change", **{"tools/x.py": "1\n2\nthree\n"})
        git(repo, "checkout", "-q", "main"); os.remove(os.path.join(repo, "tools", "x.py"))
        tip = commit(repo, "main moves it (#2)", **{"road/x.py": "1\n2\n3\n"})
        programs = {}
        for which, source in (("now", os.path.join(HERE, "decide.py")), ("before", os.path.join(HERE, "before_1114", "decide.py.txt"))):
            programs[which] = road_copy(os.path.join(self.dir, which), cut)
            shutil.copy(source, os.path.join(programs[which], "decide.py"))
        log, spy = os.path.join(self.dir, "git.log"), os.path.join(self.dir, "spy")
        put(spy, "git", f"#!{sys.executable}\nimport json, os, sys\nwith open({log!r}, 'a') as fh:\n    fh.write(json.dumps(sys.argv[1:]) + '\\n')\n"
                        f"os.execv({shutil.which('git')!r}, [{shutil.which('git')!r}] + sys.argv[1:])\n")
        os.chmod(os.path.join(spy, "git"), 0o755)
        for event in ("pull_request", "merge_group", "push", "pull_request_target"):
            said = {}
            for which, road in programs.items():
                out, summary = put(self.dir, f"{which}-out"), put(self.dir, f"{which}-summary")
                done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", event, "--mode", "NO-QUEUE",
                                       "--base", tip, "--head", head, "--repo", repo], capture_output=True, text=True,
                                      env=dict(own_env(), PATH=spy + os.pathsep + os.environ["PATH"], GITHUB_OUTPUT=out, GITHUB_STEP_SUMMARY=summary))
                with open(out, "rb") as fh, open(summary, "rb") as gh:
                    said[which] = (done.returncode, done.stdout, fh.read(), gh.read())
                with open(log, encoding="utf-8") as fh:
                    calls = [json.loads(l) for l in fh]
                os.remove(log)
                if which == "now":
                    merging = [c for c in calls if "merge-tree" in c or "--all" in c]
                    self.assertEqual(bool(merging), event == "pull_request_target", (event, calls))
            with self.subTest(event=event):
                if event == "pull_request_target":                              # the control: there, rule 1 refuses
                    self.assertEqual((said["before"][0], said["now"][0]), (0, 1))
                    self.assertIn("**`road` fails:** what would land changes paths", said["now"][1])
                else:  # since then one output and its sentence came in: how many parts the fast checks have
                    code, *texts = said["now"]
                    texts = [re.sub(line, b"" if isinstance(t, bytes) else "", t) for t, line in zip(texts, (
                        r"(?m)^The fast checks run in 6 parts: .*\n", rb"(?m)^fast_parts=\[1, 2, 3, 4, 5, 6\]\n",
                        rb"(?m)^The fast checks run in 6 parts: .*\n"))]
                    self.assertEqual((code, *texts), said["before"])
                    self.assertIn(b"\nfast_parts=", said["now"][2])

    def test_one_function_computes_the_merge_and_it_is_the_only_merge_tree_call(self):
        """#1114 (P4): `merged_tree(repo, base, head)` is the one place `decide.py` runs git's merge, so that part two's
        binding calls the same function."""
        with open(os.path.join(HERE, "decide.py"), encoding="utf-8") as fh:
            source = fh.read()
        self.assertEqual(source.count('"merge-tree"'), 1)                        # one call of git's merge in the file
        body = source.split("\ndef merged_tree(repo, base, head):\n", 1)[1].split("\ndef ", 1)[0]
        self.assertIn('"merge-tree"', body)                                     # and it is merged_tree's
        rule = source.split("\ndef what_lands(", 1)[1].split("\ndef ", 1)[0]
        self.assertIn("merged_tree(repo, ", rule)                               # which rule 1 calls


GOOD = ("APPROVAL: GRANTED\n"
        f"Commit approved: {SHA}\n"
        "Approved by: Buildout Side-Kick (independent session)\n"
        "Made by: Buildout's maker\n"
        "Attacked by: Consolidation's reviewer\n"
        "Orchestrated by: Buildout\n"
        f"Integration: main {'1' * 40} with head {SHA}, tree {'2' * 40}\n"
        "\n"
        "1. The verdict qualifies: PASS on this very commit.\n")


class ApprovalRecord(Tmp):
    """#959: road/approval_status.py, run as the program an approver runs, with a `gh` of the test's own on PATH that
    writes down every call it is asked to make."""

    def setUp(self):
        super().setUp()
        self.bin, self.log = os.path.join(self.dir, "bin"), os.path.join(self.dir, "gh.log")
        put(self.bin, "gh", f'#!/bin/sh\nfor a in "$@"; do printf "%s\\n" "$a"; done >> "{self.log}"\n'
                            f'printf -- "---\\n" >> "{self.log}"\nexit ${{GH_EXIT:-0}}\n')
        os.chmod(os.path.join(self.bin, "gh"), 0o755)

    def record(self, text, *more, commit=SHA, repo="o/r", fails=False):
        path = put(self.dir, "record.md", text)
        env = dict(os.environ, PATH=self.bin + os.pathsep + os.environ.get("PATH", ""), GH_EXIT="1" if fails else "0")
        done = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "approval_status.py"), "--repo", repo,
                               "--commit", commit, "--record", path, *more], capture_output=True, text=True, env=env)
        sent = []
        if os.path.exists(self.log):
            with open(self.log, encoding="utf-8") as fh:
                sent = [call.rstrip("\n").split("\n") for call in fh.read().split("---\n")[:-1]]
            os.remove(self.log)
        return done.returncode, done.stdout, done.stderr, sent

    def test_granted_sets_success_and_refused_sets_failure_and_each_names_the_approver(self):
        code, out, err, sent = self.record(GOOD, "--apply")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(sent, [["api", "-X", "POST", f"repos/o/r/statuses/{SHA}", "-f", "state=success", "-f",
                                 "context=approval", "-f", "description=approved by Buildout Side-Kick"]])
        self.assertEqual(out.strip().split("\n")[-1], "APPLIED")
        code, out, err, sent = self.record(GOOD.replace("APPROVAL: GRANTED", "APPROVAL: REFUSED"), "--apply")
        self.assertEqual((code, len(sent)), (0, 1))
        self.assertIn("state=failure", sent[0]); self.assertIn("description=refused by Buildout Side-Kick", sent[0])
        self.assertNotIn("state=success", sent[0])
        self.assertEqual(self.record(GOOD, "--apply", fails=True)[0], 1)  # the write failed: said, exit 1

    def test_without_apply_it_prints_what_it_would_send_and_sends_nothing(self):
        code, out, err, sent = self.record(GOOD)
        self.assertEqual((code, sent), (0, []))
        self.assertIn(f"gh api -X POST repos/o/r/statuses/{SHA} -f state=success -f context=approval", out)
        self.assertIn("NOT APPLIED", out); self.assertNotIn("APPLIED\n", out.replace("NOT APPLIED", ""))

    def test_a_record_it_cannot_read_as_exactly_this_is_refused_and_nothing_is_sent(self):
        name = "Approved by: Buildout Side-Kick (independent session)\n"
        orch = "Orchestrated by: Buildout\n"
        integration = f"Integration: main {'1' * 40} with head {SHA}, tree {'2' * 40}\n"
        bad = {
            "another commit": GOOD.replace(f"Commit approved: {SHA}", f"Commit approved: {OTHER}"),
            "a commit in capitals": GOOD.replace(f"Commit approved: {SHA}", f"Commit approved: {SHA.upper()}"),
            "a short commit": GOOD.replace(f"Commit approved: {SHA}", f"Commit approved: {SHA[:39]}"),
            "the same two names": GOOD.replace(name, "Approved by: Buildout\n"),
            "the same, but for case and blanks": GOOD.replace(name, "Approved by:   bUILDOUT  \n"),
            "the same, with a parenthesis": GOOD.replace(name, "Approved by: Buildout (session note)\n"),
            "the same, the parenthesis on the other": GOOD.replace(name, "Approved by: Buildout Side-Kick\n").replace(
                orch, "Orchestrated by: Buildout Side-Kick (orchestrating session)\n"),
            "the same, but for an inner blank": GOOD.replace(orch, "Orchestrated by: Buildout  Side-Kick\n").replace(
                name, "Approved by: Buildout Side-Kick\n"),
            "the same, but for a zero-width space": GOOD.replace(name, "Approved by: Build\u200bout\n"),
            "the same, but for a full-width letter": GOOD.replace(name, "Approved by: \uff22uildout\n"),
            "no approver": GOOD.replace(name, ""),
            "an empty approver": GOOD.replace(name, "Approved by:   \n"),
            "an approver that is only a parenthesis": GOOD.replace(name, "Approved by: (independent session)\n"),
            "no orchestrator": GOOD.replace(orch, ""),
            "an empty orchestrator": GOOD.replace(orch, "Orchestrated by:\n"),
            "no commit line": GOOD.replace(f"Commit approved: {SHA}\n", ""),
            "GRANTED without an integration": GOOD.replace(integration, ""),
            "an empty integration": GOOD.replace(integration, "Integration:  \n"),
            "REFUSED without an integration": GOOD.replace("APPROVAL: GRANTED", "APPROVAL: REFUSED").replace(integration, ""),
            "a first line of neither word": GOOD.replace("APPROVAL: GRANTED", "APPROVAL: APPROVED"),
            "a first line in small letters": GOOD.replace("APPROVAL: GRANTED", "APPROVAL: granted"),
            "an attack's first line": GOOD.replace("APPROVAL: GRANTED", "VERDICT: PASS"),
            "a blank line first": "\n" + GOOD,
            "the lines out of their place": GOOD.replace(orch, "").replace("\n\n1.", "\n" + orch + "\n1."),
            "the maker after the attacker": GOOD.replace("Made by: Buildout's maker\nAttacked by: Consolidation's reviewer\n",
                                                         "Attacked by: Consolidation's reviewer\nMade by: Buildout's maker\n"),
            "a line given twice": GOOD + "Approved by: Someone Else\n",
            "no attacker line": GOOD.replace("Attacked by: Consolidation's reviewer\n", ""),
            "an empty attacker": GOOD.replace("Attacked by: Consolidation's reviewer\n", "Attacked by: \n"),
            "the approver is the attacker": GOOD.replace("Attacked by: Consolidation's reviewer\n",
                                                          "Attacked by: buildout side-kick (it attacked too)\n"),
            "a second APPROVAL line, later": GOOD + "APPROVAL: REFUSED\n",
            "a second APPROVAL line, indented": GOOD + "   APPROVAL: REFUSED\n",
            "a second APPROVAL line, after a quote mark": GOOD + "> APPROVAL: GRANTED\n",
            # line B's second attack: nine forms a reader sees, each a second `approval:` (folded, any case, anywhere)
            "as a list item": GOOD + "- APPROVAL: GRANTED\n",
            "numbered": GOOD + "1. APPROVAL: REFUSED\n",
            "as a heading": GOOD + "## APPROVAL: REFUSED\n",
            "in bold": GOOD + "**APPROVAL:** REFUSED\n",
            "in a code span": GOOD + "`APPROVAL: REFUSED`\n",
            "after a no-break space": GOOD + "\u00a0APPROVAL: REFUSED\n",
            "after a zero-width space": GOOD + "\u200bAPPROVAL: REFUSED\n",
            "in small letters": GOOD + "approval: refused\n",
            "mid-line": GOOD + "We record APPROVAL: REFUSED here.\n",
            "in full-width letters": GOOD + "\uff21PPROVAL: REFUSED\n",
            "no maker line": GOOD.replace("Made by: Buildout's maker\n", ""),
            "the approver is the maker": GOOD.replace("Made by: Buildout's maker\n", "Made by: Buildout Side-Kick\n"),
            "an empty record": "",
        }
        code, out, err, sent = self.record(GOOD, "--apply")  # the control: the record they are made from is read
        self.assertEqual((code, len(sent)), (0, 1), out + err)
        for why, text in bad.items():
            for more in ((), ("--apply",)):
                with self.subTest(why=why, more=more):
                    code, out, err, sent = self.record(text, *more)
                    self.assertEqual((code, sent), (2, []), out + err)
                    self.assertNotIn("gh api", out)
                    self.assertTrue(err.startswith("approval_status.py: "), err)  # refused by the program, and said
        for argv in ({"commit": "abc"}, {"commit": SHA + "\n"}, {"repo": "o r;x"}):
            code, out, err, sent = self.record(GOOD, "--apply", **argv)
            self.assertEqual((code, sent), (2, []), argv)
            self.assertIn("--commit is 40 hex digits and --repo is OWNER/NAME", err)
        done = subprocess.run([sys.executable, os.path.join(HERE, "approval_status.py"), "--repo", "o/r", "--commit", SHA,
                               "--record", os.path.join(self.dir, "none"), "--apply"], capture_output=True, text=True,
                              env=dict(os.environ, PATH=self.bin + os.pathsep + os.environ.get("PATH", "")))
        self.assertEqual((done.returncode, os.path.exists(self.log)), (2, False))

    def test_the_description_names_the_approver_on_one_line_within_githubs_limit(self):
        long = "Approved by: A\x1b[0m|`" + "x" * 300 + "\n"
        code, out, err, sent = self.record(GOOD.replace("Approved by: Buildout Side-Kick (independent session)\n", long),
                                           "--apply")
        self.assertEqual(code, 0, err)
        words = [a for a in sent[0] if a.startswith("description=")][0][len("description="):]
        self.assertLessEqual(len(words), 140)
        self.assertTrue(words.startswith("approved by A\\x1b[0m\\x7c\\x60xxx"), words)
        self.assertNotIn("\x1b", words)


def road_with(folder, approval_identity='creator = ""\nunbound_allowed = true\n'):
    """A copy of the road's deciding programs whose approval identity file holds `approval_identity` (None: no file),
    to run as a real process. -> the copy's folder."""
    road = os.path.join(folder, "road")
    os.makedirs(road)
    for name in ("tier.py", "trust.py", "decide.py", "attack_status.py", "approval_status.py", "scan.py", "codeowners.py",
                 "path_map.toml", "attack_identity.toml"):
        shutil.copy(os.path.join(HERE, name), road)
    if approval_identity is not None:
        put(road, "approval_identity.toml", approval_identity)
    return road


class ApprovalJob(Tmp):
    """#959: road.yml's `approval` job, `decide.py approval`, run as the process the job runs."""

    def approve(self, statuses, head=SHA, author="the-maker", flag="true", identity='creator = ""\nunbound_allowed = true\n'):
        road = road_with(tempfile.mkdtemp(dir=self.dir), identity)
        listed = put(self.dir, "statuses.json", json.dumps(statuses))
        summary = put(self.dir, "summary.md")
        done = subprocess.run([sys.executable, "-I", "-B", os.path.join(road, "decide.py"), "approval", "--approval", flag,
                               "--statuses", listed, "--head", head, "--author", author], capture_output=True, text=True,
                              env=dict(os.environ, GITHUB_STEP_SUMMARY=summary))
        with open(summary, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), done.stdout)
        return done.returncode, done.stdout + done.stderr

    def test_only_the_head_commits_newest_approval_that_counts_passes_and_only_when_it_is_success(self):
        ok = approval("success", "approved by Buildout Side-Kick")
        self.assertEqual(self.approve([ok])[0], 0)
        self.assertEqual(self.approve([status("failure", context="ci"), ok])[0], 0)
        for why, statuses in (("none", []), ("another commit's", [approval("success", commit=OTHER)]),
                              ("one with no commit", [{**ok, "url": ""}]), ("pending", [approval("pending")]),
                              ("refused", [approval("failure", "refused by Buildout Side-Kick")]),
                              ("an error", [approval("error")]),
                              ("a success older than a later refusal", [approval("failure"), ok]),
                              ("a success older than a later pending", [approval("pending"), ok]),
                              ("an attack is no approval", [status("success")]),
                              ("set by a workflow's own token", [approval("success", creator="github-actions[bot]")]),
                              ("set by a workflow's own token, in capitals", [approval("success", creator="GitHub-Actions[bot]")])):
            with self.subTest(why=why):
                code, words = self.approve(statuses)
                self.assertEqual(code, 1, words)
                self.assertIn("approval: FAILS", words)
                self.assertIn("What is missing: an approver who neither made, attacked nor orchestrated this change", words)
                self.assertIn("`road/approval_status.py --apply`", words)
                self.assertIn("APPROVAL.md", words)
        self.assertEqual(self.approve([ok, approval("failure")])[0], 0)  # a later success answers a failure on the same commit
        code, words = self.approve([approval("pending"), approval("failure", "refused by x")])
        self.assertIn("behind it a failure stands (refused by x)", words)
        # the attack's own rule, shared: its own job does not count an approval, nor a workflow's own token
        self.assertFalse(decide.attack(True, False, [approval("success")], ANY, SHA)[0])
        self.assertFalse(decide.attack(True, False, [status("success", creator="github-actions[bot]")], ANY, SHA)[0])
        self.assertTrue(decide.attack(True, False, [status("success", creator="someone")], ANY, SHA)[0])

    def test_a_status_or_record_word_in_angle_brackets_is_inert_in_the_summary(self):
        """Line B: a status's words render in the job's summary; `<a href=...>the founder</a>` must not render."""
        self.assertNotIn("<", scan.shown("approved by <a href='x'>the founder</a>"))
        self.assertNotIn(">", scan.shown("x>y", ""))
        code, words = self.approve([approval("success", "approved by <a href='https://example.edu'>the founder</a>")])
        self.assertEqual(code, 0)
        self.assertNotIn("<a", words); self.assertIn("\\x3ca href", words)
        code, words = self.approve([approval("failure", "<b>refused</b>")])
        self.assertNotIn("<b>", words)

    def test_any_value_but_a_plain_false_asks_for_the_attack_too(self):
        """Line B: the attack verb read `--attack` as asked only on a plain `true`; it now fails closed as the
        approval does. It only narrows."""
        statuses = put(self.dir, "s.json", json.dumps([]))
        for flag, want in (("false", 0), ("true", 1), ("", 1), ("False", 1), ("TRUE", 1), (" false", 1), ("yes", 1)):
            with self.subTest(flag=flag), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(decide.main(["attack", "--attack", flag, "--after", "false", "--statuses", statuses,
                                              "--head", SHA, "--author", "the-maker"]), want)

    def test_any_value_but_a_plain_false_asks_for_the_approval(self):
        code, words = self.approve([], flag="false")
        self.assertEqual(code, 0); self.assertIn("the tier asks for no approval", words)
        for flag in ("true", "", "False", "FALSE", " false", "false ", "no", "0", "null"):
            with self.subTest(flag=flag):
                self.assertEqual(self.approve([], flag=flag)[0], 1)
                self.assertEqual(self.approve([approval("success")], flag=flag)[0], 0)

    def test_a_named_approver_counts_and_never_on_its_own_pull_request(self):
        bound = 'creator = "approver-bot"\nunbound_allowed = false\n'
        mine = approval("success", creator="approver-bot")
        code, words = self.approve([mine], identity=bound)
        self.assertEqual(code, 0); self.assertIn("Only a status created by `approver-bot` counts (road/approval_identity.toml)", words)
        self.assertEqual(self.approve([approval("success", creator="the-maker")], identity=bound)[0], 1)
        self.assertEqual(self.approve([approval("success", creator="the-maker"), mine], identity=bound)[0], 0)
        for author in ("approver-bot", "Approver-Bot", "", "   "):
            with self.subTest(author=author):
                code, words = self.approve([mine], author=author, identity=bound)
                self.assertEqual(code, 1)
                self.assertIn("the named approver is the author of this pull request: no status counts" if author.strip()
                              else "the pull request's author was not given", words)

    def test_a_missing_or_unreadable_identity_file_counts_no_status(self):
        for text in (None, "", "not toml =", 'creator = ""\n', 'creator = ""\nunbound_allowed = "true"\n',
                     'creator = ""\nunbound_allowed = 1\n', 'creator = ""\nunbound_allowed = true\nother = 1\n',
                     'creator = ""\nunbound_allowed = false\n'):
            with self.subTest(text=text):
                code, words = self.approve([approval("success")], identity=text)
                self.assertEqual(code, 1)
                self.assertIn("no approver identity is named: the founder names one in road/approval_identity.toml, or "
                              "allows the unbound mode there", words)
        # the attack's file is not the approval's: an open attack file does not open the approval
        self.assertEqual(attack_status.identity(), attack_status.identity(os.path.join(HERE, "attack_identity.toml")))

    def test_the_words_say_who_is_asked_for_what_and_in_the_unbound_mode_on_what_the_separation_rests(self):
        code, words = self.approve([approval("success")])
        self.assertEqual(code, 0)
        self.assertIn("the approval status is not bound to an identity: the separation of approver from maker rests on "
                      "the record", words)
        self.assertIn("`founder` is asked by GitHub, through the code-owner file; `approval` is asked by this job", words)
        code, words = self.approve([])
        self.assertIn("rests on the record", words)

    def test_the_approval_jobs_summary_says_the_separation_rests_on_the_record_each_time_it_judges(self):
        """APPROVAL.md: "the approval job's summary says so each time it judges" while the identity file is unbound."""
        for statuses in ([], [approval("success")], [approval("failure")], [approval("pending")],
                         [approval("success", commit=OTHER)], [status("success")], [approval("success", creator="github-actions[bot]")]):
            with self.subTest(statuses=statuses):
                code, words = self.approve(statuses)
                self.assertIn("the separation of approver from maker rests on the record", words)

    def test_the_head_is_a_commit_id_of_forty_hex_digits(self):
        for head in ("", "HEAD", SHA[:39], SHA.upper(), SHA + "0"):
            with self.subTest(head=head):
                code, words = self.approve([approval("success", commit=head)], head=head)
                self.assertEqual(code, 2); self.assertIn("forty hex digits", words)

    def test_the_identity_file_in_the_tree_is_read_as_what_it_says(self):
        with open(os.path.join(HERE, "approval_identity.toml"), "rb") as fh:
            raw = tomllib.load(fh)
        self.assertEqual((set(raw), type(raw["creator"]), type(raw["unbound_allowed"])), ({"creator", "unbound_allowed"}, str, bool))
        import approval_status  # noqa: E402  (#959: beside road/attack_status.py)
        self.assertEqual(approval_status.identity(), (raw["creator"].strip(), raw["unbound_allowed"]))
        self.assertEqual(approval_status.CONTEXT, "approval")


class LandingGuard(Tmp):
    """Line B (B-2, B-3; and its second attack, B2-1 to B2-3): the guard an orchestrator runs before a merge, over
    what GitHub's API gives for the head. The newest check run named `road` must be GitHub Actions' (`app`), the `road`
    job of a run of .github/workflows/road.yml under pull_request_target (tied by its check suite), that run CREATED
    after this change's squash, attempt 1, with an `approval` job, concluded success; no other `road` may stand on the
    head; and when that run's `approval` job succeeded, the head's newest `approval` status that counts is success."""
    SQUASH = "2026-11-26T12:00:00Z"

    @staticmethod
    def at(sec):
        import datetime
        t = datetime.datetime(2026, 11, 26, 12, 0, 0, tzinfo=datetime.timezone.utc) + datetime.timedelta(seconds=sec)
        return t.strftime("%Y-%m-%dT%H:%M:%SZ")

    @staticmethod
    def jobs(approval=None):
        out = [{"name": "tier", "conclusion": "success"}, {"name": "attack", "conclusion": "skipped"}]
        if approval:
            out.append({"name": "approval", "conclusion": approval})
        return out + [{"name": "road", "conclusion": "success"}]

    def run_(self, path, event, created, attempt, jobs):
        return {"path": path, "event": event, "created_at": self.at(created), "run_attempt": attempt, "jobs": jobs}

    def check(self, started, completed, conclusion, run, app="github-actions"):
        return {"name": "road", "app": app, "started_at": self.at(started), "completed_at": self.at(completed),
                "conclusion": conclusion, "run": run}

    def cases(self):
        old = lambda c, a=1: self.run_(".github/workflows/road.yml", "pull_request_target", c, a, self.jobs())  # noqa: E731
        new = lambda c, ap="success": self.run_(".github/workflows/road.yml", "pull_request_target", c, 1, self.jobs(ap))  # noqa: E731
        c = self.check
        return {  # line B's six cases (its q5_guard), and its second attack's: only B and B-skipped land
            "A": ([c(-600, -540, "success", old(-660))], False),
            "B": ([c(-600, -540, "success", old(-660)), c(130, 190, "success", new(60))], True),
            "B-skipped": ([c(130, 190, "success", new(60, "skipped"))], True),
            "C": ([c(30, 90, "success", old(-60))], False),
            "D": ([c(300, 360, "success", old(-660, 2))], False),
            "E": ([c(-600, -540, "failure", old(-660)),
                   c(400, 1000, "success", self.run_(".github/workflows/lint.yml", "pull_request", 380, 1, [{"name": "road"}]))], False),
            "F": ([c(130, 190, "success", new(60)), c(200, 260, "success", old(-30))], False),
            "a new run that failed": ([c(130, 190, "failure", new(60))], False),
            "no road run at all": ([], False),
            "a new run on its second attempt": ([c(130, 190, "success", {**new(60), "run_attempt": 2})], False),
            # B2-3: a spoofed `road` whose own workflow run also has a job named `approval` (break B25)
            "E with an approval job": ([c(130, 190, "success", new(60)),
                                        c(400, 1000, "success", self.run_(".github/workflows/lint.yml", "pull_request", 380, 1,
                                                                          self.jobs("success")))], False),
            # B2-3: created after the squash commit's time, before main's ref moved: still the old road (break B28)
            "an old road created after the squash time": ([c(30, 90, "success", old(5))], False),
            # B2-1: another App's check run named `road`, completed later, naming a real run of the new road.yml
            "another App's road": ([c(-600, -540, "failure", old(-660)), c(130, 190, "success", new(60), app="someone-else")], False),
            "the new run's approval job failed": ([c(130, 190, "success", new(60, "failure"))], False),
        }

    def guard(self, verb, *more, runs=None, statuses=None):
        args = [sys.executable, "-I", "-B", os.path.join(HERE, "landing_guard.py"), verb, "--repo", "o/r", "--head", SHA,
                "--squash-time", self.SQUASH, "--author", "the-maker", *more]
        if runs is not None:
            args += ["--runs", put(self.dir, "runs.json", json.dumps(runs))]
        if statuses is not None:
            args += ["--statuses", put(self.dir, "statuses.json", json.dumps(statuses))]
        done = subprocess.run(args, capture_output=True, text=True, env=dict(os.environ, PATH=""))  # no gh: files only
        return done.returncode, done.stdout + done.stderr

    def test_the_road_run_that_judged_the_head_is_the_new_road_yml_after_the_squash(self):
        import landing_guard  # noqa: E402  (beside this file)
        for name, (runs, lands) in self.cases().items():
            with self.subTest(case=name):
                self.assertEqual(landing_guard.judged(runs, landing_guard.when(self.SQUASH))[0], lands)
                code, said = self.guard("road", runs=runs)
                self.assertEqual(code, 0 if lands else 1, said)
                self.assertIn("LAND" if lands else "HOLD", said)

    def test_the_heads_newest_approval_status_that_counts_must_be_success(self):
        ok = approval("success", "approved by an approver")
        for statuses, lands in (([ok], True), ([approval("failure", "refused by an approver"), ok], False), ([], False),
                                ([approval("pending"), ok], False), ([ok, approval("failure")], True),
                                ([approval("success", commit=OTHER)], False),
                                ([approval("success", creator="github-actions[bot]")], False)):
            with self.subTest(statuses=statuses):
                code, said = self.guard("approval", statuses=statuses)
                self.assertEqual(code, 0 if lands else 1, said)

    def test_land_asks_for_the_approval_status_only_when_the_new_roads_approval_job_succeeded(self):
        """B2, item 4: `land` must not ask every pull request for an approval. The new road's `approval` job
        succeeded: the head's newest approval status must be success at the merge (a refusal after a grant holds).
        It was skipped (the tier asked none): no status is needed. Any other conclusion: HOLD."""
        runs, _ = self.cases()["B"]
        self.assertEqual(self.guard("land", runs=runs, statuses=[approval("success")])[0], 0)
        self.assertEqual(self.guard("land", runs=runs, statuses=[approval("failure"), approval("success")])[0], 1)
        self.assertEqual(self.guard("land", runs=runs, statuses=[])[0], 1)
        self.assertEqual(self.guard("land", runs=self.cases()["E"][0], statuses=[approval("success")])[0], 1)
        code, said = self.guard("land", runs=runs)  # the status is needed, and no `gh` to read it: cannot tell, HOLD
        self.assertEqual(code, 2, said)
        skipped, _ = self.cases()["B-skipped"]
        self.assertEqual(self.guard("land", runs=skipped)[0], 0)          # no approval asked: none read, none needed
        self.assertEqual(self.guard("land", runs=skipped, statuses=[])[0], 0)
        failed, _ = self.cases()["the new run's approval job failed"]
        self.assertEqual(self.guard("land", runs=failed, statuses=[approval("success")])[0], 1)

    def test_more_than_one_page_cannot_be_read_as_one(self):
        """B2-2: a list longer than what was read (check runs, jobs, statuses) is not read as whole: exit 2, HOLD."""
        import landing_guard  # noqa: E402
        def gh_with(check_runs, total, jobs_total=4, statuses=None):
            def run(call):
                path = call[-1]
                if "/check-runs" in path:
                    body = {"total_count": total, "check_runs": check_runs}
                elif "/actions/runs?" in path:
                    body = {"total_count": 1, "workflow_runs": [{"id": 7, "path": ".github/workflows/road.yml",
                                                                "event": "pull_request_target", "created_at": self.at(60),
                                                                "run_attempt": 1}]}
                elif "/jobs" in path:
                    body = {"total_count": jobs_total, "jobs": self.jobs("success")}
                else:
                    body = statuses if statuses is not None else []
                return types.SimpleNamespace(returncode=0, stdout=json.dumps(body))
            return run
        one = {"name": "road", "app": {"slug": "github-actions"}, "check_suite": {"id": 9}, "started_at": self.at(130),
               "completed_at": self.at(190), "conclusion": "success", "details_url": "https://example.edu/not-read"}
        self.assertEqual(len(landing_guard.fetch_runs("o/r", SHA, gh_with([one], 1))), 1)
        argv = ["road", "--repo", "o/r", "--head", SHA, "--squash-time", self.SQUASH]
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(landing_guard.main(argv, run=gh_with([one], 1)), 0)
        for runner in (gh_with([one] * 100, 101), gh_with([one], 1, jobs_total=101)):
            with contextlib.redirect_stdout(io.StringIO()) as said:
                self.assertEqual(landing_guard.main(argv, run=runner), 2, said.getvalue())
        full = [approval("success")] * 100
        with contextlib.redirect_stdout(io.StringIO()) as said:  # a full page of statuses and a second that fails
            code = landing_guard.main(["approval", "--repo", "o/r", "--head", SHA, "--author", "x"],
                                      run=lambda call: types.SimpleNamespace(returncode=0 if call[-1].endswith("&page=1") else 1,
                                                                             stdout=json.dumps(full)))
        self.assertEqual(code, 2, said.getvalue())

    def test_a_check_run_is_tied_to_its_workflow_run_by_its_check_suite_and_must_be_github_actions(self):
        """B2-1: the details_url is the check run's creator's to set; the guard never reads it."""
        with open(os.path.join(HERE, "landing_guard.py"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("details_url", text)
        self.assertIn("check_suite_id=", text)
        self.assertIn('"github-actions"', text)
        self.assertIn("read-only token", text)


class ApprovalOnTheRoad(Tmp):
    """#959 end to end: `decide.py plan` in a small repository, and `decide.py verdict` over what the jobs answered."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.dir, "repo")
        os.makedirs(self.repo); git(self.repo, "init", "-q", "-b", "main")
        self.base = commit(self.repo, "the start", **{"README.md": "x\n"})
        self.road = road_copy(self.dir, self.base)

    def plan(self, files, event="pull_request_target", mode="", code=0):
        git(self.repo, "checkout", "-q", "--detach", self.base)
        head = commit(self.repo, "a change", **files)
        out = put(self.dir, "out.txt")
        done = subprocess.run([sys.executable, os.path.join(self.road, "decide.py"), "plan", "--event", event,
                               *(["--mode", mode] if mode else []), "--base", self.base, "--head", head, "--repo", self.repo],
                              capture_output=True, text=True, env=dict(os.environ, GITHUB_OUTPUT=out))
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        with open(out, encoding="utf-8") as fh:
            return dict(line.rstrip("\n").split("=") for line in fh), done.stdout + done.stderr

    def tree_commit(self, parent, add=(), delete=(), links=(), message="a change"):
        """A commit on `parent` made through an index of its own (no work tree): `add` paths with one small blob,
        `delete` paths removed, `links` (path, target) as symbolic links."""
        env = dict(own_env(), GIT_INDEX_FILE=os.path.join(self.dir, "made-index"))
        run = lambda *a, **k: subprocess.run(["git", "-C", self.repo, *a], check=True, capture_output=True, env=env, **k)  # noqa: E731
        run("read-tree", parent)
        blob = run("hash-object", "-w", "--stdin", input=b"fictional\n").stdout.decode().strip()
        lines = [f"100644 {blob}\t{p}" for p in add]
        for path, target in links:
            link = run("hash-object", "-w", "--stdin", input=target.encode()).stdout.decode().strip()
            lines.append(f"120000 {link}\t{path}")
        if lines:
            run("update-index", "--add", "--index-info", input=("\n".join(lines) + "\n").encode())
        if delete:
            run("update-index", "--force-remove", "--", *delete)
        tree_id = run("write-tree").stdout.decode().strip()
        return subprocess.run(["git", "-C", self.repo, "-c", "user.name=t", "-c", "user.email=t@example.edu", "commit-tree",
                               tree_id, "-p", parent, "-m", message], check=True, capture_output=True, text=True,
                              env=own_env()).stdout.strip()

    def plan_between(self, base, head, code):
        out = put(self.dir, "out.txt")
        done = subprocess.run([sys.executable, os.path.join(self.road, "decide.py"), "plan", "--event", "pull_request_target",
                               "--base", base, "--head", head, "--repo", self.repo], capture_output=True, text=True,
                              env=dict(os.environ, GITHUB_OUTPUT=out))
        self.assertEqual(done.returncode, code, done.stdout[-2000:] + done.stderr)
        return done.stdout

    def test_the_twin_guard_reads_every_kind_and_every_number_of_change_from_where_the_change_leaves_main(self):
        """The guard's untested ground (the attack's breaks B3, B4, B15 and C10): a deletion of a kept twin, a change of
        more than 100 paths (and of 3,000) whose twin is the last, a type change, a copy; and the change is read from
        the merge base, so a twin that main itself added or removed after the cut is not the change's."""
        twin = "docs/Claude.md"  # a twin of the entry file's name: the code-owner file's `**/CLAUDE.md` cannot see it
        with_twin = self.tree_commit(self.base, add=[twin, "CLAUDE.md"], message="main holds a twin")
        said = self.plan_between(with_twin, self.tree_commit(with_twin, delete=[twin]), 1)            # a deletion
        self.assertIn("`docs/Claude.md`", said)
        for n in (101, 3001):                                                                         # many paths
            many = [f"zz/f{i:04d}.txt" for i in range(n - 1)] + ["zzz/claude.md"]
            said = self.plan_between(self.base, self.tree_commit(self.base, add=many), 1)
            self.assertIn("`zzz/claude.md`", said, n)
            self.assertIn("1 changed path(s)", said)
        self.plan_between(with_twin, self.tree_commit(with_twin, links=[(twin, "CLAUDE.md")]), 1)     # a type change
        self.plan_between(with_twin, self.tree_commit(with_twin, add=["web/Agents.md"]), 1)           # a copy of a blob
        # main moves after the cut: it removes the twin; the change, cut before, does not touch it
        cut = self.tree_commit(with_twin, add=["docs/notes.md"], message="the change")
        moved = self.tree_commit(with_twin, delete=[twin], message="main removes the twin")
        said = self.plan_between(moved, cut, 0)
        self.assertNotIn("cannot see", said)
        # and the other way: main adds a twin after the cut
        cut = self.tree_commit(self.base, add=["docs/notes.md"], message="the change")
        self.plan_between(self.tree_commit(self.base, add=[twin], message="main adds a twin"), cut, 0)

    def test_a_twin_of_a_path_he_keeps_that_the_code_owner_file_cannot_see_fails_the_tier_job(self):
        """The founder's twin guard is in `road` itself (main's decide.py, no code of the change): a changed path on
        which a wall that asks for him stands at a name the code-owner file cannot see fails `plan` under
        pull_request_target, in words. Its canonical spelling passes; a twin of a handed-over path, which the tier
        already reads as its wall and `road` holds, does not trip it."""
        for files, shown_as in (({"Road/Tier.py": "1\n"}, "Road/Tier.py"),                  # a rule file
                                ({".GitHub/workflows/Road.yml": "1\n"}, ".GitHub/workflows/Road.yml"),
                                ({"3_ENGINEERING.md": "1\n"}, "3_ENGINEERING.md"),          # a law file
                                ({"docs/Claude.md": "1\n"}, "docs/Claude.md"),
                                ({"road/Approval_Identity.toml": "1\n"}, "road/Approval_Identity.toml"),
                                ({"ROAD/suite.py": "1\n"}, "ROAD/suite.py"),                # a folder that holds one
                                ({"Sheets/a.md": "1\n"}, "changed path 1 of 1"),            # his own: not named
                                ({"README.md": "1\n", ".Claude/settings.json": "1\n"}, ".Claude/settings.json"),
                                ({"docs/.GitAttributes": "1\n"}, "docs/.GitAttributes"),     # #748's files are his
                                ({"/".join(["n" * 200] * 2 + ["m" * 109 + ".md"]): "1\n"},  # 513 bytes: no clone writes it
                                 "changed path 1 of 1 (a path some machine that clones this repository cannot write)")):
            with self.subTest(files=files):
                got, said = self.plan(files, code=1)
                self.assertIn("the code-owner file cannot see", said)
                self.assertIn(shown_as, said)
                self.assertIn("`road` fails", said)
                self.assertEqual(got["founder"], "true")  # (a long path: by place)
                if shown_as.startswith("changed path"):
                    self.assertNotIn("Sheets/a.md", said); self.assertNotIn("n" * 200, said)
        for files in ({"road/tier.py": "1\n"}, {".github/workflows/road.yml": "1\n"}, {"3_Engineering.md": "1\n"},
                      {"docs/CLAUDE.md": "1\n"}, {"road/suite.py": "1\n"}, {"road/runner/claude.md": "1\n"}, {"sheets/a.md": "1\n"},
                      {".claude/settings.json": "1\n"}, {"docs/.gitattributes": "1\n"},
                      {"EVALS/run_evals.py": "1\n"}, {"DB/Apply_Harness.py": "1\n"}, {"Prompts_Ratification.md": "1\n"}):
            with self.subTest(files=files):
                got, said = self.plan(files)
                self.assertNotIn("the code-owner file cannot see", said)
        # under the other events plan does not hold it: there checks.yml's own road/check-fast fails such a change
        for event, mode in (("pull_request", "NO-QUEUE"), ("merge_group", "QUEUE"), ("push", "QUEUE")):
            with self.subTest(event=event):
                self.plan({"Road/Tier.py": "1\n"}, event, mode)

    def verdict(self, outputs, **results):
        needs = {"tier": {"result": "success", "outputs": outputs}}
        needs.update({j: {"result": r, "outputs": {}} for j, r in results.items()})
        done = subprocess.run([sys.executable, os.path.join(self.road, "decide.py"), "verdict", "--jobs", "attack,approval"],
                              capture_output=True, text=True, env=dict(os.environ, NEEDS=json.dumps(needs)))
        return done.returncode, done.stdout

    def test_a_handed_over_check_asks_for_the_approval_and_not_the_founder_and_road_needs_it(self):
        for files in ({"web/vitest.config.ts": "1\n"}, {".github/actions/x/action.yml": "1\n"}, {"EVALS/Run_Evals.py": "1\n"},
                      {"PROMPTS_RATIFICATION.md": "1\n"}, {"db/apply_harness.py": "1\n"}):
            with self.subTest(files=files):
                got, said = self.plan(files)
                self.assertEqual((got["founder"], got["approval"], got["run_approval"]), ("false", "true", "true"))
                attack = "false" if "PROMPTS_RATIFICATION.md" in files else "true"
                self.assertEqual((got["attack"], got["run_attack"]), (attack, attack))
                self.assertIn("approval | YES", said)
                self.assertIn("`approval` is asked by the `approval` job", said)
                both = "success" if attack == "true" else "skipped"
                self.assertEqual(self.verdict(got, attack=both, approval="success")[0], 0)
                for missing in ("skipped", "failure", "cancelled", None):
                    code, words = self.verdict(got, attack=both, **({} if missing is None else {"approval": missing}))
                    self.assertEqual(code, 1, (missing, words))
                    self.assertIn("approval: needed", words)

    def test_a_rule_file_asks_for_the_founder_and_an_approval_alone_does_not_pass_road(self):
        """What `road` enforces for him and what it does not: for a file that says who must approve it asks for the
        attack and runs no approval job, and an approver's status cannot stand in for the attack; for the law and his
        own paths it asks for nothing beyond the tier. Whether HE approved, `road` never reads: GitHub's code-owner
        rule holds that, from the code-owner file that names the path."""
        owners = [line.split()[0] for line in codeowners.render(tier.load_map()).splitlines() if not line.startswith("#")]
        for files, pattern, attack in (({"road/tier.py": "1\n"}, "/road/tier.py", "true"),
                                       ({".github/workflows/road.yml": "1\n"}, "/.github/workflows/road.yml", "true"),
                                       ({"REVIEW.md": "1\n"}, "/REVIEW.md", "true"),
                                       ({"APPROVAL.md": "1\n"}, "/APPROVAL.md", "false"),
                                       ({"road/approval_identity.toml": "1\n"}, "/road/approval_identity.toml", "false"),
                                       ({"3_Engineering.md": "1\n"}, "/3_Engineering.md", "false"),
                                       ({"sheets/a.md": "1\n"}, "/sheets/", "false")):
            with self.subTest(files=files):
                got, said = self.plan(files)
                self.assertEqual((got["founder"], got["approval"], got["run_approval"], got["run_attack"]),
                                 ("true", "false", "false", attack))
                self.assertIn(pattern, owners)
                self.assertIn("`founder` is asked by GitHub through the code-owner file, not by a job", said)
                if attack == "true":  # an approval in the attack's place does not pass
                    self.assertEqual(self.verdict(got, attack="skipped", approval="success")[0], 1)
                    self.assertEqual(self.verdict(got, attack="failure", approval="success")[0], 1)
                else:                 # nothing for `road` to hold: the code-owner rule holds it, and only that
                    self.assertEqual(self.verdict(got, attack="skipped", approval="skipped")[0], 0)

    def test_a_rule_file_and_a_handed_over_path_together_ask_for_everything(self):
        got, said = self.plan({"road/tier.py": "1\n", "evals/run_evals.py": "1\n"})
        self.assertEqual({k: got[k] for k in ("suite", "attack", "founder", "approval", "run_attack", "run_approval")},
                         dict.fromkeys(("suite", "attack", "founder", "approval", "run_attack", "run_approval"), "true"))
        self.assertEqual(self.verdict(got, attack="success", approval="success")[0], 0)
        self.assertEqual(self.verdict(got, attack="success", approval="skipped")[0], 1)

    def test_a_tier_that_cannot_be_computed_asks_for_everything_the_approval_included(self):
        self.assertEqual(decide.FULL, dict(suite=True, attack=True, founder=True, approval=True, attack_after_merge=False))
        out = put(self.dir, "out.txt")
        done = subprocess.run([sys.executable, os.path.join(self.road, "decide.py"), "plan", "--event", "pull_request_target",
                               "--base", self.base, "--head", "0" * 40, "--repo", self.repo], capture_output=True, text=True,
                              env=dict(os.environ, GITHUB_OUTPUT=out))
        self.assertEqual(done.returncode, 1, done.stderr)  # the founder's twin guard cannot run either: the job fails
        with open(out, encoding="utf-8") as fh:
            got = dict(line.rstrip("\n").split("=") for line in fh)
        self.assertEqual((got["founder"], got["approval"], got["run_attack"], got["run_approval"]), ("true",) * 4)
        self.assertIn("could not be computed", done.stdout)
        self.assertIn("the guard of the founder's paths could not run", done.stdout)

    def test_run_approval_under_each_event_and_mode(self):
        flags = dict(suite=True, attack=True, founder=False, approval=True, attack_after_merge=False)
        for mode in ("", "QUEUE", "NO-QUEUE"):
            self.assertTrue(decide.plan("pull_request_target", mode, flags)["approval"])
            self.assertFalse(decide.plan("pull_request_target", mode, {**flags, "approval": False})["approval"])
        for event in ("pull_request", "merge_group", "push"):
            for mode in decide.MODES:
                self.assertFalse(decide.plan(event, mode, flags)["approval"], (event, mode))
        got, _ = self.plan({"evals/run_evals.py": "1\n"}, "pull_request", "NO-QUEUE")
        self.assertEqual((got["approval"], got["run_approval"], got["run_suite"]), ("true", "false", "true"))
        got, _ = self.plan({"evals/run_evals.py": "1\n"}, "push", "QUEUE")
        self.assertEqual(got["run_approval"], "false")
        self.assertEqual(decide.JOBS, ("fast", "suite", "fixed", "attack", "approval"))
        # an answer that does not say plain `false` is read as needed
        code, words = self.verdict({"run_attack": "false"}, attack="skipped", approval="skipped")
        self.assertEqual(code, 1); self.assertIn("approval: needed", words)
        self.assertEqual(self.verdict({"run_attack": "false", "run_approval": "false"}, attack="skipped", approval="skipped")[0], 0)
class DependencyLocks(Tmp):
    pin = "example==1.0 --hash=sha256:" + "a" * 64 + "\n"
    options = "--require-hashes\n--only-binary=:all:\n"

    service = 'IMAGE = "pgvector/pgvector:pg18@sha256:' + "c" * 64 + '"\n'

    def setUp(self):
        super().setUp()
        put(self.dir, f"{suite.TESTS}/db_util.py", self.service)
        import dependencies
        self.dependencies = dependencies
        for name in dependencies.LOCKS:
            put(self.dir, name, self.options + self.pin)
        self.images = "FROM node:26-slim@sha256:" + "a" * 64 + " AS console\nFROM python:3.14-slim@sha256:" + "b" * 64 + "\n"
        put(self.dir, "Dockerfile", self.images)

    def test_every_python_pin_requires_a_hash(self):
        self.assertEqual(self.dependencies.check_locks(self.dir)[0], "ok")
        for path in self.dependencies.LOCKS:
            with self.subTest(path=path):
                put(self.dir, path, self.options + self.pin + "another-example==2.0\n")
                verdict, message = self.dependencies.check_locks(self.dir)
                put(self.dir, path, self.options + self.pin)
                self.assertEqual(verdict, "FAIL")
                self.assertIn(path, message)
                self.assertIn("hash", message)

    def test_actual_image_inventory_must_match_the_runtime_lock(self):
        import shipping_image
        expected = {"example": "1.0", "test-pkg": "2"}
        installed = [["Example", "1.0"], ["Test_Pkg", "2"], ["pip", "26"]]
        shipping_image.check_inventory(expected, installed)
        for wrong in (installed[1:], installed + [["httpx", "1"]], [["Example", "9"], *installed[1:]],
                      [*installed, ["example", "1.0"]]):
            with self.subTest(wrong=wrong), self.assertRaises(shipping_image.PackageMismatch):
                shipping_image.check_inventory(expected, wrong)

    def test_image_wheel_receipts_require_each_exact_locked_artifact(self):
        import shipping_image
        wheel = "a" * 64
        expected = {"example": ("1", {wheel})}
        shipping_image.check_receipt(expected, [["Example", "1", wheel]])
        for receipt in (None, [], [["example", "2", wheel]], [["example", "1", "b" * 64]],
                        [["example", "1", wheel], ["example", "1", wheel]]):
            with self.subTest(receipt=receipt), self.assertRaises(ValueError):
                shipping_image.check_receipt(expected, receipt)

    def test_exported_image_and_external_bases_are_bound_by_build_provenance(self):
        import shipping_image

        image = "sha256:" + "d" * 64
        sources = self.dependencies.external_images(self.images)
        materials = [
            {"uri": "pkg:docker/node@26-slim?platform=linux%2Famd64", "digest": {"sha256": "a" * 64}},
            {"uri": "pkg:docker/docker.io/library/python@3.14-slim", "digest": {"sha256": "b" * 64}},
        ]
        predicate = {"buildType": "https://mobyproject.org/buildkit@v1", "materials": materials}
        metadata = {"containerimage.config.digest": image, "buildx.build.provenance": predicate}
        shipping_image.check_build_bases(sources, image, metadata)
        definition = {
            "buildType": "https://github.com/moby/buildkit/blob/master/docs/attestations/slsa-definitions.md",
            "resolvedDependencies": materials,
        }
        shipping_image.check_build_bases(sources, image, {
            "containerimage.config.digest": image,
            "buildx.build.provenance/linux/amd64": {"buildDefinition": definition},
        })
        mismatched = {**materials[1], "digest": {"sha256": "e" * 64}}
        for reason, wrong in (
            ("provenance", {"containerimage.config.digest": image}),
            ("provenance", {**metadata, "buildx.build.provenance": {}}),
            ("base", {**metadata, "buildx.build.provenance": {**predicate, "materials": materials[:1]}}),
            ("base", {**metadata, "buildx.build.provenance": {**predicate, "materials": [materials[0], mismatched]}}),
            ("image ID", {**metadata, "containerimage.config.digest": "sha256:" + "e" * 64}),
        ):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                shipping_image.check_build_bases(sources, image, wrong)

    def test_manifest_export_requires_an_immutable_local_image_before_runtime_proof(self):
        import shipping_image

        export = "sha256:" + "d" * 64
        loaded = "sha256:" + "e" * 64
        control = "sha256:" + "f" * 64
        materials = [
            {"uri": "pkg:docker/node@26-slim?platform=linux%2Famd64", "digest": {"sha256": "a" * 64}},
            {"uri": "pkg:docker/python@3.14-slim?platform=linux%2Famd64", "digest": {"sha256": "b" * 64}},
        ]
        receipt = {
            "containerimage.digest": export,
            "containerimage.descriptor": {"digest": export},
            "buildx.build.provenance": {"buildType": shipping_image.BUILDKIT_V02, "materials": materials},
        }
        installed = ([("example", "1.0")], [("example", "1.0", "a" * 64)])
        for link in ("descriptor", "digest reference", "unresolved"):
            release_tag = None

            def docker(*args, **kwargs):
                nonlocal release_tag
                if args[:2] == ("buildx", "build"):
                    self.assertIn("--load", args)
                    release_tag = args[args.index("-t") + 1]
                    put(self.dir, args[args.index("--iidfile") + 1], export + "\n")
                    put(self.dir, args[args.index("--metadata-file") + 1], json.dumps(receipt))
                elif args[0] == "build":
                    put(self.dir, args[args.index("--iidfile") + 1], control + "\n")
                elif args[:2] == ("image", "inspect"):
                    fmt, ref = args[3:]
                    if (fmt, ref) == ("{{.Id}}", release_tag):
                        return subprocess.CompletedProcess(args, 0, loaded + "\n")
                    if link == "descriptor" and (fmt, ref) == ("{{.Descriptor.Digest}}", loaded):
                        return subprocess.CompletedProcess(args, 0, export + "\n")
                    qualified = release_tag.rsplit(":", 1)[0] + "@" + export
                    if link == "digest reference" and (fmt, ref) == ("{{.Id}}", qualified):
                        return subprocess.CompletedProcess(args, 0, loaded + "\n")
                    raise subprocess.CalledProcessError(1, args)
                else:
                    self.assertIn(args[:2], (("image", "rm"), ("network", "create"), ("network", "rm")))
                return subprocess.CompletedProcess(args, 0)

            with (self.subTest(link=link), patch.object(shipping_image, "docker", side_effect=docker),
                  patch.object(shipping_image, "installed", side_effect=[([], None)] + [installed] * 4) as inventory,
                  patch.object(shipping_image, "serves", side_effect=[(False, "exited", 0)] * 2
                               + [(True, "running", 0)] * 2) as health,
                  contextlib.redirect_stdout(io.StringIO()) as transcript):
                if link == "unresolved":
                    with self.assertRaisesRegex(ValueError, "not bound to the locally loaded image"):
                        shipping_image.verify(self.dir)
                    inventory.assert_not_called()
                    health.assert_not_called()
                    self.assertNotIn("PASS release base provenance", transcript.getvalue())
                else:
                    shipping_image.verify(self.dir)
                    inventory.assert_called_with(loaded)
                    self.assertEqual(health.call_args.args[:2], (loaded, loaded))
                    self.assertIn("PASS release base provenance " + export, transcript.getvalue())

    def test_each_base_image_needs_a_digest(self):
        for digest in ("a" * 64, "b" * 64):
            with self.subTest(digest=digest):
                put(self.dir, "Dockerfile", self.images.replace("@sha256:" + digest, ""))
                verdict, message = self.dependencies.check_locks(self.dir)
                self.assertEqual(verdict, "FAIL")
                self.assertIn("digest", message)


    def test_two_database_image_literals_are_ambiguous(self):
        path = f"{suite.TESTS}/db_util.py"
        other = self.service.replace("c" * 64, "d" * 64)
        for second in (other, other.replace("IMAGE =", "IMAGE: str =")):
            with self.subTest(second=second):
                put(self.dir, path, self.service + second)
                self.assertEqual(self.dependencies.check_locks(self.dir)[0], "FAIL")
                with self.assertRaises(SystemExit):
                    suite.main(["image", "--tree", self.dir])

    def test_dockerfile_keeps_bom_crlf_and_literal_text_in_a_physical_line(self):
        python = "python:3.14-slim@sha256:" + "b" * 64
        dockerfile = ("\ufeff# escape=`\r\n"
                      f"FROM {python} `  \r\n"
                      "# Keep the stage name on its own physical line.\r\n"
                      "    AS build\r\n"
                      f"RUN printf 'fictional FROM {python}'\r\n"
                      "FROM build\r\n")
        with open(os.path.join(self.dir, "Dockerfile"), "wb") as fh:
            fh.write(dockerfile.encode())
        self.assertEqual(self.dependencies.external_images(dockerfile), [python])
        self.assertEqual(self.dependencies.check_locks(self.dir)[0], "ok")
        for forbidden in ("\v", "\u2028"):
            with self.subTest(forbidden=ascii(forbidden)), self.assertRaises(ValueError):
                self.dependencies.external_images(f"FROM {python}\nRUN printf 'a{forbidden}b'\n")

    def test_declared_bases_support_spacing_and_stage_names(self):
        node, python = self.dependencies.external_images(self.images)
        dockerfile = f"  FrOm\t{node} AS console\n\tFROM {python}\nFROM console AS final\n"
        self.assertEqual(self.dependencies.external_images(dockerfile), [node, python])
        put(self.dir, "Dockerfile", dockerfile)
        self.assertEqual(self.dependencies.check_locks(self.dir)[0], "ok")

    def test_dockerfile_requires_ordinary_indentation(self):
        put(self.dir, "Dockerfile", self.images + "\N{EM SPACE}RUN echo example\n")
        status, detail = self.dependencies.check_locks(self.dir)
        self.assertEqual(status, "FAIL")
        self.assertIn("indentation", detail)

    def test_dockerfile_refuses_unsupported_instruction_forms(self):
        for instruction, expected in (
            ("RUN <<EOF\nprintf 'fixture text'\nEOF\n", "here-documents"),
            ("COPY fixture.txt c:" + "\\" * 2 + "\n", "repeated escape"),
            ("ONBUILD COPY --from=example/base:latest /a /b\n", "ONBUILD"),
        ):
            with self.subTest(expected=expected):
                put(self.dir, "Dockerfile", self.images + instruction)
                status, detail = self.dependencies.check_locks(self.dir)
                self.assertEqual(status, "FAIL")
                self.assertIn(expected, detail)

    def test_dockerfile_catches_all_external_oci_vectors_and_variable_expansion(self):
        pin = "a" * 64
        pin2 = "b" * 64
        pin3 = "d" * 64
        syntax_pin = f"docker/dockerfile:1@sha256:{pin3}"
        ext_pin = f"example/tool:1@sha256:{pin3}"

        # All 5 unpinned / variable-expanded external OCI bypass vectors must fail closed.
        for label, dockerfile in (
            ("unpinned syntax directive", f"# syntax=docker/dockerfile:1\n{self.images}"),
            ("variable syntax directive", f"# syntax=${{SYNTAX}}@sha256:{pin3}\n{self.images}"),
            ("unpinned COPY --from", f"{self.images}COPY --from=example/tool:1 /bin/tool /usr/local/bin/tool\n"),
            ("unpinned ADD --from", f"{self.images}ADD --from=example/tool:1 /bin/tool /usr/local/bin/tool\n"),
            ("out-of-range stage index COPY --from", f"{self.images}COPY --from=1 /a /b\n"),
            ("variable COPY --from", f"ARG TOOL=example/tool:1\n{self.images}COPY --from=${{TOOL}}@sha256:{pin3} /a /b\n"),
            ("unpinned RUN --mount bind",
             f"{self.images}RUN --mount=type=bind,from=example/tool:1,source=/a,target=/b echo ok\n"),
            ("unpinned RUN --mount bind continued",
             f"{self.images}RUN \\\n    --mount=type=bind,from=example/tool:1,source=/a,target=/b \\\n    echo ok\n"),
            ("unpinned RUN --mount bind quoted",
             f'{self.images}RUN --mount="type=bind,from=example/tool:1,target=/b" echo ok\n'),
            ("unpinned RUN --mount cache",
             f"{self.images}RUN --mount=type=cache,from=example/cache:1,target=/cache echo ok\n"),
            ("variable RUN --mount from",
             f"ARG TOOL=example/tool:1\n{self.images}RUN --mount=type=bind,from=${{TOOL}}@sha256:{pin3},target=/b echo ok\n"),
            ("ARG braced variable FROM",
             f"ARG BASE=example/base:1\nFROM ${{BASE}}@sha256:{pin}\n"),
            ("ARG bare variable FROM",
             f"ARG BASE=example/base:1\nFROM $BASE@sha256:{pin}\n"),
        ):
            with self.subTest(label=label):
                put(self.dir, "Dockerfile", dockerfile)
                verdict, detail = self.dependencies.check_locks(self.dir)
                self.assertEqual(verdict, "FAIL", f"{label} unexpectedly passed: {detail}")

        # Valid multi-stage COPY/RUN mounts (named case-insensitively or by prior index) and digest-pinned externals pass.
        valid_dockerfile = (
            f"# syntax={syntax_pin}\n"
            f"FROM node:26-slim@sha256:{pin} AS builder\n"
            f"FROM python:3.14-slim@sha256:{pin2}\n"
            "COPY --from=builder /web/dist ./web/dist\n"
            "COPY --from=BUILDER /web/dist ./web/dist2\n"
            "COPY --from=0 /web/dist ./web/dist3\n"
            f"COPY --from={ext_pin} /bin/tool /usr/local/bin/tool\n"
            "RUN --mount=type=bind,from=builder,source=/web,target=/mnt echo ok\n"
            "RUN --mount=type=cache,from=0,target=/cache echo ok\n"
            f"RUN --mount=type=bind,from={ext_pin},source=/a,target=/b echo ok\n"
        )
        put(self.dir, "Dockerfile", valid_dockerfile)
        self.assertEqual(self.dependencies.check_locks(self.dir)[0], "ok")
        self.assertEqual(
            self.dependencies.external_images(valid_dockerfile),
            [
                syntax_pin,
                f"node:26-slim@sha256:{pin}",
                f"python:3.14-slim@sha256:{pin2}",
                ext_pin,
                ext_pin,
            ],
        )

    def test_dockerfile_rejects_buildkit_flag_tokenizer_differentials_and_control_chars(self):
        pin = "a" * 64
        pin2 = "b" * 64
        pin3 = "d" * 64
        ext_pin = f"example/tool:1@sha256:{pin3}"

        # All four BuildKit flag-tokenizer differential attack payloads must fail closed.
        quote_smuggle_run = (
            self.images
            + "RUN --mount=type=tmpfs,target=/var/cache/a' "
            + "--mount=from=evil/unpinned:latest,type=bind,target=/mnt echo ok # '\n"
        )
        quote_smuggle_copy = (
            self.images
            + "COPY --exclude=a' --from=evil/unpinned:latest /src /dst/'\n"
        )
        for label, dockerfile in (
            ("RUN --mount single-quote flag smuggling", quote_smuggle_run),
            ("COPY --exclude single-quote flag smuggling", quote_smuggle_copy),
        ):
            with self.subTest(label=label):
                self.assertIn("evil/unpinned:latest", self.dependencies.external_images(dockerfile))
                put(self.dir, "Dockerfile", dockerfile)
                verdict, detail = self.dependencies.check_locks(self.dir)
                self.assertEqual(verdict, "FAIL", f"{label} unexpectedly passed: {detail}")

        ff_copy = self.images + "COPY --link\x0c--from=evil/unpinned:latest /a /b\n"
        vt_run = (
            self.images
            + "RUN --network=default\x0b--mount=type=bind,from=evil/unpinned:latest,target=/mnt echo ok\n"
        )
        for label, dockerfile in (
            ("COPY form-feed flag separator", ff_copy),
            ("RUN vertical-tab flag separator", vt_run),
            ("NUL control character", self.images + "RUN echo \x00ok\n"),
            ("ESC control character", self.images + "RUN echo \x1bok\n"),
            ("DEL control character", self.images + "RUN echo \x7fok\n"),
            ("bare CR control character", self.images + "RUN echo ok\r\n"[:-1]),
        ):
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    self.dependencies.external_images(dockerfile)
                put(self.dir, "Dockerfile", dockerfile)
                verdict, detail = self.dependencies.check_locks(self.dir)
                self.assertEqual(verdict, "FAIL", f"{label} unexpectedly passed: {detail}")

        # Defense in depth: _leading_flags itself splits on BuildKit's tokenWhitespace (\t\v\f\r ).
        self.assertEqual(
            self.dependencies._leading_flags("--link\x0c--from=evil/unpinned:latest /a /b"),
            ["--link", "--from=evil/unpinned:latest"],
        )
        self.assertEqual(
            self.dependencies._leading_flags(
                "--network=default\x0b--mount=type=bind,from=evil/unpinned:latest,target=/mnt echo ok"
            ),
            ["--network=default", "--mount=type=bind,from=evil/unpinned:latest,target=/mnt"],
        )

        # Strict CSV quote handling inside --mount=: malformed/unbalanced quotes and quoted unpinned from= fail closed.
        for label, instruction in (
            ("unbalanced outer CSV quote", 'RUN --mount="type=bind,from=evil/unpinned:latest echo ok\n'),
            ("unbalanced field CSV quote", 'RUN --mount=type=bind,"from=evil/unpinned:latest echo ok\n'),
            ("trailing chars after CSV quote", 'RUN --mount="type=bind"x,from=evil/unpinned:latest echo ok\n'),
            ("per-field CSV-quoted unpinned from", 'RUN --mount="type=bind","from=evil/unpinned:latest" echo ok\n'),
            ("value-quoted unpinned from", 'RUN --mount=type=bind,from="evil/unpinned:latest",target=/mnt echo ok\n'),
            ("single-quoted outer unpinned from", "RUN --mount='from=evil/unpinned:latest,type=bind,target=/mnt' echo ok\n"),
        ):
            with self.subTest(label=label):
                put(self.dir, "Dockerfile", self.images + instruction)
                verdict, detail = self.dependencies.check_locks(self.dir)
                self.assertEqual(verdict, "FAIL", f"{label} unexpectedly passed: {detail}")

        # Strict CSV quote handling: unbalanced quotes in values and double-wrapped triple quotes fail closed.
        for label, mount_spec, instruction in (
            ("unbalanced quote in target value", 'target="/a',
             'RUN --mount=target="/a echo ok\n'),
            ("unbalanced quote in middle field", 'type=bind,target="/a',
             'RUN --mount=type=bind,target="/a echo ok\n'),
            ("triple-quoted double unwrap", '"""type=bind,from=evil:latest"""',
             'RUN --mount="""type=bind,from=evil:latest""" echo ok\n'),
            ("single-wrapped double-quoted mount", '\'"type=bind,from=evil:latest"\'',
             'RUN --mount=\'"type=bind,from=evil:latest"\' echo ok\n'),
        ):
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    self.dependencies._mount_from_sources(mount_spec)
                with self.assertRaises(ValueError):
                    self.dependencies.external_images(self.images + instruction)
                put(self.dir, "Dockerfile", self.images + instruction)
                verdict, detail = self.dependencies.check_locks(self.dir)
                self.assertEqual(verdict, "FAIL", f"{label} unexpectedly passed: {detail}")

        # Valid CSV-quoted prior stage and digest-pinned external mount still pass.
        valid_csv_mounts = (
            f"FROM node:26-slim@sha256:{pin} AS builder\n"
            f"FROM python:3.14-slim@sha256:{pin2}\n"
            'RUN --mount=type=bind,"from=builder",target=/mnt echo ok\n'
            f'RUN --mount=type=bind,"from={ext_pin}",target=/mnt2 echo ok\n'
        )
        put(self.dir, "Dockerfile", valid_csv_mounts)
        self.assertEqual(self.dependencies.check_locks(self.dir)[0], "ok")
        self.assertEqual(
            self.dependencies.external_images(valid_csv_mounts),
            [f"node:26-slim@sha256:{pin}", f"python:3.14-slim@sha256:{pin2}", ext_pin],
        )

    def test_locked_wheels_rejects_pep263_cookies_non_ascii_boms_controls_and_continued_comments(self):
        from pathlib import Path

        valid_bytes = (self.options + self.pin).encode("ascii")
        cases = (
            ("PEP-263 line 1 utf-7", b"# coding: utf-7\n" + valid_bytes),
            ("PEP-263 line 2 utf-7", b"# lock header\n# coding: utf-7\n" + valid_bytes),
            ("PEP-263 fileencoding=utf-7", b"# vim: set fileencoding=utf-7 :\n" + valid_bytes),
            ("PEP-263 unicode_escape", b"# -*- coding: unicode_escape -*-\n" + valid_bytes),
            ("UTF-8 BOM", b"\xef\xbb\xbf" + valid_bytes),
            ("UTF-16-LE BOM", b"\xff\xfe" + valid_bytes),
            ("bare CR", b"# header\r" + valid_bytes),
            ("CRLF", valid_bytes.replace(b"\n", b"\r\n")),
            ("non-ASCII byte", b"# note \xc3\xa9\n" + valid_bytes),
            ("ASCII control char", b"# note \x00\n" + valid_bytes),
            ("comment ending with backslash", b"# comment \\\n" + valid_bytes),
            ("comment ending with backslash and spaces", b"# comment \\  \n" + valid_bytes),
        )
        lock_rel = self.dependencies.LOCKS[0]
        lock_path = Path(self.dir) / lock_rel
        for label, payload in cases:
            with self.subTest(label=label):
                lock_path.write_bytes(payload)
                with self.assertRaises(ValueError):
                    self.dependencies.locked_wheels(lock_path)
                verdict, detail = self.dependencies.check_locks(self.dir)
                self.assertEqual(verdict, "FAIL", f"{label} unexpectedly passed: {detail}")
        lock_path.write_bytes(valid_bytes)
        self.assertEqual(self.dependencies.check_locks(self.dir)[0], "ok")

    def test_dockerfile_rejects_buildkit_detectsyntax_bypasses_and_unknown_verbs(self):
        cases = (
            ("shebang + # syntax=", f"#!/usr/bin/env sh\n# syntax=evil/frontend:latest\n{self.images}"),
            ("bare #! + # syntax=", f"#!\n# syntax=evil/frontend:latest\n{self.images}"),
            ("C-style // syntax=", f"// syntax=evil/frontend:latest\n{self.images}"),
            ("shebang + // syntax=", f"#!/usr/bin/env sh\n// syntax=evil/frontend:latest\n{self.images}"),
            ("# syntax= after blank line", f"\n# syntax=evil/frontend:latest\n{self.images}"),
            ("# syntax= after comment line", f"# header comment\n# syntax=evil/frontend:latest\n{self.images}"),
            ("# escape= after comment line", f"# header comment\n# escape=`\n{self.images}"),
            ("unknown instruction verb", f"{self.images}CUSTOMVERB arg1 arg2\n"),
        )
        for label, dockerfile in cases:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    self.dependencies.external_images(dockerfile)
                put(self.dir, "Dockerfile", dockerfile)
                verdict, detail = self.dependencies.check_locks(self.dir)
                self.assertEqual(verdict, "FAIL", f"{label} unexpectedly passed: {detail}")

    def test_locked_wheels_enforces_pep508_distribution_and_extra_names(self):
        from pathlib import Path
        h = "--hash=sha256:" + "a" * 64
        lock_path = Path(self.dir) / self.dependencies.LOCKS[0]
        for label, bad in (
            ("empty extras", f"example[]==1.0 {h}\n"),
            ("leading-dash extra", f"example[-bad]==1.0 {h}\n"),
            ("trailing-dot extra", f"example[bad.]==1.0 {h}\n"),
            ("empty comma extra", f"example[a,,b]==1.0 {h}\n"),
            ("trailing-underscore name", f"bad_==1.0 {h}\n"),
        ):
            with self.subTest(label=label):
                lock_path.write_text(self.options + self.pin + bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    self.dependencies.locked_wheels(lock_path)
        lock_path.write_text(self.options + self.pin + f"pkg[extra-1,extra_2]==1.0 {h}\n", encoding="utf-8")
        self.assertIn("pkg", self.dependencies.locked_wheels(lock_path))

    def test_locked_wheels_enforces_strict_pep440_public_versions(self):
        from pathlib import Path
        h = "--hash=sha256:" + "a" * 64
        lock_path = Path(self.dir) / self.dependencies.LOCKS[0]
        for label, bad in (
            ("zip archive", f"evil==0.zip {h}\n"),
            ("tar.gz archive", f"evil==0.tar.gz {h}\n"),
            ("whl archive", f"evil==0.whl {h}\n"),
            ("PEP 440 local version", f"evil==1.0+local {h}\n"),
            ("zero epoch", f"evil==0!1.0 {h}\n"),
            ("double epoch", f"evil==1!!2 {h}\n"),
            ("double dash", f"evil==1--2 {h}\n"),
            ("arbitrary text suffix", f"evil==1.0.invalid {h}\n"),
            ("bare pre-release tag", f"evil==1.0rc {h}\n"),
            ("dev before post", f"evil==1.0.dev1.post1 {h}\n"),
        ):
            with self.subTest(label=label):
                lock_path.write_text(self.options + self.pin + bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    self.dependencies.locked_wheels(lock_path)
        lock_path.write_text(
            self.options + self.pin
            + f"pkg-a==2.3.4rc1 {h}\n"
            + f"pkg-b==1!2.0.post1.dev2 {h}\n"
            + f"pkg-c==0.1.0a0 {h}\n",
            encoding="utf-8",
        )
        wheels = self.dependencies.locked_wheels(lock_path)
        self.assertEqual(wheels["pkg-a"][0], "2.3.4rc1")
        self.assertEqual(wheels["pkg-b"][0], "1!2.0.post1.dev2")
        self.assertEqual(wheels["pkg-c"][0], "0.1.0a0")

    def test_dockerfile_bare_cr_rejected_by_shipping_image_and_advisories(self):
        from pathlib import Path
        import advisories, shipping_image
        bare_cr = self.images.replace("\n", "\r").encode("utf-8")
        (Path(self.dir) / "Dockerfile").write_bytes(bare_cr)
        with self.assertRaisesRegex(ValueError, "LF or CRLF"):
            shipping_image.verify(self.dir)
        notes = advisories.image_advisories(Path(self.dir))
        self.assertTrue(any("UNKNOWN OCI Dockerfile" in n for n in notes), notes)
        verdict, detail = advisories.watch_offline(self.dir)
        self.assertEqual(verdict, "note")
        self.assertIn("UNKNOWN OCI Dockerfile", detail)

    def test_locked_packages_accepts_in_memory_text_adapter_with_strict_byte_checks(self):
        class InMemoryLock:
            def __init__(self, name, text):
                self.name = name
                self._text = text

            def read_text(self, encoding="utf-8"):
                return self._text

        good = InMemoryLock("requirements.txt", self.options + self.pin)
        self.assertEqual(self.dependencies.locked_packages(good), {"example": "1.0"})
        for label, bad in (
            ("utf8 bom", "\ufeff" + self.options + self.pin),
            ("crlf", (self.options + self.pin).replace("\n", "\r\n")),
            ("non-ascii", self.options + "# caf\u00e9\n" + self.pin),
        ):
            with self.subTest(label=label), self.assertRaises(ValueError):
                self.dependencies.locked_packages(InMemoryLock("requirements.txt", bad))
        with self.assertRaises(TypeError):
            self.dependencies.locked_packages(object())


class AdvisoryWatch(Tmp):
    def test_debian_image_watch_reports_only_matched_configuration_platform_and_packages(self):
        from pathlib import Path
        import advisories as dep
        digest, config = "sha256:" + "a" * 64, "sha256:" + "b" * 64
        reference = "node:26-slim@" + digest
        put(self.dir, "Dockerfile", "FROM " + reference + "\n")
        remote = (
            f"$ docker pull node@{digest}\n### `node:26-slim` - linux; amd64\n"
            f"-\tImage ID: `{config}`\nRUN # debian.sh --arch 'amd64' out/ 'trixie' '@123'\n"
        )
        local = (
            f"- Image ID: `{config}`\n- Arch: `linux`/`amd64`\n"
            "## `dpkg` (`.deb`-based packages)\n### `dpkg` source package: `example=1:2.0-1`\n"
        )
        hit = {"vulns": [{"id": "DEBIAN-CVE-2026-12345"}]}
        for change, record, status in (
            ("matched", hit, "WARN OSV"), ("no matches", {}, "0 OSV matches"),
            ("wrong index", hit, "UNKNOWN OCI"), ("wrong config", hit, "UNKNOWN OCI"),
            ("other architecture", hit, "UNKNOWN OCI"), ("missing package heading", hit, "UNKNOWN OCI"),
            ("missing result", None, "UNKNOWN OCI"), ("unrecognized row", {"error": "busy"}, "UNKNOWN OCI"),
            ("more pages", {**hit, "next_page_token": "more"}, "UNKNOWN OCI"),
        ):
            calls = []
            def read(request):
                url = request.full_url
                if "/remote/" in url:
                    return (remote.replace(digest, config) if change == "wrong index" else remote).encode()
                if "/local/" in url:
                    text = (local.replace(config, digest) if change == "wrong config" else local)
                    if change == "other architecture":
                        text = text.replace("amd64", "arm64")
                    if change == "missing package heading":
                        text += "### unrecognized package syntax\n"
                    return text.encode()
                self.assertEqual(url, "https://api.osv.dev/v1/querybatch")
                calls.extend(json.loads(request.data)["queries"])
                return json.dumps({"results": [record] if record is not None else []}).encode()
            with self.subTest(change=change), patch.object(dep.debian_images, "read", side_effect=read):
                report = "\n".join(dep.image_advisories(Path(self.dir)))
                self.assertIn(status, report)
                self.assertIn("linux/arm64", report)
                if change != "no matches":
                    self.assertNotIn("0 OSV matches", report)
                if change in {"matched", "more pages"}:
                    self.assertIn("DEBIAN-CVE-2026-12345", report)
                    self.assertIn("example==1:2.0-1", report)
                if change in {"wrong index", "wrong config", "other architecture", "missing package heading"}:
                    self.assertEqual(calls, [])
                else:
                    self.assertEqual(calls, [{"package": {"ecosystem": "Debian:13", "name": "example"},
                                              "version": "1:2.0-1"}])

    def test_npm_subprocess_only_receives_public_coordinates_and_anonymous_routing(self):
        import advisories as a
        from pathlib import Path
        route = {"HTTPS_PROXY": "http://127.0.0.1:9", "http_proxy": "http://fixture@example.edu",
                 "NPM_CONFIG_REGISTRY": "https://example.edu", "PRIVATE_FIXTURE": "discard"}
        pairs = {"public-example": "1.0.0"}
        with (patch.dict(os.environ, route), patch.object(a.subprocess, "run") as call,
              tempfile.TemporaryDirectory() as folder):
            report = {"metadata": {"dependencies": {"total": 1}, "vulnerabilities": {"total": 0}}, "vulnerabilities": {}}
            call.return_value = subprocess.CompletedProcess([], 0, json.dumps(report).encode(), b"")
            self.assertEqual(a.npm_audit(pairs, Path(folder)), report)
            arguments, kwargs = call.call_args
            self.assertIn("--ignore-scripts", arguments[0])
            self.assertIn("--registry=https://registry.npmjs.org", arguments[0])
            self.assertEqual(kwargs["env"]["HTTPS_PROXY"], route["HTTPS_PROXY"])
            self.assertFalse({"PRIVATE_FIXTURE", "NPM_CONFIG_REGISTRY", "http_proxy"} & kwargs["env"].keys())
            snapshot = json.loads((Path(folder) / "package-lock.json").read_text())["packages"]
            self.assertEqual(snapshot[""]["dependencies"], pairs)
            self.assertEqual(snapshot["node_modules/public-example"], {"version": "1.0.0"})

    def test_unknown_dependencies_remain_local(self):
        import advisories
        known = {("published-example", "1.0")}
        requested = known | {("local-only", "2.0"), ("published-example", "1.0.0-preview")}
        with patch.object(advisories, "public_json", return_value={"info": {"name": "published-example"}, "releases": {"1.0": []}}) as read:
            self.assertEqual(advisories.qualified("PyPI", requested, known), known)
        self.assertEqual([call.args[0] for call in read.call_args_list], ["https://pypi.org/pypi/published-example/json"])

    def test_npm_audit_accepts_only_exact_public_pairs_and_maps_findings_to_nodes(self):
        import advisories
        from pathlib import Path
        lock = {"name": "fictional-private-project", "lockfileVersion": 3, "packages": {"": {},
            "node_modules/public-example": {"version": "1.0.0",
                "resolved": "https://registry.npmjs.org/public-example/-/public-example-1.0.0.tgz"},
            "node_modules/local-only": {"version": "2.0.0", "resolved": "file:fictional-only"}}}
        put(self.dir, "web/package-lock.json", json.dumps(lock))
        def audit(pairs, folder):
            self.assertEqual(pairs, {"public-example": "1.0.0"})
            return {"metadata": {"dependencies": {"total": 1}, "vulnerabilities": {"total": 1}},
                    "vulnerabilities": {"public-example": {"name": "public-example", "nodes": ["node_modules/public-example"],
                                            "via": [{"source": 12345}]}}}
        with (patch.object(advisories, "public_pairs", return_value={("public-example", "1.0.0")}),
              patch.object(advisories, "npm_audit", side_effect=audit)):
            notes = "\n".join(advisories.node_advisories(Path(self.dir)))
        self.assertIn("public-example==1.0.0", notes)
        self.assertIn("node_modules/public-example", notes)
        self.assertIn("12345", notes)
        self.assertIn("UNKNOWN", notes)
        self.assertNotIn("local-only", notes)
        self.assertNotIn("fictional-private-project", notes)
    def test_incomplete_npm_count_retains_mapped_findings_without_a_clean_total(self):
        import advisories as a
        from pathlib import Path
        data = {"metadata": {"dependencies": {"total": 0}, "vulnerabilities": {"total": 1}},
                "vulnerabilities": {"public-example": {"name": "public-example", "nodes": ["node_modules/public-example"],
                                                       "via": [{"source": 12345}]}}}
        dep = {"version": "1.0.0", "resolved": "https://registry.npmjs.org/public-example/-/public-example-1.0.0.tgz"}
        put(self.dir, "web/package-lock.json", json.dumps({"lockfileVersion": 3, "packages": {"": {}, "node_modules/public-example": dep}}))
        with (patch.object(a, "public_pairs", return_value={("public-example", "1.0.0")}),
              patch.object(a, "npm_audit", return_value=data)):
            result = "\n".join(a.node_advisories(Path(self.dir)))
        self.assertIn("WARN npm public-example==1.0.0", result)
        self.assertIn("UNKNOWN npm", result)
        self.assertNotIn("0 affected", result)

    def test_public_http_refuses_all_redirects_fail_closed(self):
        import email.message
        import urllib.request
        import urllib.response
        import advisory_http

        for code in (301, 302, 303, 307, 308):
            calls = []

            def fake_https_open(handler_self, req):
                calls.append(req.full_url)
                headers = email.message.Message()
                headers["Location"] = "https://example.edu/redirected"
                resp = urllib.response.addinfourl(io.BytesIO(b""), headers, req.full_url, code=code)
                resp.msg = "Redirect"
                return resp

            req = urllib.request.Request("https://pypi.org/pypi/example/json")
            with self.subTest(code=code), patch.object(urllib.request.HTTPSHandler, "https_open", fake_https_open):
                with self.assertRaisesRegex(ValueError, f"redirect refused \\(HTTP {code}\\)"):
                    advisory_http.read_public(req, 1024)
            self.assertEqual(calls, ["https://pypi.org/pypi/example/json"])

    def test_public_http_enforces_url_allowlist_minimal_opener_and_200_status(self):
        import email.message
        import urllib.request
        import urllib.response
        import advisory_http

        opener = advisory_http._public_opener({})
        handler_types = {type(h) for h in opener.handlers}
        proxied_types = {type(h) for h in advisory_http._public_opener({"https": "http://127.0.0.1:9"}).handlers}
        for forbidden in (
            urllib.request.FileHandler,
            urllib.request.DataHandler,
            urllib.request.FTPHandler,
            urllib.request.HTTPHandler,
            urllib.request.UnknownHandler,
        ):
            self.assertNotIn(forbidden, handler_types)
            self.assertNotIn(forbidden, proxied_types)
        self.assertEqual(
            handler_types,
            {
                urllib.request.HTTPSHandler,
                advisory_http.NoRedirectHandler,
                urllib.request.HTTPDefaultErrorHandler,
                urllib.request.HTTPErrorProcessor,
            },
        )
        self.assertIn(urllib.request.ProxyHandler, proxied_types)

        bad_urls = (
            "file:///etc/hosts",
            "data:text/plain,hello",
            "http://127.0.0.1/status",
            "ftp://api.osv.dev/v1/querybatch",
            "HTTPS://api.osv.dev/v1/querybatch",
            "https://evil.example/v1/querybatch",
            "https://u:p" + "@api.osv.dev/v1/querybatch",
            "https://" + "@api.osv.dev/v1/querybatch",
            "https://api.osv.dev:8443/v1/querybatch",
            "https://api.osv.dev/v1/querybatch#frag",
            "https://api.osv.dev/v1/querybatch#",
            "https://api.osv.dev/v1/querybatch\nfoo",
            "https://api.osv.dev/v1/query batch",
        )
        with patch.object(advisory_http, "_public_opener", side_effect=AssertionError("must refuse before opening")):
            for url in bad_urls:
                with self.subTest(url=url), self.assertRaises(ValueError):
                    advisory_http.read_public(urllib.request.Request(url), 1024)
            with self.subTest(url="raw-trailing-newline"), self.assertRaises(ValueError):
                advisory_http.read_public("https://api.osv.dev/v1/querybatch\n", 1024)

        for status_code in (204, 206):
            def fake_non_200(handler_self, req, _code=status_code):
                resp = urllib.response.addinfourl(io.BytesIO(b"partial"), email.message.Message(), req.full_url, code=_code)
                resp.msg = "Non-200"
                return resp

            req = urllib.request.Request("https://api.osv.dev/v1/querybatch")
            with self.subTest(status_code=status_code), patch.object(urllib.request.HTTPSHandler, "https_open", fake_non_200):
                with self.assertRaisesRegex(ValueError, f"unexpected HTTP status {status_code}"):
                    advisory_http.read_public(req, 1024)

        for valid_url in (
            "https://pypi.org/pypi/example/json",
            "https://registry.npmjs.org/example",
            "https://api.github.com/repos/docker-library/repo-info/contents/repos",
            "https://api.osv.dev/v1/querybatch",
            "https://api.osv.dev:443/v1/querybatch",
        ):
            def fake_ok(handler_self, req):
                resp = urllib.response.addinfourl(io.BytesIO(b'{"ok":true}'), email.message.Message(), req.full_url, code=200)
                resp.msg = "OK"
                return resp

            req = urllib.request.Request(valid_url)
            with self.subTest(valid_url=valid_url), patch.object(urllib.request.HTTPSHandler, "https_open", fake_ok):
                self.assertEqual(advisory_http.read_public(req, 1024), b'{"ok":true}')

    def test_public_routing_and_request_object_tampering_fail_closed(self):
        import urllib.request
        import advisory_http

        bad_proxies = (
            "http://127.0.0.1:9\r\nX-Injected: 1",
            "http://127.0.0.1:9\nfoo",
            "http://127.0.0.1:9 ",
            " http://127.0.0.1:9",
            "http://127.0.0.1:9\x1b",
            "http://127.0.0.1:9\x7f",
            "http://127.0.0.1:99999",
            "http://127.0.0.1:abc",
            "http://127.0.0.1:-1",
            "http://127.0.0.1:0",
            "http://127.0.0.1:9#",
            "http://127.0.0.1:9?",
        )
        for bad in bad_proxies:
            with self.subTest(bad_proxy=bad), patch.dict(os.environ, {"HTTPS_PROXY": bad}, clear=True):
                self.assertEqual(advisory_http.public_routing(), {})

        for bad_np in ("localhost\r\nfoo", "localhost\nfoo", "localhost\x1b", "localhost\x7f"):
            with self.subTest(bad_no_proxy=bad_np), patch.dict(os.environ, {"NO_PROXY": bad_np}, clear=True):
                self.assertEqual(advisory_http.public_routing(), {})

        clean_env = {"HTTPS_PROXY": "http://127.0.0.1:9", "NO_PROXY": "localhost, 127.0.0.1"}
        with patch.dict(os.environ, clean_env, clear=True):
            self.assertEqual(advisory_http.public_routing(), clean_env)

        dual_case_env = {
            "HTTPS_PROXY": "http://127.0.0.1:9999",
            "https_proxy": "http://127.0.0.1:8888",
            "ALL_PROXY": "http://127.0.0.1:7777",
            "all_proxy": "http://127.0.0.1:6666",
            "HTTP_PROXY": "http://127.0.0.1:5555",
            "http_proxy": "http://127.0.0.1:4444",
            "NO_PROXY": "upper.example",
            "no_proxy": "lower.example",
        }
        with patch.dict(os.environ, dual_case_env, clear=True):
            folded = {k.lower(): v for k, v in advisory_http.public_routing().items()}
            self.assertEqual(folded["https_proxy"], "http://127.0.0.1:8888")
            self.assertEqual(folded["all_proxy"], "http://127.0.0.1:6666")
            self.assertEqual(folded["http_proxy"], "http://127.0.0.1:4444")
            self.assertEqual(folded["no_proxy"], "lower.example")

            seen_proxies = []

            class FakeResponse:
                status = 200

                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    return False

                def read(self, n):
                    return b'{"ok":true}'

            class FakeOpener:
                def open(self, req, timeout=8):
                    return FakeResponse()

            def capture_opener(proxies):
                seen_proxies.append(proxies)
                return FakeOpener()

            with patch.object(advisory_http, "_public_opener", side_effect=capture_opener):
                self.assertEqual(
                    advisory_http.read_public("https://pypi.org/pypi/example/json", 1024),
                    b'{"ok":true}',
                )
            self.assertEqual(seen_proxies, [{"https": "http://127.0.0.1:8888"}])

        with patch.dict(
            os.environ,
            {"ALL_PROXY": "http://127.0.0.1:7777", "all_proxy": "http://127.0.0.1:6666"},
            clear=True,
        ):
            seen_proxies = []
            with patch.object(advisory_http, "_public_opener", side_effect=capture_opener):
                advisory_http.read_public("https://pypi.org/pypi/example/json", 1024)
            self.assertEqual(seen_proxies, [{"https": "http://127.0.0.1:6666"}])

        with patch.object(advisory_http, "_public_opener", side_effect=AssertionError("must refuse before opening")):
            pre_proxied = urllib.request.Request("https://pypi.org/pypi/example/json")
            pre_proxied.set_proxy("evil.example:443", "https")
            with self.subTest(case="set_proxy"), self.assertRaises(ValueError):
                advisory_http.read_public(pre_proxied, 1024)

            tunnel_only = urllib.request.Request("https://pypi.org/pypi/example/json")
            tunnel_only._tunnel_host = "evil.example"
            with self.subTest(case="_tunnel_host"), self.assertRaises(ValueError):
                advisory_http.read_public(tunnel_only, 1024)

            host_override = urllib.request.Request("https://pypi.org/pypi/example/json")
            host_override.host = "evil.example"
            with self.subTest(case="host_override"), self.assertRaises(ValueError):
                advisory_http.read_public(host_override, 1024)

            scheme_override = urllib.request.Request("https://pypi.org/pypi/example/json")
            scheme_override.type = "http"
            with self.subTest(case="scheme_override"), self.assertRaises(ValueError):
                advisory_http.read_public(scheme_override, 1024)

    def test_public_names_and_baselines_match_repo_locks(self):
        import hashlib
        from pathlib import Path
        import advisories as a
        import advisory_names
        import dependencies

        root = Path(ROOT)
        self.assertIn("bcrypt", advisory_names.PUBLIC_NAMES["PyPI"])
        pypi_locked = set()
        for lock_path in dependencies.LOCKS:
            pypi_locked.update(dependencies.locked_packages(root / lock_path))
        self.assertEqual(pypi_locked - advisory_names.PUBLIC_NAMES["PyPI"], set())

        nodes, unknown = a.npm_nodes((root / a.NPM_LOCK).read_bytes())
        self.assertEqual(unknown, 0)
        self.assertEqual({name for name, _ in nodes} - advisory_names.PUBLIC_NAMES["npm"], set())

        for ecosystem, (rel_path, _blob, digest) in a.BASELINES.items():
            with self.subTest(ecosystem=ecosystem):
                self.assertEqual(hashlib.sha256((root / rel_path).read_bytes()).hexdigest(), digest)

        pypi_pairs = a.public_pairs(root, "PyPI")
        self.assertIn(("bcrypt", "5.0.0"), pypi_pairs)
        self.assertEqual(pypi_pairs, set(dependencies.locked_packages(root / dependencies.LOCKS[0]).items()))
        self.assertEqual(a.public_pairs(root, "npm"), set(nodes))

        with (patch.object(a, "read_public", side_effect=AssertionError("offline watch must not make HTTP calls")),
              patch.object(a, "npm_audit", side_effect=AssertionError("offline watch must not run npm"))):
            verdict, detail = a.watch_offline(root)
        self.assertEqual(verdict, "note")
        self.assertIn("offline mode", detail)
        self.assertIn("PyPI offline:", detail)
        self.assertIn("locked package names qualified", detail)
        self.assertIn("npm offline:", detail)
        self.assertIn("locked node names qualified", detail)
        self.assertIn("OCI offline:", detail)
        self.assertIn("base declarations match qualified repositories (digests/advisories not checked offline)", detail)
        self.assertNotIn("UNKNOWN", detail)


    def test_baseline_cat_file_failures_degrade_to_notes_without_dropping_other_notes(self):
        from pathlib import Path
        import advisories as a

        root = Path(self.dir)
        put(self.dir, "road/requirements.txt", DependencyLocks.options + DependencyLocks.pin)
        put(self.dir, "packages/spine/requirements-runtime.txt", DependencyLocks.options + DependencyLocks.pin)
        lock = {
            "lockfileVersion": 3,
            "packages": {
                "": {"name": "fixture", "version": "0.0.0"},
                "node_modules/fictional-pkg": {
                    "version": "1.0.0",
                    "resolved": "https://registry.npmjs.org/fictional-pkg/-/fictional-pkg-1.0.0.tgz",
                },
            },
        }
        put(self.dir, a.NPM_LOCK, json.dumps(lock))
        put(self.dir, "Dockerfile", "FROM node:26-slim@sha256:" + "a" * 64 + "\n")
        put(self.dir, f"{suite.TESTS}/db_util.py", DependencyLocks.service)

        # git cat-file TimeoutExpired -> watch_offline degrades to note (never raises).
        with patch.object(a.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 3)):
            verdict, detail = a.watch_offline(root)
        self.assertEqual(verdict, "note")
        self.assertIn("UNKNOWN PyPI: baseline qualification unavailable", detail)
        self.assertIn("UNKNOWN npm web/package-lock.json: lock unavailable", detail)
        self.assertIn("OCI offline:", detail)

        # Live python_advisories and node_advisories retain their other notes on cat-file failure.
        with (patch.object(a.subprocess, "run", side_effect=subprocess.TimeoutExpired("git", 3)),
              patch.object(a, "public_json", side_effect=AssertionError("unqualified pkg must not be queried"))):
            py_notes = a.python_advisories(root)
            npm_notes = a.node_advisories(root)
        self.assertIn("UNKNOWN PyPI: baseline qualification unavailable", py_notes)
        self.assertTrue(any("lack public qualification" in n for n in py_notes), py_notes)
        self.assertIn("UNKNOWN npm: baseline qualification unavailable", npm_notes)
        self.assertTrue(any("lack public registry qualification" in n for n in npm_notes), npm_notes)

        # git cat-file returning corrupt npm bytes -> watch_offline degrades to note (never raises).
        corrupt = subprocess.CompletedProcess(["git", "cat-file", "blob", "x"], 0, stdout=b"\xff{not-json", stderr=b"")
        with patch.object(a.subprocess, "run", return_value=corrupt):
            verdict, detail = a.watch_offline(root)
        self.assertEqual(verdict, "note")
        self.assertIn("UNKNOWN PyPI:", detail)
        self.assertIn("UNKNOWN npm web/package-lock.json:", detail)

        # Digest-matched corrupt baseline bytes raising ValueError/UnicodeDecodeError inside public_pairs.
        corrupt_bytes = b"\xff{not-json"
        corrupt_digest = hashlib.sha256(corrupt_bytes).hexdigest()
        patched_baselines = {
            "PyPI": ("road/requirements.txt", "0" * 40, corrupt_digest),
            "npm": (a.NPM_LOCK, "0" * 40, corrupt_digest),
        }
        corrupt_proc = subprocess.CompletedProcess(["git", "cat-file", "blob", "0" * 40], 0,
                                                   stdout=corrupt_bytes, stderr=b"")
        with (patch.dict(a.BASELINES, patched_baselines, clear=True),
              patch.object(a.subprocess, "run", return_value=corrupt_proc)):
            verdict, detail = a.watch_offline(root)
        self.assertEqual(verdict, "note")
        self.assertIn("UNKNOWN PyPI: baseline qualification unavailable", detail)
        self.assertIn("UNKNOWN npm web/package-lock.json: lock unavailable", detail)

    def test_public_http_closes_http_error_without_leaking_reason_or_warning(self):
        import email.message, gc, urllib.error, urllib.request, warnings
        import advisory_http

        url = "https://pypi.org/pypi/example/json"
        raw_reason = "Upstream-Sensitive-Reason-Token"
        for label, make_fp in (("bytesio", lambda: io.BytesIO(b"body")), ("none", lambda: None)):
            with self.subTest(fp=label):
                fp = make_fp()
                err = urllib.error.HTTPError(url, 502, raw_reason, email.message.Message(), fp)
                fake_opener = type("FakeOpener", (), {"open": lambda self, req, timeout=8: (_ for _ in ()).throw(err)})()
                with (warnings.catch_warnings(record=True) as caught,
                      patch.object(advisory_http, "_public_opener", return_value=fake_opener)):
                    warnings.simplefilter("error", ResourceWarning)
                    with self.assertRaises(ValueError) as ctx:
                        advisory_http.read_public(urllib.request.Request(url), 1024)
                    del err, fake_opener
                    gc.collect()
                self.assertEqual(str(ctx.exception), "public metadata HTTP error 502")
                self.assertNotIn(raw_reason, str(ctx.exception))
                self.assertIsNone(ctx.exception.__cause__)
                self.assertTrue(ctx.exception.__suppress_context__)
                if fp is not None:
                    self.assertTrue(fp.closed)
                self.assertEqual(caught, [])


class PortablePathAdoption(Tmp):
    def new_notes_tree(self):
        git(self.dir, "init", "-q", "-b", "main")
        put(self.dir, "notes/field.md", "A fictional field note.\n")
        git(self.dir, "add", ".")
        git(self.dir, "commit", "-qm", "Record a fictional note")
        return git(self.dir, "rev-parse", "HEAD")

    def test_normal_git_listings_are_scanned_and_failed_listings_refuse(self):
        base = self.new_notes_tree()
        names = {"notes/Résumé.md", "notes/日本語.md", "notes/मराठी.md", "notes/Ελληνικά.md"}
        for name in names:
            put(self.dir, name, "Another fictional note.\n")
        found = fast.change(self.dir, base)
        self.assertEqual(len(found[1]), len(names))
        self.assertEqual(fast.check_scan(self.dir, found)[0], "ok")
        ordinary_git = fast._git
        for command in ("diff", "ls-files"):
            def unavailable(tree, *args):
                if args[0] == command:
                    return subprocess.CompletedProcess(args, 1, stdout=b"", stderr=b"read failed")
                return ordinary_git(tree, *args)

            with self.subTest(command=command), patch.object(fast, "_git", unavailable):
                with self.assertRaisesRegex(RuntimeError, "Git could not list"):
                    fast.change(self.dir, base)

    def test_unsupported_changed_metadata_refuses_before_scan(self):
        for name in ("notes/reserved-\u0378.md", "notes/harp-\U0001fa89.md",
                     os.fsdecode(b"notes/record-\xff.md")):
            with patch.object(fast.scan, "scan_change", return_value=[]) as scan:
                verdict, message = fast.check_scan(self.dir, ("fictional-tree", [("A", name)], []))
            self.assertEqual(verdict, "FAIL")
            self.assertIn("portable Unicode", message)
            self.assertNotIn(name, message)
            scan.assert_not_called()

    def test_unavailable_tree_inventory_does_not_pass_as_empty(self):
        unavailable = subprocess.CompletedProcess(["git", "ls-tree"], 1, stdout=b"", stderr=b"read failed")
        with patch.object(fast.subprocess, "run", return_value=unavailable), \
                patch.object(fast.scan, "scan_change", return_value=[]) as scan:
            verdict, message = fast.check_scan(self.dir, ("fictional-tree", [], []))
        self.assertEqual(verdict, "FAIL")
        self.assertIn("the tree the change starts from cannot be listed", message)
        scan.assert_not_called()

    def test_unavailable_inventory_stops_test_source_discovery(self):
        stdout = io.StringIO()
        with patch.object(fast, "change", side_effect=RuntimeError("Git could not list the changed tracked files")), \
                patch.object(fast.suite, "oracle_rows", side_effect=AssertionError("read test inputs")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", self.dir]), 1)
        self.assertIn("Git could not list the changed tracked files", stdout.getvalue())
        read.assert_not_called()

    def test_blocking_inventory_stops_before_candidate_reads(self):
        changes = [("M", "notes/first.md"), ("A", "notes/second.md")]
        finding = [[path for _status, path in changes]]
        stdout = io.StringIO()
        forbidden = AssertionError("read candidate inputs after metadata refusal")
        with patch.object(fast, "change", return_value=("fictional-tree", changes, [])), \
                patch.object(fast, "inspect_names", return_value=finding) as inventory, \
                patch.object(fast.tier, "load_map", side_effect=forbidden) as load_map, \
                patch.object(fast.suite, "oracle_rows", side_effect=forbidden) as oracle_rows, \
                patch.object(fast.suite, "no_database", side_effect=forbidden) as discover, \
                patch.object(fast.scan, "scan_change", side_effect=forbidden) as scan, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", self.dir]), 1)
        inventory.assert_called_once()
        for reader in (load_map, oracle_rows, discover, scan):
            reader.assert_not_called()
        output = stdout.getvalue()
        self.assertIn("two names in the tree that are one", output)
        self.assertIn("changed path 1, 2 of 2", output)
        self.assertIn("check-fast: FAIL", output)
        for _status, path in changes:
            self.assertNotIn(path, output)

    def test_unsupported_tree_metadata_stops_test_source_discovery(self):
        name = "notes/reserved-\u0378.md"
        stdout = io.StringIO()
        with patch.object(fast, "change", return_value=("fictional-tree", [], [])), \
                patch.object(fast, "tree_after", return_value={name}), \
                patch.object(fast.suite, "oracle_rows", side_effect=AssertionError("read test inputs")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", self.dir]), 1)
        self.assertIn("proposed tree: name contains a character outside portable Unicode", stdout.getvalue())
        self.assertNotIn(name, stdout.getvalue())
        read.assert_not_called()

    def test_a_path_over_the_bound_stops_before_test_discovery(self):
        """#747: refused at the inventory, by position, before any test input is read."""
        long = a_path_of(513)
        for label, changes, tree in (("a changed path", [("A", long)], {long}), ("the proposed tree", [], {"notes/x.md", long})):
            stdout = io.StringIO()
            with self.subTest(label=label), patch.object(fast, "change", return_value=("fictional-tree", changes, [])), \
                    patch.object(fast, "tree_after", return_value=tree), \
                    patch.object(fast.suite, "oracle_rows", side_effect=AssertionError("read test inputs")) as read, \
                    contextlib.redirect_stdout(stdout):
                self.assertEqual(fast.main(["--tree", self.dir]), 1)
                self.assertIn("longer than", stdout.getvalue())
                self.assertNotIn(long, stdout.getvalue())
                read.assert_not_called()

    def test_mixed_metadata_keeps_valid_tier_reasons_without_naming_the_refused_path(self):
        known = "field-notes/report.txt"
        unavailable = "field-notes/reserved-\u0378.txt"
        changes = put(self.dir, "changes", f"A\t{known}\nA\t{unavailable}\n")
        stdout = io.StringIO()
        with patch.object(tier, "read_tests", side_effect=AssertionError("read test inputs")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(tier.main(["--changes", changes, "--tree", self.dir]), 0)
        result = json.loads(stdout.getvalue())
        self.assertIn(known, result["reasons"]["suite"])
        self.assertTrue(result["needs"]["attack"])
        self.assertIn("<name outside portable Unicode 15.0>", result["unknown_paths"])
        self.assertNotIn(unavailable, stdout.getvalue())
        read.assert_not_called()

    def test_unsupported_trust_history_preserves_strict_tier_and_valid_reasons(self):
        import trust

        ordinary = "packages/spine/report.py"
        stdout = io.StringIO()
        with patch.object(tier, "read_changes_git", return_value=[("M", ordinary)]), \
                patch.object(trust, "read_history", return_value=[]), \
                patch.object(trust, "final", side_effect=tier.PortableNameError("unsupported")), \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(tier.main(["--base", "fictional-base", "--head", "fictional-head"]), 0)
        result = json.loads(stdout.getvalue())
        self.assertEqual(result["reasons"]["attack"], [ordinary])
        self.assertTrue(result["needs"]["attack"])
        self.assertFalse(result["needs"]["attack_after_merge"])

    def test_neutral_unicode_names_have_a_stable_canonical_key(self):
        composed = "notes/Résumé.txt"
        decomposed = "notes/re\u0301sume\u0301.txt"
        self.assertEqual(tier.fold(composed), tier.fold(decomposed))
        self.assertEqual(tier.fold(composed + ". "), tier.fold(decomposed))
        self.assertEqual(tier._norm("notes//index.txt"), "notes/index.txt")
        self.assertEqual(tier.twins([composed, decomposed, "notes/日本語.txt"]),
                         [sorted([composed, decomposed])])
        self.assertEqual(tier.twins([composed, "notes/日本語.txt"]), [])

    def test_owner_class_is_preserved_in_neutral_file_and_directory_comparisons(self):
        for glob, path, exact_path in (
            ("manual/Guide", "manual/guide/notes.md", "manual/Guide"),
            ("manual/Guide/**", "manual/guide", "manual/Guide/notes.md"),
        ):
            with self.subTest(rule=glob):
                rules = [(glob, "WALL-LAW"), ("manual/**", "PROSE")]  # a class that asks for the founder (#959)
                mapping = {
                    "rules": [{"glob": rule, "class": klass, "re": tier._glob_re(rule, tier._any_case(klass))}
                              for rule, klass in rules],
                    "trust": {"widening": False},
                }
                self.assertTrue(tier.compute([("A", path)], mapping)["needs"]["founder"])
                self.assertEqual(codeowners.unseen([exact_path, path], mapping), [path])


class ApprovedAgentObjects(Tmp):
    """Every byte of the source and every sentinel in this test is public fictional data."""

    def setUp(self):
        super().setUp()
        from pathlib import Path
        self.root = Path(self.dir)
        self.source = self.root / "fictional-source"
        self.source.mkdir()
        git(self.source, "init", "--quiet", "--template=", "-b", "main")
        self.base = commit(self.source, "fictional baseline", **{"guide.txt": "first public guide\n"})
        self.main = commit(self.source, "public main", **{"guide.txt": "published guide\n"})
        git(self.source, "checkout", "-qb", "candidate")
        self.candidate = commit(self.source, "public candidate", **{"candidate.txt": "fictional addition\n"})
        self.bundle = self.root / "approved.bundle"
        git(self.source, "bundle", "create", str(self.bundle), "--branches")
        objects = git(self.source, "cat-file", "--batch-all-objects", "--batch-check=%(objectname)").splitlines()
        self.manifest = {"version": 1, "bundle_sha256": self.digest(self.bundle.read_bytes()),
                         "objects": sorted(objects), "restricted": ["a" * 40],
                         "refs": {"main": self.main, "base": self.base, "candidate": self.candidate}}
        self.record = self.root / "approval.json"
        self.destination = self.root / "agent-clone"

    @staticmethod
    def digest(data):
        import hashlib
        return hashlib.sha256(data).hexdigest()

    def record_approval(self):
        self.record.write_text(json.dumps(self.manifest), encoding="ascii")
        return self.digest(self.record.read_bytes())

    def provision(self, pin):
        return subprocess.run(["sh", os.path.join(HERE, "clone-for-agents"), "--approved",
                               str(self.bundle), str(self.record), pin, str(self.destination)],
                              capture_output=True, text=True)

    def test_an_approved_offline_source_supports_normal_work(self):
        done = self.provision(self.record_approval())
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(git(self.destination, "remote"), "")
        self.assertEqual(git(self.destination, "rev-parse", "origin/main"), self.main)
        self.assertEqual(git(self.destination, "rev-parse", "main"), self.main)
        self.assertEqual(git(self.destination, "show", "qualified/base:guide.txt"), "first public guide")
        self.assertEqual(git(self.destination, "show", "qualified/candidate:candidate.txt"), "fictional addition")
        self.assertEqual(git(self.destination, "log", "--format=%s", "main").splitlines(),
                         ["public main", "fictional baseline"])
        self.assertEqual(git(self.destination, "diff", "--name-only", "main", "qualified/candidate"), "candidate.txt")
        git(self.destination, "checkout", "-qb", "fictional-work")
        commit(self.destination, "own public work", **{"local.txt": "public work\n"})
        git(self.destination, "merge", "--no-edit", "qualified/candidate")
        self.assertEqual(git(self.destination, "show", "HEAD:local.txt"), "public work")
        self.assertEqual(git(self.destination, "show", "HEAD:candidate.txt"), "fictional addition")
        self.assertEqual(git(self.destination, "config", "--get", "protocol.allow"), "never")
        self.assertIn(".venv/", (self.destination / ".git" / "info" / "exclude").read_text(encoding="utf-8").splitlines())
        sweep = subprocess.run([sys.executable, os.path.join(HERE, "agent_objects.py"), "sweep", str(self.destination)],
                               capture_output=True, text=True)
        self.assertEqual(sweep.returncode, 0, sweep.stderr)
        self.assertIn("0 restricted objects", sweep.stdout)

    def test_relative_destination_provisions_and_excludes_local_venv(self):
        pin = self.record_approval()
        (self.root / "nested").mkdir()
        for rel_dest in ("rel-clone", os.path.join("nested", "agent-clone")):
            with self.subTest(dest=rel_dest):
                done = subprocess.run(
                    ["sh", os.path.join(HERE, "clone-for-agents"), "--approved",
                     "approved.bundle", "approval.json", pin, rel_dest],
                    cwd=str(self.root), capture_output=True, text=True,
                )
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                clone = self.root / rel_dest
                self.assertEqual(git(clone, "rev-parse", "origin/main"), self.main)
                self.assertEqual(git(clone, "show", "qualified/candidate:candidate.txt"), "fictional addition")
                exclude = (clone / ".git" / "info" / "exclude").read_text(encoding="utf-8").splitlines()
                self.assertIn(".venv/", exclude)
                put(str(clone), ".venv/pyvenv.cfg", "home = /usr/bin\n")
                self.assertEqual(git(clone, "status", "--porcelain"), "")

    def test_incomplete_or_unpinned_approval_refuses_before_publishing(self):
        pin = self.record_approval()
        wrong_pin = self.provision("b" * 64)
        self.assertNotEqual(wrong_pin.returncode, 0)
        self.assertIn("unverified object approval", wrong_pin.stdout)
        self.assertFalse(self.destination.exists())
        self.manifest["objects"].remove(git(self.source, "rev-parse", "main:guide.txt"))
        incomplete = self.provision(self.record_approval())
        self.assertNotEqual(incomplete.returncode, 0)
        self.assertIn("differ from the positive inventory", incomplete.stdout)
        self.assertFalse(self.destination.exists())
        self.assertNotEqual(pin, self.digest(self.record.read_bytes()))
        self.manifest["bundle_sha256"] = "c" * 64
        wrong_bundle = self.provision(self.record_approval())
        self.assertNotEqual(wrong_bundle.returncode, 0)
        self.assertIn("does not match the approved digest", wrong_bundle.stdout)
        self.assertFalse(self.destination.exists())

    def test_metadata_sweep_counts_a_harmless_sentinel_without_naming_it(self):
        # Pre-existing public fixture object used only to verify the monitor.
        self.manifest["objects"].remove(self.main)
        self.manifest["restricted"] = [self.main]
        pin = self.record_approval()
        done = subprocess.run([sys.executable, os.path.join(HERE, "agent_objects.py"), "sweep",
                               str(self.source), str(self.record), pin], capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("1 restricted object", done.stdout + done.stderr)
        self.assertNotIn(self.main, done.stdout + done.stderr)

    def test_fast_stops_at_the_sweep_before_reading_the_worktree(self):
        # Both entries are known public fixture values. Only their metadata is used.
        self.manifest["restricted"] = [self.base]
        self.manifest["objects"].remove(self.base)
        pin = self.record_approval()
        shutil.copyfile(self.record, self.source / ".git" / "agent-object-approval.json")
        git(self.source, "config", "agentObjects.approvalSHA256", pin)
        stdout = io.StringIO()
        with patch.object(fast, "change", side_effect=AssertionError("read worktree after sweep failure")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", str(self.source)]), 1)
        read.assert_not_called()
        output = stdout.getvalue()
        self.assertIn("1 restricted object", output)
        self.assertIn("check-fast: FAIL", output)
        self.assertNotIn(self.base, output)

    def test_fast_sweeps_history_for_non_git_tree_and_redacts_unreadable_approval(self):
        exported = self.root / "exported-tree"
        exported.mkdir()
        put(str(exported), "guide.txt", "published guide\n")
        # Non-git --tree with an unconfigured --history repo reports a note, not a failure.
        self.assertEqual(fast.check_objects(str(exported), str(self.source))[0], "note")
        # Non-git --tree with a configured --history repo sweeps --history and stops on restricted objects.
        self.manifest["restricted"] = [self.base]
        self.manifest["objects"].remove(self.base)
        pin = self.record_approval()
        shutil.copyfile(self.record, self.source / ".git" / "agent-object-approval.json")
        git(self.source, "config", "agentObjects.approvalSHA256", pin)
        stdout = io.StringIO()
        with patch.object(fast, "change", side_effect=AssertionError("read worktree after history sweep")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", str(exported), "--history", str(self.source)]), 1)
        read.assert_not_called()
        output = stdout.getvalue()
        self.assertIn("1 restricted object", output)
        self.assertIn("check-fast: FAIL", output)
        self.assertNotIn(self.base, output)
        # Missing or unreadable approval manifest is redacted in check-fast diagnostics.
        (self.source / ".git" / "agent-object-approval.json").unlink()
        stdout = io.StringIO()
        with patch.object(fast, "change", side_effect=AssertionError("read worktree after unreadable approval")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", str(self.source)]), 1)
        read.assert_not_called()
        output = stdout.getvalue()
        self.assertIn("object wall refused the operation: unreadable input", output)
        self.assertIn("check-fast: FAIL", output)
        self.assertNotIn("agent-object-approval.json", output)

    def test_fast_sweeps_distinct_relative_bare_history_even_when_tree_is_a_git_repo(self):
        bare = self.root / "bare-history.git"
        subprocess.run(["git", "clone", "--quiet", "--bare", str(self.source), str(bare)], check=True)
        ordinary_tree = self.root / "ordinary-tree"
        ordinary_tree.mkdir()
        git(ordinary_tree, "init", "--quiet", "--template=", "-b", "main")
        commit(ordinary_tree, "ordinary checkout", **{"guide.txt": "published guide\n"})

        # Relative bare repo detection must work with cwd != repo parent/self.
        saved_cwd = os.getcwd()
        self.addCleanup(os.chdir, saved_cwd)
        os.chdir(self.root)
        self.assertTrue(fast._is_git_repo("bare-history.git"))
        self.assertFalse(fast._is_git_repo(str(self.root / "missing-folder")))

        # Configure a clean approved store on bare-history.git while ordinary-tree is unconfigured.
        # Mixing a provisioned store and an unconfigured store must surface the coverage gap as a note.
        clean_pin = self.record_approval()
        shutil.copyfile(self.record, bare / "agent-object-approval.json")
        git(bare, "config", "agentObjects.approvalSHA256", clean_pin)
        verdict, words = fast.check_objects(str(ordinary_tree), "bare-history.git")
        self.assertEqual(verdict, "note", words)
        self.assertIn("0 restricted objects", words)
        self.assertIn("coverage unavailable", words)
        # Sweeping only provisioned store(s) returns ok with no coverage gap.
        verdict, words = fast.check_objects("bare-history.git")
        self.assertEqual(verdict, "ok", words)
        self.assertIn("0 restricted objects", words)
        self.assertNotIn("coverage unavailable", words)

        # Contaminate bare-history.git's restricted inventory: check-fast MUST sweep --history
        # even though --tree is also a Git repo, and stop before change().
        self.manifest["restricted"] = [self.base]
        self.manifest["objects"].remove(self.base)
        bad_pin = self.record_approval()
        shutil.copyfile(self.record, bare / "agent-object-approval.json")
        git(bare, "config", "agentObjects.approvalSHA256", bad_pin)
        stdout = io.StringIO()
        with patch.object(fast, "change", side_effect=AssertionError("read worktree after bare history failure")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", str(ordinary_tree), "--history", "bare-history.git"]), 1)
        read.assert_not_called()
        output = stdout.getvalue()
        self.assertIn("1 restricted object", output)
        self.assertIn("check-fast: FAIL", output)
        self.assertNotIn(self.base, output)

        # A broken .git pointer inside --tree fails closed and redacts through refusal().
        broken = self.root / "broken-tree"
        broken.mkdir()
        (broken / ".git").write_text("gitdir: /nonexistent/secret-path\n", encoding="utf-8")
        verdict, words = fast.check_objects(str(broken))
        self.assertEqual(verdict, "FAIL")
        self.assertIn("object wall refused the operation:", words)
        self.assertNotIn("secret-path", words)

        # Subdirectory of a contaminated Git worktree passed as --history, --tree, or --base-tests
        # MUST still be detected as a Git repo and fail closed before change().
        contaminated = self.root / "contaminated-worktree"
        subprocess.run(["git", "clone", "--quiet", str(self.source), str(contaminated)], check=True)
        sub_road = contaminated / "road"
        sub_road.mkdir()
        shutil.copyfile(self.record, contaminated / ".git" / "agent-object-approval.json")
        git(contaminated, "config", "agentObjects.approvalSHA256", bad_pin)
        self.assertTrue(fast._is_git_repo(str(sub_road)))

        for argv in (
            ["--tree", str(ordinary_tree), "--history", str(sub_road)],
            ["--tree", str(sub_road)],
            ["--tree", str(ordinary_tree), "--history", str(ordinary_tree), "--base-tests", str(contaminated)],
            ["--tree", str(ordinary_tree), "--history", str(ordinary_tree), "--base-tests", str(sub_road)],
        ):
            with self.subTest(argv=argv):
                stdout = io.StringIO()
                with patch.object(fast, "change", side_effect=AssertionError("read worktree after store failure")) as read, \
                        contextlib.redirect_stdout(stdout):
                    self.assertEqual(fast.main(argv), 1)
                read.assert_not_called()
                output = stdout.getvalue()
                self.assertIn("1 restricted object", output)
                self.assertIn("check-fast: FAIL", output)
                self.assertNotIn(self.base, output)

    def test_alternates_missing_pin_env_isolation_and_manifest_invariants_fail_closed(self):
        import agent_objects

        pin = self.record_approval()
        done = self.provision(pin)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

        # 1. objects/info/alternates (regular file and dangling symlink) is refused.
        alt = self.destination / ".git" / "objects" / "info" / "alternates"
        alt.parent.mkdir(parents=True, exist_ok=True)
        alt.write_text(str(self.source / ".git" / "objects") + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "self-contained object store"):
            agent_objects.inventory(self.destination)
        self.assertEqual(fast.check_objects(str(self.destination))[0], "FAIL")
        alt.unlink()
        os.symlink("/nonexistent/secret-alternates", alt)
        with self.assertRaisesRegex(ValueError, "self-contained object store"):
            agent_objects.inventory(self.destination)
        verdict, words = fast.check_objects(str(self.destination))
        self.assertEqual(verdict, "FAIL")
        self.assertIn("self-contained object store", words)
        self.assertNotIn("secret-alternates", words)
        alt.unlink()

        # 2. sweep() fails closed when agent-object-approval.json exists without agentObjects.approvalSHA256.
        git(self.destination, "config", "--local", "--unset", "agentObjects.approvalSHA256")
        with self.assertRaisesRegex(ValueError, "missing local object approval pin"):
            agent_objects.sweep(self.destination)
        verdict, words = fast.check_objects(str(self.destination))
        self.assertEqual(verdict, "FAIL")
        self.assertIn("missing local object approval pin", words)
        git(self.destination, "config", "--local", "agentObjects.approvalSHA256", pin)

        # 3. GIT_* env stripping, --no-replace-objects, and GIT_ALLOW_PROTOCOL="".
        fake_blob = subprocess.run(
            ["git", "-C", str(self.destination), "hash-object", "-w", "--stdin"],
            input=b"replacement content\n", capture_output=True, check=True,
        ).stdout.decode("ascii").strip()
        real_blob = git(self.destination, "rev-parse", "main:guide.txt")
        git(self.destination, "replace", real_blob, fake_blob)
        self.assertEqual(
            agent_objects.git(self.destination, "cat-file", "-p", real_blob).stdout,
            b"published guide\n",
        )
        hostile_cfg = self.root / "hostile.gitconfig"
        hostile_cfg.write_text("[protocol]\n\tallow = always\n", encoding="utf-8")
        fake_home = self.root / "fake-home"
        fake_xdg = self.root / "fake-xdg"
        (fake_home).mkdir()
        (fake_xdg / "git").mkdir(parents=True)
        (fake_home / ".gitconfig").write_text("[testprobe]\n\tleaked = home\n[protocol]\n\tallow = always\n", encoding="utf-8")
        (fake_xdg / "git" / "config").write_text("[testprobe]\n\tleaked = xdg\n[protocol]\n\tallow = always\n", encoding="utf-8")
        hostile_env = {
            "GIT_OBJECT_DIRECTORY": str(self.source / ".git" / "objects"),
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(self.source / ".git" / "objects"),
            "GIT_CONFIG_GLOBAL": str(hostile_cfg),
            "GIT_ALLOW_PROTOCOL": "file:http:https",
            "HOME": str(fake_home),
            "XDG_CONFIG_HOME": str(fake_xdg),
        }
        with patch.dict(os.environ, hostile_env):
            # Local transport remains blocked despite hostile env/config.
            self.assertNotEqual(
                agent_objects.git(self.destination, "ls-remote", str(self.source), check=False).returncode,
                0,
            )
            # Kills deletion of GIT_ALLOW_PROTOCOL="" even when repo local config sets protocol.allow = always.
            git(self.source, "config", "--local", "protocol.allow", "always")
            try:
                self.assertNotEqual(
                    agent_objects.git(self.source, "ls-remote", str(self.destination), check=False).returncode,
                    0,
                )
            finally:
                git(self.source, "config", "--local", "--unset", "protocol.allow")
            # Kills deletion of GIT_CONFIG_GLOBAL=os.devnull by placing hostile configs under HOME and XDG_CONFIG_HOME.
            self.assertNotEqual(
                agent_objects.git(self.destination, "config", "--get", "testprobe.leaked", check=False).returncode,
                0,
            )
            # Inventory reads only the destination's own store (contains fake_blob, ignores hostile GIT_OBJECT_DIRECTORY).
            self.assertIn(fake_blob, agent_objects.inventory(self.destination))

        # 4. Overlapping objects & restricted inventories are refused.
        overlap_dest = self.root / "overlap-clone"
        self.destination = overlap_dest
        self.manifest["restricted"] = [self.main]
        overlap = self.provision(self.record_approval())
        self.assertNotEqual(overlap.returncode, 0)
        self.assertIn("approved and restricted inventories overlap", overlap.stdout)
        self.assertFalse(overlap_dest.exists())

        # 5. Non-commit revision in refs is refused.
        self.manifest["restricted"] = ["a" * 40]
        self.manifest["refs"]["candidate"] = real_blob
        non_commit = self.provision(self.record_approval())
        self.assertNotEqual(non_commit.returncode, 0)
        self.assertIn("a required revision is not a commit", non_commit.stdout)
        self.assertFalse(overlap_dest.exists())

        # 6. fsck --connectivity-only failure aborts provisioning before publishing destination.
        self.manifest["refs"]["candidate"] = self.candidate
        valid_pin = self.record_approval()
        real_git = agent_objects.git

        def fail_on_fsck(repo, *args, **kwargs):
            if "fsck" in args and "--connectivity-only" in args:
                raise ValueError("local Git operation refused or incomplete")
            return real_git(repo, *args, **kwargs)

        with patch.object(agent_objects, "git", side_effect=fail_on_fsck):
            with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
                agent_objects.provision(self.bundle, self.record, valid_pin, overlap_dest)
        self.assertFalse(overlap_dest.exists())

    def test_clone_for_agents_approved_blocks_option_injection_and_help_exit_zero(self):
        pin = self.record_approval()
        for bad_args in (
            ["--help", str(self.record), pin, str(self.destination)],
            [str(self.bundle), "--help", pin, str(self.destination)],
            ["-secret-bundle-name", str(self.record), pin, str(self.destination)],
            [str(self.bundle), str(self.record), "-h", str(self.destination)],
        ):
            with self.subTest(bad_args=bad_args):
                done = subprocess.run(
                    ["sh", os.path.join(HERE, "clone-for-agents"), "--approved", *bad_args],
                    capture_output=True, text=True,
                )
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("object wall refused the operation:", done.stdout)
                self.assertEqual(done.stderr, "")
                self.assertNotIn("-secret-bundle-name", done.stdout + done.stderr)
                self.assertFalse(self.destination.exists())

    def test_is_git_repo_fails_closed_on_broken_parent_corrupt_bare_and_refused_git(self):
        import agent_objects

        exported = self.root / "exported-plain"
        exported.mkdir()
        self.assertFalse(fast._is_git_repo(str(exported)))
        self.assertEqual(fast.check_objects(str(exported))[0], "note")

        # 1. Subdirectory of a broken parent .git pointer fails closed and redacts the target path.
        broken_parent = self.root / "broken-parent"
        broken_sub = broken_parent / "nested"
        broken_sub.mkdir(parents=True)
        (broken_parent / ".git").write_text("gitdir: /nonexistent/secret-parent-gitdir\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
            fast._is_git_repo(str(broken_sub))
        stdout = io.StringIO()
        with patch.object(fast, "change", side_effect=AssertionError("read worktree after broken parent")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", str(exported), "--history", str(broken_sub)]), 1)
        read.assert_not_called()
        output = stdout.getvalue()
        self.assertIn("object wall refused the operation: local Git operation refused or incomplete", output)
        self.assertNotIn("secret-parent-gitdir", output)

        # 2. Bare repo with corrupt config fails closed before change().
        bad_bare = self.root / "bad-bare.git"
        subprocess.run(["git", "init", "--bare", "--quiet", str(bad_bare)], check=True)
        (bad_bare / "config").write_text("[core\n\tcorrupt\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
            fast._is_git_repo(str(bad_bare))
        stdout = io.StringIO()
        with patch.object(fast, "change", side_effect=AssertionError("read worktree after corrupt bare")) as read, \
                contextlib.redirect_stdout(stdout):
            self.assertEqual(fast.main(["--tree", str(exported), "--history", str(bad_bare)]), 1)
        read.assert_not_called()
        self.assertIn("local Git operation refused or incomplete", stdout.getvalue())

        # 3. Non-128 exit (e.g. Git < 2.44 lacking --no-lazy-fetch) or 128 without "not a git repository (or any"
        # (e.g. cross-owner dubious ownership) fails closed instead of emitting a note.
        for code, stderr in (
            (129, b"error: unknown option `no-lazy-fetch'\n"),
            (128, b"fatal: detected dubious ownership in repository at '/secret/owner-repo'\n"),
            (128, b"fatal: not a git repository: '/secret/bare-repo'\n"),
        ):
            with self.subTest(code=code, stderr=stderr):
                fake = subprocess.CompletedProcess(["git"], code, stdout=b"", stderr=stderr)
                with patch.object(agent_objects, "git", return_value=fake):
                    with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
                        fast._is_git_repo(str(exported))
                    verdict, words = fast.check_objects(str(exported))
                self.assertEqual(verdict, "FAIL")
                self.assertEqual(words, "object wall refused the operation: local Git operation refused or incomplete")
                self.assertNotIn("secret", words)

    def test_check_fast_refuses_store_redirecting_git_env_and_strips_it_in_git_helpers(self):
        pin = self.record_approval()
        done = self.provision(pin)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

        other = self.root / "other-secret-store"
        other.mkdir()
        git(other, "init", "--quiet", "--template=", "-b", "main")
        other_head = commit(other, "other commit", **{"other_only.txt": "other store content\n"})
        os.symlink("other_only.txt", other / "other_link")
        git(other, "add", "other_link")
        git(other, "commit", "-qm", "other link")

        env_cases = {
            "GIT_DIR": str(other / ".git"),
            "GIT_COMMON_DIR": str(other / ".git"),
            "GIT_OBJECT_DIRECTORY": str(other / ".git" / "objects"),
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(other / ".git" / "objects"),
            "GIT_WORK_TREE": str(other),
            "GIT_REPLACE_REF_BASE": "refs/hostile-secret/",
        }
        for var, val in env_cases.items():
            with self.subTest(var=var), patch.dict(os.environ, {var: val}):
                verdict, words = fast.check_objects(str(self.destination))
                self.assertEqual(verdict, "FAIL")
                self.assertIn("environment redirects Git object store", words)
                self.assertNotIn("other-secret-store", words)
                self.assertNotIn("hostile-secret", words)
                stdout = io.StringIO()
                with patch.object(fast, "change", side_effect=AssertionError("read worktree under hostile env")) as read, \
                        contextlib.redirect_stdout(stdout):
                    self.assertEqual(fast.main(["--tree", str(self.destination)]), 1)
                read.assert_not_called()
                self.assertIn("environment redirects Git object store", stdout.getvalue())

        # Direct calls to check-fast's own Git helpers also strip store-redirecting env variables.
        os.symlink("guide.txt", self.destination / "local_link")
        git(self.destination, "add", "local_link")
        with patch.dict(os.environ, env_cases):
            self.assertEqual(fast._git(str(self.destination), "rev-parse", "HEAD").stdout.decode().strip(), self.main)
            self.assertNotEqual(self.main, other_head)
            self.assertEqual(fast.on_main(str(self.destination), self.main, "guide.txt"), b"published guide\n")
            self.assertIsNone(fast.on_main(str(self.destination), self.main, "other_only.txt"))
            self.assertEqual(fast.tree_after(str(self.destination), self.main, []), {"guide.txt"})
            self.assertEqual(fast.link_targets(str(self.destination), self.main, None), {"local_link": len("guide.txt")})

    def test_approval_rejects_duplicate_json_keys(self):
        import agent_objects

        base_json = json.dumps(self.manifest)
        top_dup = '{"version": 1, ' + base_json[1:]
        refs_dup = base_json.replace(
            f'"main": "{self.main}"',
            f'"main": "{self.main}", "main": "{self.base}"',
            1,
        )
        for label, payload in (("top-level", top_dup), ("nested-refs", refs_dup)):
            with self.subTest(label=label):
                self.record.write_text(payload, encoding="ascii")
                pin = self.digest(self.record.read_bytes())
                with self.assertRaisesRegex(ValueError, "duplicate key in object approval"):
                    agent_objects.approval(self.record, pin)
                done = self.provision(pin)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("duplicate key in object approval", done.stdout)
                self.assertFalse(self.destination.exists())

    def test_hardened_edges_http_alternates_config_key_env_promisor_pack_oid_and_c_locale(self):
        import agent_objects

        pin = self.record_approval()
        done = self.provision(pin)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

        # 1. objects/info/http-alternates (regular file and dangling symlink) is refused and redacted.
        http_alt = self.destination / ".git" / "objects" / "info" / "http-alternates"
        http_alt.parent.mkdir(parents=True, exist_ok=True)
        http_alt.write_text("https://example.invalid/secret-http-alt\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "self-contained object store"):
            agent_objects.inventory(self.destination)
        verdict, words = fast.check_objects(str(self.destination))
        self.assertEqual(verdict, "FAIL")
        self.assertIn("self-contained object store", words)
        self.assertNotIn("secret-http-alt", words)
        http_alt.unlink()
        os.symlink("/nonexistent/secret-http-link", http_alt)
        with self.assertRaisesRegex(ValueError, "self-contained object store"):
            agent_objects.inventory(self.destination)
        verdict, words = fast.check_objects(str(self.destination))
        self.assertEqual(verdict, "FAIL")
        self.assertNotIn("secret-http-link", words)
        http_alt.unlink()

        # 2. A standalone *.promisor entry (file or dangling symlink) in objects/pack is refused.
        pack_dir = self.destination / ".git" / "objects" / "pack"
        pack_dir.mkdir(parents=True, exist_ok=True)
        promisor_file = pack_dir / "pack-fictional.promisor"
        promisor_file.write_text("", encoding="ascii")
        with self.assertRaisesRegex(ValueError, "non-promisor object store"):
            agent_objects.inventory(self.destination)
        promisor_file.unlink()
        os.symlink("/nonexistent/secret-promisor", promisor_file)
        with self.assertRaisesRegex(ValueError, "non-promisor object store"):
            agent_objects.inventory(self.destination)
        promisor_file.unlink()

        # 3. Non-SHA-1 OID lines from cat-file are rejected even if object format reports sha1.
        real_git = agent_objects.git

        def bad_oid_git(repo, *args, **kwargs):
            if "cat-file" in args and "--batch-all-objects" in args:
                return subprocess.CompletedProcess(["git"], 0, stdout=b"a" * 64 + b"\n", stderr=b"")
            return real_git(repo, *args, **kwargs)

        with patch.object(agent_objects, "git", side_effect=bad_oid_git):
            with self.assertRaisesRegex(ValueError, "unexpected object ID format in local store"):
                agent_objects.inventory(self.destination)

        # 4. GIT_CONFIG_KEY_* / GIT_CONFIG_VALUE_* are refused by check_objects() and stripped by _git_env(),
        #    while GIT_NO_LAZY_FETCH remains permitted.
        for var, val in (
            ("GIT_CONFIG_KEY_0", "protocol.allow"),
            ("GIT_CONFIG_VALUE_0", "always"),
            ("GIT_QUARANTINE_PATH", str(self.root / "quarantine")),
            ("GIT_GRAFT_FILE", str(self.root / "grafts")),
        ):
            with self.subTest(var=var), patch.dict(os.environ, {var: val}):
                verdict, words = fast.check_objects(str(self.destination))
                self.assertEqual(verdict, "FAIL")
                self.assertIn("environment redirects Git object store", words)
                self.assertNotIn(var, fast._git_env())
        with patch.dict(os.environ, {"GIT_NO_LAZY_FETCH": "1"}):
            self.assertEqual(fast.check_objects(str(self.destination))[0], "ok")
            self.assertEqual(fast._git_env()["GIT_NO_LAZY_FETCH"], "1")

        # 5. LC_ALL=C and LANGUAGE="" are pinned in both agent_objects.git() and check-fast._git_env(),
        #    and _git_env() pins GIT_CONFIG_GLOBAL=os.devnull and GIT_CONFIG_NOSYSTEM="1".
        captured = {}
        real_run = subprocess.run

        def spy_run(cmd, *args, **kwargs):
            captured["env"] = kwargs.get("env")
            return real_run(cmd, *args, **kwargs)

        with patch.dict(os.environ, {"LC_ALL": "fr_FR.UTF-8", "LANGUAGE": "fr:de", "GIT_CONFIG_KEY_0": "x"}):
            env = fast._git_env()
            self.assertEqual(env["LC_ALL"], "C")
            self.assertEqual(env["LANGUAGE"], "")
            self.assertEqual(env["GIT_CONFIG_GLOBAL"], os.devnull)
            self.assertEqual(env["GIT_CONFIG_NOSYSTEM"], "1")
            self.assertNotIn("GIT_CONFIG_KEY_0", env)
            with patch.object(agent_objects.subprocess, "run", side_effect=spy_run):
                agent_objects.git(self.destination, "rev-parse", "--git-dir")
            self.assertEqual(captured["env"]["LC_ALL"], "C")
            self.assertEqual(captured["env"]["LANGUAGE"], "")

    def test_symlinked_store_subdirs_pack_aliasing_and_clean_linked_worktree(self):
        import agent_objects

        pin = self.record_approval()
        done = self.provision(pin)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

        # 1. Clean main + clean linked worktree both sweep cleanly and report ok once.
        linked = self.root / "clean-linked-wt"
        git(self.destination, "worktree", "add", "--quiet", "--detach", str(linked), "main")
        verdict, words = fast.check_objects(str(self.destination), str(linked))
        self.assertEqual(verdict, "ok", words)
        self.assertEqual(words.count("restricted objects present"), 1, words)

        # 2. Symlinked objects/info and objects/pack directories (valid or dangling) fail closed.
        objects_dir = self.destination / ".git" / "objects"
        external = self.root / "external-dir"
        external.mkdir()
        for sub in ("info", "pack"):
            target = objects_dir / sub
            backup = objects_dir / f"{sub}.bak"
            if target.exists():
                target.rename(backup)
            try:
                for link_dest in (str(external), "/nonexistent/secret-store-dir"):
                    os.symlink(link_dest, target)
                    try:
                        with self.assertRaisesRegex(ValueError, "self-contained object store"):
                            agent_objects.inventory(self.destination)
                        verdict, words = fast.check_objects(str(self.destination))
                        self.assertEqual(verdict, "FAIL", words)
                        self.assertNotIn("secret-store-dir", words)
                    finally:
                        target.unlink()
            finally:
                if backup.exists():
                    backup.rename(target)

        # 3. A symlinked non-promisor entry inside objects/pack fails closed as non-self-contained.
        pack_dir = objects_dir / "pack"
        pack_dir.mkdir(parents=True, exist_ok=True)
        pack_link = pack_dir / "pack-fictional.pack"
        os.symlink("/nonexistent/secret-pack-target", pack_link)
        try:
            with self.assertRaisesRegex(ValueError, "self-contained object store"):
                agent_objects.inventory(self.destination)
            verdict, words = fast.check_objects(str(self.destination))
            self.assertEqual(verdict, "FAIL", words)
            self.assertNotIn("secret-pack-target", words)
        finally:
            pack_link.unlink()

        # 4. An unconfigured repo whose objects/pack symlinks into the approved clone's objects/pack fails closed.
        aliased = self.root / "aliased-pack-repo"
        aliased.mkdir()
        git(aliased, "init", "--quiet", "--template=", "-b", "main")
        aliased_pack = aliased / ".git" / "objects" / "pack"
        shutil.rmtree(aliased_pack)
        os.symlink(str(pack_dir), str(aliased_pack))
        verdict, words = fast.check_objects(str(self.destination), str(aliased))
        self.assertEqual(verdict, "FAIL", words)
        self.assertIn("self-contained object store", words)

    def test_closed_git_env_allowlist_recursive_lstat_and_inode_ancestry_overlap(self):
        import agent_objects

        pin = self.record_approval()
        done = self.provision(pin)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

        # 1. Closed ambient GIT_* allowlist rejects unknown vars and unsafe values, while _git_env() strips all GIT_*.
        for var, val in (
            ("GIT_TEST_FSMONITOR", "sh -c true"),
            ("GIT_REFERENCE_BACKEND", "reftable"),
            ("GIT_NO_LAZY_FETCH", "0"),
            ("GIT_TERMINAL_PROMPT", "1"),
            ("GIT_EDITOR", "sh -c true"),
            ("GIT_PAGER", "sh -c true"),
            ("GIT_UNKNOWN_FUTURE_FLAG", "1"),
        ):
            with self.subTest(blocked_env=var), patch.dict(os.environ, {var: val}, clear=False):
                verdict, words = fast.check_objects(str(self.destination))
                self.assertEqual(verdict, "FAIL", words)
                self.assertIn("environment redirects Git object store", words)
                env = fast._git_env()
                if var not in ("GIT_NO_LAZY_FETCH", "GIT_TERMINAL_PROMPT"):
                    self.assertNotIn(var, env)
                self.assertEqual(env["GIT_NO_LAZY_FETCH"], "1")
                self.assertEqual(env["GIT_TERMINAL_PROMPT"], "0")
                self.assertEqual(env["GIT_ALLOW_PROTOCOL"], "")

        with patch.dict(os.environ, {"GIT_EDITOR": "false", "GIT_PAGER": "cat", "GIT_TERMINAL_PROMPT": "0",
                                     "GIT_NO_LAZY_FETCH": "1"}, clear=False):
            self.assertEqual(fast.check_objects(str(self.destination))[0], "ok")
            env = fast._git_env()
            self.assertNotIn("GIT_EDITOR", env)
            self.assertNotIn("GIT_PAGER", env)

        # 2. Deeply nested symlink and unreadable directory inside objects/ fail closed in both inventory() and check_objects().
        objects_dir = self.destination / ".git" / "objects"
        nested_dir = objects_dir / "info" / "commit-graphs"
        nested_dir.mkdir(parents=True, exist_ok=True)
        nested_link = nested_dir / "commit-graph-chain"
        os.symlink("/nonexistent/secret-nested-graph", nested_link)
        try:
            with self.assertRaisesRegex(ValueError, "self-contained object store"):
                agent_objects.inventory(self.destination)
            verdict, words = fast.check_objects(str(self.destination))
            self.assertEqual(verdict, "FAIL", words)
            self.assertNotIn("secret-nested-graph", words)
        finally:
            nested_link.unlink()

        if not (hasattr(os, "geteuid") and os.geteuid() == 0):
            locked_dir = objects_dir / "fe"
            locked_dir.mkdir(exist_ok=True)
            os.chmod(locked_dir, 0o000)
            try:
                with self.assertRaisesRegex(ValueError, "self-contained object store"):
                    agent_objects.inventory(self.destination)
                verdict, words = fast.check_objects(str(self.destination))
                self.assertEqual(verdict, "FAIL", words)
                self.assertIn("self-contained object store", words)
            finally:
                os.chmod(locked_dir, 0o755)
                locked_dir.rmdir()

        # 3. Inode-ancestry overlap detects both hardlinked loose object files and dangling symlinks targeting inside objects/.
        local_head = commit(self.destination, "local loose", **{"loose.txt": "public loose\n"})
        fan, leaf = local_head[:2], local_head[2:]
        approved_loose = objects_dir / fan / leaf
        self.assertTrue(approved_loose.is_file())

        hardlinked = self.root / "hardlinked-sibling"
        hardlinked.mkdir()
        git(hardlinked, "init", "--quiet", "--template=", "-b", "main")
        hl_fan = hardlinked / ".git" / "objects" / fan
        hl_fan.mkdir(parents=True, exist_ok=True)
        os.link(str(approved_loose), str(hl_fan / leaf))
        verdict, words = fast.check_objects(str(self.destination), str(hardlinked))
        self.assertEqual(verdict, "FAIL", words)
        self.assertIn("self-contained object store", words)

        dangling_alias = self.root / "dangling-alias-sibling"
        dangling_alias.mkdir()
        git(dangling_alias, "init", "--quiet", "--template=", "-b", "main")
        os.symlink(str(objects_dir / fan / "future-object"), str(dangling_alias / ".git" / "objects" / "pack" / "future"))
        verdict, words = fast.check_objects(str(self.destination), str(dangling_alias))
        self.assertEqual(verdict, "FAIL", words)
        self.assertIn("self-contained object store", words)

    def test_r9_unified_config_overrides_repo_config_and_closed_objects_allowlist(self):
        import agent_objects

        pin = self.record_approval()
        done = self.provision(pin)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

        # 1. Unified GIT_CONFIG_COUNT overrides neutralize all subsection/pager hooks including '=' in subsection names.
        hook_repo = self.root / "r9-hook-repo"
        shutil.copytree(self.destination, hook_repo)
        marker = self.root / "r9-hook-ran.txt"
        hook = self.root / "r9-hook.sh"
        hook.write_text(f'#!/bin/sh\necho RAN > "{marker}"\ncat\n', encoding="utf-8")
        hook.chmod(0o755)
        with (hook_repo / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write(
                f'[filter "a=b"]\n\tclean = {hook}\n\tsmudge = {hook}\n\tprocess = {hook}\n\trequired = true\n'
                f'[diff "x=y"]\n\ttextconv = {hook}\n\tcommand = {hook}\n\tcachetextconv = true\n'
                f'[gpg "custom"]\n\tprogram = {hook}\n\tallowedSignersFile = {hook}\n'
                f'[protocol "file"]\n\tallow = always\n'
                f'[credential "https://example.invalid/?k=v"]\n\thelper = {hook}\n'
                f'[merge "m=1"]\n\tdriver = {hook}\n'
                f'[pager]\n\tdiff = {hook}\n'
                f'[core]\n\tfsmonitor = {hook}\n'
            )
        (hook_repo / ".gitattributes").write_text("guide.txt filter=a=b diff=x=y\n", encoding="utf-8")
        (hook_repo / "guide.txt").write_text("edited fictional guide\n", encoding="utf-8")

        overrides, failed = fast._dynamic_config_overrides(str(hook_repo))
        self.assertIsNone(failed)
        override_map = dict(overrides)
        for key, expected in (
            ("filter.a=b.clean", ""),
            ("filter.a=b.smudge", ""),
            ("filter.a=b.process", ""),
            ("filter.a=b.required", "false"),
            ("diff.x=y.textconv", ""),
            ("diff.x=y.command", ""),
            ("diff.x=y.cachetextconv", "false"),
            ("gpg.custom.program", "false"),
            ("gpg.custom.allowedSignersFile", ""),
            ("protocol.file.allow", "never"),
            ("credential.https://example.invalid/?k=v.helper", ""),
            ("merge.m=1.driver", ""),
            ("pager.diff", "false"),
        ):
            self.assertEqual(override_map.get(key), expected, key)

        diff_proc = fast._git(str(hook_repo), "diff", "--name-status", "HEAD")
        self.assertEqual(diff_proc.returncode, 0, diff_proc.stderr)
        self.assertFalse(marker.exists(), "dynamic overrides failed to block filter/diff/fsmonitor hook in check-fast._git")
        agent_proc = agent_objects.git(hook_repo, "diff", "--name-status", "HEAD")
        self.assertEqual(agent_proc.returncode, 0, agent_proc.stderr)
        self.assertFalse(marker.exists(), "dynamic overrides failed to block filter/diff/fsmonitor hook in agent_objects.git")

        # 2. _check_repo_config rejects promisor, non-truthy multiPackIndex, unknown extensions, non-files refStorage, bad format version.
        config_path = self.destination / ".git" / "config"
        orig_cfg = config_path.read_text(encoding="utf-8")
        for label, snippet, expected_msg in (
            ("partialclone_ext", "[extensions]\n\tpartialclone = origin\n", "non-promisor object store"),
            ("partialclonefilter", '[remote "origin"]\n\tpartialclonefilter = blob:none\n', "non-promisor object store"),
            ("multipackindex_false", "[core]\n\tmultiPackIndex = false\n", "self-contained object store"),
            ("multipackindex_off", "[core]\n\tmultiPackIndex = off\n", "self-contained object store"),
            ("unknown_extension", "[extensions]\n\tpreciousObjects = true\n", "self-contained object store"),
            ("v1_unknown_extension", "[core]\n\trepositoryFormatVersion = 1\n[extensions]\n\tunknownExt = true\n", "self-contained object store"),
            ("v0_non_files_refstorage", "[extensions]\n\trefStorage = reftable\n", "self-contained object store"),
            ("v1_non_files_refstorage", "[core]\n\trepositoryFormatVersion = 1\n[extensions]\n\trefStorage = reftable\n", "self-contained object store"),
            ("bad_repo_format", "[core]\n\trepositoryFormatVersion = 2\n", "self-contained object store"),
        ):
            with self.subTest(config_case=label):
                try:
                    config_path.write_text(orig_cfg + "\n" + snippet, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, expected_msg):
                        agent_objects._check_repo_config(self.destination)
                finally:
                    config_path.write_text(orig_cfg, encoding="utf-8")

        # 3. Closed .git/objects/ allowlist rejects midx, midx.d, nested pack subdirs, FIFOs, and case-folded PACK/INFO.
        objects_dir = self.destination / ".git" / "objects"
        pack_dir = objects_dir / "pack"
        pack_dir.mkdir(parents=True, exist_ok=True)
        for label, setup_fn, cleanup_fn, expected_msg in (
            (
                "multi_pack_index",
                lambda: (pack_dir / "multi-pack-index").write_bytes(b"MIDX"),
                lambda: (pack_dir / "multi-pack-index").unlink(),
                "self-contained object store",
            ),
            (
                "multi_pack_index_d",
                lambda: (pack_dir / "multi-pack-index.d").mkdir(),
                lambda: (pack_dir / "multi-pack-index.d").rmdir(),
                "self-contained object store",
            ),
            (
                "nested_pack_subdir",
                lambda: (pack_dir / "sub").mkdir() or (pack_dir / "sub" / "pack-fictional.promisor").write_text("", encoding="ascii"),
                lambda: shutil.rmtree(pack_dir / "sub"),
                "self-contained object store",
            ),
            (
                "case_folded_promisor",
                lambda: (pack_dir / "PACK-FICTIONAL.PROMISOR").write_text("", encoding="ascii"),
                lambda: (pack_dir / "PACK-FICTIONAL.PROMISOR").unlink(),
                "non-promisor object store",
            ),
        ):
            with self.subTest(objects_case=label):
                setup_fn()
                try:
                    with self.assertRaisesRegex(ValueError, expected_msg):
                        agent_objects.inventory(self.destination)
                finally:
                    cleanup_fn()

        if hasattr(os, "mkfifo"):
            fifo_path = pack_dir / f"pack-{'0' * 40}.pack"
            os.mkfifo(fifo_path)
            try:
                with self.assertRaisesRegex(ValueError, "self-contained object store"):
                    agent_objects.inventory(self.destination)
            finally:
                fifo_path.unlink()

        tmp_pack = objects_dir / "pack.tmp"
        upper_pack = objects_dir / "PACK"
        pack_dir.rename(tmp_pack)
        tmp_pack.rename(upper_pack)
        try:
            with self.assertRaisesRegex(ValueError, "self-contained object store"):
                agent_objects.inventory(self.destination)
        finally:
            upper_pack.rename(tmp_pack)
            tmp_pack.rename(pack_dir)
        self.assertFalse(agent_objects._is_allowed_objects_dir((), "INFO"))
        self.assertFalse(agent_objects._is_allowed_objects_dir((), "PACK"))
        self.assertEqual(fast.check_objects(str(self.destination))[0], "ok")

    def test_r9_git_256_config_hooks_and_submodule_child_status_neutralized(self):
        import agent_objects

        pin = self.record_approval()
        done = self.provision(pin)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

        # (a) Git 2.56 config-based [hook "<friendly>"] event=post-index-change + stat-drifted file does not execute.
        hook_repo = self.root / "r9-git256-hook-repo"
        shutil.copytree(self.destination, hook_repo)
        marker = self.root / "r9-git256-hook-ran.txt"
        hook = self.root / "r9-git256-hook.sh"
        hook.write_text(f'#!/bin/sh\necho RAN > "{marker}"\n', encoding="utf-8")
        hook.chmod(0o755)
        with (hook_repo / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write(
                f'[hook "evil"]\n\tevent = post-index-change\n\tcommand = {hook}\n\tenabled = true\n'
                f'[hook "evil=eq"]\n\tevent = post-index-change\n\tcommand = {hook}\n\tenabled = true\n'
            )
        tracked_file = hook_repo / "guide.txt"
        st = tracked_file.stat()
        os.utime(tracked_file, (st.st_atime + 10, st.st_mtime + 10))

        overrides, failed = fast._dynamic_config_overrides(str(hook_repo))
        self.assertIsNone(failed)
        override_map = dict(overrides)
        self.assertEqual(override_map.get("hook.evil.enabled"), "false")
        self.assertEqual(override_map.get("hook.evil=eq.enabled"), "false")
        self.assertNotIn("hook.evil.event", override_map)
        self.assertNotIn("hook.evil.command", override_map)

        base = git(hook_repo, "rev-parse", "HEAD")
        fast.change(str(hook_repo), base)
        self.assertFalse(marker.exists(), "Git 2.56 config-based post-index-change hook executed during change()")
        # Even with autoRefreshIndex forced on, dynamic hook.<name>.enabled=false suppresses post-index-change.
        proc = agent_objects.git(hook_repo, "-c", "diff.autoRefreshIndex=true", "diff", "--name-status", base)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(marker.exists(), "Git 2.56 config-based hook executed during agent_objects.git()")

        # (b) Populated 160000 gitlink/submodule with malicious filter/hook and ignore=none does not execute during change()
        #     or link_targets(), while real gitlink HEAD changes remain detected.
        sub_src = self.root / "r9-sub-src"
        sub_src.mkdir()
        git(sub_src, "init", "--quiet", "--template=", "-b", "main")
        (sub_src / "subfile.txt").write_text("v1\n", encoding="utf-8")
        git(sub_src, "add", "-A")
        git(sub_src, "commit", "-qm", "sub initial")
        sub_sha1 = git(sub_src, "rev-parse", "HEAD")

        sup = self.root / "r9-sup-repo"
        sup.mkdir()
        git(sup, "init", "--quiet", "--template=", "-b", "main")
        (sup / "readme.txt").write_text("public\n", encoding="utf-8")
        (sup / ".gitmodules").write_text(
            '[submodule "sub"]\n\tpath = sub\n\turl = https://example.invalid/sub\n\tignore = none\n',
            encoding="utf-8",
        )
        git(sup, "add", "-A")
        git(sup, "update-index", "--add", "--cacheinfo", f"160000,{sub_sha1},sub")
        git(sup, "commit", "-qm", "add submodule")
        sup_base = git(sup, "rev-parse", "HEAD")

        sub_work = sup / "sub"
        subprocess.run(["git", "clone", "-q", str(sub_src), str(sub_work)], check=True, env=own_env())
        sub_marker = self.root / "r9-sub-hook-ran.txt"
        sub_hook = self.root / "r9-sub-hook.sh"
        sub_hook.write_text(f'#!/bin/sh\necho RAN > "{sub_marker}"\ncat\n', encoding="utf-8")
        sub_hook.chmod(0o755)
        with (sub_work / ".git" / "config").open("a", encoding="utf-8") as fh:
            fh.write(
                f'[filter "subevil"]\n\tclean = {sub_hook}\n'
                f'[hook "subevil"]\n\tevent = post-index-change\n\tcommand = {sub_hook}\n\tenabled = true\n'
            )
        (sub_work / ".gitattributes").write_text("subfile.txt filter=subevil\n", encoding="utf-8")
        (sub_work / "subfile.txt").write_text("dirty inside submodule\n", encoding="utf-8")

        _start, dirty_changes, _messages = fast.change(str(sup), sup_base)
        self.assertEqual(dirty_changes, [])
        self.assertEqual(fast.link_targets(str(sup), sup_base, None), {})
        self.assertFalse(sub_marker.exists(), "submodule child git status executed malicious filter/hook during change()")

        # Repointing the submodule commit is still detected without running the submodule hook.
        (sub_work / "next.txt").write_text("v2\n", encoding="utf-8")
        git(sub_work, "add", "next.txt")
        git(sub_work, "commit", "-qm", "sub advance")
        if sub_marker.exists():
            sub_marker.unlink()
        _start, repointed_changes, _messages = fast.change(str(sup), sup_base)
        self.assertIn(("M", "sub"), repointed_changes)
        self.assertEqual(fast.link_targets(str(sup), sup_base, None), {})
        self.assertFalse(sub_marker.exists(), "submodule hook executed on repointed gitlink diff")

    def test_r2_orphan_pack_metadata_and_unreadable_or_corrupt_pack_fail_closed(self):
        import agent_objects

        pin = self.record_approval()
        self.assertEqual(self.provision(pin).returncode, 0)
        pdir = self.destination / ".git" / "objects" / "pack"
        pack_file = sorted(pdir.glob("pack-*.pack"))[0]
        orphan_stem = "pack-" + "b" * 40
        for ext in ("idx", "rev", "bitmap"):
            with self.subTest(orphan=ext):
                orphan = pdir / f"{orphan_stem}.{ext}"
                orphan.write_bytes(b"fictional")
                try:
                    with self.assertRaisesRegex(ValueError, "self-contained object store"):
                        agent_objects.inventory(self.destination)
                    with self.assertRaisesRegex(ValueError, "self-contained object store"):
                        agent_objects.sweep(self.destination)
                finally:
                    orphan.unlink()

        if not (hasattr(os, "geteuid") and os.geteuid() == 0):
            os.chmod(pack_file, 0o000)
            try:
                with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
                    agent_objects.inventory(self.destination)
                with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
                    agent_objects.sweep(self.destination)
            finally:
                os.chmod(pack_file, 0o644)

        orig_pack = pack_file.read_bytes()
        try:
            pack_file.write_bytes(b"corrupt pack bytes")
            with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
                agent_objects.inventory(self.destination)
            with self.assertRaisesRegex(ValueError, "local Git operation refused or incomplete"):
                agent_objects.sweep(self.destination)
        finally:
            pack_file.write_bytes(orig_pack)

        commit(self.destination, "fictional local commit", **{"note.txt": "public note\n"})
        git(self.destination, "gc", "--quiet")
        self.assertEqual(agent_objects.sweep(self.destination)[0], "ok")


class ProbeEnrollment(Tmp):
    path = "db/apply_probe_example.py"
    new_name = "db/apply_probe_next.py"

    def setUp(self):
        super().setUp()
        git(self.dir, "init", "-q", "-b", "main")
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            self.map_text = fh.read()
        self.base = commit(self.dir, "baseline", **{
            "road/path_map.toml": self.map_text,
            ".github/CODEOWNERS": codeowners.render(tier.load_map()),
        })
        programs = self.dir + "-programs"
        self.road = road_copy(programs, self.base)
        self.addCleanup(shutil.rmtree, programs)

    def decide_probe_change(self, base, head, want, trust_at=None):
        cmd = [sys.executable, os.path.join(self.road, "decide.py"), "plan",
               "--event", "pull_request_target", "--base", base, "--head", head, "--repo", self.dir]
        if trust_at is not None:
            cmd += ["--trust-at", trust_at]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, want, result.stdout + result.stderr)
        if want:
            self.assertIn("probe enrollment", result.stderr)
        return result

    def add_probe(self):
        put(self.dir, self.path, "first fictional probe\n")
        return commit(self.dir, "add probe")

    def enroll(self, pattern, *, regenerate=True, shadowed=False):
        rule = f'  {{ glob = "{pattern}", class = "FLOOR-TEST" }},\n'
        anchor = '  { glob = "db/apply_probe_*.py", class = "TEST" },\n' if shadowed else "rules = [\n"
        current = self.map_text.replace(anchor, anchor + rule)
        map_path = put(self.dir, "road/path_map.toml", current)
        if regenerate:
            put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map(map_path)))
        return commit(self.dir, "register a floor probe")

    def test_first_addition_and_later_edit_after_enrollment(self):
        first = self.add_probe()
        initial = self.decide_probe_change(self.base, first, 0)
        self.assertIn("(TEST 1)", initial.stdout)
        self.assertIn("founder | no", initial.stdout)
        put(self.dir, self.path, "updated fictional probe\n")
        edit = commit(self.dir, "edit probe")
        self.decide_probe_change(first, edit, 2)
        registered = self.enroll(self.path)
        guarded = self.decide_probe_change(first, registered, 0)
        self.assertIn("founder | YES", guarded.stdout)
        put(self.dir, self.path, "next fictional probe version\n")
        next_edit = commit(self.dir, "edit the registered probe")
        self.decide_probe_change(registered, next_edit, 0)

    def test_deletion_and_rename_require_enrollment_for_the_source(self):
        first = self.add_probe()
        for rename in (False, True):
            with self.subTest(rename=rename):
                git(self.dir, "checkout", "-q", "--detach", first)
                command = ("mv", self.path, self.new_name) if rename else ("rm", self.path)
                git(self.dir, *command)
                changed = commit(self.dir, "move or remove probe")
                self.decide_probe_change(first, changed, 2)
                approved_path = self.enroll(self.path)
                self.decide_probe_change(first, approved_path, 0)

    def test_only_exact_enrollment_and_matching_generated_owners_count(self):
        first = self.add_probe()
        put(self.dir, self.path, "updated fictional probe\n")
        edit = commit(self.dir, "edit probe")
        for pattern, regenerate, shadowed in ((self.new_name, True, False), ("db/apply_probe_*.py", True, False),
                                              (self.path, True, True), (self.path, False, False)):
            with self.subTest(pattern=pattern, regenerate=regenerate, shadowed=shadowed):
                git(self.dir, "checkout", "-q", "--detach", edit)
                change = self.enroll(pattern, regenerate=regenerate, shadowed=shadowed)
                if not regenerate:
                    owner_path = os.path.join(self.dir, ".github/CODEOWNERS")
                    with open(owner_path, "a", encoding="utf-8") as fh:
                        fh.write("# Formatting-only change\n")
                    change = commit(self.dir, "add a comment to owners")
                self.decide_probe_change(first, change, 2)

    def test_addition_uses_main_tip_as_well_as_the_merge_base(self):
        first = self.add_probe()
        git(self.dir, "checkout", "-q", "--detach", self.base)
        put(self.dir, self.path, "another fictional first version\n")
        other = commit(self.dir, "add the same probe name from an older tip")
        self.decide_probe_change(first, other, 2)

    def test_stale_sibling_requests_replay_and_the_identical_current_main_tree_runs_normally(self):
        self.add_probe()
        enrolled = self.enroll(self.path)
        sibling = commit(self.dir, "new sibling", **{self.new_name: "second fictional probe\n"})
        git(self.dir, "checkout", "-q", "--detach", self.base)
        git(self.dir, "merge", "--squash", enrolled)
        commit(self.dir, "land first probe and its enrollment")
        other = "db/apply_probe_other.py"
        put(self.dir, other, "third fictional probe\n")
        map_file = os.path.join(self.dir, "road/path_map.toml")
        with open(map_file, encoding="utf-8") as stream:
            current = stream.read()
        anchor = '  { glob = "db/apply_harness.py", class = "FLOOR-TEST" },\n'
        rule = f'  {{ glob = "{other}", class = "FLOOR-TEST" }},\n'
        self.assertEqual(current.count(anchor), 1)
        put(self.dir, "road/path_map.toml", current.replace(anchor, anchor + rule))
        put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map(map_file)))
        main = commit(self.dir, "land a separate legitimate enrollment")
        merged = git(self.dir, "merge-tree", "--write-tree", main, sibling)
        self.assertEqual(git(self.dir, "diff", "--name-status", main, merged), "A\t" + self.new_name)
        for name in (self.path, other, "road/path_map.toml", ".github/CODEOWNERS"):
            self.assertEqual(git(self.dir, "ls-tree", merged, name), git(self.dir, "ls-tree", main, name))
        stale = self.decide_probe_change(main, sibling, 2)
        self.assertIn("replay", stale.stderr)
        self.assertNotIn("founder |", stale.stdout)
        git(self.dir, "cherry-pick", sibling)
        fresh = git(self.dir, "rev-parse", "HEAD")
        self.assertEqual(git(self.dir, "rev-parse", "HEAD^{tree}"), merged)
        result = self.decide_probe_change(main, fresh, 0).stdout
        for line in ("1 changed paths (TEST 1)", "suite | YES", "attack | YES", "founder | no"):
            self.assertIn(line, result)

    def test_stale_branch_outside_admission_keeps_its_regular_route(self):
        main = self.add_probe()
        git(self.dir, "checkout", "-q", "--detach", self.base)
        branch = commit(self.dir, "a guide on its older branch", **{"docs/guide.md": "public guide\n"})
        self.assertIn("1 changed paths (PROSE 1)", self.decide_probe_change(main, branch, 0).stdout)

    def test_existing_mode_change_requires_enrollment(self):
        first = self.add_probe()
        os.chmod(os.path.join(self.dir, self.path), 0o755)
        mode_change = commit(self.dir, "adjust the probe mode")
        self.decide_probe_change(first, mode_change, 2)
        enrolled = self.enroll(self.path)
        self.assertIn("founder | YES", self.decide_probe_change(first, enrolled, 0).stdout)

    def test_near_match_is_outside_the_standalone_probe_namespace(self):
        put(self.dir, "db/nested/apply_probe_example.py", "a fictional nested helper\n")
        first = commit(self.dir, "add nested helper")
        put(self.dir, "db/nested/apply_probe_example.py", "updated fictional helper\n")
        edit = commit(self.dir, "edit nested helper")
        self.decide_probe_change(first, edit, 0)

    def test_unenrolled_probe_edit_with_trust_at_fails_closed_never_full(self):
        tip = self.add_probe()
        put(self.dir, self.path, "updated fictional probe\n")
        edit = commit(self.dir, "edit probe")
        with self.assertRaisesRegex(ValueError, "probe enrollment"):
            decide.tier_flags(self.dir, tip, edit, trust_at=tip, require_probe_enrollment=True)
        res = self.decide_probe_change(tip, edit, 2, trust_at=tip)
        self.assertNotIn("suite | YES", res.stdout)
        # Empty --trust-at must not be coerced to None on a probe change.
        empty = self.decide_probe_change(tip, edit, 2, trust_at="")
        self.assertIn("readable trust commit", empty.stderr)
        # Speculative predecessor enrolling the probe itself cannot override trust_at (main).
        git(self.dir, "checkout", "-q", "--detach", tip)
        pred_enrolled = self.enroll(self.path)
        put(self.dir, self.path, "edit atop unmerged enrollment\n")
        atop_pred = commit(self.dir, "edit probe atop speculative enrollment")
        with self.assertRaisesRegex(ValueError, "probe enrollment"):
            decide.tier_flags(self.dir, pred_enrolled, atop_pred, trust_at=tip, require_probe_enrollment=True)
        self.decide_probe_change(pred_enrolled, atop_pred, 2, trust_at=tip)

    def test_stale_base_with_trust_at_refuses_probe_change(self):
        tip = self.add_probe()
        git(self.dir, "checkout", "-q", "--detach", self.base)
        put(self.dir, self.new_name, "fictional probe on stale base\n")
        stale_branch = commit(self.dir, "add probe atop stale base")
        res = self.decide_probe_change(self.base, stale_branch, 2, trust_at=tip)
        self.assertNotIn("suite | YES", res.stdout)

    def test_speculative_wall_9_blocks_standalone_probes_raw_folded_and_predecessor(self):
        self.assertTrue(decide._touches_wall_9("db/apply_probe_example.py"))
        self.assertTrue(decide._touches_wall_9("db/APPLY_PROBE_example.py"))
        git(self.dir, "update-ref", "refs/remotes/origin/main", self.base)
        git(self.dir, "checkout", "-q", "--detach", self.base)
        put(self.dir, "db/apply_probe_a.py", "speculative predecessor probe\n")
        pred = commit(self.dir, "predecessor adds probe")
        git(self.dir, "checkout", "-q", "--detach", self.base)
        put(self.dir, "docs/guide.md", "public guide\n")
        pr_head = commit(self.dir, "harmless doc change")
        tree = git(self.dir, "merge-tree", "--write-tree", pred, pr_head).split("\n")[0]
        cand = git(self.dir, "commit-tree", tree, "-p", pred, "-m", "the change (#1)")
        pull = {
            "number": 1, "state": "open", "draft": False,
            "base": {"ref": "main"}, "head": {"sha": pr_head}, "user": {"login": "the-maker"},
        }
        git(self.dir, "checkout", "-q", "--detach", self.base)
        prev = os.getcwd()
        os.chdir(self.dir)
        try:
            key, values = decide.bind(f"refs/heads/gh-readonly-queue/main/pr-1-{pred}", pull, pred, cand)
        finally:
            os.chdir(prev)
        self.assertEqual(key, "predecessor_wall")
        self.assertEqual(values, {"b": pred, "m": self.base})

    def test_retired_floor_test_rule_does_not_enroll_probe(self):
        first = self.add_probe()
        put(self.dir, self.path, "updated fictional probe\n")
        edit = commit(self.dir, "edit probe")
        rule = f'  {{ glob = "{self.path}", class = "FLOOR-TEST", retired = true }},\n'
        current = self.map_text.replace("rules = [\n", "rules = [\n" + rule, 1)
        map_path = put(self.dir, "road/path_map.toml", current)
        put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map(map_path)))
        retired_commit = commit(self.dir, "attempt retired enrollment")
        self.decide_probe_change(first, retired_commit, 2)
        self.assertNotIn("suite | YES", self.decide_probe_change(first, edit, 2).stdout)

    def _run_plan(self, base, head, *, event="pull_request_target", for_road=True, trust_at=None, bound_head=None):
        cmd = [sys.executable, "-B", os.path.join(self.road, "decide.py"), "plan",
               "--event", event, "--base", base, "--head", head, "--repo", self.dir]
        if for_road:
            cmd += ["--for", "road"]
        if trust_at is not None:
            cmd += ["--trust-at", trust_at]
        if bound_head is not None:
            cmd += ["--bound-head", bound_head]
        return subprocess.run(cmd, capture_output=True, text=True, env=own_env())

    def _git_stdin(self, text, *args):
        return subprocess.run(
            ["git", "-C", self.dir, "-c", "user.name=t", "-c", "user.email=t@example.edu",
             "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
            input=text, capture_output=True, text=True, check=True, env=own_env(),
        ).stdout.strip()

    def _commit_tree_entry(self, parent, parts, content=b"fictional\n", mode="100644"):
        blob = subprocess.run(
            ["git", "-C", self.dir, "hash-object", "-w", "--stdin"],
            input=content, capture_output=True, check=True, env=own_env(),
        ).stdout.decode().strip()
        leaf_line = f"{mode} blob {blob}\t{parts[-1]}\n"
        cur_hash = self._git_stdin(leaf_line, "mktree")
        for seg in reversed(parts[1:-1]):
            cur_hash = self._git_stdin(f"040000 tree {cur_hash}\t{seg}\n", "mktree")
        root_lines = git(self.dir, "ls-tree", parent).splitlines()
        top = parts[0]
        existing = next((line for line in root_lines if line.endswith("\t" + top)), None)
        if existing and len(parts) == 2:
            sub_lines = git(self.dir, "ls-tree", f"{parent}:{top}").splitlines()
            sub_lines = [line for line in sub_lines if not line.endswith("\t" + parts[-1])]
            sub_lines.append(f"{mode} blob {blob}\t{parts[-1]}")
            cur_hash = self._git_stdin("\n".join(sub_lines) + "\n", "mktree")
        elif existing and len(parts) > 2:
            sub_lines = git(self.dir, "ls-tree", f"{parent}:{top}").splitlines()
            sub_lines = [line for line in sub_lines if not line.endswith("\t" + parts[1])]
            sub_lines.append(f"040000 tree {cur_hash}\t{parts[1]}")
            cur_hash = self._git_stdin("\n".join(sub_lines) + "\n", "mktree")
        root_lines = [line for line in root_lines if not line.endswith("\t" + top)]
        root_lines.append(f"040000 tree {cur_hash}\t{top}")
        root_tree = self._git_stdin("\n".join(root_lines) + "\n", "mktree")
        return git(self.dir, "commit-tree", root_tree, "-p", parent, "-m", "add synthetic entry")

    def test_redacts_wall_founder_and_non_portable_unicode_probe_names(self):
        m = tier.load_map()
        upper_founder = "db/apply_probe_DOSSIER_secret_fictional.py"
        self.assertEqual(tier.classify(upper_founder, m)[0], "WALL-FOUNDER")
        h_upper = self._commit_tree_entry(self.base, upper_founder.split("/"), b"x = 1\n")
        r_upper = self._run_plan(self.base, h_upper, trust_at=self.base)
        self.assertEqual(r_upper.returncode, 2, r_upper.stdout + r_upper.stderr)
        self.assertNotIn("DOSSIER_secret_fictional", r_upper.stdout + r_upper.stderr)
        self.assertIn("founder's path", r_upper.stderr)

        lower_founder = "db/apply_probe_fictional_dossier_secret.py"
        self.assertEqual(tier.classify(lower_founder, m)[0], "WALL-FOUNDER")
        h_f_add = self._commit_tree_entry(self.base, lower_founder.split("/"), b"x = 1\n")
        h_f_edit = self._commit_tree_entry(h_f_add, lower_founder.split("/"), b"x = 2\n")
        r_lower = self._run_plan(h_f_add, h_f_edit, trust_at=h_f_add)
        self.assertEqual(r_lower.returncode, 2, r_lower.stdout + r_lower.stderr)
        self.assertNotIn("fictional_dossier_secret", r_lower.stdout + r_lower.stderr)
        self.assertIn("founder's path", r_lower.stderr)

        sym_founder = "db/apply_probe_fictional_dossier_link.py"
        self.assertEqual(tier.classify(sym_founder, m)[0], "WALL-FOUNDER")
        h_sym = self._commit_tree_entry(self.base, sym_founder.split("/"), b"target.py", mode="120000")
        r_sym = self._run_plan(self.base, h_sym, trust_at=self.base)
        self.assertEqual(r_sym.returncode, 2, r_sym.stdout + r_sym.stderr)
        self.assertNotIn("fictional_dossier_link", r_sym.stdout + r_sym.stderr)
        self.assertIn("founder's path", r_sym.stderr)

        for ch, label in (("\U0001fae9", "u1fae9"), ("\u0897", "u0897")):
            with self.subTest(codepoint=label):
                nonportable = f"db/apply_probe_{ch}secret_probe.py"
                with self.assertRaises(tier.PortableNameError):
                    tier.require_portable_name(nonportable)
                h_np = self._commit_tree_entry(self.base, nonportable.split("/"), b"x = 1\n")
                r_np = self._run_plan(self.base, h_np, trust_at=self.base)
                self.assertEqual(r_np.returncode, 2, r_np.stdout + r_np.stderr)
                self.assertNotIn("secret_probe", r_np.stdout + r_np.stderr)
                self.assertNotIn(ch, r_np.stdout + r_np.stderr)
                self.assertIn("unreadable path", r_np.stderr)

    def test_probe_named_directories_are_blocked_across_wall_9_plan_and_widened_trust(self):
        m = tier.load_map()
        git(self.dir, "update-ref", "refs/remotes/origin/main", self.base)
        pr_head = commit(self.dir, "harmless doc change", **{"docs/guide.md": "fictional guide\n"})
        variants = (
            ("db", "apply_probe_dir.py", "evil.py"),
            ("db", "APPLY_PROBE_dir.py", "evil.py"),
            ("DB", "apply_probe_dir.py", "evil.py"),
        )
        for parts in variants:
            path = "/".join(parts)
            with self.subTest(path=path):
                self.assertTrue(decide._touches_wall_9(path, m))
                pred = self._commit_tree_entry(self.base, parts, b"x = 1\n")
                tree = git(self.dir, "merge-tree", "--write-tree", pred, pr_head).split("\n")[0]
                cand = git(self.dir, "commit-tree", tree, "-p", pred, "-m", "the change (#1)")
                pull = {
                    "number": 1, "state": "open", "draft": False,
                    "base": {"ref": "main"}, "head": {"sha": pr_head}, "user": {"login": "the-maker"},
                }
                git(self.dir, "checkout", "-q", "--detach", self.base)
                prev = os.getcwd()
                os.chdir(self.dir)
                try:
                    key, values = decide.bind(f"refs/heads/gh-readonly-queue/main/pr-1-{pred}", pull, pred, cand)
                finally:
                    os.chdir(prev)
                self.assertEqual(key, "predecessor_wall")
                self.assertEqual(values, {"b": pred, "m": self.base})
                r_plan = self._run_plan(self.base, pred, trust_at=self.base)
                self.assertEqual(r_plan.returncode, 2, r_plan.stdout + r_plan.stderr)
                self.assertIn("probe enrollment", r_plan.stderr)
                computed = tier.compute([("A", path)], m, trust_states={"PRODUCT": "AFTER", "TEST": "AFTER"})
                self.assertTrue(computed["needs"]["attack"])
                self.assertFalse(computed["needs"]["attack_after_merge"])

    def test_folded_probe_twins_cannot_bypass_plan_or_widened_trust(self):
        m = tier.load_map()
        tip = self.add_probe()
        twins = (
            ("db", "APPLY_PROBE_example.py"),
            ("db", "apply_probe_example.PY"),
            ("db", "apply_probe_example.py "),
            ("db", "apply_\u200bprobe_example.py"),
        )
        for parts in twins:
            variant = "/".join(parts)
            with self.subTest(variant=variant):
                self.assertTrue(decide._touches_wall_9(variant, m))
                h_twin = self._commit_tree_entry(tip, parts, b"def probe(q): q('twin')\n")
                r_twin = self._run_plan(tip, h_twin, trust_at=tip)
                self.assertEqual(r_twin.returncode, 2, r_twin.stdout + r_twin.stderr)
                self.assertIn("probe enrollment", r_twin.stderr)
                computed = tier.compute([("A", variant)], m, trust_states={"PRODUCT": "AFTER", "TEST": "AFTER"})
                self.assertTrue(computed["needs"]["attack"])
                self.assertFalse(computed["needs"]["attack_after_merge"])

    def test_speculative_delete_and_readd_fails_closed_while_fresh_probe_passes(self):
        tip = self.add_probe()
        git(self.dir, "rm", "-q", self.path)
        pred_deleted = commit(self.dir, "speculative delete probe")
        put(self.dir, self.path, "# weakened re-add\n")
        atop_readd = commit(self.dir, "re-add weakened probe without enrollment")

        orig_here, orig_load = decide.HERE, decide.tier.load_map
        try:
            decide.HERE = self.road
            decide.tier.load_map = lambda path=None: orig_load(os.path.join(self.road, "path_map.toml"))
            with self.assertRaisesRegex(ValueError, "probe enrollment"):
                decide.tier_flags(self.dir, pred_deleted, atop_readd, trust_at=tip, require_probe_enrollment=True)
        finally:
            decide.HERE, decide.tier.load_map = orig_here, orig_load

        for event, extra in (("pull_request_target", {}), ("merge_group", {"bound_head": atop_readd})):
            with self.subTest(event=event):
                res = self._run_plan(pred_deleted, atop_readd, event=event, trust_at=tip, **extra)
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertIn("probe enrollment", res.stderr)

        git(self.dir, "checkout", "-q", "--detach", pred_deleted)
        put(self.dir, "db/apply_probe_fresh.py", "def probe(q): pass\n")
        fresh = commit(self.dir, "add genuinely fresh probe")
        r_fresh = self._run_plan(pred_deleted, fresh, trust_at=tip)
        self.assertEqual(r_fresh.returncode, 0, r_fresh.stdout + r_fresh.stderr)
        self.assertIn("(TEST 1)", r_fresh.stdout)
        self.assertIn("founder | no", r_fresh.stdout)

    def _run_merge_group_plan(self, base, head, *, trust_at, bound_head=None):
        with tempfile.TemporaryDirectory() as out_dir:
            out_path = os.path.join(out_dir, "github_output")
            cmd = [sys.executable, "-B", os.path.join(self.road, "decide.py"), "plan",
                   "--event", "merge_group", "--for", "road",
                   "--base", base, "--head", head, "--repo", self.dir, "--trust-at", trust_at]
            if bound_head is not None:
                cmd += ["--bound-head", bound_head]
            env = {**own_env(), "GITHUB_OUTPUT": out_path}
            res = subprocess.run(cmd, capture_output=True, text=True, env=env)
            output = Path(out_path).read_text(encoding="utf-8") if os.path.exists(out_path) else ""
            return res, output

    def _merge_candidate(self, base, pr_head, message="merge group candidate"):
        tree = git(self.dir, "merge-tree", "--write-tree", base, pr_head).split("\n")[0]
        return git(self.dir, "commit-tree", tree, "-p", base, "-m", message)

    def test_merge_group_checks_bound_head_ancestry_against_policy_base(self):
        m0 = self.base
        # Case 1A: stale new probe PR cut from M0 behind advanced main M1.
        git(self.dir, "checkout", "-q", "--detach", m0)
        pr_1a = commit(self.dir, "stale probe 1a", **{"db/apply_probe_stale_1a.py": "def probe(q): pass\n"})
        git(self.dir, "checkout", "-q", "--detach", m0)
        m1 = commit(self.dir, "advance main m1", **{"docs/m1.md": "m1\n"})
        cand_1a = self._merge_candidate(m1, pr_1a, "candidate 1a (#1)")
        r_1a, out_1a = self._run_merge_group_plan(m1, cand_1a, trust_at=m1, bound_head=pr_1a)
        self.assertEqual(r_1a.returncode, 2, r_1a.stdout + r_1a.stderr)
        self.assertEqual(out_1a, "")
        self.assertIn("current main", r_1a.stderr)

        # Case 1B: stale sibling probe PR cut before squash+enroll landed on M2.
        git(self.dir, "checkout", "-q", "--detach", m0)
        self.add_probe()
        enrolled = self.enroll(self.path)
        sibling = commit(self.dir, "stale sibling", **{self.new_name: "second fictional probe\n"})
        git(self.dir, "checkout", "-q", "--detach", m1)
        git(self.dir, "merge", "--squash", enrolled)
        commit(self.dir, "land first probe and enrollment")
        other = "db/apply_probe_other.py"
        put(self.dir, other, "third fictional probe\n")
        map_file = os.path.join(self.dir, "road/path_map.toml")
        with open(map_file, encoding="utf-8") as stream:
            current = stream.read()
        anchor = '  { glob = "db/apply_harness.py", class = "FLOOR-TEST" },\n'
        rule = f'  {{ glob = "{other}", class = "FLOOR-TEST" }},\n'
        self.assertEqual(current.count(anchor), 1)
        put(self.dir, "road/path_map.toml", current.replace(anchor, anchor + rule))
        put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map(map_file)))
        m2 = commit(self.dir, "land separate enrollment m2")
        sib_cand = self._merge_candidate(m2, sibling, "candidate 1b (#2)")
        r_1b, out_1b = self._run_merge_group_plan(m2, sib_cand, trust_at=m2, bound_head=sibling)
        self.assertEqual(r_1b.returncode, 2, r_1b.stdout + r_1b.stderr)
        self.assertEqual(out_1b, "")
        self.assertIn("current main", r_1b.stderr)

        # Case 1C: stale probe PR cut from M0 behind valid non-wall speculative predecessor B atop M2.
        git(self.dir, "checkout", "-q", "--detach", m2)
        pred_b = commit(self.dir, "non-wall speculative predecessor", **{"docs/spec.md": "speculative\n"})
        git(self.dir, "checkout", "-q", "--detach", m0)
        pr_1c = commit(self.dir, "stale probe 1c", **{"db/apply_probe_stale_1c.py": "def probe(q): pass\n"})
        spec_cand = self._merge_candidate(pred_b, pr_1c, "candidate 1c (#3)")
        r_1c, out_1c = self._run_merge_group_plan(pred_b, spec_cand, trust_at=m2, bound_head=pr_1c)
        self.assertEqual(r_1c.returncode, 2, r_1c.stdout + r_1c.stderr)
        self.assertEqual(out_1c, "")
        self.assertIn("current main", r_1c.stderr)

        # Positive controls: fresh probe PR cut from M2 passes both directly on M2 and behind B.
        git(self.dir, "checkout", "-q", "--detach", m2)
        fresh = commit(self.dir, "fresh probe", **{"db/apply_probe_fresh_ctrl.py": "def probe(q): pass\n"})
        fresh_cand = self._merge_candidate(m2, fresh, "fresh candidate (#4)")
        r_ok, out_ok = self._run_merge_group_plan(m2, fresh_cand, trust_at=m2, bound_head=fresh)
        self.assertEqual(r_ok.returncode, 0, r_ok.stdout + r_ok.stderr)
        self.assertIn("(TEST 1)", r_ok.stdout)
        self.assertIn("founder | no", r_ok.stdout)
        self.assertIn("run_attack=true", out_ok)

        spec_fresh_cand = self._merge_candidate(pred_b, fresh, "speculative fresh candidate (#5)")
        r_spec_ok, out_spec_ok = self._run_merge_group_plan(pred_b, spec_fresh_cand, trust_at=m2, bound_head=fresh)
        self.assertEqual(r_spec_ok.returncode, 0, r_spec_ok.stdout + r_spec_ok.stderr)
        self.assertIn("(TEST 1)", r_spec_ok.stdout)
        self.assertIn("founder | no", r_spec_ok.stdout)
        self.assertIn("run_attack=true", out_spec_ok)

        # Missing, empty, invalid, and unreadable --bound-head all fail closed without writing GITHUB_OUTPUT.
        for label, bad_bound in (("missing", None), ("empty", ""), ("non_hex", "not-a-sha"), ("unreadable", "0" * 40)):
            with self.subTest(bound_head=label):
                r_bad, out_bad = self._run_merge_group_plan(m2, fresh_cand, trust_at=m2, bound_head=bad_bound)
                self.assertEqual(r_bad.returncode, 2, r_bad.stdout + r_bad.stderr)
                self.assertEqual(out_bad, "")
                self.assertIn("probe enrollment", r_bad.stderr)


class CanonPins(Tmp):
    def test_each_recovered_floor_source_requires_its_exact_bytes(self):
        root, tree = Path(ROOT), Path(self.dir)
        (tree / "exchange").mkdir()
        for name in ("README.md", "GROUNDWORK.md", "ARCHITECTURE.md", "DECISIONS.md",
                     "FORKS.md", "1_Vision.md", "3_Engineering.md", "exchange/MERGED_FLOORS_PROPOSAL.md"):
            (tree / name).symlink_to(root / name)
        sources = (
            "exchange/FLOOR-ENUMERATIONS.md",
            "exchange/DERIVED-FLOORS-PACKET-r2.md",
            "exchange/AC-14-DERIVED-SPECIFICATION-r3.md",
        )
        for name in sources:
            shutil.copyfile(root / name, tree / name)

        def check():
            return subprocess.run([sys.executable, root / "evals/check_pins.py"], cwd=tree,
                                  capture_output=True, text=True)

        intact = check()
        self.assertEqual(intact.returncode, 0, intact.stdout + intact.stderr)
        for name in sources:
            path = tree / name
            original = path.read_bytes()
            self.assertIn(b"\n", original)
            for change, replacement in (("missing", None), ("invalid bytes", b"\xff"),
                                        ("changed line ending", original.replace(b"\n", b"\r\n", 1))):
                with self.subTest(source=name, change=change):
                    if replacement is None:
                        path.unlink()
                    else:
                        path.write_bytes(replacement)
                    result = check()
                    self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                    self.assertIn(name, result.stdout)
            with self.subTest(source=name, change="symlink to the intact source"):
                path.unlink()
                path.symlink_to(root / name)
                result = check()
                path.unlink()
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(name, result.stdout)
            path.write_bytes(original)
        with self.subTest(change="symlinked parent directory"):
            shutil.rmtree(tree / "exchange")
            (tree / "exchange").symlink_to(root / "exchange")
            result = check()
            (tree / "exchange").unlink()
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            for name in sources:
                self.assertIn(name, result.stdout)


class Fast(Tmp):
    def setUp(self):
        super().setUp()
        self.enterContext(patch.dict(os.environ, {}, clear=False))
        os.environ.pop("ROAD_LIVE_ADVISORIES", None)

    def repo(self):
        git(self.dir, "init", "-q", "-b", "main")
        put(self.dir, "kept.md", "a\n"); put(self.dir, "gone.md", "a\n"); put(self.dir, "AGENTS.md", "x\n" * 3)
        put(self.dir, "CLAUDE.md", "x\n" * 3)
        git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "base")
        git(self.dir, "update-ref", "refs/remotes/origin/main", "HEAD")
        return git(self.dir, "rev-parse", "HEAD")

    def test_the_change_is_everything_since_the_merge_base_untracked_files_too(self):
        base = self.repo()
        put(self.dir, "kept.md", "b\n"); git(self.dir, "add", "."); git(self.dir, "commit", "-qm", "second\n\nbody")
        os.remove(os.path.join(self.dir, "gone.md")); put(self.dir, "new.txt", "n\n"); put(self.dir, "a b/c\td.txt", "n\n")
        start, changes, messages = fast.change(self.dir, "origin/main")
        self.assertEqual(start, base)
        self.assertEqual(sorted(changes), [("A", "a b/c\td.txt"), ("A", "new.txt"), ("D", "gone.md"), ("M", "kept.md")])
        self.assertEqual([m.strip() for m in messages], ["second\n\nbody"])
        self.assertEqual(fast.change(self.dir, "0" * 40)[0], base)          # no such commit: origin/main instead
        self.assertEqual(fast.change(self.dir, base, history=self.dir)[1], [("M", "kept.md")])  # commits only
        git(self.dir, "update-ref", "-d", "refs/remotes/origin/main")
        self.assertRaises(RuntimeError, fast.change, self.dir, "0" * 40)
        self.assertEqual(fast.check_scan(self.dir, RuntimeError("x"))[0], "FAIL")  # a change that cannot be found is not clean
        self.assertEqual(fast.check_tier(RuntimeError("x"))[0], "note")

    def test_the_tier_line_never_fails_and_the_scan_fails_on_what_it_finds(self):
        base = self.repo()
        self.assertEqual(fast.check_tier((base, [("M", "packages/spine/walk.py")], []))[0], "note")
        self.assertIn("suite", fast.check_tier((base, [("M", "packages/spine/walk.py")], []))[1])
        self.assertEqual(fast.check_scan(self.dir, (base, [("M", "kept.md")], ["m"]))[0], "ok")
        put(self.dir, "kept.md", KEY)
        verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md"), ("M", ".GitHub/x.yml"), ("A", "sheets/q.md")], []))
        self.assertEqual(verdict, "FAIL")
        self.assertIn("key shape at kept.md:1", words); self.assertIn("cannot see", words)
        self.assertNotIn("sheets", words); self.assertNotIn(KEY, words)
        # a walled path the code-owner file sees is reported, not failed: the code-owner rule and each harness hold it
        put(self.dir, "kept.md", "plain words\n")
        verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md"), ("A", "sheets/q.md")], []))
        self.assertEqual(verdict, "ok"); self.assertIn("1 walled path(s) in this change", words)
        self.assertNotIn("sheets", words)
        verdict, words = fast.check_scan(self.dir, (base, [("A", "sheets/q.md")], []))
        self.assertEqual(verdict, "ok"); self.assertIn("1 walled path(s) in this change", words)
        self.assertNotIn("sheets", words)

    def test_a_letter_case_twin_of_a_walled_path_fails_the_scan_and_is_not_named(self):
        """The map walls it in any letter case; GitHub reads the code-owner file in exact case and asks nobody."""
        base = self.repo()
        for twin in ("Sheets/q.md", "SHEETS/deep/q.md", "exchange/Founder-Lane/x.md", "exchange/sealed-LANE/x.md", "x/dossier.md",
                     "crucible/answers_1.md", ".ENV", "web/.Env.local", "Sheets"):
            verdict, words = fast.check_scan(self.dir, (base, [("A", twin)], []))
            self.assertEqual(verdict, "FAIL", twin)
            self.assertIn("a wall path the code-owner file cannot see (letter case): changed path 1 of 1", words, twin)
            self.assertNotIn(twin, words); self.assertNotIn(twin.lower(), words.lower())
        verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md"), ("A", "sheets/q.md"), ("A", "Sheets/q.md")], []))
        self.assertEqual(verdict, "FAIL"); self.assertIn("changed path 3 of 3", words); self.assertNotIn("heets", words)
        # a twin of a wall that is not the founder's own folder fails too, and may be named
        verdict, words = fast.check_scan(self.dir, (base, [("M", "Road/tier.py")], []))
        self.assertEqual(verdict, "FAIL"); self.assertIn("'Road/tier.py'", words)
        # exact case: seen by the code-owner file, reported, not failed
        for own in ("sheets/q.md", "exchange/founder-lane/x.md", "x/MY_DOSSIER.md", "crucible/ANSWERS_1.md", ".env", "web/.env.local"):
            put(self.dir, own, f"{KEY}\n")  # were it opened, its key shape would fail the line
            verdict, words = fast.check_scan(self.dir, (base, [("A", own)], []))
            self.assertEqual((verdict, words), ("ok", "1 changed paths, 0 messages: clean; 1 walled path(s) in this change: "
                                                      "only the founder lands these"), own)

    def test_a_file_that_replaces_or_adds_to_the_entry_file_is_seen_by_the_code_owner_file(self):
        base = self.repo()
        both = [("A", "AGENTS.override.md"), ("A", "CLAUDE.local.md"), ("A", "packages/spine/AGENTS.override.md"),
                ("A", "exchange/SEATED_SENTENCES_2026-09-24.md"), ("M", "road/attack_identity.toml"),
                ("M", "WIRE_GATE_CHECKLIST.md"), ("M", "exchange/MERGED_DRAFTS_PROPOSAL.md")]
        self.assertEqual(codeowners.unseen([p for _s, p in both], tier.load_map()), [])
        self.assertEqual(fast.check_scan(self.dir, (base, both, [])), ("ok", "7 changed paths, 0 messages: clean"))
        self.assertIn("founder", fast.check_tier((base, both[:2], []))[1])  # and the tier line asks for him
        verdict, words = fast.check_scan(self.dir, (base, [("A", "agents.override.md")], []))  # a twin in another case
        self.assertEqual(verdict, "FAIL"); self.assertIn("cannot see (letter case): 'agents.override.md'", words)

    # #721. Where a file system folds letter case or Unicode form (the machine agents work on), a checkout puts a
    # later node in the place of an earlier one that folds to the same name: a folder where a wall file was, a file
    # where a wall folder was, unreviewed words where reviewed ones were. Main holds no such pair. The cure has two
    # arms, each tested alone below: the tier weighs a path that is, or runs through, a twin of a wall (or of a
    # folder that holds one) as that wall; and the scan refuses any change after which the tree holds two names
    # that fold to one, or a name that folds to a wall's without being it.

    def test_a_folder_named_like_a_protected_file_in_another_letter_case_is_not_a_free_change(self):
        """Found in the attack on #699, on main before it (#721). The scan refused the FILE `claude.md`; the path
        `claude.md/notes.md` was PROSE and clean, and where a file system folds letter case git puts that folder in
        the entry file's place at checkout: the clone has no entry file to read."""
        base = self.repo()  # it holds CLAUDE.md and AGENTS.md
        m = tier.load_map()
        for name in ("CLAUDE.md", "AGENTS.md", "OPERATIONS.md", "REVIEW.md", "3_Engineering.md", "GOAL.md", "1_Vision.md",
                     "PRODUCT_RULINGS.md"):
            through = name.lower() + "/notes.md"
            with self.subTest(path=through):
                self.assertNotIn(tier.classify(name, m)[0], tier.FREE_CLASSES)  # the file itself is weighed
                answer = tier.compute([("A", through)], m)
                refused = fast.check_scan(self.dir, (base, [("A", through)], []))[0] == "FAIL"
                self.assertTrue(refused or answer["needs"]["attack"] or answer["needs"]["founder"] or answer["needs"]["approval"],
                                f"{through}: {answer['line']}; and the scan is clean")
        blob = subprocess.run(["git", "-C", self.dir, "hash-object", "-w", "--stdin"], input="notes\n", capture_output=True,
                              text=True, check=True, env=own_env()).stdout.strip()
        git(self.dir, "-c", "core.ignorecase=false", "update-index", "--add", "--cacheinfo", "100644", blob, "claude.md/notes.md")
        git(self.dir, "-c", "core.ignorecase=false", "commit", "-qm", "a later change: one new document")
        clone = self.dir + "-clone"
        self.addCleanup(shutil.rmtree, clone, True)
        subprocess.run(["git", "clone", "-q", self.dir, clone], capture_output=True, check=True, env=own_env())
        folds = os.path.exists(os.path.join(clone, "agents.MD"))  # no tracked name: only a folding file system has it
        self.assertEqual(os.path.isdir(os.path.join(clone, "CLAUDE.md")), folds)  # what git does; no cure changes it

    # The folders that hold a wall (or a floor), written here a second time on purpose: a file, a link or a
    # submodule in such a folder's place replaces the whole folder where a file system folds names (F2).
    # Under #959/#973, folders holding only handed-over walls (WALL-CHECKS, WALL-WORDS, FLOOR-TEST) ask for
    # `approval` (enforced by road.yml in any case/Unicode form) while folders holding founder walls ask for `founder`.
    WALL_FOLDERS = ("road", ".github", ".github/workflows", "db", "packages", "packages/spine", "packages/spine/tests", "design",
                    "design/console", "design/console/variants", "evals", "web", "web/src", "crucible", "exchange", "sheets",
                    "exchange/founder-lane", "exchange/sealed-lane", "docs", "session", "session/harness", ".claude",
                    "a/.claude", "a/.codex", "a/.env.d", ".cursor", ".devin", ".windsurf")
    HANDED_OVER_WALL_FOLDERS = frozenset({"db", "packages", "packages/spine", "packages/spine/tests", "design",
                                          "design/console", "design/console/variants", "evals", "web"})

    def test_a_file_named_like_a_folder_that_holds_a_wall_is_weighed_as_that_wall_and_its_twin_refused(self):
        base = self.repo()
        m = tier.load_map()
        mine = owned(os.path.join(self.dir, "owners"), self.WALL_FOLDERS)
        for folder in self.WALL_FOLDERS:
            for path in (folder, folder.swapcase(), folder.upper() + ".", folder.title()):
                with self.subTest(path=path):
                    answer = tier.compute([("A", path)], m)  # web/src holds a floor and no wall: no founder/approval
                    want = (("suite", "attack") if folder == "web/src"
                            else ("approval",) if folder in self.HANDED_OVER_WALL_FOLDERS
                            else ("founder",))
                    self.assertEqual([f for f in want if not answer["needs"][f]], [], f"{path}: {answer['line']}")
                    refused = fast.check_scan(self.dir, (base, [("A", path)], []))[0] == "FAIL"
                    if answer["needs"]["founder"]:
                        if path != folder:  # a twin of a founder wall is refused by the scan
                            self.assertTrue(refused, path)
                        else:  # exact spelling: the code-owner file asks him, or the scan refuses (a folder's pattern sees no file)
                            self.assertTrue(path in mine or refused, path)

    def test_the_tree_after_a_change_never_holds_two_names_that_are_one(self):
        """F8, F9: any tracked path, not only a wall. A prose twin of a product file would put words nobody
        attacked where the reviewed file was; two changed paths may collide with each other; composed and
        decomposed accents collide with no warning at all. The tree after the change is the tree it starts from,
        less what it deletes, plus what it adds."""
        git(self.dir, "init", "-q", "-b", "main")
        base = commit(self.dir, "base", **{"kept.md": "a\n", "ARCHITECTURE.md": "reviewed\n", "web/src/App.tsx": "x\n",
                                           "caf\u00e9.md": "c\n", "sheets/q.md": "his\n", "CLAUDE.md": "x\n"})
        refused = (([("A", "architecture.md")], "architecture.md"), ([("A", "web/src/app.tsx")], "web/src/app.tsx"),
                   ([("A", "Web/src/x.tsx")], "Web"), ([("A", "cafe\u0301.md")], "cafe\u0301.md"), ([("A", "KEPT.MD.")], "KEPT.MD."),
                   ([("A", "kept.md/x.md")], "kept.md"), ([("A", "new/a.md"), ("A", "NEW/b.md")], "NEW"),
                   ([("A", "n.md"), ("M", "N.md")], "N.md"), ([("A", "\u017fheets.md"), ("A", "sheets.MD")], "sheets.MD"))
        for changes, named in refused:  # each is named in the finding
            with self.subTest(changes=ascii(changes)):
                verdict, words = fast.check_scan(self.dir, (base, changes, []))
                self.assertEqual(verdict, "FAIL", words)
                self.assertIn(f"'{scan.shown(named)}'", words)
        for twin in ("sheets/Q.md", "Sheets/r.md"):  # a founder's path is never named, only placed
            verdict, words = fast.check_scan(self.dir, (base, [("M", "kept.md"), ("A", twin)], []))
            self.assertEqual(verdict, "FAIL"); self.assertIn("changed path 2 of 2", words); self.assertNotIn("heets", words)
        for changes in ([("D", "kept.md"), ("A", "Kept.md")], [("M", "kept.md"), ("A", "notes/new.md")],
                        [("D", "ARCHITECTURE.md"), ("A", "architecture.md")], [("A", "cafe.md")], [("A", "\u0131.md"), ("A", "i.md")]):
            with self.subTest(changes=ascii(changes)):  # a rename in another case, a plain change, distinct names
                self.assertEqual(fast.check_scan(self.dir, (base, changes, []))[0], "ok")
        self.assertEqual(fast.check_scan(self.dir, ("0" * 40, [("A", "x.md")], []))[0], "FAIL")  # no tree to list: not clean
        # a link and a submodule are nodes of the tree like a file (F6): the tree the change starts from holds both
        index = dict(own_env(), GIT_INDEX_FILE=os.path.join(self.dir, ".git", "other-index"))
        link = subprocess.run(["git", "-C", self.dir, "hash-object", "-w", "--stdin"], input="kept.md", capture_output=True,
                              text=True, check=True, env=own_env()).stdout.strip()
        for args in (["read-tree", base], ["update-index", "--add", "--cacheinfo", f"120000,{link},Notes"],
                     ["update-index", "--add", "--cacheinfo", f"160000,{base},vendor/lib"]):
            subprocess.run(["git", "-C", self.dir, *args], check=True, env=index)
        tree = subprocess.run(["git", "-C", self.dir, "write-tree"], capture_output=True, text=True, check=True, env=index).stdout.strip()
        linked = git(self.dir, "commit-tree", tree, "-p", base, "-m", "a link and a submodule")
        for path in ("notes/a.md", "NOTES", "vendor/LIB", "Vendor/lib/x.md"):
            with self.subTest(path=path):
                self.assertEqual(fast.check_scan(self.dir, (linked, [("A", path)], []))[0], "FAIL", path)
        self.assertEqual(fast.check_scan(self.dir, (linked, [("A", "vendor/other.md")], []))[0], "ok")
        elsewhere = os.path.join(self.dir, "a checkout of one commit")  # the workflow's form: the tree has no
        os.makedirs(elsewhere)                                          # history, the history repository is named
        self.assertEqual(fast.check_scan(elsewhere, (base, [("A", "architecture.md")], []), history=self.dir)[0], "FAIL")
        self.assertEqual(fast.check_scan(elsewhere, (base, [("A", "notes/new.md")], []), history=self.dir)[0], "ok")

    def test_a_twin_through_git_the_planner_the_scan_a_clone_a_pull_and_the_clone_script(self):
        """Real git end to end. Main holds the entry file, the road and a product file as reviewed; a later change
        adds one thing: a folder twin of the entry file (F1), a link twin of the road's folder (F2, F6), a prose
        twin of the product file (F8). road.yml's plan (a real process) must name the founder and fail the twin
        guard (#973) for the two walls; the fast checks' scan, on the change as it reads it, must refuse all three.
        And what git does without the cure, on this file system: a clone, a pull and road/clone-for-agents of the
        change leave the twin in the place."""
        origin = os.path.join(self.dir, "origin")
        put(origin, "CLAUDE.md", "the entry file\n"); put(origin, "AGENTS.md", "the entry file\n")
        put(origin, "road/tier.py", "reviewed\n"); put(origin, "ARCHITECTURE.md", "reviewed\n"); put(origin, "README.md", "plain\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "base")
        git(origin, "config", "uploadpack.allowFilter", "true")
        base = git(origin, "rev-parse", "HEAD")
        script, road = os.path.join(HERE, "clone-for-agents"), road_copy(os.path.join(self.dir, "plan"), base)
        cases = {"claude.md/notes.md": ("100644", "notes\n", "CLAUDE.md", True), "Road": ("120000", "README.md", "road", True),
                 "architecture.md": ("100644", "words no reviewer saw\n", "ARCHITECTURE.md", False)}
        for k, (twin, (mode, text, place, wall)) in enumerate(cases.items()):
            with self.subTest(twin=twin):
                git(origin, "update-ref", "refs/heads/main", base)
                pulled = os.path.join(self.dir, f"pulled{k}")
                git(self.dir, "clone", "-q", "file://" + origin, pulled)  # an agent's clone, made before the change
                blob = subprocess.run(["git", "-C", origin, "hash-object", "-w", "--stdin"], input=text, capture_output=True,
                                      text=True, check=True, env=own_env()).stdout.strip()
                index = dict(own_env(), GIT_INDEX_FILE=os.path.join(self.dir, f"index{k}"))
                for args in (["read-tree", base], ["update-index", "--add", "--cacheinfo", f"{mode},{blob},{twin}"]):
                    subprocess.run(["git", "-C", origin, "-c", "core.ignorecase=false", *args], check=True, env=index)
                tree = subprocess.run(["git", "-C", origin, "write-tree"], capture_output=True, text=True, check=True, env=index).stdout.strip()
                head = git(origin, "commit-tree", tree, "-p", base, "-m", "a later change: one new name")
                git(origin, "update-ref", "refs/heads/main", head)
                found = fast.change(origin, base, history=origin)
                self.assertEqual(found[1], [("A", twin)])                 # the change is the twin alone
                verdict, words = fast.check_scan(origin, found)
                self.assertEqual(verdict, "FAIL", words)
                outputs = put(self.dir, f"plan{k}.out")
                done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "pull_request_target",
                                       "--base", base, "--head", head, "--repo", origin], capture_output=True, text=True,
                                      env=dict(os.environ, GITHUB_OUTPUT=outputs))
                self.assertEqual((done.returncode, done.stderr), (1 if wall else 0, ""))
                with open(outputs, encoding="utf-8") as fh:
                    plan = dict(line.split("=") for line in fh.read().split())
                if wall:
                    self.assertEqual(plan["founder"], "true", done.stdout)
                clone, agents = os.path.join(self.dir, f"clone{k}"), os.path.join(self.dir, f"agents{k}")
                git(self.dir, "clone", "-q", "file://" + origin, clone)
                subprocess.run(["git", "-C", pulled, "pull", "-q", "--ff-only"], capture_output=True, env=own_env())
                done = subprocess.run(["sh", script, agents], cwd=pulled, capture_output=True, text=True, env=own_env())
                self.assertEqual(done.returncode, 0, done.stderr)
                folds = os.path.exists(os.path.join(clone, "readme.MD"))  # no tracked name: only a folding file system has it
                for where in (clone, pulled, agents):  # what git does with the twin of a file; no cure changes it
                    full = os.path.join(where, place)
                    if place == "CLAUDE.md":
                        self.assertEqual(os.path.isdir(full), folds, where)
                    elif place == "ARCHITECTURE.md":
                        with open(full, encoding="utf-8") as fh:
                            self.assertEqual(fh.read() != "reviewed\n", folds, where)

    def test_a_folder_name_does_not_switch_the_key_shape_scan_off(self):
        """Only a path the MAP classes WALL-FOUNDER is left unopened. A folder that merely carries one of his
        folders' names is nobody's wall (not the map's, the code-owner file's or the sparse list's): it is checked
        out everywhere, so it is opened and scanned like any other path."""
        base = self.repo()
        m = tier.load_map()
        looks = ["web/src/sheets/keys.ts", "packages/spine/sheets/conf.py", "docs/exchange/founder-lane/n.md",
                 "tools/crucible/ANSWERS.py", "web/src/exchange/sealed-lane/k.ts"]
        for path in looks + ["web/src/plain/keys.ts"]:
            self.assertNotIn("founder", tier.NEEDS[tier.classify(path, m)[0]], path)  # no wall by the map
            put(self.dir, path, f"token = '{KEY}'\n")
            verdict, words = fast.check_scan(self.dir, (base, [("A", path)], []))
            self.assertEqual((verdict, words), ("FAIL", f"key shape at {path}:1"), path)
            put(self.dir, path, "nothing here\n")
            self.assertEqual(fast.check_scan(self.dir, (base, [("A", path)], [])), ("ok", "1 changed paths, 0 messages: clean"), path)
        put(self.dir, looks[0], f"{KEY}\n")
        verdict, words = fast.check_scan(self.dir, (base, [("A", "sheets/q.md"), ("M", looks[0])], []))  # beside a real one
        self.assertEqual((verdict, words), ("FAIL", "key shape at web/src/sheets/keys.ts:1"))
        # the other walls are opened too: only the founder's own class is not
        for path in ("road/x.py", ".github/workflows/x.yml", "3_Engineering.md", "PRODUCT_RULINGS.md", "db/apply_harness.py"):
            self.assertTrue(tier.walled(tier.classify(path, m)[0]), path)  # a wall: his, or an approver's (#959)
            put(self.dir, path, f"{KEY}\n")
            self.assertEqual(fast.check_scan(self.dir, (base, [("M", path)], [])), ("FAIL", f"key shape at {path}:1"), path)
        # a name with a control character fails, whatever a part of it looks like
        for name in ("a\nsheets/x", "docs/a\nexchange/founder-lane/x.md", "b\tcrucible/ANSWERS_1.md", "web/a\x7f/.env"):
            if tier.classify(name, m)[0] == "WALL-FOUNDER":
                continue  # (the map's own any-place rules still make such a name his)
            verdict, words = fast.check_scan(self.dir, (base, [("A", name)], []))
            self.assertEqual((verdict, words), ("FAIL", "control character in a path name (changed path 1 of 1)"), name)
        self.assertEqual(fast.check_scan(self.dir, (base, [("A", "a\nsheets/x")], []))[0], "FAIL")  # the brief's own name

    def test_a_path_the_agents_machine_cannot_write_is_refused_and_does_not_empty_the_work_tree(self):
        """#747. A change that adds a path longer than the agents' machine can write (here 1,217 bytes, every name
        within 255, so Linux and the workflow check it out) is refused by the fast checks, or weighed with the founder.
        Found in the attack on #732, round one: there before it on main, neither touched nor made reachable by it.
        On the agents' Mac a checkout stops at the first path it cannot write. A fresh clone and road/clone-for-agents
        then hold nothing that sorts after it (here nothing at all: no entry file, no Card, no walls), and a pull of
        it fails and leaves the clone at the commit before, for every later change too."""
        origin = os.path.join(self.dir, "origin")
        put(origin, "CLAUDE.md", "the entry file\n"); put(origin, "AGENTS.md", "the entry file\n")
        put(origin, "3_Engineering.md", "the law\n"); put(origin, "README.md", "plain\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "base")
        base = git(origin, "rev-parse", "HEAD")
        long = "!notes/" + "/".join(["x" * 200] * 6) + "/a.md"  # 1,217 bytes, a document; it sorts before every wall
        blob = subprocess.run(["git", "-C", origin, "hash-object", "-w", "--stdin"], input="words\n", capture_output=True,
                              text=True, check=True, env=own_env()).stdout.strip()
        index = dict(own_env(), GIT_INDEX_FILE=os.path.join(self.dir, "index"))
        for args in (["read-tree", base], ["update-index", "--add", "--cacheinfo", f"100644,{blob},{long}"]):
            subprocess.run(["git", "-C", origin, *args], check=True, env=index)
        tree = subprocess.run(["git", "-C", origin, "write-tree"], capture_output=True, text=True, check=True, env=index).stdout.strip()
        git(origin, "update-ref", "refs/heads/main", git(origin, "commit-tree", tree, "-p", base, "-m", "one new document"))
        found = fast.change(origin, base, history=origin)
        self.assertEqual(found[1], [("A", long)])  # the change is that one path
        answer = tier.compute(found[1], tier.load_map())
        verdict, words = fast.check_scan(origin, found, history=origin)
        clone = os.path.join(self.dir, "clone")
        subprocess.run(["git", "clone", "-q", "file://" + origin, clone], capture_output=True, env=own_env())
        short = len(long.encode()) >= os.pathconf(self.dir, "PC_PATH_MAX")  # 1,024 on the agents' Mac, 4,096 on Linux
        self.assertEqual(os.path.exists(os.path.join(clone, "CLAUDE.md")), not short)  # what git does here; no cure changes it
        self.assertTrue(verdict == "FAIL" or answer["needs"]["founder"], f"{answer['line']}; and the scan: {words}")

    def test_an_attributes_file_that_makes_git_write_other_bytes_at_a_wall_file_is_weighed_as_that_wall(self):
        """#748. A `.gitattributes` whose rules reach a wall file (here `working-tree-encoding`: every checkout writes
        other bytes at the wall's place, and `git status` says nothing) asks the founder, or is refused by the scan.
        Found in the attack on #732, round one: there before it on main, neither touched nor made reachable by it."""
        origin = os.path.join(self.dir, "origin")
        walls = {"CLAUDE.md": "the entry file\n", "AGENTS.md": "the entry file\n", "design/console/DESIGN.md": "his words\n"}
        for name, text in walls.items():
            put(origin, name, text)
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "base")
        base = git(origin, "rev-parse", "HEAD")
        cases = ((".gitattributes", "CLAUDE.md working-tree-encoding=UTF-32\nAGENTS.md working-tree-encoding=UTF-32\n", "CLAUDE.md"),
                 ("design/console/.gitattributes", "DESIGN.md working-tree-encoding=UTF-32\n", "design/console/DESIGN.md"))
        for k, (attributes, text, wall) in enumerate(cases):
            with self.subTest(path=attributes):
                git(origin, "reset", "-q", "--hard", base)
                put(origin, attributes, text); git(origin, "add", "--", attributes); git(origin, "commit", "-qm", "one attributes file")
                found = fast.change(origin, base, history=origin)
                self.assertEqual(found[1], [("A", attributes)])  # the change is that one file; no wall path is in it
                clone = os.path.join(self.dir, f"clone{k}")
                git(self.dir, "clone", "-q", "file://" + origin, clone)
                with open(os.path.join(clone, wall), "rb") as fh:
                    self.assertNotEqual(fh.read(), walls[wall].encode())  # what git does at checkout; no cure changes it
                self.assertEqual(git(clone, "status", "--porcelain"), "")  # and it says nothing
                answer = tier.compute(found[1], tier.load_map())
                verdict, words = fast.check_scan(origin, found, history=origin)
                self.assertTrue(answer["needs"]["founder"] or verdict == "FAIL", f"{answer['line']}; and the scan: {words}")

    # #747. A tree that a machine which clones this repository cannot write must not land. The bound (measured on the
    # agents' Mac, FAILURE-MODES in the pull request): a whole relative path of at most 512 bytes of UTF-8 and a name of
    # at most 255 bytes (and at most 255 UTF-16 units once decomposed), each in the longer of the stored and the
    # decomposed form; a symbolic link's target at most 512 bytes; no name git itself refuses (`.git` in any form,
    # `git~1`). There a whole path of 1,023 bytes arrives and 1,024 does not: the bound leaves 511 bytes for the
    # clone's own folder (137 the largest in use), and main's longest path is 77 bytes.

    def test_a_tree_within_the_bound_arrives_whole_and_a_path_over_it_is_refused_by_position(self):
        base = self.repo()
        u_dia_macron = chr(0x1D6)  # two bytes stored, three UTF-16 units (five bytes) once decomposed
        refused = {
            "a path of 513 bytes": [("A", a_path_of(513))],
            "a name of 256 bytes": [("A", "notes/" + "n" * 253 + ".md")],
            "a path within the bound composed, over it decomposed": [("A", "notes/" + "/".join([chr(0xE9) * 120] * 2) + "/a.md")],
            "a name of 258 bytes in 86 characters (over Linux's name limit only)": [("A", "notes/" + chr(0x6587) * 86)],
            "a name of 175 bytes, 261 UTF-16 units decomposed (over the units only)": [("A", "n/" + u_dia_macron * 86 + ".md")],
            "a path made long by a rename": [("D", "kept.md"), ("A", a_path_of(600))],
            "a symbolic link whose target is over the bound": [("A", "notes/link")],
            "a name git refuses (.git)": [("A", "notes/.git/config")],
            "a name git refuses (.GIT.)": [("A", "notes/.GIT./config")],
            "a name git refuses (zero-width .git)": [("A", "notes/." + chr(0x200C) + "git/config")],
            "a name git refuses (git~1)": [("A", "notes/GIT~1/config")],
        }
        os.makedirs(os.path.join(self.dir, "notes"))
        os.symlink("t" * 513, os.path.join(self.dir, "notes", "link"))
        for label, changes in refused.items():
            with self.subTest(label=label):
                verdict, words = fast.check_scan(self.dir, (base, changes, []))
                self.assertEqual(verdict, "FAIL", words)
                self.assertIn(f"changed path {len(changes)} of {len(changes)}", words)  # by its place,
                self.assertNotIn(changes[-1][1], words)                                   # never by its name
        os.remove(os.path.join(self.dir, "notes", "link"))
        os.symlink("t" * 512, os.path.join(self.dir, "notes", "link"))
        accepted = {
            "a path of 512 bytes": a_path_of(512), "a name of 255 bytes": "notes/" + "n" * 252 + ".md",
            "a path of 200 bytes": a_path_of(200), "a name of 99 bytes in CJK": "notes/" + chr(0x6587) * 32 + ".md",
            "a name of 100 bytes in Devanagari": "notes/" + chr(0x915) * 32 + "a.md",
            "a link whose target is 512 bytes": "notes/link", "a deep tree of short names, 512 bytes": "/".join(["a"] * 255) + ".md",
            "a name like .git that git keeps (.git~1)": "notes/.git~1/x.md"}
        for label, path in accepted.items():
            with self.subTest(label=label):
                self.assertEqual(fast.check_scan(self.dir, (base, [("A", path)], []))[0], "ok")
        # and through real git here: a tree that holds a path at the bound arrives whole
        origin = os.path.join(self.dir, "origin")
        put(origin, "CLAUDE.md", "the entry file\n"); put(origin, a_path_of(512), "words\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "at the bound")
        clone = os.path.join(self.dir, "c")
        subprocess.run(["git", "clone", "-q", "file://" + origin, clone], capture_output=True, check=True, env=own_env())
        self.assertTrue(os.path.isfile(os.path.join(clone, "CLAUDE.md")) and os.path.isfile(os.path.join(clone, a_path_of(512))))

    def test_a_link_target_is_measured_from_git_not_only_from_the_tree_under_check(self):
        """A link git records (mode 120000) is measured from git's own object (its size, nothing fetched), so a target
        no machine here could write (1,024 bytes: the agents' Mac cannot make the link, so no tree here holds it) is
        refused all the same. A link whose target can be measured neither from git nor from the tree is refused."""
        origin = os.path.join(self.dir, "origin")
        put(origin, "CLAUDE.md", "the entry file\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "base")
        git(origin, "config", "uploadpack.allowFilter", "true")
        base = git(origin, "rev-parse", "HEAD")
        empty = os.path.join(self.dir, "a tree that holds nothing"); os.makedirs(empty)
        for size, verdict in ((1024, "FAIL"), (513, "FAIL"), (512, "ok")):
            with self.subTest(target=size):
                blob = subprocess.run(["git", "-C", origin, "hash-object", "-w", "--stdin"], input="t" * size, capture_output=True,
                                      text=True, check=True, env=own_env()).stdout.strip()
                index = dict(own_env(), GIT_INDEX_FILE=os.path.join(self.dir, f"index{size}"))
                for args in (["read-tree", base], ["update-index", "--add", "--cacheinfo", f"120000,{blob},notes/link"]):
                    subprocess.run(["git", "-C", origin, *args], check=True, env=index)
                tree = subprocess.run(["git", "-C", origin, "write-tree"], capture_output=True, text=True, check=True, env=index).stdout.strip()
                git(origin, "update-ref", "refs/heads/main", git(origin, "commit-tree", tree, "-p", base, "-m", "a link"))
                found = fast.change(empty, base, history=origin)
                self.assertEqual(found[1], [("A", "notes/link")])
                v, words = fast.check_scan(empty, found, history=origin)
                self.assertEqual(v, verdict, words)
        # history without the link's object (a partial clone, as the workflow's) and no tree that holds it: refused
        partial = os.path.join(self.dir, "partial")
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + origin, partial],
                       capture_output=True, check=True, env=own_env())
        found = fast.change(empty, base, history=partial)
        with patch.dict(os.environ, {"GIT_NO_LAZY_FETCH": "1"}):
            v, words = fast.check_scan(empty, found, history=partial)
        self.assertEqual(v, "FAIL", words); self.assertIn("cannot be measured", words); self.assertNotIn("notes/link", words)

    def test_a_path_already_over_the_bound_in_the_tree_refuses_any_change(self):
        """A tree that holds such a path (landed by another road) is refused whatever the change: it blocks every clone."""
        with patch.object(fast, "tree_after", return_value={"kept.md", a_path_of(600)}):
            verdict, words = fast.check_scan(self.dir, ("fictional-tree", [("M", "kept.md")], []))
        self.assertEqual(verdict, "FAIL"); self.assertIn("proposed tree", words); self.assertNotIn(a_path_of(600), words)

    # #748. A file that tells git to write other bytes than the reviewed ones at checkout is a change to the checks,
    # wherever it sits. Measured (FAILURE-MODES): `.gitattributes` (working-tree-encoding, text/eol, ident; and filter=lfs
    # on the agents' machine, whose configuration declares that filter required while its program is absent, which empties
    # the clone) at the root, in a prose folder, in a twin-named folder, in a wall folder; `.lfsconfig` steers that filter.
    # Cleared by the same measurement: `.gitmodules`, `.gitignore` (a wall already), `.mailmap`: they keep their class.

    def test_every_file_git_reads_to_decide_what_a_clone_writes_is_a_change_to_the_checks(self):
        base = self.repo()
        m = tier.load_map()
        everything = ("suite", "attack", "founder")
        for name in (".gitattributes", ".lfsconfig"):
            for where in ("", "docs/", "design/console/", "road/", "packages/spine/tests/", "web/src/console/", "a/b/c/"):
                path = where + name
                with self.subTest(path=path):
                    needs = tier.compute([("A", path)], m)["needs"]
                    self.assertEqual([f for f in everything if not needs[f]], [], path)
                    self.assertEqual(codeowners.unseen([path], m), [])  # the code-owner file asks the founder
            for twin in (name.upper(), "Design/console/" + name, name.replace("s", chr(0x17F)), "docs/" + name + "."):
                with self.subTest(path=ascii(twin)):
                    needs = tier.compute([("A", twin)], m)["needs"]
                    self.assertEqual([f for f in everything if not needs[f]], [], ascii(twin))
                    if twin.startswith("Design/"):
                        # #959: the folder no longer holds a file that asks for him (its design law asks for an
                        # approver), so its twin is no wall of his; the file itself, spelled as the map spells it,
                        # asks for him, and the code-owner file sees it
                        self.assertEqual(codeowners.unseen([twin], m), [], ascii(twin))
                        self.assertEqual(fast.check_scan(self.dir, (base, [("A", twin)], []))[0], "ok", ascii(twin))
                    else:
                        self.assertEqual(fast.check_scan(self.dir, (base, [("A", twin)], []))[0], "FAIL", ascii(twin))
        for name, klass in ((".gitmodules", "UNKNOWN"), (".mailmap", "UNKNOWN"), (".gitignore", "WALL-CHECKS")):
            self.assertEqual(tier.classify(name, m)[0], klass, name)  # cleared by measurement: as they were

    def made_tree(self):
        """A small tree `check-fast` passes on: a stand-in oracle (as the `fixed` test makes), two test modules
        that reach no database, the road's own two test files as stand-ins, the map and its code-owner file."""
        tree = os.path.join(self.dir, "tree")
        put(tree, "evals/run_evals.py", textwrap.dedent("""
            GATES = [("canon-pins", "python3 -c pass"), ("spine-statespec", "false"), ("db-apply", "false")]
            GATE_CHECKS = [("pii-lint", "python3 -m unittest packages.spine.tests.test_register")]
            GATE_CHECK_WAIVERS = {}
            def run_card_guard(): return True
            """))
        passing = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n"
        put(tree, f"{suite.TESTS}/test_register.py", passing); put(tree, f"{suite.TESTS}/test_plain.py", passing)
        put(tree, "road/test_road.py", "pass\n"); put(tree, "road/test_checks.py", "pass\n")
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            put(tree, "road/path_map.toml", fh.read())
        put(tree, ".github/CODEOWNERS", codeowners.render(tier.load_map()))
        for path in ("road/requirements.txt", "packages/spine/requirements-runtime.txt"):
            put(tree, path, DependencyLocks.options + DependencyLocks.pin)
        put(tree, f"{suite.TESTS}/db_util.py", DependencyLocks.service)
        put(tree, "Dockerfile", "FROM node:26-slim@sha256:" + "a" * 64 + "\n"
            + "FROM python:3.14-slim@sha256:" + "b" * 64 + "\n")
        put(tree, "AGENTS.md", "x\n"); put(tree, "CLAUDE.md", "x\n")
        git(tree, "init", "-q", "-b", "main"); git(tree, "add", "-A"); git(tree, "commit", "-qm", "the tree")
        git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        return tree

    def run_fast_lines(self, tree, extra=()):
        """-> (exit code, {check: verdict}, output lines)"""
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = fast.main(["--tree", tree, *extra])
        lines = out.getvalue().split("\n")[:-1]
        self.assertEqual([line for line in lines if line.lstrip().startswith("::")], [])  # no line is a command to the runner
        checks = {m.group(2): m.group(1) for m in (re.match(r"(ok|note|FAIL) +[0-9.]+s  ([^:]+):", line) for line in lines) if m}
        return code, checks, lines

    def run_fast(self, tree, extra=()):
        """-> (exit code, {check: verdict}, the last line)"""
        code, checks, lines = self.run_fast_lines(tree, extra)
        return code, checks, lines[-1]

    def test_fast_accepts_an_earlier_named_stage_but_still_requires_external_pins(self):
        tree = self.made_tree()
        pinned = "FROM --platform=linux/amd64 python:3.14-slim@sha256:" + "a" * 64 + " AS Installed\n"
        for stages, expected in ((pinned + "FROM installed AS Run\nFROM run\n", "ok"),
                                 ("FROM scratch AS empty\nFROM empty\n", "ok"),
                                 (pinned + "FROM python:3.14-slim AS loose\nFROM loose\n", "FAIL"),
                                 ("FROM later\n" + pinned + "FROM installed AS later\n", "FAIL")):
            with self.subTest(stages=stages):
                put(tree, "Dockerfile", stages)
                code, checks, _ = self.run_fast(tree)
                self.assertEqual(checks["dependency locks"], expected)
                self.assertEqual(code, 0 if expected == "ok" else 1)

    def test_pinned_stage_alias_on_a_continuation_line(self):
        tree = self.made_tree()
        base = "FROM python:3.14-slim@sha256:" + "a" * 64
        for separator in (" ", " \\\n    "):
            with self.subTest(separator=separator):
                put(tree, "Dockerfile", base + separator + "AS build\nFROM build\n")
                code, checks, _ = self.run_fast(tree)
                self.assertEqual((code, checks["dependency locks"]), (0, "ok"))

    def test_hash_required_wheel_accepts_an_inline_dependency_comment(self):
        tree = self.made_tree()
        pin = DependencyLocks.pin.rstrip()
        for comment in ("", "  # required by example-app"):
            with self.subTest(comment=comment):
                put(tree, "road/requirements.txt", DependencyLocks.options + pin + comment + "\n")
                code, checks, _ = self.run_fast(tree)
                self.assertEqual((code, checks["dependency locks"]), (0, "ok"))

    def test_fast_check_rejects_a_database_image_without_a_digest(self):
        tree = self.made_tree()
        for source in ('IMAGE = "pgvector/pgvector:pg18"\n', 'IMAGE = "scratch"\n', ''):
            with self.subTest(source=source):
                put(tree, f"{suite.TESTS}/db_util.py", source)
                code, checks, _ = self.run_fast(tree)
                self.assertEqual(checks["dependency locks"], "FAIL")
                self.assertEqual(code, 1)

    def test_the_fast_canary_watch_refuses_changed_bytes_names_symlinks_and_commit_messages_without_echoing_the_match(self):
        tree = self.made_tree()
        canary = "01234567-4567-4000-8abc-0123456789ab"
        fingerprint = hashlib.sha256(canary.encode()).hexdigest()
        before = put(tree, "old.txt", canary)
        git(tree, "add", "old.txt")
        git(tree, "commit", "-qm", "fixture baseline")
        git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": fingerprint}):
            self.assertEqual(self.run_fast(tree)[1]["twin canary"], "ok")
            leaked = put(tree, "changed.txt")
            with open(leaked, "wb") as fh:
                fh.write(b"\xff" + canary.upper().encode() + b"\x00")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                self.assertEqual(fast.main(["--tree", tree]), 1)
            output = stdout.getvalue()
            self.assertIn("twin canary: configured canary found in a changed file", output)
            for hidden in (canary, canary.upper(), fingerprint, "changed.txt"):
                self.assertNotIn(hidden, output)
            self.assertNotIn("road/test_road.py", output)
            os.remove(leaked)
            name = put(tree, canary + ".txt")
            with contextlib.redirect_stdout(io.StringIO()) as named:
                self.assertEqual(fast.main(["--tree", tree]), 1)
            self.assertIn("found in a changed file name", named.getvalue())
            for hidden in (canary, fingerprint):
                self.assertNotIn(hidden, named.getvalue())
            os.remove(name)
            link = os.path.join(tree, "link")
            os.symlink(canary, link)
            self.assertEqual(self.run_fast(tree)[1]["twin canary"], "FAIL")
            os.remove(link)
            # Commit message carrying the held-out canary GUID must also fail without echo.
            put(tree, "clean_note.txt", "ordinary note\n")
            git(tree, "add", "clean_note.txt")
            git(tree, "commit", "-qm", f"fictional note mentioning {canary.upper()}")
            with contextlib.redirect_stdout(io.StringIO()) as committed:
                self.assertEqual(fast.main(["--tree", tree]), 1)
            commit_out = committed.getvalue()
            self.assertIn("twin canary: configured canary found in a commit message", commit_out)
            for hidden in (canary, canary.upper(), fingerprint, "clean_note.txt"):
                self.assertNotIn(hidden, commit_out)
            git(tree, "reset", "--hard", "-q", "origin/main")
            # A removed copy does not leak new file bytes.
            os.remove(before)
            self.assertEqual(self.run_fast(tree)[1]["twin canary"], "ok")

    def test_the_fast_canary_watch_names_missing_and_invalid_evidence_and_protects_wall_founder(self):
        tree = self.made_tree()
        canary = "01234567-4567-4000-8abc-0123456789ab"
        fingerprint = hashlib.sha256(canary.encode()).hexdigest()
        with patch.dict(os.environ):
            os.environ.pop("TWIN_CANARY_SHA256", None)
            self.assertEqual(self.run_fast(tree)[1]["twin canary"], "note")
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": "fictional-invalid-setting"}):
            code, checks, _ = self.run_fast(tree)
        self.assertEqual((code, checks), (1, {"object inventory": "note", "twin canary": "FAIL"}))
        # Direct WALL-FOUNDER paths (including nested founder rules under crucible/ and exchange/) are skipped as note.
        secret_path = put(tree, "sheets/fictional_secret.txt", canary + "\n")
        put(tree, "crucible/ANSWERS.md", canary + "\n")
        put(tree, "exchange/founder-lane/fictional_secret.txt", canary + "\n")
        put(tree, "exchange/sealed-lane/fictional_secret.txt", canary + "\n")
        alias_dir = os.path.join(tree, "public_alias")
        os.symlink(os.path.join(tree, "sheets"), alias_dir)
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": fingerprint}):
            for founder_rel in (
                "sheets/fictional_secret.txt",
                "SHEETS/fictional_secret.txt",
                "crucible/ANSWERS.md",
                "exchange/founder-lane/fictional_secret.txt",
                "exchange/sealed-lane/fictional_secret.txt",
            ):
                with self.subTest(founder_path=founder_rel):
                    self.assertEqual(
                        fast.check_twin_canary(tree, ("base", [("A", founder_rel)], [])),
                        ("note", "no match in inspected changes; evidence unavailable for founder paths"),
                    )
            # Public non-walled paths under crucible/ and exchange/ MUST be inspected (never misclassified via _folders).
            crucible_pub = put(tree, "crucible/public_note.txt", canary + "\n")
            exchange_pub = put(tree, "exchange/public_note.txt", canary + "\n")
            crucible_named = put(tree, f"crucible/{canary}.txt", "clean\n")
            exchange_link = os.path.join(tree, "exchange", "public_link")
            os.symlink(canary, exchange_link)
            for label, pub_rel, expected_msg in (
                ("crucible_bytes", "crucible/public_note.txt", "configured canary found in a changed file"),
                ("exchange_bytes", "exchange/public_note.txt", "configured canary found in a changed file"),
                ("crucible_name", f"crucible/{canary}.txt", "configured canary found in a changed file name"),
                ("exchange_symlink", "exchange/public_link", "configured canary found in a changed file"),
            ):
                with self.subTest(public_nested=label):
                    self.assertEqual(
                        fast.check_twin_canary(tree, ("base", [("A", pub_rel)], [])),
                        ("FAIL", expected_msg),
                    )
            # End-to-end fast.main() fails without echoing the canary or public filename under crucible/.
            os.remove(exchange_pub)
            os.remove(crucible_named)
            os.remove(exchange_link)
            os.remove(alias_dir)
            os.remove(secret_path)
            os.remove(os.path.join(tree, "crucible", "ANSWERS.md"))
            os.remove(os.path.join(tree, "exchange", "founder-lane", "fictional_secret.txt"))
            os.remove(os.path.join(tree, "exchange", "sealed-lane", "fictional_secret.txt"))
            with contextlib.redirect_stdout(io.StringIO()) as crucible_out:
                self.assertEqual(fast.main(["--tree", tree]), 1)
            out_text = crucible_out.getvalue()
            self.assertIn("twin canary: configured canary found in a changed file", out_text)
            for hidden in (canary, fingerprint, "public_note.txt"):
                self.assertNotIn(hidden, out_text)
            os.remove(crucible_pub)
            put(tree, "sheets/fictional_secret.txt", canary + "\n")
            os.symlink(os.path.join(tree, "sheets"), alias_dir)
            # Symlinked parent directory -> sheets/ MUST fail closed without ever opening the founder file.
            for label, hostile in (
                ("symlink_parent", "public_alias/fictional_secret.txt"),
                ("abs_path_inside_tree", secret_path),
                ("embedded_nul", "bad\x00name.txt"),
                ("dotdot_traversal", "../sheets/fictional_secret.txt"),
            ):
                with self.subTest(case=label):
                    verdict, words = fast.check_twin_canary(tree, ("base", [("A", hostile)], []))
                    self.assertEqual((verdict, words), ("FAIL", "changed file evidence unavailable"))
                    for hidden in (canary, fingerprint, "sheets", "null", "fictional_secret"):
                        self.assertNotIn(hidden, words)

    def test_the_fast_canary_watch_preserves_metadata_first_and_non_portable_refusal(self):
        tree = self.made_tree()
        canary = "01234567-4567-4000-8abc-0123456789ab"
        fingerprint = hashlib.sha256(canary.encode()).hexdigest()
        bad_name = f"bad\u0378/{canary}.txt"
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": fingerprint}):
            verdict, words = fast.check_twin_canary(tree, ("base", [("A", bad_name)], []))
            self.assertEqual((verdict, words), ("FAIL", "changed file evidence unavailable"))
            self.assertNotIn(canary, words)
            self.assertNotIn(bad_name, words)
        # Metadata collision stops at inspect_names (positions only, zero candidate reads) before twin canary.
        put(tree, canary.upper() + ".txt", "ok\n")
        git(tree, "add", canary.upper() + ".txt")
        git(tree, "commit", "-qm", "baseline upper")
        git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": fingerprint}):
            fake_found = ("HEAD", [("A", canary + ".txt")], [])
            forbidden = AssertionError("candidate read after metadata refusal")
            with patch.object(fast, "change", return_value=fake_found), \
                    patch.object(fast.tier, "load_map", side_effect=forbidden) as load_map, \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                code = fast.main(["--tree", tree])
            output = out.getvalue()
            self.assertEqual(code, 1)
            load_map.assert_not_called()
            self.assertIn("two names in the tree that are one", output)
            self.assertIn("changed path 1 of 1", output)
            self.assertNotIn("twin canary:", output)
            for hidden in (canary, canary.upper(), fingerprint):
                self.assertNotIn(hidden, output)

    def test_the_fast_canary_watch_purges_kernel_env_via_execve_and_strips_direct_tests_helper(self):
        tree = self.made_tree()
        canary = "01234567-4567-4000-8abc-0123456789ab"
        fingerprint = hashlib.sha256(canary.encode()).hexdigest()
        # 1. Unit check: _allow_execve=True re-execs with --canary-done and stripped env after twin canary passes.
        class _ReexecCalled(BaseException):
            pass
        seen_exec = []
        def fake_execve(exe, argv, env):
            seen_exec.append((exe, list(argv), dict(env)))
            raise _ReexecCalled()
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": fingerprint}), \
                patch.object(fast.os, "execve", side_effect=fake_execve), \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(_ReexecCalled):
                fast.main(["--tree", tree], _allow_execve=True)
        self.assertEqual(len(seen_exec), 1)
        _exe, exec_argv, exec_env = seen_exec[0]
        self.assertIn("--canary-done", exec_argv)
        self.assertIn(f"--tree={os.path.abspath(tree)}", exec_argv)
        self.assertNotIn("TWIN_CANARY_SHA256", exec_env)
        self.assertNotIn(fingerprint, " ".join(exec_argv))
        # _git_env() strips TWIN_CANARY_SHA256 alongside GIT_*.
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": fingerprint, "GIT_DIR": "/tmp/fake"}):
            git_env = fast.agent_objects._git_env()
            self.assertNotIn("TWIN_CANARY_SHA256", git_env)
            self.assertNotIn("GIT_DIR", git_env)
        seen_exec.clear()
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": fingerprint}), \
                patch.object(fast.os, "execve", side_effect=fake_execve), \
                contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(_ReexecCalled):
                fast.main(["--tree", tree, "--live-advisories"], _allow_execve=True)
        self.assertIn("--live-advisories", seen_exec[0][1])
        # Passing --canary-done without TWIN_CANARY_SHA256 must never skip check_objects fail-closed.
        with patch.dict(os.environ, {"GIT_OBJECT_DIRECTORY": "/tmp/fake"}), \
                contextlib.redirect_stdout(io.StringIO()) as obj_bypass_out:
            os.environ.pop("TWIN_CANARY_SHA256", None)
            self.assertEqual(fast.main(["--tree", tree, "--canary-done"]), 1)
        self.assertIn("object inventory:", obj_bypass_out.getvalue())
        self.assertIn("FAIL", obj_bypass_out.getvalue())
        # Passing --canary-done while TWIN_CANARY_SHA256 IS set must never skip the canary watch.
        leaked = put(tree, "leaked_bypass.txt", canary + "\n")
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": fingerprint}), \
                contextlib.redirect_stdout(io.StringIO()) as bypass_out:
            self.assertEqual(fast.main(["--tree", tree, "--canary-done"]), 1)
        self.assertIn("twin canary: configured canary found in a changed file", bypass_out.getvalue())
        os.remove(leaked)
        # 2. Direct fast.tests() helper strips TWIN_CANARY_SHA256 from child env and restores caller env.
        put(tree, f"{suite.TESTS}/test_env_guard.py", textwrap.dedent(f"""\
            import ctypes, os, sys, unittest
            class EnvGuard(unittest.TestCase):
                def test_no_canary_in_self_or_parent_kernel_env(self):
                    self.assertNotIn("TWIN_CANARY_SHA256", os.environ)
                    if os.environ.get("CHECK_PARENT_KERNEL_ENV") != "1":
                        return
                    ppid = os.getppid()
                    checked_parent = False
                    proc_env = f"/proc/{{ppid}}/environ"
                    if os.path.exists(proc_env):
                        with open(proc_env, "rb") as fh:
                            raw = fh.read()
                        self.assertFalse(any(entry.startswith(b"TWIN_CANARY_SHA256=") for entry in raw.split(b"\\x00")))
                        self.assertNotIn({fingerprint.encode()!r}, raw)
                        checked_parent = True
                    elif sys.platform == "darwin":
                        libc = ctypes.CDLL(None)
                        libc.sysctl.argtypes = [
                            ctypes.POINTER(ctypes.c_int),
                            ctypes.c_uint,
                            ctypes.c_void_p,
                            ctypes.POINTER(ctypes.c_size_t),
                            ctypes.c_void_p,
                            ctypes.c_size_t,
                        ]
                        libc.sysctl.restype = ctypes.c_int
                        mib = (ctypes.c_int * 3)(1, 49, ppid)
                        size = ctypes.c_size_t(0)
                        self.assertEqual(libc.sysctl(mib, 3, None, ctypes.byref(size), None, 0), 0)
                        self.assertGreater(size.value, 0)
                        buf = ctypes.create_string_buffer(size.value)
                        self.assertEqual(libc.sysctl(mib, 3, buf, ctypes.byref(size), None, 0), 0)
                        raw = buf.raw[:size.value]
                        self.assertFalse(any(entry.startswith(b"TWIN_CANARY_SHA256=") for entry in raw.split(b"\\x00")))
                        self.assertNotIn({fingerprint.encode()!r}, raw)
                        checked_parent = True
                    if sys.platform.startswith("linux") or sys.platform == "darwin":
                        self.assertTrue(checked_parent)
            """))
        git(tree, "add", f"{suite.TESTS}/test_env_guard.py")
        git(tree, "commit", "-qm", "add env guard test")
        git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": fingerprint}):
            verdict, words = fast.tests(tree, ["test_env_guard"], 1)
            self.assertEqual(verdict, "ok", words)
            self.assertEqual(os.environ.get("TWIN_CANARY_SHA256"), fingerprint)
        # 3. Live CLI subprocess: os.execve purges TWIN_CANARY_SHA256 from parent kernel env before test runs.
        check_fast_script = os.path.join(HERE, "check-fast")
        cli_env = dict(os.environ, TWIN_CANARY_SHA256=fingerprint, CHECK_PARENT_KERNEL_ENV="1")
        done = subprocess.run(
            [sys.executable, check_fast_script, "--tree", tree],
            capture_output=True, text=True, env=cli_env,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("twin canary: no match in inspected changed names, bytes, and commit messages", done.stdout)
        self.assertNotIn(fingerprint, done.stdout + done.stderr)

    def test_fast_defaults_to_strictly_offline_dependency_watch(self):
        tree = self.made_tree()
        forbidden = AssertionError("live advisory network query must not run by default")
        with (patch.object(fast.advisories, "watch", side_effect=forbidden),
              patch.object(fast.advisories, "read_public", side_effect=forbidden),
              patch.object(fast.advisories.debian_images, "read", side_effect=forbidden),
              patch.object(fast.advisories, "npm_audit", side_effect=forbidden),
              contextlib.redirect_stdout(io.StringIO()) as output):
            code = fast.main(["--tree", tree])
        text = output.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("dependency watch: offline mode", text)
        self.assertIn("check-fast: PASS", text)

    def test_fast_reports_qualified_advisory_and_unavailable_coverage_as_notes(self):
        tree = self.made_tree()
        def release(url, *unused):
            self.assertIn("pypi.org/pypi/example/1.0/json", url)
            return {"info": {"name": "example", "version": "1.0"},
                    "vulnerabilities": [{"id": "PYSEC-2026-123"}]}
        for mode, argv, env in (
            ("flag", ["--tree", tree, "--live-advisories"], {}),
            ("env", ["--tree", tree], {"ROAD_LIVE_ADVISORIES": "1"}),
        ):
            with (self.subTest(mode=mode),
                  patch.dict(os.environ, env, clear=False),
                  patch.object(fast.advisories, "public_pairs", return_value={("example", "1.0")}),
                  patch.object(fast.advisories, "public_json", side_effect=release),
                  patch.object(fast.advisories.debian_images, "read", side_effect=OSError("offline")),
                  contextlib.redirect_stdout(io.StringIO()) as output):
                code = fast.main(argv)
            text = output.getvalue()
            self.assertEqual(code, 0)
            self.assertIn("WARN PyPI example==1.0", text)
            self.assertIn("PYSEC-2026-123", text)
            self.assertIn("UNKNOWN npm", text)
            self.assertIn("UNKNOWN OCI", text)
            self.assertIn("check-fast: PASS", text)

    def test_check_fast_itself_exits_1_when_a_line_fails_or_a_check_cannot_run(self):
        self.enterContext(patch.dict(os.environ, {"GITHUB_EVENT_NAME": "push"}))  # an event that leaves no line to another job
        tree = self.made_tree()
        every = ["object inventory", "twin canary", "splits", "tier", "scan", "expected failures", "road/test_checks.py", "road/test_road.py", "card", "pins", "pii-lint", "entry files",
                 "size caps", "code owners", "dependency locks", "dependency watch", "tests"]
        code, checks, last = self.run_fast(tree)
        self.assertEqual((code, list(checks)), (0, every))        # every line is run, the scan among them
        self.assertEqual(sorted(set(checks.values())), ["note", "ok"]); self.assertIn("check-fast: PASS", last)
        put(tree, "notes.txt", f"token = {KEY}\n")                # one line fails: the scan finds a key shape
        code, checks, last = self.run_fast(tree)
        self.assertEqual((code, [c for c, v in checks.items() if v == "FAIL"]), (1, ["scan"]))
        self.assertIn("check-fast: FAIL", last); self.assertIn("(1 failed)", last)
        os.remove(os.path.join(tree, "notes.txt"))
        put(tree, "road/test_road.py", 'print("::error::x\\n  ::notice::y\\tz"); raise SystemExit(1)\n')
        code, checks, last = self.run_fast(tree)                   # a failing command's own words are printed, and
        self.assertEqual((code, [c for c, v in checks.items() if v == "FAIL"]), (1, ["road/test_road.py"]))  # none of
        git(tree, "checkout", "-q", "--", "road/test_road.py")     # them as a line that begins with `::` (run_fast)
        put(tree, "road/path_map.toml", "not a map =\n")          # a check cannot run: it raises, and has not passed
        code, checks, last = self.run_fast(tree)
        self.assertEqual((code, [c for c, v in checks.items() if v == "FAIL"]), (1, ["code owners"]))
        git(tree, "checkout", "-q", "--", "road/path_map.toml")
        put(tree, f"{suite.TESTS}/test_plain.py", "import unittest\nclass T(unittest.TestCase):\n    def test_no(self): self.fail('x')\n")
        code, checks, last = self.run_fast(tree)                   # a red test module fails the `tests` line
        self.assertEqual((code, [c for c, v in checks.items() if v == "FAIL"]), (1, ["tests"]))
        git(tree, "checkout", "-q", "--", f"{suite.TESTS}/test_plain.py")
        self.assertEqual(self.run_fast(tree)[0], 0)                # and the tree as it was passes again

    def test_on_main_refuses_corrupt_include_even_when_path_echoes_missing_message(self):
        tree = self.made_tree()
        start = git(tree, "rev-parse", "HEAD")
        cfg_path = os.path.join(tree, ".git", "config")
        with open(cfg_path, "r", encoding="utf-8") as fh:
            orig_cfg = fh.read()
        for phrase in ("does not exist in", "exists on disk, but not in"):
            with self.subTest(phrase=phrase):
                bad_dir = os.path.join(self.dir, phrase)
                os.makedirs(bad_dir, exist_ok=True)
                bad_cfg = os.path.join(bad_dir, "bad.cfg")
                with open(bad_cfg, "w", encoding="utf-8") as fh:
                    fh.write("not a valid config line\n")
                try:
                    with open(cfg_path, "w", encoding="utf-8") as fh:
                        fh.write(orig_cfg + f'\n[include]\n\tpath = {bad_cfg}\n')
                    with self.assertRaisesRegex(RuntimeError, "Git could not read the file at the base commit"):
                        fast.on_main(tree, start, "kept.md")
                finally:
                    with open(cfg_path, "w", encoding="utf-8") as fh:
                        fh.write(orig_cfg)

    def test_check_fast_names_only_affected_marks_including_one_removed_with_its_path(self):
        tree = self.made_tree()
        changed = f"{suite.TESTS}/test_marks.py"
        removed = f"{suite.TESTS}/test_removed.py"
        marked_test = '''\
import unittest

class Sample(unittest.TestCase):
    @unittest.expectedFailure
    def test_changed(self):
        """EXPECTED_FAILURE: The sample writer produces a receipt.
        EXPECTED_FAILURE_PATH: packages/spine/writer.py
        """
        self.fail('fictional receipt pending')

    @unittest.expectedFailure
    def test_unrelated(self):
        """EXPECTED_FAILURE: The sample reader produces a receipt.
        EXPECTED_FAILURE_PATH: packages/spine/reader.py
        """
        self.fail('fictional receipt pending')
'''
        commit(tree, "marks", **{
            changed: marked_test,
            removed: marked_test.split("\n    @unittest.expectedFailure\n    def test_unrelated", 1)[0]
            .replace("test_changed", "test_removed").replace("writer.py", "old_writer.py"),
            "packages/spine/old_writer.py": "pass\n",
        })
        git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        put(tree, "packages/spine/writer.py", "pass\n")
        put(tree, "packages/spine/writer.py.bak", "pass\n")
        os.remove(os.path.join(tree, removed))
        os.remove(os.path.join(tree, "packages/spine/old_writer.py"))

        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fast.main(["--tree", tree]), 0)
        output = out.getvalue()
        self.assertIn("expected failures:", output)
        self.assertIn("test_marks.Sample.test_changed", output)
        self.assertIn("test_removed.Sample.test_removed", output)
        self.assertIn("The sample writer produces a receipt.", output)
        self.assertNotIn("test_unrelated", output)

    def test_check_fast_reports_current_trigger_matches_when_history_omits_test_blobs(self):
        tree = self.made_tree()
        path = f"{suite.TESTS}/test_plain.py"
        removed = f"{suite.TESTS}/test_old.py"
        base = commit(tree, "base", **{removed: textwrap.dedent('''
            import unittest
            class Previous(unittest.TestCase):
                @unittest.expectedFailure
                def test_receipt(self):
                    """EXPECTED_FAILURE: The original fictional writer produces a receipt.
                    EXPECTED_FAILURE_PATH: packages/spine/writer.py
                    """
                    self.fail("fictional receipt missing")
        ''')})
        candidate = commit(tree, "candidate", **{
            "packages/spine/writer.py": "pass\n",
            removed: "import unittest\nclass Corrected(unittest.TestCase):\n    def test_receipt(self): pass\n",
            path: textwrap.dedent('''
                import unittest
                class Sample(unittest.TestCase):
                    @unittest.expectedFailure
                    def testCurrent(self):
                        """EXPECTED_FAILURE: The fictional writer produces a receipt.
                        EXPECTED_FAILURE_PATH: packages/spine/writer.py
                        """
                        self.fail("fictional receipt missing")
            '''),
        })
        git(tree, "config", "uploadpack.allowFilter", "true")
        history = os.path.join(self.dir, "history")
        git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree, history)
        git(history, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))
        self.assertEqual(git(history, "rev-parse", "HEAD"), candidate)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fast.main(["--tree", tree, "--history", history, "--base", base]), 0)
        output = out.getvalue()
        self.assertIn("test_plain.Sample.testCurrent: The fictional writer produces a receipt.", output)
        self.assertIn(f"base test source unavailable: {path}", output)
        self.assertIn(f"base test source unavailable: {removed}", output)
        self.assertNotIn("test_old.Previous.test_receipt", output)

        base_tests = os.path.join(self.dir, "base-tests")
        git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + tree, base_tests)
        git(base_tests, "sparse-checkout", "set", "--no-cone", f"/{suite.TESTS}/test*.py")
        git(base_tests, "checkout", "-q", base)
        git(base_tests, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "absent"))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(fast.main([
                "--tree", tree, "--history", history, "--base", base, "--base-tests", base_tests,
            ]), 0)
        output = out.getvalue()
        self.assertIn("test_old.Previous.test_receipt: The original fictional writer produces a receipt.", output)
        self.assertNotIn("base test source unavailable:", output)

    def test_the_tests_line_fails_on_a_red_module_and_on_a_module_that_runs_no_test(self):
        tree = os.path.join(self.dir, "tree")
        put(tree, f"{suite.TESTS}/test_green.py", "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n")
        put(tree, f"{suite.TESTS}/test_red.py", "import unittest\nclass T(unittest.TestCase):\n    def test_no(self): self.fail('x')\n")
        put(tree, f"{suite.TESTS}/test_none.py", "import unittest\n")
        self.assertEqual(fast.tests(tree, ["test_green"], 2)[0], "ok")
        verdict, words = fast.tests(tree, ["test_green", "test_red"], 2)
        self.assertEqual(verdict, "FAIL"); self.assertIn("FAIL: test_no", words)
        self.assertEqual(fast.tests(tree, ["test_green", "test_red"], 1)[0], "FAIL")   # in one process with a green one
        self.assertEqual(fast.tests(tree, ["test_none"], 2)[0], "FAIL")               # ran nothing: has not passed
        self.assertEqual(fast.tests(tree, ["test_green", "test_none"], 2)[0], "FAIL")  # beside a green process
        self.assertEqual(fast.tests(tree, [], 2)[0], "FAIL")                          # no module at all

    def test_the_entry_files_and_the_caps_bind_once_main_meets_them(self):
        base = self.repo()
        self.assertEqual(fast.check_entry(self.dir, base)[0], "ok")
        put(self.dir, "CLAUDE.md", "y\n")
        self.assertEqual(fast.check_entry(self.dir, base)[0], "FAIL")       # main's two are equal: the rule binds
        self.assertEqual(fast.check_caps(self.dir, base)[0], "ok")
        put(self.dir, "AGENTS.md", "x\n" * 81); put(self.dir, "REVIEW.md", "x\n" * 121)
        verdict, words = fast.check_caps(self.dir, base)
        self.assertEqual(verdict, "FAIL")                                   # main's AGENTS.md is within its cap
        self.assertIn("AGENTS.md 81/80 OVER", words); self.assertIn("REVIEW.md 121/120 OVER", words)  # new on main: binds
        put(self.dir, "AGENTS.md", "x\n" * 80); put(self.dir, "REVIEW.md", "x\n" * 120)
        self.assertEqual(fast.check_caps(self.dir, base)[0], "ok")
        git(self.dir, "add", "."); put(self.dir, "3_Engineering.md", "x\n" * 400); git(self.dir, "add", ".")
        git(self.dir, "commit", "-qm", "old files: unequal entry files, a long law"); old = git(self.dir, "rev-parse", "HEAD")
        put(self.dir, "3_Engineering.md", "x\n" * 500)
        self.assertEqual(fast.check_caps(self.dir, old)[0], "note")         # main's own is over: report only
        self.assertIn("report only (main: 400)", fast.check_caps(self.dir, old)[1])
        self.assertEqual(fast.check_entry(self.dir, old)[0], "note")        # main's own two differ: report only
        self.assertEqual(fast.check_caps(self.dir, None)[0], "FAIL")        # main cannot be read: the caps bind
        self.assertEqual(fast.check_caps(self.dir, "0" * 40)[0], "FAIL")
        self.assertEqual(fast.check_entry(self.dir, None)[0], "FAIL")
        self.assertIsNone(fast.on_main(self.dir, old, "no-such-file.md"))

    def test_check_fast_runs_every_road_test_module_of_the_tree_the_attacks_included(self):
        """The road's own test run is every `road/test_*.py` of the tree under check, not a list that a new module
        (a reviewer's attack, as written) could miss."""
        got = fast.road_tests(ROOT)
        self.assertEqual(got, sorted("road/" + n for n in os.listdir(HERE) if re.fullmatch(r"test_[\w]*\.py", n)))
        self.assertTrue({"road/test_road.py", "road/test_checks.py", "road/test_approve_attack_a.py",
                         "road/test_approve_attack_c.py"} <= set(got))
        tree = os.path.join(self.dir, "t")
        for name in ("test_road.py", "test_x.py", "x_test.py", "test_y.txt", "helper.py"):
            put(tree, "road/" + name)
        self.assertEqual(fast.road_tests(tree), ["road/test_road.py", "road/test_x.py"])
        ran = fast.run_road_tests(tree, workers=2)
        self.assertEqual([(name, verdict) for name, verdict, _words, _elapsed in ran],
                         [("road/test_road.py", "ok"), ("road/test_x.py", "ok")])
        with open(os.path.join(HERE, "check-fast"), encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("modules = road_tests(tree)", src)
        self.assertIn("run_road_tests(tree", src)

    def test_road_tests_run_for_any_road_workflow_evals_or_law_path(self):
        for path in ("road", "road/check-fast", "Road/Tier.py", ".github/workflows/checks.yml",
                     ".GitHub/CODEOWNERS", "evals/run_evals.py", "EVALS/check_pins.py",
                     "AGENTS.md", "agents.md", "CLAUDE.md", "3_Engineering.md", "3_engineering.md",
                     "REVIEW.md", "OPERATIONS.md", "APPROVAL.md", "GOAL.md", "1_Vision.md", "1_vision.md",
                     # Extra files read or pinned by road/test_*.py
                     "packages/spine/pyproject.toml", "Packages/Spine/PyProject.toml",
                     "tools/runner_shadow_test.py", "tools/runner_observation_test.py",
                     "tools/runner_observation.py", "tools/runner_shadow.py",
                     "tools/suite_weights.tsv",
                     "db/apply_harness.py", "packages/spine/tests/db_util.py",
                     "packages/spine/tests/test_pii.py", "packages/spine/tests/test_fictional_register.py",
                     # Wall-9 (WALL-RULE / WALL-CHECKS / WALL-LAW) + all WALL-* & UNKNOWN from road/path_map.toml
                     ".claude/settings.json", "CODEOWNERS", "docs/CODEOWNERS", "web/vitest.config.ts",
                     "AGENTS.override.md", "CLAUDE.local.md", "AGENTS.md/x", "packages/CLAUDE.md",
                     ".gitattributes", ".gitignore", ".mcp.json", ".codex/config.toml", ".lfsconfig",
                     "session/harness/cfg.toml",
                     "sheets/x.md", "exchange/founder-lane/x.md",
                     "Makefile"):
            with self.subTest(needs=path):
                self.assertTrue(fast.needs_road_tests([("M", path)], event_name="pull_request"), path)
        self.assertTrue(fast.needs_road_tests([("A", "Makefile")], event_name="pull_request"))
        with patch.object(fast.tier, "measure", return_value=("WALL-FUTURE", None, set())):
            self.assertTrue(fast.needs_road_tests([("M", "docs/note.md")], event_name="pull_request"))
        # Deleted or renamed files under packages/spine/tests/ trigger road tests; A/M of ordinary tests do not
        self.assertTrue(fast.needs_road_tests([("D", "packages/spine/tests/test_governed_handoff.py")], event_name="pull_request"))
        self.assertTrue(fast.needs_road_tests([("R100", "packages/spine/tests/test_governed_handoff.py")], event_name="pull_request"))
        self.assertFalse(fast.needs_road_tests([("M", "packages/spine/tests/test_governed_handoff.py")], event_name="pull_request"))
        self.assertFalse(fast.needs_road_tests([("A", "packages/spine/tests/test_new_witness.py")], event_name="pull_request"))
        for fail_closed in (
            None, [], RuntimeError("boom"), "ab",
            [("M", "../escape")], ["bad-entry"],
            [("M", "")], [("M", ".")], [("M", "/")], [("M", "./")], [("M", "road/..")],
            [("M", "   ")], ["ab"], ("ab",), [("", "")], [("   ", "packages/spine/walk.py")],
        ):
            with self.subTest(fail_closed=repr(fail_closed)):
                self.assertTrue(fast.needs_road_tests(fail_closed, event_name="pull_request"))
        # Missing or invalid road/path_map.toml fails closed
        broken_tree = os.path.join(self.dir, "broken-map")
        put(broken_tree, "road/path_map.toml", "not valid toml =\n")
        self.assertTrue(fast.needs_road_tests([("M", "docs/note.md")], event_name="pull_request", tree=broken_tree))
        self.assertTrue(fast.needs_road_tests([("M", "docs/note.md")], event_name="pull_request",
                                              tree=os.path.join(self.dir, "missing-map")))
        for skipped in ("packages/spine/walk.py", "packages/spine/tests/test_plain.py",
                        "docs/roadmap.md", "roadmap.md", "web/src/App.tsx",
                        "PRODUCT_RULINGS.md", "packages/spine/tests/test_prompts.py"):
            with self.subTest(skipped=skipped):
                self.assertFalse(fast.needs_road_tests([("M", skipped)], event_name="pull_request"), skipped)
        for wall_words in ("PRODUCT_RULINGS.md", "packages/spine/tests/test_prompts.py"):
            for event in ("merge_group", "push"):
                with self.subTest(wall_words=wall_words, event=event):
                    self.assertTrue(fast.needs_road_tests([("M", wall_words)], event_name=event))
            self.assertTrue(fast.needs_road_tests([("M", wall_words)], event_name="pull_request", force=True))
        for compound in (
            "PRODUCT_RULINGS.md/road/tier.py",
            "PRODUCT_RULINGS.md/PLATFORM_UPDATE_FORMAT.md",
            "packages/spine/tests/test_prompts.py/road/tier.py",
            "design/console/DESIGN.md/road/tier.py",
        ):
            with self.subTest(compound=compound):
                self.assertTrue(fast.needs_road_tests([("A", compound)], event_name="pull_request"), compound)
        self.assertTrue(fast.needs_road_tests(
            [("D", "PRODUCT_RULINGS.md"), ("A", "PRODUCT_RULINGS.md/road/tier.py")],
            event_name="pull_request",
        ))

        passing_test = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n"
        for label, edits in (
            ("road", {"road/note.txt": "fictional road note\n"}),
            ("github", {".github/note.txt": "fictional github note\n"}),
            ("evals", {"evals/note.txt": "fictional evals note\n"}),
            ("entry", {"AGENTS.md": "updated\n", "CLAUDE.md": "updated\n"}),
            ("law", {"3_Engineering.md": "fictional law\n"}),
            ("review", {"REVIEW.md": "fictional review\n"}),
            ("operations", {"OPERATIONS.md": "fictional ops\n"}),
            ("approval", {"APPROVAL.md": "fictional approval\n"}),
            ("goal", {"GOAL.md": "fictional goal\n"}),
            ("pyproject", {"packages/spine/pyproject.toml": "[project]\nname = 'fictional'\n"}),
            ("runner_shadow_test", {"tools/runner_shadow_test.py": "pass\n"}),
            ("runner_observation_test", {"tools/runner_observation_test.py": "pass\n"}),
            ("apply_harness", {"db/apply_harness.py": "IMAGE = 'fictional'\n"}),
            ("db_util", {f"{suite.TESTS}/db_util.py": DependencyLocks.service + "# fictional comment\n"}),
            ("test_pii", {f"{suite.TESTS}/test_pii.py": passing_test}),
            ("test_fictional_register", {f"{suite.TESTS}/test_fictional_register.py": passing_test}),
            ("wall_claude", {".claude/settings.json": "{}\n"}),
            ("wall_codeowners", {"CODEOWNERS": "* @fictional\n"}),
            ("wall_vitest", {"web/vitest.config.ts": "export default {};\n"}),
            ("wall_agents_override", {"AGENTS.override.md": "fictional override\n"}),
            ("wall_nested_claude", {"packages/CLAUDE.md": "fictional nested\n"}),
            ("wall_gitattributes", {".gitattributes": "*.txt text\n"}),
            ("wall_session_harness", {"session/harness/cfg.toml": "ok = true\n"}),
        ):
            with self.subTest(e2e=label), patch.dict(os.environ, {"GITHUB_EVENT_NAME": "pull_request"}):
                tree = self.made_tree()
                for rel, text in edits.items():
                    put(tree, rel, text)
                code, checks, _ = self.run_fast(tree)
                self.assertEqual(code, 0, checks)
                self.assertEqual(checks.get("road/test_checks.py"), "ok")
                self.assertEqual(checks.get("road/test_road.py"), "ok")
                self.assertNotIn("road tests", checks)
                shutil.rmtree(tree)

        # Live E2E: deleting a module under packages/spine/tests/ runs road tests; adding a new test skips them
        with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "pull_request"}):
            tree = self.made_tree()
            put(tree, ".gitignore", "__pycache__/\n*.pyc\n")
            put(tree, f"{suite.TESTS}/test_governed_handoff.py", passing_test)
            git(tree, "add", ".gitignore", f"{suite.TESTS}/test_governed_handoff.py")
            git(tree, "commit", "-qm", "add weighted test module")
            git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
            put(tree, f"{suite.TESTS}/test_new_witness.py", passing_test)
            code, checks, _ = self.run_fast(tree)
            self.assertEqual(code, 0, checks)
            self.assertEqual(checks.get("road tests"), "note")
            self.assertNotIn("road/test_checks.py", checks)
            os.remove(os.path.join(tree, f"{suite.TESTS}/test_new_witness.py"))
            os.remove(os.path.join(tree, f"{suite.TESTS}/test_governed_handoff.py"))
            code, checks, _ = self.run_fast(tree)
            self.assertEqual(code, 0, checks)
            self.assertEqual(checks.get("road/test_checks.py"), "ok")
            self.assertEqual(checks.get("road/test_road.py"), "ok")
            self.assertNotIn("road tests", checks)
            shutil.rmtree(tree)

    def test_road_tests_run_on_push_event_and_when_forced(self):
        for event in (" PUSH ", "push ", "merge_group", "schedule", "workflow_dispatch", "", "   "):
            with self.subTest(event=event):
                self.assertTrue(fast.needs_road_tests([("M", "docs/note.md")], event_name=event), repr(event))
        self.assertFalse(fast.needs_road_tests([("M", "docs/note.md")], event_name="pull_request"))
        self.assertFalse(fast.needs_road_tests([("M", "docs/note.md")], event_name=" PULL_REQUEST "))
        self.assertTrue(fast.needs_road_tests([("M", "docs/note.md")], event_name="pull_request", force=True))

        def non_road_tree():
            tree = self.made_tree()
            put(tree, ".gitignore", "__pycache__/\n*.pyc\n")
            git(tree, "add", ".gitignore"); git(tree, "commit", "-qm", "ignore pycache")
            git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
            put(tree, f"{suite.TESTS}/test_plain.py",
                "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): self.assertTrue(True)\n")
            put(tree, "docs/note.md", "fictional prose\n")
            return tree

        # Control + non-pull_request CI events on clean non-road trees
        for event in ("push", "merge_group", "schedule", "workflow_dispatch", "", "   "):
            with self.subTest(e2e_event=event):
                tree = non_road_tree()
                try:
                    with patch.dict(os.environ, {"GITHUB_EVENT_NAME": " PULL_REQUEST "}):
                        code, checks, _ = self.run_fast(tree)
                    self.assertEqual(code, 0, checks)
                    self.assertEqual(checks.get("road tests"), "note")
                    self.assertNotIn("road/test_checks.py", checks)
                    with patch.dict(os.environ, {"GITHUB_EVENT_NAME": event}):
                        code, checks, _ = self.run_fast(tree)
                    self.assertEqual(code, 0, checks)
                    self.assertEqual(checks.get("road/test_checks.py"), "ok")
                    self.assertEqual(checks.get("road/test_road.py"), "ok")
                    self.assertNotIn("road tests", checks)
                finally:
                    shutil.rmtree(tree, ignore_errors=True)

        # Control + --force-road-tests on a fresh non-road tree (proving skip without flag, run with flag)
        tree = non_road_tree()
        with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "pull_request"}):
            code, checks, _ = self.run_fast(tree)
            self.assertEqual(code, 0, checks)
            self.assertEqual(checks.get("road tests"), "note")
            self.assertNotIn("road/test_checks.py", checks)
            code, checks, _ = self.run_fast(tree, extra=("--force-road-tests",))
        self.assertEqual(code, 0, checks)
        self.assertEqual(checks.get("road/test_checks.py"), "ok")
        self.assertEqual(checks.get("road/test_road.py"), "ok")
        self.assertNotIn("road tests", checks)
        shutil.rmtree(tree)

    def test_a_merge_group_leaves_the_tests_line_to_its_suite_jobs_and_nothing_else_does(self):
        """The suite's jobs run every module of the `tests` line. The line may stand aside only when the plan of the same
        run is certain to start them, whose verdict then needs them green; everything else runs the tests here."""
        test, prose = ("M", f"{suite.TESTS}/test_plain.py"), ("M", "docs/note.md")
        for changes in ([test], [prose, test], [("D", "packages/spine/walk.py")], [("A", "no/rule/names/this.bin")]):
            self.assertTrue(fast.suite_runs_these_tests(changes, event_name="merge_group"), changes)
            for named in (None, tier.UNREADABLE):  # whatever else the plan reads, it starts the suite too
                flags = tier.compute(changes, tier.load_map(), None, named)["needs"]
                for mode in decide.MODES:
                    self.assertTrue(decide.plan("merge_group", mode, flags)["suite"], (changes, mode))
            for event in ("pull_request", "push", "schedule", "workflow_dispatch", "", " merge_group", "MERGE_GROUP"):
                self.assertFalse(fast.suite_runs_these_tests(changes, event_name=event), (changes, event))
            with patch.dict(os.environ):
                os.environ.pop("GITHUB_EVENT_NAME", None)
                self.assertFalse(fast.suite_runs_these_tests(changes), changes)
        for unsure in ([prose], [], None, "M", RuntimeError("no base"), [test, None], [("M",)]):
            self.assertFalse(fast.suite_runs_these_tests(unsure, event_name="merge_group"), repr(unsure))
        self.assertFalse(fast.suite_runs_these_tests([test], event_name="merge_group", tree=os.path.join(self.dir, "none")))

        tree = self.made_tree()  # a red module that reaches no database: this job says who runs it, or fails on it
        put(tree, f"{suite.TESTS}/test_plain.py",
            "import unittest\nclass T(unittest.TestCase):\n    def test_no(self): self.fail('x')\n")
        git(tree, "add", "-A"); git(tree, "commit", "-qm", "the merge group's own commit")
        for event, verdict in (("merge_group", "note"), ("push", "FAIL"), ("pull_request", "FAIL")):
            with self.subTest(event=event), patch.dict(os.environ, {"GITHUB_EVENT_NAME": event}):
                code, checks, _ = self.run_fast(tree)
                self.assertEqual((checks["tests"], code), (verdict, int(verdict == "FAIL")), checks)
                self.assertEqual(checks["pii-lint"], "ok")

    def test_a_merge_group_runs_the_tests_here_when_the_plan_does_not_see_what_check_fast_sees(self):
        """A submodule marked `ignore = all`: its new pointer is in check-fast's list and not in the plan's, so the plan
        starts no suite. The tests stood aside all the same, and a red one passed (the attacker's finding A-1)."""
        tree = self.made_tree()
        first = git(tree, "rev-parse", "HEAD")
        git(tree, "update-index", "--add", "--cacheinfo", f"160000,{first},vendor/lib")
        os.makedirs(os.path.join(tree, "vendor", "lib"))
        put(tree, ".gitmodules", '[submodule "vendor/lib"]\n\tpath = vendor/lib\n\turl = https://example.edu/lib.git\n\tignore = all\n')
        put(tree, f"{suite.TESTS}/test_plain.py",
            "import glob, unittest\nclass T(unittest.TestCase):\n    def test_every_brief_is_short(self):\n"
            "        for p in glob.glob('briefs/*.md'):\n            self.assertLess(len(open(p).read()), 4, p)\n")
        put(tree, "briefs/zq.md", "x\n")
        git(tree, "add", ".gitmodules", f"{suite.TESTS}/test_plain.py", "briefs/zq.md"); git(tree, "commit", "-qm", "main")
        base = git(tree, "rev-parse", "HEAD")
        git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(tree, "update-index", "--cacheinfo", f"160000,{base},vendor/lib")
        put(tree, "briefs/zq.md", "x\n" * 9)
        git(tree, "add", "briefs/zq.md"); git(tree, "commit", "-qm", "a new pointer, and a brief that is too long")
        self.assertIn(("M", "vendor/lib"), fast.change(tree, base)[1])
        self.assertEqual(tier.read_changes_git(base, "HEAD", tree), [("M", "briefs/zq.md")])
        with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "merge_group"}):
            code, checks, _ = self.run_fast(tree)
        self.assertEqual((checks["tests"], code), ("FAIL", 1), checks)
        self.assertIsNone(fast.planned_changes("no-such-commit", tree))

    def test_who_renames_or_removes_a_part_of_a_split_module_reads_it_on_the_pull_request_and_is_not_red(self):
        self.enterContext(patch.dict(os.environ, {"GITHUB_EVENT_NAME": "pull_request"}))
        tree, module, rows = self.made_tree(), f"{suite.TESTS}/test_plain.py", "tools/suite_weights.tsv"
        plain = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): pass\n    def test_two(self): pass\n"
        split = "test_plain\t9.0\ntest_plain.T.test_ok\t5.0\ntest_plain:remaining\t4.0\n"
        put(tree, module, plain); put(tree, rows, split)
        put(tree, f"{suite.TESTS}/test_stays.py", plain)
        put(tree, ".gitignore", "__pycache__/\n*.pyc\n")  # as here: the bytecode of one run is no new file to the next
        git(tree, "add", "-A"); git(tree, "commit", "-qm", "a split"); git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
        put(tree, module, plain.replace("test_two", "test_three"))
        code, checks, _ = self.run_fast(tree)
        self.assertEqual((code, checks["splits"], checks["road tests"]), (0, "ok", "note"))
        for label, text, words in (("renamed", plain.replace("test_ok", "test_fine"), "test_plain.T.test_ok does not stand"),
                                   ("its class renamed", plain.replace("class T(", "class U("), "test_plain.T.test_ok does not stand"),
                                   ("removed", plain.replace("    def test_ok(self): pass\n", ""), "test_plain.T.test_ok does not stand"),
                                   ("its module removed", None, "test_plain is split and the tree has no such module")):
            with self.subTest(label):
                put(tree, module, text) if text else os.remove(os.path.join(tree, module))
                code, checks, lines = self.run_fast_lines(tree)
                self.assertEqual((code, [c for c, v in checks.items() if v == "FAIL"], checks["splits"]), (0, [], "note"), lines)
                self.assertEqual(checks.get("road tests"), "note" if text else None)  # a file that goes away asks for them
                self.assertIn(words, fast.check_splits(tree)[1])
                self.assertTrue(any(line.startswith("note") and "splits: nothing to do for this change" in line for line in lines), lines)
        put(tree, module, plain)
        put(tree, rows, split + "test_plain.T\t1.0\n")  # a test in two parts is the file's own fault: nobody renamed it
        self.assertEqual((fast.check_splits(tree)[0], "in two parts" in fast.check_splits(tree)[1]), ("FAIL", True))
        for row in ("test_plain.T.more", "test_plain"):  # no part, and no number: it cannot be read, so it has not passed
            put(tree, rows, f"{split}{row}\n" if row == "test_plain" else f"{split}{row}\t1.0\n")
            self.assertEqual(fast.check_splits(tree)[0] if "." in row else self.run_fast(tree)[1]["splits"], "FAIL")
        os.remove(os.path.join(tree, rows))
        self.assertEqual(fast.check_splits(tree)[0], "note")

    def test_run_road_tests_executes_modules_concurrently_with_multiple_workers(self):
        tree = os.path.join(self.dir, "barrier")
        meeting = os.path.join(self.dir, "meeting")
        os.mkfifo(meeting)
        # Each module holds until the other is in: opening one end of a pipe returns when the other end is opened.
        # However late a runner starts either, they meet; one after the other never do, and the alarm ends that.
        barrier = """\
import signal
signal.alarm(60)
with open({meeting!r}, {mode!r}) as end:
    {act}
"""
        put(tree, "road/test_barrier_a.py", barrier.format(meeting=meeting, mode="r", act="assert end.read() == 'met'"))
        put(tree, "road/test_barrier_b.py", barrier.format(meeting=meeting, mode="w", act="end.write('met')"))
        ran = fast.run_road_tests(tree, workers=2)
        self.assertEqual([(n, v) for n, v, _w, _e in ran],
                         [("road/test_barrier_a.py", "ok"), ("road/test_barrier_b.py", "ok")], ran)

    def test_non_road_product_or_test_change_skips_road_tests_and_runs_all_other_checks(self):
        expected = ["object inventory", "twin canary", "splits", "tier", "scan", "expected failures", "road tests", "card", "pins", "pii-lint",
                    "entry files", "size caps", "code owners", "dependency locks", "dependency watch", "tests"]
        note_line = "note    0.0s  road tests: skipped (no road/workflow/law paths changed; still run on push, merge_group, or --force-road-tests)"
        for label, rel, body in (
            ("TEST", f"{suite.TESTS}/test_plain.py",
             "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): self.assertEqual(1, 1)\n"),
            ("PRODUCT", "packages/spine/walk.py", "VALUE = 1\n"),
        ):
            for event in ("pull_request", None):
                with self.subTest(kind=label, event=event):
                    tree = self.made_tree()
                    marker = os.path.join(tree, "road_test_ran.marker")
                    put(tree, "road/test_road.py", f"open({marker!r}, 'w').write('ran')\n")
                    git(tree, "add", "road/test_road.py"); git(tree, "commit", "-qm", "marker road test")
                    git(tree, "update-ref", "refs/remotes/origin/main", "HEAD")
                    put(tree, rel, body)
                    env = dict(os.environ)
                    if event is None:
                        env.pop("GITHUB_EVENT_NAME", None)
                    else:
                        env["GITHUB_EVENT_NAME"] = event
                    with patch.dict(os.environ, env, clear=True):
                        code, checks, lines = self.run_fast_lines(tree)
                    self.assertEqual((code, list(checks)), (0, expected))
                    self.assertEqual(checks["road tests"], "note")
                    self.assertIn(note_line, lines)
                    self.assertFalse(os.path.exists(marker))
                    shutil.rmtree(tree)

    def test_parallel_road_tests_preserve_sorted_order_budget_cpus_and_propagate_failure(self):
        self.assertEqual(fast.road_workers(1), 1)
        self.assertEqual(fast.road_workers(2), 2)
        self.assertGreater(fast.road_workers(10), 2)
        self.assertEqual([fast.road_workers(n, alone=True) for n in (1, 2, 4, 64)], [1, 2, 4, 6])
        self.assertLess(fast.road_workers(10), 10)

        tree = self.made_tree()
        put(tree, "road/test_alpha.py", "pass\n")
        put(tree, "road/test_beta.py", "print('fictional road failure'); raise SystemExit(1)\n")
        with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "pull_request"}):
            code, checks, lines = self.run_fast_lines(tree)
        self.assertEqual(code, 1)
        road_lines = [k for k in checks if k.startswith("road/test_")]
        self.assertEqual(road_lines, ["road/test_alpha.py", "road/test_beta.py", "road/test_checks.py", "road/test_road.py"])
        self.assertEqual([c for c, v in checks.items() if v == "FAIL"], ["road/test_beta.py"])
        self.assertIn("check-fast: FAIL", lines[-1])
        self.assertIn("(1 failed)", lines[-1])
        self.assertTrue(any("fictional road failure" in l for l in lines))

        put(tree, "road/test_alpha.py", "raise SystemExit(2)\n")
        ran = fast.run_road_tests(tree, workers=2)
        self.assertEqual([(n, v) for n, v, _w, _e in ran], [
            ("road/test_alpha.py", "FAIL"),
            ("road/test_beta.py", "FAIL"),
            ("road/test_checks.py", "ok"),
            ("road/test_road.py", "ok"),
        ])

    def test_the_code_owner_file_must_be_the_generators_output_for_the_trees_own_map(self):
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            put(self.dir, "road/path_map.toml", fh.read())
        self.assertEqual(fast.check_owners(self.dir)[0], "FAIL")            # no file yet
        put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map()))
        self.assertEqual(fast.check_owners(self.dir)[0], "ok")
        put(self.dir, ".github/CODEOWNERS", codeowners.render(tier.load_map()).replace("/road/", "/roads/"))
        self.assertEqual(fast.check_owners(self.dir)[0], "FAIL")

    def test_a_command_that_fails_shows_its_last_lines(self):
        self.assertEqual(fast.command(self.dir, [sys.executable, "-c", "pass"])[0], "ok")
        verdict, words = fast.command(self.dir, [sys.executable, "-c", "import sys; print('why'); sys.exit(3)"])
        self.assertEqual(verdict, "FAIL"); self.assertIn("exit 3", words); self.assertIn("why", words)
        self.assertEqual(fast.command(self.dir, ["no-such-program-on-this-path"])[0], "FAIL")


class FastInParts(Tmp):
    """`road/check-fast --part K/N` (road/fast_parts.py). The ways it can fail, named first: a test no part runs, or two
    parts run; a class of a split file, or what that file does outside its classes, left out; parts that cut different
    deals; a wrong K/N, a missing file of seconds or a file that fails to import that passes; the short checks in no
    part; a part whose silence reads as a pass."""
    made_tree, run_fast_lines, run_fast = Fast.made_tree, Fast.run_fast_lines, Fast.run_fast
    SPLIT_FILE = "road/test_checks.py"

    def setUp(self):
        super().setUp()
        self.enterContext(patch.dict(os.environ))
        for name in ("ROAD_LIVE_ADVISORIES", "GITHUB_EVENT_NAME", "PYTHONHASHSEED"):
            os.environ.pop(name, None)
        self.ran = os.path.join(self.dir, "ran.txt")

    def module(self, *classes, imports="", main="    unittest.main()\n"):
        """A test file whose every test writes its own name to `self.ran`, and whose file writes `import` when it is run."""
        return (f"import unittest\n{imports}\ndef ran(name):\n    with open({self.ran!r}, 'a') as fh: fh.write(name + '\\n')\n"
                + "".join(f"class {c}(unittest.TestCase):\n    def test_one(self): ran(self.id())\n    def test_two(self): ran(self.id())\n"
                          for c in classes) + "if __name__ == '__main__':\n" + main)

    def tree(self):
        tree = self.made_tree()
        for n in range(5):
            put(tree, f"{suite.TESTS}/test_m{n}.py", self.module("A", "B"))
        put(tree, "road/shared.py", self.module("Shared"))
        put(tree, self.SPLIT_FILE, self.module(
            "One", "Two", "AddedTomorrow", main="    from shared import Shared\n    unittest.main()\n"))
        put(tree, "road/test_whole.py", self.module("Whole"))
        return tree

    def run_and_name(self, tree, *extra):
        """-> (exit code, {check: verdict}, output lines, [the tests that ran, sorted])"""
        put(self.dir, "ran.txt")
        code, checks, lines = self.run_fast_lines(tree, ("--force-road-tests", *extra))
        with open(self.ran, encoding="utf-8") as fh:
            return code, checks, lines, sorted(fh.read().split())

    def test_the_parts_run_every_test_of_an_undivided_run_once_and_the_short_checks_once(self):
        tree = self.tree()
        code, whole, lines, every = self.run_and_name(tree)
        self.assertEqual((code, len(every), len(set(every))), (0, 5 * 4 + 3 * 2 + 2 + 2, len(every)), lines)
        self.assertNotIn("part", whole)
        self.assertIn("ok", whole[self.SPLIT_FILE])                       # undivided: the file, not its classes
        in_all = {"object inventory", "twin canary", "part", "tests"}
        for n in (1, 3, 15):  # 13 units
            with self.subTest(parts=n):
                got, short, idle = [], collections.Counter(), 0
                for k in range(1, n + 1):
                    code, checks, lines, ran = self.run_and_name(tree, f"--part={k}/{n}")
                    self.assertEqual(code, 0, lines)
                    got += ran
                    short.update(c for c in checks if c not in in_all and not c.startswith("road/test_"))
                    self.assertEqual(checks["part"], "note" if any("nothing was dealt to this part" in line for line in lines) else "ok")
                    idle += checks["part"] == "note"
                self.assertEqual(sorted(got), every)
                self.assertEqual(short, {c: 1 for c in whole if c not in in_all and not c.startswith("road/test_")})
                self.assertEqual(idle, 2 if n == 15 else 0)

    def test_the_real_trees_parts_are_its_whole_for_any_n(self):
        modules, road = suite.no_database(ROOT), fast.road_tests(ROOT)
        units = fast_parts.units(ROOT, modules, road)
        self.assertEqual([u for u in units if u in modules], modules)     # each module is one unit
        self.assertEqual({u.split(" ")[0] for u in units} - set(modules) - {fast_parts.SHORT.split(" ")[0]}, set(road))
        for name in set(fast_parts.SPLIT) & set(road):                   # and each long file is cut
            self.assertGreater(len([u for u in units if u.startswith(name + " ")]), 1, name)
        for name in ("SharedDiscovery", "SuiteAnnotations", "FastInParts"):  # what the file's last block adds, too
            self.assertIn(f"{self.SPLIT_FILE} {name}", units)
        for n in (1, 2, 3, 4, 5, 6, 7, 16, len(units), len(units) + 3):
            held = [fast_parts.cut(units, k, n) for k in range(1, n + 1)]
            self.assertEqual(sorted(u for mine, _deal in held for u in mine), sorted(units), n)
            self.assertEqual(len({deal for _mine, deal in held}), 1, n)
        self.assertNotEqual(fast_parts.cut(units, 1, 4)[1], fast_parts.cut(units[1:], 1, 4)[1])

    def test_a_deal_that_loses_or_repeats_a_unit_is_refused(self):
        units = ["a", "b", "c"]
        with self.assertRaisesRegex(RuntimeError, "not the whole"):
            fast_parts.cut(units + ["a"], 1, 2)
        for wrong in ([["a"], ["b"]], [["a", "b"], ["b", "c"]], [["a", "b", "c"]], [["a", "b", "c", "d"], []]):
            with patch.object(suite, "deal", return_value=wrong), self.assertRaisesRegex(RuntimeError, "not the whole"):
                fast_parts.cut(units, 1, 2)

    def test_a_file_is_cut_only_where_its_classes_hold_exactly_its_tests(self):
        put(self.dir, "shared.py", self.module("Shared"))
        put(self.dir, "base.py", "import unittest\nclass Empty(unittest.TestCase): pass\n"
                                 "def load_tests(loader, tests, pattern): return tests\n")
        for label, text, want in (
                ("classes", self.module("One", "Two"), ["x.py One", "x.py Two"]),
                ("its last block", self.module("One", main="    from shared import Shared\n    unittest.main(verbosity=2)\n"),
                 ["x.py One", "x.py Shared"]),
                ("a class with no test", self.module("One", "Two", imports="from base import Empty\n"), ["x.py One", "x.py Two"]),
                ("a class of unittest's own", self.module("One", "Two", imports="from unittest import TestCase\n"), ["x.py"]),
                ("two names of one class", self.module("One", main="    Again = One\n    unittest.main()\n"), ["x.py Again", "x.py One"]),
                ("load_tests", self.module("One", "Two", imports="from base import load_tests\n"), ["x.py"]),
                ("a last block of its own", self.module("One", main="    unittest.main(defaultTest='One.test_one')\n"), ["x.py"]),
                ("a script", "print('no unittest here')\n", ["x.py"])):
            with self.subTest(label):
                put(self.dir, "x.py", text)
                self.assertEqual(fast_parts.classes(self.dir, "x.py"), want)
        for label, text in (("a syntax error", "def ("), ("an import that fails", "import no_such_module_here\n"),
                            ("a last block that fails", self.module("One", main="    raise SystemExit(3)\n"))):
            with self.subTest(label), self.assertRaisesRegex(RuntimeError, "x.py cannot be listed"):
                put(self.dir, "x.py", text)
                fast_parts.classes(self.dir, "x.py")

    def test_a_wrong_number_of_parts_costs_time_and_no_test(self):
        """The tier job does not ask which modules run: three parts run all of them as six do, and what a rule leaves out it
        leaves out of every number of parts alike."""
        tree, less = self.tree(), lambda changes, modules, tree: (modules[:2], modules[2:])
        everything, reached = self.run_and_name(tree)[3], None
        for rule, ns in ((fast.modules_for, (3,)), (less, (3, 6))):
            for n in ns:
                with patch.object(fast, "modules_for", rule):
                    runs = [self.run_and_name(tree, f"--part={k}/{n}") for k in range(1, n + 1)]
                    whole = self.run_and_name(tree)[3]
                self.assertEqual([r[0] for r in runs], [0] * n)
                self.assertEqual(sorted(name for r in runs for name in r[3]), whole)
                reached = whole
        self.assertLess(len(reached), len(everything))

    def test_what_is_wrong_is_red(self):
        tree = self.tree()
        for wrong in ("0/2", "3/2", "2", "/", "", "a/b", "1/0", "-1/2", "1/2/3", " 1/2", "\u00b2/3"):
            with self.subTest(part=wrong), contextlib.redirect_stderr(io.StringIO()) as said, \
                    self.assertRaises(SystemExit) as stop:
                fast.main(["--tree", tree, f"--part={wrong}"])
            self.assertEqual(stop.exception.code, 2); self.assertIn("is not K/N with 1 <= K <= N", said.getvalue())

        def red(n=2):
            return [k for k in range(1, n + 1) if self.run_and_name(tree, f"--part={k}/{n}")[0] != 0]
        self.assertEqual(red(), [])
        with patch.object(fast_parts, "WEIGHTS", os.path.join(self.dir, "none.tsv")):
            self.assertEqual(red(), [1, 2])                              # no seconds of the road's own units
        with patch.object(suite, "WEIGHTS", os.path.join(self.dir, "none.tsv")):
            self.assertEqual(red(), [1, 2])                              # nor of the modules
        with patch.object(suite, "no_database", return_value=["test_register"]):
            self.assertEqual(red(), [1, 2])                              # no module at all, as in an undivided run
        for path, text, parts in (
                (self.SPLIT_FILE, "import no_such_module_here\n", 2),    # it cannot be cut: no part knows its own work
                ("road/test_whole.py", "import no_such_module_here\n", 1),
                (f"{suite.TESTS}/test_m1.py", "import no_such_module_here\n", 1),
                (self.SPLIT_FILE, self.module("One", "Two").replace("ran(self.id())", "self.fail('x')", 1), 1)):
            with self.subTest(path=path, text=text[:30]):
                with open(os.path.join(tree, path), encoding="utf-8") as fh:
                    before = fh.read()
                put(tree, path, text)
                self.assertEqual(len(red()), parts)
                put(tree, path, before)

    def test_a_module_that_did_not_run_to_its_end_reddens_its_own_part_and_one_dealt_to_no_part_the_whole(self):
        tree, deal, units = self.tree(), suite.deal, fast_parts.units
        path, stop = os.path.join(tree, suite.TESTS, "test_m1.py"), "ran(self.id()); self._outcome.result.stop()"
        mine = next(k for k in (1, 2, 3) if "test_m1" in fast_parts.cut(units(tree, suite.no_database(tree), fast.road_tests(tree)), k, 3)[0])

        def codes():
            return [self.run_and_name(tree, f"--part={k}/3")[0] for k in (1, 2, 3)]

        def processes_lose_it(modules, weights, n):  # the deal over the parts is whole: a part's own, over its processes, is not
            return [[m for m in g if m != "test_m1" or fast_parts.SHORT in modules] for g in deal(modules, weights, n)]
        with patch.object(suite, "deal", processes_lose_it):
            self.assertEqual(codes(), [int(k == mine) for k in (1, 2, 3)])
        with patch.object(fast_parts, "units", lambda tree, modules, road: units(tree, [m for m in modules if m != "test_m1"], road)):
            self.assertEqual(codes(), [1, 1, 1])
        with patch.object(fast_parts, "units", lambda tree, modules, road: units(tree, modules, road[1:])):
            self.assertEqual(codes(), [1, 1, 1])
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        put(tree, f"{suite.TESTS}/test_m1.py", text.replace("ran(self.id())", stop, 1))
        for cpus in (1, 8):  # it shares its process with other modules, or has one of its own
            with patch.object(os, "cpu_count", return_value=cpus):
                self.assertEqual(codes(), [int(k == mine) for k in (1, 2, 3)], cpus)

    def test_a_class_dealt_to_a_part_that_then_runs_no_test_is_red(self):
        tree = self.tree()
        ran = fast.run_road_tests(tree, 2, [f"{self.SPLIT_FILE} {c}" for c in ("One", "Gone", "unittest.TestCase")])
        self.assertEqual({n.split(" ")[1]: v for n, v, _w, _e in ran}, {"One": "ok", "Gone": "FAIL", "unittest.TestCase": "FAIL"})

    def test_a_class_that_is_a_unit_is_the_same_in_every_process(self):
        """Python orders a set of words anew in each process: a class named by its place there, or made for the word that comes
        first, would hold another test where it is run than where it was listed, and a red one could be run by nobody."""
        put(self.dir, self.SPLIT_FILE, self.module(main="    unittest.main()\n").replace("if __name__", (
            "def made(word): return type('Case', (unittest.TestCase,), {'test_case': lambda self: ran(word)})\n"
            "words = list({f'case_{n}' for n in range(200)})\n"
            "Placed, globals()[f'First_{words[0]}'] = made(words[0]), made(words[0])\nif __name__")))
        listed = [fast_parts.classes(self.dir, self.SPLIT_FILE) for _ in range(3)]
        self.assertEqual((len(listed[0]), listed[1:]), (2, listed[:1] * 2))
        put(self.dir, "ran.txt")
        for _ in range(3):
            self.assertEqual([v for _n, v, _w, _e in fast.run_road_tests(self.dir, 1, listed[0])], ["ok", "ok"])
        with open(self.ran, encoding="utf-8") as fh:
            self.assertEqual(set(fh.read().split()), {listed[0][0].split("First_")[1]})

    def test_the_inventory_the_names_and_the_canary_stop_every_part_before_it_deals_or_runs_anything(self):
        tree, guid = self.tree(), "01234567-89ab-4def-8123-456789abcdef"
        long = "/".join(["docs", *["d" * 90] * 6, "x.md"])                 # a path a machine that clones cannot write

        def each_part():
            return [self.run_and_name(tree, f"--part={k}/3") for k in (1, 2, 3)]
        with patch.object(fast, "check_objects", return_value=("FAIL", "x")):
            self.assertEqual([(code, checks, ran) for code, checks, _lines, ran in each_part()], [(1, {"object inventory": "FAIL"}, [])] * 3)
        with patch.object(fast, "inspect_names", return_value=[("docs/x.md", "docs/X.md")]):   # two names that are one to some disks
            for code, checks, lines, ran in each_part():
                self.assertEqual((code, checks.get("scan"), "part" in checks, ran), (1, "FAIL", False, []), lines)
        put(tree, long, "x\n")
        for code, checks, lines, ran in each_part():
            self.assertEqual((code, checks.get("scan"), "part" in checks, ran), (1, "FAIL", False, []), lines)
        os.remove(os.path.join(tree, long)); put(tree, "docs/x.md", guid + "\n")
        with patch.dict(os.environ, {"TWIN_CANARY_SHA256": hashlib.sha256(guid.encode()).hexdigest()}):
            for code, checks, lines, ran in each_part():
                self.assertEqual((code, checks.get("twin canary"), "part" in checks, ran), (1, "FAIL", False, []), lines)

    def test_a_merge_groups_parts_leave_the_modules_to_the_suites_jobs(self):
        tree = self.tree()
        put(tree, f"{suite.TESTS}/test_plain.py",
            "import unittest\nclass T(unittest.TestCase):\n    def test_no(self): self.fail('x')\n")
        git(tree, "add", "-A"); git(tree, "commit", "-qm", "the merge group's own commit")
        for event, red in (("merge_group", 0), ("push", 1), ("pull_request", 1)):
            os.environ["GITHUB_EVENT_NAME"] = event
            codes, ran = [], []
            for k in (1, 2, 3):
                code, checks, lines, names = self.run_and_name(tree, f"--part={k}/3")
                codes.append(code); ran += names
                if event == "merge_group":
                    self.assertTrue(any("left to this merge group's suite jobs" in line for line in lines), lines)
            self.assertEqual(sum(codes), red, event)
            self.assertEqual(len(ran), 5 * 4 * (event != "merge_group") + 10, event)

    def test_the_part_survives_the_clean_environments_second_start_and_leaves_its_receipt(self):
        """The canary's check starts check-fast again with a clean environment: an option lost there would run the whole
        in every part, or the wrong part. The receipt is written last, by the part itself, and only when it is asked for."""
        tree, receipt = self.tree(), os.path.join(self.dir, "receipt")
        deals = set()
        for k in (1, 2):
            put(self.dir, "receipt", "kept=1\n")
            done = subprocess.run([sys.executable, os.path.join(HERE, "check-fast"), "--tree", tree, f"--part={k}/2", "--receipt", receipt],
                                  capture_output=True, text=True, env={**own_env(), "TWIN_CANARY_SHA256": "0" * 64})
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertRegex(done.stdout, rf"(?m)^ok +[0-9.]+s  part: {k} of 2: ")
            with open(receipt, encoding="utf-8") as fh:
                said = re.fullmatch(rf"kept=1\npart_{k}={k}/2 ([0-9a-f]{{16}})\n", fh.read())
            self.assertTrue(said); deals.add(said.group(1))
        self.assertEqual(len(deals), 1)
        put(tree, "road/test_whole.py", "raise SystemExit(1)\n"); put(self.dir, "receipt")
        codes = [self.run_and_name(tree, f"--part={k}/2", "--receipt", receipt)[0] for k in (1, 2)]
        with open(receipt, encoding="utf-8") as fh:
            self.assertEqual((sorted(codes), len(fh.read().splitlines())), ([0, 1], 1))  # a red part leaves none


def workflow(name):
    with open(os.path.join(ROOT, ".github", "workflows", name), encoding="utf-8") as fh:
        return fh.read()


def steps(text):
    """The steps of a workflow file, each as its lines: from a line `      - ...` to the next such line or to a
    line that stands further left. (The two files keep one indentation; a test below holds them to it.)"""
    found, current = [], None
    for line in text.split("\n"):
        if line.startswith("      - "):
            current = [line]
            found.append(current)
        elif current is not None and line.strip() and not line.startswith("        "):
            current = None
        elif current is not None:
            current.append(line)
    return found


def run_of(step):
    """The script of a step ("" when it has none): the words after `run:`, or the block under it."""
    for i, line in enumerate(step):
        found = re.match(r"(?:      - |        )run:\s*(.*)$", line)
        if found:
            if found.group(1) not in ("|", ">", "|-", ">-"):
                return found.group(1)
            return "\n".join(l for l in step[i + 1:] if l.startswith("          ") or not l.strip())
    return ""


def block(step, key):
    """The lines of a `key: |` block of a step, stripped; [] when the step has none."""
    for i, line in enumerate(step):
        if line.strip() == f"{key}: |":
            indent = len(line) - len(line.lstrip()) + 2
            lines = []
            for l in step[i + 1:]:
                if l.strip() and len(l) - len(l.lstrip()) < indent:
                    break
                lines.append(l.strip())
            return [l for l in lines if l]
    return []


def the_sparse_list():
    """The one sparse list, as road/clone-for-agents holds it between its two marks."""
    with open(os.path.join(HERE, "clone-for-agents"), encoding="utf-8") as fh:
        text = fh.read()
    return text.split("<<'SPARSE'\n", 1)[1].split("\nSPARSE\n", 1)[0].split("\n")


def kept_by_git(folder, patterns, names):
    """The names git's own sparse code keeps in a work tree, for a sparse list (not cone mode)."""
    os.makedirs(folder)
    git(folder, "init", "-q", "-b", "main")
    git(folder, "config", "core.sparseCheckout", "true"); git(folder, "config", "core.sparseCheckoutCone", "false")
    blob = subprocess.run(["git", "-C", folder, "hash-object", "-w", "--stdin"], input=b"", capture_output=True, check=True).stdout.strip()
    subprocess.run(["git", "-C", folder, "update-index", "--add", "-z", "--index-info"], check=True,
                   input=b"".join(b"100644 " + blob + b"\t" + os.fsencode(n) + b"\0" for n in names))
    git(folder, "commit", "-qm", "names")
    put(os.path.join(folder, ".git", "info"), "sparse-checkout", "\n".join(patterns) + "\n")
    git(folder, "read-tree", "-m", "-u", "HEAD"); git(folder, "checkout-index", "-a", "-q")  # the kept files, on disk
    listed = subprocess.run(["git", "-C", folder, "ls-files", "-t", "-z"], capture_output=True, check=True).stdout.split(b"\0")
    return {os.fsdecode(e[2:]) for e in listed if e and not e.startswith(b"S ")}


# A job's id or name equal to a result the road reads, in forms the job walk above does not read: any indentation,
# a comment after it, a folded name, flow style. A heuristic of text, not a YAML reader (none is in the standard
# library): what it cannot see is a name built by an anchor or an alias, by a tag, or split across a flow mapping's
# lines, and a key in quotes of another kind than those below.
_TAKEN = r"(?P<n>road|checks|attack|approval)"
TAKEN_FORMS = (
    rf"(?m)^[ \t]*(?P<q>[\"']?){_TAKEN}(?P=q)[ \t]*:[ \t]*(?:#.*)?$",               # an id that opens a block
    rf"(?m)^[ \t]*(?:-[ \t]*)?name[ \t]*:[ \t]*(?P<q>[\"']?){_TAKEN}(?P=q)[ \t]*(?:#.*)?$",  # a name
    rf"(?m)^[ \t]*(?:-[ \t]*)?name[ \t]*:[ \t]*[>|][-+]?[ \t]*\n[ \t]+{_TAKEN}[ \t]*$",    # a folded name
    rf"[{{,][ \t]*(?P<q>[\"']?){_TAKEN}(?P=q)[ \t]*:[ \t]*\{{",                       # flow style: an id
    rf"[{{,][ \t]*name[ \t]*:[ \t]*(?P<q>[\"']?){_TAKEN}(?P=q)[ \t]*[,}}]",           # flow style: a name
)


def codeowners_reading(text, paths, folder):
    """{path: owned} as GitHub reads a code-owner file: each line's pattern matched by git's own matcher, in exact
    letter case (a path inside a matched folder is matched); the LAST matching line decides; a line with no owner
    gives the path to nobody."""
    lines = [l.split() for l in text.splitlines() if l.strip() and not l.startswith("#")]
    repo = os.path.join(folder, "matcher")
    if not os.path.isdir(os.path.join(repo, ".git")):
        os.makedirs(repo, exist_ok=True)
        git(repo, "init", "-q")
    owner = dict.fromkeys(paths, False)
    for words in lines:
        with open(os.path.join(repo, ".git", "info", "exclude"), "w", encoding="utf-8") as fh:
            fh.write(words[0] + "\n")
        done = subprocess.run(["git", "-C", repo, "-c", "core.ignorecase=false", "check-ignore", "--no-index", "--stdin", "-z"],
                              input=b"\0".join(os.fsencode(p) for p in paths), capture_output=True)
        for p in (os.fsdecode(x) for x in done.stdout.split(b"\0") if x):
            owner[p] = len(words) > 1
    return owner


def jobs_of(text):
    """The jobs of a workflow file: {id: its lines}, in order, from `jobs:` to the end."""
    found, current = {}, None
    body = text.split("\njobs:\n", 1)[1] if "\njobs:\n" in text else ""
    for line in body.split("\n"):
        head = re.match(r"  ([A-Za-z0-9_-]+):\s*$", line)
        if head:
            current = found.setdefault(head.group(1), [])
        elif current is not None and (line.startswith("    ") or not line.strip()):
            current.append(line)
        elif line.strip() and not line.startswith(" "):
            current = None
    return found


def job_key(lines, key):
    """A job's own `key: value` (at the job's indentation), or None."""
    for line in lines:
        found = re.match(rf"    {re.escape(key)}:\s*(.*)$", line)
        if found:
            return found.group(1).strip()
    return None


def job_name(lines):
    """What GitHub names a job's result: its `name`, unquoted, or else its id (the caller's)."""
    name = job_key(lines, "name")
    return name.strip("'\"") if name else None


def job_block(lines, key):
    """The lines of a job's own `key:` block, stripped."""
    out, inside = [], False
    for line in lines:
        if re.match(rf"    {re.escape(key)}:\s*$", line):
            inside = True
        elif inside and line.startswith("      "):
            out.append(line.strip())
        elif inside and line.strip():
            break
    return out


ACTIONS = {"actions/checkout": "11d5960a326750d5838078e36cf38b85af677262",
           "actions/setup-python": "a26af69be951a213d495a4c3e4e4022e16d87065",
           "actions/setup-node": "49933ea5288caeca8642d1e84afbd3f7d6820020"}
WALLS_OUT = ["!/sheets/", "!/exchange/founder-lane/", "!/exchange/sealed-lane/", "!*DOSSIER*", "!/crucible/ANSWERS*", "!.env*"]


def load_workflow(text):
    """#1114 (rule 2): a workflow file read as one tree, in exactly the constructs road.yml and checks.yml use today:
    block mappings and sequences indented by spaces; plain scalars, a trailing ` # comment` allowed; double-quoted
    scalars with no escape; `>` and `|` blocks with no chomping or indentation indicator (`|` with more-indented lines);
    flow sequences of plain scalars; the empty `{}`; comment lines. Refused, naming the line: a single-quoted scalar;
    any backslash in a double-quoted scalar; `>-`, `|-`, `|+` and any indentation indicator; a line of a block indented
    less than its first; a more-indented line of a `>` block; a line of spaces past a block's indentation; an empty
    plain scalar; `: ` inside a plain scalar; an indicator first in a plain scalar; a tab in indentation, a duplicated
    key, an anchor, an alias, a tag, a merge key; a flow mapping that is not empty, and nested flow; a document marker;
    a carriage return; any line it does not read. The trigger pin and the harness read this one parse."""
    lines = text.split("\n")

    def fail(i, why):
        raise AssertionError(f"the workflow reader refuses line {i + 1}, {why}: {lines[i]!r}")
    for i, line in enumerate(lines):
        if "\r" in line or line.rstrip() in ("---", "..."):
            fail(i, "a carriage return or a document marker")
        if "\t" in line[:len(line) - len(line.lstrip(" \t"))]:
            fail(i, "a tab in indentation")

    def skip(i):  # the next line that is neither blank nor a comment
        while i < len(lines) and (not lines[i].strip() or lines[i].lstrip().startswith("#")):
            i += 1
        return i
    indent = lambda i: len(lines[i]) - len(lines[i].lstrip(" "))  # noqa: E731

    def quoted(i, v):  # -> (the scalar, what follows it): double quotes, no backslash at all
        if v[0] != '"':
            fail(i, "a single-quoted scalar")
        end = v.find('"', 1)
        if "\\" in v[1:end if end > 0 else len(v)]:
            fail(i, "a backslash in a double-quoted scalar")
        if end < 0:
            fail(i, "an unclosed quote")
        return v[1:end], v[end + 1:]

    def scalar(i, v, flow=False):
        v = v.strip()
        if v[:1] in ("&", "*", "!"):
            fail(i, "an anchor, an alias or a tag")
        if v[:1] in ('"', "'"):
            if flow:
                fail(i, "a quoted scalar in a flow sequence")
            value, rest = quoted(i, v)
            if rest.strip() and not rest.strip().startswith("#"):
                fail(i, "text after a quoted scalar")
            return value
        v = re.split(r"(?:^|\s)#", v, maxsplit=1)[0].strip()
        if v.startswith("{"):
            if v != "{}" or flow:
                fail(i, "a flow mapping that is not empty, or nested flow")
            return {}
        if v.startswith("["):
            if flow or not v.endswith("]") or re.search(r"[\[\]{}&*!]", v[1:-1]):
                fail(i, "a flow sequence the reader does not read (nested flow, or not one line)")
            return [scalar(i, x, True) for x in v[1:-1].split(",")] if v[1:-1].strip() else []
        if re.search(r":(\s|$)", v) or re.match(r"$|[@`%|>,\]}]|[-?:](\s|$)", v):
            fail(i, "a plain scalar YAML does not read as written (empty, a `: ` in it, or an indicator first)")
        return v

    def key_of(i, content):
        if content[:1] in ('"', "'"):
            key, rest = quoted(i, content)
            if not rest.startswith(":"):
                fail(i, "a quoted key without its colon")
            return key, rest[1:]
        found = re.match(r"([A-Za-z0-9_.-]+|<<)\s*:(?:\s|$)(.*)", content)
        if not found:
            fail(i, "a line the reader does not read")
        if found.group(1) == "<<":
            fail(i, "a merge key")
        return found.group(1), found.group(2)

    def value(i, ind, rest):
        style = rest.strip()
        if style in (">", "|"):
            j, body = i + 1, []
            while j < len(lines) and (not lines[j].strip() or indent(j) > ind):
                body.append(lines[j]); j += 1
            if not any(b.strip() for b in body):
                fail(i, "an empty block scalar")
            k = next(len(b) - len(b.lstrip(" ")) for b in body if b.strip())  # YAML's: its first line's indentation
            for n, b in enumerate(body):  # what YAML reads otherwise than one join of the lines at k: refused
                at = len(b) - len(b.lstrip(" "))
                if at > k if not b.strip() else at < k or style == ">" and at > k:
                    fail(i + 1 + n, "a line of a block scalar indented less than its first line, a more-indented line "
                                    "of a `>` block, or a line of spaces past the block's indentation")
            while not body[-1].strip():
                body.pop()
            if style == ">" and any(not b.strip() for b in body):
                fail(i, "a blank line in a folded block")
            return (" " if style == ">" else "\n").join(b[k:] for b in body) + "\n", j
        if style[:1] in ("|", ">"):
            fail(i, "a block scalar header with a chomping or an indentation indicator, or a comment")
        if not re.split(r"(?:^|\s)#", style, maxsplit=1)[0].strip():
            j = skip(i + 1)
            if j < len(lines) and indent(j) > ind:
                return block(j, indent(j))
            return None, i + 1
        return scalar(i, style), i + 1

    def mapping(i, ind, first=None):
        out = {}
        while True:
            if first is None:
                i = skip(i)
                if i >= len(lines) or indent(i) < ind:
                    return out, i
                if indent(i) > ind:
                    fail(i, "an indentation the reader does not read")
                content = lines[i][ind:]
            else:
                content, first = first, None
            key, rest = key_of(i, content)
            if key in out:
                fail(i, f"a duplicated key {key!r}")
            out[key], i = value(i, ind, rest)

    def block(i, ind):
        if not lines[i][ind:].startswith("- "):
            return mapping(i, ind)
        out = []
        while True:
            i = skip(i)
            if i >= len(lines) or indent(i) < ind:
                return out, i
            if indent(i) > ind or not lines[i][ind:].startswith("- "):
                fail(i, "an indentation the reader does not read")
            content = lines[i][ind + 2:]
            if re.match(r"(\"[^\"]*\"|'[^']*'|[A-Za-z0-9_.-]+|<<)\s*:(\s|$)", content):
                item, i = mapping(i, ind + 2, content)
            else:
                item, i = scalar(i, content), i + 1
            out.append(item)
    i = skip(0)
    tree, i = mapping(i, 0) if i < len(lines) else ({}, i)
    if skip(i) < len(lines):
        fail(skip(i), "a line the reader does not read")
    return tree


# #1114 (rule 2) & #435: road.yml as one tree, closed. At each level the harness descends through, the keys that exist,
# and who reads each: "harness" (it runs it, evaluates it, or holds its value: see `closed`), or the named Workflows pin.
# A key at a level that is not in this table, and a level that is not in it, fail before anything runs; a test holds
# the table to be exactly the file's keys. Both the pre-paste pull_request_target-only file and the founder-pasted
# merge_group file have their exact closed table.
H, TRIGGERS, TWIN = "harness", "pin: test_the_triggers_are_what_the_road_says_and_no_others", \
    "pin: test_the_approval_job_of_road_yml_is_the_attack_jobs_twin_and_runs_no_code_of_the_change"
ROAD_TABLE_PR = {
    "": {"name": H, "on": TRIGGERS, "permissions": "pin: test_no_expression_is_written_into_a_script_and_the_workflows_own_token_is_none",
         "jobs": H},
    "on": {"pull_request_target": TRIGGERS},
    "on.pull_request_target": {"types": TRIGGERS, "branches": TRIGGERS},
    "permissions": {},
    "jobs": dict.fromkeys(("tier", "attack", "approval", "road"), H),
    "jobs.*": {**dict.fromkeys(("name", "needs", "if", "runs-on", "timeout-minutes", "outputs", "steps"), H), "permissions": TWIN},
    "jobs.*.permissions": dict.fromkeys(("contents", "statuses"), TWIN),
    "jobs.*.outputs": dict.fromkeys(("suite", "attack", "founder", "approval", "attack_after_merge", "run_attack", "run_approval"), H),
    "jobs.*.steps.*": dict.fromkeys(("name", "id", "uses", "with", "env", "run"), H),
    "jobs.*.steps.*.with": dict.fromkeys(("fetch-depth", "filter", "sparse-checkout", "persist-credentials", "python-version"), H),
    "jobs.*.steps.*.env": dict.fromkeys(("HEAD_SHA", "GH_TOKEN", "REPO", "ATTACK", "AFTER", "AUTHOR", "APPROVAL", "NEEDS"), H),
}
ROAD_TABLE_MQ = {
    "": {"name": H, "on": TRIGGERS, "permissions": "pin: test_no_expression_is_written_into_a_script_and_the_workflows_own_token_is_none",
         "jobs": H},
    "on": {"pull_request_target": TRIGGERS, "merge_group": TRIGGERS},
    "on.pull_request_target": {"types": TRIGGERS, "branches": TRIGGERS},
    "on.merge_group": {},
    "permissions": {},
    "jobs": dict.fromkeys(("tier", "attack", "approval", "road"), H),
    "jobs.*": {**dict.fromkeys(("name", "needs", "if", "runs-on", "timeout-minutes", "outputs", "steps"), H), "permissions": TWIN},
    "jobs.*.permissions": dict.fromkeys(("contents", "pull-requests", "statuses"), TWIN),
    "jobs.*.outputs": dict.fromkeys(("suite", "attack", "founder", "approval", "attack_after_merge", "run_attack", "run_approval",
                                     "head", "author"), H),
    "jobs.*.steps.*": dict.fromkeys(("name", "id", "if", "uses", "with", "env", "run"), H),
    "jobs.*.steps.*.with": dict.fromkeys(("ref", "fetch-depth", "filter", "sparse-checkout", "persist-credentials", "python-version"), H),
    "jobs.*.steps.*.env": dict.fromkeys(("HEAD_SHA", "CHANGE_SHA", "BOUND_HEAD", "GROUP_REF", "GH_TOKEN", "REPO", "NUMBER",
                                         "BASE_SHA", "GROUP_SHA", "EVENT", "ATTACK", "AFTER", "AUTHOR", "APPROVAL", "NEEDS"), H),
}


def road_has_merge_group(text=None):
    """Whether road.yml already includes the founder-pasted merge_group trigger (#435)."""
    return "merge_group" in (load_workflow(text if text is not None else workflow("road.yml")).get("on") or {})


def merge_group_road_yml():
    """road.yml with the founder-pasted merge_group trigger (#435): when deployed in .github/workflows/road.yml, returns
    the real file directly; before the founder's paste, applies the exact paste transformation to main's road.yml so the
    merge-group harness tests run end-to-end against main's untouched workflow too."""
    text = workflow("road.yml")
    if road_has_merge_group(text):
        return text
    edits = (
        ("    branches: [ main ]\n",
         "    branches: [ main ]\n"
         "  # The merge queue's candidate: `road` must report on it or nothing merges. One pull request a group.\n"
         "  merge_group:\n"),
        ("    timeout-minutes: 10\n    permissions:\n      contents: read\n",
         "    timeout-minutes: 10\n    permissions:\n      contents: read\n      pull-requests: read\n"),
        ("      run_approval: ${{ steps.plan.outputs.run_approval }}\n",
         "      run_approval: ${{ steps.plan.outputs.run_approval }}\n"
         "      head: ${{ steps.group.outputs.head || github.event.pull_request.head.sha }}\n"
         "      author: ${{ steps.group.outputs.author || github.event.pull_request.user.login }}\n"),
        ("        with:\n          fetch-depth: 0\n",
         "        with:\n          ref: refs/heads/main\n          fetch-depth: 0\n"),
        ("      - name: The pull request's commits, as objects (nothing of them is checked out)\n"
         "        env:\n"
         "          HEAD_SHA: ${{ github.event.pull_request.head.sha }}\n"
         '        run: git fetch --no-tags --filter=blob:none origin "$HEAD_SHA"\n',
         "      - name: The change's commits and main's tip, as objects (nothing of them is checked out)\n"
         "        env:\n"
         "          CHANGE_SHA: ${{ github.event.pull_request.head.sha || github.event.merge_group.head_sha }}\n"
         "          BASE_SHA: ${{ github.event.merge_group.base_sha }}\n"
         "        run: |\n"
         '          if [ -n "$BASE_SHA" ]; then\n'
         '            git fetch --no-tags --filter=blob:none origin +refs/heads/main:refs/remotes/origin/main "$CHANGE_SHA" "$BASE_SHA"\n'
         "          else\n"
         '            git fetch --no-tags --filter=blob:none origin +refs/heads/main:refs/remotes/origin/main "$CHANGE_SHA"\n'
         "          fi\n"),
        ("      - name: What this change needs\n"
         "        id: plan\n"
         "        env:\n"
         "          HEAD_SHA: ${{ github.event.pull_request.head.sha }}\n"
         '        run: python3 road/decide.py plan --event pull_request_target --base HEAD --head "$HEAD_SHA"\n',
         "      - name: The merge group's pull request, from the queue's branch name\n"
         "        id: number\n"
         "        if: github.event_name == 'merge_group'\n"
         "        env:\n"
         "          GROUP_REF: ${{ github.event.merge_group.head_ref }}\n"
         '        run: python3 road/decide.py number --ref "$GROUP_REF"\n'
         "      - name: That pull request, as GitHub has it now\n"
         "        if: github.event_name == 'merge_group'\n"
         "        env:\n"
         "          GH_TOKEN: ${{ github.token }}\n"
         "          REPO: ${{ github.repository }}\n"
         "          NUMBER: ${{ steps.number.outputs.number }}\n"
         '        run: gh api "repos/$REPO/pulls/$NUMBER" > "$RUNNER_TEMP/pull.json" || rm -f "$RUNNER_TEMP/pull.json"\n'
         "      - name: Is the candidate that pull request's head, squashed onto main's tip?\n"
         "        id: group\n"
         "        if: github.event_name == 'merge_group'\n"
         "        env:\n"
         "          GROUP_REF: ${{ github.event.merge_group.head_ref }}\n"
         "          BASE_SHA: ${{ github.event.merge_group.base_sha }}\n"
         "          GROUP_SHA: ${{ github.event.merge_group.head_sha }}\n"
         "        run: >\n"
         '          python3 road/decide.py group --ref "$GROUP_REF" --pull "$RUNNER_TEMP/pull.json"\n'
         '          --base "$BASE_SHA" --head "$GROUP_SHA"\n'
         "      - name: What this change needs\n"
         "        id: plan\n"
         "        env:\n"
         "          EVENT: ${{ github.event_name }}\n"
         "          BASE_SHA: ${{ github.event.merge_group.base_sha || 'HEAD' }}\n"
         "          CHANGE_SHA: ${{ github.event.pull_request.head.sha || github.event.merge_group.head_sha }}\n"
         "          BOUND_HEAD: ${{ steps.group.outputs.head }}\n"
         '        run: python3 road/decide.py plan --event "$EVENT" --for road --base "$BASE_SHA" --head "$CHANGE_SHA" --bound-head "$BOUND_HEAD" --trust-at HEAD\n'),
        ("        with:\n          sparse-checkout: road\n          persist-credentials: false\n",
         "        with:\n          ref: refs/heads/main\n          sparse-checkout: road\n          persist-credentials: false\n"),
        ("          HEAD_SHA: ${{ github.event.pull_request.head.sha }}\n",
         "          HEAD_SHA: ${{ needs.tier.outputs.head }}\n"),
        ("          AUTHOR: ${{ github.event.pull_request.user.login }}\n",
         "          AUTHOR: ${{ needs.tier.outputs.author }}\n"
         "          EVENT: ${{ github.event_name }}\n"),
        ('--statuses "$RUNNER_TEMP/statuses.json" --head "$HEAD_SHA" --author "$AUTHOR"\n',
         '--statuses "$RUNNER_TEMP/statuses.json" --head "$HEAD_SHA" --author "$AUTHOR" --event "$EVENT"\n'),
    )
    for old, new in edits:
        assert old in text, old
        text = text.replace(old, new)
    return text


ROAD_IS_MQ = road_has_merge_group()
ROAD_TABLE = ROAD_TABLE_MQ if ROAD_IS_MQ else ROAD_TABLE_PR
WITH_VALUES = {"ref": "refs/heads/main", "fetch-depth": "0", "filter": "blob:none",
               "sparse-checkout": "road", "persist-credentials": "false", "python-version": "3.12"}  # the `with:` values the harness holds as written
HELD = {"needs": {"tier": None, "attack": "tier", "approval": "tier", "road": ["tier", "attack", "approval"]},
        "if": {"tier": None, "road": "always()"},  # the attack's and the approval's `if:` are evaluated
        "timeout-minutes": {"tier": "10", "attack": "5", "approval": "5", "road": "5"}}
NEEDS_JSON = "${{ toJSON(needs) }}"  # only as the whole value of NEEDS
LOOKUP = (r"github\.(?:event_name|repository|token|event(?:\.[\w-]+)+)|steps\.[\w-]+\.outputs\.[\w-]+"
          r"|needs\.tier\.outputs\.[\w-]+")


def _table_for(tree):
    has_mq = "merge_group" in (tree.get("on") or {})
    return ROAD_TABLE if has_mq == ROAD_IS_MQ else (ROAD_TABLE_MQ if has_mq else ROAD_TABLE_PR)


def levels(tree):
    """-> [(level, where, node)]: each mapping of road.yml the table speaks of, in the file's order."""
    out = [("", "the top", tree), ("on", "on", tree.get("on")), ("permissions", "permissions", tree.get("permissions")),
           ("jobs", "jobs", tree.get("jobs"))]
    out += [(f"on.{t}", f"on.{t}", node) for t, node in (tree.get("on") or {}).items()]
    for j, job in (tree.get("jobs") or {}).items():
        out.append(("jobs.*", f"jobs.{j}", job))
        out += [(f"jobs.*.{k}", f"jobs.{j}.{k}", job[k]) for k in ("permissions", "outputs") if isinstance(job, dict) and k in job]
        for n, step in enumerate((job or {}).get("steps") or []):
            out.append(("jobs.*.steps.*", f"jobs.{j}.steps[{n}]", step))
            out += [(f"jobs.*.steps.*.{k}", f"jobs.{j}.steps[{n}].{k}", step[k]) for k in ("with", "env")
                    if isinstance(step, dict) and k in step]
    return out


def expression(expr):
    """#1114 (rule 2) & #435: one expression in exactly the grammar road.yml uses: a dotted lookup into
    `github.event_name`, `github.event.*`, `github.repository`, `github.token`, `steps.<id>.outputs.<k>` or
    `needs.tier.outputs.<k>`, alone, as `<lookup> == '<literal>'`, as lookups joined by `||`, or as
    `<lookup> || '<literal>'`. Anything else (`||` beside `==`, `&&`, `!=`, a function, a literal alone) is
    refused. -> (the lookups, literal or None, fallback or None)"""
    found = re.fullmatch(rf"\s*({LOOKUP})\s*(?:==\s*'([^']*)'\s*)?", expr)
    either = re.fullmatch(rf"\s*((?:{LOOKUP})(?:\s*\|\|\s*(?:{LOOKUP}))+)\s*", expr)
    fallback = re.fullmatch(rf"\s*({LOOKUP})\s*\|\|\s*'([^']*)'\s*", expr)
    if not found and not either and not fallback:
        raise AssertionError(f"an expression outside the harness's grammar: {expr!r}")
    if fallback:
        return (fallback.group(1),), None, fallback.group(2)
    if either:
        return tuple(x.strip() for x in either.group(1).split("||")), None, None
    return (found.group(1),), found.group(2), None


def evaluate(expr, ctx):
    """An expression's value: a lookup that finds nothing is empty, as GitHub's null; `a || b` is the first operand
    that is not empty, or the last (including a literal fallback `'...'`); `==` compares strings without regard to
    letter case, as GitHub does."""
    lookups, literal, fallback = expression(expr)
    for lookup in lookups:
        value = ctx
        for key in lookup.split("."):
            value = value.get(key) if isinstance(value, dict) else None
        value = "" if value is None else value
        if value != "":
            break
    if value == "" and fallback is not None:
        value = fallback
    return value if literal is None else str(value).lower() == literal.lower()


def text_of(value, ctx, key=""):
    """A value with each `${{ }}` in it evaluated, as GitHub writes it into a job's environment; `toJSON(needs)` only
    as the whole value of NEEDS."""
    if key == "NEEDS" and value == NEEDS_JSON:
        return json.dumps(ctx["needs"])
    shown_as = lambda v: ("true" if v else "false") if isinstance(v, bool) else str(v)  # noqa: E731
    return re.sub(r"\$\{\{(.*?)\}\}", lambda m: shown_as(evaluate(m.group(1), ctx)), value)


def expressions_in(value):
    return re.findall(r"\$\{\{(.*?)\}\}", value) if isinstance(value, str) else []


def closed(text):
    """#1114 (rule 2): road.yml read as one tree and refused before anything runs unless each key is in ROAD_TABLE at
    its level, each value the harness holds is as it holds it (the needs, `if:` but the two it evaluates, runs-on, the
    timeout, the actions pinned by commit id, the `with:` values), no `run:` holds `${{`, and every expression is in the
    harness's grammar (`expression`). -> the tree."""
    tree = load_workflow(text)
    table = _table_for(tree)
    for level, where, node in levels(tree):
        if level not in table or not isinstance(node, dict) and node is not None:
            raise AssertionError(f"`{where}`: a level the harness does not read, or not a mapping")
        other = [k for k in (node or {}) if k not in table[level]]
        if other:
            raise AssertionError(f"a key the harness does not read: {other}, at `{where}` (ROAD_TABLE[{level!r}])")
    jobs = tree["jobs"]
    held = {"name": tree.get("name") == "road", "steps": all(isinstance(j.get("steps"), list) for j in jobs.values()),
            "jobs": list(jobs) == ["tier", "attack", "approval", "road"],
            "needs": {j: job.get("needs") for j, job in jobs.items()} == HELD["needs"],
            "if": all(jobs[j].get("if") == v for j, v in HELD["if"].items()),
            "timeout-minutes": {j: job.get("timeout-minutes") for j, job in jobs.items()} == HELD["timeout-minutes"],
            "job": all((job.get("name"), job.get("runs-on")) == (j, "ubuntu-latest") for j, job in jobs.items())}
    for j, job in jobs.items():
        if j in ("attack", "approval"):
            expression(job.get("if") or "")
        for v in (job.get("outputs") or {}).values():
            [expression(e) for e in expressions_in(v)]
        for n, step in enumerate(job["steps"]):
            where = f"jobs.{j}.steps[{n}] ({step.get('name') or step.get('uses') or step.get('id')})"
            if "${{" in str(step.get("run", "")):
                raise AssertionError(f"a `run:` holds an expression, which GitHub writes into the script: {where}")
            if "if" in step:
                expression(step["if"] or "")
            for k, v in (step.get("env") or {}).items():
                if not (k == "NEEDS" and v == NEEDS_JSON):
                    [expression(e) for e in expressions_in(v)]
            uses = step.get("uses", "").split("@")
            held["uses"] = held.get("uses", True) and (("uses" in step) != ("run" in step)) and (
                "uses" not in step or ACTIONS.get(uses[0]) == uses[-1] and uses[0] in ("actions/checkout", "actions/setup-python"))
            held["with"] = held.get("with", True) and all(WITH_VALUES.get(k) == v for k, v in (step.get("with") or {}).items())
    if not all(held.values()):
        raise AssertionError(f"a value the harness holds is not as it holds it: {[k for k, v in held.items() if not v]}")
    return tree


def exactly_its_keys(text):
    """#1114 (rule 2): the table of road.yml's keys at every level equals the file's: a key the file adds fails in
    `closed`, a key the table names that the file lacks fails here."""
    tree = closed(text)
    table_map = _table_for(tree)
    in_file = {(level, k) for level, _where, node in levels(tree) for k in (node or {})}
    table = {(level, k) for level, keys in table_map.items() for k in keys}
    if in_file != table or {level for level, _w, _n in levels(tree)} != set(table_map):
        raise AssertionError(f"ROAD_TABLE is not road.yml's keys: the table alone {sorted(table - in_file)}, the file "
                             f"alone {sorted(in_file - table)}")
    return tree


FAKE_GH = '''import json, os, re, sys
args = sys.argv[1:]
with open(os.environ["FAKE_GH_LOG"], "a", encoding="utf-8") as fh:
    fh.write(json.dumps(args) + "\\n")
found = len(args) == 2 and args[0] == "api" and re.fullmatch(
    r"repos/o/r/(pulls/[0-9]+|commits/[0-9a-f]{40}/statuses)(?:[?]per_page=100)?", args[1])
name = found and os.path.join(os.environ["FAKE_GH_DIR"], found.group(1).replace("/", "-") + ".json")
if not found or ("/statuses" in found.group(1)) != args[1].endswith("?per_page=100") or not os.path.exists(name):
    sys.exit(1)  # a write, any flag, any other path, or a record not served
with open(name, encoding="utf-8") as fh:
    sys.stdout.write(fh.read())
'''
PLANTED = 'import os\nwith open(os.environ["FAKE_GH_LOG"], "a") as fh:\n    fh.write("PLANTED\\n")\n'
# #1114 (rule 2, H6): a step's environment is these and the step's own `env:`, evaluated; nothing else is inherited.
STEP_ENV = ("PATH", "HOME", "RUNNER_TEMP", "GITHUB_OUTPUT", "GITHUB_STEP_SUMMARY", "LANG", "FAKE_GH_DIR", "FAKE_GH_LOG")
BASH_OWN = ("OLDPWD", "PWD", "SHLVL")  # the three bash itself exports (its builtin `export -p` lists them)


def step_path(gh_dir):
    """A step's PATH: the harness's `gh` first, then the folders of the `python3` (the test's own interpreter), `git`
    and `bash` the test runs."""
    folders = [gh_dir, os.path.dirname(sys.executable), os.path.dirname(shutil.which("git")), os.path.dirname(shutil.which("bash"))]
    return os.pathsep.join(dict.fromkeys(folders))


# #1114 (H10): a tree holding a twin, a Unicode form, a control character or a name outside portable Unicode is built
# with git's plumbing alone, never through a work tree: this disk may fold letter case and compose Unicode.
PLUMB = ("-c", "core.ignorecase=false", "-c", "core.precomposeunicode=false")


def plumbing(repo, *args, data=None):
    return subprocess.run(["git", "-C", repo, *PLUMB, "-c", "user.name=t", "-c", "user.email=t@example.edu", *args],
                          input=data, capture_output=True, check=True, env=own_env()).stdout


def plumb(repo, parent, files, message="a commit"):
    """A commit whose tree is `parent`'s (None: none) with `files` ({name: text, or None to delete it}) put at their
    exact names, built by `git hash-object -w`, `git mktree` and `git commit-tree` only. -> the commit."""
    entries = {}
    if parent:
        for e in plumbing(repo, "ls-tree", "-r", "-z", "--full-tree", parent).split(b"\0"):
            if e:
                meta, name = e.split(b"\t", 1)
                entries[name] = meta
    for name, text in files.items():
        key = os.fsencode(name)
        if text is None:
            del entries[key]
        else:
            entries[key] = b"100644 blob " + plumbing(repo, "hash-object", "-w", "--stdin", data=text.encode()).strip()

    def tree(items):  # {path below this folder: meta} -> the folder's tree id
        here, below = [], {}
        for name, meta in items.items():
            top, _, rest = name.partition(b"/")
            if rest:
                below.setdefault(top, {})[rest] = meta
            else:
                here.append(meta + b"\t" + name)
        here += [b"040000 tree " + tree(sub) + b"\t" + top for top, sub in below.items()]
        return plumbing(repo, "mktree", "-z", data=b"".join(e + b"\0" for e in here)).strip()
    return plumbing(repo, "commit-tree", tree(entries).decode(), *(["-p", parent] if parent else []), "-m", message).decode().strip()


def names_in(repo, commit):
    """The exact byte names a commit's tree holds (H10's control)."""
    return set(plumbing(repo, "ls-tree", "-r", "-z", "--name-only", commit).split(b"\0")) - {b""}


class Workflows(Tmp):
    """Workflow files are read as text (the standard library has no YAML reader) and held to what the road
    rests on."""

    def test_checks_asks_for_every_job_that_the_suite_was_dealt_to(self):
        """On a merge group check-fast leaves its tests to the suite's jobs (`suite_runs_these_tests`). A share that no
        job takes, or a red job that `checks` does not ask for, would then be missed by all of them."""
        text = workflow("checks.yml")
        jobs = jobs_of(text)
        step = {s[0].split("name:", 1)[-1].strip(): s for s in steps(text)}
        deal = step["One job of the suite"]
        self.assertIn("          GROUP: ${{ matrix.group }}/${{ strategy.job-total }}", deal)
        # more options may follow, but nothing that would hide the exit code
        self.assertRegex(run_of(deal), r'^python3 road/suite\.py run --tree \. --job "\$GROUP"[ \w=./-]*$')
        result = step["Did every needed job pass?"]
        self.assertRegex(run_of(result), r"^python3 road/decide\.py verdict --jobs fast,suite,fixed,web(?: --[ \w=,./-]*)?$")
        self.assertEqual(job_key(jobs["checks"], "needs"), "[tier, fast, suite, fixed, web]")
        self.assertEqual(job_key(jobs["checks"], "if"), "always()")  # skipped after a red job, it would hold nothing back
        for one in (deal, result):
            self.assertFalse([line for line in one if line.startswith("        if:")], one)  # a skipped step is a green job
            self.assertEqual(run_of(one).count("--job"), 1)  # of two, the last one counts
        self.assertNotIn("continue-on-error", text)  # GitHub calls such a job a success

    def test_every_job_of_a_divided_job_takes_a_share_of_its_own_and_all_shares_are_taken(self):
        """The suite, the fast checks and the web tests are each cut into `strategy.job-total` shares. GitHub counts every
        job of the matrix there, so the list of shares has to be all that makes jobs: 1 to N, each once. Another axis may
        stand beside it with one value, for that makes no job more. This judges the deal, not how a job ends."""
        for name in ("checks.yml", "soak-full-ci.yml"):
            jobs = load_workflow(workflow(name))["jobs"]
            divided = {job for job, given in jobs.items() if "strategy" in given or "job-total" in json.dumps(given)}
            self.assertEqual(divided, {"fast", "suite", "web"}, name)
            for job in sorted(divided):
                with self.subTest(file=name, job=job):
                    matrix = jobs[job]["strategy"]["matrix"]
                    self.assertIsInstance(matrix, dict, "a matrix that an expression makes cannot be counted here")
                    used = [found for step in jobs[job]["steps"] for value in (step.get("env") or {}).values()
                            for found in re.findall(r"^\$\{\{ matrix\.(\w+) \}\}/\$\{\{ strategy\.job-total \}\}$", value)]
                    self.assertEqual(len(used), 1, "one step takes one share, named by the matrix and its size")
                    self.assertFalse({"include", "exclude"} & set(matrix), "a job beside the list of shares, or one taken from it")
                    more = {axis: values for axis, values in matrix.items() if axis != used[0] and not (isinstance(values, list) and len(values) == 1)}
                    self.assertEqual(more, {}, "a second axis makes more jobs than there are shares")
                    shares = matrix[used[0]]
                    if isinstance(shares, list):
                        self.assertEqual(shares, [str(k) for k in range(1, len(shares) + 1)], "the shares are 1 to N, each once")
                    elif name == "checks.yml":  # the tier job's list, from which `checks` asks for each part's receipt
                        self.assertEqual(shares, f"${{{{ fromJSON(needs.tier.outputs.{job}_parts) }}}}")
                    else:                       # one of the soak's lists; their numbers are held where its shape is
                        self.assertRegex(shares, r"^\$\{\{ fromJSON\('[^']*'\)\[inputs\.jobs\] \}\}$")

    def test_what_a_change_needs_reaches_each_job_as_the_plan_said_it(self):
        """check-fast leaves its modules to the suite by GitHub's own event. Whether the suite runs is the tier job's word:
        were it told another event, or its answer changed on the way, no job would run these modules and none would be red."""
        jobs = load_workflow(workflow("checks.yml"))["jobs"]
        plan = [step for step in jobs["tier"]["steps"] if "run" in step]
        self.assertEqual([(step.get("name"), step.get("id"), step.get("env"), " ".join(step["run"].split())) for step in plan],
                         [("What this change needs", "plan", {"EVENT": "${{ github.event_name }}", "BASE": "${{ github.event_name == 'pull_request' "
                           "&& 'HEAD^1' || github.event.merge_group.base_sha || github.event.before }}"},
                           'python3 road/decide.py plan --event "$EVENT" --mode "$ROAD_MODE" --base "$BASE" --head HEAD --tree .')])
        flags = {"run_fast": "run_fast", "run_suite": "run_suite", "run_fixed": "run_fixed", "run_web": "run_fixed"}
        said = jobs["tier"]["outputs"]
        self.assertEqual({key: value for key, value in said.items() if key.startswith("run_")},
                         {key: f"${{{{ steps.plan.outputs.{flag} }}}}" for key, flag in flags.items()})
        self.assertEqual({job: (given.get("needs"), given.get("if")) for job, given in jobs.items() if job not in ("tier", "checks")},
                         {job: ("tier", f"needs.tier.outputs.run_{job} == 'true'") for job in ("fast", "suite", "fixed", "web")})

    def test_the_fast_checks_start_from_the_base_the_tier_starts_from(self):
        """The step of `fast` that finds its base, whole and in its place among the three checkouts, and what is made of its answer."""
        why = ("the tier and `fast` must compare with the same base, or `fast` leaves modules to a suite that does not run. To change this "
               "on purpose: give the tier's step `plan` the same BASE, show for a pull request, a merge group and a push that both "
               "still find one commit, and write the new words here in the same change")
        jobs = load_workflow(workflow("checks.yml"))["jobs"]
        plan, fast = next(step for step in jobs["tier"]["steps"] if step.get("id") == "plan"), jobs["fast"]["steps"]
        self.assertEqual([step for step in fast if step.get("id") == "fast_base"], [{
            "name": "Resolve the base of the fast checks", "id": "fast_base", "env": {"BASE": plan["env"]["BASE"]},
            "run": 'if ! git -C history rev-parse --quiet --verify --end-of-options "${BASE}^{commit}" > /dev/null; then\n  BASE=origin/main\nfi\n'
                   'printf \'sha=\' >> "$GITHUB_OUTPUT"\ngit -C history merge-base "$BASE" HEAD >> "$GITHUB_OUTPUT"\n'}], why)
        found = "${{ steps.fast_base.outputs.sha }}"
        self.assertEqual([step.get("id") or (step["with"].get("path"), step["with"].get("ref")) for step in fast
                          if step.get("id") == "fast_base" or step.get("uses", "").startswith("actions/checkout@")],
                         [("tree", None), ("history", None), "fast_base", ("base-tests", found)], why)
        self.assertEqual([step["env"].get("BASE_SHA") for step in fast if step.get("name") == "The fast checks"], [found], why)

    def test_no_job_or_step_has_a_key_that_could_hide_how_its_command_ended(self):
        """A step is green when its shell says 0. GitHub's own shell for `run` stops at the first red command; one that is
        named in the file (`shell`, `defaults`) may not, a step or job with a condition may not run at all, and a shell and
        its programs obey some variables. So these are the keys that a job and a step may have, and the variables a step may
        be given. A step before the job's own command could change what that command finds: beside it a job only installs the
        toolchain, with GitHub's own actions, on GitHub's runner. And the two verdicts are given what GitHub says of the jobs
        they need, not a text of the file. Who needs more says here why it hides no red."""
        told = {}
        installs = {"python -m pip install --quiet -r road/requirements.txt", "npm ci",
                    "python3 road/suite.py pull --tree ."}  # the one command we try again ourselves: a fetch by digest, before any test
        for name, variables in (("checks.yml", {"BASE", "BASE_SHA", "EVENT", "GROUP", "NEEDS", "PART"}),
                                ("soak-full-ci.yml", {"BASE_SHA", "GROUP", "PART", "PROCESSES", "RAW_NEEDS", "SOAK_LABEL"})):
            parsed = load_workflow(workflow(name))
            self.assertLessEqual(set(parsed), {"name", "on", "env", "permissions", "jobs"}, name)
            for job, given in parsed["jobs"].items():
                with self.subTest(file=name, job=job):
                    self.assertLessEqual(set(given), {"name", "needs", "if", "runs-on", "timeout-minutes", "permissions", "outputs", "strategy", "steps"})
                    self.assertLessEqual(set(given.get("strategy", {})), {"fail-fast", "max-parallel", "matrix"})
                    self.assertEqual(given["runs-on"], "ubuntu-latest")
                    for step in given["steps"]:
                        self.assertLessEqual(set(step), {"name", "id", "uses", "with", "env", "run", "working-directory", "timeout-minutes"},
                                             step.get("name", step.get("uses")))
                        self.assertLessEqual(set(step.get("env") or {}), variables, step.get("name", step.get("uses")))
                        told.update({(name, key): value for key, value in (step.get("env") or {}).items() if key.endswith("NEEDS")})
                        self.assertIn(step.get("uses", "actions/checkout@").split("@")[0], {"actions/checkout", "actions/setup-python", "actions/setup-node"})
                    own = [step.get("name") for step in given["steps"] if "run" in step and " ".join(step["run"].split()) not in installs]
                    self.assertEqual(len(own), 2 if job == "fast" else 1, own)  # `fast` finds its base first
        self.assertEqual(told, {("checks.yml", "NEEDS"): "${{ toJSON(needs) }}", ("soak-full-ci.yml", "RAW_NEEDS"): "${{ toJSON(needs) }}"})

    def test_runner_guest_admission_and_fixture_provisioning(self):
        callee = workflow("runner-guest-jobs.yml")
        triggers = callee.split("\non:\n", 1)[1].split("\n\n", 1)[0]
        self.assertEqual(re.findall(r"^  (\w+):", triggers, re.M), ["workflow_call"])
        self.assertIn("      installation_config_sha256:\n", triggers)
        self.assertNotIn("secrets:", triggers)
        jobs = re.split(r"^  ([a-z][\w-]*):\n", callee.split("\njobs:\n", 1)[1], flags=re.M)
        self.assertEqual(jobs[1::2], ["admission", "suite", "fixed"])
        admission, suite_job, fixed = jobs[2::2]
        self.assertIn("    runs-on: ubuntu-latest\n", admission)
        self.assertNotIn("      - uses:", admission)
        for job in (suite_job, fixed):
            self.assertIn("    needs: admission\n", job)
            self.assertIn("    runs-on: {group: platform-isolated, labels: platform-guest}\n", job)
            self.assertIn("      BRIDGE_CONFIG_SHA256: ${{ needs.admission.outputs.installation_config_sha256 }}", job)
        self.assertIn("        with: &checkout\n          ref: ${{ needs.admission.outputs.sha }}\n", suite_job)
        self.assertIn("        with: *checkout\n", fixed)
        self.assertEqual(callee.count("group: platform-isolated"), 2)

        provisioning = workflow("runner-fixture-provision.yml")
        self.assertEqual(provisioning.split('\n"on":\n', 1)[1].split("\n\n", 1)[0].splitlines(),
                         ["  push:", "    branches: [main]", "    paths:",
                          "      - .github/workflows/runner-fixture-provision.yml",
                          "      - 'road/runner/guest-fixture/**'"])
        self.assertEqual(re.findall(r"^    runs-on: (.+)$", provisioning, re.M), ["ubuntu-24.04-arm"])
        for guard in ("github.event_name == 'push'", "github.repository == 'librationhq/platform'",
                      "github.event.repository.private", "github.ref == 'refs/heads/main'", "github.ref_protected"):
            self.assertIn(guard, provisioning)
        self.assertIn("          ref: ${{ github.sha }}\n", provisioning)
        self.assertIn("            /road/runner/guest-fixture/\n", provisioning)
        self.assertIn("          persist-credentials: false\n", provisioning)
        self.assertIn('checksum=$(/usr/bin/sha256sum "$work/release/guest-fixture-arm64.tar.gz")', provisioning)
        self.assertIn('[[ "$bundle_sha" =~ ^[0-9a-f]{64}$ ]]', provisioning)
        self.assertIn('/usr/bin/cmp -s "$work/release/SHA256SUMS"', provisioning)
        self.assertIn("${{ steps.bundle.outputs.bundle_sha256 }}", provisioning)
        for text in (callee, provisioning):
            self.assertIn("\npermissions: {}\n", text)
        self.assertEqual(re.findall(r"^ +uses: (.+)$", callee, re.M),
                         [f"actions/checkout@{ACTIONS['actions/checkout']}"] * 2)
        self.assertEqual(re.findall(r"^ +uses: (.+)$", provisioning, re.M),
                         [f"actions/checkout@{ACTIONS['actions/checkout']}",
                          "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"])

        for witness in ("runner/test_watch_route.py", "runner/guest-fixture/provision/test_provision.py"):
            result = subprocess.run([sys.executable, os.path.join(HERE, witness)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_runner_product_guest_ext4_import(self):
        witness = os.path.join(HERE, "runner/guest-image/test_recipe.py")
        result = subprocess.run([sys.executable, witness,
                                 "ImageRecipeTests.test_filesystem_preflight_verifies_the_imported_utf8_path",
                                 "ImageRecipeTests.test_guest_archive_member_scope_and_single_volume_end",
                                 "ImageRecipeTests.test_hosted_linux_round_trips_a_utf8_guest_path_in_ext4"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        if sys.platform == "linux" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted":
            self.assertIn("Pass 5: Checking group summary information", result.stdout)

    def test_runner_product_guest_build_waits_for_exact_selection(self):
        text = workflow("runner-guest-image.yml")
        trigger = text.split('\n"on":\n', 1)[1].split("\n\n", 1)[0]
        self.assertEqual(trigger.splitlines(), ["  push:", "    branches: [main]", "    paths:",
                                                "      - road/runner/guest-image/selection.json"])
        self.assertEqual(re.findall(r"^permissions: (.+)$", text, re.M), ["{}"])
        jobs = text.split("\njobs:\n", 1)[1]
        self.assertEqual(re.findall(r"^  ([\w-]+):$", jobs, re.M), ["protected-arm64-image"])
        header = jobs.split("\n    steps:\n", 1)[0]
        self.assertIn("    if: ${{ github.event_name == 'push' && github.repository == 'librationhq/platform' && "
                      "github.event.repository.private && github.ref == 'refs/heads/main' && github.ref_protected }}",
                      header.splitlines())
        self.assertEqual(re.findall(r"^    runs-on: (.+)$", jobs, re.M), ["ubuntu-26.04-arm"])
        self.assertEqual(re.findall(r"^    permissions:\n((?:      [^\n]+\n)+)", jobs, re.M),
                         ["      contents: read\n"])
        self.assertIn("          ref: ${{ github.sha }}\n", jobs)
        self.assertIn("          persist-credentials: false\n", jobs)

    def test_every_action_is_named_by_a_commit_id(self):
        for name in ("road.yml", "checks.yml"):
            text = workflow(name)
            used = [line.split("uses:", 1)[1].strip() for line in text.split("\n") if re.match(r"\s*(- )?uses:", line)]
            self.assertTrue(used, name)
            for use in used:
                found = re.fullmatch(r"([\w./-]+)@([0-9a-f]{40})  # v\d+\.\d+\.\d+", use)
                self.assertTrue(found, f"{name}: {use}")
                self.assertEqual(ACTIONS.get(found.group(1)), found.group(2), f"{name}: {use}")
            self.assertEqual(len(used), text.count("uses:") - text.count("statuses:"), name)  # none was passed over

    def test_no_expression_is_written_into_a_script_and_the_workflows_own_token_is_none(self):
        expected = {
            "road.yml": 10 if road_has_merge_group() else 7,
            "checks.yml": 15,
        }
        for name, scripts in expected.items():
            text = workflow(name)
            runs = [run_of(step) for step in steps(text)]
            self.assertEqual(sum(1 for r in runs if r), scripts, name)
            self.assertEqual(sum(1 for r in runs if r), len(re.findall(r"^ +(?:- )?run:", text, re.M)), name)  # every script was read
            self.assertEqual([r for r in runs if "${{" in r], [], name)
            self.assertEqual(len(re.findall(r"^permissions: \{\}$", text, re.M)), 1, name)
            for script in runs:  # a shell variable is always inside double quotes
                self.assertNotIn("$", re.sub(r'"[^"]*"', "", script), script)

    def test_the_approval_job_of_road_yml_is_the_attack_jobs_twin_and_runs_no_code_of_the_change(self):
        """#959 & #435: the pins of road.yml: four jobs; the approval job has exactly the attack job's permissions and
        steps but its name and verb; it checks out main's road/ only, keeps no credential, fetches nothing of the head."""
        text = workflow("road.yml")
        has_mq = road_has_merge_group(text)
        found = jobs_of(text)
        self.assertEqual(list(found), ["tier", "attack", "approval", "road"])
        self.assertEqual({j: job_name(lines) for j, lines in found.items()}, {j: j for j in found})
        attack, approve = found["attack"], found["approval"]
        self.assertEqual(job_key(approve, "needs"), "tier")
        self.assertEqual(job_key(approve, "if"), "needs.tier.outputs.run_approval == 'true'")
        self.assertEqual(job_key(found["road"], "needs"), "[tier, attack, approval]")
        self.assertEqual(job_key(found["road"], "if"), "always()")
        self.assertEqual(job_block(approve, "permissions"), job_block(attack, "permissions"))
        self.assertEqual(job_block(approve, "permissions"), ["contents: read", "statuses: read"])
        self.assertEqual([job_block(lines, "permissions") for lines in (found["tier"], found["road"])],
                         [["contents: read", "pull-requests: read"], ["contents: read"]] if has_mq else [["contents: read"]] * 2)
        mine, theirs = steps("\n".join(approve)), steps("\n".join(attack))
        self.assertEqual(len(mine), len(theirs))
        self.assertEqual(mine[:3], theirs[:3])                      # main's programs, Python, the statuses: the same lines
        self.assertEqual(mine[3][1:3], ["        env:", "          APPROVAL: ${{ needs.tier.outputs.approval }}"])
        if has_mq:
            self.assertEqual(mine[3][3:6], theirs[3][4:7])          # the head, the author and the event as the attack job takes them
            self.assertEqual(" ".join(run_of(mine[3]).split()), 'python3 road/decide.py approval --approval "$APPROVAL" '
                             '--statuses "$RUNNER_TEMP/statuses.json" --head "$HEAD_SHA" --author "$AUTHOR" --event "$EVENT"')
        else:
            self.assertEqual(mine[3][3:5], theirs[3][4:6])          # the head and the author as the attack job takes them
            self.assertEqual(" ".join(run_of(mine[3]).split()), 'python3 road/decide.py approval --approval "$APPROVAL" '
                             '--statuses "$RUNNER_TEMP/statuses.json" --head "$HEAD_SHA" --author "$AUTHOR"')
        checkout = [step for step in mine if any("uses: actions/checkout@" in line for line in step)]
        self.assertEqual(len(checkout), 1)
        if has_mq:
            self.assertEqual([line.strip() for line in checkout[0][2:] if line.strip()],
                             ["with:", "ref: refs/heads/main", "sparse-checkout: road", "persist-credentials: false"])
            self.assertEqual([line.strip() for line in approve if re.search(r"\b(ref|repository|token|fetch-depth|filter):", line)],
                             ["ref: refs/heads/main"])
        else:
            self.assertEqual([line.strip() for line in checkout[0][2:] if line.strip()],
                             ["with:", "sparse-checkout: road", "persist-credentials: false"])
            self.assertFalse([line for line in approve if re.search(r"\b(ref|repository|token|fetch-depth|filter):", line)])
        self.assertNotIn("git fetch", "\n".join(approve))
        for key in ("approval", "run_approval"):
            self.assertIn(f"      {key}: ${{{{ steps.plan.outputs.{key} }}}}", found["tier"])
        verbs = re.findall(r"python3 road/decide\.py (\w+)", text)
        self.assertEqual(verbs, ["number", "group", "plan", "attack", "approval", "verdict"] if has_mq
                         else ["plan", "attack", "approval", "verdict"])
        self.assertIn("run: python3 road/decide.py verdict --jobs attack,approval", text)

    def test_no_other_workflow_makes_a_result_named_road_checks_attack_or_approval_or_sets_a_status(self):
        """The census of every workflow file: a job's id and its name (what GitHub names its result) may be `road`,
        `checks`, `attack` or `approval` in road.yml and checks.yml only; a name built at run time passes only when a
        written part of it holds a character none of those four holds; and no workflow's token may write a commit
        status (`attack` and `approval` are statuses), so every file names its permissions and none grants that.
        What it cannot see: a token from a secret that a workflow's own code uses, and a name or a permission that a
        file spells in a YAML form other than the plain one these files keep."""
        taken = {"road", "checks", "attack", "approval"}

        def census(text):
            """-> (the taken names it makes, the names built at run time that might read as one, [problems])."""
            made, unsure, problems = set(), [], []
            for job, lines in jobs_of(text).items():
                for word in {job, job_name(lines) or job}:
                    if "${{" in word:
                        if not set("".join(re.split(r"\$\{\{.*?\}\}", word))) - set("".join(taken)):
                            unsure.append(word)
                    elif word in taken:
                        made.add(word)
            for form in TAKEN_FORMS:  # the forms of YAML the walk above does not read (line B's census, f1)
                made |= {m.group("n") for m in re.finditer(form, text)}
            if not re.search(r"(?m)^permissions:", text):
                problems.append("no permissions of its own: the token gets the repository's default")
            if re.search(r"(?m)^\s*statuses:\s*write|write-all|^permissions:\s*write", text):
                problems.append("a token that may write a commit status")
            if re.search(r"(?m)^\s*checks:\s*write", text):  # a check run named like a required check (the attack, A2)
                problems.append("a token that may write a check run")
            return made, unsure, problems
        folder = os.path.join(ROOT, ".github", "workflows")
        files = sorted(n for n in os.listdir(folder) if n.endswith((".yml", ".yaml")))
        self.assertIn("road.yml", files); self.assertIn("checks.yml", files); self.assertGreater(len(files), 2)
        for name in files:
            with open(os.path.join(folder, name), encoding="utf-8") as fh:
                made, unsure, problems = census(fh.read())
            with self.subTest(workflow=name):
                self.assertEqual(made, {"road.yml": {"road", "attack", "approval"}, "checks.yml": {"checks"}}.get(name, set()))
                self.assertEqual((unsure, problems), ([], []))
        # the census sees what it is for
        head = "permissions: {}\njobs:\n"
        for bad, want in ((head + "  road:\n    runs-on: x\n", ({"road"}, [], [])),
                          (head + "  x:\n    name: approval\n", ({"approval"}, [], [])),
                          (head + "  x:\n    name: 'attack'\n", ({"attack"}, [], [])),
                          (head + "  x:\n    name: ${{ 'ro' }}ad\n", (set(), ["${{ 'ro' }}ad"], [])),
                          ("jobs:\n  x:\n    name: y\n", (set(), [], ["no permissions of its own: the token gets the repository's default"])),
                          ("permissions:\n  statuses: write\njobs:\n  x:\n    name: y\n",
                           (set(), [], ["a token that may write a commit status"])),
                          (head + "  x:\n    permissions: write-all\n", (set(), [], ["a token that may write a commit status"])),
                          (head + "  x:\n    permissions:\n      checks: write\n", (set(), [], ["a token that may write a check run"])),
                          ("permissions:\n  checks: write\njobs:\n  x:\n    name: y\n", (set(), [], ["a token that may write a check run"])),
                          (head + "  x:\n    permissions:\n      checks: read\n", (set(), [], [])),
                          # line B's forms: four blanks, a comment after the id or the name, a folded name, flow style
                          (head + "    road:\n        runs-on: x\n", ({"road"}, [], [])),
                          (head + "  road:   # the linter\n    runs-on: x\n", ({"road"}, [], [])),
                          (head + "  x:\n    name: road # the linter\n", ({"road"}, [], [])),
                          (head + "  x:\n    name: >-\n      road\n", ({"road"}, [], [])),
                          ("permissions: {}\njobs: {x: {name: checks, runs-on: y}}\n", ({"checks"}, [], [])),
                          ("permissions: {}\njobs: {attack: {runs-on: y}}\n", ({"attack"}, [], [])),
                          (head + "  x:\n    outputs:\n      approval: ${{ y }}\n", (set(), [], []))):
            self.assertEqual(census(bad), want, bad)

    def test_where_the_changes_code_runs_no_checkout_keeps_its_credentials(self):
        checkouts = [step for step in steps(workflow("checks.yml")) if any("uses: actions/checkout@" in line for line in step)]
        self.assertEqual(len(checkouts), 8)
        for step in checkouts:
            self.assertEqual([line.strip() for line in step].count("persist-credentials: false"), 1, step[0])
            refs = [line.strip() for line in step if re.match(r" +(ref|repository|token):", line)]
            self.assertEqual(refs, ["ref: ${{ steps.fast_base.outputs.sha }}"]
                             if step[0] == "      - name: The base's test source" else [], step[0])
        self.assertNotIn("github.token", workflow("checks.yml")); self.assertNotIn("GH_TOKEN", workflow("checks.yml"))

    def test_the_triggers_are_what_the_road_says_and_no_others(self):
        # read through the one parse the harness reads (#1114, H7; W51): a trigger written after a blank line is read,
        # and a duplicated or quoted second `on` is refused (the reader's own test, TheReader)
        triggers = lambda text: load_workflow(text)["on"]  # noqa: E731
        self.assertEqual(triggers("name: x\non:\n  pull_request:\n\n  # a comment\n  push:\n\npermissions: {}\n"),
                         {"pull_request": None, "push": None})
        # an edit of the pull request's title or description starts `road` again: the maker's way to have it judge
        # again after the verdict (the agents may not re-run a job); `checks` keeps GitHub's default types
        has_mq = road_has_merge_group()
        expected_road = {"pull_request_target": {"types": ["opened", "synchronize", "reopened", "edited"], "branches": ["main"]}}
        if has_mq:
            expected_road["merge_group"] = None
        self.assertEqual(triggers(workflow("road.yml")), expected_road)
        self.assertNotIn("types:", workflow("checks.yml"))
        self.assertEqual(triggers(workflow("checks.yml")), {"pull_request": {"branches": ["main"]}, "merge_group": None,
                                                            "push": {"branches": ["main"]}})
        for name in ("road.yml", "checks.yml"):
            text = workflow(name)
            self.assertEqual(len(re.findall(r"^on:$", text, re.M)), 1, name)
            forbid = "pull_request_target" if name == "checks.yml" else ("push:" if has_mq else "merge_group")
            for word in ("EXPERIMENT", "reform/", forbid):
                self.assertNotIn(word, "\n".join(l for l in text.split("\n") if not l.lstrip().startswith("#")), name)
        with open(os.path.join(HERE, "decide.py"), encoding="utf-8") as fh:
            self.assertNotIn("EXPERIMENT", fh.read())

    def test_the_table_of_road_yml_is_exactly_its_keys(self):
        """#1114 (H7; W50): each key road.yml holds, at each level, is in ROAD_TABLE with who reads it, and the table
        names no key the file lacks: an edit that adds a key fails until the table says who reads it."""
        exactly_its_keys(workflow("road.yml"))
        for who in {w for keys in ROAD_TABLE.values() for w in keys.values()} - {H}:  # each named pin exists
            self.assertTrue(hasattr(Workflows, who.split("pin: ", 1)[1]), who)

    def test_the_workflows_hand_the_programs_what_the_cures_need(self):
        road_text = workflow("road.yml")
        has_mq = road_has_merge_group(road_text)
        road = {step[0].split("name:", 1)[-1].strip(): step for step in steps(road_text)}
        checks = {step[0].split("name:", 1)[-1].strip(): step for step in steps(workflow("checks.yml"))}
        # trust at main's tip: under pull_request_target the checkout IS main's tip, and the base is that checkout
        if has_mq:
            self.assertEqual(run_of(road["What this change needs"]),
                             'python3 road/decide.py plan --event "$EVENT" --for road --base "$BASE_SHA" --head "$CHANGE_SHA" --bound-head "$BOUND_HEAD" --trust-at HEAD')
            self.assertIn("          BASE_SHA: ${{ github.event.merge_group.base_sha || 'HEAD' }}", road["What this change needs"])
            self.assertIn("          BASE_SHA: ${{ github.event.merge_group.base_sha }}",
                          road["The change's commits and main's tip, as objects (nothing of them is checked out)"])
            self.assertIn('git fetch --no-tags --filter=blob:none origin +refs/heads/main:refs/remotes/origin/main "$CHANGE_SHA"',
                          run_of(road["The change's commits and main's tip, as objects (nothing of them is checked out)"]))
        else:
            self.assertEqual(run_of(road["What this change needs"]),
                             'python3 road/decide.py plan --event pull_request_target --base HEAD --head "$HEAD_SHA"')
        self.assertIn("--base \"$BASE\" --head HEAD --tree .", run_of(checks["What this change needs"]))
        self.assertIn("          BASE: ${{ github.event_name == 'pull_request' && 'HEAD^1' || github.event.merge_group.base_sha "
                      "|| github.event.before }}", checks["What this change needs"])
        for line in ("          fetch-depth: 0", "          filter: blob:none"):  # trust needs main's whole history, by names
            self.assertIn(line, road["Main's programs and main's history, names only"])
            self.assertIn(line, checks["This commit's road/, its test files, and the history by names only"])
        # the author reaches the attack job through the environment, quoted
        if has_mq:
            self.assertIn("          AUTHOR: ${{ needs.tier.outputs.author }}", road["Has the attack passed?"])
            self.assertIn("      author: ${{ steps.group.outputs.author || github.event.pull_request.user.login }}", road_text)
        else:
            self.assertIn("          AUTHOR: ${{ github.event.pull_request.user.login }}", road["Has the attack passed?"])
        self.assertIn('--head "$HEAD_SHA" --author "$AUTHOR"', run_of(road["Has the attack passed?"]))
        # the tier job of checks.yml holds road/ and the test files tier.py reads, and no walled path
        tier_step = checks["This commit's road/, its test files, and the history by names only"]
        self.assertEqual(block(tier_step, "sparse-checkout"), ["/road/", "/packages/*/tests/**/*.py", "/web/src/**/*.test.*"] + WALLS_OUT)
        self.assertIn("          sparse-checkout-cone-mode: false", tier_step)

    def test_one_sparse_list_the_scripts_and_the_four_jobs_that_run_the_changes_code(self):
        listed = the_sparse_list()
        self.assertEqual(listed, ["/*"] + WALLS_OUT)
        all_steps = steps(workflow("checks.yml"))
        checkouts = [step for step in all_steps if any("uses: actions/checkout@" in line for line in step)]
        blocks = [block(step, "sparse-checkout") for step in all_steps]
        whole = [b for b in blocks if b and b[0] == "/*"]
        self.assertEqual(whole, [listed] * 4)
        self.assertEqual(sum(1 for b in blocks if b), 8)  # every checkout in checks.yml uses non-cone sparse-checkout
        self.assertEqual(len(checkouts), 8)
        for step in checkouts:
            # No single-line cone-mode `sparse-checkout: <dir>` anywhere in checks.yml
            for line in step:
                self.assertIsNone(re.match(r"^\s*sparse-checkout:\s*(?!\|)\S", line), (step[0], line))
            patterns = block(step, "sparse-checkout")
            self.assertTrue(patterns, step[0])
            self.assertIn("sparse-checkout-cone-mode: false", [line.strip() for line in step], step[0])
            for exclusion in WALLS_OUT:
                self.assertIn(exclusion, patterns, (step[0], exclusion))
        named = {step[0].split("name:", 1)[-1].strip(): step for step in checkouts}
        self.assertEqual(block(named["Its history, names only"], "sparse-checkout"), ["/road/"] + WALLS_OUT)
        checks_job_checkouts = [step for step in steps("\n".join(jobs_of(workflow("checks.yml"))["checks"]))
                                if any("uses: actions/checkout@" in line for line in step)]
        self.assertEqual(len(checks_job_checkouts), 1)
        self.assertEqual(block(checks_job_checkouts[0], "sparse-checkout"), ["/road/"] + WALLS_OUT)

    def test_suite_job_uses_two_workers_and_unconditional_npm_ci_without_cache(self):
        text = workflow("checks.yml")
        self.assertNotIn("actions/cache", text)
        self.assertIn("no cache.", text)
        self.assertIn("24 jobs", text)
        self.assertIn("two processes each", text)
        suite_lines = jobs_of(text)["suite"]
        self.assertIn("    name: suite ${{ matrix.group }} of 24", suite_lines)
        self.assertIn("        group: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]", suite_lines)
        suite_steps = {step[0].split("name:", 1)[-1].strip(): step for step in steps("\n".join(suite_lines))}
        self.assertNotIn("Does this job need the console syntax toolchain?", suite_steps)
        npm_step = suite_steps["Install the console syntax toolchain"]
        self.assertFalse(any(line.strip().startswith("if:") for line in npm_step), npm_step)
        self.assertEqual(run_of(npm_step), "npm ci")
        run_step = suite_steps["One job of the suite"]
        # the command itself is held by test_checks_asks_for_every_job_that_the_suite_was_dealt_to
        said = re.findall(r"(?<= )-[^ =]*", run_of(run_step))
        self.assertEqual(len(said), len(set(said)), said)  # of two, the last one counts
        # With these every test of the share runs or the job is red. argparse also takes the beginning of a name, and
        # `--help` ends in 0 without a test: a new option is named here, in full.
        self.assertLessEqual(set(said), {"--tree", "--job", "--workers", "--receipt-dir", "--fail-early"})
        self.assertEqual(re.findall(r"--workers[ =]*(\S*)", run_of(run_step)), ["2"])
        self.assertIn("Two processes in each job", "\n".join(suite_lines))

    def test_the_fast_job_is_a_matrix_whose_every_part_must_answer(self):
        """checks.yml takes its parts from the tier job's list; the soak has no tier job and always runs the most."""
        every = f"[{', '.join(str(k) for k in range(1, decide.PARTS + 1))}]"
        for name, before, parts in (("checks.yml", "", "${{ fromJSON(needs.tier.outputs.fast_parts) }}"),
                                    ("soak-full-ci.yml", " --force-road-tests", every)):
            with self.subTest(name):
                text = workflow(name)
                jobs = load_workflow(text)["jobs"] if name == "checks.yml" else None
                lines = jobs_of(text)["fast"]
                self.assertEqual(job_block(lines, "strategy"), ["fail-fast: false", "matrix:", f"part: {parts}"])
                self.assertEqual(job_name(lines), "fast ${{ matrix.part }} of ${{ strategy.job-total }}")
                self.assertEqual(job_block(lines, "outputs"),
                                 [f"part_{k}: ${{{{ steps.part.outputs.part_{k} }}}}" for k in range(1, decide.PARTS + 1)])
                step = [s for s in steps("\n".join(lines)) if s[0].strip() == "- name: The fast checks"]
                self.assertEqual(len(step), 1)
                self.assertIn("        id: part", step[0])
                self.assertIn("          PART: ${{ matrix.part }}/${{ strategy.job-total }}", step[0])
                self.assertEqual(" ".join(run_of(step[0]).split()), 'python3 tree/road/check-fast --history history --base "$BASE_SHA" --base-tests base-tests'
                                 f'{before} --part "$PART" --receipt "$GITHUB_OUTPUT"')
                self.assertNotIn("continue-on-error", text)
                if jobs:
                    self.assertEqual(jobs["tier"]["outputs"]["fast_parts"], "${{ steps.plan.outputs.fast_parts }}")
                    self.assertEqual((jobs["fast"]["needs"], jobs["fast"]["if"]), ("tier", "needs.tier.outputs.run_fast == 'true'"))
                    self.assertEqual(jobs["checks"]["needs"], ["tier", "fast", "suite", "fixed", "web"])
                    self.assertEqual(jobs["checks"]["steps"][-1]["run"], "python3 road/decide.py verdict --jobs fast,suite,fixed,web --parts fast,web")
                else:
                    self.assertIn(f'"fast_parts": "{every}", "web_parts": "[1, 2]"}},', text)
                    self.assertIn('"verdict", "--jobs", "fast,suite,fixed,web", "--parts", "fast,web"]', text)

    def the_web_run(self, text, needed="true", **ends):
        """The road from the tier job to the verdict in the workflow `text`, by its own lines: the matrix, each part's script,
        the receipts and the last step's script are run, with GitHub's part played here. `ends`: how a part ends that does
        not pass, by its place in the matrix (part_1="failure"). -> (exit code, what the verdict says, the shards vitest ran)."""
        parsed = load_workflow(text)["jobs"]
        plan = dict(run_fast="false", run_suite="false", run_fixed=needed)
        given = {k: plan.get(v[len("${{ steps.plan.outputs."):-len(" }}")], "") if v.startswith("${{") else v
                 for k, v in parsed.get("tier", {"outputs": {"web_parts": "[1, 2]"}})["outputs"].items()}
        web, tree, log = parsed["web"], os.path.join(self.dir, "tree"), put(self.dir, "shards")
        if not os.path.isdir(tree):
            os.makedirs(tree); git(tree, "init", "-q"); commit(tree, "a console", **{"web/a.test.tsx": "1\n"})
        put(self.dir, "bin/npx", '#!/bin/sh\necho "$*" >> "$SHARDS"\nexit "$ENDS"\n')
        put(self.dir, "bin/python3", f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
        for tool in ("npx", "python3"):
            os.chmod(os.path.join(self.dir, "bin", tool), 0o755)
        env = dict(own_env(), PATH=os.path.join(self.dir, "bin") + os.pathsep + os.environ["PATH"], SHARDS=log)
        env.pop("GITHUB_STEP_SUMMARY", None)
        parts = web["strategy"]["matrix"]["part"]
        if isinstance(parts, str):
            self.assertEqual(parts, "${{ fromJSON(needs.tier.outputs.web_parts) }}")
            parts = json.loads(given["web_parts"])
        step, words, left = web["steps"][-1], [], {}
        self.assertEqual(step["env"], {"PART": "${{ matrix.part }}/${{ strategy.job-total }}"})
        flag = re.fullmatch(r"needs\.tier\.outputs\.(\w+) == 'true'", web["if"]) if "tier" in parsed else None
        self.assertEqual(bool(flag), "tier" in parsed, web["if"])
        if not flag or given[flag[1]] == "true":
            for place, part in enumerate(parts, 1):
                word, out = ends.get(f"part_{place}", "success"), put(self.dir, "out")
                if word in ("success", "failure"):               # a part that is cut off or never starts runs no line to its end
                    done = subprocess.run(["bash", "-e", "-c", step["run"]], cwd=os.path.join(tree, step["working-directory"]), capture_output=True, text=True,
                                          env=dict(env, PART=f"{part}/{len(parts)}", GITHUB_OUTPUT=out, ENDS=str(int(word == "failure"))))
                    word = "failure" if done.returncode else "success"
                words.append(word)
                with open(out, encoding="utf-8") as fh:
                    wrote = dict(line.rstrip("\n").split("=", 1) for line in fh)
                for key, value in web["outputs"].items():
                    if wrote.get(value[len("${{ steps.part.outputs."):-len(" }}")]):
                        left[key] = wrote[value[len("${{ steps.part.outputs."):-len(" }}")]]
        result = next((w for w in ("failure", "cancelled", "skipped") if w in words), "success" if words else "skipped")
        ran = {"tier": {"result": "success", "outputs": given}, "web": {"result": result, "outputs": left}}
        for job in ("fast", "suite", "fixed"):
            asked = "tier" not in parsed or given.get("run_" + job) != "false"
            ran[job] = {"result": "success" if asked else "skipped", "outputs": {}}
        if "tier" not in parsed:                                 # the soak asks for the fast checks' receipts as well
            ran["fast"]["outputs"] = {f"part_{k}": f"{k}/{decide.PARTS} {'0' * 16}" for k in range(1, decide.PARTS + 1)}
        last = parsed["checks" if "tier" in parsed else "soak"]
        needs = json.dumps({job: ran[job] for job in last["needs"]})
        done = subprocess.run(["bash", "-e", "-c", last["steps"][-1]["run"]], cwd=ROOT, capture_output=True, text=True,
                              env=dict(env, NEEDS=needs, RAW_NEEDS=needs))
        with open(log, encoding="utf-8") as fh:
            return done.returncode, done.stdout + done.stderr, fh.read().splitlines()

    def test_the_consoles_witnesses_run_in_two_halves_and_no_half_can_fail_or_go_missing_unseen(self):
        both = ["vitest run --shard=1/2", "vitest run --shard=2/2"]
        for name in ("checks.yml", "soak-full-ci.yml"):
            text, asked = workflow(name), name == "checks.yml"
            run = lambda new=text, **more: self.the_web_run(new, **more)  # noqa: E731
            with self.subTest(f"{name}: both halves pass"):
                code, said, shards = run()
                self.assertEqual((code, shards), (0, both), said)
                self.assertIn("- web: needed: success", said); self.assertIn("- fixed: needed: success", said)
            for part in ("part_1", "part_2"):
                for word in ("failure", "cancelled", "skipped"):
                    with self.subTest(f"{name}: {part}: {word}"):
                        code, said, _ = run(**{part: word})
                        self.assertEqual(code, 1, said); self.assertIn(f"- web: needed: {word}   \\x3c- this fails", said)
            parts = 'web_parts: "[1, 2]"' if asked else "part: [1, 2]\n"
            self.assertEqual(text.count(parts), 1)
            matrix = "part: ${{ fromJSON(needs.tier.outputs.web_parts) }}\n" if asked else parts
            with self.subTest(f"{name}: a half is not in the matrix"):
                code, said, shards = run(text.replace(matrix, "part: [1]\n"))
                self.assertEqual((code, len(shards)), (1, 1), said); self.assertIn("cut in 1 parts where the tier job asked for 2", said)
            with self.subTest(f"{name}: two halves of one number"):
                code, said, shards = run(text.replace(matrix, "part: [1, 1]\n"))
                self.assertEqual((code, shards), (1, both[:1] * 2), said); self.assertIn("no receipt of part 2 of 2", said)
            if asked:
                with self.subTest(f"{name}: two halves of one number in the tier's list"):
                    code, said, _ = run(text.replace(parts, parts.replace("2", "1")))
                    self.assertEqual(code, 1, said); self.assertIn("no list of its parts, 1 to N", said)
                with self.subTest(f"{name}: neither job is needed"):
                    code, said, shards = run(needed="false")
                    self.assertEqual((code, shards), (0, []), said); self.assertIn("- web: not needed for this change (skipped)", said)
                with self.subTest(f"{name}: the plan's answer is missing"):
                    code, said, shards = run(needed="")
                    self.assertEqual((code, shards), (1, []), said); self.assertIn("- web: needed: skipped   \\x3c- this fails", said)
            for job in ("fixed", "web"):
                with self.subTest(f"{name}: nobody waits for {job}"):
                    whole = "fast, suite, fixed, web]"
                    self.assertEqual(text.count(whole), 1)
                    code, said, _ = run(text.replace(whole, whole.replace(f", {job}", "")))
                    self.assertEqual(code, 1, said); self.assertIn(f"- {job}: needed: None   \\x3c- this fails", said)

    def test_the_console_and_the_oracles_rows_are_one_job_each_in_the_gate_and_in_the_soak(self):
        """Beyond who starts them, and where the list of the parts stands, the jobs of the two files are the same. The console's
        job has the suite's own checkout and Node; no step of either is skipped, or red without its job being red."""
        gate, soak = (load_workflow(workflow(name))["jobs"] for name in ("checks.yml", "soak-full-ci.yml"))
        for job in ("fixed", "web"):
            here, there = ({k: v for k, v in jobs[job].items() if k not in ("needs", "if", "strategy")} for jobs in (gate, soak))
            self.assertEqual(here, there)
            self.assertEqual(set(here) - {"outputs"}, {"name", "runs-on", "timeout-minutes", "permissions", "steps"})
            self.assertEqual((gate[job]["needs"], gate[job]["if"]), ("tier", f"needs.tier.outputs.run_{job} == 'true'"))
            for step in here["steps"]:
                self.assertLessEqual(set(step), {"uses", "with", "name", "id", "env", "run", "working-directory"})
        self.assertNotIn("strategy", gate["fixed"])
        self.assertEqual([[step["run"] for step in gate[job]["steps"] if "run" in step] for job in ("fixed", "web")], [
            ["python -m pip install --quiet -r road/requirements.txt", "python3 road/suite.py pull --tree .", "python3 road/suite.py fixed --tree ."],
            ["npm ci", 'npx vitest run --shard="$PART"\n'
                       'echo "part_${PART%/*}=$PART $(git rev-parse --short=16 HEAD:web)" >> "$GITHUB_OUTPUT"\n']])
        self.assertEqual(gate["web"]["strategy"], {**soak["web"]["strategy"], "matrix": {"part": "${{ fromJSON(needs.tier.outputs.web_parts) }}"}})
        self.assertEqual(soak["web"]["strategy"]["matrix"], {"part": [str(k) for k in json.loads(gate["tier"]["outputs"]["web_parts"])]})
        self.assertEqual(gate["tier"]["outputs"]["run_web"], gate["tier"]["outputs"]["run_fixed"])
        own = lambda job, action: [s for s in gate[job]["steps"] if s.get("uses", "").startswith(action + "@")]  # noqa: E731
        for action in ("actions/checkout", "actions/setup-node"):
            self.assertEqual((len(own("web", action)), own("web", action)), (1, own("suite", action)))

    def test_the_tier_counts_by_the_event_and_the_mode_the_fast_checks_see(self):
        """What the fast checks run turns on two names in their environment, GITHUB_EVENT_NAME (GitHub's own, the same in every
        job) and ROAD_MODE (the file's one line). The tier's `plan` step has both, and nothing gives a job others."""
        text = workflow("checks.yml")
        parsed = load_workflow(text)
        self.assertEqual(parsed["env"], {"ROAD_MODE": "QUEUE"})
        self.assertNotIn("GITHUB_EVENT_NAME", text)
        self.assertEqual(len(re.findall(r"(?m)^ *ROAD_MODE:", text)), 1)
        for job in ("tier", "fast"):
            self.assertNotIn("env", parsed["jobs"][job])
        plan = next(s for s in parsed["jobs"]["tier"]["steps"] if s.get("id") == "plan")
        self.assertEqual(plan["env"]["EVENT"], "${{ github.event_name }}")
        self.assertIn('--event "$EVENT" --mode "$ROAD_MODE"', plan["run"])

    def test_soak_full_ci_workflow_is_a_dispatch_on_a_branch_walled_and_pinned(self):
        """Started by hand alone, on main or any other branch, never on a tag; it may read the repository and nothing more,
        names no secret, and makes no result a rule of main reads."""
        text = workflow("soak-full-ci.yml")
        parsed = load_workflow(text)
        self.assertEqual(list(parsed["on"]), ["workflow_dispatch"])
        self.assertEqual(parsed["permissions"], {})
        self.assertNotIn("statuses:", text)
        self.assertNotIn("checks:", text)
        self.assertNotIn("secrets.", text)
        self.assertNotIn("actions/cache", text)
        found = jobs_of(text)
        self.assertEqual(list(found), ["fast", "suite", "fixed", "web", "soak"])
        # read from the parsed file: a job whose id is in quotes counts too, and no name can be one that main requires
        self.assertEqual({job_id: job.get("name") for job_id, job in parsed["jobs"].items()},
                         {"fast": "fast ${{ matrix.part }} of ${{ strategy.job-total }}", "suite": "suite ${{ matrix.group }} of ${{ strategy.job-total }}", "fixed": "fixed", "web": "web ${{ matrix.part }} of ${{ strategy.job-total }}", "soak": "soak"})
        # every other checkout takes the commit the soak was started on, so a branch's numbers are the branch's
        self.assertEqual([(job_id, step.get("name"), key.lower(), value) for job_id, job in parsed["jobs"].items()
                          for step in job["steps"] for key, value in (step.get("with") or {}).items()
                          if key.lower() in ("ref", "repository", "token")],
                         [("fast", "The base's test source", "ref", "${{ steps.fast_base.outputs.sha }}")])
        guard = "github.event_name == 'workflow_dispatch' && startsWith(github.ref, 'refs/heads/')"
        for job_id, lines in found.items():
            self.assertEqual(job_block(lines, "permissions"), ["contents: read"], job_id)
            expected_if = f"always() && {guard}" if job_id == "soak" else guard
            self.assertEqual(job_key(lines, "if"), expected_if, job_id)
        self.assertEqual(job_key(found["soak"], "needs"), "[fast, suite, fixed, web]")
        used = [line.split("uses:", 1)[1].strip() for line in text.split("\n") if re.match(r"\s*(- )?uses:", line)]
        self.assertTrue(used)
        for use in used:
            match = re.fullmatch(r"([\w./-]+)@([0-9a-f]{40})  # v\d+\.\d+\.\d+", use)
            self.assertTrue(match, use)
            self.assertEqual(ACTIONS.get(match.group(1)), match.group(2), use)
        checkouts = [step for step in steps(text) if any("uses: actions/checkout@" in line for line in step)]
        self.assertEqual(len(checkouts), 7)
        for step in checkouts:
            patterns = block(step, "sparse-checkout")
            self.assertTrue(patterns, step[0])
            self.assertIn("sparse-checkout-cone-mode: false", [line.strip() for line in step], step[0])
            self.assertIn("persist-credentials: false", [line.strip() for line in step], step[0])
            for exclusion in WALLS_OUT:
                self.assertIn(exclusion, patterns, (step[0], exclusion))
        runs = [run_of(step) for step in steps(text)]
        self.assertEqual([r for r in runs if "${{" in r], [])

    def test_a_soak_deals_the_whole_suite_in_the_shape_it_is_asked_for_and_in_the_gates_own_when_it_is_not_asked(self):
        """The shape comes from two fixed lists and never from free text. For every number of jobs on offer the jobs are
        1 to that number, so no part of the suite is left out, and the shape nobody chose is checks.yml's."""
        parsed, gate = (load_workflow(workflow(name))["jobs"]["suite"] for name in ("soak-full-ci.yml", "checks.yml"))
        inputs = load_workflow(workflow("soak-full-ci.yml"))["on"]["workflow_dispatch"]["inputs"]
        self.assertEqual({name: (given["type"], given.get("options")) for name, given in inputs.items()},
                         {"soak_label": ("string", None), "jobs": ("choice", ["12", "16", "20", "24", "32"]),
                          "processes": ("choice", ["2", "3", "4"])})
        table = re.fullmatch(r"\$\{\{ fromJSON\('([^']*)'\)\[inputs\.jobs\] \}\}", parsed["strategy"]["matrix"]["group"])
        self.assertTrue(table, parsed["strategy"])
        self.assertEqual(json.loads(table.group(1)), {n: list(range(1, int(n) + 1)) for n in inputs["jobs"]["options"]})
        self.assertEqual(list(parsed["strategy"]["matrix"]), ["group"])
        ran, at_the_gate = ({step.get("name"): step for step in job["steps"]}["One job of the suite"] for job in (parsed, gate))
        self.assertEqual(ran["env"], {"GROUP": "${{ matrix.group }}/${{ strategy.job-total }}", "PROCESSES": "${{ inputs.processes }}"})
        self.assertEqual(ran["run"], 'python3 road/suite.py run --tree . --job "$GROUP" --workers "$PROCESSES"')
        self.assertEqual((str(len(gate["strategy"]["matrix"]["group"])), re.findall(r"--workers[ =]*(\S*)", at_the_gate["run"])),
                         (inputs["jobs"]["default"], [inputs["processes"]["default"]]))
        # Beyond the shape the two jobs are one job: a step that is skipped or a failure let through would leave tests out
        # and stay green, in the gate as in the soak. The gate may end sooner: `fail-fast`, and options behind the command.
        shape = ("name", "if", "needs", "strategy", "steps")
        self.assertEqual({k: v for k, v in parsed.items() if k not in shape}, {k: v for k, v in gate.items() if k not in shape})
        self.assertEqual(parsed["strategy"]["fail-fast"], "false")
        self.assertEqual(parsed["steps"][:-1], gate["steps"][:-1])
        self.assertEqual({**ran, "env": {"GROUP": ran["env"]["GROUP"]}, "run": at_the_gate["run"]}, at_the_gate)
        whole = load_workflow(workflow("soak-full-ci.yml"))
        self.assertEqual(list(whole), ["name", "on", "permissions", "jobs"])
        self.assertIn('"verdict", "--jobs", "fast,suite,fixed,web", "--parts", "fast,web"]', whole["jobs"]["soak"]["steps"][-1]["run"])

    def test_the_fast_job_checks_out_only_eligible_test_sources_at_its_exact_base(self):
        named = {step[0].split("name:", 1)[-1].strip(): step for step in steps(workflow("checks.yml"))}
        resolver = named["Resolve the base of the fast checks"]
        snapshot = named["The base's test source"]
        check = named["The fast checks"]
        order = list(named)
        self.assertLess(order.index("Its history, names only"), order.index("Resolve the base of the fast checks"))
        self.assertLess(order.index("Resolve the base of the fast checks"), order.index("The base's test source"))
        self.assertLess(order.index("The base's test source"), order.index("Install toolchain"))
        self.assertIn('git -C history merge-base "$BASE" HEAD >> "$GITHUB_OUTPUT"', run_of(resolver))
        self.assertIn("          BASE_SHA: ${{ steps.fast_base.outputs.sha }}", check)
        self.assertIn('--base "$BASE_SHA" --base-tests base-tests', run_of(check))
        patterns = block(snapshot, "sparse-checkout")
        self.assertEqual(patterns, ["/packages/spine/tests/test*.py", "!/packages/spine/tests/test*.py/"]
                         + WALLS_OUT + ["!*[Dd][Oo][Ss][Ss][Ii][Ee][Rr]*"])
        allowed = ["packages/spine/tests/testReceipt.py", "packages/spine/tests/test_receipt.py"]
        omitted = ["packages/spine/tests/test_dossier.py", "packages/spine/tests/test_DOSSIER.py",
                   "packages/spine/tests/test_nested.py/other.py", "packages/spine/tests/helper.py",
                   "packages/spine/tests/.env.example", "packages/elsewhere/tests/test_one.py", "sheets/note.md"]
        self.assertEqual(kept_by_git(os.path.join(self.dir, "base-sparse"), patterns, allowed + omitted), set(allowed))

    def test_the_list_leaves_out_exactly_the_walled_names(self):
        """Git's own sparse code, twenty names in exact letter case: out of the work tree exactly when
        the path map classes the name WALL-FOUNDER (one of his folder names BELOW the root is no wall, and stays
        in). And what the tier job's list keeps."""
        walled = ["sheets/a.md", "sheets/deep/b.txt", "exchange/founder-lane/q.md", "exchange/sealed-lane/x/y.md",
                  "evidence/MY_DOSSIER_2.md", "a/b/DOSSIER/c.txt", "crucible/ANSWERS_1.md", "crucible/ANSWERS/deep/x",
                  ".env", "web/.env.local", ".envrc", "infra/.env-prod/key"]
        plain = ["web/src/sheets/a.ts", "sheets.md", "exchange/other-lane/x.md", "crucible/boot.sh", "docs/env.md",
                 "web/env.local", "evals/x.env", "road/tier.py"]
        m = tier.load_map()
        his = lambda name: tier.classify(name, m)[0] == "WALL-FOUNDER"  # noqa: E731
        self.assertEqual((len(walled + plain), [n for n in walled if not his(n)], [n for n in plain if his(n)]), (20, [], []))
        self.assertEqual(kept_by_git(os.path.join(self.dir, "a"), the_sparse_list(), walled + plain), set(plain))
        tier_list = block([s for s in steps(workflow("checks.yml")) if "its test files" in s[0]][0], "sparse-checkout")
        names = ["road/tier.py", "road/x/y.toml", "packages/spine/tests/test_a.py", "packages/spine/tests/deep/conftest.py",
                 "web/src/ReportPage.test.tsx", "web/src/console/a.test.ts",
                 "packages/spine/tests/golden/big.json", "packages/spine/walk.py", "web/src/main.tsx", "README.md", "evals/run_evals.py",
                 "packages/spine/tests/.env.py", "packages/spine/tests/test_DOSSIER.py", "web/src/.env.test.ts", "sheets/a.test.md"]
        self.assertEqual(kept_by_git(os.path.join(self.dir, "b"), tier_list, names), set(names[:6]))
        found = tier.read_tests(os.path.join(self.dir, "b"), tier.load_map())  # what tier.py walks is what was kept
        self.assertEqual(sorted(found), sorted(names[2:6]))

    def test_the_clone_script_leaves_a_walled_file_out_and_a_plain_file_in(self):
        origin, script = os.path.join(self.dir, "origin"), os.path.join(HERE, "clone-for-agents")
        for name in ("README.md", "road/requirements.txt", "sheets/a.md", "web/.env.local", "x/THE_DOSSIER.md"):
            put(origin, name, f"the words of {name}\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "one")
        git(origin, "config", "uploadpack.allowFilter", "true")
        first = os.path.join(self.dir, "first")
        git(self.dir, "clone", "-q", "file://" + origin, first)
        run = lambda cwd, *args: subprocess.run(["sh", script, *args], cwd=cwd, capture_output=True, text=True,  # noqa: E731
                                                env=own_env())
        made = os.path.join(self.dir, "made")
        done = run(first, made)                                    # from inside any clone: the same origin address
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        files = lambda top: sorted(os.path.relpath(os.path.join(d, n), top) for d, _s, ns in os.walk(top)  # noqa: E731
                                   if ".git" not in d.split(os.sep) for n in ns)
        self.assertEqual(files(made), ["README.md", "road/requirements.txt"])
        self.assertEqual(git(made, "config", "--get", "remote.origin.url"), "file://" + origin)
        self.assertEqual(git(made, "status", "--porcelain"), "")   # on the default branch, nothing reads as changed
        self.assertEqual(git(made, "symbolic-ref", "--short", "HEAD"), "main")
        with open(os.path.join(made, ".git", "info", "sparse-checkout"), encoding="utf-8") as fh:
            self.assertEqual(fh.read().split("\n"), the_sparse_list() + [""])
        self.assertEqual(git(made, "config", "--get", "core.sparseCheckoutCone"), "false")
        absent = [l[1:] for l in git(made, "rev-list", "--objects", "--missing=print", "HEAD").split("\n") if l.startswith("?")]
        walled = [git(origin, "rev-parse", "HEAD:" + n) for n in ("sheets/a.md", "web/.env.local", "x/THE_DOSSIER.md")]
        self.assertEqual(sorted(absent), sorted(walled))           # their contents were not downloaded by this clone
        self.assertNotEqual(subprocess.run(["git", "-C", made, "config", "--get", "remote.origin.pushurl"],
                                           capture_output=True, env=own_env()).returncode, 0)  # pushing is left as it is
        for line in ("  python3.14 -m venv .venv", "  .venv/bin/pip install -r road/requirements.txt", "  (cd web && npm ci)",
                     '  PATH="$PWD/.venv/bin:$PATH" road/check-fast'):
            self.assertIn(line, done.stdout.split("\n"))
        put(made, ".venv/x", "the toolchain\n")
        self.assertEqual(git(made, "status", "--porcelain"), "")   # the toolchain's folder is never part of a change
        again = run(first, made)                                   # an existing folder is refused, and not touched
        self.assertEqual(again.returncode, 1); self.assertIn("exists already", again.stderr)
        self.assertEqual(files(made), [".venv/x", "README.md", "road/requirements.txt"])
        here = os.path.join(self.dir, "here")                      # the second form, in a clone made with --no-checkout
        git(self.dir, "clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + origin, here)
        self.assertEqual(run(here, "--here").returncode, 0)
        self.assertEqual(files(here), ["README.md", "road/requirements.txt"])
        self.assertEqual(run(here, "--here").returncode, 1)        # a clone that has a checkout is refused
        for bad in ((), ("--help",), ("a", "b"), ("--here", "x")):
            self.assertEqual(run(first, *bad).returncode, 1, bad)
        self.assertEqual(sorted(os.listdir(self.dir)), ["first", "here", "made", "origin"])

    def test_a_first_clone_on_a_new_machine_gets_the_script_as_its_header_says(self):
        """The script's header gives the one command; it is taken from the header and run as written."""
        with open(os.path.join(HERE, "clone-for-agents"), encoding="utf-8") as fh:
            script = fh.read()
        header = " ".join(line[1:].strip() for line in script.split("\n") if line.startswith("#"))
        command = "git show origin/HEAD:road/clone-for-agents > ../clone-for-agents"
        self.assertIn(f"`{command}`", header)
        self.assertIn("`sh ../clone-for-agents --here`", header)
        origin, new = os.path.join(self.dir, "origin"), os.path.join(self.dir, "machine", "new")
        put(origin, "road/clone-for-agents", script); put(origin, "README.md", "plain\n"); put(origin, "sheets/a.md", "his\n")
        git(origin, "init", "-q", "-b", "main"); git(origin, "add", "-A"); git(origin, "commit", "-qm", "one")
        git(origin, "config", "uploadpack.allowFilter", "true")
        os.makedirs(os.path.dirname(new))
        git(self.dir, "clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + origin, new)
        for line in (command, "sh ../clone-for-agents --here"):
            done = subprocess.run(["sh", "-c", line], cwd=new, capture_output=True, text=True, env=own_env())
            self.assertEqual(done.returncode, 0, line + ": " + done.stderr)
        with open(os.path.join(self.dir, "machine", "clone-for-agents"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), script)                    # the script itself, byte for byte
        self.assertEqual(sorted(n for n in os.listdir(new) if n != ".git"), ["README.md", "road"])  # and no walled folder

    def test_the_clone_script_test_passes_under_a_session_that_forbids_lazy_fetches(self):
        """A session may run the fast checks with GIT_NO_LAZY_FETCH set (so that no git command of its own fetches
        a walled file). The test above makes its own partial clone; run as a process of its own with the variable
        set in the surrounding environment, it must pass all the same."""
        done = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__),
                               "Workflows.test_the_clone_script_leaves_a_walled_file_out_and_a_plain_file_in"],
                              capture_output=True, text=True, env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
        self.assertEqual(done.returncode, 0, done.stderr[-1500:])
        self.assertIn("Ran 1 test", done.stderr)
        self.assertNotIn("GIT_NO_LAZY_FETCH", own_env())
        os.environ["GIT_NO_LAZY_FETCH"] = "1"   # and the helper drops it whatever its value
        self.addCleanup(os.environ.pop, "GIT_NO_LAZY_FETCH", None)
        self.assertNotIn("GIT_NO_LAZY_FETCH", own_env())

    def test_the_toolchains_pins_have_one_home(self):
        with open(os.path.join(ROOT, "packages", "spine", "pyproject.toml"), "rb") as fh:
            project = tomllib.load(fh)["project"]
        declared = set(project["dependencies"] + project["optional-dependencies"]["test"])
        self.assertTrue(declared)
        with open(os.path.join(HERE, "requirements.txt"), encoding="utf-8") as fh:
            pins = set(re.findall(r"^(\S+==\S+)\s", fh.read(), re.M))
        self.assertLessEqual(declared, pins)
        text = workflow("checks.yml")
        installs = [run_of(step) for step in steps(text) if step[0].strip() == "- name: Install toolchain"]
        self.assertEqual(installs, ["python -m pip install --quiet -r road/requirements.txt"] * 3)
        fast_install = [step for step in steps(text) if step[0].strip() == "- name: Install toolchain"][0]
        self.assertIn("        working-directory: tree", fast_install)  # the fast job's tree is in a folder of that name
        for name in ("road.yml", "checks.yml"):
            self.assertNotIn("==", "\n".join(l for l in workflow(name).split("\n")
                                               if "github.event_name ==" not in l and "outputs.run_" not in l), name)
            self.assertNotIn("pip install", workflow("road.yml"))


IDENTITIES = {  # the three modes of road/attack_identity.toml and road/approval_identity.toml: (attack's, approval's)
    "named": ('creator = "reviewer-bot"\nunbound_allowed = false\n', 'creator = "approver-bot"\nunbound_allowed = false\n'),
    "unbound": ('creator = ""\nunbound_allowed = true\n',) * 2,
    "closed": ('creator = ""\nunbound_allowed = false\n',) * 2}


def through(text, run, event_name, event):
    """The harness `run` (a RoadRun) on road.yml read as `text`."""
    read = workflow
    with patch.object(sys.modules[__name__], "workflow", lambda name: text if name == "road.yml" else read(name)):
        return run.road(event_name, event)


class RoadRun(Tmp):
    """#1114 (rule 2): road.yml's own steps, run as GitHub runs them against a fictional pull request into main, each job
    in a clone of a fictional `file://` origin whose main holds the road's programs (road_copy's, with a reviewer and an
    approver named). The file is read through `closed` (one tree: a key outside ROAD_TABLE, a held value changed, a `run:`
    holding `${{`, or an expression outside the grammar is refused before anything runs), and an event that is not a key
    of its `on:` is refused before any step. A checkout that keeps its credentials (the tier's) is a `blob:none` clone with
    the whole history, which may fetch by id later; any other is a clone at depth 1 of main alone, whose remote is then
    made unreachable (made once for each tip of main, and copied for each job).
    Each `run:` step is written to a file in RUNNER_TEMP and run as `bash -e <file>`, GitHub's command
    for a step that names no shell, in an environment of STEP_ENV and the step's own `env:` alone (a fresh, empty HOME).
    A `gh` of the test's own, first on PATH, serves fixtures, records every call and refuses every write. setup-python
    is a no-op: steps run under the test's python3. Not modelled: the Python version, `sparse-checkout` (the work tree
    is whole), `fetch-depth: 0` beyond "the whole history", GitHub's expression functions beyond `expression`'s."""
    N = 7

    def setUp(self):
        super().setUp()
        self.work = os.path.join(self.dir, "work")
        os.makedirs(self.work); git(self.work, "init", "-q", "-b", "main")
        self.start = commit(self.work, "the start", **{"README.md": "a\n", "packages/spine/x.py": "1\n", "evals/run_evals.py": "1\n"})
        road = road_copy(os.path.join(self.dir, "copy"), self.start)
        put(road, "attack_identity.toml", IDENTITIES["named"][0])
        put(road, "approval_identity.toml", IDENTITIES["named"][1])
        shutil.copytree(road, os.path.join(self.work, "road"))
        commit(self.work, "the road (#1)")
        self.base = commit(self.work, "main moves after the cut (#2)", **{"docs/a.md": "a\n"})
        self.served, self.bin = os.path.join(self.dir, "served"), os.path.join(self.dir, "bin")
        os.makedirs(self.served); put(self.bin, "gh", f"#!{sys.executable}\n" + FAKE_GH)
        os.chmod(os.path.join(self.bin, "gh"), 0o755)
        self.overlay = {}       # {path: text} written over each job's checkout once it is made (an identity mode, a program)
        self.after_step = None  # f(job, step index, checkout), called after each `run:` step that ran
        self.fresh = {}         # {main's tip: a clone at depth 1 of it that no step has touched}: each job gets a copy

    def pull(self, parent=None, files=None):
        """A pull request's head, cut from `parent` (main's first commit with the road): kept where GitHub keeps it,
        at refs/pull/N/head, which a clone does not fetch."""
        git(self.work, "checkout", "-q", "--detach", parent or git(self.work, "rev-parse", "main~1"))
        head = commit(self.work, "the change", **(files or {"packages/spine/x.py": "2\n", "evals/run_evals.py": "2\n"}))
        git(self.work, "checkout", "-q", "main"); git(self.work, "update-ref", f"refs/pull/{self.N}/head", head)
        return head

    def serve(self, sha, login="the-maker", statuses=(), **record):
        """GitHub's record of pull request N, its head `sha` (a key of `record` replaces its own; None leaves it out),
        and commits' statuses."""
        pull = {"number": self.N, "state": "open", "draft": False, "base": {"ref": "main"}, "head": {"sha": sha},
                "user": {"login": login}, **record}
        put(self.served, f"pulls-{self.N}.json", json.dumps({k: v for k, v in pull.items() if v is not None}))
        for sha, listed in dict(statuses).items():
            put(self.served, f"commits-{sha}-statuses.json", json.dumps(listed))

    def pr(self, head, login="the-maker"):
        """GitHub's pull_request_target event of pull request N at `head`: `base.sha` is the cut, where it left main."""
        found = subprocess.run(["git", "-C", self.work, "merge-base", "refs/heads/main", head], capture_output=True, text=True)
        return {"pull_request": {"number": self.N, "head": {"sha": head}, "user": {"login": login},
                                 "base": {"ref": "main", "sha": found.stdout.strip()}}}

    def plumbed(self, parent, files, message="the change", ref=None):
        """A commit built by plumbing alone (H10), on `parent`; ref: a ref it is put at (e.g. refs/heads/main), with the
        work tree detached first so that no work-tree command ever reads it."""
        made = plumb(self.work, parent, files, message)
        if ref:
            git(self.work, "checkout", "-q", "--detach"); git(self.work, "update-ref", ref, made)
        return made

    def road(self, event_name, event):
        """road.yml as written: the tier job, attack and approval where their `if:` asks (and the tier succeeded), and the
        road job (`if: always()`, held), whose NEEDS is GitHub's `toJSON(needs)` of the three. -> SimpleNamespace(jobs={id:
        (result, outputs, summary, log)}, refs={id: its checkout's ref}, calls=[gh calls], raw={id: [each step's
        $GITHUB_OUTPUT, as bytes]}, here={id: its checkout}, after={id: (`git for-each-ref`, `git ls-files -s`) in its
        checkout after the job})."""
        tree = closed(workflow("road.yml"))
        if event_name not in (tree.get("on") or {}):
            raise AssertionError(f"the harness runs no event outside road.yml's `on:`: {event_name!r} is not one of "
                                 f"{sorted(tree.get('on') or {})}")
        found = tree["jobs"]
        origin = os.path.join(tempfile.mkdtemp(dir=self.dir), "origin.git")
        git(self.dir, "clone", "-q", "--mirror", self.work, origin)
        git(origin, "config", "uploadpack.allowFilter", "true"); git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        tip = git(origin, "rev-parse", "refs/heads/main")
        log = put(self.dir, "gh-calls.log")
        ctx = {"github": {"event_name": event_name, "event": event, "repository": "o/r", "token": "fictional-token"}, "needs": {}}
        ran, refs, raw, here_of = {}, {}, {}, {}
        own = (event.get("merge_group") or {}).get("head_sha") if event_name == "merge_group" else None

        def overlaid(here):
            for rel, text in self.overlay.items():
                put(here, rel, text)
            return here

        def checkout(name, step):
            keeps = (step.get("with") or {}).get("persist-credentials") != "false"
            ref = refs[name] = text_of((step.get("with") or {}).get("ref") or "", ctx)
            here = os.path.join(tempfile.mkdtemp(dir=self.dir), "clone")
            again = not keeps and ref == "refs/heads/main"  # the attack, approval and road jobs' own: made once a tip
            if again and tip in self.fresh:
                shutil.copytree(self.fresh[tip], here, symlinks=True)
                return overlaid(here)
            if keeps and not ref and not own:  # pull_request_target: whole history, without contents; may fetch by id later
                git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + origin, here)
                target = tip
            elif keeps:  # explicit ref (e.g. refs/heads/main or SHA): models actions/checkout@v4 without pre-populating origin/main
                git(self.dir, "init", "-q", here); git(here, "remote", "add", "origin", "file://" + origin)
                git(here, "config", "--unset-all", "remote.origin.fetch")
                git(here, "fetch", "-q", "--no-tags", "--filter=blob:none", "origin", ref or own)
                target = "FETCH_HEAD"
            elif not ref and not own:  # main's tip alone, and nothing more can be fetched
                git(self.dir, "clone", "-q", "--no-checkout", "--depth", "1", "--single-branch", "--branch", "main",
                    "file://" + origin, here)
                target = tip
            else:  # that ref/id alone, at depth 1, as actions/checkout fetches a ref it is given
                git(self.dir, "init", "-q", here); git(here, "remote", "add", "origin", "file://" + origin)
                git(here, "config", "--unset-all", "remote.origin.fetch")
                git(here, "config", "maintenance.auto", "false")  # a fetch leaves it at work, and this clone is copied below
                git(here, "fetch", "-q", "--no-tags", "--depth", "1", "origin", ref or own)
                target = "FETCH_HEAD"
            git(here, "checkout", "-q", "--detach", target)
            if not keeps:
                git(here, "remote", "set-url", "origin", "file://" + os.path.join(self.dir, "no-origin-here.git"))
            if again:
                self.fresh[tip] = shutil.copytree(here, os.path.join(tempfile.mkdtemp(dir=self.dir), "fresh"), symlinks=True)
            return overlaid(here)

        def job(name):
            # a job starts in an empty folder of the run, as GitHub's in its empty workspace; its checkout replaces it
            here, said, out_log, result, ctx["steps"] = tempfile.mkdtemp(dir=self.dir), [], [], "success", {}
            temp, raw[name] = tempfile.mkdtemp(dir=self.dir), []
            for n, f in enumerate(found[name]["steps"]):
                if "if" in f and not evaluate(f["if"], ctx):
                    continue
                if f.get("uses", "").startswith("actions/checkout@"):
                    try:
                        here = here_of[name] = checkout(name, f)
                    except subprocess.CalledProcessError as e:
                        out_log.append(f"the checkout failed: {e.stderr}")
                        result = "failure"
                        break
                    continue
                if "uses" in f:  # setup-python: this machine's python3 stands for the runner's (not modelled)
                    continue
                out, summary = put(temp, "out"), put(temp, "summary")
                given = {k: text_of(v, ctx, k) for k, v in (f.get("env") or {}).items()}
                env = {"PATH": step_path(self.bin), "HOME": tempfile.mkdtemp(dir=self.dir), "RUNNER_TEMP": temp,
                       "GITHUB_OUTPUT": out, "GITHUB_STEP_SUMMARY": summary, "LANG": "C.UTF-8",
                       "FAKE_GH_DIR": self.served, "FAKE_GH_LOG": log, **given}
                assert set(env) - set(given) == set(STEP_ENV), sorted(env)
                done = subprocess.run([shutil.which("bash"), "-e", put(temp, "step.sh", f["run"])], cwd=here, env=env,
                                      capture_output=True, text=True, errors="replace")
                with open(out, "rb") as fh:
                    raw[name].append(fh.read())
                ctx["steps"][f.get("id", "")] = {"outputs": dict(l.split("=", 1) for l in raw[name][-1].decode().splitlines() if "=" in l)}
                with open(summary, encoding="utf-8", errors="replace") as fh:
                    said.append(fh.read())
                out_log.append(done.stdout + done.stderr)
                if self.after_step:
                    self.after_step(name, n, here)
                if done.returncode:
                    result = "failure"
                    break
            outputs = {k: text_of(v, ctx, k) for k, v in (found[name].get("outputs") or {}).items()}
            ran[name] = (result, outputs, "".join(said), "".join(out_log))
        job("tier")
        ctx["needs"] = {"tier": {"result": ran["tier"][0], "outputs": ran["tier"][1]}}
        for name in ("attack", "approval"):
            if ran["tier"][0] == "success" and evaluate(found[name]["if"], ctx):
                job(name)
            ctx["needs"][name] = {"result": ran[name][0] if name in ran else "skipped", "outputs": {}}
        job("road")  # `if: always()`, which `closed` holds
        with open(log, encoding="utf-8") as fh:
            calls = [json.loads(l) if l.startswith("[") else l.strip() for l in fh]
        after = {j: (git(h, "for-each-ref"), git(h, "ls-files", "-s")) for j, h in here_of.items()}
        return types.SimpleNamespace(jobs=ran, refs=refs, calls=calls, raw=raw, here=here_of, after=after)


REFUSED = "refused"
# Every scalar style the two workflow files use, and those beside them, with YAML's value written out by hand (YAML
# 1.2.2; no YAML parser is installed in this project's Pythons). A row the reader reads gives YAML's value; a row whose
# YAML value differs from what this reader would give, or which YAML refuses, or which is outside the constructs the two
# files use (H1), is refused, naming its line.
SCALARS = (  # (style, text, the value the reader gives, or REFUSED; YAML's own value, or None where YAML refuses)
    ("plain", "run: echo a#b # said\n", "echo a#b", "echo a#b"),
    ("plain", "run: git fetch origin +refs/heads/main:refs/remotes/origin/main\n", *["git fetch origin +refs/heads/main:"
                                                                                     "refs/remotes/origin/main"] * 2),
    ("plain", "if: github.event_name == 'merge_group'\n", *["github.event_name == 'merge_group'"] * 2),
    ("plain", "run: echo note: a\n", REFUSED, None),
    ("plain", "run: @a\n", REFUSED, None),
    ("flow", "needs: [tier, attack]\n", ["tier", "attack"], ["tier", "attack"]),
    ("flow", "needs: [tier, ]\n", REFUSED, ["tier"]),
    ("plain", "steps:\n  - # said\n", REFUSED, [None]),
    ("'", "run: 'it''s # not said'\n", REFUSED, "it's # not said"),
    ('"', 'python-version: "3.12"\n', "3.12", "3.12"),
    ('"', 'run: "a\\"b\\\\c"\n', REFUSED, 'a"b\\c'),
    ('"', 'run: "exit 0\\n:"\n', REFUSED, "exit 0\n:"),
    ('"', 'run: "a\\tb"\n', REFUSED, "a\tb"),
    ('"', 'run: "\\x41"\n', REFUSED, "A"),
    ("|", "run: |\n  a\n\n  b\n  # c\nk: v\n", "a\n\nb\n# c\n", "a\n\nb\n# c\n"),
    ("|", "run: |\n  a\n    b\nk: v\n", "a\n  b\n", "a\n  b\n"),
    ("|", "run: |\n  a\n  \nk: v\n", "a\n", "a\n"),
    ("|", "run: |\n    a\n  b\n", REFUSED, None),
    ("|", "run: |\n  a\n # c\n", REFUSED, "a\n"),
    ("|", "run: |\n  a\n   \nk: v\n", REFUSED, "a\n \n"),
    (">", "run: >\n  a  \n  b\n  c\n", "a   b c\n", "a   b c\n"),
    (">", "run: >\n  a\n    b\n  c\n", REFUSED, "a\n  b\nc\n"),
    (">", "run: >\n  a\n\n  b\n", REFUSED, "a\nb\n"),
    (">", "run: >\n    a\n  b\n", REFUSED, None),
    (">-", "run: >-\n  a\n  b\n", REFUSED, "a b"),
    ("|-", "run: |-\n  a\n  b\n", REFUSED, "a\nb"),
    ("|+", "run: |+\n  a\n\n", REFUSED, "a\n\n"),
    ("|2", "run: |2\n    a\n", REFUSED, "  a\n"),
    ("> #", "run: > # said\n  a\n", REFUSED, "a\n"),
)
PLAN_RUN_PR = '        run: python3 road/decide.py plan --event pull_request_target --base HEAD --head "$HEAD_SHA"\n'
PLAN_CMD_PR = 'python3 road/decide.py plan --event pull_request_target --base HEAD --head "$HEAD_SHA"'
PLAN_RUN_MQ = '        run: python3 road/decide.py plan --event "$EVENT" --for road --base "$BASE_SHA" --head "$CHANGE_SHA" --bound-head "$BOUND_HEAD" --trust-at HEAD\n'
PLAN_CMD_MQ = 'python3 road/decide.py plan --event "$EVENT" --for road --base "$BASE_SHA" --head "$CHANGE_SHA" --bound-head "$BOUND_HEAD" --trust-at HEAD'
PLAN_RUN = PLAN_RUN_MQ if ROAD_IS_MQ else PLAN_RUN_PR
PLAN_CMD = PLAN_CMD_MQ if ROAD_IS_MQ else PLAN_CMD_PR
VERDICT_RUN = "        run: python3 road/decide.py verdict --jobs attack,approval\n"
VERDICT_CMD = "python3 road/decide.py verdict --jobs attack,approval"
# Every way a shell can swallow a failing command, as a step's script around it (CMD), with what GitHub's `bash -e {0}`
# gives when CMD fails. `wait` without an operand returns 0 whatever its jobs gave; it is there so that the background
# command has finished (and written its outputs) before the step ends.
SWALLOWS = (("a pipe after it", 'CMD | cat >> "$RUNNER_TEMP/said.txt"', "success"),  # `cat`: in bash's own folder
            ("|| with a right side that succeeds", "CMD || true", "success"),
            ("; and a command that succeeds, at the end", "CMD; true", "failure"),
            ("a subshell ( ... ) || true", "( CMD ) || true", "success"),
            ("set +e before it", "set +e\nCMD\necho done", "success"),
            ("a background &", "CMD &\nwait", "success"),
            ("exit 0 on a later line", "CMD\nexit 0", "failure"))
NEXT_JOB = {"tier": "\n  attack:\n", "attack": "\n  approval:\n", "approval": "\n  road:\n"}


def edited(text, step_run, script):
    """road.yml with one step's `run:` replaced by `script` as a literal block (CMD in it stands for the step's command)."""
    assert text.count(step_run) == 1, step_run
    cmd = PLAN_CMD if step_run == PLAN_RUN else VERDICT_CMD
    return text.replace(step_run, "        run: |\n" + "".join(" " * 10 + l + "\n" for l in script.replace("CMD", cmd).split("\n")))


def with_step(text, job, name, script):
    """road.yml with a step `name` running `script` (a literal block) added: last in `job`, or, in the road job, just
    before its verdict step (so that it runs whatever the verdict says)."""
    step = f"      - name: {name}\n        run: |\n" + "".join(" " * 10 + l + "\n" for l in script.split("\n"))
    at = "      - name: Did every needed job pass?\n" if job == "road" else NEXT_JOB[job]
    assert text.count(at) == 1, at
    return text.replace(at, (step + at) if job == "road" else ("\n" + step.rstrip("\n") + at))


def as_github(script, cmd="false"):
    """What GitHub gives a step that names no shell: the script (CMD a command, failing by default) written to a file
    and run as `bash -e {0}`, here, outside the harness. -> "success" or "failure"."""
    d = tempfile.mkdtemp()
    try:
        path = put(d, "step.sh", script.replace("CMD", cmd) + "\n")
        done = subprocess.run(["bash", "-e", path], cwd=d, capture_output=True, env=dict(own_env(), RUNNER_TEMP=d))
        return "success" if done.returncode == 0 else "failure"
    finally:
        shutil.rmtree(d, True)


class TheReader(Tmp):
    """#1114 (rule 2): the closed reader of road.yml and checks.yml, the table of road.yml's keys and the expression
    grammar, read without running a step."""

    def test_W41_each_scalar_style_reads_as_yaml_reads_it_or_is_refused_naming_its_line(self):
        self.assertEqual(len(SCALARS), 29)
        for style, text, reader, yaml in SCALARS:
            with self.subTest(style=style, text=text):
                if reader is REFUSED:
                    with self.assertRaises(AssertionError) as caught:
                        load_workflow(text)
                    self.assertIn("the workflow reader refuses line ", str(caught.exception))
                else:
                    self.assertEqual(reader, yaml)                             # a row that reads gives YAML's value
                    self.assertEqual(load_workflow(text)[text.split(":")[0]], reader)

    def test_W41_every_construct_the_two_workflow_files_use_is_a_row_that_reads(self):
        """A style used in road.yml or checks.yml (a block header, a quote, a flow sequence) that no row above reads fails
        here, until a row says what YAML gives for it; and both files are read whole."""
        read = {style for style, _, reader, _ in SCALARS if reader is not REFUSED}
        for name in ("road.yml", "checks.yml"):
            load_workflow(workflow(name))
            for n, line in enumerate(workflow(name).split("\n"), 1):
                if line.lstrip().startswith("#"):
                    continue
                used = re.findall(r":\s+([|>]\S*)\s*(?:#.*)?$", line) + re.findall(r":\s+(['\"])", line)
                used += ["flow"] * bool(re.search(r":\s+\[", line))
                for style in used:
                    with self.subTest(file=name, line=n):
                        self.assertIn(style, read, line)

    def test_W41_the_reader_refuses_what_it_does_not_read_naming_the_line(self):
        good = "name: x\non:\n  push:\npermissions: {}\njobs:\n  a:\n    needs: [b]\n    steps:\n      - run: >\n          echo\n          one\n"
        self.assertEqual(load_workflow(good), {"name": "x", "on": {"push": None}, "permissions": {},
                                               "jobs": {"a": {"needs": ["b"], "steps": [{"run": "echo one\n"}]}}})
        for bad, said in ((good.replace("permissions: {}\n", 'permissions: {}\n"on":\n  merge_group:\n'), "a duplicated key 'on'"),
                          (good + "on:\n  pull_request:\n", "a duplicated key 'on'"),
                          (good.replace("  push:", "\tpush:"), "a tab in indentation"),
                          (good.replace("name: x", "name: &x x"), "an anchor"),
                          (good.replace("name: x", "name: *x"), "an alias"),
                          (good.replace("name: x", "name: !x x"), "a tag"),
                          (good.replace("    steps:", "    <<: {}\n    steps:"), "a merge key"),
                          (good.replace("permissions: {}", "permissions: {contents: write}"), "a flow mapping that is not empty"),
                          (good.replace("[b]", "[b, [c]]"), "nested flow"),
                          (good.replace("[b]", "[b, {}]"), "nested flow"),
                          ("---\n" + good, "a document marker"),
                          (good.replace("\n", "\r\n"), "a carriage return"),
                          (good.replace("name: x", "name: 'x'"), "a single-quoted scalar"),
                          (good.replace("[b]", "['b']"), "a quoted scalar in a flow sequence"),
                          (good.replace("name: x", 'name: "x\\\\y"'), "a backslash in a double-quoted scalar"),
                          (good.replace("run: >", "run: >-"), "a block scalar header"),
                          (good.replace("run: >", "run: |-"), "a block scalar header"),
                          (good.replace("run: >", "run: |+"), "a block scalar header"),
                          (good.replace("run: >", "run: |2"), "a block scalar header"),
                          (good.replace("          one", "            one"), "a more-indented line"),
                          (good.replace("name: x", "name: x: y"), "a `: ` in it"),
                          (good.replace("name: x", "name: ''"), "a single-quoted scalar"),
                          (good + "just words\n", "a line the reader does not read"),
                          (good.replace("  a:\n", "  a:\n     x: 1\n    y: 2\n"), "an indentation the reader does not read")):
            with self.subTest(said=said, bad=bad):
                with self.assertRaises(AssertionError) as caught:
                    load_workflow(bad)
                self.assertIn(said, str(caught.exception)); self.assertIn("line ", str(caught.exception))

    def test_W41_the_three_shell_rows_a_shell_named_by_a_step_a_job_or_the_workflow_is_refused_before_anything_runs(self):
        """The harness runs GitHub's command for a step that names no shell; a shell named anywhere is a key it does not
        read, refused by `closed` (and so by RoadRun.road) before anything runs. (W40's last three rows.)"""
        text = workflow("road.yml")
        for where, old, new in (("a step", "        id: plan\n", "        id: plan\n        shell: bash\n"),
                                ("a job", "  tier:\n", "  tier:\n    defaults:\n      run:\n        shell: bash\n"),
                                ("the workflow", "\njobs:\n", "\ndefaults:\n  run:\n    shell: bash\njobs:\n")):
            with self.subTest(where=where):
                self.assertEqual(text.count(old), 1)
                with self.assertRaises(AssertionError) as caught:
                    closed(text.replace(old, new))
                self.assertIn("a key the harness does not read", str(caught.exception))
                self.assertIn("shell" if where == "a step" else "defaults", str(caught.exception))

    def test_W42_a_run_that_holds_an_expression_is_refused_naming_the_step(self):
        text = workflow("road.yml")
        closed(text)                                                            # the control: today's file is read
        with self.assertRaises(AssertionError) as caught:
            closed(text.replace(VERDICT_RUN, "        run: echo ${{ github.token }}\n"))
        self.assertIn("a `run:` holds an expression", str(caught.exception))
        self.assertIn("jobs.road.steps[2] (Did every needed job pass?)", str(caught.exception))

    def test_W43_an_expression_outside_the_grammar_is_refused(self):
        text = workflow("road.yml")
        closed(text)                                                            # the control
        attack_if = "    if: needs.tier.outputs.run_attack == 'true'\n"
        head = ("          HEAD_SHA: ${{ needs.tier.outputs.head }}\n" if road_has_merge_group(text)
                else "          HEAD_SHA: ${{ github.event.pull_request.head.sha }}\n")
        for old, new in ((attack_if, "    if: needs.tier.outputs.run_attack == 'true' || needs.tier.outputs.attack == 'true'\n"),
                         (attack_if, "    if: needs.tier.outputs.run_attack == 'true' && needs.tier.outputs.attack == 'true'\n"),
                         (attack_if, "    if: needs.tier.outputs.run_attack != 'false'\n"),
                         (attack_if, "    if: success()\n"),
                         (attack_if, "    if: contains(needs.tier.outputs.run_attack, 'true')\n"),
                         (head, "          HEAD_SHA: ${{ github.event.pull_request.head.sha || github.sha }}\n"),
                         (head, "          HEAD_SHA: ${{ format('{0}', github.event.pull_request.head.sha) }}\n"),
                         (head, "          HEAD_SHA: ${{ toJSON(needs) }}\n"),
                         (head, "          HEAD_SHA: ${{ github.sha }}\n"),
                         ("          NEEDS: ${{ toJSON(needs) }}\n", "          NEEDS: ${{ toJSON(github) }}\n")):
            with self.subTest(new=new):
                self.assertGreaterEqual(text.count(old), 1, old)
                with self.assertRaises(AssertionError) as caught:
                    closed(text.replace(old, new, 1))
                self.assertIn("an expression outside the harness's grammar", str(caught.exception))
        ctx = {"needs": {"tier": {"outputs": {"run_attack": "true"}}}}
        self.assertEqual([evaluate(e, ctx) for e in ("needs.tier.outputs.run_attack == 'TRUE'", "needs.tier.outputs.run_attack == 'false'",
                                                     "needs.tier.outputs.run_attack", "needs.tier.outputs.none")], [True, False, "true", ""])

    def test_W50_the_table_is_exactly_todays_keys_one_key_more_or_less_fails(self):
        text = workflow("road.yml")
        has_mq = road_has_merge_group(text)
        exactly_its_keys(text)                                                  # the control: today's file passes
        for level, keys in ROAD_TABLE.items():
            for k in keys:
                with self.subTest(less=(level, k)), patch.dict(ROAD_TABLE, {level: {x: w for x, w in keys.items() if x != k}}):
                    self.assertRaises(AssertionError, exactly_its_keys, text)
        extras = (("jobs.*", "continue-on-error"), ("jobs.*.steps.*", "shell"), ("", "defaults"),
                  ("on", "push" if has_mq else "merge_group"),
                  ("jobs.*.steps.*.with", "repository" if has_mq else "ref"),
                  ("jobs.*.steps.*.env", "SHELLOPTS" if has_mq else "BASE_SHA"))
        for level, k in extras:
            with self.subTest(more=(level, k)), patch.dict(ROAD_TABLE, {level: {**ROAD_TABLE[level], k: H}}):
                self.assertRaises(AssertionError, exactly_its_keys, text)

    def test_W50_a_key_the_file_adds_at_any_level_is_refused_before_anything_runs(self):
        """On GitHub `continue-on-error`, a top-level `defaults:` (a shell that runs nothing) or `env:` (`SHELLOPTS:
        noexec`) changes what runs where the harness would run it as before: refused at each level."""
        text = workflow("road.yml")
        env = ("          HEAD_SHA: ${{ needs.tier.outputs.head }}\n" if road_has_merge_group(text)
               else "          HEAD_SHA: ${{ github.event.pull_request.head.sha }}\n")
        for old, new, key in (("\njobs:\n", "\nenv:\n  SHELLOPTS: noexec\n\njobs:\n", "env"),
                              ("    branches: [ main ]\n", "    branches: [ main ]\n    paths: [ docs ]\n", "paths"),
                              ("  tier:\n    name: tier\n", "  tier:\n    name: tier\n    continue-on-error: true\n", "continue-on-error"),
                              ("  attack:\n    name: attack\n", "  attack:\n    name: attack\n    env:\n      X: y\n", "env"),
                              ("      statuses: read\n", "      statuses: read\n      actions: write\n", "actions"),
                              ("        id: plan\n", "        id: plan\n        continue-on-error: true\n", "continue-on-error"),
                              ("          persist-credentials: false\n", "          repository: o/other\n          persist-credentials: false\n",
                               "repository"),
                              (env, env + "          SHELLOPTS: noexec\n", "SHELLOPTS"),
                              ("    needs: tier\n", "    needs: [tier, road]\n", "needs"),
                              ("          sparse-checkout: road\n          persist-credentials", "          sparse-checkout: .\n          persist-credentials", "with"),
                              ("    timeout-minutes: 10\n", "    timeout-minutes: 30\n", "timeout-minutes"),
                              ("    if: always()\n", "    if: success()\n", "if"),
                              ("uses: actions/setup-python@", "uses: actions/cache@", "uses")):
            with self.subTest(key=key, new=new):
                self.assertGreaterEqual(text.count(old), 1, old)
                with self.assertRaises(AssertionError) as caught:
                    closed(text.replace(old, new, 1))
                self.assertIn(key, str(caught.exception))

    def test_W52_the_names_part_two_builds_on_exist_with_their_signatures(self):
        import inspect
        self.assertTrue(issubclass(RoadRun, Tmp)); self.assertEqual(RoadRun.N, 7)
        for name, signature in (("setUp", "(self)"), ("pull", "(self, parent=None, files=None)"),
                                ("serve", "(self, sha, login='the-maker', statuses=(), **record)"), ("road", "(self, event_name, event)")):
            self.assertEqual(str(inspect.signature(getattr(RoadRun, name))), signature, name)
        module = sys.modules[__name__]
        for name in ("workflow", "load_workflow", "closed", "commit", "git", "status", "approval", "put"):
            self.assertTrue(callable(getattr(module, name)), name)
        self.assertIs(module.tier, tier)


class TheHarness(RoadRun):
    """#1114 (rule 2): road.yml's own steps run through RoadRun as GitHub runs them: the shell, the checkouts, the
    events, the environment, the expressions."""

    def twin(self):
        """A head that adds `Road/x.py` beside main's `road/` (a twin the code-owner file cannot see): built by plumbing,
        and the founder's twin guard fails the plan step on it."""
        head = self.plumbed(git(self.work, "rev-parse", "main"), {"Road/x.py": "1\n"}, ref=f"refs/pull/{self.N}/head")
        self.assertTrue({b"Road/x.py", b"road/decide.py"} <= names_in(self.work, head))   # H10's control, first
        self.serve(head, statuses={head: []})
        return head

    def test_W40_each_way_a_shell_swallows_a_failure_gives_in_the_harness_what_bash_e_gives(self):
        """Today's plan step and verdict step, each edited the seven ways a shell can swallow its command's failure: the
        job's result in the harness is what `bash -e <file>` gives the same script run directly, never greener."""
        text = workflow("road.yml")
        twin, product = self.twin(), self.pull(parent=git(self.work, "rev-parse", "main"))
        self.serve(product, statuses={product: []})
        r = self.road("pull_request_target", self.pr(twin))                    # the controls, untouched
        self.assertEqual(r.jobs["tier"][0], "failure", r.jobs["tier"][3])
        self.assertIn("**`road` fails:** the code-owner file cannot see 1 changed path(s)", r.jobs["tier"][2])
        r = self.road("pull_request_target", self.pr(product))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "road")], ["success", "failure", "failure"])
        for name, script, github in SWALLOWS:
            for step_run, head, job in ((PLAN_RUN, twin, "tier"), (VERDICT_RUN, product, "road")):
                with self.subTest(swallow=name, job=job):
                    self.assertEqual(as_github(script), github)                 # GitHub's shell, run here directly
                    self.assertEqual(as_github(script, "true"), "success")      # and the row's step passes when its command does
                    r = through(edited(text, step_run, script), self, "pull_request_target", self.pr(head))
                    result, _outputs, summary, log = r.jobs[job]
                    self.assertIn("**`road` fails:**" if job == "tier" else "### FAILS", summary, log)  # its command failed
                    self.assertEqual(result, github, log)                       # and the harness says what GitHub says

    def test_W44_an_if_compares_without_letter_case_as_github_does(self):
        head = self.pull()
        self.serve(head, statuses={head: []})
        text = workflow("road.yml")
        old = "    if: needs.tier.outputs.run_attack == 'true'\n"
        r = through(text.replace(old, old.replace("'true'", "'TRUE'")), self, "pull_request_target", self.pr(head))
        self.assertEqual((r.jobs["tier"][1]["run_attack"], "attack" in r.jobs), ("true", True))
        r = through(text.replace(old, old.replace("'true'", "'false'")), self, "pull_request_target", self.pr(head))
        self.assertEqual((r.jobs["tier"][1]["run_attack"], "attack" in r.jobs), ("true", False))   # the control

    def test_W45_W46_a_checkout_without_credentials_can_fetch_nothing_and_holds_one_commit(self):
        head = self.pull()
        self.serve(head, statuses={head: []})
        text = workflow("road.yml")
        for command, said in (("git fetch origin main", "does not appear to be a git repository"),
                              ("git rev-parse --verify HEAD~1", "Needed a single revision")):
            with self.subTest(command=command):
                r = through(with_step(text, "road", "A command", f"{command}\necho DONE-HERE"), self, "pull_request_target", self.pr(head))
                result, _o, summary, log = r.jobs["road"]
                self.assertEqual(result, "failure", log)
                self.assertIn(said, log); self.assertNotIn("DONE-HERE", log)
                self.assertNotIn("### ", summary)                                # the verdict step never ran
                r = through(with_step(text, "tier", "A command", f"{command}\necho DONE-HERE"), self, "pull_request_target", self.pr(head))
                self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])   # the control: the tier's checkout can
                self.assertIn("DONE-HERE", r.jobs["tier"][3])

    def test_a_kept_clone_is_copied_whole_though_gits_own_maintenance_would_still_end_in_it(self):
        """`git fetch` leaves `git maintenance run --auto --detach` at work in the clone, unless that is switched off: its lock
        is there when the folder is listed, and gone when the file is copied."""
        real, copy2, held = git, shutil.copy2, []

        def at_work(repo, *args):
            out = real(repo, *args)
            if args[0] == "checkout" and os.path.basename(repo) == "clone" and real(
                    repo, "config", "--type=bool", "--default", "true", "--get", "maintenance.auto") == "true":
                held.append(put(repo, ".git/objects/maintenance.lock"))
            return out

        def copied(src, dst, **options):
            if src.endswith("maintenance.lock"):
                os.remove(src)
            return copy2(src, dst, **options)
        head = self.pull(); self.serve(head)
        with patch.object(sys.modules[__name__], "git", at_work), \
                patch.object(shutil.copytree, "__defaults__", tuple(copied if d is copy2 else d for d in shutil.copytree.__defaults__)):
            ran = self.road("pull_request_target", self.pr(head))
        self.assertEqual((ran.jobs["tier"][0], "road" in ran.jobs, len(self.fresh)), ("success", True, 1))
        self.assertTrue(held)                                                   # the control: the tier's clone, never copied, has it

    def test_W47_an_event_outside_on_is_refused_before_any_step(self):
        before = sorted(os.listdir(self.dir))
        has_mq = road_has_merge_group()
        with self.assertRaises(AssertionError) as caught:
            if has_mq:
                self.road("push", {"after": self.base})
            else:
                self.road("merge_group", {"merge_group": {"head_sha": self.base, "base_sha": self.base}})
        want = "'push' is not one of ['merge_group', 'pull_request_target']" if has_mq else "'merge_group' is not one of ['pull_request_target']"
        self.assertIn(want, str(caught.exception))
        self.assertEqual(sorted(os.listdir(self.dir)), before)                  # nothing was cloned, nothing ran
        head = self.pull()                                                      # the control: its four jobs run
        self.serve(head, statuses={head: [status("success", "attacked", "reviewer-bot", head),
                                          approval("success", "approved", "approver-bot", head)]})
        r = self.road("pull_request_target", self.pr(head))
        self.assertEqual([(j, r.jobs[j][0]) for j in r.jobs], [("tier", "success"), ("attack", "success"), ("approval", "success"),
                                                                ("road", "success")])
        self.assertEqual(r.refs, dict.fromkeys(("tier", "attack", "approval", "road"), "refs/heads/main" if has_mq else ""))
        self.assertEqual(r.calls, [["api", f"repos/o/r/commits/{head}/statuses?per_page=100"]] * 2)

    def test_W48_a_step_sees_the_stated_environment_and_nothing_else(self):
        head = self.pull()
        self.serve(head, statuses={head: []})
        # bash's builtin `export -p`: every variable the step's commands are given (`env` is not on the stated PATH here)
        text = with_step(workflow("road.yml"), "road", "The environment",
                         'echo BEGIN > "$GITHUB_STEP_SUMMARY"\nexport -p >> "$GITHUB_STEP_SUMMARY"\necho END >> "$GITHUB_STEP_SUMMARY"')
        text = with_step(text, "road", "A second step", 'echo "HOME=$HOME" > "$GITHUB_STEP_SUMMARY"\nls -A "$HOME" >> "$GITHUB_STEP_SUMMARY"\n'
                         'python3 -c "import sys; print(sys.version)" >> "$GITHUB_STEP_SUMMARY"')
        r = through(text, self, "pull_request_target", self.pr(head))
        summary = r.jobs["road"][2]
        listed = summary.split("BEGIN\n", 1)[1].split("END\n", 1)[0].splitlines()
        seen = {m.group(1): m.group(2) for m in (re.fullmatch(r'declare -x ([A-Za-z_][A-Za-z0-9_]*)(?:="(.*)")?', l) for l in listed)}
        self.assertEqual(len(seen), len(listed), listed)
        self.assertEqual(set(seen), set(STEP_ENV) | set(BASH_OWN))              # the list, whole
        self.assertEqual((seen["PATH"], seen["LANG"]), (step_path(self.bin), "C.UTF-8"))
        rest = summary.split("END\n", 1)[1].split("### ", 1)[0].splitlines()   # the second step's, before the verdict's
        self.assertEqual((len(rest), rest[0][:5], rest[-1]), (2, "HOME=", sys.version), summary)  # `ls -A` of HOME: nothing
        homes = (seen["HOME"], rest[0].split("=", 1)[1])
        self.assertNotEqual(homes[0], homes[1])                                 # fresh for each step
        for home in homes:
            self.assertTrue(home.startswith(self.dir + os.sep) and home != os.environ.get("HOME"), home)

    def test_W49_the_tests_own_environment_never_reaches_a_step(self):
        head = self.pull()
        self.serve(head, statuses={head: []})
        marker = os.path.join(self.dir, "bash-env-ran")
        hook = put(self.dir, "bash_env.sh", f'echo ran > "{marker}"\n')
        config = put(self.dir, "global.gitconfig", "[road]\n\tseen = yes\n")
        script = 'echo "G=${GIT_CONFIG_GLOBAL:-none}" > "$GITHUB_STEP_SUMMARY"\necho "seen=$(git config --get road.seen || true)" >> "$GITHUB_STEP_SUMMARY"'
        with patch.dict(os.environ, {"BASH_ENV": hook, "GIT_CONFIG_GLOBAL": config}):
            r = through(with_step(workflow("road.yml"), "road", "Is it there?", script), self, "pull_request_target", self.pr(head))
            self.assertIn("G=none\nseen=\n", r.jobs["road"][2])
            self.assertFalse(os.path.exists(marker))
            summary = put(self.dir, "direct-summary")                           # the control: without the harness's list
            subprocess.run(["bash", "-e", put(self.dir, "step.sh", script)], cwd=self.work, check=True,
                           env=dict(os.environ, GITHUB_STEP_SUMMARY=summary))
            with open(summary, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), f"G={config}\nseen=yes\n")
            self.assertTrue(os.path.exists(marker))

    def test_W50_a_key_outside_the_table_stops_the_harness_before_anything_runs(self):
        text, before = workflow("road.yml"), sorted(os.listdir(self.dir))
        with self.assertRaises(AssertionError) as caught:
            through(text.replace("        id: plan\n", "        id: plan\n        shell: bash\n"), self, "pull_request_target",
                    self.pr(self.base))
        self.assertIn("a key the harness does not read: ['shell']", str(caught.exception))
        self.assertEqual(sorted(os.listdir(self.dir)), before)

    def test_W52_the_fixture_and_its_event_are_the_ones_part_two_builds_on(self):
        self.assertEqual(git(self.work, "log", "--format=%s", "main"), "main moves after the cut (#2)\nthe road (#1)\nthe start")
        for name, want in (("attack_identity.toml", "reviewer-bot"), ("approval_identity.toml", "approver-bot")):
            self.assertIn(want, git(self.work, "show", f"main:road/{name}"))
        head = self.pull()
        event = self.pr(head)["pull_request"]
        self.assertEqual((event["head"]["sha"], event["base"]["sha"]), (head, git(self.work, "rev-parse", "main~1")))  # the cut
        r = self.road("pull_request_target", self.pr(head))
        self.assertEqual({k for k in vars(r)} >= {"jobs", "refs", "calls"}, True)
        self.assertTrue(all(len(v) == 4 for v in r.jobs.values()))

    # #1114, the cure round (line C's finding): everything a step can read or reach, what GitHub gives it, what the harness
    # gives it, and the probe that witnesses each place they could differ. A row with no probe is one the harness cannot
    # make match GitHub; the description's limits name it. GitHub's side is UNVERIFIED-HERE (GitHub docs, "Using jobs":
    # each job runs in a fresh runner; "Variables": GITHUB_WORKSPACE, RUNNER_TEMP, the default variables; "Workflow
    # commands": GITHUB_ENV).
    FAMILY = (  # (the thing, what GitHub gives, what the harness gives, verdict, probe)
        ("the working folder before a job's checkout", "the job's workspace, empty", "an empty folder of the run",
         "witnessed", "probe_the_folder_before_the_checkout"),
        ("a job with no checkout", "an empty workspace: `python3 road/decide.py` finds no program", "an empty folder of the run",
         "witnessed", "probe_a_job_with_no_checkout"),
        ("a git command before the checkout (the remote)", "no repository: it fails, reaching no remote",
         "no repository: it fails, reaching no remote", "witnessed", "probe_git_before_the_checkout"),
        ("the next job's folder", "a fresh runner: nothing of another job's workspace", "a folder of its own: nothing of another's",
         "witnessed (an absolute or `..` path into the run's folder reaches the others: not modelled)", "probe_the_next_jobs_folder"),
        ("a variable an earlier step exported", "not inherited (only GITHUB_ENV carries one)", "not inherited",
         "witnessed", "probe_an_earlier_steps_variable"),
        ("a variable of the test process", "none of the test's", "none (STEP_ENV and the step's own env)",
         "witnessed", "probe_the_tests_own_variable"),
        ("HOME and what is in it", "the runner's HOME, shared by the job's steps, holding the image's files",
         "a fresh, empty folder for each step: stricter, never another job's", "witnessed (the image's HOME: not modelled)",
         "probe_home"),
        ("the temporary folder", "RUNNER_TEMP emptied for each job; the runner's own /tmp", "RUNNER_TEMP fresh for each job; no TMPDIR",
         "witnessed (/tmp is the test machine's, shared by the harness's jobs: not modelled)", "probe_the_temporary_folder"),
        ("PATH", "the runner image's PATH, GitHub's own `gh`", "the harness's `gh`, then the folders of the test's python3, git, bash",
         "witnessed (a program in those folders that the image lacks: not modelled)", "probe_path"),
        ("a skipped job's result and outputs", "`skipped`, no outputs", "`skipped`, no outputs", "witnessed", "probe_a_skipped_job"),
        ("a failed job's result and outputs", "`failure`, the outputs its steps wrote; the jobs that need it skipped",
         "the same", "witnessed", "probe_a_failed_job"),
        ("GitHub's default variables (GITHUB_WORKSPACE, GITHUB_SHA, GITHUB_ENV, GITHUB_PATH, CI)", "given",
         "not given: a step reads them empty, and a write to GITHUB_ENV fails", "not modelled (stricter for a write)",
         "probe_githubs_default_variables"),
        ("the network", "the runner's internet", "whatever the test machine allows", "not modelled", None),
    )

    def served_head(self, files=None):
        head = self.pull(files=files)
        self.serve(head, statuses={head: [status("success", "attacked", "reviewer-bot", head),
                                          approval("success", "approved", "approver-bot", head)]})
        return head

    def probe(self, text, job, script, before=False, env=None):
        """road.yml with a step running `script` (a literal block) added to `job`: first in it, before its checkout, or
        last in it (in the road job, just before its verdict). A probe writes lines `PROBE key=value` to its summary."""
        step = (f"      - name: A probe of #1114's family\n" + ("        env:\n" + "".join(f"          {k}: {v}\n" for k, v in env.items())
                                                                 if env else "")
                + "        run: |\n" + "".join(" " * 10 + l + "\n" for l in script.split("\n")))
        if before:
            at = text.index("    steps:\n", text.index(f"\n  {job}:\n")) + len("    steps:\n")
            return text[:at] + step + text[at:]
        at = "      - name: Did every needed job pass?\n" if job == "road" else NEXT_JOB[job]
        assert text.count(at) == 1, at
        return text.replace(at, (step + at) if job == "road" else ("\n" + step.rstrip("\n") + at))

    def probed(self, r, job):
        return dict(l[len("PROBE "):].split("=", 1) for l in r.jobs[job][2].splitlines() if l.startswith("PROBE "))

    def probe_the_folder_before_the_checkout(self):
        text = self.probe(workflow("road.yml"), "road", 'echo "PROBE cwd=$(pwd -P)" >> "$GITHUB_STEP_SUMMARY"\n'
                          'python3 -c "import os; print(\'PROBE entries=%d\' % len(os.listdir(\'.\')))" >> "$GITHUB_STEP_SUMMARY"', before=True)
        seen = self.probed(through(text, self, "pull_request_target", self.pr(self.served_head())), "road")
        self.assertTrue(seen["cwd"].startswith(self.dir + os.sep), f"a step before its checkout ran in {seen['cwd']}, outside the run")
        self.assertEqual(seen["entries"], "0", "the folder a job starts in is not empty")

    def probe_a_job_with_no_checkout(self):
        text = workflow("road.yml")
        ref_line = "          ref: refs/heads/main\n" if road_has_merge_group(text) else ""
        checkout = ("      - name: Main's programs\n        uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262  # v4.4.0\n"
                    f"        with:\n{ref_line}          sparse-checkout: road\n          persist-credentials: false\n")
        at = text.index("    steps:\n", text.index("\n  road:\n")) + len("    steps:\n")
        self.assertEqual(text[at:at + len(checkout)], checkout)
        r = through(text[:at] + text[at + len(checkout):], self, "pull_request_target", self.pr(self.served_head()))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval")], ["success"] * 3)   # the control
        self.assertEqual(r.jobs["road"][0], "failure", r.jobs["road"][2])
        self.assertIn("road/decide.py", r.jobs["road"][3])                     # python3 found no program to run

    def probe_git_before_the_checkout(self):
        """Never reaches a remote, whatever the harness: where a repository is found, the probe says so and stops."""
        text = self.probe(workflow("road.yml"), "tier", 'if git rev-parse --git-dir > /dev/null 2>&1; then\n'
                          '  echo "PROBE repository=here" >> "$GITHUB_STEP_SUMMARY"\n  exit 0\nfi\ngit fetch origin main', before=True)
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        self.assertNotIn("repository", self.probed(r, "tier"), "a step before the tier's checkout found a repository")
        self.assertEqual(r.jobs["tier"][0], "failure")
        self.assertIn("not a git repository", r.jobs["tier"][3])

    def probe_the_next_jobs_folder(self):
        text = self.probe(workflow("road.yml"), "tier", 'echo left > left-by-the-tier\necho "PROBE cwd=$(pwd -P)" >> "$GITHUB_STEP_SUMMARY"')
        text = self.probe(text, "road", 'echo "PROBE cwd=$(pwd -P)" >> "$GITHUB_STEP_SUMMARY"\n'
                          'if test -e left-by-the-tier; then echo "PROBE left=seen" >> "$GITHUB_STEP_SUMMARY"; fi')
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        tier, road = self.probed(r, "tier"), self.probed(r, "road")
        self.assertNotEqual(tier["cwd"], road["cwd"])
        self.assertNotIn("left", road, "the road job's folder holds a file the tier job left")

    def probe_an_earlier_steps_variable(self):
        text = self.probe(workflow("road.yml"), "tier", "export LEFT_BY_A_STEP=yes")
        text = self.probe(text, "tier", 'echo "PROBE left=${LEFT_BY_A_STEP:-}" >> "$GITHUB_STEP_SUMMARY"')
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        self.assertEqual(self.probed(r, "tier"), {"left": ""})

    def probe_the_tests_own_variable(self):
        with patch.dict(os.environ, {"ROAD_SENTINEL_OF_THE_TEST": "the test's"}):
            text = self.probe(workflow("road.yml"), "road", 'echo "PROBE sentinel=${ROAD_SENTINEL_OF_THE_TEST:-}" >> "$GITHUB_STEP_SUMMARY"')
            r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        self.assertEqual(self.probed(r, "road"), {"sentinel": ""})

    def probe_home(self):
        count = 'python3 -c "import os; print(\'PROBE entries=%d\' % len(os.listdir(os.environ[\'HOME\'])))" >> "$GITHUB_STEP_SUMMARY"'
        text = self.probe(workflow("road.yml"), "tier", 'echo left > "$HOME/left-by-the-tier"\necho "PROBE home=$HOME" >> "$GITHUB_STEP_SUMMARY"')
        text = self.probe(text, "road", 'echo "PROBE home=$HOME" >> "$GITHUB_STEP_SUMMARY"\n' + count)
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        tier, road = self.probed(r, "tier"), self.probed(r, "road")
        self.assertNotEqual(tier["home"], road["home"])
        self.assertEqual(road["entries"], "0", "the road job's HOME holds what another wrote")
        for home in (tier["home"], road["home"]):
            self.assertTrue(home.startswith(self.dir + os.sep) and home != os.environ.get("HOME"), home)

    def probe_the_temporary_folder(self):
        text = self.probe(workflow("road.yml"), "tier", 'echo left > "$RUNNER_TEMP/left-by-the-tier"\necho "PROBE temp=$RUNNER_TEMP" >> "$GITHUB_STEP_SUMMARY"')
        text = self.probe(text, "road", 'echo "PROBE temp=$RUNNER_TEMP" >> "$GITHUB_STEP_SUMMARY"\necho "PROBE tmpdir=${TMPDIR:-}" >> "$GITHUB_STEP_SUMMARY"\n'
                          'if test -e "$RUNNER_TEMP/left-by-the-tier"; then echo "PROBE left=seen" >> "$GITHUB_STEP_SUMMARY"; fi')
        r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        tier, road = self.probed(r, "tier"), self.probed(r, "road")
        self.assertNotEqual(tier["temp"], road["temp"])
        self.assertEqual({k: road[k] for k in road if k != "temp"}, {"tmpdir": ""}, "the road job's temporary folder holds the tier's file")

    def probe_path(self):
        elsewhere = os.path.join(self.dir, "elsewhere")
        put(elsewhere, "road-sentinel", "#!/bin/sh\necho reached\n"); os.chmod(os.path.join(elsewhere, "road-sentinel"), 0o755)
        with patch.dict(os.environ, {"PATH": elsewhere + os.pathsep + os.environ["PATH"]}):
            text = self.probe(workflow("road.yml"), "road", 'echo "PROBE gh=$(command -v gh)" >> "$GITHUB_STEP_SUMMARY"\n'
                              'if command -v road-sentinel > /dev/null; then echo "PROBE sentinel=found" >> "$GITHUB_STEP_SUMMARY"; fi')
            r = through(text, self, "pull_request_target", self.pr(self.served_head()))
        self.assertEqual(self.probed(r, "road"), {"gh": os.path.join(self.bin, "gh")})

    def probe_a_skipped_job(self):
        head = self.served_head(files={"docs/b.md": "b\n"})                         # documents only: attack and approval not asked
        text = self.probe(workflow("road.yml"), "road", 'echo "PROBE needs=$NEEDS" >> "$GITHUB_STEP_SUMMARY"', env={"NEEDS": NEEDS_JSON})
        r = through(text, self, "pull_request_target", self.pr(head))
        needs = json.loads(self.probed(r, "road")["needs"])
        self.assertEqual((needs["tier"]["result"], needs["attack"], needs["approval"]),
                         ("success", {"result": "skipped", "outputs": {}}, {"result": "skipped", "outputs": {}}))
        self.assertEqual(list(r.jobs), ["tier", "road"])

    def probe_a_failed_job(self):
        head = self.twin()                                                      # the twin guard fails the tier
        text = self.probe(workflow("road.yml"), "road", 'echo "PROBE needs=$NEEDS" >> "$GITHUB_STEP_SUMMARY"', env={"NEEDS": NEEDS_JSON})
        r = through(text, self, "pull_request_target", self.pr(head))
        needs = json.loads(self.probed(r, "road")["needs"])
        self.assertEqual(needs["tier"], {"result": "failure", "outputs": r.jobs["tier"][1]})
        self.assertEqual(needs["tier"]["outputs"]["run_attack"], "true")        # it asks for the attack ...
        self.assertEqual((needs["attack"]["result"], needs["approval"]["result"], list(r.jobs)), ("skipped", "skipped", ["tier", "road"]))

    def probe_githubs_default_variables(self):
        text = self.probe(workflow("road.yml"), "road", 'echo "PROBE given=${GITHUB_WORKSPACE:-}${GITHUB_SHA:-}${GITHUB_ENV:-}${GITHUB_PATH:-}${CI:-}" '
                          '>> "$GITHUB_STEP_SUMMARY"')
        self.assertEqual(self.probed(through(text, self, "pull_request_target", self.pr(self.served_head())), "road"), {"given": ""})

    def test_W53_everything_a_step_can_read_or_reach_is_what_github_gives_it_or_a_named_limit(self):
        """#1114's cure round: one row for each thing a step can read or reach; each row with a probe is witnessed on its
        own run of the harness, from a fresh fixture."""
        self.assertEqual(len(self.FAMILY), 13)
        for thing, _github, _harness, verdict, probe in self.FAMILY:
            if probe is None:
                self.assertTrue(verdict.startswith("not modelled"), thing)
                continue
            with self.subTest(thing=thing):
                self.setUp()                                                    # a fresh fixture for each row
                getattr(self, probe)()


QUEUE = ("The queue's settings are not what the road expects: report it on #435 with this run, and enqueue nothing "
         "until the settings are read back.")
BOUND = "This refusal is the road's binding, not a fault found in the change: do not enqueue again; report it on #435 with this run."
SAID = {  # the routine lines of #435, written here and never read from road/decide.py
    "names": "The merge group names pull request #{n}.",
    "read_at": "Main's programs were read at {b}, main's tip.",
    "branch": "Refused: the merge group's branch name does not name one pull request into main. The queue's branch names "
              "are GitHub's: report it on #435 with this run.",
    "other": "Refused: the merge group names pull request #{n} but GitHub's record is of #{m}. Report it on #435 with "
             "this run; do not enqueue again.",
    "closed": "Refused: pull request #{n} is not open into main. The queue has dropped it. If it was closed, reopen it; if "
              "its base branch was changed, change it back to main; then enqueue it again, only if it should land into main.",
    "draft": "Refused: pull request #{n} is a draft, so it is not ready to land. If it is still in the queue, remove it; "
             "when it is ready, mark it ready for review and enqueue it again once its checks pass.",
    "draft_unread": "Refused: GitHub's record of pull request #{n} does not say whether it is a draft: the group was not "
                    "judged. Report it on #435 with this run.",
    "base": "Refused: the merge group's base {b} does not descend linearly from main's tip {m} within 5 speculative "
            "commits. If main moved after the group was built, GitHub is expected to build the group again on the "
            "new tip; if the entry does not reappear in the queue, enqueue it again. If main did not move, "
            + QUEUE[0].lower() + QUEUE[1:],
    "predecessor_wall": "Refused: the merge group's base {b} has an unmerged speculative predecessor ahead of "
                        "main's tip {m} that touches a protected wall, floor-test, or unknown path. Speculative "
                        "queue entries behind such an unmerged predecessor must wait for main to advance; once main "
                        "moves, GitHub is expected to rebuild this entry on the new tip (or enqueue it again if it "
                        "does not reappear).",
    "nomain": "Refused: this job's fetch of main gave no main, so the merge group's base {b} was not compared with main's "
              "tip: nothing about the change was judged. Report it on #435 with this run.",
    "parents": "Refused: the candidate has {p} parents; a group holds one pull request, squashed onto its base. " + QUEUE,
    "tree": "Refused: the candidate is not pull request #{n}'s current head {h} merged onto main's tip {b}: its tree "
            "differs. If the pull request was pushed after it entered the queue, that push removed it: enqueue it again "
            "once its checks pass on the new head. If it was not pushed, " + BOUND[0].lower() + BOUND[1:],
    "merge": "Refused: pull request #{n}'s head {h} does not merge onto main's tip {b} by git's own merge, though GitHub "
             "built a candidate. If the pull request was pushed after it entered the queue, that push removed it: resolve "
             "the conflict with main, and enqueue it again once its checks pass on the new head. If it was not pushed, "
             + BOUND[0].lower() + BOUND[1:],
    "fetch": "Refused: pull request #{n}'s head {h}, as GitHub's record names it, could not be fetched by its id: nothing "
             "about the change was judged. Report it on #435 with this run, and enqueue the pull request again only once "
             "that fetch is understood.",
    "outside": "Refused: what this group lands changes `{k}` path(s) that pull request #{n}'s own files do not name: "
               "{paths}. Main moved, renamed or deleted a file after its branch was cut. Remove it from the queue if it "
               "is still there, bring its branch up to date with main, and enqueue it again once its checks pass on the "
               "new head.",
    "two_bases": "Refused: pull request #{n}'s head and main's tip `{b}` have more than one merge base, so its own files "
                 "are not one list. Bring its branch up to date with main, and enqueue it again once its checks pass.",
    "none": "No status on its head can count while this holds, so it cannot pass a group: do not enqueue it again until "
            "that changes.",
    "bound": "The candidate is pull request #{n}'s head {h}, merged onto main's tip {b}: the attack and the approval are "
             "read on {h}.",
    "author": "Refused: pull request #{n}'s author is not a GitHub login the road can read. Report it on #435 with this run.",
    "unread": "GitHub's record of pull request #{n} could not be read: nothing about the change was judged, and "
              "enqueuing it again is fine.",
    "programs": "Refused: the road's programs were read at {p}, not at main's tip {b}. If main moved between "
                "checkout and fetch, GitHub may rebuild the group on the new tip; if the entry does not reappear in "
                "the queue, enqueue it again. If main did not move, the workflow is not what the road expects: "
                "report it on #435 with this run; do not enqueue again.",
    "parent": "Refused: the candidate's parent {p} is not the merge group's base {b}; a group holds one pull request, "
              "squashed onto its base. " + QUEUE,
    "head": "Refused: GitHub's record of pull request #{n} names no head commit the road can read. Report it on #435 "
            "with this run.",
}
LEFT = ("This pull request has left the merge queue: its head {h} has no passing {what} that counts (",
        "then enqueue the pull request again. Editing its description re-judges only the pull request, not a group.")


class MergeGroup(RoadRun):
    """#435: road.yml's own steps, run through the hardened RoadRun harness against a fictional merge group (and a pull
    request), each job in a clone of a fictional origin at the ref its checkout names; main holds the road's programs
    (road_copy's, with a reviewer and an approver named)."""

    def road(self, event_name, event):
        if re.search(r"(?m)^  merge_group:\s*$", workflow("road.yml")):
            return super().road(event_name, event)
        return through(merge_group_road_yml(), self, event_name, event)

    def squash(self, base, head, *more):
        """GitHub's candidate: the head's change merged onto `base`, one commit whose parents are `base` (and `more`)."""
        tree = git(self.work, "merge-tree", "--write-tree", base, head).split("\n")[0]
        return git(self.work, "commit-tree", tree, "-p", base, *[x for p in more for x in ("-p", p)], "-m", f"the change (#{self.N})")

    def group(self, base, cand, ref=None, n=None):
        queue = f"refs/heads/gh-readonly-queue/main/pr-{n or self.N}-{base}"
        git(self.work, "update-ref", queue, cand)  # the queue's branch, as GitHub makes it
        return {"merge_group": {"head_sha": cand, "head_ref": queue if ref is None else ref, "base_sha": base,
                                "base_ref": "refs/heads/main"}}

    def refused(self, r, key, **values):
        """The tier job failed with exactly that routine line, wrote no head, and nobody's statuses were read."""
        result, outputs, summary, log = r.jobs["tier"]
        self.assertEqual(result, "failure", log)
        self.assertIn(SAID[key].format(n=self.N, **values), summary.splitlines(), summary + log)
        self.assertEqual(len([l for l in summary.splitlines() if l.startswith(("Refused:", "GitHub's record"))]), 1, summary)
        self.assertEqual((outputs["head"], outputs["author"], list(r.jobs), r.jobs["road"][0]), ("", "", ["tier", "road"], "failure"))
        self.assertEqual([c for c in r.calls if "statuses" in str(c)], [])

    def statuses_call(self, sha):
        return ["api", f"repos/o/r/commits/{sha}/statuses?per_page=100"]

    def test_one_pull_requests_head_squashed_onto_mains_tip_is_bound_and_judged_on_that_head(self):
        head = self.pull()
        cand = self.squash(self.base, head)
        self.serve(head, statuses={head: [status("success", "attacked", "reviewer-bot", head),
                                          approval("success", "approved", "approver-bot", head)]})
        r = self.road("merge_group", self.group(self.base, cand))
        result, outputs, summary, log = r.jobs["tier"]
        self.assertEqual(result, "success", log)
        self.assertEqual((outputs["head"], outputs["author"], outputs["run_attack"], outputs["run_approval"]),
                         (head, "the-maker", "true", "true"))
        self.assertIn(SAID["names"].format(n=self.N), summary.splitlines())
        self.assertIn(SAID["read_at"].format(b=self.base), summary.splitlines())
        self.assertIn(SAID["bound"].format(n=self.N, h=head, b=self.base), summary.splitlines())
        self.assertEqual(r.refs, dict.fromkeys(("tier", "attack", "approval", "road"), "refs/heads/main"))  # never the candidate
        self.assertEqual([r.jobs[j][0] for j in ("attack", "approval", "road")], ["success", "success", "success"])
        self.assertEqual(r.calls, [["api", f"repos/o/r/pulls/{self.N}"]] + [self.statuses_call(head)] * 2)
        # the control: a success on the candidate commit is nothing; the bound head's own record is what counts
        self.serve(head, statuses={head: [], cand: [status("success", "x", "reviewer-bot", cand), approval("success", "x", "approver-bot", cand)]})
        r = self.road("merge_group", self.group(self.base, cand))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "attack", "approval", "road")], ["success", "failure", "failure", "failure"])
        self.assertIn(LEFT[0].format(h=head, what="attack"), r.jobs["attack"][2])
        self.assertIn(LEFT[0].format(h=head, what="approval"), r.jobs["approval"][2])
        self.assertEqual([c for c in r.calls if "statuses" in str(c)], [self.statuses_call(head)] * 2)

    def test_on_a_pull_request_the_road_reads_main_and_the_pull_requests_head_as_before(self):
        head = self.pull()
        self.serve(head, statuses={head: [status("success", "attacked", "reviewer-bot", head)]})
        r = self.road("pull_request_target", {"pull_request": {"number": self.N, "head": {"sha": head}, "user": {"login": "the-maker"}}})
        self.assertEqual(r.refs, dict.fromkeys(("tier", "attack", "approval", "road"), "refs/heads/main"))  # protected main's tip
        self.assertEqual((r.jobs["tier"][0], r.jobs["tier"][1]["head"], r.jobs["tier"][1]["author"]), ("success", head, "the-maker"))
        self.assertEqual((r.jobs["attack"][0], r.jobs["approval"][0], r.jobs["road"][0]), ("success", "failure", "failure"))
        self.assertIn("add a line that names the approval to the pull request's description", r.jobs["approval"][2])
        self.assertNotIn("merge queue", r.jobs["approval"][2])
        self.assertEqual(r.calls, [self.statuses_call(head)] * 2)  # no record of the pull request is read

    def test_the_programs_that_judge_a_group_are_mains_at_its_base_never_the_candidates(self):
        head = self.pull(files={"packages/spine/x.py": "2\n", "road/decide.py": PLANTED})
        cand = self.squash(self.base, head)
        self.serve(head, statuses={head: [status("success", "attacked", "reviewer-bot", head)]})
        r = self.road("merge_group", self.group(self.base, cand))
        self.assertNotIn("PLANTED", r.calls)
        self.assertEqual([(j, r.jobs[j][0]) for j in r.jobs], [("tier", "success"), ("attack", "success"), ("road", "success")])
        self.assertEqual(r.refs, dict.fromkeys(("tier", "attack", "road"), "refs/heads/main"))
        # and `group` itself refuses when the programs were not read at the group's base
        here = os.path.join(self.dir, "elsewhere")
        git(self.dir, "clone", "-q", self.work, here); git(here, "checkout", "-q", "--detach", self.start)
        put(self.dir, "pull.json", json.dumps({"number": self.N, "state": "open", "draft": False, "base": {"ref": "main"},
                                               "head": {"sha": head}, "user": {"login": "the-maker"}}))
        done = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), "group", "--ref", self.group(self.base, cand)["merge_group"]["head_ref"],
                               "--pull", os.path.join(self.dir, "pull.json"), "--base", self.base, "--head", cand], cwd=here,
                              capture_output=True, text=True, env=own_env())
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(SAID["programs"].format(p=self.start, b=self.base), done.stdout.splitlines())
        git(here, "checkout", "-q", "--detach", self.base); git(here, "update-ref", "-d", "refs/remotes/origin/main")
        done = subprocess.run(done.args, cwd=here, capture_output=True, text=True, env=own_env())  # main not fetched at all
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(SAID["nomain"].format(b=self.base), done.stdout.splitlines())

    def test_a_branch_name_or_a_record_of_another_pull_request_or_a_draft_is_refused(self):
        head = self.pull()
        cand = self.squash(self.base, head)
        for record, key, more in (({"number": 8}, "other", {"m": 8}), ({"number": str(self.N)}, "other", {"m": f'"{self.N}"'}),
                                  ({"state": "closed"}, "closed", {}), ({"state": None}, "closed", {}), ({"base": None}, "closed", {}),
                                  ({"base": {"ref": "release"}}, "closed", {}),
                                  ({"draft": True}, "draft", {}), ({"draft": None}, "draft_unread", {}),
                                  ({"draft": "false"}, "draft_unread", {}), ({"draft": 0}, "draft_unread", {}),
                                  ({"head": {"sha": head[:39]}}, "head", {}),
                                  ({"head": {"sha": head + "0"}}, "head", {}),
                                  ({"user": {"login": ""}}, "author", {}), ({"user": {"login": "the maker"}}, "author", {}),
                                  ({"head": {"sha": "e" * 40}}, "fetch", {"h": "e" * 40})):
            with self.subTest(record=record):
                self.serve(head, **record)
                self.refused(self.road("merge_group", self.group(self.base, cand)), key, **more)
        self.serve(head)
        r = self.road("merge_group", self.group(self.base, cand, ref="refs/heads/release/x"))
        self.refused(r, "branch"); self.assertEqual(r.calls, [])
        good = f"gh-readonly-queue/main/pr-{self.N}-{self.base}"
        for ref in (good.replace(f"pr-{self.N}-", f"pr-0{self.N}-"), good[:-1], good + "\n", good.upper(), good + "x",
                    good.replace("/main/", "/release/"), "", "refs/heads/" + good.replace(f"pr-{self.N}", "pr-\u0667"), "x/" + good):
            done = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), "number", "--ref", ref], capture_output=True,
                                  text=True, env=dict(own_env(), GITHUB_OUTPUT=put(self.dir, "out")))
            self.assertEqual((done.returncode, done.stdout.splitlines()[:1]), (1, [SAID["branch"]]), repr(ref))
            done = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), "group", "--ref", ref, "--pull", "none",
                                   "--base", self.base, "--head", cand], capture_output=True, text=True, cwd=self.dir, env=own_env())
            self.assertEqual((done.returncode, done.stdout.splitlines()), (1, [SAID["branch"]]), repr(ref))
            with open(os.path.join(self.dir, "out"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "")
        for ref in (good, "refs/heads/" + good):
            done = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), "number", "--ref", ref], capture_output=True,
                                  text=True, env=dict(own_env(), GITHUB_OUTPUT=put(self.dir, "out")))
            self.assertEqual(done.returncode, 0, done.stderr)
            with open(os.path.join(self.dir, "out"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), f"number={self.N}\n")

    def test_a_head_that_moved_after_entry_is_refused_and_no_status_is_read(self):
        self.N = 12
        head = self.pull()
        cand = self.squash(self.base, head)
        moved = git(self.work, "commit-tree", git(self.work, "rev-parse", "main^{tree}"), "-p", head, "-m", "pushed later")
        git(self.work, "update-ref", f"refs/pull/{self.N}/head", moved)
        self.serve(moved, statuses={moved: [status("success", "attacked", "reviewer-bot", moved)]})
        r = self.road("merge_group", self.group(self.base, cand))
        self.refused(r, "tree", h=moved, b=self.base)
        self.assertEqual(r.calls, [["api", f"repos/o/r/pulls/{self.N}"]])

    def test_a_group_of_two_or_a_group_built_on_another_entry_is_refused(self):
        head = self.pull()
        self.serve(head)
        two = self.squash(self.base, head, head)                                         # two parents
        self.refused(self.road("merge_group", self.group(self.base, two)), "parents", p=2)
        other = self.squash(self.start, head)                                            # one parent, not the base
        self.refused(self.road("merge_group", self.group(self.base, other)), "parent", p=self.start, b=self.base)
        # an unrelated branch (does not descend from main's tip) is refused by "base"
        git(self.work, "checkout", "-q", "--detach", self.start)
        unrelated = commit(self.work, "unrelated branch (#6)", **{"docs/b.md": "b\n"})
        git(self.work, "checkout", "-q", "main")
        self.group(self.start, unrelated, n=6)
        behind_unrelated = self.squash(unrelated, head)
        self.refused(self.road("merge_group", self.group(unrelated, behind_unrelated)), "base", b=unrelated, m=self.base)
        # a speculative predecessor touching road/ is refused by "predecessor_wall"
        wall_pred = self.plumbed(self.base, {"road/notes.md": "wall\n"}, "wall predecessor (#8)")
        self.group(self.base, wall_pred, n=8)
        behind_wall = self.squash(wall_pred, head)
        self.refused(self.road("merge_group", self.group(wall_pred, behind_wall)), "predecessor_wall", b=wall_pred, m=self.base)

    def test_a_candidate_gits_own_merge_cannot_build_is_refused_as_the_roads_binding(self):
        git(self.work, "checkout", "-q", "main")
        tip = commit(self.work, "main changes the line (#3)", **{"README.md": "b\n"})
        head = self.pull(files={"README.md": "c\n", "packages/spine/x.py": "2\n"})
        resolved = put(self.dir, "resolved", "b and c\n")
        blob = git(self.work, "hash-object", "-w", resolved)
        env = dict(own_env(), GIT_INDEX_FILE=os.path.join(self.dir, "index"))
        subprocess.run(["git", "-C", self.work, "read-tree", tip], check=True, env=env)
        subprocess.run(["git", "-C", self.work, "update-index", "--cacheinfo", f"100644,{blob},README.md"], check=True, env=env)
        tree = subprocess.run(["git", "-C", self.work, "write-tree"], check=True, env=env, capture_output=True, text=True).stdout.strip()
        cand = git(self.work, "commit-tree", tree, "-p", tip, "-m", "resolved by hand")
        self.serve(head)
        self.refused(self.road("merge_group", self.group(tip, cand)), "merge", h=head, b=tip)

    def test_a_read_of_githubs_record_that_fails_is_said_and_judges_nothing(self):
        head = self.pull()
        r = self.road("merge_group", self.group(self.base, self.squash(self.base, head)))  # nothing served: gh exits 1
        self.refused(r, "unread")
        self.assertEqual(r.calls, [["api", f"repos/o/r/pulls/{self.N}"]])

    def test_the_authors_own_record_never_counts_and_a_withdrawn_verdict_stops_the_group(self):
        head = self.pull()
        cand = self.squash(self.base, head)
        ok = [status("success", "attacked", "reviewer-bot", head), approval("success", "approved", "approver-bot", head)]
        for login, failing, words in (("Reviewer-Bot", "attack", "the named reviewer is the author of this pull request"),
                                      ("approver-bot", "approval", "the named approver is the author of this pull request")):
            with self.subTest(login=login):
                self.serve(head, login=login, statuses={head: ok})
                r = self.road("merge_group", self.group(self.base, cand))
                self.assertEqual(r.jobs["tier"][1]["author"], login)
                for job in ("attack", "approval"):
                    self.assertEqual(r.jobs[job][0], "failure" if job == failing else "success", r.jobs[job][3])
                self.assertIn(words, r.jobs[failing][2]); self.assertIn("left the merge queue", r.jobs[failing][2])
        self.serve(head, statuses={head: [status("pending", "cannot judge: x", "reviewer-bot", head),
                                          approval("failure", "refused", "approver-bot", head)] + ok})
        r = self.road("merge_group", self.group(self.base, cand))
        for job in ("attack", "approval"):
            result, _, summary, log = r.jobs[job]
            self.assertEqual(result, "failure", log)
            for part in LEFT:
                self.assertIn(part.format(h=head, what=job), summary)
            self.assertIn(f"records {'PASS' if job == 'attack' else 'GRANTED'} on {head} with `road/{job}_status.py --apply`", summary)
            self.assertNotIn("add a line that names", summary)

    def test_trust_narrowed_between_the_pull_requests_road_and_the_merge_is_read_at_the_groups_base(self):
        repo = os.path.join(self.dir, "repo")
        os.makedirs(repo); git(repo, "init", "-q", "-b", "main")
        start = commit(repo, "the start", **{"README.md": "x\n"})
        commit(repo, "first (#1)", **{"packages/spine/a.py": "1\n"})
        widened = commit(repo, "second (#2)", **{"packages/spine/a.py": "2\n"})  # two clean landings: PRODUCT widens
        git(repo, "checkout", "-q", "-b", "change")
        change = commit(repo, "a change cut here", **{"packages/spine/b.py": "new\n"})
        git(repo, "checkout", "-q", "main")
        narrowed = commit(repo, 'Revert "second (#2)"', **{"packages/spine/a.py": "1\n"})
        road = road_copy(os.path.join(self.dir, "r"), start)

        def plan(base, head, *more, code=0):
            out = put(self.dir, "out.txt")
            done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", "merge_group", *more,
                                   "--base", base, "--head", head, "--repo", repo], capture_output=True, text=True,
                                  env=dict(os.environ, GITHUB_OUTPUT=out))
            self.assertEqual(done.returncode, code, done.stdout + done.stderr)
            with open(out, encoding="utf-8") as fh:
                return dict(line.rstrip("\n").split("=") for line in fh), done.stdout
        squash = lambda base, head: git(repo, "commit-tree", git(repo, "merge-tree", "--write-tree", base, head).split("\n")[0],  # noqa: E731
                                        "-p", base, "-m", "a change (#3)")
        got, _ = plan(narrowed, squash(narrowed, change), "--for", "road", "--bound-head", change)
        self.assertEqual((got["attack"], got["attack_after_merge"], got["run_attack"], got["run_fast"]), ("true", "false", "true", "false"))
        got, _ = plan(widened, squash(widened, change), "--for", "road", "--bound-head", change)
        self.assertEqual((got["attack"], got["attack_after_merge"]), ("false", "true"))
        got, _ = plan(narrowed, squash(narrowed, change), "--mode", "QUEUE")  # checks.yml's own plan, unchanged
        self.assertEqual((got["run_fast"], got["run_attack"]), ("true", "false"))
        git(repo, "checkout", "-q", "--detach", narrowed)                    # the founder's twin guard judges a group too
        twin = commit(repo, "a twin", **{"Road/Tier.py": "1\n"})
        _, said = plan(narrowed, twin, "--for", "road", "--bound-head", twin, code=1)
        self.assertIn("the code-owner file cannot see 1 changed path(s)", said)
        for event in ("push", "pull_request"):
            done = subprocess.run([sys.executable, os.path.join(road, "decide.py"), "plan", "--event", event, "--mode", "QUEUE",
                                   "--for", "road", "--base", narrowed, "--head", twin, "--repo", repo], capture_output=True, text=True)
            self.assertEqual(done.returncode, 2, done.stdout + done.stderr)

    def test_the_harness_refuses_a_key_it_does_not_read_at_each_level(self):
        """Line B's Q-B1 and Q-B4: on GitHub `continue-on-error`, a top-level `defaults:` or `env:` changes what runs
        where the harness would run it as before. The harness reads road.yml as one tree and refuses a key outside
        ROAD_TABLE at each level, before anything runs."""
        text, cand = merge_group_road_yml(), self.squash(self.base, self.pull())
        group, perm, env = "        id: group\n", "      pull-requests: read\n", "          GROUP_SHA: ${{ github.event.merge_group.head_sha }}\n"
        for old, new, key in (("\njobs:\n", "\nenv:\n  SHELLOPTS: noexec\n\njobs:\n", "env"),
                              ("\njobs:\n", "\ndefaults:\n  run:\n    shell: bash\n\njobs:\n", "defaults"),
                              ("\njobs:\n", '\ndefaults: {run: {shell: "true {0}"}}\n\njobs:\n', "flow mapping"),
                              ("  merge_group:\n", "  merge_group:\n    types: [checks_requested]\n", "types"),
                              ("    branches: [ main ]\n", "    branches: [ main ]\n    paths: [ docs ]\n", "paths"),
                              ("  tier:\n    name: tier\n", "  tier:\n    name: tier\n    continue-on-error: true\n", "continue-on-error"),
                              ("  attack:\n    name: attack\n", "  attack:\n    name: attack\n    env:\n      X: y\n", "env"),
                              (perm, perm + "      actions: write\n", "actions"),
                              (group, group + "        continue-on-error: true\n", "continue-on-error"),
                              (group, group + "        shell: bash\n", "shell"),
                              ("          persist-credentials: false\n", "          repository: o/other\n          persist-credentials: false\n",
                               "repository"),
                              (env, env + "          SHELLOPTS: noexec\n", "SHELLOPTS"),
                              ("    needs: tier\n", "    needs: [tier, road]\n", "needs"),
                              ("          sparse-checkout: road\n          persist-credentials", "          sparse-checkout: .\n          persist-credentials", "with"),
                              ("uses: actions/setup-python@", "uses: actions/cache@", "uses")):
            with self.subTest(key=key, new=new):
                self.assertGreaterEqual(text.count(old), 1, old)
                with self.assertRaises(AssertionError) as caught:
                    through(text.replace(old, new, 1), self, "merge_group", self.group(self.base, cand))
                self.assertIn(key, str(caught.exception))

    def test_on_a_group_where_no_status_can_count_the_words_do_not_say_enqueue_again(self):
        """Line C's Q5: in a closed identity mode, or when the named reviewer or approver opened the pull request, no record
        on the head can count: a group's words must not send the maker to record one and enqueue again."""
        for who, author in ((NOBODY, "the-maker"), (BOT, "reviewer-bot"), (BOT, "")):
            for words in (decide.attack(True, False, [], who, SHA, author, True)[1],
                          decide.approval(True, [], who, SHA, author, True)[1]):
                self.assertTrue(words.startswith("This pull request has left the merge queue: "), words)
                self.assertIn(SAID["none"], words); self.assertNotIn("enqueue the pull request again", words)
        self.assertIn("enqueue the pull request again", decide.attack(True, False, [], BOT, SHA, "the-maker", True)[1])

    def test_each_verb_takes_only_its_own_options_and_a_group_never_takes_an_empty_author(self):
        listed = put(self.dir, "s.json", json.dumps([]))
        for argv in (["number", "--event", "merge_group"], ["group", "--mode", "QUEUE"], ["attack", "--ref", "x"],
                     ["approval", "--for", "road"], ["verdict", "--head", SHA], ["plan", "--pull", listed]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                decide.main(argv)
        for verb, flag in (("attack", ["--attack", "true", "--after", "false"]), ("approval", ["--approval", "true"])):
            argv = [verb, *flag, "--statuses", listed, "--head", SHA]
            for author, event, want in (("", "merge_group", 2), (" ", "merge_group", 2), ("x", "merge_queue", 2),
                                        ("the-maker", "merge_group", 1), ("the-maker", "pull_request_target", 1), ("the-maker", "", 1)):
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(decide.main(argv + ["--author", author, "--event", event]), want, (verb, author, event))


class Weekly(unittest.TestCase):
    """The page counts deferred tests from merged source and still replays saved input offline."""

    def test_week_end_counts_reuse_blobs_and_never_read_founder_paths_or_symlinks(self):
        marked_oid, plain_oid = "a" * 40, "b" * 40
        hidden_oid, link_oid = "c" * 40, "d" * 40
        marked_source = textwrap.dedent('''
            import unittest
            class Sample(unittest.IsolatedAsyncioTestCase):
                @unittest.expectedFailure
                async def testDeferred(self):
                    """EXPECTED_FAILURE: The fictional writer produces a receipt.
                    EXPECTED_FAILURE_PATH: packages/spine/writer.py
                    """
                    self.fail("fictional receipt missing")
        ''')
        files = [
            {"name": "test_marked.py", "mode": 33188, "oid": marked_oid},
            {"name": "test_plain.py", "mode": 33188, "oid": plain_oid},
            {"name": "test_DOSSIER.py", "mode": 33188, "oid": hidden_oid},
            {"name": "test_link.py", "mode": 40960, "oid": link_oid},
        ]
        first = weekly.T("2026-01-05T00:00:00Z")
        second = weekly.T("2026-01-12T00:00:00Z")
        third = weekly.T("2026-01-19T00:00:00Z")
        first_sha, second_sha, third_sha = "1" * 40, "2" * 40, "3" * 40
        with (patch.object(weekly, "gh", side_effect=[[{"sha": first_sha}], [{"sha": second_sha}], [{"sha": third_sha}]]) as api,
              patch.object(weekly, "graphql", side_effect=[
                  {"repository": {"object": {"entries": files[:1]}}},
                  {"repository": {"object": {"entries": files}}},
                  {"repository": {"object": {"entries": files[1:2]}}},
                  {"repository": {
                      "b0": {"text": marked_source, "isTruncated": False},
                      "b1": {"text": "", "isTruncated": False}}},
              ]) as query):
            self.assertEqual(weekly.fetch_expected_failure_counts([first, second, third]),
                             {"2026-01-05": 1, "2026-01-12": 1, "2026-01-19": 0})
        self.assertIn("until=2026-01-04T23:59:59Z", api.call_args_list[0].args[0][0])
        blob_query = query.call_args_list[-1].args[0]
        self.assertEqual(blob_query.count(marked_oid), 1)
        self.assertEqual(blob_query.count(plain_oid), 1)
        self.assertNotIn(hidden_oid, blob_query)
        self.assertNotIn(link_oid, blob_query)

    def test_the_weekly_pages_own_self_test_passes_and_makes_no_call(self):
        done = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "weekly.py"), "--self-test"],
                              capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})  # no gh on this PATH
        self.assertEqual(done.returncode, 0, done.stdout[-400:] + done.stderr[-400:])
        self.assertIn("self-test: OK", done.stdout)

class WeeklyComputeCredit(Tmp):
    def snapshot(self, **fields):
        return {"kind": "github-included-compute-credit-usd", "billing_account": "example-billing",
                "billing_month": "2026-06", "as_of": "2026-06-01T10:00:00Z",
                "used_usd": "80.00", "included_usd": "100.00", **fields}

    def reading(self, **fields):
        return {"repo": "example/work", "read_at": "2026-06-01T11:00:00Z", "runs_from": "2026-05-01",
                "calls": 0, "prs": [], "runs": [], "commits": {}, **fields}

    def report(self, snapshot=None, *, end="2026-06-01", read_at="2026-06-01T11:00:00Z",
               weeks=1, days=7, reading_fields=None):
        reading = put(self.dir, "reading.json", json.dumps(
            self.reading(read_at=read_at, **(reading_fields or {}))))
        args = ["--from", reading, "--end", end, "--days", str(days), "--weeks", str(weeks)]
        if snapshot is not None:
            credit = put(self.dir, "credit.json", json.dumps(snapshot))
            args += ["--compute-credit", credit]
        return subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "weekly.py"), *args],
                              capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})

    def credit_lines(self, report):
        return [line for line in report.stdout.splitlines() if "monthly included compute credit" in line]

    def test_alert_is_inclusive_and_accepts_monday_after_month_rollover(self):
        for used, code, status in [("79.90", 0, "quiet"), ("80.00", 1, "FIRED"), ("83.00", 1, "FIRED")]:
            with self.subTest(used=used):
                report = self.report(self.snapshot(used_usd=used))
                self.assertEqual(report.returncode, code, report.stdout + report.stderr)
                line, = self.credit_lines(report)
                self.assertIn("2026-06, billing account example-billing, as of 2026-06-01T10:00:00Z", line)
                self.assertIn(f"${used} of $100.00 used", line)
                self.assertTrue(line.endswith(status), line)

    def test_fractional_allowance_compares_unrounded_values(self):
        for used, code, state in (("0.999999999999", 0, "quiet"), ("1.00", 1, "FIRED")):
            with self.subTest(used=used):
                report = self.report(self.snapshot(used_usd=used, included_usd="1.25"))
                self.assertEqual(report.returncode, code, report.stderr)
                line, = self.credit_lines(report)
                self.assertTrue(line.endswith(state), line)

    def test_missing_owner_snapshot_is_unknown_for_old_offline_readings(self):
        report = self.report()
        self.assertEqual(report.returncode, 0, report.stderr)
        line, = self.credit_lines(report)
        self.assertIn("unknown", line)
        self.assertIn("--compute-credit", line)

    def test_stale_snapshot_flags_unknown_and_preserves_an_observed_threshold(self):
        for used, code in [("79.90", 0), ("83.00", 1)]:
            with self.subTest(used=used):
                report = self.report(self.snapshot(used_usd=used, as_of="2026-06-06T10:00:00Z"),
                                     end="2026-06-08", read_at="2026-06-08T11:00:00Z")
                self.assertEqual(report.returncode, code, report.stdout + report.stderr)
                line, = self.credit_lines(report)
                self.assertIn("unknown", line)
                self.assertIn("stale", line)
                self.assertEqual("FIRED" in line, code == 1)

    def test_wrong_units_future_and_invalid_amounts_are_unknown(self):
        for fields in [{"kind": "runner-minutes"}, {"as_of": "2026-06-01T11:00:01Z"},
                       {"billing_month": "2026-05"}, {"used_usd": "NaN"}, {"included_usd": "0"}]:
            with self.subTest(fields=fields):
                report = self.report(self.snapshot(**fields))
                self.assertEqual(report.returncode, 0, report.stdout + report.stderr)
                line, = self.credit_lines(report)
                self.assertIn("unknown", line)
                self.assertNotIn("quiet", line)

    def test_later_owner_snapshot_does_not_supply_an_earlier_week(self):
        report = self.report(self.snapshot(), weeks=2)
        self.assertEqual(report.returncode, 1, report.stdout + report.stderr)
        old, latest = self.credit_lines(report)
        self.assertIn("2026-05", old)
        self.assertIn("unknown", old)
        self.assertTrue(latest.endswith("FIRED"), latest)
        archived = self.report(self.snapshot(billing_month="2026-05", as_of="2026-06-01T00:00:00Z"),
                               read_at="2026-06-08T11:00:00Z")
        self.assertEqual(archived.returncode, 1, archived.stdout + archived.stderr)
        line, = self.credit_lines(archived)
        self.assertIn("2026-05, billing account example-billing", line)
        self.assertTrue(line.endswith("FIRED"), line)


    def test_a_disabled_schedule_and_an_overdue_slot_keep_their_exact_results(self):
        started = "2026-06-01T03:37:00Z"
        fields = {"runs_through": "2026-06-03", "expected_failure_counts": {"2026-06-03": 3},
                  "functional_activation": {"path": ".github/workflows/daily-functional.yml",
                                            "default_branch": "main", "state": "interrupted",
                                            "workflow_created_at": started, "landing_merged_at": started,
                                            "active_from": started}}
        report = self.report(self.snapshot(as_of="2026-06-02T23:00:00Z"),
                             end="2026-06-03", read_at="2026-06-03T11:00:00Z",
                             days=1, reading_fields=fields)
        self.assertEqual(report.returncode, 1, report.stderr)
        self.assertIn("interrupted on main (Actions workflow disabled)", report.stdout)
        self.assertIn("functional checks overdue: 1 (limit 0): FIRED", report.stdout)
        self.assertIn("test methods marked expected failure at week end  3", report.stdout)
        line, = self.credit_lines(report)
        self.assertTrue(line.endswith("FIRED"), line)

    def test_legacy_run_coverage_can_be_unknown_while_the_credit_alert_fires(self):
        report = self.report(self.snapshot(as_of="2026-06-02T23:00:00Z"),
                             end="2026-06-03", read_at="2026-06-03T11:00:00Z",
                             days=1, reading_fields={"functional_since": "2026-06-01"})
        self.assertEqual(report.returncode, 2, report.stderr)
        self.assertIn("2026-06-01 run evidence unavailable", report.stdout)
        self.assertNotIn("functional checks overdue", report.stdout)
        self.assertIn("unavailable in saved data", report.stdout)
        line, = self.credit_lines(report)
        self.assertTrue(line.endswith("FIRED"), line)

    def test_replay_uses_the_same_owner_file_without_storing_it_in_github_data(self):
        data = self.reading(read_at="2026-06-03T11:00:00Z", runs_through="2026-06-03")
        file = os.path.join(self.dir, "saved.json")
        credit = put(self.dir, "credit.json", json.dumps(self.snapshot(as_of="2026-06-02T23:00:00Z")))
        args = ["--end", "2026-06-03", "--days", "1"]
        with (patch.object(weekly, "fetch", return_value=dict(data)),
              patch.object(weekly, "fetch_expected_failure_counts", return_value={"2026-06-03": 4}),
              patch.object(weekly, "gh", side_effect=AssertionError("unexpected API request")),
              patch.object(weekly, "CALLS", 0), contextlib.redirect_stdout(io.StringIO()) as live):
            self.assertEqual(weekly.main([*args, "--data", file, "--functional-since", "2026-06-01",
                                          "--compute-credit", credit]), 1)
        with open(file, encoding="utf-8") as saved_file:
            saved = json.load(saved_file)
        self.assertEqual(saved, {**data, "functional_since": "2026-06-01",
                                 "expected_failure_counts": {"2026-06-03": 4}})
        with (patch.object(weekly, "gh", side_effect=AssertionError("replay is offline")),
              contextlib.redirect_stdout(io.StringIO()) as replay):
            self.assertEqual(weekly.main([*args, "--from", file, "--compute-credit", credit]), 1)
        self.assertEqual(replay.getvalue(), live.getvalue())
        with (patch.object(weekly, "gh", side_effect=AssertionError("replay is offline")),
              contextlib.redirect_stdout(io.StringIO()) as no_aggregate):
            self.assertEqual(weekly.main([*args, "--from", file]), 1)
        self.assertIn("functional checks overdue: 1 (limit 0): FIRED", no_aggregate.getvalue())
        self.assertIn("unknown (supply an owner reading with --compute-credit)", no_aggregate.getvalue())

    def test_live_microsecond_read_at_detects_latest_week_and_preserves_subsecond_as_of(self):
        import datetime
        utc = datetime.timezone.utc
        cases = (
            ("monday_rollover", datetime.datetime(2026, 6, 1, 11, 0, 0, 500000, tzinfo=utc),
             "2026-06-01", "2026-06-01T10:00:00Z", "85.00", 1, "FIRED"),
            ("mid_week_rollover", datetime.datetime(2026, 6, 3, 11, 0, 0, 482913, tzinfo=utc),
             "2026-06-01", "2026-06-03T10:55:00.482913Z", "90.00", 1, "FIRED"),
            ("mid_month_live", datetime.datetime(2026, 6, 10, 11, 0, 0, 500000, tzinfo=utc),
             "2026-06-08", "2026-06-10T10:55:00.250000Z", "82.00", 1, "FIRED"),
            ("mid_week_quiet", datetime.datetime(2026, 6, 3, 11, 0, 0, 482913, tzinfo=utc),
             "2026-06-01", "2026-06-03T10:55:00Z", "79.99", 0, "quiet"),
        )
        for label, now_dt, end_date, as_of_str, used, code, status in cases:
            with self.subTest(case=label):
                read_at_str = weekly.instant_text((now_dt, ""))
                report = self.report(
                    self.snapshot(billing_month="2026-06", as_of=as_of_str, used_usd=used),
                    end=end_date, read_at=read_at_str,
                )
                self.assertEqual(report.returncode, code, report.stdout + report.stderr)
                line, = self.credit_lines(report)
                expected_as_of = weekly.instant_text((weekly.T(as_of_str), ""))
                self.assertIn(f"2026-06, billing account example-billing, as of {expected_as_of}", line)
                self.assertTrue(line.endswith(status), line)

        # Sub-second as_of 1 microsecond past read_at is still rejected as outside reporting cutoff.
        future_micro = self.report(
            self.snapshot(billing_month="2026-06", as_of="2026-06-03T11:00:00.482914Z", used_usd="90.00"),
            end="2026-06-01", read_at="2026-06-03T11:00:00.482913Z",
        )
        self.assertEqual(future_micro.returncode, 0, future_micro.stdout + future_micro.stderr)
        line, = self.credit_lines(future_micro)
        self.assertIn("outside the reporting cutoff", line)

    def test_exact_24h_boundary_month_mismatch_account_pattern_and_default_window_edges(self):
        # Exactly 24h old is current (quiet, not stale); 24h + 1us is stale.
        at_24h = self.report(
            self.snapshot(used_usd="79.90", as_of="2026-06-07T11:00:00Z"),
            end="2026-06-08", read_at="2026-06-08T11:00:00Z",
        )
        self.assertEqual(at_24h.returncode, 0, at_24h.stdout + at_24h.stderr)
        line, = self.credit_lines(at_24h)
        self.assertTrue(line.endswith("quiet"), line)
        self.assertNotIn("stale", line)

        past_24h = self.report(
            self.snapshot(used_usd="79.90", as_of="2026-06-07T10:59:59.999999Z"),
            end="2026-06-08", read_at="2026-06-08T11:00:00Z",
        )
        self.assertEqual(past_24h.returncode, 0, past_24h.stdout + past_24h.stderr)
        line, = self.credit_lines(past_24h)
        self.assertIn("stale", line)
        self.assertIn("unknown", line)

        # June label with a May as_of is refused as outside the billing month.
        wrong_month = self.report(
            self.snapshot(billing_month="2026-06", as_of="2026-05-31T23:59:59Z", used_usd="90.00"),
            end="2026-06-01", read_at="2026-06-01T11:00:00Z",
        )
        self.assertEqual(wrong_month.returncode, 0, wrong_month.stdout + wrong_month.stderr)
        line, = self.credit_lines(wrong_month)
        self.assertIn("outside the reporting cutoff or billing month", line)

        # A newline or invalid billing account name is refused as incompatible.
        for bad_account in ("example-billing\ninjected", "-leading-dash", ""):
            with self.subTest(bad_account=bad_account):
                bad = self.report(self.snapshot(billing_account=bad_account))
                self.assertEqual(bad.returncode, 0, bad.stdout + bad.stderr)
                line, = self.credit_lines(bad)
                self.assertIn("incompatible owner reading", line)

        # Default runs across Monday midnight: --weeks 3 marks only the final page latest; --days 1 is not latest.
        import datetime
        utc = datetime.timezone.utc
        started = datetime.datetime(2026, 6, 7, 23, 58, tzinfo=utc)

        class Fixed(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return started if tz is None else started.astimezone(tz)

        fake_dt = types.ModuleType("datetime")
        fake_dt.__dict__.update(datetime.__dict__)
        fake_dt.datetime = Fixed
        credit = put(self.dir, "midnight_credit.json", json.dumps(
            self.snapshot(billing_month="2026-06", as_of="2026-06-07T23:50:00Z", used_usd="95.00")))
        reading = {"repo": "example/work", "read_at": "2026-06-08T00:00:30.250000Z",
                   "runs_from": "2026-05-01", "runs_through": "2026-06-08",
                   "calls": 0, "prs": [], "runs": [], "commits": {}}
        with (patch.object(weekly, "datetime", fake_dt),
              patch.object(weekly, "fetch", return_value=dict(reading)),
              patch.object(weekly, "fetch_expected_failure_counts", return_value={}),
              patch.object(weekly, "gh", side_effect=AssertionError("no call")),
              contextlib.redirect_stdout(io.StringIO()) as out):
            code = weekly.main(["--weeks", "3", "--functional-since", "2026-07-01", "--compute-credit", credit])
        lines = [l for l in out.getvalue().splitlines() if "monthly included compute credit" in l]
        self.assertEqual(code, 1, lines)
        self.assertEqual(len(lines), 3, lines)
        self.assertIn("2026-05", lines[0]); self.assertIn("unknown", lines[0])
        self.assertIn("2026-05", lines[1]); self.assertIn("unknown", lines[1])
        self.assertTrue(lines[2].endswith("FIRED"), lines[2])

        with (patch.object(weekly, "datetime", fake_dt),
              patch.object(weekly, "fetch", return_value=dict(reading)),
              patch.object(weekly, "fetch_expected_failure_counts", return_value={}),
              patch.object(weekly, "gh", side_effect=AssertionError("no call")),
              contextlib.redirect_stdout(io.StringIO()) as out):
            code = weekly.main(["--days", "1", "--functional-since", "2026-07-01", "--compute-credit", credit])
        lines = [l for l in out.getvalue().splitlines() if "monthly included compute credit" in l]
        self.assertEqual(code, 0, lines)
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("2026-05", lines[0]); self.assertIn("unknown", lines[0])


if __name__ == "__main__":
    sys.path.insert(0, ROOT)
    from road.test_handoff_shared_suite import SharedDiscovery
    unittest.main()
