"""#912 / pull request #919, the attacker's round two: what the move of the
locker's work out of the E27 window hides, and the paths by which the
child-session identity misses a session.

BLOCKING (`AttackR2TheCycleW5ExistsToCatch`). E27-W5 exists to catch an
uncertain write and a sibling holding ROWS meeting in a lock cycle:
`_uncertain` must take its locks in ROWS' order (card, head, episode, then the
outbox and attempt rows). Round two's locker takes the card, the head AND the
episode before the uncertain write starts, and leaves only ROWS' last
statement in the window. Suppose an uncertain write locks its episode, or the
campus's head, before the card. In production that deadlocks with a sibling
inside ROWS: the sibling holds the card and asks for the episode, while the
write holds the episode and asks for the card. In the test, the write now
simply waits on the episode the locker already holds, and W5 is green. On
main (c0713ba6) and on round one's head (7696a8dc), W5 is red on both
("a lock cycle").

OPEN (`AttackR2TheChildSessionsByAWrap`). The child knows its sessions through
a wrap of `psycopg.Connection.connect` and `psycopg.connect`, installed after
the child has imported the worker. A worker that binds `connect` by name at
import (`from psycopg import connect`, a style change) escapes it. C-W14's
fence check then finds no session and fails a correct product, and the
dead-child wait is empty, so C-W8 is back to the machine's speed (its revoke
gets 503 with the dead session's socket held 2 s). C-W14's "exactly one
session" also refuses a correct worker that keeps a second, idle session.
Not blocking: today's worker does neither.

Fictional campuses only. Every stand-in for a product change is in this
process (a wrapper) or in a child process's own startup (a `sitecustomize`
on its path); no product file is touched.
"""
import importlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as R

# Never a TestCase class at module scope (the loader would collect it): its namespace and its methods only.
_PD = vars(R.GovernedHandoffCutCPerformerCure)


class AttackR2TheCycleW5ExistsToCatch(unittest.TestCase):
    """BLOCKING: see the module's docstring. Each test drives the races
    module's own E27-W5 with an uncertain write whose first row lock is one
    ROWS takes after the card, and requires W5's lock-cycle FAIL."""
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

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

    def _out_of_order(self, what, first):
        """`_uncertain` as the product has it, after one more row lock taken
        first (under the same PRE: its SHARE locks and its 250 ms
        lock_timeout). W5 must end in its lock-cycle FAIL."""
        from packages.spine.triage import handoff as H
        real = H._uncertain

        def uncertain(conn, tenant_id, attempt_id, cause):
            with conn.transaction(), conn.cursor() as cur:
                H._pre(cur, tenant_id)
                ep = cur.execute('SELECT episode_id FROM spine.emergency_handoff_attempts WHERE tenant_id=%s '
                                 'AND attempt_id=%s', (tenant_id, attempt_id)).fetchone()[0]
                cur.execute(first, {'t': tenant_id, 'ep': ep})
                real(conn, tenant_id, attempt_id, cause)  # its own transaction nests as a savepoint
        with patch.object(H, '_uncertain', uncertain), self.assertRaisesRegex(
                AssertionError, 'lock cycle',
                msg=f'{what}: an uncertain write that takes this row before the card deadlocks in production with '
                    'a sibling inside ROWS (the sibling holds the card and asks for it), and E27-W5 did not see it: '
                    'its locker already held that row before the write started'):
            R.GovernedHandoffCutCPerformerCure.test_E27_W5_an_uncertain_write_and_a_sibling_holding_rows_never_meet_in_a_lock_cycle(self)

    def test_E27_W5_an_uncertain_write_that_locks_its_episode_before_the_card_is_a_lock_cycle(self):
        """The episode row first, then ROWS (card, head, episode, attempts)."""
        self._out_of_order('the episode first', 'SELECT 1 FROM spine.emergency_handoffs WHERE tenant_id=%(t)s '
                                                'AND episode_id=%(ep)s FOR UPDATE')

    def test_E27_W5_an_uncertain_write_that_locks_the_head_before_the_card_is_a_lock_cycle(self):
        """The campus's head row first, then ROWS."""
        self._out_of_order('the head first', 'SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=%(t)s '
                                             'FOR UPDATE')


