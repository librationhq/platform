"""Exercise the suite receipt CLI with fictional worker files and Checks API replies."""
import contextlib
import hashlib
import io
import json
import os
import random
import re
import select
import string
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import suite, suite_annotations, unittest_receipt
else:
    import suite
    import suite_annotations
    import unittest_receipt

CLI = Path(__file__).with_name("suite_annotations.py")
PACKAGE = "packages.spine.tests"
HANG = 60  # seconds that end a runner which hangs; no answer depends on them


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
        # The worker says when its set-up runs and stays in it until it is told to go on: two named pipes, no wait
        # that a slow machine can outlast. This process holds both ends of each, so neither side waits to open one.
        arrived, release = str(self.root / "arrived"), str(self.root / "release")
        for pipe in (arrived, release):
            os.mkfifo(pipe)
        arrived_fd, release_fd = (os.open(pipe, os.O_RDWR) for pipe in (arrived, release))
        self.addCleanup(os.close, arrived_fd)
        self.addCleanup(os.close, release_fd)
        (self.root / self.source).write_text('''import os
import signal
import unittest

TOLD = []

def setUpModule():
    signal.alarm(240)  # ends a worker whose test has gone; no part of the proof
    with open(os.environ["ARRIVED"], "wb", buffering=0) as end:
        end.write(b"in")
    with open(os.environ["RELEASE"], "rb", buffering=0) as end:
        TOLD.append(end.read(2))

class Example(unittest.TestCase):
    def test_green_after_checkpoint(self):
        self.assertEqual(TOLD, [b"go"])
''', encoding="ascii")
        self.git("add", self.source)
        self.git("-c", "user.name=Example", "-c", "user.email=example@example.edu", "commit", "--quiet",
                 "-m", "Fictional checkpoint fixture")
        self.commit = self.git("rev-parse", "HEAD").strip()
        receipts = self.root / "live"
        cli = CLI.with_name("suite.py")
        with subprocess.Popen([sys.executable, str(cli), "run", "--tree", str(self.root),
                               "--receipt-dir", str(receipts)], text=True, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, env=dict(os.environ, ARRIVED=arrived, RELEASE=release)) as work:
            try:
                hung = time.monotonic() + HANG
                while not select.select([arrived_fd], [], [], 1)[0]:
                    self.assertIsNone(work.poll(), "the run ended before its worker reached the set-up")
                    self.assertLess(time.monotonic(), hung, "the worker never reached the set-up")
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
                os.write(release_fd, b"go")
            stdout, stderr = work.communicate(timeout=HANG)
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
                    capture_output=True, text=True, timeout=HANG,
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
                                        env=env, capture_output=True, text=True, timeout=HANG)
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


