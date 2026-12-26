"""`suite.py run --fail-early`, and the rule that a job is green only when every module it was dealt ran to its end.
    python3 road/test_fail_early.py

Every tree here is a toy. A module that must be stopped would run for 40 s and then write a file: the file's absence
shows that nothing waited for it, whatever the machine's speed. Standard library only."""
import contextlib
import io
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import suite  # noqa: E402

HEAD = '''
import atexit, os, signal, subprocess, sys, time, unittest
from pathlib import Path
FILES = Path(__file__).parent

def mark(name): (FILES / name).write_text(str(os.getpid()))

def wait_for(*names):
    for _ in range(600):
        if all((FILES / name).exists() for name in names):
            return
        time.sleep(0.05)
    raise RuntimeError(f"no {names}")

RUNS_ON = """
import sys, time
from pathlib import Path
end = time.monotonic() + 40
while time.monotonic() < end and Path(sys.argv[1]).parent.exists():
    time.sleep(0.05)
Path(sys.argv[1]).touch()
"""
def runs_on(name, **popen):  # a child that holds this process's output open until the toy tree is gone
    child = subprocess.Popen([sys.executable, "-c", RUNS_ON, FILES / name], **popen)
    (FILES / (name + ".pid")).write_text(str(child.pid))

class Case(unittest.TestCase):
'''
PASSES = "pass"
FAILS = "self.fail('fictional red')"
STOPS = "self._outcome.result.stop()"
SLOW = "mark('started'); time.sleep(40); mark('finished')"


def module(*tests):
    return HEAD + "".join(f"    def test_{i}(self):\n{textwrap.indent(textwrap.dedent(t).strip(), ' ' * 8)}\n"
                          for i, t in enumerate(tests, 1))


def alive(file):
    pid = int(file.read_text())
    for _ in range(100):  # an ended child of an ended process is gone once init has reaped it
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        time.sleep(0.05)
    return True


