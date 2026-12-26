"""Attack on #1000 (issue 991), round one: what the two held witnesses of
`test_bootstrap_ri` still prove once their precondition is confirmed before
the wait instead of being read by the wait.

FINDING BLOCKING. On main, `_lost_ack_with_held` required that a read made BY
THE WAIT (`_clients_on`, recorded as `reads`) saw the held backend present, so
a wait that did not read the database while the server held that backend
failed the witness. The change replaced that requirement with `_confirm_hold`,
a read the test makes itself before calling the wait, and dropped `reads`.
A wait that never reads the state and only sleeps past the hold now passes
both held witnesses: the server holds the backend for HOLD_S, the sleep
outlasts it, the backend leaves on its own, and the retry meets no one.
Fault: packages/spine/tests/test_bootstrap_ri.py, `_lost_ack_with_held`
(`confirmed_wait` and the self-check that replaced the `reads` assertion).
The held state is the server's own: a `pg_sleep(HOLD_S)` the test puts on the
backend's wire. A hold now lasts until the test ends it, so the broken wait's
sleep past the hold is that end, made here after the server already showed the
hold running, and the backend gone: the hold has ended before the wait
returns, at any speed of the client.
"""
import unittest
from unittest import mock

from packages.spine.tests import test_bootstrap_ri as ri


def _a_wait_that_only_sleeps(pids, what, executor=None):
    """The defect #902 cured, in its plainest form: no read of the database,
    a sleep the hold does not outlast. The hold's end is made, not slept for,
    and no read of it is one the witness observes."""
    ri._end_backends(pids)
    ri._until_gone(pids, what)
    return 0


class TheHeldWitnessesStillNeedTheWaitToReadTheState(unittest.TestCase):
    def _fails_for_its_own_reason(self, result, which):
        """The inner run ran its one test, had no error and failed on the
        witness's own assertion. A run that never reached its database is not
        successful either, and proves nothing."""
        ended = '\n'.join(line for _, text in result.errors + result.failures
                          for line in text.strip().splitlines()[-6:])
        self.assertEqual(
            (result.testsRun, len(result.errors), len(result.failures)), (1, 0, 1),
            f'the inner run did not end on its one assertion; its last lines:\n{ended}')
        self.assertIn(f'the wait never read the held {which} backend', result.failures[0][1],
                      f'the inner run failed for another reason; its last lines:\n{ended}')

    def _run_held_witness(self, name):
        result = unittest.TestResult()
        with mock.patch.object(ri, '_await_sole_client', _a_wait_that_only_sleeps):
            unittest.TestSuite([ri.BootstrapBoundary(name)]).run(result)
        return result

    def test_the_retry_witness_fails_when_the_wait_only_sleeps_past_the_hold(self):
        result = self._run_held_witness('test_the_retry_waits_for_the_relay_backend_the_server_holds')
        self.assertFalse(result.wasSuccessful(),
                         'the relay witness passed with a wait that never read the database and '
                         'only slept past the hold: it no longer proves the retry waits for the '
                         'held backend to leave')
        self._fails_for_its_own_reason(result, 'relay')

    def test_the_first_session_witness_fails_when_the_wait_only_sleeps_past_the_hold(self):
        result = self._run_held_witness('test_the_relay_bridge_waits_for_the_first_session_the_server_holds')
        self.assertFalse(result.wasSuccessful(),
                         'the first-session witness passed with a wait that never read the '
                         'database and only slept past the hold: it no longer proves the bridge '
                         'waits for the held backend to leave')
        self._fails_for_its_own_reason(result, 'first')
