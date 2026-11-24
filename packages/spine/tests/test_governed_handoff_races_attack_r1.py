"""#912 / pull request #919, the attacker's round one: the new `RunnerTooSlow`
excuse of the governed handoff's race module, and the name its cure knows a
dead child's session by.

BLOCKING (`AttackR1TheExcuseIsReachableByABrokenProduct`). The change adds an
excuse that, in its own words, is raised "never where a broken product could
be the cause" and "says nothing of the product". A broken product reaches it
in both places it is raised:

* E27-W4, W5 and W6 (`_e27_judge`). The excuse is granted when the waiter's
  55P03 names the locked relation and the locker's COMMIT came 250 ms or more
  after the waiter's `waitstart`. Inside that span the construction itself
  runs the PRODUCT's statements: W4's attempt INSERT and its triggers (and
  the deferred capture checks at the COMMIT), W5's remaining ROWS statements
  (`H._rows`' own, sent in the batch), W6's card INSERT's deferred hold check
  at the COMMIT. A product whose own work there takes 300 ms longer is
  reported as this machine's slowness, and the stamp and cycle assertions
  behind the judge are never reached (with W4's or W6's stamp defect added,
  the run still says only "too slow"). Before the change the same products
  ended in a FAIL (the 55P03, a product verdict).
* C-W7 and C-W8 (`cutc_sessions_ended`). The reading is "a session with the
  child's name is still in pg_stat_activity 15 s after the child exited". The
  database cannot show that its socket is closed: a worker that leaves its
  connection to a process that outlives it (a helper that inherits the
  socket) looks the same, and keeps the dead worker's transaction and locks
  alive. It is reported as "the server has not read its closed socket".
  Before the change that worker failed C-W8 (the revoke's 503).

The stand-ins for a broken product are a trigger in this class's own fresh
database (dropped by cleanup), a wrapper on `H._rows`, and a child process
that leaves its socket to a sleeping grandchild (killed by cleanup). The
races module's own tests are driven unchanged.

OPEN (`AttackR1TheChildIsKnownByAName`). The cure knows a child's sessions by
the `application_name` it puts in the child's DSN, a setting any session may
change. A worker that names its own sessions (`SET application_name`, an
ordinary observability change in `worker._connect`) empties the dead-child
wait, so C-W8's frozen child (and C-W7's campuses a and b) are back to the
machine's speed, and C-W14's fence check fails a correct product. Not
blocking: today's worker sets no name.
"""
import importlib
import os
import signal
import subprocess
import sys
import unittest
from unittest.mock import patch

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as R

# Never a TestCase class at module scope (the loader would collect it): its namespace and its methods only.
_PD = vars(R.GovernedHandoffCutCPerformerCure)

# #912 round two deleted the excuse: an excuse that no longer exists is still
# never accepted (an empty tuple catches nothing).
_EXCUSE = getattr(R, 'RunnerTooSlow', ())

# 300 ms more of the product's own work: the stand-in for a slow product.
_SLOW = ('CREATE OR REPLACE FUNCTION spine.attack_r1_slow() RETURNS trigger LANGUAGE plpgsql '
         'AS $$ BEGIN PERFORM pg_sleep(0.3); RETURN NULL; END $$')


