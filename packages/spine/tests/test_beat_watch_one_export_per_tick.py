"""The watchdog's sending step reads its journal once per tick, not once more for every message ever written (#1315).

Every export reads and strictly parses the whole journal. The step still has to see an opening accepted earlier in
the same loop, so it reads again after each result it appends, and only then.

The ticks run through the observer's own command, on a real SQLite journal. The source database is an address where
nothing listens; no PostgreSQL is needed. Fictional local fixture data only.
"""
import contextlib
import io
import json
import os
from pathlib import Path
import random
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from packages.spine.operations import beat_watch as bw
from packages.spine.operations.alert_port import Outcome

RECEIVER = 'fictional-receiver1315'
UNREACHABLE = 'postgresql://postgres:test@127.0.0.1:1/postgres'
STARTED = 'started_without_durable_result'


def message(mid, kind='opening', opening=None, receiver=RECEIVER, attempts=4, retry=0):
    return ('message', dict(message_id=mid, episode_id='ep', kind=kind, receiver_id=receiver, max_attempts=attempts,
                            retry_seconds=retry, payload=dict(message_id=mid, kind=kind, opening_message_id=opening)))


def attempt(aid, mid, outcome=None):
    start = ('attempt_start', dict(attempt_id=aid, message_id=mid, run_id='old', started_at='x'))
    return [start] if outcome is None else [start, ('attempt_result', dict(
        attempt_id=aid, outcome=outcome, reason='r', receipt='old' if outcome == 'accepted' else None, finished_at='x'))]


class Port:
    """Answers from a script: an outcome kind, or 'raise'. Records every payload it was given."""
    def __init__(self, script):
        self.script, self.sent = script, []

    def submit(self, payload):
        kind = self.script[len(self.sent) % len(self.script)]
        self.sent.append(payload)
        if kind == 'raise':
            raise OSError('fictional port failure')
        return Outcome(kind, 'r-' + kind, 'receipt' if kind == 'accepted' else None)


