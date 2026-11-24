"""Attack, round one, on #874 (pull request #886): the living-audience race
witnesses rebuilt "by construction, not by a machine's speed", judged by
running them on a CORRECT product with a slow runner injected.

Each test here runs one of `test_living_audience`'s own witnesses exactly as
unittest runs it (its class fixture, its database, its cleanups), with an
injected wait at one named point, and reads that witness's verdict. Nothing
in the product's files changes: in-process patches of `living_audience`'s
own module names only (`open_task`, `acquire_candidate`,
`observe_standing_notices`; `RECORD_LOCK_TIMEOUT` for the control that the
machine does not yield; `_digest` for W4's ineffective guard).

THE RACE W5 WITNESSES (`living_audience.py`'s own named ceiling). The human's
resolve waits on the card first; PostgreSQL runs its deadlock check on the
human 1 s after that wait began (`deadlock_timeout`, set nowhere in the
repo). The organ's park write then waits on the human's task row and yields
250 ms after ITS wait began (`RECORD_LOCK_TIMEOUT`). So the human is answered
only if the organ's park write begins to wait less than 0.75 s after the
human's did. W5 measures the human's wait at `went`, BEFORE the organ goes
on to its park write, and calls anything over 0.7 s `RunnerTooSlow`; the time
between `went` and the park write's wait is not measured. A runner that
stalls there for long enough, or that is already near 0.7 s at `went`,
refuses the human (a deadlock, HTTP 500) and W5 reports it as the product's
failure: "a named person's answer did not get 200".

Fictional data only: every person and place is the witnessed module's own
fictional campus.
"""
import os
import re
import threading
import time
import unittest
from datetime import timedelta
from unittest import mock

import psycopg

from packages.spine.notify import living_audience
from packages.spine.tests import test_living_audience as witnessed

W4 = "test_b_TWO_WORKERS_record_one_delta_ONCE"
W5 = "test_c_a_NAMED_HUMANS_ANSWER_is_not_REFUSED_the_MACHINE_YIELDS"
#: PostgreSQL's deadlock check, after a backend begins to wait (its default).
DEADLOCK_CHECK = 1.0
#: The organ's yield, after its park write begins to wait (`RECORD_LOCK_TIMEOUT`).
YIELD = 0.25
#: Where the injected stall puts the organ's park write, after the human
#: began waiting, by the database's clock: past DEADLOCK_CHECK - YIELD, so
#: the organ's 250 ms cannot run out before the human's 1 s check, and short
#: of DEADLOCK_CHECK, so the organ is already waiting when that check runs
#: (its INSERT has 0.22 s to begin waiting; one statement, on any runner).
STALL_TO = 0.78
#: A bound on the runner, never on the product (W5's own `SLOW_BOUND`).
BOUND = witnessed.SLOW_BOUND


class TooSlowToDemonstrate(Exception):
    """This runner did not place the stall where the demonstration needs it,
    so this run proves nothing either way. An ERROR, never a pass."""


def _verdict(name):
    """Run one witness of `LivingAudienceEdges` as unittest runs it; return
    `("ok", "")`, `("fail", traceback)` or `("error", traceback)`."""
    result = unittest.TestResult()
    unittest.TestSuite([witnessed.LivingAudienceEdges(name)]).run(result)
    if result.failures:
        return "fail", result.failures[0][1]
    if result.errors:
        return "error", result.errors[0][1]
    return "ok", ""


def _off_main():
    return threading.current_thread() is not threading.main_thread()


