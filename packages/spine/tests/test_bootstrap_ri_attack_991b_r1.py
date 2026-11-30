"""Attack on the cure of issue 991 (the held witnesses require that the wait
returned on a read that saw the held backend gone), round one: a wait that
reads the held backend present, lets the hold run out, reads once more and
returns, deciding on neither read.

FINDING OPEN. It was there before the change: main's file passes this wait
too. The cure requires that the last read made by the confirmed wait saw the
held backend gone. This wait meets that without acting on any read: its one
read while the server holds the backend sees it present and is ignored; it
reads again only once the backend has left, and returns whatever that read
says. The commonest wait of this shape is a sleep with a read on each side
(`read; sleep(HOLD_S + 3); read; return`), the shape the flake of 26 November
came from: the attack's break M1 puts it into `_await_sole_client` itself and
both changed modules stay green.
Fault: packages/spine/tests/test_bootstrap_ri.py, `_lost_ack_with_held`
(`observed_read` and the last-read assertion): it records what each read
showed, never whether the wait acted on an answer that showed the backend
present.
The held state is the server's own: a `pg_sleep(HOLD_S)` the test puts on the
backend's wire. So that no machine's speed decides the outcome, the broken
wait does not sleep: what ends it is a poll of the server's own record that
the witness does not observe (an injected wait standing for a sleep that
outlasted the hold), and both of its reads through the module's
`_clients_on` (the reads the witness observes) are ignored.
"""
import time
import unittest
from unittest import mock

from packages.spine.tests import test_bootstrap_ri as ri


def _a_wait_whose_reads_decide_nothing(pids, what, executor=None):
    datname = ri.db_util.DSN.rsplit('/', 1)[1]
    deadline = time.monotonic() + ri.BACKEND_EXIT_BOUND_S
    with ri.db_util._admin() as watch:
        ri._clients_on(watch, datname)  # an observed read; its answer is ignored
        while watch.execute(  # what ends the wait: a read the witness does not observe
                "SELECT count(*) FROM pg_catalog.pg_stat_activity "
                "WHERE datname = %s AND pid = ANY(%s)", (datname, list(pids))).fetchone()[0]:
            if time.monotonic() >= deadline:
                raise ri.RunnerTooSlow(f'RunnerTooSlow: {what} (backend {sorted(pids)}) was '
                                       f'still connected after {ri.BACKEND_EXIT_BOUND_S}s')
        ri._clients_on(watch, datname)  # an observed read; its answer is ignored too
    return 2


class TheHeldWitnessesNeedTheWaitToActOnItsReads(unittest.TestCase):
    def _run_held_witness(self, name):
        result = unittest.TestResult()
        with mock.patch.object(ri, '_await_sole_client', _a_wait_whose_reads_decide_nothing):
            unittest.TestSuite([ri.BootstrapBoundary(name)]).run(result)
        return result

    @unittest.expectedFailure
    def test_OPEN_the_retry_witness_fails_a_wait_that_acts_on_none_of_its_reads(self):
        """OPEN (attack on the cure of issue 991, round one): there before
        the change, on main's file as well; no wait of this shape exists today.
        EXPECTED_FAILURE: the held witness requires that the confirmed wait acted on its reads, so a wait that reads the held backend present, ignores it, and returns on a later read whatever that read showed fails.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_bootstrap_ri.py
        """
        result = self._run_held_witness('test_the_retry_waits_for_the_relay_backend_the_server_holds')
        self.assertFalse(result.wasSuccessful(),
                         'the relay witness passed with a wait that read the held backend present, '
                         'ignored it, and returned on a later read whatever that read showed')

    @unittest.expectedFailure
    def test_OPEN_the_first_session_witness_fails_a_wait_that_acts_on_none_of_its_reads(self):
        """OPEN (attack on the cure of issue 991, round one): there before
        the change, on main's file as well; no wait of this shape exists today.
        EXPECTED_FAILURE: the held witness requires that the confirmed wait acted on its reads, so a wait that reads the held backend present, ignores it, and returns on a later read whatever that read showed fails.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_bootstrap_ri.py
        """
        result = self._run_held_witness('test_the_relay_bridge_waits_for_the_first_session_the_server_holds')
        self.assertFalse(result.wasSuccessful(),
                         'the first-session witness passed with a wait that read the held backend '
                         'present, ignored it, and returned on a later read whatever that read showed')