class OneTick(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='bw1315-')
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'config.json'
        self.path.write_text(json.dumps(dict(
            observer_id='fictional-1315-watch', tenant_id='00000000-0000-4000-8000-000000001315',
            configured_generation='fictional-generation-1', enabled=True, expected_since='2026-01-01T00:00:00+00:00',
            mode='fictional_local', state_dir=temp.name, receiver_id=RECEIVER, socket_path=temp.name + '/r.sock',
            policy=dict(policy_id='fictional-1315-v1', poll_seconds=0.15, stale_seconds=2.5,
                        corroboration_seconds=0.4, startup_grace_seconds=3.0, clock_tolerance_seconds=0.3,
                        connect_timeout_seconds=1, statement_timeout_seconds=1, io_timeout_seconds=0.4,
                        retry_seconds=0.2, max_attempts=4, alert_unavailable=False))))
        self.assertEqual(bw.main(['init', '--config', str(self.path)]), 0)

    def journal(self, use):
        journal = bw.Journal(bw.load_config(self.path))
        try:
            return use(journal)
        finally:
            journal.close()

    def tick(self, *script):
        """One `run --once`: (exit code, message ids sent, exports in the sending step, exports in the whole run)."""
        port, exports, in_step = Port(script), [], []
        export, dispatch = bw.Journal.export, bw.dispatch_pending

        def counted_export(journal):
            exports.append(1)
            return export(journal)

        def counted_step(*args):
            before = len(exports)
            try:
                return dispatch(*args)
            finally:
                in_step.append(len(exports) - before)

        with (mock.patch.object(bw.Journal, 'export', counted_export),
              mock.patch.object(bw, 'dispatch_pending', counted_step),
              mock.patch.object(bw, 'FictionalLocalPort', lambda *_args: port),
              mock.patch.dict(os.environ, BEAT_WATCH_DSN=UNREACHABLE),
              contextlib.redirect_stderr(io.StringIO())):
            code = bw.main(['run', '--config', str(self.path), '--once'])
        self.assertEqual(len(in_step), 1)
        return code, [p['message_id'] for p in port.sent], in_step[0], len(exports)

    def messages(self):
        return {m['message_id']: (m['status'], m['attempt_count'])
                for m in self.journal(bw.Journal.export)['messages']}

    def test_old_accepted_messages_cost_NO_export_of_their_own(self):
        old = 20
        self.journal(lambda j: j.append([e for i in range(old) for e in
                                         (message(f'm{i}'), *attempt(f'a{i}', f'm{i}', 'accepted'))]))
        code, sent, step, whole = self.tick('raise')
        self.assertEqual((code, sent), (0, []))
        self.assertEqual(step, 1, f'{old} old accepted messages')
        self.assertEqual(whole, 4, 'the run reads at its start, to observe, to send and to page')

    def test_a_recovery_is_sent_in_the_SAME_tick_its_opening_is_accepted(self):
        self.journal(lambda j: j.append([message('opening'), message('recovery', 'recovery', 'opening')]))
        code, sent, step, _ = self.tick('accepted')
        self.assertEqual((code, sent), (0, ['opening', 'recovery']))
        self.assertEqual(step, 2, 'one read, and one after the opening was accepted')
        self.assertEqual(self.messages(), {'opening': ('accepted', 1), 'recovery': ('accepted', 1)})

    def test_refused_and_unknown_hold_the_recovery_and_do_not_stop_the_next_message(self):
        for kind in ('refused', 'unknown'):
            with self.subTest(kind):
                ids = [f'{kind}-{n}' for n in ('opening', 'recovery', 'next')]
                self.journal(lambda j: j.append([message(ids[0], attempts=1), message(ids[1], 'recovery', ids[0]),
                                                 message(ids[2])]))
                code, sent, _, _ = self.tick(kind, 'accepted')
                self.assertEqual((code, sent), (0, [ids[0], ids[2]]))
                self.assertEqual([self.messages()[i] for i in ids],
                                 [('exhausted', 1), ('blocked_on_unaccepted_opening', 0), ('accepted', 1)])

    def test_a_port_that_breaks_BETWEEN_the_two_appends_leaves_the_attempt_open_and_ends_the_run(self):
        self.journal(lambda j: j.append([message('first'), message('second')]))
        for n, (kind, code) in enumerate((('invalid', 5), ('raise', 3)), 1):
            with self.subTest(kind):
                self.assertEqual(self.tick(kind)[:2], (code, ['first']))
                self.assertEqual(self.messages(), {'first': ('unknown', n), 'second': ('pending', 0)})
        self.assertEqual({(a['outcome'], a['reason']) for a in self.journal(bw.Journal.export)['attempts']},
                         {('unknown', STARTED)})
        self.assertEqual(self.tick('accepted')[:2], (0, ['first', 'second']))


def loop_before_1315(journal, config, run_id, port, next_due):
    """The sending step as it stood before #1315, copied: it exports again before every message."""
    if config.mode != 'fictional_local' or not config.enabled:
        return
    view = journal.export()
    for original in view['messages']:
        current = next(m for m in journal.export()['messages'] if m['message_id'] == original['message_id'])
        mid = current['message_id']
        if (current['status'] in ('accepted', 'exhausted', 'blocked_on_unaccepted_opening')
                or current['receiver_id'] != config.receiver_id):
            continue
        if bw.time.monotonic() < next_due.get(mid, 0):
            continue
        attempt = dict(attempt_id=str(bw.uuid4()), message_id=mid, run_id=run_id, started_at=bw.utc_now())
        journal.append([('attempt_start', attempt)])
        result = port.submit(current['payload'])
        if result.kind not in ('accepted', 'refused', 'unknown'):
            raise bw.Refusal('invalid_port_outcome', 5)
        journal.append([('attempt_result', dict(attempt_id=attempt['attempt_id'], outcome=result.kind,
                         reason=result.reason, receipt=result.receipt, finished_at=bw.utc_now()))])
        next_due[mid] = bw.time.monotonic() + current['retry_seconds']


class MemoryJournal:
    """The journal's contract without the disk: canonical text in, strict parse and the real materialize out."""
    def __init__(self):
        self.rows, self.exports = [], 0

    def append(self, events):
        self.rows += [(kind, bw.canonical(data)) for kind, data in events]

    def export(self):
        self.exports += 1
        return bw.materialize({}, [dict(sequence=n, kind=k, data=bw.loads_strict_json(d))
                                   for n, (k, d) in enumerate(self.rows, 1)])


