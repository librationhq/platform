"""Attack, round three, on #930 (Part B of #886; #874): W5 tells the race's
one refusal (PostgreSQL's deadlock check) from every other by the TYPE of
the exception the in-process client re-raises. The same refusal, answered
by the route in another coat, is read as the product's.

Each test runs one of `test_living_audience`'s own witnesses exactly as
unittest runs it, with the runner stalled and the route changed IN-PROCESS
only, and reads its verdict. No product file changes. Fictional data only:
the witnessed module's own fictional campus.
"""
import threading
import time
import unittest
from datetime import timedelta
from unittest import mock

import psycopg
from fastapi import HTTPException

from packages.spine.api import console_api
from packages.spine.notify import living_audience
from packages.spine.tests import test_living_audience as witnessed

W5 = "test_c_a_NAMED_HUMANS_ANSWER_is_not_REFUSED_the_MACHINE_YIELDS"
#: The runner's stall: the organ's park write issued this long after the
#: human began waiting (the database's clock). Past 1 s less the organ's
#: 250 ms yield, so the human's own 1 s deadlock check finds the organ
#: waiting; short of 1 s, so the check has not yet run without it.
STALL_TO = 0.85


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


def _a_runner_stalled_before_the_park_write():
    """`open_task` on a CORRECT product, with the runner stalled after the
    organ's release until `STALL_TO` after the human began waiting."""
    real = living_audience.open_task

    def stalled(cur, **kwargs):
        if threading.current_thread() is not threading.main_thread():
            [(now, waitstart)] = [cur.execute(
                "SELECT clock_timestamp(), min(l.waitstart) FROM pg_locks l "
                "WHERE NOT l.granted AND %s = ANY(pg_blocking_pids(l.pid))",
                (cur.connection.info.backend_pid,)).fetchone()]
            if waitstart is not None:
                target = waitstart + timedelta(seconds=STALL_TO)
                while now < target:               # the injected wait
                    time.sleep((target - now).total_seconds())
                    [now] = cur.execute(
                        "SELECT clock_timestamp()").fetchone()
        return real(cur, **kwargs)
    return stalled


class TheRacesRefusalInAnotherCoat(unittest.TestCase):

    def _run(self, coat):
        real, refused = console_api.resolve_stale_task, []

        def answered_in_a_coat(conn, **kwargs):
            try:
                return real(conn, **kwargs)
            except psycopg.errors.DeadlockDetected as exc:
                refused.append(exc)
                if coat == "response":
                    # As `_handoff_conn` answers it on the handoff routes.
                    raise HTTPException(503, detail={
                        "code": "temporarily_unavailable",
                        "message": "The result is not confirmed."}) from exc
                if coat == "cause":
                    raise RuntimeError("the answer could not be recorded"
                                       ) from exc
                raise
        with mock.patch.object(living_audience, "open_task",
                               _a_runner_stalled_before_the_park_write()), \
                mock.patch.object(console_api, "resolve_stale_task",
                                  answered_in_a_coat):
            kind, text = _verdict(W5)
        if not refused:
            raise TooSlowToDemonstrate(
                f"the deadlock check did not refuse the human in this run: "
                f"{kind} {text}")
        return kind, text

    def test_a_the_CONTROL_the_deadlock_RAISED_cannot_be_judged(self):
        """The control, and today's route: a correct product, the runner
        stalled 0.85 s before the park write, the human refused by the
        deadlock check and the exception raised. W5 cannot judge it."""
        kind, text = self._run("raised")
        self.assertEqual(kind, "error", text)
        self.assertIn("refused by the database's deadlock check", text)

    @unittest.expectedFailure
    def test_b_the_deadlock_ANSWERED_or_WRAPPED_is_not_the_products_FAIL(self):
        """OPEN, under a condition nobody has said we support: a stale-task
        route that answers the deadlock check's refusal in another coat, as
        a 503 response (as `_handoff_conn` already does on the handoff
        routes) or as another exception whose cause it is. The product is
        correct and the runner stalled; the refusal is the race's alone. W5
        reads only the raised exception's TYPE, so both coats end as the
        product's FAIL ("did not get 200"), a slow runner's red that nobody
        can tell from a real one.
        EXPECTED_FAILURE: #TBD-w5-deadlock-in-another-coat, W5 recognises the deadlock check's refusal of the human from what the database did (or at least through the exception's cause), not from the type the client re-raises
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_living_audience.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        """
        verdicts = {coat: self._run(coat) for coat in ("response", "cause")}
        self.assertEqual(
            [coat for coat, (kind, _) in verdicts.items() if kind == "fail"],
            [], f"the race's own refusal, in another coat, read as the "
                f"product's FAIL: {verdicts}")


if __name__ == "__main__":
    unittest.main()
