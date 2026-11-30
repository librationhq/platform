"""Issue 539, the attack on the sibling-file cure (head b44ccf09, round one):
can a file beside the enrolled fictional receipt store still make the worker
contact a person twice while the store's record shows once, or make its beat
wait inside the fence?

Two findings, both OPEN (main's handoff_fake.py does the same, and the change
names a regular `-journal` it did not write as not detected). Both come in
through the one sibling the change still lets through, a regular `-journal`,
which SQLite takes for a dead writer's journal at the fake's first statement:
1. it is played back into the untouched enrolled file, so a contact already
   made reads as never made and is made again (the -journal half of the store
   reviewer's round-one mark, `test_A1005_3` in
   test_governed_handoff_attack_1005_store.py, which named "a -wal or
   -journal"; the change cured the -wal and removed that mark);
2. its trailer names a super-journal, and SQLite opens that name after the
   playback: a named pipe there makes the fake's first statement wait inside
   the fence, the beat lens's round-two harm, which the change cures only for
   a pipe at the -journal path itself.

Every state is held by construction: a real child process dies right after
the real accept (the races module's `exit_after_accept`); the journal is bytes
written beside the store before the beat; a named pipe with no writer waits
until the test lets it go. Fictional campus, contact and receipt store only.
"""
import errno
import importlib
import os
import struct
import threading
import unittest
from pathlib import Path
from uuid import uuid4

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as races

#: The first eight bytes of every rollback-journal header (SQLite's file format).
JOURNAL_MAGIC = bytes([0xd9, 0xd5, 0x05, 0xf9, 0x20, 0xa1, 0x63, 0xd7])
SIBLINGS = ("-journal", "-wal", "-shm")


def rollback_journal_of(earlier):
    """The bytes of a hot rollback journal for a transaction that began when
    the store's file read `earlier`, in SQLite's documented format: a
    4096-byte header sector (magic, record count, checksum nonce, original
    page count, sector size, page size), then each page of `earlier` as an
    original page with its checksum. Built from bytes alone, so nothing is
    opened beside the enrolled store; it is what the store's own journal
    looks like when a writer dies inside its commit."""
    page_size = int.from_bytes(earlier[16:18], "big")
    page_size = 65536 if page_size == 1 else page_size
    pages, nonce = len(earlier) // page_size, 1
    header = JOURNAL_MAGIC + struct.pack(">IIIII", pages, nonce, pages, 4096, page_size)
    out = header + b"\0" * (4096 - len(header))
    for number in range(1, pages + 1):
        page = earlier[(number - 1) * page_size:number * page_size]
        checksum = nonce + sum(page[i] for i in range(page_size - 200, 0, -200))
        out += struct.pack(">I", number) + page + struct.pack(">I", checksum & 0xffffffff)
    return out


