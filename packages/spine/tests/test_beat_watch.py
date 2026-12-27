"""Finite fictional worker → observer → independent receipt/readback witness.

No production delivery, health verdict, host durability or E* admission. Real
workers naturally finish --once; only ordinary local fixture resources exist.
"""
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

import psycopg
from packages.spine.operations.alert_port import canonical
from packages.spine.operations.beat_watch import materialize
from packages.spine.tests import db_util

ROOT = Path(__file__).resolve().parents[3]
ENTRY = 'packages.spine.operations.beat_watch'
RECEIVER = 'packages.spine.tests.beat_watch_receiver'
# Pure records use a fictional UUID, without borrowing a live DB lifecycle.
FICTIONAL_TENANT = '00000000-0000-4000-8000-000000000001'
UNAVAILABLE_LOCAL_DSN = 'postgresql://postgres:test@127.0.0.1:1/postgres'


#: Seconds a connect, a statement or an answer may take before the observer gives up on it. A stalled runner makes
#: the observer lawfully record "unreadable" or "unknown", so only a test about such a bound sets a short one.
HANG = 30


def fixture_config(state, socket_path):
    return dict(observer_id='fictional-worker4650-watch', tenant_id=FICTIONAL_TENANT,
                configured_generation='fictional-generation-1', enabled=True,
                expected_since='2026-01-01T00:00:00+00:00',
                mode='fictional_local', state_dir=str(state),
                receiver_id='fictional-receiver4650', socket_path=str(socket_path),
                policy=dict(policy_id='fictional-4650-v1', poll_seconds=0.15,
                            stale_seconds=2.5, corroboration_seconds=0.4,
                            startup_grace_seconds=3.0, clock_tolerance_seconds=0.3,
                            connect_timeout_seconds=HANG, statement_timeout_seconds=HANG,
                            io_timeout_seconds=HANG, retry_seconds=0.2,
                            max_attempts=4, alert_unavailable=True))


def journal_rows(state_dir):
    """A running observer's SQLite journal (a file in the test's own folder, not the spine database): its identity and
    every event, read from a copy in memory. The file itself is never locked: the observer waits a second for its
    journal and then ends, so a reader that a slow host stalls must hold nothing.

    A copy taken during a write can hold rows that are not committed and may be rolled back. So it counts only if
    SQLite's rollback file, which stays until a commit is done, is not there and the file still equals the copy."""
    path = Path(state_dir) / 'journal.sqlite'
    copy = path.read_bytes()
    if path.with_name('journal.sqlite-journal').exists() or path.read_bytes() != copy:
        raise sqlite3.DatabaseError('the journal was being written during the read')
    conn = sqlite3.connect(':memory:', isolation_level=None)
    try:
        conn.deserialize(copy)
        return conn.execute('SELECT (SELECT data FROM identity), (SELECT json_group_array('
                            'json_array(sequence, kind, data)) FROM events)').fetchone()
    finally:
        conn.close()


