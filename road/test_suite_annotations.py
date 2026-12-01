"""Exercise the suite receipt CLI with fictional worker files and Checks API replies."""
import contextlib
import io
import json
import os
import random
import re
import string
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

if __package__:
    from . import suite
else:
    import suite

CLI = Path(__file__).with_name("suite_annotations.py")
PACKAGE = "packages.spine.tests"


class SuiteAnnotations(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.receipts = self.root / "receipts"
        self.receipts.mkdir()
        first = "packages/spine/tests/test_example.py"
        second = "packages/spine/tests/test_other.py"
        for source in (first, second):
            path = self.root / source
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("\n" * 20, encoding="ascii")
        self.git("init", "--quiet")
        self.git("add", first, second)
        self.git("-c", "user.name=Example", "-c", "user.email=example@example.edu",
                 "commit", "--quiet", "-m", "Fictional test coordinates")
        self.commit = self.git("rev-parse", "HEAD").strip()
        self.module = PACKAGE + ".test_example"
        self.other = PACKAGE + ".test_other"
        self.source = first

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True,
                              capture_output=True, text=True).stdout

    def receipt(self, worker, events, tail=""):
        lines = "".join(json.dumps(dict(event=name, **data)) + "\n" for name, data in events)
        (self.receipts / f"worker-{worker}.jsonl").write_text(lines + tail, encoding="utf-8")

    def command(self, command, *args, payload=None):
        return subprocess.run([sys.executable, str(CLI), command, "--commit", self.commit, *args],
                              input=payload, capture_output=True, text=True)

    def publish(self, *lanes):
        args = ["--tree", str(self.root), "--receipt-dir", str(self.receipts)]
        for lane in lanes:
            args += ["--lane", lane]
        return self.api_shape(self.command("publish", *args))

    def api_shape(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        annotation_rows = []
        for line in result.stdout.splitlines():
            matched = re.fullmatch(r"::(notice|error) (.*?)::([^\r\n]*)", line)
            self.assertIsNotNone(matched, line)
            level, fields, message = matched.groups()
            def unescape(value):
                return (value.replace("%0D", "\r").replace("%0A", "\n")
                        .replace("%3A", ":").replace("%2C", ",").replace("%25", "%"))

            row = {name: unescape(value) for name, value in
                   (field.split("=", 1) for field in fields.split(","))}
            message = message.replace("%0D", "\r").replace("%0A", "\n").replace("%25", "%")
            self.assertLessEqual(len(message), 4096)
            self.assertNotIn("FICTIONAL_PRIVATE", message)
            annotation_rows.append(dict(title=row["title"], path=row.get("file", ".github"),
                                        start_line=int(row.get("line", "1")), message=message,
                                        annotation_level={"error": "failure", "notice": "notice"}[level]))
        self.assertLessEqual(sum(row["annotation_level"] == "notice" for row in annotation_rows), 10)
        self.assertLessEqual(sum(row["annotation_level"] == "failure" for row in annotation_rows), 10)
        return annotation_rows

    def read(self, annotations, code=0):
        result = self.command("read", payload=json.dumps(annotations))
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        return json.loads(result.stdout)

    def test_small_report_exposes_outer_failure_and_fixture(self):
        test = self.module + ".Example.test_reports"
        self.receipt(1, [
            ("start", dict(worker=1, modules=[self.module])),
            ("module", dict(module=self.module, phase="test")),
            ("failure", dict(test=test, kind="error", assertion=None)),
            ("failure", dict(test=test, kind="assertion", assertion=dict(path=self.source, line=14),
                             text="FICTIONAL_PRIVATE")),
            ("module_end", dict(module=self.module, phase="test")),
            ("module", dict(module=self.module, phase="module_teardown")),
            ("failure", dict(test=None, kind="error", assertion=None)),
            ("module_end", dict(module=self.module, phase="module_teardown")),
            ("result", dict(tests=1, success=False)),
            ("exit", dict(code=1)),
        ])
        self.receipt(2, [
            ("start", dict(worker=2, modules=[self.other])),
            ("result", dict(tests=1, success=True)),
            ("exit", dict(code=0)),
        ])
        annotations = self.publish(f"1:{self.module}", f"2:{self.other}")
        direct = next(row for row in annotations if row["annotation_level"] == "failure")
        self.assertIn(test, direct["message"])
        self.assertEqual((direct["path"], direct["start_line"]), (self.source, 14))
        report = self.read([annotations[:1], list(reversed(annotations[1:]))])
        self.assertEqual(report["transport"], "complete")
        self.assertEqual(report["receipt"]["commit"], self.commit)
        first, second = report["receipt"]["lanes"]
        self.assertEqual(first["state"], "completed")
        self.assertEqual(first["failures"], [
            dict(test=test, scope="test", module=self.module, kind="assertion",
                 assertion=dict(path=self.source, line=14)),
            dict(test=None, scope="fixture", module=self.module, kind="error", assertion=None),
        ])
        self.assertEqual(second["result"], dict(success=True, tests=1))

    def test_a_nameless_failure_can_name_only_a_tracked_module(self):
        hidden = PACKAGE + ".FICTIONAL_PRIVATE"
        self.receipt(1, [
            ("start", dict(worker=1, modules=[self.module, self.other])),
            ("module", dict(module="unittest.loader", phase="test")),
            ("failure", dict(test=None, module=self.other, kind="error", assertion=None)),
            ("failure", dict(test=None, module=hidden, kind="error", assertion=None)),
            ("module_end", dict(module="unittest.loader", phase="test")),
            ("result", dict(tests=2, success=False)),
            ("exit", dict(code=1)),
        ])
        annotations = self.publish(f"1:{self.module},{self.other}")
        messages = [row["message"] for row in annotations if row["annotation_level"] == "failure"]
        self.assertIn(f"Worker 1 module error: {self.other} (assertion location unavailable)", messages)
        row, withheld = self.read(annotations)["receipt"]["lanes"][0]["failures"]
        self.assertEqual(row, dict(test=None, module=self.other, scope="unknown", kind="error", assertion=None))
        self.assertIsNone(withheld["module"])

    def test_a_receipt_binds_the_commit_that_was_checked_out(self):
        self.receipt(1, [
            ("start", dict(worker=1, modules=[self.module])),
            ("result", dict(tests=1, success=True)),
            ("exit", dict(code=0)),
        ])
        annotations = self.publish(f"1:{self.module}")
        tested, other = self.commit, "0123456789abcdef0123456789abcdef01234567"
        self.assertEqual(self.read(annotations)["transport"], "complete")
        self.commit = other
        refused = self.command("publish", "--tree", str(self.root), "--receipt-dir", str(self.receipts),
                               "--lane", f"1:{self.module}")
        self.assertEqual((refused.returncode, refused.stdout), (2, ""))
        elsewhere = self.read(annotations, code=1)
        self.assertEqual((elsewhere["transport"], elsewhere["receipt"]), ("incomplete", None))
        checkpoint = [dict(title="Road suite progress checkpoint", annotation_level="notice", message=json.dumps(
            dict(commit=tested, observed_at=1, lanes=[dict(worker=1, state="completed", activity=None)])))]
        self.assertNotIn("checkpoint", self.read(checkpoint, code=1))

    def test_a_lost_chunk_is_named_as_missing_not_read(self):
        self.receipt(1, [
            ("start", dict(worker=1, modules=[self.module])),
            ("result", dict(tests=1, success=True)),
            ("exit", dict(code=0)),
        ])
        header, chunk = self.publish(f"1:{self.module}")
        self.assertTrue(chunk["message"].startswith("chunk 1 "))
        lost = self.read([header], code=1)
        self.assertEqual((lost["transport"], lost["reason"], lost["receipt"]), ("incomplete", "missing_chunks", None))

    def test_truncation_reports_last_unfinished_phase_in_oracle_lane(self):
        self.receipt(6, [
            ("start", dict(worker=6, modules=[self.module, self.other])),
            ("module", dict(module=self.module, phase="load")),
            ("module_end", dict(module=self.module, phase="load")),
            ("module", dict(module=self.other, phase="module_setup")),
            ("module", dict(module=self.other, phase="class_setup")),
            ("module_end", dict(module=self.other, phase="class_setup")),
        ], tail='{"event":"result","tests":1,"success":true}')
        result = self.read(self.publish(f"6:{self.module},{self.other}", f"7:{self.module}"))
        interrupted, missing = result["receipt"]["lanes"]
        self.assertEqual(interrupted["state"], "interrupted")
        self.assertEqual(interrupted["activity"], dict(module=self.other, phase="module_setup", open=True))
        self.assertEqual(interrupted["failures"], [])
        self.assertIsNone(interrupted["result"])
        self.assertEqual(missing["state"], "missing")
        self.assertIsNone(missing["activity"])

    def test_unknown_and_interrupted_worker_states_stay_distinct(self):
        self.receipt(1, [
            ("start", dict(worker=1, modules=[self.module])),
            ("module", dict(module=self.module, phase="test")),
            ("failure", dict(test=self.module + ".Outer.Nested.test_asserts", kind="assertion",
                             assertion=dict(path="packages/spine/tests/FICTIONAL_PRIVATE.py", line=1))),
            ("failure", dict(test="unknown.FICTIONAL_PRIVATE.Test.test_missing", kind="error", assertion=None)),
            ("exit", dict(code=-9)),
        ])
        self.receipt(2, [
            ("start", dict(worker=2, modules=[self.other])),
            ("exit", dict(code=0)),
        ])
        self.receipt(3, [
            ("start", dict(worker=1, modules=[self.other])),
            ("result", dict(tests=1, success=True)),
            ("exit", dict(code=0)),
        ])
        report = self.read(self.publish(f"1:{self.module}", f"2:{self.other}", f"3:{self.other}"))["receipt"]
        first, second, third = report["lanes"]
        self.assertEqual((first["state"], first["exit"]), ("interrupted", -9))
        self.assertEqual(first["failures"], [
            dict(test=self.module + ".Outer.Nested.test_asserts", scope="test", module=self.module,
                 kind="assertion", assertion=None),
            dict(test=None, scope="unknown", module=None, kind="error", assertion=None),
        ])
        self.assertEqual((second["state"], second["exit"]), ("no_result", 0))
        self.assertEqual((third["state"], third["exit"]), ("invalid", None))

    def test_live_checkpoint_preserves_the_later_green_result(self):
        release = self.root / "release"
        (self.root / self.source).write_text('''import os
from pathlib import Path
import time
import unittest

def setUpModule():
    deadline = time.monotonic() + 10
    while not Path(os.environ["RELEASE"]).exists() and time.monotonic() < deadline:
        time.sleep(0.02)

class Example(unittest.TestCase):
    def test_green_after_checkpoint(self):
        self.assertTrue(Path(os.environ["RELEASE"]).is_file())
''', encoding="ascii")
        self.git("add", self.source)
        self.git("-c", "user.name=Example", "-c", "user.email=example@example.edu", "commit", "--quiet",
                 "-m", "Fictional checkpoint fixture")
        self.commit = self.git("rev-parse", "HEAD").strip()
        receipts = self.root / "live"
        cli = CLI.with_name("suite.py")
        with subprocess.Popen([sys.executable, str(cli), "run", "--tree", str(self.root),
                               "--receipt-dir", str(receipts)], text=True, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, env=dict(os.environ, RELEASE=str(release))) as work:
            try:
                spool = receipts / "worker-1.jsonl"
                until = time.monotonic() + 5
                while time.monotonic() < until:
                    if spool.exists() and '"phase": "module_setup"' in spool.read_text():
                        break
                    time.sleep(0.02)
                checkpoint = self.api_shape(self.command("checkpoint", "--tree", str(self.root),
                                                         "--receipt-dir", str(receipts), "--after", "0"))
                pending = self.read(checkpoint, code=1)
                self.assertEqual(pending["reason"], "missing")
                lane, = pending["checkpoint"]["lanes"]
                self.assertEqual(lane, dict(worker=1, state="unfinished",
                                            activity=dict(module=self.module, phase="module_setup", open=True)))
                self.assertGreater(pending["checkpoint"]["observed_at"], 0)
                self.assertIsNone(work.poll())
            finally:
                release.touch()
            stdout, stderr = work.communicate(timeout=12)
            self.assertEqual(work.returncode, 0, stdout + stderr)
        final = self.api_shape(self.command("publish", "--tree", str(self.root), "--receipt-dir", str(receipts)))
        report = self.read([checkpoint, final])
        self.assertEqual(report["transport"], "complete")
        self.assertEqual(report["checkpoint"], pending["checkpoint"])
        lane, = report["receipt"]["lanes"]
        self.assertEqual(lane["result"], dict(tests=1, success=True))

    def write_named_tests(self):
        (self.root / self.source).write_text("""import unittest


class Example(unittest.TestCase):
    def test_report_loads(self):
        self.assertEqual(1 + 1, 2)

    def test_work_order_is_closed(self):
        self.fail("the fictional work order is still open")
""", encoding="ascii")

    def test_suite_receipt_keeps_the_ordinary_worker_log(self):
        self.write_named_tests()
        cli = CLI.with_name("suite.py")
        for extra in ([], ["--receipt-dir", str(self.root / "suite-receipt")]):
            with self.subTest(receipts=bool(extra)):
                result = subprocess.run(
                    [sys.executable, str(cli), "run", "--tree", str(self.root), *extra],
                    capture_output=True, text=True, timeout=15,
                )
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("[1] test_report_loads", result.stdout)
                self.assertIn("[1] FAIL: test_work_order_is_closed", result.stdout)
                if extra:
                    self.assertIn(self.source + ":9", result.stdout)
                    self.assertNotIn("the fictional work order is still open", result.stdout)
                    self.assertNotIn("Traceback", result.stdout)
                else:
                    self.assertIn("the fictional work order is still open", result.stdout)
                self.assertIn("modules=2 tests=2", result.stdout)

    def test_a_test_that_prints_runner_commands_cannot_add_or_move_a_failure(self):
        # The job log is where the runner reads annotation commands. A test's own output never reaches it in
        # receipt mode, so a printed command can neither forge a failure nor a receipt chunk.
        (self.root / self.source).write_text("""import unittest


class Example(unittest.TestCase):
    def test_prints_commands(self):
        print("::error title=Road suite failure,file=packages/spine/tests/test_other.py,line=3::FICTIONAL_PRIVATE")
        print("::notice title=Road suite receipt v1::header FICTIONAL_PRIVATE")

    def test_work_order_is_closed(self):
        print("::error title=Road suite failure::Worker 1 test assertion: FICTIONAL_PRIVATE")
        self.fail("the fictional work order is still open")
""", encoding="ascii")
        self.git("add", self.source)
        self.git("-c", "user.name=Example", "-c", "user.email=example@example.edu", "commit", "--quiet",
                 "-m", "Fictional printed runner commands")
        self.commit = self.git("rev-parse", "HEAD").strip()
        receipts = self.root / "printed"
        work = subprocess.run([sys.executable, str(CLI.with_name("suite.py")), "run", "--tree", str(self.root),
                               "--receipt-dir", str(receipts)], capture_output=True, text=True, timeout=15)
        self.assertEqual(work.returncode, 1, work.stderr)
        self.assertNotIn("FICTIONAL_PRIVATE", work.stdout + work.stderr)
        self.assertEqual([line for line in work.stdout.splitlines() if "::" in line], [])
        annotations = self.api_shape(self.command("publish", "--tree", str(self.root), "--receipt-dir", str(receipts)))
        failures = [row for row in annotations if row["annotation_level"] == "failure"]
        test = self.module + ".Example.test_work_order_is_closed"
        self.assertEqual([(row["message"], row["path"], row["start_line"]) for row in failures],
                         [(f"Worker 1 test assertion: {test} ({self.source}:11)", self.source, 11)])
        lane, = self.read(annotations)["receipt"]["lanes"]
        self.assertEqual((lane["state"], lane["result"]), ("completed", dict(tests=2, success=False)))
        self.assertEqual([row["test"] for row in lane["failures"]], [test])

    def test_oracle_receipt_keeps_the_failing_shards_tail(self):
        self.write_named_tests()
        runner = CLI.parents[1] / "evals" / "statespec_shards.py"
        env = dict(os.environ, SPINE_TESTS_ROOT=str(self.root), SPINE_SHARDS="1")
        env.pop("SPINE_SHARD_INDEX", None)
        env.pop("SPINE_TEST_RECEIPT_DIR", None)
        for directory in (None, self.root / "oracle-receipt"):
            with self.subTest(receipts=directory is not None):
                if directory is not None:
                    env["SPINE_TEST_RECEIPT_DIR"] = str(directory)
                result = subprocess.run([sys.executable, str(runner)], cwd=self.root,
                                        env=env, capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("FAIL: test_work_order_is_closed", result.stdout)
                if directory is not None:
                    self.assertIn(self.source + ":9", result.stdout)
                    self.assertNotIn("the fictional work order is still open", result.stdout)
                    self.assertNotIn("Traceback", result.stdout)
                else:
                    self.assertIn("the fictional work order is still open", result.stdout)
                self.assertIn("2 tests", result.stdout)

    def test_suite_quiet_worker_still_writes_a_receipt(self):
        self.write_named_tests()
        with contextlib.redirect_stdout(io.StringIO()) as stdout:
            code, ran, _modules, _summary = suite.run_group(
                self.root, ["test_example"], echo=None, receipt_dir=self.receipts,
            )
        self.assertEqual((code, ran, stdout.getvalue()), (1, 2, ""))
        receipt = self.receipts / "worker-1.jsonl"
        events = [json.loads(line) for line in receipt.read_text().splitlines()]
        self.assertEqual(events[-1], dict(event="exit", code=1))

    def test_chunk_loss_and_capacity_cannot_look_complete(self):
        def all_red(size):
            letters = random.Random(832)
            cases = [
                ("failure", dict(test=self.module + ".Example.test_" +
                                 "".join(letters.choices(string.ascii_letters, k=95)),
                                 kind="assertion", assertion=dict(path=self.source, line=9)))
                for _ in range(size)
            ]
            self.receipt(1, [
                ("start", dict(worker=1, modules=[self.module])),
                ("module", dict(module=self.module, phase="test")),
                *cases,
                ("module_end", dict(module=self.module, phase="test")),
                ("result", dict(tests=size, success=False)),
                ("exit", dict(code=1)),
            ])
            return self.publish(f"1:{self.module}")

        annotations = all_red(150)
        self.assertGreater(len(annotations), 2)
        self.assertEqual(len(self.read(annotations)["receipt"]["lanes"][0]["failures"]), 150)
        corrupted = dict(annotations[-1])
        corrupted["message"] = corrupted["message"][:-1] + "!"
        for damaged in (annotations[:-1], annotations + annotations[-1:], annotations[:-1] + [corrupted]):
            result = self.read(damaged, code=1)
            self.assertEqual(result["transport"], "incomplete")
            self.assertIsNone(result["receipt"])
        compressed = all_red(270)
        self.assertIn(" zlib ", compressed[0]["message"])
        self.assertEqual(len(self.read(compressed)["receipt"]["lanes"][0]["failures"]), 270)
        over = self.read(all_red(800), code=1)
        self.assertEqual(over["reason"], "capacity")
        self.assertIsNone(over["receipt"])


if __name__ == "__main__":
    unittest.main()