class AttackR2TheChildSessionsByAWrap(unittest.TestCase):
    """OPEN: see the module's docstring."""
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    @unittest.expectedFailure
    def test_a_session_the_worker_opens_through_connect_bound_at_import_is_known(self):
        """A child process that bound `connect` by name before the wrap was
        installed (as the child imports the worker before it installs the wrap),
        then opens a session holding a row lock: the wrap must record it.
        It records nothing.
        EXPECTED_FAILURE: #1190, cutc child sessions every path, the races module knows every session a child opens, by any path the worker may use (a name bound at import included), so a worker's style change neither empties the dead-child wait nor fails C-W14's fence check
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_governed_handoff_races.py
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        """
        folder = tempfile.TemporaryDirectory(prefix='fictional-attack-r2-')
        self.addCleanup(folder.cleanup)
        sessions = Path(folder.name) / 'sessions'
        child = ('import sys\n'
                 'from psycopg import connect  # bound by name, as a worker module would at import\n'
                 'from packages.spine.tests.test_governed_handoff_races import cutc_record_sessions\n'
                 'cutc_record_sessions(sys.argv[2])\n'
                 'conn = connect(sys.argv[1])\n'
                 "conn.execute('SELECT 1 FROM spine.tenants WHERE tenant_id=%s FOR UPDATE', (sys.argv[3],))\n"
                 'print(conn.info.backend_pid, flush=True)\n'
                 'sys.stdin.read()  # held open until the parent closes stdin\n')
        proc = subprocess.Popen([sys.executable, '-B', '-c', child, db_util.DSN, str(sessions), db_util.TENANT],
                                cwd=db_util.REPO, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

        def reap():
            proc.stdin.close()
            proc.wait(timeout=30)
        self.addCleanup(reap)
        pid = int(proc.stdout.readline())
        self.assertIn(pid, [p for p, _ in R.cutc_child_sessions(sessions)],
                      'the child opened a session, holding a row lock, that its session record does not name: the '
                      'dead-child wait does not wait for it and C-W14 does not see it')

    @unittest.expectedFailure
    def test_C_W14_accepts_a_correct_worker_that_keeps_a_second_session(self):
        """C-W14 driven unchanged, its child's worker keeping one more idle
        session beside its working one (installed by a `sitecustomize` on the
        child's path only). The worker is correct: its fence is open, with
        its locks, through the callback. C-W14 must pass. Its fence check
        requires exactly one session and fails it.
        EXPECTED_FAILURE: #1191, cutc w14 one fence session, C-W14's fence check requires exactly one of the child's sessions to be idle in transaction holding the fence's PRE lock, whatever other sessions the worker keeps
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_governed_handoff_races.py
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        """
        folder = tempfile.TemporaryDirectory(prefix='fictional-attack-r2-site-')
        self.addCleanup(folder.cleanup)
        (Path(folder.name) / 'sitecustomize.py').write_text(
            'import sys\n'
            f'sys.path.insert(0, {str(db_util.REPO)!r})\n'
            'import psycopg\n'
            'from packages.spine import worker\n'
            '_real, _side = worker._connect, []\n'
            'def _connect(dsn, tenant_id):\n'
            '    conn = _real(dsn, tenant_id)\n'
            '    _side.append(psycopg.connect(dsn, autocommit=True))  # a second, idle session\n'
            '    return conn\n'
            'worker._connect = _connect\n')
        path = os.pathsep.join(p for p in (folder.name, os.environ.get('PYTHONPATH')) if p)
        with patch.dict(os.environ, {'PYTHONPATH': path}):
            R.GovernedHandoffCutCProcessDeath.test_C_W14_a_lease_that_expires_during_a_live_callback_is_not_stolen(self)