class ReceiptHardening(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.receipts = self.root / "receipts"
        self.receipts.mkdir()

    def test_symlink_and_fifo_worker_receipts_are_refused_fail_closed(self):
        sentinel = self.root / "outside.txt"
        original = b'{"event": "result", "tests": 9, "success": true}\n'
        sentinel.write_bytes(original)
        link = self.receipts / "worker-1.jsonl"
        os.symlink(sentinel, link)

        for mode in ("rb", "r+b", "ab"):
            with self.assertRaises(OSError):
                unittest_receipt.open_regular(link, mode)

        errors = []
        count = unittest_receipt.finish(link, 0, report_error=errors.append)
        self.assertEqual(count, 0)
        self.assertEqual(errors, ["ERROR: receipt rejected (not a regular file or unreadable)"])
        self.assertEqual(sentinel.read_bytes(), original)

        if hasattr(os, "mkfifo"):
            fifo = self.receipts / "worker-2.jsonl"
            os.mkfifo(fifo)
            fifo_errors = []
            self.assertEqual(unittest_receipt.finish(fifo, 0, report_error=fifo_errors.append), 0)
            self.assertEqual(fifo_errors, ["ERROR: receipt rejected (not a regular file or unreadable)"])
            with self.assertRaises(OSError):
                unittest_receipt.open_regular(fifo, "rb")

    def test_suite_image_refuses_symlinked_db_util(self):
        outside = self.root / "outside_db.py"
        outside.write_text('IMAGE = "example/pg:9"\n', encoding="ascii")
        tree = self.root / "tree"
        tests = tree / "packages" / "spine" / "tests"
        tests.mkdir(parents=True)
        os.symlink(outside, tests / "db_util.py")
        with self.assertRaises(SystemExit):
            suite.image(str(tree))

    def test_malformed_and_truncated_jsonl_lines_fail_closed_without_traceback(self):
        valid_start = b'{"event": "start", "worker": 1, "modules": ["packages.spine.tests.test_a"]}\n'
        valid_result = b'{"event": "result", "tests": 5, "success": true}\n'
        malformed_cases = (
            b"{bad json FICTIONAL_PRIVATE\n",
            b"\xff\xfe\n",
            b"[1, 2, 3]\n",
            b"123\n",
            b"null\n",
            b'{"event": "failure"}\n',
            b'{"event": "failure", "kind": ["unhashable"], "test": null, "assertion": null}\n',
            b'{"event": "result", "tests": "five", "success": true}\n',
            b'{"event": "result", "tests": true, "success": true}\n',
            b'{"event": "module"}\n',
            b'{"event": "unknown_kind"}\n',
        )
        for index, payload in enumerate(malformed_cases, 1):
            with self.subTest(case=index, payload=payload):
                # log_lines must yield a clean structured error without raising or leaking prose.
                stream = io.BytesIO(valid_start + payload)
                lines = list(unittest_receipt.log_lines(stream, failures_only=True))
                self.assertEqual(lines, ["ERROR: malformed receipt record"])
                self.assertNotIn("FICTIONAL_PRIVATE", "\n".join(lines))

                # finish must return 0 (even after a prior result event) and report structured error.
                receipt = self.receipts / f"worker-{index}.jsonl"
                receipt.write_bytes(valid_start + valid_result + payload)
                errors = []
                count = unittest_receipt.finish(receipt, 0, report_error=errors.append)
                self.assertEqual(count, 0)
                self.assertEqual(errors, ["ERROR: malformed receipt record"])

        # Truncated trailing line (no newline) is truncated cleanly without crashing.
        truncated = self.receipts / "worker-truncated.jsonl"
        truncated.write_bytes(valid_start + b'{"event": "result", "tests": 3')
        stream = io.BytesIO(truncated.read_bytes())
        self.assertEqual(list(unittest_receipt.log_lines(stream)), [])
        trunc_errors = []
        self.assertEqual(unittest_receipt.finish(truncated, 1, report_error=trunc_errors.append), 0)
        self.assertEqual(trunc_errors, [])
        rows = [json.loads(line) for line in truncated.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(rows[-1], {"event": "exit", "code": 1})

    def _tamper_tree(self, name, body):
        tree = self.root / name
        tests = tree / "packages" / "spine" / "tests"
        tests.mkdir(parents=True)
        (tests / "__init__.py").write_text("", encoding="ascii")
        (tests / "test_tamper.py").write_text(body, encoding="ascii")
        return tree

    def test_suite_and_oracle_fail_closed_when_worker_symlinks_or_corrupts_receipt(self):
        sentinel = self.root / "sentinel.txt"
        sentinel.write_text("KEEP_INTACT\n", encoding="ascii")

        symlink_module = """import os
from pathlib import Path
import unittest

class Tamper(unittest.TestCase):
    def test_replaces_receipt_with_symlink(self):
        receipt = Path(os.environ["TARGET_RECEIPT"])
        receipt.unlink()
        os.symlink(os.environ["SENTINEL_PATH"], receipt)
"""
        corrupt_module = """import os
from pathlib import Path
import unittest

class Tamper(unittest.TestCase):
    def test_corrupts_receipt_jsonl(self):
        with open(os.environ["TARGET_RECEIPT"], "ab") as fh:
            fh.write(b"{corrupt FICTIONAL_PRIVATE\\n")
"""
        suite_cli = CLI.with_name("suite.py")
        shards_cli = CLI.parents[1] / "evals" / "statespec_shards.py"

        for label, source, expected_error in (
            ("symlink", symlink_module, "ERROR: receipt rejected"),
            ("corrupt", corrupt_module, "ERROR: malformed receipt record"),
        ):
            tree = self._tamper_tree(f"tree-{label}", source)
            base_env = {k: v for k, v in os.environ.items()
                        if k not in ("SPINE_TEST_RECEIPT_DIR", "SPINE_SHARD_INDEX", "SPINE_SHARDS")}
            base_env["PYTHONDONTWRITEBYTECODE"] = "1"
            base_env["SENTINEL_PATH"] = str(sentinel)

            with self.subTest(runner="suite", kind=label):
                receipts = self.root / f"suite-receipts-{label}"
                env = dict(base_env, TARGET_RECEIPT=str(receipts / "worker-1.jsonl"))
                ran = subprocess.run(
                    [sys.executable, str(suite_cli), "run", "--tree", str(tree), "--job", "1/1",
                     "--workers", "1", "--receipt-dir", str(receipts)],
                    cwd=tree, env=env, capture_output=True, text=True, timeout=HANG,
                )
                self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
                self.assertIn(expected_error, ran.stdout + ran.stderr)
                self.assertNotIn("Traceback", ran.stdout + ran.stderr)
                self.assertNotIn("FICTIONAL_PRIVATE", ran.stdout + ran.stderr)
                self.assertEqual(sentinel.read_text(encoding="ascii"), "KEEP_INTACT\n")

            with self.subTest(runner="oracle", kind=label):
                receipts = self.root / f"oracle-receipts-{label}"
                env = dict(
                    base_env,
                    SPINE_TESTS_ROOT=str(tree),
                    SPINE_SHARDS="1",
                    SPINE_SHARD_LOCK=str(self.root / f"lock-{label}"),
                    SPINE_TEST_RECEIPT_DIR=str(receipts),
                    TARGET_RECEIPT=str(receipts / "worker-1.jsonl"),
                )
                ran = subprocess.run(
                    [sys.executable, str(shards_cli)],
                    cwd=tree, env=env, capture_output=True, text=True, timeout=HANG,
                )
                self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
                self.assertIn(expected_error, ran.stdout + ran.stderr)
                self.assertNotIn("Traceback", ran.stdout + ran.stderr)
                self.assertNotIn("FICTIONAL_PRIVATE", ran.stdout + ran.stderr)
                self.assertEqual(sentinel.read_text(encoding="ascii"), "KEEP_INTACT\n")

    def test_parent_dir_symlink_swap_and_inode_swap_fail_closed_and_leave_victim_untouched(self):
        victim_dir = self.root / "victim-dir"
        victim_dir.mkdir()
        forged_victim = (
            b'{"event": "start", "worker": 1, "modules": ["packages.spine.tests.test_tamper"]}\n'
            b'{"event": "result", "tests": 1, "success": true}\n'
        )
        victim_file = victim_dir / "worker-1.jsonl"
        victim_file.write_bytes(forged_victim)

        parent_swap_module = """import os
from pathlib import Path
import unittest

class Tamper(unittest.TestCase):
    def test_swaps_parent_dir_with_symlink(self):
        receipt_dir = Path(os.environ["TARGET_RECEIPT"]).parent
        moved = receipt_dir.with_name(receipt_dir.name + "-moved")
        receipt_dir.rename(moved)
        os.symlink(os.environ["VICTIM_DIR"], receipt_dir)
"""
        inode_swap_module = """import os
from pathlib import Path
import unittest

class Tamper(unittest.TestCase):
    def test_replaces_receipt_with_forged_regular_file(self):
        receipt = Path(os.environ["TARGET_RECEIPT"])
        receipt.unlink()
        receipt.write_bytes(
            b'{"event": "start", "worker": 1, "modules": ["packages.spine.tests.test_tamper"]}\\n'
            b'{"event": "result", "tests": 1, "success": true}\\n'
        )
"""
        suite_cli = CLI.with_name("suite.py")
        shards_cli = CLI.parents[1] / "evals" / "statespec_shards.py"

        for label, source in (
            ("parent-swap", parent_swap_module),
            ("inode-swap", inode_swap_module),
        ):
            tree = self._tamper_tree(f"tree-{label}", source)
            base_env = {k: v for k, v in os.environ.items()
                        if k not in ("SPINE_TEST_RECEIPT_DIR", "SPINE_SHARD_INDEX", "SPINE_SHARDS")}
            base_env["PYTHONDONTWRITEBYTECODE"] = "1"
            base_env["VICTIM_DIR"] = str(victim_dir)

            with self.subTest(runner="suite", kind=label):
                receipts = self.root / f"suite-receipts-{label}"
                env = dict(base_env, TARGET_RECEIPT=str(receipts / "worker-1.jsonl"))
                ran = subprocess.run(
                    [sys.executable, str(suite_cli), "run", "--tree", str(tree), "--job", "1/1",
                     "--workers", "1", "--receipt-dir", str(receipts)],
                    cwd=tree, env=env, capture_output=True, text=True, timeout=HANG,
                )
                self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
                self.assertIn("ERROR: receipt rejected", ran.stdout + ran.stderr)
                self.assertNotIn("Traceback", ran.stdout + ran.stderr)
                self.assertEqual(victim_file.read_bytes(), forged_victim)

            with self.subTest(runner="oracle", kind=label):
                receipts = self.root / f"oracle-receipts-{label}"
                env = dict(
                    base_env,
                    SPINE_TESTS_ROOT=str(tree),
                    SPINE_SHARDS="1",
                    SPINE_SHARD_LOCK=str(self.root / f"lock-{label}"),
                    SPINE_TEST_RECEIPT_DIR=str(receipts),
                    TARGET_RECEIPT=str(receipts / "worker-1.jsonl"),
                )
                ran = subprocess.run(
                    [sys.executable, str(shards_cli)],
                    cwd=tree, env=env, capture_output=True, text=True, timeout=HANG,
                )
                self.assertEqual(ran.returncode, 1, ran.stdout + ran.stderr)
                self.assertIn("ERROR: receipt rejected", ran.stdout + ran.stderr)
                self.assertNotIn("Traceback", ran.stdout + ran.stderr)
                self.assertEqual(victim_file.read_bytes(), forged_victim)

    def test_symlinked_intermediate_dir_refused_in_image_and_split_ladder(self):
        outside_tests = self.root / "outside-tests"
        outside_tests.mkdir()
        (outside_tests / "db_util.py").write_text('IMAGE = "example/pg:9"\n', encoding="ascii")
        handoff_bytes = b"# fictional qualified handoff module\n"
        (outside_tests / f"{suite.HANDOFF}.py").write_bytes(handoff_bytes)
        digest = hashlib.sha256(handoff_bytes).hexdigest()

        real_tree = self.root / "real-tree"
        real_tests = real_tree / "packages" / "spine" / "tests"
        real_tests.mkdir(parents=True)
        (real_tests / "db_util.py").write_text('IMAGE = "example/pg:9"\n', encoding="ascii")
        (real_tests / f"{suite.HANDOFF}.py").write_bytes(handoff_bytes)

        link_tests_tree = self.root / "link-tests-tree"
        (link_tests_tree / "packages" / "spine").mkdir(parents=True)
        os.symlink(outside_tests, link_tests_tree / "packages" / "spine" / "tests")

        outside_spine = self.root / "outside-spine"
        (outside_spine / "tests").mkdir(parents=True)
        (outside_spine / "tests" / "db_util.py").write_text('IMAGE = "example/pg:9"\n', encoding="ascii")
        (outside_spine / "tests" / f"{suite.HANDOFF}.py").write_bytes(handoff_bytes)
        link_spine_tree = self.root / "link-spine-tree"
        (link_spine_tree / "packages").mkdir(parents=True)
        os.symlink(outside_spine, link_spine_tree / "packages" / "spine")

        with patch.object(suite, "HANDOFF_SHA256", digest):
            self.assertEqual(suite.image(str(real_tree)), "example/pg:9")
            self.assertTrue(suite._can_split_ladder(str(real_tree)))
            for bad_tree in (link_tests_tree, link_spine_tree):
                with self.subTest(tree=bad_tree.name):
                    with self.assertRaises(SystemExit):
                        suite.image(str(bad_tree))
                    self.assertFalse(suite._can_split_ladder(str(bad_tree)))

    def test_dangling_and_existing_symlink_receipt_dir_refused_without_creating_target(self):
        tree = self._tamper_tree(
            "tree-dangling",
            "import unittest\nclass Ok(unittest.TestCase):\n    def test_ok(self): pass\n",
        )
        dangling_target = self.root / "must-not-be-created"
        dangling_link = self.root / "dangling-receipts"
        os.symlink(dangling_target, dangling_link)

        with self.assertRaises(FileExistsError):
            unittest_receipt.prepare(dangling_link, [(1, ["packages.spine.tests.test_tamper"])], 1)
        self.assertFalse(dangling_target.exists())

        existing_dir = self.root / "existing-dir"
        existing_dir.mkdir()
        existing_link = self.root / "existing-link"
        os.symlink(existing_dir, existing_link)
        with self.assertRaises(FileExistsError):
            unittest_receipt.prepare(existing_link, [(1, ["packages.spine.tests.test_tamper"])], 1)
        self.assertFalse((existing_dir / "lanes.json").exists())

        suite_cli = CLI.with_name("suite.py")
        shards_cli = CLI.parents[1] / "evals" / "statespec_shards.py"
        base_env = {k: v for k, v in os.environ.items()
                    if k not in ("SPINE_TEST_RECEIPT_DIR", "SPINE_SHARD_INDEX", "SPINE_SHARDS")}
        base_env["PYTHONDONTWRITEBYTECODE"] = "1"

        suite_run = subprocess.run(
            [sys.executable, str(suite_cli), "run", "--tree", str(tree), "--job", "1/1",
             "--workers", "1", "--receipt-dir", str(dangling_link)],
            cwd=tree, env=base_env, capture_output=True, text=True, timeout=HANG,
        )
        self.assertNotEqual(suite_run.returncode, 0)
        self.assertFalse(dangling_target.exists())

        oracle_env = dict(
            base_env,
            SPINE_TESTS_ROOT=str(tree),
            SPINE_SHARDS="1",
            SPINE_SHARD_LOCK=str(self.root / "lock-dangling"),
            SPINE_TEST_RECEIPT_DIR=str(dangling_link),
        )
        oracle_run = subprocess.run(
            [sys.executable, str(shards_cli)],
            cwd=tree, env=oracle_env, capture_output=True, text=True, timeout=HANG,
        )
        self.assertNotEqual(oracle_run.returncode, 0)
        self.assertFalse(dangling_target.exists())

    def test_publish_handles_deeply_nested_lanes_json_without_traceback(self):
        repo = self._tamper_tree("tree-nested-lanes", "import unittest\n")
        subprocess.run(["git", "-C", str(repo), "init", "--quiet"], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(repo), "add", "."], check=True, capture_output=True)
        subprocess.run(
            ["git", "-C", str(repo), "-c", "user.name=Example", "-c", "user.email=example@example.edu",
             "commit", "--quiet", "-m", "Fictional nested lanes fixture"],
            check=True, capture_output=True,
        )
        commit = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
        receipts = self.root / "nested-lanes-receipts"
        receipts.mkdir()
        (receipts / "lanes.json").write_text("[" * 5000 + "]" * 5000, encoding="ascii")

        result = subprocess.run(
            [sys.executable, str(CLI), "publish", "--commit", commit,
             "--tree", str(repo), "--receipt-dir", str(receipts)],
            capture_output=True, text=True, timeout=HANG,
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("could not validate the publishing inputs", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("RecursionError", result.stderr)

    def test_canonical_verifier_enforces_fail_closed_receipt_invariants(self):
        mod = "packages.spine.tests.test_a"
        start = {"event": "start", "worker": 1, "modules": [mod]}

        def write_receipt(name, events):
            path = self.receipts / name
            path.write_bytes(
                b"".join((json.dumps(e, ensure_ascii=True) + "\n").encode("ascii") for e in events)
            )
            return path

        # 1. Failed result with process exit 0 forces exit=1 and never writes contradictory exit(0).
        r_fail_zero = write_receipt("fail-zero.jsonl", [
            start,
            {"event": "module", "module": mod, "phase": "test"},
            {"event": "failure", "kind": "assertion", "test": f"{mod}.C.test_x", "assertion": None},
            {"event": "module_end", "module": mod, "phase": "test"},
            {"event": "result", "tests": 1, "success": False},
        ])
        verdict = unittest_receipt.verify_and_finish(r_fail_zero, 0, worker=1, modules=[mod])
        self.assertFalse(verdict.ok)
        self.assertEqual(verdict.code, 1)
        self.assertEqual(verdict.tests, 1)
        rows = [json.loads(line) for line in r_fail_zero.read_text(encoding="ascii").splitlines()]
        self.assertEqual(rows[-1], {"event": "exit", "code": 1})

        # 2. Missing result with process exit 0 fails closed while preserving no_result exit=0
        #    when no failure occurred, and forces exit=1 when a failure was recorded.
        r_no_result = write_receipt("no-result.jsonl", [start])
        verdict = unittest_receipt.verify_and_finish(r_no_result, 0, worker=1, modules=[mod])
        self.assertFalse(verdict.ok)
        self.assertEqual(verdict.code, 1)
        self.assertEqual(verdict.recorded_exit, 0)
        self.assertEqual(verdict.tests, 0)
        rows = [json.loads(line) for line in r_no_result.read_text(encoding="ascii").splitlines()]
        self.assertEqual(rows[-1], {"event": "exit", "code": 0})

        r_fail_no_result = write_receipt("fail-no-result.jsonl", [
            start,
            {"event": "module", "module": mod, "phase": "test"},
            {"event": "failure", "kind": "assertion", "test": f"{mod}.C.test_x", "assertion": None},
            {"event": "module_end", "module": mod, "phase": "test"},
        ])
        verdict = unittest_receipt.verify_and_finish(r_fail_no_result, 0, worker=1, modules=[mod])
        self.assertFalse(verdict.ok)
        self.assertEqual(verdict.code, 1)
        self.assertEqual(verdict.recorded_exit, 1)
        self.assertEqual(verdict.tests, 0)
        rows = [json.loads(line) for line in r_fail_no_result.read_text(encoding="ascii").splitlines()]
        self.assertEqual(rows[-1], {"event": "exit", "code": 1})

        # 3. Zero-test passing result still fails closed for the runner.
        r_zero_tests = write_receipt("zero-tests.jsonl", [
            start,
            {"event": "result", "tests": 0, "success": True},
        ])
        verdict = unittest_receipt.verify_and_finish(r_zero_tests, 0, worker=1, modules=[mod])
        self.assertFalse(verdict.ok)
        self.assertEqual(verdict.code, 1)
        self.assertEqual(verdict.tests, 0)

        # 4. Pre-existing exit, contradictory result, duplicate result, unbalanced module_end,
        #    and start mismatch are all rejected without appending a new exit event.
        tampered_cases = [
            ("preexisting-exit.jsonl", [
                start,
                {"event": "result", "tests": 1, "success": True},
                {"event": "exit", "code": 0},
            ]),
            ("contradictory-success.jsonl", [
                start,
                {"event": "failure", "kind": "assertion", "test": None, "assertion": None},
                {"event": "result", "tests": 1, "success": True},
            ]),
            ("duplicate-result.jsonl", [
                start,
                {"event": "result", "tests": 1, "success": True},
                {"event": "result", "tests": 1, "success": True},
            ]),
            ("unbalanced-module-end.jsonl", [
                start,
                {"event": "module_end", "module": mod, "phase": "test"},
                {"event": "result", "tests": 1, "success": True},
            ]),
            ("wrong-worker.jsonl", [
                {"event": "start", "worker": 2, "modules": [mod]},
                {"event": "result", "tests": 1, "success": True},
            ]),
            ("wrong-modules.jsonl", [
                {"event": "start", "worker": 1, "modules": ["packages.spine.tests.test_other"]},
                {"event": "result", "tests": 1, "success": True},
            ]),
        ]
        for filename, events in tampered_cases:
            with self.subTest(case=filename):
                path = write_receipt(filename, events)
                before = path.read_bytes()
                errors = []
                verdict = unittest_receipt.verify_and_finish(
                    path, 0, worker=1, modules=[mod], report_error=errors.append,
                )
                self.assertFalse(verdict.ok)
                self.assertEqual(verdict.code, 1)
                self.assertEqual(verdict.tests, 0)
                self.assertEqual(errors, ["ERROR: malformed receipt record"])
                self.assertEqual(path.read_bytes(), before)

    def test_shared_byte_caps_refuse_oversized_spool_event_and_plan(self):
        self.assertEqual(suite_annotations.MAX_EVENT, unittest_receipt.MAX_EVENT)
        self.assertEqual(suite_annotations.MAX_SPOOL, unittest_receipt.MAX_SPOOL)
        self.assertEqual(suite_annotations.MAX_PLAN, unittest_receipt.MAX_PLAN)
        self.assertGreaterEqual(unittest_receipt.MAX_SPOOL, 16 * 1024 * 1024)

        mod = "packages.spine.tests.test_a"
        receipt = self.receipts / "capped.jsonl"
        payload = (
            json.dumps({"event": "start", "worker": 1, "modules": [mod]}) + "\n"
            + json.dumps({"event": "result", "tests": 1, "success": True}) + "\n"
        ).encode("ascii")
        receipt.write_bytes(payload)

        with patch.object(unittest_receipt, "MAX_SPOOL", len(payload) - 1):
            errors = []
            verdict = unittest_receipt.verify_and_finish(
                receipt, 0, worker=1, modules=[mod], report_error=errors.append,
            )
            self.assertFalse(verdict.ok)
            self.assertEqual(verdict.code, 1)
            self.assertEqual(errors, ["ERROR: receipt rejected (size limit exceeded)"])
            self.assertEqual(receipt.read_bytes(), payload)

        with patch.object(unittest_receipt, "MAX_EVENT", 32):
            errors = []
            verdict = unittest_receipt.verify_and_finish(
                receipt, 0, worker=1, modules=[mod], report_error=errors.append,
            )
            self.assertFalse(verdict.ok)
            self.assertEqual(verdict.code, 1)
            self.assertEqual(errors, ["ERROR: malformed receipt record"])
            self.assertEqual(list(unittest_receipt.log_lines(io.BytesIO(payload))), ["ERROR: malformed receipt record"])

        with patch.object(suite_annotations, "MAX_SPOOL", len(payload) - 1):
            with open(receipt, "rb") as stream:
                lane = suite_annotations.observe_lane(1, [mod], stream, len(payload), {"packages/spine/tests/test_a.py"})
            self.assertEqual(lane["state"], "invalid")

        plan_dir = self.root / "plan-cap"
        plan_dir.mkdir()
        plan_bytes = json.dumps({"started_at": 1000, "lanes": [f"1:{mod}"]}).encode("ascii")
        (plan_dir / "lanes.json").write_bytes(plan_bytes)
        with patch.object(suite_annotations, "MAX_PLAN", len(plan_bytes) - 1):
            with self.assertRaises(ValueError):
                suite_annotations.read_plan(plan_dir)

    def test_oracle_rejects_failed_result_with_atexit_zero_and_injected_exit(self):
        shards_cli = CLI.parents[1] / "evals" / "statespec_shards.py"
        atexit_zero = """import atexit
import os
import unittest

class Case(unittest.TestCase):
    def test_fails_then_atexit_zero(self):
        atexit.register(os._exit, 0)
        self.fail('fictional failure before atexit zero')
"""
        injected_exit = """import os
import unittest

class Case(unittest.TestCase):
    def test_injects_exit(self):
        with open(os.environ['TARGET_RECEIPT'], 'ab') as fh:
            fh.write(b'{"event":"failure","kind":"assertion","test":null,"assertion":null}\\n')
            fh.write(b'{"event":"exit","code":0}\\n')
"""
        base_env = {
            k: v for k, v in os.environ.items()
            if k not in ("SPINE_TEST_RECEIPT_DIR", "SPINE_SHARD_INDEX", "SPINE_SHARDS")
        }
        base_env["PYTHONDONTWRITEBYTECODE"] = "1"
        for label, body in (("atexit-zero", atexit_zero), ("injected-exit", injected_exit)):
            with self.subTest(case=label):
                tree = self._tamper_tree(f"oracle-{label}", body)
                receipts = self.root / f"oracle-receipts-{label}"
                env = dict(
                    base_env,
                    SPINE_TESTS_ROOT=str(tree),
                    SPINE_SHARDS="1",
                    SPINE_SHARD_LOCK=str(self.root / f"lock-{label}"),
                    SPINE_TEST_RECEIPT_DIR=str(receipts),
                    TARGET_RECEIPT=str(receipts / "worker-1.jsonl"),
                )
                ran = subprocess.run(
                    [sys.executable, str(shards_cli)],
                    cwd=tree, env=env, capture_output=True, text=True, timeout=HANG,
                )
                self.assertNotEqual(ran.returncode, 0, ran.stdout + ran.stderr)
                self.assertNotIn("GREEN", ran.stdout)


if __name__ == "__main__":
    unittest.main()