def journal_naming(store, super_journal):
    """The bytes of a hot rollback journal that restores nothing (a header
    with no records, the store's own page count) and whose trailer names
    `super_journal`, in the format SQLite writes when one commit spans two
    databases: the locking page's number, the name, its length, its byte
    sum, the magic."""
    raw = Path(store).read_bytes()
    page_size = int.from_bytes(raw[16:18], "big")
    page_size = 65536 if page_size == 1 else page_size
    header = JOURNAL_MAGIC + struct.pack(">IIIII", 0, 1, len(raw) // page_size, 512, page_size)
    name = str(super_journal).encode()
    return (header + b"\0" * (512 - len(header)) + struct.pack(">I", 2 ** 30 // page_size + 1) + name
            + struct.pack(">II", len(name), sum(name) & 0xffffffff) + JOURNAL_MAGIC)


def let_go_and_remove(pipe):
    """Release a reader waiting on `pipe` (a writer opens it), then remove it."""
    if not os.path.lexists(pipe):
        return
    try:
        held = os.open(pipe, os.O_WRONLY | os.O_NONBLOCK)
    except OSError as exc:
        if exc.errno != errno.ENXIO:
            raise
        held = None
    os.unlink(pipe)
    if held is not None:
        os.close(held)


class Attack539bAReplayedJournal(unittest.TestCase):
    """A rollback journal beside the enrolled store, through the worker's beat."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    @unittest.expectedFailure
    def test_A539b_1_a_journal_beside_the_enrolled_store_never_unmakes_a_contact_already_made(self):
        """FINDING OPEN (packages/spine/triage/handoff_fake.py,
        `_siblings_are_the_stores`: a `-journal` that is a regular file is
        let through; `_connect`'s first statement then makes SQLite take it
        for a dead writer's hot journal and write its pages back into the
        enrolled file, whose device and inode never change).

        Built: a fresh card, its enrolled store, and the store's bytes kept
        as they were before any contact. A real child beat makes the
        contact (the real `accept` commits) and dies before the worker
        records it (`exit_after_accept`); the store's main file holds the
        receipt and nothing lies beside it. Then whoever can write the
        fixture folder puts at `<store>-journal` a rollback journal holding
        the store's pages as they were before the contact (built here from
        the kept bytes; the store's own journal, copied while a writer was
        inside its commit, is the same kind of file). A fake is built from
        the original enrollment, as a restarted worker would, and the lease
        is waited out on the database clock.
        Expected: the contact already made is never read as never made: the
        restarted beat records no `not_seen` for the child's attempt and
        calls `accept` 0 times (the journal is refused, so the episode goes
        to the manual path with a page, or the receipt is read).
        On this head, and the same with main's handoff_fake.py (1c0e3015):
        the lookup plays the journal back and answers `not_seen`, the beat
        calls `accept` again on the same attempt id, and afterwards the
        store holds one receipt and `{'accepted': 1}`: two contacts, a
        record of one. The change names this in its "Not detected" list
        (a regular -journal its store did not write) and main does the
        same, so nobody is worse off than on main: OPEN.
        What it does to a person: the fictional safety desk is contacted a
        second time about a handoff it already took, and the record it
        would be audited against says once.
        Role: owner DSN. Real wait: one 10-s lease on the database clock.
        EXPECTED_FAILURE: #TBD-handoff-fake-sibling-files, the fictional handoff fake refuses or ignores a regular -journal beside its enrolled file that would roll back a receipt its store committed, so a contact already made is never read as not seen and made again
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff_fake.py
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        earlier = path.read_bytes()
        child = races.cutc_child(self, path, fake, 'exit_after_accept')
        made = [a['attempt_id'] for a in gh.cutc_attempts(self, card)]
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual((child.returncode, [r['request']['attempt_id'] for r in receipts], calls,
                          [s for s in SIBLINGS if os.path.lexists(f'{path}{s}')]),
                         (23, made, {'accepted': 1}, []), child.stderr[-3000:])
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))
        journal = Path(f'{path}-journal')
        journal.write_bytes(rollback_journal_of(earlier))
        self.addCleanup(lambda: journal.unlink() if os.path.lexists(journal) else None)
        restarted = races.enrolled_fake(path, fake.store_uuid, fake.enrollment)
        counts = gh.cutc_counting(restarted)
        gh.cutc_leases_expired(self)
        out = gh.cutc_beat(self, restarted, 'fictional-attack-539b')
        attempts = gh.cutc_attempts(self, card)
        if os.path.lexists(journal):
            journal.unlink()
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        seen = {'attempts': [(a['attempt_id'], a['status'], a['outcome']) for a in attempts],
                'not_seen': [o['kind'] for a in attempts for o in a['lookup_observations'] if o['kind'] == 'not_seen'],
                'accepts_after_restart': counts['accept'], 'store_receipts': len(receipts), 'store_calls': calls,
                'governed_contacts': len(gh.cutc_governed(self, card)), 'beat': gh.cutc_organ(out)}
        self.assertEqual((seen['not_seen'], counts['accept']), ([], 0),
                         f'a contact already made was read as never made and made again; the record shows '
                         f'{calls}: {seen}')


