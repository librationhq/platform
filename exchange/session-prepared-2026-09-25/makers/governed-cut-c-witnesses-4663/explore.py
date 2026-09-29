# Scratch exploration on MY container only (SPINE_TEST_WORKER=4663). Never committed.
import importlib, json, os, sys, time, unittest
from unittest.mock import patch
import psycopg
from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as g

t0 = time.monotonic()
db_util.start_db()
print('START_DB_SECONDS', round(time.monotonic() - t0, 1), flush=True)


class Probe(unittest.TestCase):
    api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        g.handoff_isolated_store_fixture(self)

    def test_probe(self):
        from packages.spine.worker import beat
        g.handoff_ratify(self); g.handoff_fold(self)
        report, card = g.handoff_web(self); g.handoff_fold(self)
        path, fake = g.handoff_owned_fake(self)
        out = beat(self.conn, tenant_id=db_util.TENANT, adapter=fake, claimant='probe')
        print('BEAT_ISOLATED', json.dumps(out, default=str), flush=True)
        with self.conn.transaction():
            out2 = beat(self.conn, tenant_id=db_util.TENANT, adapter=fake, claimant='probe')
            print('INTRANS_AFTER', self.conn.info.transaction_status, flush=True)
        print('BEAT_INTRANS_ERRORS', json.dumps(out2['errors']), flush=True)
        # the cap change and a newer graph release, owner-labelled
        with self.conn.transaction():
            v = self.conn.execute("SELECT value,version FROM spine.send_policy WHERE policy_key='blast_radius_cap'").fetchone()
            self.conn.execute("UPDATE spine.send_policy SET value=%s WHERE policy_key='blast_radius_cap'", (json.dumps({'cap': v[0]['cap'] + 1}),))
            print('CAP', v, self.conn.execute("SELECT value,version FROM spine.send_policy WHERE policy_key='blast_radius_cap'").fetchone(), flush=True)
            raise psycopg.Rollback()
        cols = self.conn.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='spine' AND table_name='releases' ORDER BY ordinal_position").fetchall()
        print('RELEASE_COLUMNS', cols, flush=True)
        print('GRAPH', self.conn.execute("SELECT g.release_id,r.ratified_at,g.ontology_release FROM spine.graph_releases g JOIN spine.releases r USING(release_id) WHERE g.tenant_id=%s", (db_util.TENANT,)).fetchall(), flush=True)
        # the connection subclass: forward COMMIT, then drop the socket
        class Watch(psycopg.Connection):
            def _exec_command(self, command, result_format=psycopg.pq.Format.TEXT):
                if command == b'COMMIT' and getattr(self, 'arm', False):
                    result = yield from super()._exec_command(command, result_format)
                    self.pgconn.finish()
                    raise psycopg.OperationalError('fictional acknowledgment loss after COMMIT')
                return (yield from super()._exec_command(command, result_format))
        w = Watch.connect(db_util.DSN, autocommit=True)
        w.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
        w.arm = True
        try:
            with w.transaction():
                w.execute('CREATE TEMP TABLE IF NOT EXISTS probe_x(i int)')
        except psycopg.OperationalError as exc:
            print('ACK_LOSS', type(exc).__name__, exc, 'closed=', w.closed, flush=True)


if __name__ == '__main__':
    unittest.main(argv=['x'], exit=False)
    db_util.stop_db()
