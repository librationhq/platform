"""Exercise ordinary tranche checkpoints through the CLI with a scripted provider."""
import errno
import fcntl
import json
import os
import resource
import signal
import unittest
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, get_ident
from types import SimpleNamespace
from unittest.mock import patch

from evals.tranche import run_tranche as cli
from packages.spine.tests import db_util
from packages.spine.understand.pipeline import ProviderHealth
from packages.spine.understand.prompts import prompts_for


@contextmanager
def file_size_limit(size):
    previous = resource.getrlimit(resource.RLIMIT_FSIZE)
    handler = signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    try:
        resource.setrlimit(resource.RLIMIT_FSIZE, (size, previous[1]))
        yield
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, previous)
        signal.signal(signal.SIGXFSZ, handler)


class CheckpointPublication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        self.out = root / "tranche.json"
        self.cases = cli.load_cases(["packet_blanks.json"])[:2]
        fixture = root / "selected.json"
        fixture.write_text(json.dumps({"cases": self.cases}), encoding="utf-8")
        self.enterContext(patch.dict(os.environ, TRANCHE_FILES=str(fixture),
                                     TRANCHE_OUT=str(self.out), SPINE_DATABASE_URL=db_util.DSN))
        self.enterContext(redirect_stdout(StringIO()))
        self.calls = Counter()

    def assemble_for(self, cases):
        remaining = iter(cases)

        def assemble(conn, **kwargs):
            case = next(remaining)

            def answer(step, prompt, on_progress):
                self.calls[case["id"], step] += 1
                on_progress()
                return cli._HARNESS.response_for(case, step)

            return SimpleNamespace(
                call=answer, prompts_for=prompts_for, model_for=lambda step: ("corpus-scripted", "structural"),
                taxonomy_release=cli._HARNESS.TAXONOMY_RELEASE, window_at=lambda now: "business_hours",
                health=ProviderHealth(), provider=None)
        return assemble

    def run_cli(self, cases):
        with patch.object(cli.worker, "assemble_understanding", side_effect=self.assemble_for(cases)):
            return cli.main()

    def prefix(self, count):
        if count:
            # The ordinary runner has saved each case before it asks for another.
            with self.assertRaises(StopIteration):
                self.run_cli(self.cases[:count])
            return self.out.read_bytes()
        return None

    def select_stop_before_tail(self):
        emergency = cli.load_cases(["danger_silence.json"])[0]
        self.assertIs(emergency["expect_model"]["u1"]["emergency_like"], True)
        self.cases.insert(1, emergency)
        Path(os.environ["TRANCHE_FILES"]).write_text(json.dumps({"cases": self.cases}), encoding="utf-8")
        original_answer = cli._HARNESS.response_for

        def answer(case, step):
            fields = original_answer(case, step)
            if case["id"] == emergency["id"] and step == "u1":
                fields["emergency_like"] = False
            return fields

        self.enterContext(patch.object(cli._HARNESS, "response_for", side_effect=answer))

    def assert_stopped_prefix(self, record):
        self.assertEqual([row["id"] for row in record["results"]], [case["id"] for case in self.cases[:2]])
        self.assertIn(f"MISSED EMERGENCY on {self.cases[1]['id']}", record["stop"])
        self.assertIsInstance(record["stop_diagnosis"], dict)

    def test_retry_finishes_stopped_summary_before_unrun_selected_cases(self):
        self.select_stop_before_tail()
        captured = []
        wilson = cli.wilson

        def summary(*args):
            if not captured:
                captured.append(self.out.read_bytes())
                limits.enter_context(file_size_limit(128))
            return wilson(*args)

        with ExitStack() as limits, patch.object(cli, "wilson", side_effect=summary):
            with self.assertRaises(OSError) as failed:
                self.run_cli(self.cases)
        self.assertEqual(failed.exception.errno, errno.EFBIG)
        self.assertEqual(self.out.read_bytes(), captured[0])
        previous = json.loads(captured[0])
        self.assert_stopped_prefix(previous)
        self.assertNotIn("ran_at", previous)

        calls_before_retry = self.calls.copy()
        self.assertEqual(self.run_cli(self.cases[2:]), 0)
        final = json.loads(self.out.read_bytes())
        self.assertEqual(self.calls, calls_before_retry)
        self.assertEqual(final["cases_run"], 2)
        self.assertTrue(final["ran_at"])
        for field in ("results", "stop", "stop_diagnosis"):
            self.assertEqual(final[field], previous[field])

    def test_waiter_after_summary_publication_keeps_stop_then_later_call_can_carry(self):
        self.select_stop_before_tail()
        published, attempted = Event(), Event()
        save = cli.checkpoint.save
        flock = fcntl.flock

        def hold_after_summary(path, record):
            save(path, record)
            if "ran_at" in record and not published.is_set():
                published.set()
                self.assertTrue(attempted.wait(10))

        def observe_wait(fd, flags):
            if published.is_set() and not attempted.is_set():
                try:
                    with self.assertRaises(BlockingIOError) as busy:
                        flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                finally:
                    attempted.set()
                if flags & fcntl.LOCK_NB:
                    raise busy.exception
            return flock(fd, flags)

        with (patch.object(cli.checkpoint, "save", side_effect=hold_after_summary),
              patch.object(fcntl, "flock", side_effect=observe_wait),
              patch.object(cli.worker, "assemble_understanding", side_effect=self.assemble_for(self.cases)),
              ThreadPoolExecutor(2) as pool):
            first = pool.submit(cli.main)
            self.assertTrue(published.wait(10))
            original = self.out.read_bytes()
            previous = json.loads(original)
            self.assert_stopped_prefix(previous)
            self.assertEqual(previous["cases_run"], 2)
            calls_before_waiter = self.calls.copy()
            second = pool.submit(cli.main)
            self.assertEqual(first.result(timeout=30), 0)
            self.assertEqual(second.result(timeout=30), 0)
        self.assertEqual(self.calls, calls_before_waiter)
        self.assertEqual(self.out.read_bytes(), original)

        # An uncontended invocation can carry the already-published summary.
        self.assertEqual(self.run_cli(self.cases[2:]), 0)
        final = json.loads(self.out.read_bytes())
        tail_id = self.cases[2]["id"]
        carry_calls = self.calls - calls_before_waiter
        self.assertEqual(carry_calls[tail_id, "u7"], 1)
        self.assertEqual({case_id for case_id, _ in carry_calls}, {tail_id})
        self.assertEqual(final["cases_run"], 3)
        self.assertEqual(final["results"][:2], previous["results"])
        self.assertEqual(final["results"][2]["id"], tail_id)
        self.assertIsNone(final["stop"])
        self.assertIsNone(final["stop_diagnosis"])

    def test_failed_summary_preserves_the_last_complete_publication(self):
        # Limit a real OS file write after both cases are on disk, during summary construction.
        captured = []
        wilson = cli.wilson

        def summary(*args):
            if not captured:
                captured.append(self.out.read_bytes())
                limits.enter_context(file_size_limit(128))
            return wilson(*args)

        with ExitStack() as limits, patch.object(cli, "wilson", side_effect=summary):
            with self.assertRaises(OSError) as failed:
                self.run_cli(self.cases)
        self.assertEqual(failed.exception.errno, errno.EFBIG)
        self.assertEqual(self.out.read_bytes(), captured[0])
        prior = json.loads(captured[0])["results"]
        self.assertEqual([r["id"] for r in prior], [c["id"] for c in self.cases])
        self.assertEqual(self.run_cli([]), 0)
        self.assertEqual(json.loads(self.out.read_bytes())["results"], prior)

    def test_completed_summary_keeps_its_bytes_and_mode_on_failed_resave(self):
        self.assertEqual(self.run_cli(self.cases), 0)
        self.out.chmod(0o640)
        original = self.out.read_bytes()
        with file_size_limit(128), self.assertRaises(OSError) as failed:
            self.run_cli([])
        self.assertEqual(failed.exception.errno, errno.EFBIG)
        self.assertEqual(self.out.read_bytes(), original)
        self.assertEqual(self.run_cli([]), 0)
        final = json.loads(self.out.read_bytes())
        prior = json.loads(original)
        self.assertEqual(final.pop("results"), prior.pop("results"))
        final.pop("ran_at")
        prior.pop("ran_at")
        self.assertEqual(final, prior)
        self.assertEqual(self.out.stat().st_mode & 0o777, 0o640)

    def test_no_work_resume_keeps_completed_summary_and_its_original_files(self):
        self.assertEqual(self.run_cli(self.cases), 0)
        prior = json.loads(self.out.read_bytes())
        # Both selections refer only to rows that have already been published.
        alternate = self.out.with_name("subset.json")
        alternate.write_text(json.dumps({"cases": self.cases[:1]}), encoding="utf-8")
        for selection in (os.environ["TRANCHE_FILES"], str(alternate)):
            with self.subTest(files=selection), patch.dict(os.environ, TRANCHE_FILES=selection):
                self.assertEqual(self.run_cli([]), 0)
                self.assertEqual(json.loads(self.out.read_bytes()), prior)

    def test_first_unsaved_case_leaves_the_prior_prefix(self):
        for count in (0, 1):
            with self.subTest(prefix=count):
                self.out.unlink(missing_ok=True)
                self.calls.clear()
                original = self.prefix(count)
                with file_size_limit(128), self.assertRaises(OSError) as failed:
                    self.run_cli(self.cases[count:count + 1])
                self.assertEqual(failed.exception.errno, errno.EFBIG)
                self.assertEqual(self.out.read_bytes() if self.out.exists() else None, original)
                self.assertEqual(self.calls[self.cases[count]["id"], "u7"], 1)
                self.assertEqual(self.run_cli(self.cases[count:]), 0)
                for i, case in enumerate(self.cases):
                    self.assertEqual(self.calls[case["id"], "u7"], 2 if i == count else 1)
                self.assertEqual(self.run_cli([]), 0)

    def test_unreadable_publication_refuses_before_a_provider_call(self):
        for raw in (b'{"results":', b'{}', b'{"results":{}}',
                    b'{"results":[{"id":"unusable-row"}]}'):
            with self.subTest(contents=raw):
                self.out.write_bytes(raw)
                with patch.object(cli.worker, "assemble_understanding") as assemble:
                    assemble.side_effect = AssertionError("replayed work from unreadable checkpoint")
                    self.assertNotEqual(cli.main(), 0)
                    assemble.assert_not_called()
                self.assertEqual(self.out.read_bytes(), raw)

    def test_competing_creators_and_existing_prefix_use_one_publisher(self):
        # Compete before either process has an output, after its first
        # replacement, and when resuming a previously published prefix.
        for count, pause_at in ((0, 0), (0, 1), (1, 1)):
            with self.subTest(prefix=count, pause_at=pause_at):
                self.out.unlink(missing_ok=True)
                self.calls.clear()
                original = self.prefix(count)
                self.race(count, pause_at)
                result = json.loads(self.out.read_bytes())
                self.assertEqual([r["id"] for r in result["results"]], [c["id"] for c in self.cases])
                self.assertEqual(result["cases_run"], 2)
                if original:
                    self.assertEqual(result["results"][:count], json.loads(original)["results"])
                self.assertEqual([self.calls[c["id"], "u7"] for c in self.cases], [1, 1])
                self.assertEqual(self.run_cli([]), 0)

    def race(self, prefix, pause_at):
        owner = []
        started = Event()
        attempted = Event()
        assemble = self.assemble_for(self.cases[prefix:])
        flock = fcntl.flock

        def probe_lock(fd, flags):
            if get_ident() != owner[0] and not attempted.is_set():
                try:
                    with self.assertRaises(BlockingIOError) as busy:
                        flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                finally:
                    attempted.set()
                if flags & fcntl.LOCK_NB:
                    raise busy.exception
            return flock(fd, flags)

        def pause_owner(conn, **kwargs):
            if get_ident() != owner[0]:
                attempted.set()
                self.fail("second caller reached the provider while first held its result open")
            if sum(self.calls[c["id"], "u7"] for c in self.cases) == pause_at:
                started.set()
                self.assertTrue(attempted.wait(10))
            return assemble(conn, **kwargs)

        def first():
            owner.append(get_ident())
            return cli.main()

        with (patch.object(cli.worker, "assemble_understanding", side_effect=pause_owner),
              patch.object(fcntl, "flock", side_effect=probe_lock), ThreadPoolExecutor(2) as pool):
            first_run = pool.submit(first)
            self.assertTrue(started.wait(10))
            second = pool.submit(cli.main)
            self.assertEqual(first_run.result(timeout=15), 0)
            self.assertEqual(second.result(timeout=15), 0)