class AttackR1TheExcuseIsReachableByABrokenProduct(unittest.TestCase):
    """BLOCKING: see the module's docstring. Each test drives the races
    module's own test with a product that is slow where the construction
    runs it, and requires a product verdict (a FAIL), never the excuse."""
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    # The races module's apparatus, borrowed unchanged (from the class's own
    # namespace, so its static methods stay static).
    _row = _PD['_row']
    _prepare = _PD['_prepare']
    _claim = _PD['_claim']
    _permit = _PD['_permit']
    _app = _PD['_app']
    _discover = _PD['_discover']
    _E27_HEADS = _PD['_E27_HEADS']
    _E27_WAIT = _PD['_E27_WAIT']
    _at = _PD['_at']
    _refusal = _PD['_refusal']
    _watching = _PD['_watching']
    _thread = _PD['_thread']
    _e27_locker = _PD['_e27_locker']
    _e27_release = _PD['_e27_release']
    _e27_armed = _PD['_e27_armed']
    _e27_judge = _PD['_e27_judge']

    def _slow_trigger(self, table, ddl):
        """The stand-in trigger on `table`, dropped after the driven test's own
        cleanups (registered first, so it runs last)."""
        self.addCleanup(self.conn.execute, 'DROP FUNCTION spine.attack_r1_slow()')
        self.addCleanup(self.conn.execute, f'DROP TRIGGER attack_r1_slow ON spine.{table}')
        self.conn.execute(_SLOW)
        self.conn.execute(ddl)

    def _a_product_verdict(self, what, drive):
        """A product slow where the race runs it must end as a product verdict:
        the judge's FAIL on the waiter's 55P03. Never `RunnerTooSlow`."""
        try:
            drive()
        except _EXCUSE as exc:
            self.fail(f"{what}: a product whose own work inside the locker's window takes 300 ms longer is "
                      f"reported as this machine's slowness, which 'says nothing of the product': {exc}")
        except AssertionError as exc:
            self.assertIn('55P03', str(exc), f'{what}: the driven test failed elsewhere than on the late release')
            return
        self.fail(f'{what}: the premise is gone: the slow product did not make the waiter time out')

    def test_E27_W4_a_slow_attempt_insert_is_the_products_verdict_never_the_runners(self):
        """E27-W4's locker prepares episode 2's attempt INSERT after the server
        saw the discovery wait: the product's attempt triggers (guard, mirrors,
        outbox and staging writes) run inside the discovery's 250 ms by
        construction. Here they take 300 ms longer (an AFTER INSERT trigger):
        the discovery's 55P03 must be a FAIL. It is raised as RunnerTooSlow."""
        self._slow_trigger('emergency_handoff_attempts',
                           'CREATE TRIGGER attack_r1_slow AFTER INSERT ON spine.emergency_handoff_attempts '
                           'FOR EACH ROW EXECUTE FUNCTION spine.attack_r1_slow()')
        self._a_product_verdict('E27-W4', lambda: R.GovernedHandoffCutCPerformerCure.test_E27_W4_a_discovery_that_waited_behind_another_episodes_rows_is_stamped_after_their_stamp(self))

    def test_E27_W5_slow_rows_are_the_products_verdict_never_the_runners(self):
        """E27-W5's locker sends the rest of the product's own `H._rows` in the
        server's batch: whatever ROWS does after the card runs inside the
        uncertain write's 250 ms by construction. Here ROWS does one more
        300 ms read (a wrapper on `H._rows`): the write's 55P03 must be a FAIL.
        It is raised as RunnerTooSlow."""
        from packages.spine.triage import handoff as H
        real = H._rows

        def slow_rows(cur, tenant_id, episode_id):
            real(cur, tenant_id, episode_id)
            cur.execute('SELECT pg_sleep(0.3)')
        with patch.object(H, '_rows', slow_rows):
            self._a_product_verdict('E27-W5', lambda: R.GovernedHandoffCutCPerformerCure.test_E27_W5_an_uncertain_write_and_a_sibling_holding_rows_never_meet_in_a_lock_cycle(self))

    def test_E27_W6_a_slow_campus_write_is_the_products_verdict_never_the_runners(self):
        """E27-W6's locker is "an ordinary campus write": a card INSERT, whose
        deferred checks run at the COMMIT the server sends inside the organ's
        250 ms, by construction. Here its commit-time check takes 300 ms longer
        (a deferred constraint trigger, the shape of 0126's
        `card_hold_consistency`): the claim's 55P03 must be a FAIL. It is
        raised as RunnerTooSlow."""
        self._slow_trigger('cards',
                           'CREATE CONSTRAINT TRIGGER attack_r1_slow AFTER INSERT ON spine.cards '
                           'DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.attack_r1_slow()')
        self._a_product_verdict('E27-W6', lambda: R.GovernedHandoffCutCPerformerCure.test_E27_W6_the_organs_claim_that_waited_behind_a_campus_write_is_stamped_after_its_commit(self))

    def test_C_W7_a_dead_workers_session_kept_open_by_a_leftover_process_is_not_the_runners(self):
        """`cutc_sessions_ended` (C-W7, C-W8): a worker process exits, and the
        connection it opened with the child's name stays open, its transaction
        and its row lock alive, because a process the worker left behind
        inherited the socket. The database shows exactly what it shows for a
        server slow to read a closed socket. The bound's breach must be a
        FAIL; it is raised as RunnerTooSlow ("this says nothing of the
        product"). Bound 2 s here; the cure's is 15 s."""
        # (#912 round two: the races module knows a child's sessions by the
        # server's (pid, backend_start); the worker reports its own.)
        worker = ('import os, subprocess, sys, psycopg\n'
                  'conn = psycopg.connect(sys.argv[1])\n'
                  "conn.execute('SELECT 1 FROM spine.tenants WHERE tenant_id=%s FOR UPDATE', (sys.argv[2],))\n"
                  "who = conn.execute('SELECT pid, backend_start::text FROM pg_stat_activity WHERE pid=pg_backend_pid()').fetchone()\n"
                  "helper = subprocess.Popen(['sleep', '60'], pass_fds=(conn.pgconn.socket,), stdin=subprocess.DEVNULL,\n"
                  '                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n'
                  "print(helper.pid, who[0], who[1], sep='|', flush=True)\n"
                  'os._exit(0)\n')
        done = subprocess.run([sys.executable, '-c', worker, db_util.DSN,
                               db_util.TENANT], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        helper, pid, started = done.stdout.strip().split('|')
        helper = int(helper)

        def reap():
            try:
                os.kill(helper, signal.SIGKILL)
            except ProcessLookupError:
                pass
        self.addCleanup(reap)
        try:
            R.cutc_sessions_ended(self, [(int(pid), started)], bound=2)
        except _EXCUSE as exc:
            self.fail('a dead worker whose session a leftover process keeps open (its locks with it) is reported '
                      f'as a server that has not read a closed socket: {exc}')
        except AssertionError:
            return  # a product verdict
        self.fail('the premise is gone: the session ended although a living process holds its socket')


class AttackR1TheChildIsKnownByAName(unittest.TestCase):
    """OPEN: see the module's docstring."""
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def test_a_child_session_the_worker_names_itself_is_still_waited_for(self):
        """A child's connection opened from its spec's DSN, then named by the
        worker itself, holding a row lock (a dead child's lingering session
        stands here as a live one): the dead-child wait must not return while
        it is there. It returns at once, because the session no longer
        carries the child's name; under the same worker, C-W14's fence check
        finds no session and fails a correct product.
        """
        child = psycopg.connect(db_util.DSN)  # not autocommit
        self.addCleanup(child.close)
        # what the child's session hook records (#912 round two): the server's own identity
        who = child.pgconn.exec_(b'SELECT pid, backend_start::text FROM pg_stat_activity WHERE pid = pg_backend_pid()')
        sessions = [(int(who.get_value(0, 0)), who.get_value(0, 1).decode())]
        child.execute("SET application_name = 'fictional-spine-worker'")  # what a worker naming its sessions does
        child.execute('SELECT 1 FROM spine.tenants WHERE tenant_id=%s FOR UPDATE', (db_util.TENANT,))
        with self.assertRaises((_EXCUSE, self.failureException),
                               msg="the dead-child wait returned while a session the child opened still holds its "
                                   'lock: it knows the child only by a name the worker changed'):
            R.cutc_sessions_ended(self, sessions, bound=1)