class FailEarly(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def tree(self, label, weights, modules):
        """A toy tree with its own weights file; the folder of its tests is where its modules leave their files."""
        self.files = self.root / label / suite.TESTS
        self.files.mkdir(parents=True)
        for package in (self.files, self.files.parent, self.files.parent.parent):
            (package / "__init__.py").touch()
        for name, source in modules.items():
            (self.files / f"{name}.py").write_text(source, encoding="utf-8")
        table = self.root / label / "weights.tsv"
        table.write_text("".join(f"{m}\t{s}\n" for m, s in weights.items()), encoding="utf-8")
        self.enterContext(patch.object(suite, "WEIGHTS", str(table)))
        return self.root / label

    def job(self, label, weights, workers=1, fail_early=True, **modules):
        """-> (exit code, what the job printed, the modules it timed, the modules it says did not finish)"""
        tree = self.tree(label, weights, modules)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = suite.cmd_run(tree, "1/1", workers=workers, fail_early=fail_early)
        lines = out.getvalue().splitlines()
        timed = [line.split("\t")[1] for line in lines if line.startswith(suite.MARK + "\t")]
        left = [line.partition(" did not finish: ")[2].split() for line in lines if line.startswith("suite: job 1 of 1 did")]
        self.assertLessEqual(len(left), 1, out.getvalue())
        self.assertEqual(sorted(timed + sum(left, [])), sorted(modules), out.getvalue())
        return code, out.getvalue(), timed, sum(left, [])

    def test_the_first_red_module_ends_the_job_and_shows_all_its_failures(self):
        weights = {"test_slow_a": 50, "test_slow_b": 49, "test_later": 30, "test_red": 2}
        slow = "atexit.register(mark, 'removed_{0}'); mark('started_{0}'); time.sleep(40); mark('finished_{0}')"
        code, said, timed, left = self.job(
            "red", weights, workers=3,
            test_red=module("wait_for('started_a', 'started_b'); self.fail('fictional red')", "self.fail('second red')"),
            test_later=module("mark('later')"),
            test_slow_a=module(slow.format("a")), test_slow_b=module(slow.format("b")))
        self.assertEqual((code, timed, sorted(left)), (1, ["test_red"], ["test_later", "test_slow_a", "test_slow_b"]))
        self.assertIn("AssertionError: fictional red", said)
        self.assertIn("AssertionError: second red", said)
        self.assertRegex(said, r"modules=4 tests=2 .* exits=-2,-2,1 FAIL")
        # The interrupted workers ran their exit handlers, where the test helper removes its database.
        self.assertEqual(sorted(p.name for p in self.files.glob("*_[ab]") if "started" not in p.name),
                         ["removed_a", "removed_b"])
        self.assertFalse((self.files / "later").exists())

    def test_each_process_runs_its_group_shortest_first_and_a_module_without_a_weight_before_the_rest(self):
        weights = {"big": 300.0, "mid": 150.0, "b": 2.0, "a": 2.0, "test_h": 360.0, "test_h.C.test_l": 120.0, "test_h:remaining": 240.0}
        want = ["new_1", "new_2", "a", "b", "test_h.C.test_l", "mid", "test_h:remaining", "big"]  # a unit by its own seconds
        self.assertEqual(suite.shortest_first(want[::-1], weights), want)
        self.assertEqual(suite.shortest_first(["big", "test_h", "mid"], weights), ["mid", "big", "test_h"])
        code, said, _timed, _left = self.job(
            "order", {"test_a": 9, "test_b": 5},
            **{name: module(f"open(FILES / 'order', 'a').write({name + ' '!r})") for name in ("test_a", "test_b", "test_c")})
        self.assertEqual((code, (self.files / "order").read_text()), (0, "test_c test_b test_a "))
        self.assertIn("process 1 of 1: 3 modules: test_c test_b test_a\n", said)

    def test_what_ignores_the_interrupt_is_killed(self):
        ignore = "signal.signal(signal.SIGINT, signal.SIG_IGN)"
        child = f"runs_on('child', stdout=subprocess.DEVNULL, preexec_fn=lambda: {ignore})\n"
        for who, starts, grace, exits in (("worker", f"{ignore}; runs_on('child')\n", 1, "-9,1"),
                                          ("its-child", child, suite.STOP_GRACE, "-2,1")):
            with self.subTest(who), patch.object(suite, "STOP_GRACE", grace):
                code, said, _timed, left = self.job(
                    who, {"test_red": 2, "test_stubborn": 45}, workers=2,
                    test_red=module("wait_for('started'); self.fail('fictional red')"),
                    test_stubborn=module("self.fail('second red')", starts + SLOW))
                self.assertEqual((code, left), (1, ["test_stubborn"]))
                self.assertIn(f"exits={exits} FAIL", said)
                self.assertEqual(said.count("AssertionError: second red"), 1, said)
                self.assertFalse(alive(self.files / "child.pid"))
                self.assertFalse((self.files / "finished").exists())

    def test_a_process_that_a_test_left_in_its_own_session_cannot_hold_the_job(self):
        # It keeps the worker's output open: a reader that waits for the end of the output waits for that process.
        self.enterContext(patch.object(suite, "STOP_GRACE", 1))
        leaves = "runs_on('orphan', start_new_session=True)\n"
        red = "wait_for('started', 'orphan.pid'); self.fail('fictional red')"
        for owner, tests in (("the sibling", {"test_red": red, "test_slow": leaves + SLOW}),
                             ("the red module", {"test_red": leaves + red, "test_slow": SLOW})):
            with self.subTest(owner):
                code, said, timed, left = self.job(owner, {"test_red": 2, "test_slow": 45}, workers=2,
                                                   **{name: module(test) for name, test in tests.items()})
                self.assertEqual((code, timed, left), (1, ["test_red"], ["test_slow"]))
                self.assertRegex(said, r"exits=-\d,1 FAIL")
                self.assertFalse((self.files / "orphan").exists(), "the job waited for that process to end")

    def test_an_interrupt_cuts_neither_a_second_red_module_s_report_nor_the_removal_of_a_database(self):
        # Both halves run with interrupts ignored, as a shell starts a job in the background.
        self.addCleanup(signal.signal, signal.SIGINT, signal.signal(signal.SIGINT, signal.SIG_IGN))
        removes = "atexit.register(lambda: (mark('removing'), time.sleep(2), mark('removed')))\n"
        for label, sibling, seen, exits in (("second-red", FAILS, "removing", "1,1"),
                                            ("background", SLOW, "started", "-2,1"),
                                            ("own-interrupt", "raise KeyboardInterrupt", "removing", "-2,1")):
            with self.subTest(label):
                code, said, _timed, _left = self.job(
                    label, {"test_red": 2, "test_sibling": 45}, workers=2,
                    test_red=module(f"wait_for({seen!r}); self.fail('first red')"), test_sibling=module(removes + sibling))
                self.assertEqual(code, 1)
                self.assertIn(f"exits={exits} FAIL", said)
                self.assertEqual("AssertionError: fictional red" in said, sibling == FAILS)
                self.assertTrue((self.files / "removed").exists(), said)

    def test_a_sibling_that_is_already_red_says_why_before_it_ends(self):
        killed = "try: mark('started'); time.sleep(40)\nexcept BaseException: os.kill(os.getpid(), signal.SIGKILL)"
        for label, then, exits in (("interrupted", SLOW, "-2,1"), ("killed-on-its-way-out", killed, "-9,1")):
            with self.subTest(label):
                code, said, timed, left = self.job(
                    label, {"test_red": 2, "test_sibling": 45}, workers=2,
                    test_red=module("wait_for('started'); self.fail('first red')"),
                    test_sibling=module("self.fail('second red')", then))
                self.assertEqual((code, timed, left), (1, ["test_red"], ["test_sibling"]))
                self.assertEqual(said.count("AssertionError: second red"), 1, said)
                self.assertIn(f"exits={exits} FAIL", said)

    def test_a_test_may_interrupt_itself_and_pass_with_the_flag_as_without(self):
        # packages/spine/tests/test_stopped_beat_alarm.py does. asyncio.run cancels its coroutine only when it finds
        # Python's own handler in place. The worker of a job without the flag keeps what it inherits, and a shell starts a
        # job in the background with interrupts ignored: here the worker starts with the default.
        self.addCleanup(signal.signal, signal.SIGINT, signal.signal(signal.SIGINT, signal.default_int_handler))
        interrupts = "os.kill(os.getpid(), signal.SIGINT); "
        coroutine = (f"import asyncio\nasync def cancelled():\n    try: {interrupts}await asyncio.sleep(5)\n"
                     "    except asyncio.CancelledError: pass\nasyncio.run(cancelled())")
        catches = f"with self.assertRaises(KeyboardInterrupt): {interrupts}time.sleep(5)"
        for label, test in (("test", catches), ("coroutine", coroutine)):
            for fail_early in (False, True):
                with self.subTest(label, fail_early=fail_early):
                    code, said, timed, left = self.job(
                        f"{label}-{fail_early}", {"test_a": 1, "test_b": 2}, fail_early=fail_early,
                        test_a=module(test, "mark('next_test')"), test_b=module("mark('next_module')"))
                    self.assertEqual((code, sorted(timed), left), (0, ["test_a", "test_b"], []), said)
                    self.assertEqual(len(list(self.files.glob("next_*"))), 2)

    def test_the_test_above_is_green_also_when_it_is_started_with_interrupts_ignored(self):
        self.addCleanup(signal.signal, signal.SIGINT, signal.signal(signal.SIGINT, signal.SIG_IGN))
        result = unittest.TestResult()
        type(self)("test_a_test_may_interrupt_itself_and_pass_with_the_flag_as_without").run(result)
        self.assertEqual((result.testsRun, result.failures, result.errors), (1, [], []))

    def test_a_module_that_swallows_the_interrupt_did_not_finish_and_no_other_starts(self):
        test = "try: mark('started'); time.sleep(40)\nexcept BaseException: pass"
        coroutine = ("import asyncio\nasync def waits():\n    try: mark('started'); await asyncio.sleep(40)\n"
                     "    except asyncio.CancelledError: pass\nasyncio.run(waits())")
        reset = ("import asyncio\nloop = asyncio.new_event_loop(); loop.add_signal_handler(signal.SIGINT, int)\n"
                 "loop.remove_signal_handler(signal.SIGINT); loop.close()\n")
        handles = ("seen = []; signal.signal(signal.SIGINT, lambda *_: seen.append(1)); mark('started')\n"
                   "end = time.monotonic() + 40\nwhile not seen and time.monotonic() < end: time.sleep(0.05)")
        for label, swallows in (("test", test), ("coroutine", coroutine), ("handler-reset", reset + test),
                                ("own-handler", handles)):
            with self.subTest(label):
                code, said, timed, left = self.job(
                    label, {"test_red": 100, "test_cut": 30, "test_next": 40}, workers=2,
                    test_red=module("wait_for('started'); self.fail('fictional red')"),
                    test_cut=module(swallows, "mark('next_test')"), test_next=module("mark('next_module')"))
                self.assertEqual((code, timed, left), (1, ["test_red"], ["test_cut", "test_next"]))
                self.assertIn("exits=1,-2 FAIL", said)
                self.assertEqual(list(self.files.glob("next_*")), [])

    def test_a_job_is_green_only_when_every_module_ran_to_its_end(self):
        leaves = "print('\\nRan 1 test in 0.000s', flush=True); os._exit(0)"
        for label, first, second in (("red-after", (STOPS,), (FAILS,)), ("green-after", (STOPS,), (PASSES,)),
                                     ("own-tests-left", (STOPS, FAILS), None), ("exit-zero", (leaves,), (PASSES,))):
            modules = {"test_a": module(*first), **({"test_b": module(*second)} if second else {})}
            for fail_early in (False, True):
                with self.subTest(label, fail_early=fail_early):
                    code, said, timed, left = self.job(f"{label}-{fail_early}", dict.fromkeys(modules, 2),
                                                       fail_early=fail_early, **modules)
                    self.assertEqual((code, timed, left), (1, [], list(modules)))
                    self.assertIn("tests=1 ", said)
                    self.assertIn("exits=1 FAIL", said)
                    # road/check-fast reads the group itself.
                    code, _ran, per, kept = suite.run_group(self.files.parents[2], list(modules), echo=None)
                    self.assertEqual((code, per, kept[-1]), (1, {}, f"did not finish: {' '.join(modules)}"))

    def test_the_weights_take_no_number_from_a_module_that_did_not_finish(self):
        for fail_early, first in ((True, FAILS), (False, STOPS)):
            with self.subTest(fail_early=fail_early):
                _code, said, timed, left = self.job(f"weights-{fail_early}", {"test_a": 70, "test_b": 70},
                                                    fail_early=fail_early, test_a=module(first), test_b=module(PASSES))
                (self.root / "log").write_text(said, encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    suite.cmd_weights(None, [str(self.root / "log")])
                got = suite.read_weights()
                self.assertEqual({m for m in got if got[m] == 70}, set(left))
                self.assertEqual({m for m in got if got[m] < 70}, set(timed))

    def test_a_green_job_runs_the_same_modules_and_tests_with_the_flag_as_without(self):
        weights = {"test_a": 9, "test_b": 5, "test_c": 4, "test_d": 1}
        modules = {name: module(PASSES, "self.skipTest('fictional')", "print('no newline', end='')")
                   for name in (*weights, "test_new")}
        seen = []
        for fail_early in (False, True):
            code, said, timed, left = self.job(f"green-{fail_early}", weights, workers=3, fail_early=fail_early, **modules)
            self.assertEqual((code, left), (0, []))
            self.assertRegex(said, r"processes=3 modules=5 tests=15 .* exits=0,0,0 ok")
            groups = [set(line.split(": ")[-1].split()) for line in said.splitlines() if ", process " in line]
            tests = sorted(line.partition("] ")[2] for line in said.splitlines() if " (packages.spine.tests." in line)
            seen.append((groups, sorted(timed), tests))
        self.assertEqual(len(seen[0][2]), 15)
        self.assertEqual(*seen)

    def test_an_interrupt_of_the_job_ends_its_workers(self):
        self.addCleanup(signal.signal, signal.SIGINT, signal.signal(signal.SIGINT, signal.default_int_handler))
        for number in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(number.name):
                removes = "child = subprocess.Popen(['sleep', '40'])\natexit.register(lambda: mark(f'removed{child.wait()}'))\n"
                tree = self.tree(number.name, {}, {"test_slow": module(removes + SLOW)})
                job = subprocess.Popen([sys.executable, str(HERE / "suite.py"), "run", "--tree", str(tree), "--fail-early"],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.addCleanup(job.wait)
                self.addCleanup(job.kill)
                while not (self.files / "started").exists():
                    self.assertIsNone(job.poll(), "the job ended before its test began")
                    time.sleep(0.05)
                job.send_signal(number)
                self.assertNotEqual(job.wait(), 0)
                self.assertFalse(alive(self.files / "started"))
                self.assertTrue((self.files / "removed-2").exists(), "its child was not interrupted")
                self.assertFalse((self.files / "finished").exists())

    def test_the_flag_is_for_run_and_not_for_a_receipt(self):
        tree = self.tree("refused", {}, {"test_a": module(PASSES)})
        receipts = self.root / "receipts"
        for words in (["run", "--receipt-dir", str(receipts)], ["list"], ["weights"], ["fixed"]):
            with self.subTest(words[0]):
                ran = subprocess.run([sys.executable, str(HERE / "suite.py"), *words, "--tree", str(tree), "--fail-early"],
                                     capture_output=True, text=True)
                self.assertEqual((ran.returncode, ran.stdout), (2, ""))
                self.assertIn("--fail-early is for run, without --receipt-dir", ran.stderr)
        with self.assertRaises(ValueError):
            suite.cmd_run(tree, "1/1", receipt_dir=receipts, fail_early=True)
        self.assertFalse(receipts.exists())


if __name__ == "__main__":
    unittest.main()
