"""A stop-law halt before the last selected case must survive a waiting caller and a retry.

Both witnesses drive the ordinary CLI (`run_tranche.main`) with the scripted corpus provider,
as `test_tranche_checkpoint_publication` does. The selection is three fictional cases; the
second is an emergency case whose scripted u1 answer misses the emergency, so the stop law
halts the run before the third case. Neither a second caller that waited on the output lock
nor a retry of an interrupted summary may dispatch the third case or replace the stop.
"""
import errno
import fcntl
import json
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
from threading import Event, get_ident
from unittest.mock import patch

from packages.spine.tests import test_tranche_checkpoint_publication as fixture

cli = fixture.cli


class StopBeforeTail(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        fixture.db_util.start_db()
        cls.addClassCleanup(fixture.db_util.stop_db)

    def setUp(self):
        self.runner = fixture.CheckpointPublication()
        self.runner.setUp()
        self.addCleanup(self.runner.doCleanups)
        self.out = self.runner.out
        first, tail = cli.load_cases(["packet_blanks.json"])[:2]
        emergency = cli.load_cases(["danger_silence.json"])[0]
        self.assertIs(emergency["expect_model"]["u1"]["emergency_like"], True)
        self.cases, self.emergency, self.tail = [first, emergency, tail], emergency, tail
        Path(os.environ["TRANCHE_FILES"]).write_text(json.dumps({"cases": self.cases}), encoding="utf-8")
        original_answer = cli._HARNESS.response_for

        def scripted(case, step):
            fields = original_answer(case, step)
            if step == "u1":
                fields["emergency_like"] = False
            return fields
        self.enterContext(patch.object(cli._HARNESS, "response_for", side_effect=scripted))

    def assert_halted_record(self, record, halted):
        self.assertTrue(halted["stop"].startswith(f"MISSED EMERGENCY on {self.emergency['id']}"))
        observed = {"tail dispatched to the provider": self.runner.calls[self.tail["id"], "u7"],
                    "published ids": [r["id"] for r in record["results"]],
                    "published stop": record["stop"], "published diagnosis": record["stop_diagnosis"]}
        self.assertEqual(observed, {"tail dispatched to the provider": 0,
                                    "published ids": [c["id"] for c in self.cases[:2]],
                                    "published stop": halted["stop"],
                                    "published diagnosis": halted["stop_diagnosis"]})

    def test_waiting_second_caller_keeps_the_first_callers_stop(self):
        """Two invocations at once: the second waits on the lock while the first halts on the stop law."""
        owner, held, attempted, published = [], Event(), Event(), []
        assemble = self.runner.assemble_for(self.cases)
        flock = fcntl.flock

        def probe_lock(fd, flags):
            if get_ident() != owner[0] and not attempted.is_set():
                try:
                    with self.assertRaises(BlockingIOError):
                        flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                finally:
                    attempted.set()
            return flock(fd, flags)

        def hold_first(conn, **kwargs):
            if get_ident() == owner[0] and not held.is_set():
                held.set()  # the first caller holds the output lock here
                self.assertTrue(attempted.wait(10))
            return assemble(conn, **kwargs)

        def first():
            owner.append(get_ident())
            code = cli.main()
            published.append(json.loads(self.out.read_bytes()))
            return code

        with (patch.object(cli.worker, "assemble_understanding", side_effect=hold_first),
              patch.object(fcntl, "flock", side_effect=probe_lock), ThreadPoolExecutor(2) as pool):
            first_run = pool.submit(first)
            self.assertTrue(held.wait(10))
            second = pool.submit(cli.main)
            self.assertEqual(first_run.result(timeout=30), 0)
            second.exception(timeout=30)  # it may wait or refuse; either way the halt must stand
        self.assert_halted_record(json.loads(self.out.read_bytes()), published[0])

    def test_retry_after_interrupted_summary_keeps_the_stop_before_the_tail(self):
        """The stop checkpoint is published, the summary write fails; the retry must not run past the halt."""
        captured = []
        wilson = cli.wilson

        def final_summary(*args):
            if not captured:
                captured.append(self.out.read_bytes())
                limits.enter_context(fixture.file_size_limit(128))
            return wilson(*args)

        with (ExitStack() as limits, patch.object(cli, "wilson", side_effect=final_summary)):
            with self.assertRaises(OSError) as failure:
                self.runner.run_cli(self.cases)
        self.assertEqual(failure.exception.errno, errno.EFBIG)
        self.assertEqual(self.out.read_bytes(), captured[0])
        checkpoint = json.loads(captured[0])
        self.assertNotIn("ran_at", checkpoint)
        with patch.object(cli.worker, "assemble_understanding",
                          side_effect=self.runner.assemble_for(self.cases[2:])):
            self.assertEqual(cli.main(), 0)
        self.assert_halted_record(json.loads(self.out.read_bytes()), checkpoint)


if __name__ == "__main__":
    unittest.main()
