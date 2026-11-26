"""Issue 539, slice 1 (pull request #1005): the attacker's round one, through
the lens of the worker's beat and of what a human is told when the receipt
store is refused.

FINDING BLOCKING: a named pipe at the enrollment record's path is never
refused. `GovernedHandoffFake._enrolled` (packages/spine/triage/handoff_fake.py,
line 293) opens the record with `os.open(..., O_RDONLY | O_NOFOLLOW)` and only
then (line 296) asks `fstat` whether it is a regular file. Opening a named pipe
for reading blocks until something opens it for writing, so `lookup` and
`accept` give no answer at all, where the change says a record that is not a
regular file answers `unavailable` ("To pass, the record must be a regular
file ... Any failure answers `unavailable`"). Through the worker's beat the
fake is asked inside `_enter`'s fence (packages/spine/triage/handoff.py, line
1405), after `_rows` has locked the card and the episode FOR UPDATE: the beat
never returns, so no manual state is written, pass 5 never pages the on-call
human, and the operator who tries to take the handoff is refused while the
worker holds the card's lock. On main the fake reads no enrollment, so this
road does not exist there.

What it does to a person: the person in harm's way waits on a handoff that the
record shows as queued and in progress, while no contact is made and no human
is paged; the human who looks for it cannot claim it.

The pipe holds the state by construction: nothing opens it for writing until
the test releases it, so the fake's open stays blocked for as long as the test
looks. A refusal that answers at once (for example opening the record with
`O_NONBLOCK`, or refusing a non-regular file before the open) passes both
tests well inside their bounds. Fictional campus, contact and 555-01xx only.
"""
import errno
import importlib
import os
import threading
import unittest
from uuid import uuid4

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as races

#: How long a call is given before it is called blocked. A refusal answers in
#: milliseconds; the pipe blocks for as long as nobody writes to it.
BOUND = 10
#: A whole beat on a fresh card normally ends in a few seconds.
BEAT_BOUND = 30


def release(pipe):
    """Let a reader blocked on `pipe` go: open it for writing, then close it.
    With no reader waiting, there is nothing to release."""
    try:
        os.close(os.open(pipe, os.O_WRONLY | os.O_NONBLOCK))
    except OSError as exc:
        if exc.errno != errno.ENXIO:
            raise


def named_pipe(case):
    pipe = races.fresh_folder(case) / 'enrollment.json'
    os.mkfifo(pipe)
    case.addCleanup(release, pipe)
    return pipe


class AttackBeat1005TheRecordIsANamedPipe(unittest.TestCase):
    """The fake asked directly, and the worker's beat, with a named pipe
    standing at the enrollment record's path."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def test_A1005_1_a_named_pipe_at_the_enrollment_path_answers_unavailable_at_once(self):
        """Failure modes: the enrollment record is replaced by a named pipe;
        the fake opens it before it checks that it is a regular file, and
        the open blocks, so `lookup` never answers. Expected: `lookup`
        answers `unavailable` within the bound, as for a missing, symlinked
        or oversized record (F5). Role: none (the SQLite fixture and a
        named pipe). Real wait: none; the bound only names how long the
        call was given.
        RED on cb0357ab: the lookup is still blocked after 10 s and answers
        `unavailable` only once the test opens the pipe for writing.
        """
        from packages.spine.triage import handoff_fake
        enrollment = races.fresh_folder(self) / 'enrollment.json'
        path, store = handoff_fake.initialize_fake_store(
            races.fresh_folder(self, 'fictional-handoff-'), enrollment=enrollment)
        fake = races.enrolled_fake(path, store, named_pipe(self))
        answers = []
        asked = threading.Thread(daemon=True, target=lambda: answers.append(fake.lookup(
            tenant_id=str(uuid4()), attempt_id=str(uuid4()), request_sha256='a' * 64).status))
        asked.start()
        asked.join(BOUND)
        blocked = asked.is_alive()
        release(fake.enrollment)
        asked.join(BOUND)
        self.assertFalse(blocked, f'lookup gave no answer in {BOUND} s: the fake is blocked opening a named '
                                  f'pipe at its enrollment path (after the pipe was released it answered {answers})')
        self.assertEqual(answers, ['unavailable'])

    def test_A1005_2_a_beat_whose_enrollment_record_is_a_named_pipe_returns_and_a_human_is_told(self):
        """Failure modes: with a named pipe at the enrollment path, the
        worker's beat on a fresh card blocks inside the fence, holding the
        card and episode locks: no manual state, no page for the on-call
        human, and the operator's claim of the episode refused for as long
        as the pipe stays unwritten. Built: a ratified campus, a folded
        card, the fixture's own store with a pipe at its enrollment path,
        an on-call contact; one real `worker.beat` on its own connection in
        a thread; once the beat has had its bound, the operator tries to
        claim the episode through the console route (its answer is
        reported as evidence: with the beat done it is the route's own
        `already_owned`, while the beat is blocked it is 503). Expected: the
        beat returns; the episode is `manual_required/backend_unavailable`
        with recovery pending; exactly one page, bound to the episode; the
        store holds no receipt.
        Role: owner DSN. Real wait: none; the bound only names how long the
        beat was given.
        RED on cb0357ab: the beat is still blocked after 30 s; the episode
        reads `queued` with no page, and the operator's claim answers 503.
        """
        from packages.spine import worker
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))
        piped = races.enrolled_fake(path, fake.store_uuid, named_pipe(self))
        own = worker._connect(db_util.DSN, db_util.TENANT)
        self.addCleanup(own.close)
        outs, errors = [], []

        def beat():
            try:
                outs.append(worker.beat(own, tenant_id=db_util.TENANT, adapter=piped,
                                        claimant='fictional-attack-1005'))
            except BaseException as exc:  # noqa: BLE001 — reported below, never swallowed
                errors.append(repr(exc))
        running = threading.Thread(target=beat, daemon=True)
        running.start()
        running.join(BEAT_BOUND)
        hung = running.is_alive()
        episode = gh.cutc_episode(self, card)
        pages = gh.cutc_pages(self)
        claim = None
        if episode is not None:
            gh.handoff_login(self)
            claim = self.client.post('/api/console/emergency-handoffs/' + episode['episode_id'] + '/claim',
                                     json={'request_id': str(uuid4()),
                                           'reason': 'Fictional named human takes the handoff.'})
        seen = {'beat_returned': not hung,
                'episode': None if episode is None else (episode['phase'], episode['manual_reason'],
                                                         episode['recovery_pending']),
                'pages': len(pages), 'claim': None if claim is None else claim.status_code}
        release(piped.enrollment)
        running.join(BEAT_BOUND)
        self.assertFalse(hung, f'the beat gave no answer in {BEAT_BOUND} s, blocked in the fence on a named pipe '
                               f'at the enrollment path; while it was blocked: {seen}')
        self.assertEqual(errors, [])
        self.assertEqual(seen['episode'], ('manual_required', 'backend_unavailable', True), seen)
        self.assertEqual([p['subject_id'] for p in pages], [episode['episode_id']], seen)
        self.assertEqual(gh.cutc_store(path, db_util.TENANT), ([], {}))


if __name__ == '__main__':
    unittest.main()
