"""Finite fictional worker → observer → independent receipt/readback witness.

No production delivery, health verdict, host durability or E* admission. Real
workers naturally finish --once; only ordinary local fixture resources exist.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

import psycopg
from packages.spine.tests import db_util

ROOT = Path(__file__).resolve().parents[3]
ENTRY = 'packages.spine.operations.beat_watch'
RECEIVER = 'packages.spine.tests.beat_watch_receiver'


def fixture_config(state, socket_path):
    return dict(observer_id='fictional-worker4650-watch', tenant_id=db_util.TENANT,
                configured_generation='fictional-generation-1', enabled=True,
                expected_since='2026-01-01T00:00:00+00:00',
                mode='fictional_local', state_dir=str(state),
                receiver_id='fictional-receiver4650', socket_path=str(socket_path),
                policy=dict(policy_id='fictional-4650-v1', poll_seconds=0.15,
                            stale_seconds=2.5, corroboration_seconds=0.4,
                            startup_grace_seconds=3.0, clock_tolerance_seconds=0.3,
                            connect_timeout_seconds=1, statement_timeout_seconds=1,
                            io_timeout_seconds=0.4, retry_seconds=0.2,
                            max_attempts=4, alert_unavailable=True))


class ProcessFixture:
    def setUp(self):
        self.children = []
        self.child_records = []
        self.temp = None
        self.addCleanup(lambda: self.temp.cleanup() if self.temp else None)
        self.addCleanup(self.close_children)
        self.temp = tempfile.TemporaryDirectory(prefix='bw4650-', dir='/private/tmp')
        self.directory = Path(self.temp.name)
        self.config = fixture_config(self.directory, self.directory / 'r.sock')
        self.config_path = self.directory / 'config.json'
        # Allowlist: no inherited real provider/TSA configuration is available.
        self.env = {k: os.environ[k] for k in ('PATH', 'HOME', 'TMPDIR') if k in os.environ}
        self.env.update(PYTHONDONTWRITEBYTECODE='1', SPINE_TEST_WORKER=str(db_util.WORKER),
                        SPINE_DATABASE_URL=db_util.DSN, SPINE_TENANT_ID=db_util.TENANT,
                        BEAT_WATCH_DSN=db_util.DSN)
        self.save_config()

    def save_config(self):
        self.config_path.write_text(json.dumps(self.config))

    def command(self, module, *args):
        return [sys.executable, '-m', module, *map(str, args)]

    def run_child(self, module, *args, expected=0):
        cmd = self.command(module, *args)
        p = subprocess.run(cmd, cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=45)
        self.child_records.append(dict(command=cmd, exit=p.returncode, stdout=p.stdout, stderr=p.stderr))
        self.assertEqual(p.returncode, expected, p.stderr)
        return p

    def spawn(self, module, *args):
        # Cleanup registered in setUp before any child acquisition.
        cmd = self.command(module, *args)
        p = subprocess.Popen(cmd, cwd=ROOT, env=self.env, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True)
        self.children.append((p, cmd))
        return p

    def close_children(self):
        for p, cmd in self.children:
            out, err = p.communicate(timeout=45)  # every child has a natural finite budget
            self.child_records.append(dict(command=cmd, exit=p.returncode, stdout=out, stderr=err))
        self.children.clear()

    def observer(self, command, *args, expected=0):
        return self.run_child(ENTRY, command, '--config', self.config_path, *args, expected=expected)

    def exported(self):
        return json.loads(self.observer('export').stdout)

    def until(self, predicate, seconds=8):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            value = self.exported()
            if predicate(value):
                return value
            time.sleep(0.1)
        self.fail('finite observation budget elapsed: ' + json.dumps(value))

    def sample(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            row = conn.execute('SELECT tenant_id::text, last_beat_at, clock_timestamp() '
                               'FROM spine.tenants WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()
        return dict(tenant_id=row[0], mark=row[1].isoformat() if row[1] else None,
                    db_time=row[2].isoformat())

    def receiver(self, seconds=22, refuse=0):
        return self.spawn(RECEIVER, 'serve', '--state', self.directory / 'receiver.sqlite',
                          '--socket', self.directory / 'r.sock', '--receiver-id', 'fictional-receiver4650',
                          '--budget', seconds, '--refuse-first', refuse)

    def receiver_read(self):
        return json.loads(self.run_child(RECEIVER, 'export', '--state', self.directory / 'receiver.sqlite').stdout)

    def save_evidence(self, name, **data):
        target = os.environ.get('BEAT_WATCH_TEST_ARTIFACT_DIR')
        if target:
            path = Path(target)
            path.mkdir(parents=True, exist_ok=True)
            (path / (name + '.json')).write_text(json.dumps(dict(policy=self.config, children=self.child_records, **data), indent=2))


class BeatWatchProcesses(ProcessFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

    def test_real_stopped_worker_receipt_recovery_restart_second_episode(self):
        # This exact public-entry assertion is the initial committed red.
        self.observer('init')
        receiver = self.receiver(seconds=20, refuse=1)
        self.run_child('packages.spine.worker', '--once')
        first = self.sample()
        self.assertIsNotNone(first['mark'])
        watcher = self.spawn(ENTRY, 'run', '--config', self.config_path, '--run-budget', 7)
        opened = self.until(lambda a: len(a['episodes']) == 1 and a['messages'][0]['status'] == 'accepted')
        self.assertEqual(opened['episodes'][0]['opening_mark'], first['mark'])
        self.assertGreaterEqual(len(opened['attempts']), 2)
        self.assertEqual(opened['attempts'][0]['outcome'], 'refused')
        opening_id = opened['messages'][0]['message_id']
        self.run_child('packages.spine.worker', '--once')
        fresh = self.sample()
        self.assertGreater(fresh['mark'], first['mark'])
        recovered = self.until(lambda a: any(m['kind'] == 'recovery' and m['status'] == 'accepted' for m in a['messages']))
        self.assertEqual(recovered['episodes'][0]['episode_id'], opened['episodes'][0]['episode_id'])
        self.assertEqual(recovered['messages'][1]['payload']['opening_message_id'], opening_id)
        watcher.wait(timeout=12)
        self.assertEqual(watcher.returncode, 0)
        before = self.exported()
        self.observer('run', '--samples', 12, '--run-budget', 3)
        final = self.exported()
        self.assertGreaterEqual(len(final['episodes']), 2)
        self.assertNotEqual(final['episodes'][0]['episode_id'], final['episodes'][1]['episode_id'])
        self.assertEqual(sum(m['message_id'] == opening_id for m in final['messages']), 1)
        self.assertEqual(len(final['runs']), 2)
        received = self.receiver_read()
        accepted = [m for m in final['messages'] if m['status'] == 'accepted']
        self.assertEqual({m['message_id'] for m in accepted}, {m['message_id'] for m in received['messages']})
        for msg in accepted:
            receipt = next(m for m in received['messages'] if m['message_id'] == msg['message_id'])
            self.assertEqual(receipt['payload'], msg['payload'])
            self.assertEqual(receipt['receipt'], msg['receipt'])
        self.assertTrue(all(o['sample']['observed_tenant_id'] == db_util.TENANT for o in final['observations']))
        self.close_children()
        self.assertEqual(receiver.returncode, 0)
        self.save_evidence('primary', first=first, fresh=fresh, before_restart=before,
                           observer=final, receiver=received)