class SlowRunnerOnACorrectProduct(unittest.TestCase):

    def test_a_W5_never_reads_a_RUNNER_STALL_as_the_PRODUCTS_FAILURE(self):
        """BLOCKING. The control first: a product whose machine does NOT
        yield (its record step's lock timeout raised to 5 s) must still be
        W5's FAIL. Then the product as it is, with the runner stalled inside
        the organ's record step so that its park write is issued 0.78 s after
        the human began waiting: W5 may pass, or say `RunnerTooSlow`; it must
        not FAIL at "a named person's answer did not get 200"."""
        with mock.patch.object(living_audience, "RECORD_LOCK_TIMEOUT", "5s"):
            kind, text = _verdict(W5)
        if kind == "error" and "RunnerTooSlow" in text:
            raise TooSlowToDemonstrate(f"the control was too slow: {text}")
        self.assertEqual(kind, "fail",
                         "W5 no longer catches a machine that does not "
                         f"yield to the human: {kind} {text}")

        seen, real = {}, living_audience.open_task

        def stalled(cur, **kwargs):
            if not _off_main() or "entered" in seen:
                return real(cur, **kwargs)
            seen["entered"] = True
            cur.execute(
                "SELECT clock_timestamp(), min(l.waitstart) FROM pg_locks l "
                "WHERE NOT l.granted AND %s = ANY(pg_blocking_pids(l.pid))",
                (cur.connection.info.backend_pid,))
            now, waitstart = cur.fetchone()
            if waitstart is None:
                seen["nobody_waiting"] = True     # no such race to stall
                return real(cur, **kwargs)
            target = waitstart + timedelta(seconds=STALL_TO)
            if now >= target:
                seen["late"] = (now - waitstart).total_seconds()
                return real(cur, **kwargs)
            while now < target:                   # the injected wait
                time.sleep((target - now).total_seconds())
                [now] = cur.execute("SELECT clock_timestamp()").fetchone()
            seen["issued_after"] = (now - waitstart).total_seconds()
            began = time.monotonic()
            try:
                return real(cur, **kwargs)
            except psycopg.errors.LockNotAvailable:
                # It yielded: its wait began at most YIELD before now.
                seen["yield_began_by"] = (seen["issued_after"] + time.monotonic()
                                          - began - YIELD)
                raise

        with mock.patch.object(living_audience, "open_task", stalled):
            kind, text = _verdict(W5)
        if "late" in seen:
            raise TooSlowToDemonstrate(
                f"W5 itself released the organ {seen['late']:.3f} s after the "
                f"human began waiting, past the stall's target: {kind} {text}")
        if kind == "ok" and seen.get("yield_began_by", 0) > DEADLOCK_CHECK:
            raise TooSlowToDemonstrate(
                "the organ's park write began to wait after the human's "
                f"deadlock check had run: {seen}")
        self.assertNotEqual(
            kind, "fail",
            "a CORRECT product, and the runner stalled inside the organ's "
            f"record step ({seen}): W5 reported it as the product's failure, "
            f"which a reader cannot tell from a real one:\n{text}")

    @unittest.expectedFailure
    def test_b_W4_catches_an_INEFFECTIVE_ONCE_GUARD_however_slow_the_record(
            self):
        """OPEN: on main before #886 as well, and the change does not reach
        it. W4 lets both workers observe together and then go to record; the
        second's record step waits 250 ms on the card and yields. So when
        the first worker's record step outlasts 250 ms, only one ever
        reaches the once-only guard, and W4 passes with that guard gone.
        Here the guard is made ineffective (every observation hashes to a
        new digest, as when the guard is removed) and the first recorder
        holds its record step until the other worker's pass has ended: W4
        must still FAIL at "two workers recorded one delta twice".
        EXPECTED_FAILURE: #TBD-w4-record-race-by-speed, W4 holds its record race by construction, so a second worker reaches the once-only guard whatever the first one's record step costs
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_living_audience.py
        """
        ended, moved, holder = set(), threading.Condition(), []
        real_open = living_audience.open_task
        real_observe = living_audience.observe_standing_notices

        def observe(conn, **kwargs):
            try:
                return real_observe(conn, **kwargs)
            finally:
                with moved:
                    ended.add(threading.get_ident())
                    moved.notify_all()

        def held(cur, **kwargs):
            if _off_main() and not holder:
                holder.append(threading.get_ident())
                with moved:                       # the injected wait
                    if not moved.wait_for(lambda: ended - set(holder),
                                          timeout=BOUND):
                        raise TooSlowToDemonstrate(
                            f"the other worker's pass did not end within "
                            f"{BOUND} s")
            return real_open(cur, **kwargs)

        with mock.patch.object(living_audience, "_digest",
                               lambda *a: os.urandom(32)), \
                mock.patch.object(living_audience, "open_task", held), \
                mock.patch.object(living_audience,
                                  "observe_standing_notices", observe):
            kind, text = _verdict(W4)
        self.assertTrue(re.search("recorded one delta twice", text),
                        f"W4 passed with the once-only guard ineffective, "
                        f"because the first record step outlasted the "
                        f"second worker's 250 ms yield: {kind} {text}")

    @unittest.expectedFailure
    def test_c_a_STATEMENT_past_the_HANG_GUARD_is_never_a_PRODUCT_FAIL(self):
        """OPEN: on main before #886 as well, and the change leaves the guard
        as it was (it names it). W4's and W5's connections carry a
        `statement_timeout`, a guard against a hung suite. One statement of
        a pass that outlasts it is cancelled; the pass ends with
        `QueryCanceled` among its errors, and W5 FAILs at "the organ's pass
        ended without reaching its park write" (W4 at "the two workers
        never observed together"). Here one statement, half a second slower
        than whatever that guard is, runs on the pass's own connection
        before its observation: neither witness may FAIL.
        EXPECTED_FAILURE: #TBD-hang-guard-reads-as-product, a statement cancelled by the witnesses' hang guard ends W4 and W5 as RunnerTooSlow, never at a product assertion
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_living_audience.py
        """
        verdicts = {}
        for name in (W5, W4):
            fired, real = [], living_audience.acquire_candidate

            def slow(conn, **kwargs):
                if _off_main() and not fired:
                    fired.append(1)                   # the injected wait
                    conn.execute(
                        "SELECT pg_sleep(extract(epoch FROM current_setting("
                        "'statement_timeout')::interval) + 0.5)")
                return real(conn, **kwargs)

            with mock.patch.object(living_audience, "acquire_candidate",
                                   slow):
                verdicts[name] = _verdict(name)
        self.assertEqual(
            [name for name, (kind, _) in verdicts.items() if kind == "fail"],
            [], f"a statement slower than the hang guard, on a CORRECT "
                f"product, read as the product's failure: {verdicts}")


if __name__ == "__main__":
    unittest.main()