class ProcessFixture:
    def setUp(self):
        self.children = []
        self.child_records = []
        self.temp = None
        self.addCleanup(lambda: self.temp.cleanup() if self.temp else None)
        self.addCleanup(self.close_children)
        # A short POSIX root fits AF_UNIX paths on Darwin and Linux.
        self.temp = tempfile.TemporaryDirectory(prefix='bw4650-', dir='/tmp')
        self.directory = Path(self.temp.name)
        self.config = fixture_config(self.directory, self.directory / 'r.sock')
        self.config_path = self.directory / 'config.json'
        # Allowlist: no inherited real provider/TSA configuration is available.
        self.env = {k: os.environ[k] for k in ('PATH', 'HOME', 'TMPDIR') if k in os.environ}
        self.env.update(PYTHONDONTWRITEBYTECODE='1', SPINE_TEST_WORKER=str(db_util.WORKER),
                        SPINE_DATABASE_URL=UNAVAILABLE_LOCAL_DSN, SPINE_TENANT_ID=FICTIONAL_TENANT,
                        BEAT_WATCH_DSN=UNAVAILABLE_LOCAL_DSN)
        self.save_config()

    def save_config(self):
        self.config_path.write_text(json.dumps(self.config))

    def command(self, module, *args):
        return [sys.executable, '-m', module, *map(str, args)]

    def run_child(self, module, *args, expected=0):
        cmd = self.command(module, *args)
        p = subprocess.run(cmd, cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=120)
        self.child_records.append(dict(command=cmd, exit=p.returncode, stdout=p.stdout, stderr=p.stderr))
        if expected is not None:  # None: the caller asserts the exit itself
            self.assertEqual(p.returncode, expected, p.stderr)
        return p

    def spawn(self, module, *args):
        # Cleanup registered in setUp before any child acquisition.
        cmd = self.command(module, *args)
        p = subprocess.Popen(cmd, cwd=ROOT, env=self.env, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True)
        self.children.append((p, cmd))
        return p

    @staticmethod
    def _finish_file_signaled(cmd):
        args = [str(a) for a in cmd]
        for idx, arg in enumerate(args):
            if arg == '--finish-file' and idx + 1 < len(args):
                if Path(args[idx + 1]).exists():
                    return True
            elif arg.startswith('--finish-file='):
                target = arg.split('=', 1)[1]
                if target and Path(target).exists():
                    return True
        return False

    def close_children(self):
        children = list(self.children)
        self.children.clear()
        for p, cmd in children:
            if p.poll() is None and not self._finish_file_signaled(cmd):
                try:
                    p.send_signal(signal.SIGINT)
                except ProcessLookupError:
                    pass
        first_exc = None
        for p, cmd in children:
            try:
                out, err = p.communicate(timeout=15)
            except subprocess.TimeoutExpired as exc:
                if first_exc is None:
                    first_exc = exc
                try:
                    p.kill()
                except ProcessLookupError:
                    pass
                out, err = p.communicate(timeout=5)
            self.child_records.append(dict(command=cmd, exit=p.returncode, stdout=out, stderr=err))
        if first_exc is not None:
            raise first_exc

    def observer(self, command, *args, expected=0):
        return self.run_child(ENTRY, command, '--config', self.config_path, *args, expected=expected)

    def exported(self):
        return json.loads(self.observer('export').stdout)

    def until(self, predicate, state, seconds=60):
        """Wait for a recorded state while an observer may be writing. It only finds the moment to go on: what a test
        asserts it reads with exported(), the public entry, once the observer has ended. A read during a write is
        no answer yet, so a row shown here is committed; the last read is named if the wait runs out."""
        deadline = time.monotonic() + seconds
        last = 'the journal was never read'
        while time.monotonic() < deadline:
            try:
                value = self.recorded()
                if predicate(value):
                    return value
                last = json.dumps(value)
            except (sqlite3.DatabaseError, ValueError, LookupError, TypeError) as exc:
                last = repr(exc)
            time.sleep(0.1)
        self.fail('finite observation budget elapsed before %s: %s' % (state, last))

    def recorded(self):
        """The journal as export materializes it."""
        identity, rows = journal_rows(self.config['state_dir'])
        events = sorted((dict(sequence=n, kind=k, data=json.loads(d)) for n, k, d in json.loads(rows)),
                        key=lambda event: event['sequence'])
        return json.loads(canonical(materialize(json.loads(identity), events)))

    def receiver(self, seconds=3600, refuse=0, state='receiver.sqlite', socket='r.sock', gate=None):
        """A receiver that is already listening: its socket's path appears only then. It serves until the test ends
        it; its budget must never end a story that a slow host draws out, for then a page meets no receiver at all."""
        path = self.directory / socket
        proc = self.spawn(RECEIVER, 'serve', '--state', self.directory / state, '--socket', path,
                          '--receiver-id', 'fictional-receiver4650', '--budget', seconds, '--refuse-first', refuse,
                          *(('--page-gate', gate) if gate else ()))
        deadline = time.monotonic() + 60
        while not path.exists():
            self.assertIsNone(proc.poll(), 'the fictional receiver ended before it listened (exit %s)' % proc.returncode)
            self.assertLess(time.monotonic(), deadline, 'the fictional receiver never listened')
            time.sleep(0.02)
        return proc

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

    def setUp(self):
        super().setUp()
        self.env.update(SPINE_DATABASE_URL=db_util.DSN, BEAT_WATCH_DSN=db_util.DSN)

    def sample(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            row = conn.execute('SELECT tenant_id::text, last_beat_at, clock_timestamp() '
                               'FROM spine.tenants WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()
        return dict(tenant_id=row[0], mark=row[1].isoformat() if row[1] else None,
                    db_time=row[2].isoformat())

    def long_ago(self):
        """The real beat just recorded becomes an hour old: ten minutes is the bound here, so nothing but this makes
        a mark stale. Only while no observer runs."""
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute("UPDATE spine.tenants SET last_beat_at = last_beat_at - interval '1 hour' WHERE tenant_id=%s",
                         (db_util.TENANT,))
        return self.sample()

    def interrupt(self, watcher):
        self.assertIsNone(watcher.poll(), 'the watcher had ended by itself (exit %s)' % watcher.returncode)
        watcher.send_signal(signal.SIGINT)
        watcher.wait(timeout=60)
        self.assertEqual(watcher.returncode, -signal.SIGINT)

    def test_real_stopped_worker_receipt_recovery_restart_second_episode(self):
        # Every step waits for a recorded state. The first watcher ends by an
        # interrupt once the recovery is accepted; its budget only ends a hang.
        self.config['policy']['stale_seconds'] = 600.0
        self.save_config()
        # This exact public-entry assertion is the initial committed red.
        self.observer('init')
        receiver = self.receiver(refuse=1)
        self.run_child('packages.spine.worker', '--once')
        first = self.long_ago()
        self.assertIsNotNone(first['mark'])
        watcher = self.spawn(ENTRY, 'run', '--config', self.config_path, '--run-budget', 300)
        opened = self.until(lambda a: len(a['episodes']) == 1 and a['messages'][0]['status'] == 'accepted',
                            'one episode whose opening message is accepted')
        self.assertEqual(opened['episodes'][0]['opening_mark'], first['mark'])
        self.assertGreaterEqual(len(opened['attempts']), 2)
        self.assertEqual(opened['attempts'][0]['outcome'], 'refused')
        opening_id = opened['messages'][0]['message_id']
        self.run_child('packages.spine.worker', '--once')
        fresh = self.sample()
        self.assertGreater(fresh['mark'], first['mark'])
        recovered = self.until(lambda a: any(m['kind'] == 'recovery' and m['status'] == 'accepted' for m in a['messages']),
                               'an accepted recovery message')
        self.assertEqual(recovered['episodes'][0]['episode_id'], opened['episodes'][0]['episode_id'])
        self.assertEqual(recovered['messages'][1]['payload']['opening_message_id'], opening_id)
        self.interrupt(watcher)
        before = self.exported()
        self.assertEqual(len(before['episodes']), 1)
        self.assertEqual(before['episodes'][0]['state'], 'completion_resumed')
        self.long_ago()
        self.observer('run', '--samples', 10)
        final = self.exported()
        self.assertEqual(len(final['episodes']), 2)
        self.assertNotEqual(final['episodes'][0]['episode_id'], final['episodes'][1]['episode_id'])
        self.assertEqual(sum(m['message_id'] == opening_id for m in final['messages']), 1)
        self.assertEqual(len(final['runs']), 2)
        self.assertIsNone(receiver.poll(), 'the receiver ended before the second episode finished (exit %s)' % receiver.returncode)
        receiver.send_signal(signal.SIGINT)
        receiver.wait(timeout=15)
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

    def test_continued_real_beats_do_not_open_stale_episode(self):
        # The database's clock moves twice the stale bound on in all, never the
        # whole bound between two real beats, under one observer that reads
        # each. Its own monotonic count is BeatWatchDecisions' (a series).
        self.config['policy']['stale_seconds'] = 600.0
        self.save_config()
        self.addCleanup(db_util.reset_clock)
        self.observer('init')
        self.run_child('packages.spine.worker', '--once')
        marks = [self.sample()]
        watcher = self.spawn(ENTRY, 'run', '--config', self.config_path, '--run-budget', 600)

        def read(mark):
            self.until(lambda a: any(o['sample']['mark'] == mark for o in a['observations'][-1:]), 'a look at ' + mark)
        read(marks[0]['mark'])
        for _ in range(3):
            db_util.step_clock(400)
            self.run_child('packages.spine.worker', '--once')
            marks.append(self.sample())
            read(marks[-1]['mark'])
        self.interrupt(watcher)
        artifact = self.exported()
        self.assertEqual(artifact['episodes'], [])
        self.assertTrue(all(a['mark'] < b['mark'] for a, b in zip(marks, marks[1:])))
        self.assertGreaterEqual(sum(o['decision']['progress'] for o in artifact['observations']), 3)
        self.close_children()
        self.save_evidence('continued', samples=marks, observer=artifact)

    def test_null_disabled_expected_startup_and_missing_tenant_are_distinct(self):
        tenant = '00000000-0000-4000-8000-000000004650'
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES (%s,%s,%s,true)',
                         (tenant, 'fictional-watch4650', 'Fictional Watch Campus'))
        self.config.update(tenant_id=tenant, mode='observation_only', receiver_id=None, socket_path=None)
        self.config['policy'].update(poll_seconds=0.001, retry_seconds=0.001)  # counted looks: no need to wait between
        self.save_config()
        self.observer('init')
        self.observer('run', '--samples', 3)
        absent = self.exported()
        self.assertEqual(absent['source_condition'], 'never_recorded')
        self.assertEqual(absent['episodes'], [])
        self.config.update(mode='fictional_local', receiver_id='fictional-receiver4650',
                           socket_path=str(self.directory / 'r.sock'), enabled=False)
        self.save_config()
        self.observer('run', '--samples', 3)
        self.assertEqual(self.exported()['episodes'], [])
        self.config['enabled'] = True
        self.save_config()
        self.observer('run', '--samples', 3)
        expected = self.exported()
        self.assertEqual(expected['episodes'][0]['reason'], 'no_first_completion_observed')
        self.assertEqual(expected['runs'][0]['config']['expected_since'], expected['runs'][-1]['config']['expected_since'])
        self.observer('run', '--samples', 12)
        capped = self.exported()
        self.assertEqual(capped['messages'][0]['attempt_count'], self.config['policy']['max_attempts'])
        self.assertEqual(capped['messages'][0]['status'], 'exhausted')
        self.observer('run', '--once')
        self.assertEqual(self.exported()['messages'][0]['attempt_count'], capped['messages'][0]['attempt_count'])
        self.config['configured_generation'] = 'fictional-generation-2'
        self.save_config()
        self.observer('run', '--samples', 2)
        changed = self.exported()
        self.assertEqual(changed['episodes'][0]['episode_id'], expected['episodes'][0]['episode_id'])
        self.assertEqual(changed['episodes'][0]['recovery_status'], 'suspended_configuration_changed')
        self.assertTrue(any(e['kind'] == 'config_change' for e in changed['events']))
        # A separate initialized observer identity for a nonexistent visible tenant.
        state = self.directory / 'missing'
        state.mkdir()
        self.config.update(state_dir=str(state), tenant_id='00000000-0000-4000-8000-000000004651')
        self.save_config()
        self.observer('init')
        self.observer('run', '--once')
        missing = self.exported()
        self.assertEqual(missing['observations'][0]['sample']['outcome'], 'tenant_not_readable')
        self.assertIsNone(missing['last_good_sample'])
        self.assertNotEqual(missing['source_condition'], 'never_recorded')


class BeatWatchLocalProcesses(ProcessFixture, unittest.TestCase):
    def test_unreadable_source_receiver_and_singleton_are_independent(self):
        self.env['BEAT_WATCH_DSN'] = 'postgresql://postgres:test@127.0.0.1:1/postgres'
        self.observer('init')
        # The receiver listens before the watcher starts, and is stopped once the
        # watcher has exited; both budgets are only the backstop of a failed test.
        receiver = self.receiver()
        # The watcher holds the singleton from before its first record until it
        # ends. It is ended below by an interrupt once the states this test needs
        # are recorded; its budget is only the backstop of a failed test, never
        # the bound of the probe (issue 1132: a two-second budget raced it).
        watcher = self.spawn(ENTRY, 'run', '--config', self.config_path, '--run-budget', 60)
        initial = self.until(lambda a: bool(a['observations']), "the watcher's first observation")
        probe = self.observer('run', '--once', expected=None)
        self.assertIsNone(watcher.poll(), 'the watcher had ended before the second observer returned, '
                          'so the singleton was not held during the probe (exit %s)' % watcher.returncode)
        self.assertEqual(probe.returncode, 4, probe.stderr)
        # Delivery has a terminal state: accepted, or exhausted (judged below).
        self.until(lambda a: bool(a['messages']) and a['messages'][0]['status'] in ('accepted', 'exhausted'),
                   'a terminal state of the opening message')
        watcher.send_signal(signal.SIGINT)
        watcher.wait(timeout=45)
        self.assertIsNone(receiver.poll(), 'the receiver had ended before the watcher finished (exit %s)' % receiver.returncode)
        receiver.send_signal(signal.SIGINT)
        receiver.wait(timeout=15)
        final = self.exported()
        # The waits above read the journal as the public export shows it.
        self.assertEqual(self.recorded(), final)
        self.assertEqual(final['observations'][0]['sample']['outcome'], 'source_unreadable')
        self.assertEqual(final['episodes'][0]['reason'], 'source_observation_unavailable')
        self.assertEqual(len(final['runs']), 1)
        self.assertEqual(final['messages'][0]['status'], 'accepted')
        self.assertIsNone(final['last_good_sample'])
        received = self.receiver_read()
        self.assertEqual(received['messages'][0]['message_id'], final['messages'][0]['message_id'])
        self.close_children()
        self.assertEqual(receiver.returncode, 0)
        self.save_evidence('unreadable-singleton', observer=final, receiver=received)

    def test_configuration_and_required_state_refuse_without_reinitializing(self):
        self.observer('export', expected=3)
        self.observer('run', '--once', expected=3)
        self.assertFalse((self.directory / 'journal.sqlite').exists())
        self.observer('init')
        self.observer('init', expected=3)
        self.config['observer_id'] = 'different-observer'
        self.save_config()
        self.observer('export', expected=3)
        for bad in (float('nan'), float('inf'), -1, 0):
            self.config['policy']['stale_seconds'] = bad
            self.save_config()
            result = self.observer('run', '--once', expected=2)
            self.assertNotIn('postgres', result.stderr)
        self.config = fixture_config(self.directory, 'https://example.edu/fictional')
        self.save_config()
        self.observer('run', '--once', expected=2)
        del self.config['mode']
        self.save_config()
        self.observer('run', '--once', expected=2)

    def test_close_children_spares_finish_file_signaled_child_and_signals_others(self):
        finished = self.directory / 'child.finished'
        finished.touch()
        for extra in (('--finish-file', str(finished)), (f'--finish-file={finished}',)):
            with self.subTest(args=extra):
                cmd = [sys.executable, '-c', 'import time; time.sleep(0.15)', *extra]
                proc = subprocess.Popen(cmd, cwd=ROOT, env=self.env,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                self.children.append((proc, cmd))
                self.close_children()
                self.assertEqual(proc.returncode, 0, 'finish-file child must exit cleanly instead of receiving SIGINT')

        ready = self.directory / 'sigint-ready'
        trap_code = (
            'import pathlib, signal, sys, time\n'
            'done = False\n'
            'def _stop(*_a):\n'
            '    nonlocal_done[0] = True\n'
            'nonlocal_done = [False]\n'
            'signal.signal(signal.SIGINT, _stop)\n'
            f'pathlib.Path({str(ready)!r}).write_text("ok", encoding="utf-8")\n'
            'deadline = time.monotonic() + 30\n'
            'while not nonlocal_done[0] and time.monotonic() < deadline:\n'
            '    time.sleep(0.02)\n'
            'sys.exit(0 if nonlocal_done[0] else 1)\n'
        )
        cmd = [sys.executable, '-c', trap_code]
        proc = subprocess.Popen(cmd, cwd=ROOT, env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.children.append((proc, cmd))
        deadline = time.monotonic() + 5
        while not ready.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertTrue(ready.exists(), 'child never installed SIGINT handler')
        t0 = time.monotonic()
        self.close_children()
        self.assertEqual(proc.returncode, 0)
        self.assertLess(time.monotonic() - t0, 5.0)


class BeatWatchDecisions(unittest.TestCase):
    def setUp(self):
        from packages.spine.operations.beat_watch import Config, Policy
        raw = fixture_config(Path('/tmp/fake4650'), Path('/tmp/fake4650/r.sock'))
        raw['policy'].update(stale_seconds=10, corroboration_seconds=2, startup_grace_seconds=10)
        raw['expected_since'] = '2026-01-01T00:00:00+00:00'
        self.config = Config(**{**raw, 'policy': Policy(**raw['policy'])})
        self.epoch = self.config.source_epoch

    def stamp(self, offset):
        from datetime import datetime, timezone
        return datetime.fromtimestamp(1767225600 + offset, timezone.utc).isoformat()

    def sample(self, mono, db, mark, outcome='read'):
        return dict(outcome=outcome, observed_tenant_id=FICTIONAL_TENANT if outcome == 'read' else None,
                    mark=None if mark is None else self.stamp(mark), db_time=self.stamp(db),
                    mono_start=mono, mono_end=mono + 0.01, wall_started_at=self.stamp(db))

    def episode(self, mark=0):
        return dict(source_epoch=self.epoch, opening_mark=None if mark is None else self.stamp(mark))

    def pair(self, first, second, episode=None, config=None):
        from packages.spine.operations.beat_watch import evaluate
        c = config or self.config
        _, timing = evaluate(c, first, {}, episode)
        return evaluate(c, second, timing, episode)

    def test_stale_routes_require_corroboration_and_equality_is_stale(self):
        from packages.spine.operations.beat_watch import evaluate
        decision, _ = evaluate(self.config, self.sample(0, 100, 0), {})
        self.assertIsNone(decision['reason'])
        decision, _ = self.pair(self.sample(0, 8, 0), self.sample(2.1, 10.1, 0))
        self.assertEqual(decision['reason'], 'no_completed_beat_recorded')
        decision, _ = self.pair(self.sample(0, 100, 500), self.sample(10.1, 20, 500))
        self.assertEqual(decision['reason'], 'unchanged_completion_with_clock_uncertainty')
        self.assertFalse(decision['recover'])
        decision, _ = self.pair(self.sample(0, 7.9, 0), self.sample(2.1, 10, 0))
        self.assertEqual(decision['source_age_seconds'], 10)
        self.assertEqual(decision['reason'], 'no_completed_beat_recorded')

    def test_old_equal_future_regressed_and_epoch_change_never_recover(self):
        from dataclasses import replace
        cases = [(self.sample(0, 100, 0), self.sample(2.1, 102.1, 1)),
                 (self.sample(0, 5, 0), self.sample(2.1, 7.1, 0)),
                 (self.sample(0, 100, 0), self.sample(2.1, 102.1, 120)),
                 (self.sample(0, 100, 100), self.sample(2.1, 102.1, 99)),
                 (self.sample(0, 100, 0), self.sample(2.1, 200, 199))]
        for first, second in cases:
            with self.subTest(second=second):
                decision, _ = self.pair(first, second, self.episode())
                self.assertFalse(decision['recover'])
        for changed in (replace(self.config, configured_generation='other'),
                        replace(self.config, policy=replace(self.config.policy, policy_id='v2'))):
            decision, _ = self.pair(self.sample(0, 100, 0), self.sample(2.1, 102.1, 102), self.episode(), changed)
            self.assertFalse(decision['recover'])
        fresh, _ = self.pair(self.sample(0, 100, 0), self.sample(2.1, 102.1, 102), self.episode())
        self.assertTrue(fresh['recover'])

    def test_unchanged_time_is_counted_from_the_last_beat_and_never_across_one(self):
        from packages.spine.operations.beat_watch import evaluate
        timing = {}
        for beat in range(0, 41, 4):  # four stale bounds of beats, and two looks at each: the second finds no change
            for at in (beat, beat + 2):
                decision, timing = evaluate(self.config, self.sample(at, 100 + at, 99 + beat), timing)
                self.assertIsNone(decision['reason'], 'a beating worker was called stopped %s s in' % at)
        for at in (44, 48, 52):  # and then the beats stop
            decision, timing = evaluate(self.config, self.sample(at, 100 + at, 139), timing)
        self.assertEqual(decision['reason'], 'no_completed_beat_recorded')

    def test_reacquisition_can_confirm_same_fresh_mark_after_gap_or_clock_jump(self):
        from packages.spine.operations.beat_watch import evaluate
        for gap in (self.sample(1, 101, None, 'source_unreadable'), self.sample(1, 200, 0)):
            _, timing = evaluate(self.config, self.sample(0, 100, 0), {}, self.episode())
            decision, timing = evaluate(self.config, gap, timing, self.episode())
            self.assertFalse(decision['recover'])
            decision, timing = evaluate(self.config, self.sample(2, 102, 102), timing, self.episode())
            self.assertFalse(decision['recover'])
            decision, _ = evaluate(self.config, self.sample(3, 103, 102), timing, self.episode())
            self.assertTrue(decision['recover'])

    def test_unreadable_intervals_and_new_run_do_not_count_as_unchanged(self):
        from packages.spine.operations.beat_watch import evaluate
        _, timing = evaluate(self.config, self.sample(0, 100, 0), {})
        _, timing = evaluate(self.config, self.sample(20, 120, None, 'source_unreadable'), timing)
        decision, timing = evaluate(self.config, self.sample(30, 130, 0), timing)
        self.assertEqual(decision['unchanged_seconds'], 0)
        self.assertIsNone(decision['reason'])
        restarted, _ = evaluate(self.config, self.sample(900, 200, 0), {'null_observed_seconds': 3})
        self.assertEqual(restarted['unchanged_seconds'], 0)
        self.assertIsNone(restarted['reason'])

    def test_startup_observed_grace_survives_restart_without_renewal(self):
        from dataclasses import replace
        from packages.spine.operations.beat_watch import evaluate
        # Clock disagreement forces the observed-coverage route.
        _, timing = self.pair(self.sample(0, 2, None), self.sample(6, 1, None))
        self.assertGreater(timing['null_observed_seconds'], 5)
        preserved = {'null_observed_seconds': timing['null_observed_seconds']}
        _, timing = evaluate(self.config, self.sample(100, 2, None), preserved)
        decision, timing = evaluate(self.config, self.sample(106, 1, None), timing)
        self.assertEqual(decision['reason'], 'no_first_completion_observed')
        disabled = replace(self.config, enabled=False)
        decision, _ = self.pair(self.sample(0, 100, None), self.sample(20, 120, None), config=disabled)
        self.assertIsNone(decision['reason'])

    def test_returned_null_after_completion_is_not_a_first_completion_alarm(self):
        from packages.spine.operations.beat_watch import evaluate
        _, timing = evaluate(self.config, self.sample(0, 100, 99), {})
        _, timing = evaluate(self.config, self.sample(1, 101, None), timing)
        decision, timing = evaluate(self.config, self.sample(2, 102, None), timing)
        self.assertNotEqual(decision['reason'], 'no_first_completion_observed')
        self.assertEqual(decision['condition'], 'completion_mark_absent_after_rebaseline')
        # Persisted epoch facts survive a new monotonic epoch.
        carried = {'ever_recorded': timing['ever_recorded'], 'null_observed_seconds': 0}
        _, carried = evaluate(self.config, self.sample(20, 120, None), carried)
        decision, _ = evaluate(self.config, self.sample(21, 121, None), carried)
        self.assertNotEqual(decision['reason'], 'no_first_completion_observed')

    def test_startup_straddle_excludes_pre_expectation_coverage_then_expires(self):
        from dataclasses import replace
        from packages.spine.operations.beat_watch import evaluate
        config = replace(self.config, expected_since=self.stamp(500))
        _, timing = evaluate(config, self.sample(0, 100, None), {})
        decision, timing = evaluate(config, self.sample(401, 501, None), timing)
        self.assertTrue(decision['clock_consistent'])
        self.assertEqual(decision['startup_timing'], 'source_clock_anchor')
        self.assertIsNone(decision['reason'])  # only one source second of grace
        self.assertEqual(timing['null_observed_seconds'], 0)
        # A credible source-clock pair reaches the actual ten-second bound.
        expired, observed = evaluate(config, self.sample(410, 510, None), timing)
        self.assertEqual(expired['reason'], 'no_first_completion_observed')
        self.assertLess(observed['null_observed_seconds'], 10)
        # The separate observed-coverage route still works after expectation.
        elapsed, observed = evaluate(config, self.sample(412, 502, None), timing)
        self.assertFalse(elapsed['clock_consistent'])
        self.assertGreater(observed['null_observed_seconds'], 10)
        self.assertEqual(elapsed['reason'], 'no_first_completion_observed')

    def test_startup_crossing_cannot_count_unreadable_gap_or_new_run(self):
        from dataclasses import replace
        from packages.spine.operations.beat_watch import evaluate
        config = replace(self.config, expected_since=self.stamp(500))
        _, timing = evaluate(config, self.sample(0, 100, None), {})
        _, timing = evaluate(config, self.sample(400, 500, None, 'source_unreadable'), timing)
        decision, timing = evaluate(config, self.sample(401, 501, None), timing)
        self.assertIsNone(decision['reason'])
        self.assertEqual(timing['null_observed_seconds'], 0)
        # A run epoch carries observed coverage, never another run's origins.
        carry = {'null_observed_seconds': timing['null_observed_seconds']}
        first, carry = evaluate(config, self.sample(900, 502, None), carry)
        self.assertIsNone(first['reason'])
        next_read, carry = evaluate(config, self.sample(901, 503, None), carry)
        self.assertIsNone(next_read['reason'])
        self.assertLess(carry['null_observed_seconds'], 1)

    def test_expectation_in_future_does_not_spend_startup_grace(self):
        from dataclasses import replace
        from packages.spine.operations.beat_watch import evaluate
        future = replace(self.config, expected_since=self.stamp(500))
        decision, timing = self.pair(self.sample(0, 100, None), self.sample(20, 120, None), config=future)
        self.assertIsNone(decision['reason'])
        self.assertEqual(decision['startup_timing'], 'expectation_not_started')
        self.assertEqual(timing['null_observed_seconds'], 0)



class BeatWatchJournal(ProcessFixture, unittest.TestCase):
    def test_an_answer_that_never_comes_ends_the_read_at_its_bound(self):
        """The bound every other test here sets far away (HANG): a database that accepts the question and never answers
        must end the observer's read, not hold the watching. The bound is counted on a clock this test moves."""
        from types import SimpleNamespace
        from unittest import mock
        from packages.spine.operations import beat_watch as bw
        at = [0.0]

        def answer(after):  # psycopg's own protocol: a generator that yields until its answer is in
            for _ in range(after):
                at[0] += 1.0
                yield psycopg.waiting.WAIT_R
            return 'answered'

        def drive(gen, _fileno, interval):
            try:
                want = next(gen)
                while True:
                    want = gen.send(want)
            except StopIteration as done:
                return done.value
        conn = SimpleNamespace(io_seconds=5.0, pgconn=SimpleNamespace(socket=-1))
        with (mock.patch.object(bw, 'time', SimpleNamespace(monotonic=lambda: at[0])),
              mock.patch.object(bw.psycopg.waiting, 'wait', drive)):
            self.assertEqual(bw.ReadDeadlineConnection.wait(conn, answer(3)), 'answered')
            with self.assertRaisesRegex(psycopg.OperationalError, 'read_deadline'):
                bw.ReadDeadlineConnection.wait(conn, answer(1000))
            self.assertEqual(at[0], 8.0, 'the read did not end at its bound')

    def test_a_wait_for_a_recorded_state_never_holds_the_journal(self):
        """`until` reads the journal of a running observer. At every step inside that read the observer writes, and asks
        once: a held file is refused without a wait."""
        from unittest import mock
        from packages.spine.operations import beat_watch as bw
        config = bw.load_config(self.config_path)
        bw.initialize(config)
        observer = bw.Journal(config)
        self.addCleanup(observer.close)
        observer.conn.execute('PRAGMA busy_timeout = 0')
        connect, inside, refused = sqlite3.connect, [], []

        def write():
            if len(inside) < 50:
                inside.append(1)
                try:
                    observer.append([('fictional', dict(note='fictional'))])
                except sqlite3.Error as exc:
                    refused.append(repr(exc))
            return 0

        def reader(*args, **kw):
            conn = connect(*args, **kw)
            conn.set_progress_handler(write, 1)
            return conn
        with mock.patch.object(sqlite3, 'connect', reader):
            self.until(lambda a: len(inside) == 50, 'fifty writes tried during the reads')
        self.assertEqual(refused, [], 'the wait held the journal that the observer writes')

    def test_a_wait_never_shows_a_row_before_its_commit(self):
        """A row that is written and not committed can still be rolled back; a wait that ends on it is a false start.
        A transaction with its pages already in the file begins and ends at every point of one read by `until`."""
        from unittest import mock
        from packages.spine.operations import beat_watch as bw
        config = bw.load_config(self.config_path)
        bw.initialize(config)
        observer = bw.Journal(config)
        self.addCleanup(observer.close)
        path = Path(self.config['state_dir']) / 'journal.sqlite'
        observer.append([('fictional', dict(note='-' * 1000)) for _ in range(100)])
        observer.conn.execute('PRAGMA cache_size = 1')  # so changed pages go to the file before the commit
        real = {name: getattr(Path, name) for name in ('read_bytes', 'exists')}

        def begin(note):
            observer.conn.execute('BEGIN IMMEDIATE')
            observer.conn.execute('UPDATE events SET data = ?', (canonical(dict(note=note * 1000)),))
            self.assertIn(note.encode() * 1000, real['read_bytes'](path), 'the open transaction has no page in the file')

        def notes():
            try:
                return {e['data']['note'][0] for e in self.recorded()['events']}
            except sqlite3.DatabaseError:
                return 'no answer'

        def read(acts):
            """One read, with acts[n] done after n of its three steps on the file."""
            done = [0]

            def step(name):
                def call(*args):
                    value = real[name](*args)
                    done[0] += 1
                    acts.pop(done[0], lambda: None)()
                    return value
                return call
            acts.pop(0, lambda: None)()
            with mock.patch.multiple(Path, **{name: step(name) for name in real}):
                return notes()
        committed, names = '-', iter('abcdefghijklmnopqrstuvwxyz')
        for how in ('ROLLBACK', 'COMMIT'):
            for first in range(3):
                for last in range(first, 4):
                    with self.subTest(ends=how, begins_after_step=first, ends_after_step=last):
                        note, plan = next(names), {}
                        for at, act in ((first, lambda: begin(note)), (last, lambda: observer.conn.execute(how))):
                            plan.setdefault(at, []).append(act)
                        acts = {at: (lambda todo=todo: [act() for act in todo]) for at, todo in plan.items()}
                        got = read(acts)
                        for act in acts.values():  # a read that knew its answer sooner did not reach these
                            act()
                        if first < last:
                            self.assertEqual(got, 'no answer', 'a transaction was open during the read')
                        else:
                            self.assertIn(got, ('no answer', {committed}, {note} if how == 'COMMIT' else None))
                        committed = note if how == 'COMMIT' else committed
                        self.assertEqual(notes(), {committed}, 'the read after the end of the transaction')

    def test_unknown_attempt_ordering_exhaustion_and_same_id_receiver_acceptance(self):
        from packages.spine.operations import beat_watch as bw
        from packages.spine.operations.alert_port import FictionalLocalPort, Outcome
        from datetime import datetime, timezone
        self.observer('init')
        config = bw.load_config(self.config_path)
        journal = bw.Journal(config)
        self.addCleanup(journal.close)
        def sample(mono, db, mark):
            stamp = lambda v: datetime.fromtimestamp(1767225600 + v, timezone.utc).isoformat()
            return dict(outcome='read', observed_tenant_id=FICTIONAL_TENANT, mark=stamp(mark),
                        db_time=stamp(db), mono_start=mono, mono_end=mono + .01)
        timing = bw.record_observation(journal, config, 'fixture-run', sample(0, 100, 0), {})
        bw.record_observation(journal, config, 'fixture-run', sample(1, 101, 0), timing)
        mid = journal.export()['messages'][0]['message_id']
        journal.append([('attempt_start', dict(attempt_id='ordinary-unfinished', message_id=mid, run_id='fixture-run'))])
        exported = self.exported()
        self.assertEqual(exported['attempts'][0]['outcome'], 'unknown')
        episode = exported['episodes'][0]
        msg = bw.message_event(config, episode, 'recovery', sample(2, 102, 102), 'fresh_completion_resumed')
        journal.append([('episode_recovered', dict(episode_id=episode['episode_id'], sample=sample(2, 102, 102))), msg])
        class UnknownPort:
            def __init__(self):
                self.seen = []
            def submit(self, message):
                self.seen.append(message['message_id'])
                return Outcome('unknown', 'ordinary_typed_unknown')
        unknown = UnknownPort()
        bw.dispatch_pending(journal, config, 'fixture-run', unknown, {})
        self.assertEqual(unknown.seen, [mid])
        self.assertEqual(journal.export()['messages'][1]['status'], 'blocked_on_unaccepted_opening')
        # Ended by SIGINT once all four submissions are made; its budget is only a backstop.
        receiver = self.receiver()
        port = FictionalLocalPort(config.socket_path, config.receiver_id, HANG)
        bw.dispatch_pending(journal, config, 'fixture-run', port, {})
        view = self.exported()
        self.assertEqual([m['status'] for m in view['messages']], ['accepted', 'accepted'])
        receipt = port.submit(view['messages'][0]['payload'])
        self.assertEqual(receipt.receipt, view['messages'][0]['receipt'])
        changed = {**view['messages'][0]['payload'], 'reason': 'different'}
        self.assertEqual(port.submit(changed).kind, 'refused')
        self.assertIsNone(receiver.poll(), 'the receiver ended before the mismatch check completed (exit %s)' % receiver.returncode)
        receiver.send_signal(signal.SIGINT)
        receiver.wait(timeout=15)
        received = self.receiver_read()
        self.assertEqual(len(received['messages']), 2)
        self.assertEqual([m['message_id'] for m in received['messages']], [mid, msg[1]['message_id']])
        # A distinct ordinary incident exhausts without minting a new logical ID.
        episode2 = dict(episode_id='episode-two', opening_message_id=None)
        opening2 = bw.message_event(config, episode2, 'opening', sample(4, 104, 0), 'no_completed_beat_recorded')
        episode2['opening_message_id'] = opening2[1]['message_id']
        recovery2 = bw.message_event(config, episode2, 'recovery', sample(5, 105, 105), 'fresh_completion_resumed')
        journal.append([opening2, recovery2])
        for _ in range(config.policy.max_attempts + 2):
            bw.dispatch_pending(journal, config, 'fixture-run', unknown, {})
        exhausted = self.exported()
        self.assertEqual(exhausted['messages'][2]['status'], 'exhausted')
        self.assertEqual(exhausted['messages'][2]['attempt_count'], config.policy.max_attempts)
        self.assertEqual(exhausted['messages'][3]['status'], 'blocked_on_unaccepted_opening')
        self.close_children()
        self.assertEqual(receiver.returncode, 0)
        self.save_evidence('unknown-order-exhaustion', observer=exhausted, receiver=received)

    def test_unavailable_episode_retains_nonnull_baseline_after_null_rebaseline(self):
        from packages.spine.operations import beat_watch as bw
        self.observer('init')
        config = bw.load_config(self.config_path)
        journal = bw.Journal(config)
        self.addCleanup(journal.close)
        mark = '2026-01-01T00:00:00+00:00'
        first = dict(outcome='read', observed_tenant_id=FICTIONAL_TENANT,
                     mark=mark, db_time=mark, mono_start=0, mono_end=.01)
        timing = bw.record_observation(journal, config, 'fixture', first, {})
        null = {**first, 'mark': None, 'db_time': '2026-01-01T00:00:01+00:00',
                'mono_start': 1, 'mono_end': 1.01}
        timing = bw.record_observation(journal, config, 'fixture', null, timing)
        unavailable = {**null, 'outcome': 'source_unreadable', 'observed_tenant_id': None,
                       'db_time': None, 'mono_start': 2, 'mono_end': 2.01}
        bw.record_observation(journal, config, 'fixture', unavailable, timing)
        view = self.exported()
        self.assertEqual(view['episodes'][0]['opening_mark'], mark)
        self.assertIsNone(view['last_good_sample']['mark'])

    def test_receipt_identity_validation_and_invalid_success_remain_unknown(self):
        from packages.spine.operations.alert_port import BOUNDARY, payload_digest, validate_receipt
        payload = dict(message_id='message', episode_id='episode', reason='fictional')
        receipt = dict(receipt_id='receipt', receiver_id='receiver', boundary=BOUNDARY,
                       message_id='message', episode_id='episode', payload_sha256=payload_digest(payload))
        self.assertEqual(validate_receipt(dict(outcome='accepted', receipt=receipt), payload, 'receiver').kind, 'accepted')
        for key in receipt:
            with self.subTest(key=key):
                changed = {**receipt, key: '' if key == 'receipt_id' else 'different'}
                self.assertEqual(validate_receipt(dict(outcome='accepted', receipt=changed), payload, 'receiver').kind, 'unknown')
        self.assertEqual(validate_receipt(dict(success=True), payload, 'receiver').kind, 'unknown')