class Attack539bAJournalNamesAPipe(unittest.TestCase):
    """A regular `-journal` whose trailer names a named pipe, through two
    campuses' beats."""

    #: Each beat is given this; a refused store answers in well under a second.
    BOUND = 20

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _oncall(self):
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))

    def _beat(self, tenant, fake, claimant):
        from packages.spine import worker
        own = worker._connect(db_util.DSN, tenant)
        self.addCleanup(own.close)
        errors = []

        def run():
            try:
                worker.beat(own, tenant_id=tenant, adapter=fake, claimant=claimant)
            except BaseException as exc:  # noqa: BLE001 — reported by the caller, never swallowed
                errors.append(repr(exc))
        running = threading.Thread(target=run, daemon=True)
        running.start()
        return running, errors

    @unittest.expectedFailure
    def test_A539b_2_a_regular_journal_naming_a_pipe_never_holds_the_fence_or_another_campus(self):
        """FINDING OPEN (packages/spine/triage/handoff_fake.py,
        `_siblings_are_the_stores`: a `-journal` that is a regular file is
        let through and nothing it names is looked at; at `_connect`'s first
        statement SQLite takes it for a hot journal, plays it back, then
        opens for reading the super-journal its trailer names, and a named
        pipe there makes that open wait).

        The change refuses a named pipe AT `<store>-journal` (the beat
        lens's round-two finding); this is the same wait, one name further.
        The fake is asked inside `_enter`'s fence (packages/spine/triage/
        handoff.py), after `_pre` took `spine.tenants` IN SHARE MODE and
        `_rows` locked the card and the episode.
        Built: campus 2 (its own healthy store, a fresh card, an on-call
        contact) first; then campus 1's fresh card, store and on-call
        contact; then, by whoever can write campus 1's fixture folder, a
        named pipe at `<store>-mjABCDEF912` (SQLite's own shape for a
        super-journal name) and a regular `<store>-journal` that restores
        nothing and names that pipe. Each campus's real `worker.beat` runs
        on its own connection in a thread; the operator claims campus 1's
        episode through the console route.
        Expected: both beats return; campus 1's episode is
        `manual_required/backend_unavailable` with recovery pending and one
        page bound to it (what a refused store gives).
        On this head, and the same with main's handoff_fake.py (1c0e3015):
        campus 1's beat is still waiting after its bound, its episode
        `queued` with no page, the operator's claim answers 503, and campus
        2's beat waits at its last write behind the fence. The `-journal` is
        already gone while it waits; only the pipe is left. The change names
        a regular -journal its store did not write as not detected, and
        main does the same, so nobody is worse off than on main: OPEN.
        What it does to a person: the person whose handoff reads queued is
        contacted by nobody and no human is paged; in every other campus the
        worker stops after its current beat until something opens the pipe.
        Role: owner DSN. Real wait: none; the bounds only name how long each
        beat was given.
        EXPECTED_FAILURE: #TBD-handoff-fake-sibling-files, the fictional handoff fake never lets SQLite open a file that a regular -journal beside its enrolled store names, so the worker's beat returns, the on-call human is paged and no other campus's beat waits behind the fence
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff_fake.py
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        self._oncall()
        other = gh.GovernedHandoffCutBRemaining._second_tenant(self)
        with gh.cutc_on(self, other):   # built before the pipe: a campus's INSERT waits behind the fence
            gh.cutc_ratify(self)
            _, other_card = gh.cutc_card(self)
            _, other_fake = gh.cutc_fake(self)
            self._oncall()
        pipe, journal = Path(f'{path}-mjABCDEF912'), Path(f'{path}-journal')
        os.mkfifo(pipe)
        self.addCleanup(let_go_and_remove, pipe)
        journal.write_bytes(journal_naming(path, pipe))
        self.addCleanup(lambda: journal.unlink() if os.path.lexists(journal) else None)
        beats, seen = [], {}
        try:
            campus, campus_errors = self._beat(db_util.TENANT, fake, 'fictional-attack-539b-campus')
            beats.append(campus)
            campus.join(self.BOUND)
            episode = gh.cutc_episode(self, card)
            gh.handoff_login(self)
            claim = self.client.post('/api/console/emergency-handoffs/' + episode['episode_id'] + '/claim',
                                     json={'request_id': str(uuid4()),
                                           'reason': 'Fictional named human takes the handoff.'})
            seen.update(campus_beat_returned=not campus.is_alive(), journal_left=os.path.lexists(journal),
                        episode=(episode['phase'], episode['manual_reason'], episode['recovery_pending']),
                        pages=len(gh.cutc_pages(self)), claim=claim.status_code)
            with gh.cutc_on(self, other):
                second, second_errors = self._beat(other, other_fake, 'fictional-attack-539b-other')
                beats.append(second)
                second.join(self.BOUND)
                seen.update(other_beat_returned=not second.is_alive(),
                            other_contacts=len(gh.cutc_governed(self, other_card)))
        finally:
            let_go_and_remove(pipe)
            for running in beats:
                running.join(self.BOUND)
        self.assertTrue(seen['campus_beat_returned'],
                        f'the beat gave no answer in {self.BOUND} s, waiting in the fence on a named pipe that a '
                        f"regular -journal beside the store names; while it waited: {seen}")
        self.assertTrue(seen['other_beat_returned'], f"another campus's beat gave no answer in {self.BOUND} s: {seen}")
        self.assertEqual((campus_errors, second_errors), ([], []))
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['recovery_pending']),
                         ('manual_required', 'backend_unavailable', True), seen)
        self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [episode['episode_id']], seen)
