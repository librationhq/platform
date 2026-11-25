"""Attack, round two, on #930 (Part B of #886; #874): W5's verdict order,
judged on a named human refused by something the race cannot cause.

The race refuses a human in one way only: PostgreSQL's deadlock check, when
the organ's park write waits behind the human past the human's own check
(`DeadlockDetected`). W5 now says it cannot judge whenever the race is not
judged (the organ began waiting late, or its wait was never read) and the
human was not answered, whatever refused the human. A refusal of any other
kind (the route failing, the human's own lock timeout) is the product's at
any delay, and main's W5 FAILs it. (A human refused by its own lock
timeout is the same kind of refusal; it is not built here because its timing
window would make this witness unreliable.)

Each test runs one of `test_living_audience`'s own witnesses exactly as
unittest runs it, with the product changed IN-PROCESS only, and reads its
verdict. No product file changes. Fictional data only: the witnessed
module's own fictional campus.
"""
import threading
import unittest
from unittest import mock

from packages.spine.api import console_api
from packages.spine.notify import living_audience
from packages.spine.tests import test_living_audience as witnessed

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


def _off_main():
    return threading.current_thread() is not threading.main_thread()


def _a_park_write_300_ms_slow():
    """`open_task` as a product whose park write spends 300 ms before its
    INSERT: inside its own named ceiling (300 + 250 < 1000 ms), and late
    enough that W5 cannot judge the race."""
    real = living_audience.open_task

    def slower(cur, **kwargs):
        if _off_main():
            cur.execute("SELECT pg_sleep(0.3)")
        return real(cur, **kwargs)
    return slower


def _a_route_that_fails_after_the_answer():
    """The console's resolver as a product whose route fails after the
    answer is recorded: every named person gets a 500."""
    real = console_api.resolve_stale_task

    def failing(conn, **kwargs):
        real(conn, **kwargs)
        raise RuntimeError("a fictional fault after the answer was recorded")
    return failing


class ARefusalTheRaceCannotCauseIsJudged(unittest.TestCase):

    def _refused_by_the_product(self, kind, text, refusal):
        if ("'human': (500" not in text
                or "'human': (500, 'DeadlockDetected')" in text):
            raise TooSlowToDemonstrate(
                f"the human was not refused by {refusal}, the route's own "
                f"fault (or the deadlock check refused it first): {kind} "
                f"{text}")
        self.assertEqual(
            kind, "fail",
            f"a named person refused by {refusal}, which no race causes, was "
            f"not W5's product FAIL:\n{text}")
        self.assertIn("a named person's answer did not get 200", text)

    def test_a_a_ROUTE_that_FAILS_after_the_answer_is_judged_however_late(
            self):
        """BLOCKING. The product's park write spends 300 ms before its
        INSERT, and its console route fails after recording the answer, so
        every named person who answers gets a 500. Main's W5 FAILs it at "a
        named person's answer did not get 200"; this head says it cannot
        judge, because the organ began to wait 0.3 s after the human."""
        with mock.patch.object(living_audience, "open_task",
                               _a_park_write_300_ms_slow()), \
                mock.patch.object(console_api, "resolve_stale_task",
                                  _a_route_that_fails_after_the_answer()):
            kind, text = _verdict(W5)
        self._refused_by_the_product(kind, text, "RuntimeError")

    def test_b_a_ROUTE_that_FAILS_is_judged_when_the_YIELD_was_UNSEEN(self):
        """BLOCKING. The organ's park write takes the open park `FOR UPDATE
        NOWAIT` and yields at once, with no wait the watcher can read; the
        route fails after the answer. Main's W5 FAILs it; this head says it
        cannot judge."""
        real_open = living_audience.open_task

        def nowait(cur, **kwargs):
            cur.execute(
                "SELECT 1 FROM spine.escalation_tasks WHERE tenant_id=%s "
                "AND card_id=%s AND kind=%s AND resolved_at IS NULL "
                "FOR UPDATE NOWAIT",
                (kwargs["tenant_id"], kwargs["card_id"], kwargs["kind"]))
            return real_open(cur, **kwargs)

        with mock.patch.object(living_audience, "open_task", nowait), \
                mock.patch.object(console_api, "resolve_stale_task",
                                  _a_route_that_fails_after_the_answer()):
            kind, text = _verdict(W5)
        self._refused_by_the_product(kind, text, "RuntimeError")


if __name__ == "__main__":
    unittest.main()