class Counters:
    """A clock that moves a little at each reading, and ids that count: two loops that act alike read alike."""
    def __init__(self):
        self.now, self.n = 1000.0, 0

    def monotonic(self):
        self.now += 0.001
        return self.now

    def next(self):
        self.n += 1
        return f'id-{self.n}'


class SameAsBefore(unittest.TestCase):
    CASES, SEED = 400, 1315

    def _case(self, rng):
        """A few ticks: what is appended before each, how long after it the next comes, and the port's answers."""
        ids = iter(range(10_000))

        def written(kind, opening=None):
            mid, most = f'm{next(ids)}', rng.choice((1, 2, 3))
            yield message(mid, kind, opening, rng.choice((RECEIVER,) * 5 + ('other',)), most, rng.choice((0, 0, 0.5, 30)))
            for _ in range(rng.choice((0, 0, 0, 1, 2, most))):
                yield from attempt(f'a{next(ids)}', mid, rng.choice(('accepted', 'refused', 'unknown', None)))
            if kind == 'opening' and rng.random() < 0.7:
                yield from written('recovery', mid)

        ticks = []
        for t in range(rng.choice((1, 2, 3, 4))):
            events = []
            if t == 0 or rng.random() < 0.2:
                events.append(('run_start', dict(run_id=f'r{t}', source_epoch='e', config=dict(
                    receiver_id=rng.choice((RECEIVER,) * 4 + ('other',)), enabled=True, mode='fictional_local'))))
            for _ in range(rng.choice((1, 2, 3, 4) if t == 0 else (0, 0, 1))):
                events += written('opening')
            ticks.append((events, rng.choice((0, 0.6, 31))))
        kinds = rng.choice((('accepted',), ('accepted', 'accepted', 'refused', 'unknown'),
                            ('accepted', 'accepted', 'unknown', 'invalid', 'raise')))
        return ticks, [rng.choice(kinds) for _ in range(40)]

    def _play(self, step, ticks, script):
        journal, port, count, next_due, trace, reads = MemoryJournal(), Port(script), Counters(), {}, [], []
        config = SimpleNamespace(mode='fictional_local', enabled=True, receiver_id=RECEIVER)
        with (mock.patch.object(bw, 'time', count), mock.patch.object(bw, 'uuid4', count.next),
              mock.patch.object(bw, 'utc_now', count.next)):
            for events, pause in ticks:
                journal.append(events)
                sent, exports, error = len(port.sent), journal.exports, None
                try:
                    step(journal, config, 'run', port, next_due)
                except (bw.Refusal, OSError) as exc:
                    error = repr(exc)
                reads.append(journal.exports - exports)
                trace.append(dict(sent=port.sent[sent:], error=error, next_due=dict(next_due), clock=count.now,
                                  statuses=[m['status'] for m in journal.export()['messages']]))
                count.now += pause
        return (trace, journal.rows), reads

    def test_random_journals_send_and_record_exactly_what_the_old_loop_did(self):
        rng = random.Random(self.SEED)
        statuses, errors, unblocked = set(), set(), 0
        for case in range(self.CASES):
            ticks, script = self._case(rng)
            before, _ = self._play(loop_before_1315, ticks, script)
            now, reads = self._play(bw.dispatch_pending, ticks, script)
            self.assertEqual(now, before, f'case {case}')
            for tick, read in zip(now[0], reads, strict=True):
                self.assertLessEqual(read, 1 + len(tick['sent']), f'case {case}')
                statuses.update(tick['statuses'])
                errors.add(tick['error'])
                sent = [p['message_id'] for p in tick['sent']]
                unblocked += any(p['opening_message_id'] in sent for p in tick['sent'])
        # The comparison above means something only if the journals reached what the loop can meet.
        self.assertEqual(statuses, {'pending', 'accepted', 'refused', 'unknown', 'exhausted',
                                    'blocked_on_unaccepted_opening', 'blocked_on_receiver_identity_change'})
        self.assertEqual(len(errors), 3, errors)
        self.assertGreater(unblocked, 20, 'ticks that sent a recovery after its opening')


if __name__ == '__main__':
    unittest.main()
