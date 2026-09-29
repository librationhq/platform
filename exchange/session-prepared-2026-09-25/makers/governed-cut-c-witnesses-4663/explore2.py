# Scratch apparatus self-check on MY container only (SPINE_TEST_WORKER=4663). Never committed.
# Validates the Cut C kill-point apparatus against B's own typed SQL (the store fixture's
# prepare+claim+permit), since on B no beat ever reaches it.
import importlib, subprocess, sys, unittest
import psycopg
from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as r

db_util.start_db()

PREPARE = ('INSERT INTO spine.emergency_handoff_attempts(tenant_id,episode_id,contact_index,expected_store_uuid) '
           "VALUES(%s,%s,0,gen_random_uuid()) RETURNING attempt_id")
CLAIM = "UPDATE spine.emergency_handoff_outbox SET state='claimed',claimant='fictional-probe' WHERE tenant_id=%s AND attempt_id=%s"
PERMIT = 'INSERT INTO spine.emergency_handoff_permits(tenant_id,attempt_id) VALUES(%s,%s)'
CHILD = r'''
import sys
from packages.spine.tests import test_governed_handoff_races as r
dsn, tenant, episode = sys.argv[1:4]
c = r.cutc_watch(dsn, tenant, at_commit=lambda seen: 'exit' if any(r._CUTC_INTENT.search(s) for s in seen) else None)
with c.transaction():
    a = c.execute("INSERT INTO spine.emergency_handoff_attempts(tenant_id,episode_id,contact_index,expected_store_uuid) VALUES(%s,%s,0,gen_random_uuid()) RETURNING attempt_id", (tenant, episode)).fetchone()[0]
    c.execute("UPDATE spine.emergency_handoff_outbox SET state='claimed',claimant='fictional-probe' WHERE tenant_id=%s AND attempt_id=%s", (tenant, a))
    c.execute("INSERT INTO spine.emergency_handoff_permits(tenant_id,attempt_id) VALUES(%s,%s)", (tenant, a))
print('NOT REACHED')
'''


class Probe(unittest.TestCase):
    api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _episode(self):
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        return str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s) RETURNING episode_id',
                                     (db_util.TENANT, card)).fetchone()[0])

    def test_lose_ack_commits_then_closes(self):
        episode = self._episode()
        c = r.cutc_watch(db_util.DSN, db_util.TENANT, at_commit=lambda seen: 'lose_ack' if any(r._CUTC_INTENT.search(s) for s in seen) else None)
        with self.assertRaises(psycopg.OperationalError):
            with c.transaction():
                a = c.execute(PREPARE, (db_util.TENANT, episode)).fetchone()[0]
                c.execute(CLAIM, (db_util.TENANT, a))
                c.execute(PERMIT, (db_util.TENANT, a))
        self.assertTrue(c.closed)
        self.assertEqual(self.conn.execute("SELECT state FROM spine.emergency_handoff_outbox WHERE attempt_id=%s", (a,)).fetchone()[0], 'claimed')
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_permits WHERE attempt_id=%s', (a,)).fetchone()[0], 1)
        print('LOSE_ACK_OK', flush=True)

    def test_exit_before_commit_commits_nothing(self):
        episode = self._episode()
        p = subprocess.run([sys.executable, '-B', '-c', CHILD, db_util.DSN, db_util.TENANT, episode], cwd=db_util.REPO, capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 31, p.stderr[-2000:])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0], 0)
        print('EXIT_OK', flush=True)

    def test_pause_before_begin_holds_no_lock(self):
        import threading
        seen = []
        c = r.cutc_watch(db_util.DSN, db_util.TENANT, before_begin=lambda: seen.append(self.conn.execute(
            'SELECT count(*) FROM pg_locks l WHERE l.pid=%s AND l.locktype=%s', (c.info.backend_pid, 'relation')).fetchone()[0]))
        with c.transaction():
            c.execute('SELECT 1')
        self.assertEqual(seen, [0])
        print('PAUSE_POINT_OK', seen, flush=True)


if __name__ == '__main__':
    unittest.main(argv=['x'], exit=False)
    db_util.stop_db()
