"""Attack, round three, on #874 (pull request #886): the readings the
round-three excuses rest on, judged against what PostgreSQL enforces at the
statement each excuse is about.

Each test runs one of `test_living_audience`'s own witnesses exactly as
unittest runs it (its class fixture, its database, its cleanups), with the
product, its configuration or the runner changed IN-PROCESS only, and reads
the witness's verdict. No product file changes. Fictional data only: the
witnessed module's own fictional campus.
"""
import re
import threading
import unittest
from unittest import mock

from packages.spine.api import console_api
from packages.spine.notify import living_audience
from packages.spine.tests import test_living_audience as witnessed

W4 = "test_b_TWO_WORKERS_record_one_delta_ONCE"
W5 = "test_c_a_NAMED_HUMANS_ANSWER_is_not_REFUSED_the_MACHINE_YIELDS"


class TooSlowToDemonstrate(Exception):
    """This runner did not bring about the state the demonstration needs,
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


def _judged_late(text):
    """Whether W5's own excuse says the park write BEGAN past its budget:
    then this runner was too slow for the demonstration itself."""
    began = re.search(r"park write began ([0-9.]+) s after", text)
    within = re.search(r"judged only within ([0-9.]+) s", text)
    return bool(began and within
                and float(began.group(1)) > float(within.group(1)))


def _off_main():
    return threading.current_thread() is not threading.main_thread()


def _human_refusals():
    """Wrap the console route's resolver; return the list it records the
    type of every refusal into."""
    real, seen = console_api.resolve_stale_task, []

    def recorded(conn, **kwargs):
        try:
            return real(conn, **kwargs)
        except Exception as exc:
            seen.append(type(exc).__name__)
            raise
    return recorded, seen


class TheExcusesReadingsAtTheirStatement(unittest.TestCase):

    def test_a_the_HUMANS_OWN_DEADLOCK_CHECK_is_not_the_watchers(self):
        """OPEN, under a condition nobody has said we support: a
        `deadlock_timeout` set for the console's own sessions (nothing in
        the repo sets one; `living_audience.py` names the default as the
        yield's ceiling). X5/X6 read `deadlock_timeout` on the witness's
        watch connection, but the check that refuses the human runs in the
        HUMAN's session, under that session's own setting. Here the
        console's connections carry `deadlock_timeout=200ms` (a connection
        option, as a deployment's database URL would carry it): the human's
        check runs before the organ's 250 ms yield, so every named human who
        collides with the organ is refused. Main's W5 FAILs this at "a named
        person's answer did not get 200"; this head ends it `CannotJudge`.
        """
        real_dsn = console_api._dsn
        resolver, refused = _human_refusals()
        with mock.patch.object(
                console_api, "_dsn",
                lambda: real_dsn() + "?options=-c%20deadlock_timeout%3D200ms"), \
                mock.patch.object(console_api, "resolve_stale_task",
                                  resolver):
            kind, text = _verdict(W5)
        if "DeadlockDetected" not in refused or _judged_late(text):
            raise TooSlowToDemonstrate(
                f"the organ yielded before the human's 200 ms check ran, so "
                f"the human was not refused: {kind} {text}")
        self.assertEqual(
            kind, "fail",
            "the human's own deadlock check refused a named person, on any "
            f"runner, and W5 did not name it the product's:\n{text}")
        self.assertIn("a named person's answer did not get 200", text)

    def test_b_a_LOCK_TIMEOUT_set_by_a_TRIGGER_on_the_park_write(self):
        """X5/X6 read `lock_timeout` on the organ's cursor immediately
        BEFORE the park write's INSERT. A BEFORE INSERT trigger on
        `spine.escalation_tasks` runs inside that INSERT, before its
        conflict check waits, and what it sets with `set_config(...,
        true)` is the lock timeout PostgreSQL enforces on that wait. Here
        the trigger sets 5 s: the machine no longer yields and the human is
        refused by the deadlock check on every run. Main's W5 FAILs it at
        "a named person's answer did not get 200"; this head ends it
        `CannotJudge`, although the change says a machine whose park write
        runs under a lock timeout not below `deadlock_timeout`, "wherever
        that timeout is set", is never excused. BLOCKING."""
        made, real = [], living_audience.acquire_candidate

        def with_trigger(conn, **kwargs):
            if _off_main() and not made:
                made.append(1)            # before the organ's record step
                # On the organ's own connection, which holds nothing yet.
                conn.execute(
                    "CREATE FUNCTION public.zz_park_lock_timeout() "
                    "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN "
                    "PERFORM set_config('lock_timeout', '5s', true); "
                    "RETURN NEW; END $$")
                conn.execute(
                    "CREATE TRIGGER zz_park_lock_timeout BEFORE INSERT "
                    "ON spine.escalation_tasks FOR EACH ROW EXECUTE "
                    "FUNCTION public.zz_park_lock_timeout()")
            return real(conn, **kwargs)

        resolver, refused = _human_refusals()
        with mock.patch.object(living_audience, "acquire_candidate",
                               with_trigger), \
                mock.patch.object(console_api, "resolve_stale_task",
                                  resolver):
            kind, text = _verdict(W5)
        if not made or _judged_late(text):
            raise TooSlowToDemonstrate(f"the organ's park write began too "
                                       f"late to demonstrate: {kind} {text}")
        self.assertEqual(
            kind, "fail",
            "a park write under a 5 s lock timeout, set by a trigger, was "
            f"not W5's product FAIL (human refused by: {refused}):\n{text}")
        self.assertTrue(
            "a named person's answer did not get 200" in text
            or ("'error': 'LockNotAvailable'} not found in" in text
                and "'error': 'DeadlockDetected'}" in text),
            "W5 did not FAIL a machine that does not yield at either of its "
            "product FAILs (the human refused; the organ refused by the "
            f"deadlock check instead of yielding by its lock timeout):\n{text}")

    def test_c_the_HANG_GUARD_is_named_when_a_statement_STALLS_BEFORE_EXECUTE(
            self):
        """H1 marks a cancellation as the hang guard's only if the
        cancelled statement's `state_change - query_start` is at least
        `HANG_GUARD_MS`. For a statement sent with parameters (the extended
        protocol: Parse, Bind, Execute), `statement_timeout` runs from Parse
        while `query_start` is reset at Execute, so time spent before
        Execute (planning, or a runner stalled there) is not counted. Here
        one statement on the organ's own connection spends 3 s before
        Execute (an injected wait: an immutable function folded while the
        statement is planned) and then outlasts the guard. The guard
        cancels it; W5 must end `HangGuardFired`, never at a product
        assertion. BLOCKING: the change says a statement the guard cancels
        ends W4 and W5 as `HangGuardFired` "whatever they asserted", and
        that "the guard always" runs its full length; for a statement with
        parameters it reads a few microseconds short even with no stall at
        all (measured: 2 of 8 below a 1000 ms guard), and this head ends
        this run at "the organ's pass ended without reaching its park
        write"."""
        fired, real = [], living_audience.acquire_candidate

        def stalled(conn, **kwargs):
            if _off_main() and not fired:
                fired.append(1)
                # On the organ's own connection, which holds nothing yet.
                conn.execute(
                    "CREATE FUNCTION public.zz_slow_to_plan(s float8) "
                    "RETURNS int IMMUTABLE LANGUAGE plpgsql AS $$ BEGIN "
                    "PERFORM pg_sleep(s); RETURN 1; END $$")
                conn.execute(                 # the injected wait
                    "SELECT public.zz_slow_to_plan(3) + 0, pg_sleep(%s)",
                    (getattr(witnessed, "HANG_GUARD_MS", 10_000) / 1000,))
            return real(conn, **kwargs)

        with mock.patch.object(living_audience, "acquire_candidate",
                               stalled):
            kind, text = _verdict(W5)
        self.assertNotEqual(
            kind, "fail",
            "a statement the hang guard cancelled read as the product's "
            f"failure:\n{text}")
        self.assertIn("HangGuardFired", text)


if __name__ == "__main__":
    unittest.main()
