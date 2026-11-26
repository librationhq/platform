"""Attack on #1000 (issue 991), confirm round: a wait that reads the state
once, ignores the answer and sleeps past the hold.

FINDING OPEN. It was there before the change: main's file passes this wait
too. The held witnesses of `test_bootstrap_ri` require that a read made by
the wait saw the held backend present (main: any client present after the
hold was sent; this change: the held pid, after the server showed it
holding). Neither requires that the wait RETURNED on a read that showed the
backend gone. A wait that reads once while the server holds the backend,
ignores what it read, and sleeps past the hold therefore passes both
witnesses: its one read sees the backend present, the sleep outlasts the
hold, the backend leaves on its own and the bridge meets no one.
Fault: packages/spine/tests/test_bootstrap_ri.py, `_lost_ack_with_held`
(`observed_read` and the presence assertion).
The held state is the server's own: a `pg_sleep(HOLD_S)` the test puts on the
backend's wire. The broken wait makes its one read through the module's
`_clients_on` (the read the witness observes) and then sleeps HOLD_S + 3 s, so
the hold has ended before it returns, at any speed of the client.
"""
import time
import unittest
from unittest import mock

from packages.spine.tests import test_bootstrap_ri as ri

MARGIN_S = 3


def _a_wait_that_reads_once_and_ignores_it(pids, what, executor=None):
    datname = ri.db_util.DSN.rsplit('/', 1)[1]
    with ri.db_util._admin() as watch:
        ri._clients_on(watch, datname)  # read once; the answer is ignored
    time.sleep(ri.BootstrapBoundary.HOLD_S + MARGIN_S)
    return 1


class TheHeldWitnessesNeedTheWaitToReturnOnTheBackendGone(unittest.TestCase):
    def _run_held_witness(self, name):
        result = unittest.TestResult()
        with mock.patch.object(ri, '_await_sole_client', _a_wait_that_reads_once_and_ignores_it):
            unittest.TestSuite([ri.BootstrapBoundary(name)]).run(result)
        return result

    @unittest.expectedFailure
    def test_OPEN_the_retry_witness_fails_when_the_wait_reads_once_and_sleeps_past_the_hold(self):
        """OPEN (attack on #1000, confirm round): there before the change, on
        main's file as well; no wait of this shape exists today.
        EXPECTED_FAILURE: the held witness requires that the last read made by the wait it confirmed saw the held backend gone, so a wait that reads it present once and sleeps past the hold fails.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_bootstrap_ri.py
        """
        result = self._run_held_witness('test_the_retry_waits_for_the_relay_backend_the_server_holds')
        self.assertFalse(result.wasSuccessful(),
                         'the relay witness passed with a wait that read the held backend present '
                         'once, ignored it and slept past the hold')

    @unittest.expectedFailure
    def test_OPEN_the_first_session_witness_fails_when_the_wait_reads_once_and_sleeps_past_the_hold(self):
        """OPEN (attack on #1000, confirm round): there before the change, on
        main's file as well; no wait of this shape exists today. The relay's
        later wait also reads; only the reads of the wait that was confirmed
        may count.
        EXPECTED_FAILURE: the held witness requires that the last read made by the wait it confirmed saw the held backend gone, so a wait that reads it present once and sleeps past the hold fails.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_bootstrap_ri.py
        """
        result = self._run_held_witness('test_the_relay_bridge_waits_for_the_first_session_the_server_holds')
        self.assertFalse(result.wasSuccessful(),
                         'the first-session witness passed with a wait that read the held backend '
                         'present once, ignored it and slept past the hold')
