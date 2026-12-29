"""`beat_watch status` and `export` print the observer's whole history, however long it is (#3750).

Both printed it through `canonical`, whose cap on JSON values is made for one message on the alert socket. In less than
a day of observations they ended with exit 5 for ever, while the observer ran on: nobody could ask what it had seen.

A real SQLite journal, written by the observer's own loop and by `Journal.append`, read through the real command line
in a process of its own. The source database is an address where nothing listens; no PostgreSQL is needed. Fictional
data only.
"""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from packages.spine.operations import alert_port, beat_watch as bw
from packages.spine.operations.alert_port import Outcome, canonical

ROOT = Path(__file__).resolve().parents[3]
TENANT = '00000000-0000-4000-8000-000000003750'
UNREACHABLE = 'postgresql://postgres:test@127.0.0.1:1/postgres'
COMMANDS = ('status', 'export')
OVER_THE_CAP = 2_000  # quiet observations; the tests prove that `canonical` refuses such a history
DAMAGED = {'cut short': '{"run_id":"r","ended_', 'a key twice': '{"run_id":"r","ended_at":"x","ended_at":"y"}',
           'not a number': '{"run_id":"r","ended_at":NaN}'}


def sample(second, mark):
    def at(seconds):
        return datetime.fromtimestamp(1767225600 + seconds, timezone.utc).isoformat()
    return dict(outcome='read', observed_tenant_id=TENANT, mark=at(mark), db_time=at(second),
                wall_started_at=at(second), mono_start=float(second), mono_end=second + 0.01)


class Port:
    """Refuses the first message once, then accepts every one."""
    def __init__(self, *_args):
        self.sent = 0

    def submit(self, payload):
        self.sent += 1
        if self.sent == 1:
            return Outcome('refused', 'temporary_refusal')
        return Outcome('accepted', 'accepted_at_fictional_boundary', dict(receipt_id=f'fictional-reçu-{self.sent}'))


class PrintsAnyLength(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='bw3750-')
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name).resolve()
        (self.folder / 'config.json').write_text(json.dumps(dict(
            observer_id='fictional-3750-watch', tenant_id=TENANT, configured_generation='fictional-generation-1',
            enabled=True, expected_since='2026-01-01T00:00:00+00:00', mode='fictional_local',
            state_dir=str(self.folder), receiver_id='fictional-receiver3750', socket_path='/fictional/r.sock',
            policy=dict(policy_id='fictional-3750-v1', poll_seconds=0.15, stale_seconds=2.5,
                        corroboration_seconds=0.4, startup_grace_seconds=3.0, clock_tolerance_seconds=0.3,
                        connect_timeout_seconds=1, statement_timeout_seconds=1, io_timeout_seconds=0.4,
                        retry_seconds=1e-9, max_attempts=4, alert_unavailable=True))))
        self.config = bw.load_config(self.folder / 'config.json')
        bw.initialize(self.config)
        # A stop, its recovery and a second stop, through the observer's own loop.
        looks = [sample(s, m) for s, m in ((100, 99), (101, 99), (103, 99), (104, 99), (105, 104.5), (106, 105.5),
                                           (109, 105.5), (110, 105.5))]
        with (mock.patch.object(bw, 'probe', side_effect=looks), mock.patch.object(bw.time, 'sleep'),
              mock.patch.object(bw, 'FictionalLocalPort', Port)):
            bw.run(self.config, samples=len(looks), dsn=UNREACHABLE)

    def journal(self, use):
        journal = bw.Journal(self.config)
        try:
            return use(journal)
        finally:
            journal.close()

    def add_quiet_observations(self, count):
        run_id, timing, events = 'fictional-quiet-run', {}, []
        for second in range(200, 200 + count):
            look = sample(second, second - 0.5)
            decision, timing = bw.evaluate(self.config, look, timing)
            events.append(('observation', dict(run_id=run_id, config_fingerprint=self.config.fingerprint,
                                               source_epoch=self.config.source_epoch, sample=look, decision=decision,
                                               timing=timing)))
        self.journal(lambda j: j.append(events))

    def command(self, name):
        """(exit code, stdout, stderr) of the real command line."""
        ran = subprocess.run([sys.executable, '-m', 'packages.spine.operations.beat_watch', name,
                              '--config', str(self.folder / 'config.json')], cwd=ROOT, capture_output=True, text=True,
                             env={k: os.environ[k] for k in ('PATH', 'HOME', 'TMPDIR') if k in os.environ}, timeout=300)
        return ran.returncode, ran.stdout, ran.stderr

    def assert_both_commands_print(self, history, expected):
        for part in ('runs', 'observations', 'episodes', 'messages', 'attempts', 'alarms'):
            self.assertTrue(history[part], part)
        for name in COMMANDS:
            with self.subTest(name):
                code, out, err = self.command(name)
                self.assertEqual((code, err), (0, ''))
                self.assertTrue(out == expected + '\n', f'{len(out)} bytes printed, {len(expected) + 1} expected')

    def test_a_history_LONGER_than_one_message_may_be_is_printed_whole(self):
        self.add_quiet_observations(OVER_THE_CAP)
        history = self.journal(bw.Journal.export)
        with self.assertRaisesRegex(ValueError, 'json_value_too_large'):
            canonical(history)
        with mock.patch.object(alert_port, '_MAX_CANONICAL_NODES', sys.maxsize):
            expected = canonical(history)
        self.assertEqual(len(json.loads(expected)['observations']), 8 + OVER_THE_CAP)
        self.assert_both_commands_print(history, expected)

    def test_a_SHORT_history_is_printed_in_the_same_bytes_as_before(self):
        history = self.journal(bw.Journal.export)
        self.assert_both_commands_print(history, canonical(history))

    def test_ONE_damaged_row_still_refuses_the_whole_history_at_both_lengths(self):
        for added in (0, OVER_THE_CAP):
            self.add_quiet_observations(added)
            for what, row in DAMAGED.items():
                whole = self.swap_the_run_end(row)
                for name in COMMANDS:
                    with self.subTest(what, command=name, added=added):
                        self.assertEqual(self.command(name), (3, '', 'beat_watch: required_state_unavailable\n'))
                self.swap_the_run_end(whole)

    def swap_the_run_end(self, data):
        def swap(journal):
            before, = journal.conn.execute("SELECT data FROM events WHERE kind='run_end'").fetchone()
            journal.conn.execute("UPDATE events SET data=? WHERE kind='run_end'", (data,))
            return before
        return self.journal(swap)


if __name__ == '__main__':
    unittest.main()
