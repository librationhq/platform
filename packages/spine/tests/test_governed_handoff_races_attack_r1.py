"""#912 / pull request #919, the attacker's round one, as it stands after
round two: `RunnerTooSlow` and the child's sessions.

Round one found `RunnerTooSlow` reachable by a broken product in both places
it was raised (BLOCKING). Round two deleted it. What these tests hold now:

* `AttackR1TheExcuseIsReachableByABrokenProduct`: a product slow where the
  race still runs it ends as a product verdict, never as the runner's.
  - E27-W5: ROWS made 300 ms slower after its attempt statement (that
    statement is still sent inside the window) ends in the 55P03 FAIL.
  - C-W7: a dead worker whose session a leftover process keeps open ends in
    the bound's FAIL.
  - E27-W4 and W6. Round two took the locker's product work (W4's attempt
    INSERT, W6's card INSERT, and their deferred checks) out of the window, so
    a slow product no longer reaches the waiter at all. Round one's two tests
    of that were sent back once and accepted: these tests hold a race by
    construction and do not measure a product's speed (#912 records the
    speed question). They are replaced by what must still hold: the slow
    product WITH the stamp defect beside it ends in the stamp's FAIL. The
    defect is a sigma on the guard's own definition in this class's own
    database, restored by cleanup.
* `AttackR1TheChildIsKnownByAName` (round one: OPEN; cured by round two): a
  session the worker renames is still waited for.

The stand-ins for a broken product are triggers and guard definitions in this
class's own fresh database (each restored or dropped by cleanup), a wrapper on
`H._rows`, and a child process that leaves its socket to a sleeping
grandchild (killed by cleanup). The races module's own tests are driven
unchanged.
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
    """Round one's BLOCKING finding, cured by round two: see the module's
    docstring. Each test drives the races module's own test unchanged."""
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

    def _redefine(self, function, old, new):
        """A sigma in this class's own database: `function`'s definition with
        `old` replaced by `new`, exactly once, restored by cleanup (after the
        driven test's own cleanups) to the definition read here."""
        original = self.conn.execute('SELECT pg_get_functiondef(%s::regprocedure)', (function,)).fetchone()[0]
        self.assertEqual(original.count(old), 1, f'{function}: the text this sigma replaces is gone; rewrite it')
        self.addCleanup(self.conn.execute, original)
        self.conn.execute(original.replace(old, new))

    def test_E27_W4_a_slow_attempt_insert_never_hides_the_stamp_defect(self):
        """E27-W4 with hunk (d)'s defect (`eh_episode_guard` without its
        re-read) and, beside it, an attempt INSERT 300 ms slower (an AFTER
        INSERT trigger). Round two runs that INSERT before the discovery
        starts, so the slowness reaches nothing; the defect must still end in
        the stamp's FAIL."""
        self._slow_trigger('emergency_handoff_attempts',
                           'CREATE TRIGGER attack_r1_slow AFTER INSERT ON spine.emergency_handoff_attempts '
                           'FOR EACH ROW EXECUTE FUNCTION spine.attack_r1_slow()')
        reread = '  -- E-27: a discovery that waited on the card or the head is stamped after the wait.\n'
        self._redefine('spine.eh_episode_guard()', reread + '  moment:=clock_timestamp();\n', reread)
        with self.assertRaisesRegex(AssertionError, 'discovery is stamped before',
                                    msg='E27-W4: a slow attempt INSERT beside the stamp defect hid the defect'):
            R.GovernedHandoffCutCPerformerCure.test_E27_W4_a_discovery_that_waited_behind_another_episodes_rows_is_stamped_after_their_stamp(self)

    def test_E27_W5_slow_rows_are_the_products_verdict_never_the_runners(self):
        """E27-W5's locker sends ROWS' attempt statement, and whatever ROWS
        sends after it, in the server's batch: that work runs inside the
        uncertain write's 250 ms by construction. Here ROWS does one more
        300 ms read at its end (a wrapper on `H._rows`): the write's 55P03 must
        be a FAIL, never the runner's excuse (round one: it was the excuse).
        E27-W5 itself sends the organ's limits as 60 s (`gh.cutc_patient`), and
        nothing would then time out; here they go to the server as the organ
        asked for them."""
        from packages.spine.triage import handoff as H
        real = H._rows

        def slow_rows(cur, tenant_id, episode_id):
            real(cur, tenant_id, episode_id)
            cur.execute('SELECT pg_sleep(0.3)')
        with patch.object(H, '_rows', slow_rows), \
                patch.object(R.gh, 'cutc_patient', lambda conn: list(R.gh.CUTC_ORGAN_LIMITS)):
            self._a_product_verdict('E27-W5', lambda: R.GovernedHandoffCutCPerformerCure.test_E27_W5_an_uncertain_write_and_a_sibling_holding_rows_never_meet_in_a_lock_cycle(self))

    def test_E27_W6_a_slow_campus_write_never_hides_the_stamp_defect(self):
        """E27-W6 with hunk (a++)'s defect (`eh_outbox_guard`'s claimed branch
        without its tenant-row lock and re-read) and, beside it, a card INSERT
        whose commit-time check takes 300 ms longer (a deferred constraint
        trigger, the shape of 0126's `card_hold_consistency`). Round two runs
        that check before the claim starts, so the slowness reaches nothing;
        the defect must still end in the stamp's FAIL."""
        self._slow_trigger('cards',
                           'CREATE CONSTRAINT TRIGGER attack_r1_slow AFTER INSERT ON spine.cards '
                           'DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.attack_r1_slow()')
        self._redefine('spine.eh_outbox_guard()',
                       '  PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;moment:=clock_timestamp();\n',
                       '')
        with self.assertRaisesRegex(AssertionError, "the organ's claim is stamped before",
                                    msg='E27-W6: a slow campus write beside the stamp defect hid the defect'):
            R.GovernedHandoffCutCPerformerCure.test_E27_W6_the_organs_claim_that_waited_behind_a_campus_write_is_stamped_after_its_commit(self)

    def test_C_W7_a_dead_workers_session_kept_open_by_a_leftover_process_is_not_the_runners(self):
        """`cutc_sessions_ended` (C-W7, C-W8): a worker process exits, and the
        connection it opened with the child's name stays open, its transaction
        and its row lock alive, because a process the worker left behind
        inherited the socket. The database shows exactly what it shows for a
        server slow to read a closed socket. The bound's breach must be a
        FAIL (round one: it was raised as RunnerTooSlow, "this says nothing
        of the product"). Bound 2 s here; the cure's is 15 s."""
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
    """Round one's OPEN finding, cured by round two: see the module's docstring."""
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
        it is there. Round one's wait knew the child by its application_name
        and returned at once; round two's knows it by (pid, backend_start).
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
