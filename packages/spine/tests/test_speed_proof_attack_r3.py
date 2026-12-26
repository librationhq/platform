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


if __name__ == "__main__":
    unittest.main()
