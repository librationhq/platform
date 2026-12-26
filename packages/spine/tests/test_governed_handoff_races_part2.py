"""Governed handoff Cut C race tests (part 2 of 3).

Split from `test_governed_handoff_races.py` to keep each DB test module
balanced under ~120s. Shared apparatus lives in
`governed_handoff_races_common.py`.
"""
import importlib
import json
import os
import sqlite3
import threading
import time
import unittest
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import psycopg

from packages.spine.tests import db_util, held_clock
from packages.spine.tests import governed_handoff_common as gh
from packages.spine.tests.governed_handoff_races_common import (
    FAKE_LOG,
    NOT_ENROLLED,
    SIBLINGS,
    ProcessDeathHelpers,
    captured_wal,
    cutc_app,
    cutc_barrier,
    enrolled_fake,
    fresh_folder,
    kept_warnings,
    same_uuid_store,
    swap_in,
)


class GovernedHandoffCutCProcessDeathRecovery(unittest.TestCase):
    """PR-117 Cut C, family 2: C-W6, C-W7, C-W8, C-W9, C-W14, C-W18.

    A worker process dies, or loses an acknowledgment, at each named kill
    point of plan v2 §5 (A, B, C1, C2, C3, D). The child is a real
    `worker.beat` in a `python -c` process on the owner DSN; the parent reads
    the database and the fake's SQLite store, steps past the 10-s lease
    on the database clock, and beats once itself. Fresh fictional campus per
    method; more campuses from B's `_second_tenant` recipe.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    _campus = ProcessDeathHelpers._campus
    _states = ProcessDeathHelpers._states
    _listed_open = ProcessDeathHelpers._listed_open

    _second_tenant = gh.CutBHelpers._second_tenant

    def test_C_W18_a_database_error_after_a_possible_entry_never_calls_again(self):
        """C-W18 — R10 (plan v2 §3.7: the same codes after `accept` mean a possible entry).

        Failure modes: the outcome write fails after the fake committed; a
        performer that treats the failure as "not entered" and calls again,
        or records nothing recoverable. The child's accept first opens a
        second connection holding `LOCK TABLE spine.event_staging IN SHARE
        MODE`, then makes the real call; the outcome's staging insert waits
        the fence's 250-ms lock_timeout and the fence rolls back. Door 4659
        A10's release is named: the child closes that connection as the
        fence returns (#912: formerly a 1.5-s `threading.Timer`, which raced
        the outcome write), so the outcome write always meets it and the
        child's later organs (the fold) are never blocked by its own
        apparatus. Expected after the lease: the
        receipt recorded from the lookup, calls 1 accepted and 0 replay.
        σ: on an outcome-write error, call `accept` again → asserts on STATE
        (a `replay` row). Role: owner DSN. Stepped over: one 10-s lease.
        First RED on B: "receipts = 1" (0).
        """
        x = self._campus(db_util.TENANT, 'lock_staging_then_accept')
        receipts, calls = gh.cutc_store(x.path, x.tenant)
        self.assertEqual(len(receipts), 1, x.child.stderr[-3000:])
        self.assertEqual(calls, {'accepted': 1})
        self.assertEqual([(a['status'], a['receipt_snapshot']) for a in gh.cutc_attempts(self, x.card)],
                         [('prepared', None)])
        gh.cutc_leases_expired(self)
        out = gh.cutc_beat(self, x.fake, 'fictional-cutc-parent')
        self.assertEqual([(a['status'], a['outcome'], a['result_provenance']) for a in gh.cutc_attempts(self, x.card)],
                         [('observed', 'accepted', 'lookup_result')], out)
        self.assertEqual(gh.cutc_store(x.path, x.tenant)[1], {'accepted': 1})

    def test_C_W20b_a_fresh_store_substituted_after_a_death_is_refused_and_the_attempt_kept(self):
        """C-W20b — #539 S1 (ruling 222), through the worker's beat.

        Failure modes: a worker dies after the fake committed a contact; a
        fresh store carrying the same in-file UUID is then put at the
        store's path; the next worker's lookup reads it, answers `not_seen`,
        settles the uncertain attempt as never entered and makes the
        contact again (or under a new attempt id). Built: a real child
        process dies after the real accept (`exit_after_accept`); the
        parent renames the original aside (kept alive) and a lawfully
        enrolled same-UUID store onto the path, then builds a NEW fake with
        the original's enrollment, as a restarted worker would. Expected,
        after each of three beats: the attempt ids are the child's one id;
        no `not_seen` observation; `recovery_pending` true; contact_index 0
        and no attempt at index 1; the outbox `reconcile`; the substitute
        untouched; the open list shows the episode `manual_required/
        backend_unavailable` with recovery pending; exactly one page, bound
        to the episode (an on-call contact exists). Swapped back, the same
        attempt id is observed `accepted` by `lookup_result`, the original's
        calls stay `{'accepted': 1}` (no `replay`), recovery_pending false,
        the episode stays `manual_required/backend_unavailable` and listed
        open (the guard does not move a manual episode once an accepted
        contact is known), still one page.
        σ: remove both identity checks (`_connect` steps 4 and 6,
        handoff_fake.py) → a second contact in the substitute; either one
        alone still refuses a file swapped before the beat.
        Role: owner DSN. Stepped over: one 10-s lease on the database clock,
        and another before a beat after the swap back if one was taken.
        First RED on main 113f404f: the substitute's calls and
        receipts were ({'accepted': 1}, 1): a second contact.
        """
        x = self._campus(db_util.TENANT, 'exit_after_accept')
        self.assertEqual((x.child.returncode, gh.cutc_store(x.path, x.tenant)[1]), (23, {'accepted': 1}),
                         x.child.stderr[-3000:])
        child = [a['attempt_id'] for a in gh.cutc_attempts(self, x.card)]
        self.assertEqual(len(child), 1)
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))
        aside = x.path.with_name('fictional-original-aside.sqlite3')
        swap_in(self, x.path, aside, same_uuid_store(self, x.fake.store_uuid))
        fake = enrolled_fake(x.path, x.fake.store_uuid, x.fake.enrollment)
        gh.cutc_leases_expired(self)
        with self.assertLogs(FAKE_LOG, 'WARNING') as logs:
            for _ in range(3):
                out = gh.cutc_beat(self, fake, 'fictional-cutc-w20b')
                receipts, calls = gh.cutc_store(x.path, x.tenant)
                self.assertEqual((calls, len(receipts)), ({}, 0), out)
                attempts, episode = gh.cutc_attempts(self, x.card), gh.cutc_episode(self, x.card)
                self.assertEqual([a['attempt_id'] for a in attempts], child, out)
                self.assertEqual([o['kind'] for o in attempts[0]['lookup_observations'] if o['kind'] == 'not_seen'], [])
                self.assertEqual((episode['recovery_pending'], episode['contact_index'],
                                  [a['contact_index'] for a in attempts], attempts[0]['outbox']['state']),
                                 (True, 0, [0], 'reconcile'), out)
                self.assertEqual(self._listed_open(episode['episode_id']),
                                 ('manual_required', 'backend_unavailable', True))
                self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [episode['episode_id']])
        self.assertEqual(set(logs.output), {NOT_ENROLLED})
        self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))
        swap_in(self, x.path, x.path.with_name('fictional-substitute-aside.sqlite3'), aside)
        for _ in range(4):
            gh.cutc_leases_expired(self)
            out = gh.cutc_beat(self, fake, 'fictional-cutc-w20b')
            if gh.cutc_attempts(self, x.card)[0]['status'] == 'observed':
                break
        else:
            self.fail(f'bound reached: the attempt was not observed in 4 beats after the swap back: {out}')
        attempts, episode = gh.cutc_attempts(self, x.card), gh.cutc_episode(self, x.card)
        self.assertEqual([(a['attempt_id'], a['status'], a['outcome'], a['result_provenance']) for a in attempts],
                         [(child[0], 'observed', 'accepted', 'lookup_result')], out)
        self.assertEqual(gh.cutc_store(x.path, x.tenant)[1], {'accepted': 1})
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['recovery_pending']),
                         ('manual_required', 'backend_unavailable', False))
        self.assertEqual(self._listed_open(episode['episode_id']), ('manual_required', 'backend_unavailable', False))
        self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [episode['episode_id']])

    def test_E539_F13_a_death_at_the_fakes_commit_leaves_no_log_and_a_planted_wal_makes_no_second_contact(self):
        """#539 F13 (the store lens's open finding A1005_3, through the
        worker's beat).

        Failure modes: (1) a worker dies as the fake's COMMIT returns,
        before its SQLite connection closes, and the committed receipt then
        lives only in a log beside the store, which any refusal of a log
        would lose (a second contact); (2) a -wal the enrolled store never
        wrote, captured from a fresh same-UUID store, is put beside the
        untouched enrolled file; the restarted worker's lookup reads it,
        answers `not_seen` for the contact already made, and `accept`
        makes it again while the store's history shows one. Built: a real
        child dies inside `accept` right after its COMMIT
        (`exit_at_fake_commit`); then the captured -wal is put beside the
        enrolled file and a NEW fake is built from the original's
        enrollment, as a restarted worker would. Expected: (1) after the
        death nothing lies beside the store and its main file alone holds
        the child's receipt; (2) the beat calls `accept` 0 times, records
        no `not_seen`, leaves the attempt in `reconcile` with the episode
        `manual_required/backend_unavailable`, recovery pending, and one
        page; the enrolled file and the planted -wal byte-identical; the
        fake's warnings all "fixture file is not the enrolled store". With
        the planted -wal taken away, the same attempt id is observed
        `accepted` by `lookup_result`, the store's calls stay
        `{'accepted': 1}`, one governed contact fact, still one page.
        σ: let a regular -wal through (`_connect`, handoff_fake.py) → a
        `not_seen` and a second accept; keep the store in WAL mode → the
        child's receipt is left in a -wal.
        Role: owner DSN. Stepped over: one 10-s lease on the database clock,
        and another before each beat after the -wal is taken away.
        """
        import shutil
        x = self._campus(db_util.TENANT, 'exit_at_fake_commit')
        left = [s for s in SIBLINGS if os.path.lexists(f'{x.path}{s}')]
        copy = fresh_folder(self, 'fictional-read-') / 'main-only.sqlite3'
        shutil.copyfile(x.path, copy)
        with closing(sqlite3.connect(copy)) as conn:
            in_main = [r[0] for r in conn.execute('SELECT attempt_id FROM receipts')]
        child = [a['attempt_id'] for a in gh.cutc_attempts(self, x.card)]
        self.assertEqual((x.child.returncode, left, in_main), (23, [], child), x.child.stderr[-3000:])
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))
        planted, main = Path(f'{x.path}-wal'), x.path.read_bytes()
        raw = captured_wal(self, x.fake.store_uuid, x.path)
        planted.write_bytes(raw)
        self.addCleanup(lambda: planted.unlink() if os.path.lexists(planted) else None)
        fake = enrolled_fake(x.path, x.fake.store_uuid, x.fake.enrollment)
        counts = gh.cutc_counting(fake)
        gh.cutc_leases_expired(self)
        kept = kept_warnings(self)
        out = gh.cutc_beat(self, fake, 'fictional-cutc-f13')
        attempts, episode = gh.cutc_attempts(self, x.card), gh.cutc_episode(self, x.card)
        self.assertEqual(([a['attempt_id'] for a in attempts], counts['accept'],
                          [o['kind'] for o in attempts[0]['lookup_observations'] if o['kind'] == 'not_seen'],
                          attempts[0]['outbox']['state']), (child, 0, [], 'reconcile'), out)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['recovery_pending']),
                         ('manual_required', 'backend_unavailable', True), out)
        self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [episode['episode_id']])
        self.assertEqual((x.path.read_bytes() == main, os.path.lexists(planted) and planted.read_bytes() == raw,
                          set(kept)), (True, True, {'fixture file is not the enrolled store'}))
        planted.unlink()
        for _ in range(4):
            gh.cutc_leases_expired(self)
            out = gh.cutc_beat(self, fake, 'fictional-cutc-f13')
            if gh.cutc_attempts(self, x.card)[0]['status'] == 'observed':
                break
        else:
            self.fail(f'bound reached: the attempt was not observed in 4 beats after the -wal was taken away: {out}')
        attempts = gh.cutc_attempts(self, x.card)
        self.assertEqual([(a['attempt_id'], a['status'], a['outcome'], a['result_provenance']) for a in attempts],
                         [(child[0], 'observed', 'accepted', 'lookup_result')], out)
        self.assertEqual((gh.cutc_store(x.path, x.tenant)[1], counts['accept'], len(gh.cutc_governed(self, x.card))),
                         ({'accepted': 1}, 0, 1))
        self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [episode['episode_id']])


class GovernedHandoffCutCConcurrency(unittest.TestCase):
    """PR-117 Cut C, family 3: C-W10, C-W11, C-W17 — two workers, one campus.

    Every `beat` here runs on a session-level spine_app connection built with
    B's own `make_conninfo(db_util.DSN, options='-c role=spine_app')` (plan v2
    A8). Worker threads are this process's own and are joined under a bound;
    a thread still alive at the bound is a failure, never a skip.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _app(self, **hooks):
        conn = cutc_app(db_util.TENANT, **hooks)
        self.addCleanup(conn.close)
        return conn

    def _thread(self, results, name, conn, fake):
        from packages.spine.worker import beat

        def run():
            try:
                results[name] = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-' + name)
            except Exception as exc:  # the witness asserts on it; a thread must not swallow it
                results[name] = {'raised': f'{type(exc).__name__}: {exc}'}
        thread = threading.Thread(target=run, name='fictional-cutc-' + name)
        thread.start()
        return thread

    def _until(self, predicate, bound, what):
        deadline = time.monotonic() + bound
        while not predicate():
            if time.monotonic() > deadline:
                self.fail(f'bound reached: {what} within {bound} s')
            time.sleep(0.05)

    def _discovered(self, card):
        # B's typed store discovery as spine_app (a fixture, not the worker's
        # act): one queued, due episode for both workers to find.
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)',
                              (db_util.TENANT, card))
        self.assertEqual((gh.cutc_episode(self, card) or {}).get('phase'), 'queued')

    def test_C_W10_two_workers_discover_one_card_once(self):
        """C-W10 — R1 (plan v2 §3.2), spine_app.

        Failure modes: two workers discover the same card; the loser raises
        a unique violation, writes a second episode or a second `discovered`
        fact. The campus has no artifact, so the one episode is absorbing
        (artifact_missing) and no dispatch race confounds R1. The loser's
        connection pauses before its first `INSERT INTO spine.emergency_handoffs`;
        door 4659 A1: that pause holds A's PRE(t) SHARE locks, so it is
        released on a condition the test observes — the winner's episode
        row committed, polled here — never on the winner's whole beat (whose
        `_mark_beat` UPDATE of `spine.tenants` would wait on the loser's
        SHARE lock forever). Expected: one episode, one `discovered` fact,
        both organs' failures == [].
        σ: drop `ON CONFLICT … DO NOTHING` (the loser raises UniqueViolation)
        → asserts on FAILURES. First RED on B: "one episode" (0).
        """
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        release, paused = threading.Event(), threading.Event()

        def hold(text):
            if 'INSERT INTO spine.emergency_handoffs' in text and not release.is_set():
                paused.set()
                release.wait(60)
        loser, winner, results = self._app(before_statement=hold), self._app(), {}
        first = self._thread(results, 'loser', loser, fake)
        self._until(lambda: paused.is_set() or not first.is_alive(), 60, 'the loser paused or finished')
        second = self._thread(results, 'winner', winner, fake)
        deadline = time.monotonic() + 60
        while (first.is_alive() or second.is_alive()) and time.monotonic() < deadline:
            if not release.is_set() and gh.cutc_episodes(self):
                release.set()
            time.sleep(0.05)
        release.set()
        first.join(10)
        second.join(10)
        self.assertFalse(first.is_alive() or second.is_alive(), 'bound reached: a worker thread did not finish')
        self.assertEqual(gh.cutc_episodes(self), 1, results)
        self.assertTrue(paused.is_set(), 'the race did not happen: the loser never paused, so the two beats ran one after the other and this witness proved nothing')
        self.assertEqual(gh.cutc_operations(self, card).count('discovered'), 1)
        self.assertEqual([gh.cutc_organ(results[n]).get('failures') for n in ('winner', 'loser')], [[], []], results)

    def test_C_W11_two_workers_dispatch_one_episode_once(self):
        """C-W11 — R2 (plan v2 §3.4: every choice is read under the locks it acts on), spine_app.

        Failure modes: two workers dispatch one due episode; a second claim,
        permit or receipt; a lost race reported as a failure, or absorbed
        into the drift count. The loser pauses before its first top-level
        BEGIN — after its pass-4 nomination, holding no lock (door 4659 A1) —
        until the winner's beat has returned; then it must re-read under
        ROWS(ep), see the winner's awaiting_human episode and skip. Door 4659
        A2's construction: the σ is "trust the nomination, skip the re-read
        under ROWS(ep)" — the loser then prepares or claims and meets
        `eh_entry_authority` (phase not queued), which §3.4 files as
        `held.drift`; so the witness asserts held == {drift: 0, cap: 0} as
        well as failures == [] → asserts on FAILURES and HELD.
        First RED on B: "one receipt" (0).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        self._discovered(card)
        release, paused = threading.Event(), threading.Event()

        def hold():
            if not release.is_set():
                paused.set()
                release.wait(60)
        loser, winner, results = self._app(before_begin=hold), self._app(), {}
        first = self._thread(results, 'loser', loser, fake)
        self._until(lambda: paused.is_set() or not first.is_alive(), 60, 'the loser paused or finished')
        second = self._thread(results, 'winner', winner, fake)
        second.join(60)
        release.set()
        first.join(60)
        self.assertFalse(first.is_alive() or second.is_alive(), 'bound reached: a worker thread did not finish')
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual(len(receipts), 1, results)
        self.assertTrue(paused.is_set(), 'the race did not happen: the loser never paused, so the two beats ran one after the other and this witness proved nothing')
        self.assertEqual(calls, {'accepted': 1})
        for name in ('winner', 'loser'):
            organ = gh.cutc_organ(results[name])
            self.assertEqual((organ.get('failures'), organ.get('held')), ([], {'drift': 0, 'cap': 0}), (name, results))

    def test_C_W17_contention_before_entry_is_counted_and_keeps_the_queue(self):
        """C-W17 — R8 (plan v2 §3.7), spine_app.

        Failure modes: a 55P03 lock timeout before entry is raised as an
        organ error, retried in a loop, or leaves a half-written intent.
        Another connection holds `LOCK TABLE spine.emergency_handoff_heads IN
        ROW EXCLUSIVE MODE` across one beat, so B's PRE(t) SHARE lock times
        out at 250 ms: contention == 1, no organ error, zero calls, no
        attempt (B rolled back whole), the episode still queued. After the
        release, the next beat dispatches. 57014 has no honest construction
        (the same handler branch; plan v2 R8).
        σ: treat 55P03 as fatal (raise) → asserts on ERRORS.
        First RED on B: `contention == 1` (the organ is absent; reads None).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        self._discovered(card)
        app = self._app()
        from packages.spine.worker import beat
        holder = psycopg.connect(db_util.DSN)  # not autocommit: the lock lasts until rollback
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
        holder.execute('LOCK TABLE spine.emergency_handoff_heads IN ROW EXCLUSIVE MODE')
        try:
            held = beat(app, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w17')
        finally:
            holder.rollback()
        self.assertEqual(gh.cutc_organ(held).get('contention'), 1, held)
        self.assertNotIn('emergency_handoff', held['errors'])
        self.assertEqual((gh.cutc_store(path, db_util.TENANT), gh.cutc_attempts(self, card)), (([], {}), []))
        self.assertEqual(gh.cutc_episode(self, card)['phase'], 'queued')
        free = beat(app, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-w17')
        self.assertEqual(len(gh.cutc_store(path, db_util.TENANT)[0]), 1, free)


class GovernedHandoffCutCAuthorityChange(unittest.TestCase):
    """PR-117 Cut C, family 6: C-W16 (a, b, c) and C-W27 — authority moving
    between B's acknowledged intent and the fence (plan v2 §3.4, §3.5, §4, B1).

    The change is made by `cutc_barrier`, which runs it inside the
    performer's one C.1 call of B's `load_authority`, through the real route
    or real writer where one exists (revoke, replace, `set_freeze`) and as an
    owner-labelled fixture row where none does (a newer graph release, a
    disabled operator, a cap value: no producer exists in `packages/`).
    Owner DSN. Global switches this class throws (the global freeze, the cap
    value) are restored by cleanups whatever the outcome; a campus freeze is
    lifted by a cleanup too, when one was thrown.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)
        self.side = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.side.close)

    _second_tenant = gh.CutBHelpers._second_tenant

    def _ready(self, tenant):
        with gh.cutc_on(self, tenant):
            artifact = gh.cutc_ratify(self)
            _, card = gh.cutc_card(self)
            path, fake = gh.cutc_fake(self)
        return SimpleNamespace(tenant=tenant, artifact=artifact, card=card, path=path, fake=fake)

    def _states(self, card):
        return [(a['outbox']['state'], a['outbox']['lease_generation']) for a in gh.cutc_attempts(self, card)]

    def _freeze(self, tenant, reason, frozen=True):
        from packages.spine.notify.freeze import set_freeze
        set_freeze(self.side, actor_ref='dean-rivera', reason=reason, frozen=frozen, tenant_id=tenant)

    def _campus_frozen(self, tenant):
        row = self.side.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s', (tenant,)).fetchone()
        return bool(row and row[0])

    def _lift_campus(self, tenant):
        if self._campus_frozen(tenant):
            self._freeze(tenant, 'End the fictional campus freeze.', frozen=False)

    def _lift_global(self):
        frozen = self.side.execute("SELECT value->'frozen' FROM spine.send_policy "
                                   "WHERE policy_key='global_send_freeze'").fetchone()[0]
        if frozen is True:
            self._freeze(None, 'End the fictional global freeze.', frozen=False)

    def test_C_W16a_invalid_authority_between_intent_and_fence_calls_nothing_then_cancels(self):
        """C-W16, invalid set — R5a (plan v2 §5; B1).

        Failure modes: authority becomes invalid after B committed the claim
        and before the fence — the performer calls anyway, manualizes with a
        wrong reason, or later settles the claimed row back to `pending`
        where the guard admits only `cancelled`. Four campuses, one change
        each, made at C.1: revocation (route), replacement (route,
        `replaces_artifact_id`), a newer graph release (owner-labelled
        fixture rows), the ratifier-owner disabled (owner-labelled UPDATE).
        Expected: zero calls; `manual_required` with the exact
        `eh_invalid_reason` (artifact_revoked, artifact_revoked,
        release_changed, owner_unavailable); in the same beat the claimed
        row becomes `reconcile` with the episode's `recovery_pending` true —
        an earlier possible entry is owed its recovery, never left a live
        claim (PR-117 (4); contract §4's `cancelled` row: "if an earlier
        possible entry exists it must be reconcile instead"; 0127's
        `zz_eh_episode_mirrors` claimed arm, maker 4664's `7c622f8c`); after
        the lease, D's lookup `not_seen` settles it `cancelled` (the guard
        admits `cancelled` when `eh_invalid_reason` is non-null),
        failures == [] — TRANSITION-CORRECTION U6/S4c's proof order,
        `manual_required` then `recovery_completed` (not asserted here).
        σ: settle `pending` regardless of `eh_invalid_reason` (the outbox
        guard refuses) → asserts on FAILURES and STATE.
        Role: owner DSN. Stepped over: one 10-s lease, shared by all four.
        First RED on B: "B's claimed row is `reconcile` after the beat" (none), revocation case.
        """
        side = self.side

        def release(x):
            ref = 'fictional-graph-' + uuid4().hex[:12]
            side.execute("INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
                         "SELECT %s,'graph','fictional-graph-fixture',max(ratified_at)+1,%s "
                         "FROM spine.releases WHERE kind='graph'",
                         (ref, 'Owner-labelled Cut C fixture: a newer fictional graph release.'))
            side.execute('INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
                         'SELECT tenant_id,%s,ontology_release,compiled_from FROM spine.graph_releases '
                         'WHERE tenant_id=%s ORDER BY release_id LIMIT 1', (ref, x.tenant))
        specs = [(lambda x: gh.cutc_revoke(self, x.artifact['artifact_id']), 'artifact_revoked'),
                 (lambda x: gh.cutc_ratify(self, fold=False), 'artifact_revoked'),
                 (release, 'release_changed'),
                 (lambda x: side.execute("UPDATE spine.operators SET active=false WHERE tenant_id=%s "
                                         "AND handle='dean-rivera'", (x.tenant,)), 'owner_unavailable')]
        campuses = []
        for index, (act, reason) in enumerate(specs):
            x = self._ready(db_util.TENANT if index == 0 else self._second_tenant())
            x.reason = reason
            with gh.cutc_on(self, x.tenant), cutc_barrier(lambda x=x, act=act: act(x)):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                self.assertEqual(self._states(x.card), [('reconcile', 1)], out)
                episode = gh.cutc_episode(self, x.card)
                self.assertEqual((episode['phase'], episode['manual_reason']), ('manual_required', reason), out)
                self.assertTrue(episode['recovery_pending'], out)
                self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))
            campuses.append(x)
        gh.cutc_leases_expired(self, [x.tenant for x in campuses], self.side)
        for x in campuses:
            with gh.cutc_on(self, x.tenant), self.subTest(reason=x.reason, campus=x.tenant):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                self.assertEqual((self._states(x.card), gh.cutc_organ(out).get('failures')),
                                 ([('cancelled', 1)], []), out)
                self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))

    def test_C_W16b_drift_between_intent_and_fence_settles_pending_holds_then_reclaims(self):
        """C-W16, drift set — R5b (plan v2 §5; B1; Contract "Epoch drift before entry").

        Failure modes: drift — a campus freeze (its FIRST tenant_send_freeze
        INSERT), a global freeze, a cap change — after B's claim is called
        anyway (`load_authority` reads no freeze), manualized (freeze and cap
        are not reasons), or settled `cancelled`; a held episode never
        resumes, or resumes at the old generation or permit. Three campuses,
        one change each at C.1; the global freeze LAST, because it holds
        every campus's next B. Expected: zero calls; after the lease, D's
        lookup `not_seen` settles `pending` at g=1 with
        recovery_completed{not_seen}, the episode `queued` with no reason;
        while a freeze stands, B is held (held.drift ≥ 1, zero calls); once
        it lifts, `lease_reclaimed` at g=2 and one receipt entered at
        lease_generation 2. The cap campus reclaims at g=2 in its first beat
        after the lease (the global freeze lifted first, so it is not held).
        σ: skip `eh_validate_entry` — the freeze campus calls, because
        `load_authority` reads no freeze → asserts on STATE.
        Role: owner DSN. Stepped over: one 10-s lease, shared by all three.
        First RED on B: "a claimed row exists after B" (none), campus-freeze case.
        """
        side = self.side

        def cap_change(x):
            value = side.execute("SELECT value FROM spine.send_policy WHERE policy_key='blast_radius_cap'").fetchone()[0]
            self.addCleanup(side.execute, "UPDATE spine.send_policy SET value=%s WHERE policy_key='blast_radius_cap'",
                            (json.dumps(value),))
            side.execute("UPDATE spine.send_policy SET value=%s WHERE policy_key='blast_radius_cap'",
                         (json.dumps({**value, 'cap': value['cap'] + 1}),))
        campus, cap, whole = self._ready(db_util.TENANT), self._ready(self._second_tenant()), self._ready(self._second_tenant())
        self.addCleanup(self._lift_global)
        self.addCleanup(self._lift_campus, campus.tenant)
        acts = ((campus, lambda: self._freeze(campus.tenant, 'Fictional campus freeze between intent and fence.')),
                (cap, lambda: cap_change(cap)),
                (whole, lambda: self._freeze(None, 'Fictional global freeze between intent and fence.')))
        for x, act in acts:
            with gh.cutc_on(self, x.tenant), cutc_barrier(act):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                self.assertEqual(self._states(x.card), [('claimed', 1)], out)
                self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))
        gh.cutc_leases_expired(self, [campus.tenant, cap.tenant, whole.tenant], self.side)
        for x in (campus, whole):
            with gh.cutc_on(self, x.tenant), self.subTest(held=x.tenant):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                self.assertEqual([(a['outbox']['state'], a['outbox']['lease_generation'], a['outbox']['settled_generation'])
                                  for a in gh.cutc_attempts(self, x.card)], [('pending', 1, 1)], out)
                episode = gh.cutc_episode(self, x.card)
                self.assertEqual((episode['phase'], episode['manual_reason']), ('queued', None))
                self.assertEqual([f['data'] for f in gh.cutc_facts(self, x.card) if f['operation'] == 'recovery_completed'],
                                 [{'outcome': 'not_seen'}])
                self.assertGreaterEqual(gh.cutc_organ(out).get('held', {}).get('drift', 0), 1)
                self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))
        self._lift_global()
        self._lift_campus(campus.tenant)
        for x in (cap, campus, whole):
            with gh.cutc_on(self, x.tenant), self.subTest(resumed=x.tenant):
                out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16')
                receipts, calls = gh.cutc_store(x.path, x.tenant)
                self.assertEqual(([r['entry']['lease_generation'] for r in receipts], calls), ([2], {'accepted': 1}), out)
                self.assertIn('lease_reclaimed', gh.cutc_operations(self, x.card))

    def test_C_W16c_a_first_campus_freeze_during_a_live_fence_waits_and_keeps_the_receipt(self):
        """C-W16, the opposite order — R6 (plan v2 §5).

        Failure modes: a campus freeze's first INSERT slips between the
        fence's authority check and its call, or the receipt of an entry the
        fence already made is dropped because a freeze landed after it. During
        the real `accept` (a wrapper on this fake instance; its type is
        unchanged) another connection runs `set_freeze` for the campus's
        first freeze row; its INSERT needs ROW EXCLUSIVE on
        `tenant_send_freeze`, where the fence holds SHARE, so it waits — seen
        in `pg_locks` before the real call proceeds. Expected: the receipt is
        recorded (not claimed zero), the freeze commits after the fence, and
        a later start is held (held.drift ≥ 1, no new call).
        σ: commit the fence after `eh_validate_entry` and call `accept`
        outside it (the plan's C-W14 σ): no lock is held during the call, so
        the freeze does not wait → asserts on STATE (the `pg_locks` wait).
        The plan's C-W16 row names no σ of this order's own; this is mine.
        Role: owner DSN. No lease wait.
        First RED on B: "receipts = 1" (0).
        """
        x = self._ready(db_util.TENANT)
        self.addCleanup(self._lift_campus, x.tenant)
        watch = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(watch.close)
        pid, seen, real_accept = self.side.info.backend_pid, {}, x.fake.accept

        def accept(request, *, entry):
            seen['thread'] = threading.Thread(target=self._freeze, args=(
                x.tenant, 'Fictional first campus freeze during a live fence.'))
            seen['thread'].start()
            deadline = time.monotonic() + 60  # it only ends a hang
            while not seen.get('waited') and seen['thread'].is_alive() and time.monotonic() < deadline:
                seen['waited'] = watch.execute('SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=%s AND NOT granted)',
                                               (pid,)).fetchone()[0]
                time.sleep(0.02)
            return real_accept(request, entry=entry)
        x.fake.accept = accept
        out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16c')
        if 'thread' in seen:
            seen['thread'].join(120)
        receipts, calls = gh.cutc_store(x.path, x.tenant)
        self.assertEqual(len(receipts), 1, out)
        self.assertEqual((seen.get('waited'), seen['thread'].is_alive(), self._campus_frozen(x.tenant)), (True, False, True))
        self.assertEqual([(a['status'], a['outcome']) for a in gh.cutc_attempts(self, x.card)], [('observed', 'accepted')])
        _, later = gh.cutc_card(self)
        held = gh.cutc_beat(self, x.fake, 'fictional-cutc-w16c')
        self.assertGreaterEqual(gh.cutc_organ(held).get('held', {}).get('drift', 0), 1, held)
        self.assertEqual((gh.cutc_store(x.path, x.tenant)[1], gh.cutc_attempts(self, later)), ({'accepted': 1}, []))

    def test_C_W27_invalid_authority_after_discovery_cancels_the_pending_intent(self):
        """C-W27 — Contract §4's `pending` rail through the worker; `zz_eh_episode_mirrors`.

        Failure modes: a pending intent (never entered) survives invalid
        authority and is later dispatched, or the episode is manualized with
        a reason the guard does not compute. B's design never leaves a
        never-claimed `pending` row, so the row is made to persist under
        drift: C-W16b's campus-freeze schedule up to "`pending` at g=1,
        held.drift". Then revocation through the route, then one beat →
        pass 2a manualizes `artifact_revoked`; the mirror cancels the
        pending row; zero calls; failures == []. The freeze is lifted by a
        cleanup at the end.
        σ: manualize without reading `eh_invalid_reason` (e.g. write
        artifact_missing; the guard refuses) → asserts on FAILURES and STATE.
        v1's σ (skip the pass-2a arm) is masked by §3.4's fallback
        manualization after a refused B, so it is not used.
        Role: owner DSN. Stepped over: one 10-s lease.
        First RED on B: "a claimed row exists after B" (none).
        """
        x = self._ready(db_util.TENANT)
        self.addCleanup(self._lift_campus, x.tenant)
        with cutc_barrier(lambda: self._freeze(x.tenant, 'Fictional campus freeze holding a pending intent.')):
            first = gh.cutc_beat(self, x.fake, 'fictional-cutc-w27')
        self.assertEqual(self._states(x.card), [('claimed', 1)], first)
        gh.cutc_leases_expired(self, None, self.side)
        held = gh.cutc_beat(self, x.fake, 'fictional-cutc-w27')
        self.assertEqual(self._states(x.card), [('pending', 1)], held)
        self.assertGreaterEqual(gh.cutc_organ(held).get('held', {}).get('drift', 0), 1)
        gh.cutc_revoke(self, x.artifact['artifact_id'])
        out = gh.cutc_beat(self, x.fake, 'fictional-cutc-w27')
        episode = gh.cutc_episode(self, x.card)
        self.assertEqual((episode['phase'], episode['manual_reason'], self._states(x.card), gh.cutc_organ(out).get('failures')),
                         ('manual_required', 'artifact_revoked', [('cancelled', 1)], []), out)
        self.assertEqual(gh.cutc_store(x.path, x.tenant), ([], {}))


class GovernedHandoffCutCCap(unittest.TestCase):
    """PR-117 Cut C, family 8: C-W21 (a, b, c) and C-W22's explicit acceptance.

    The start cap (`eh_budget`: fewer than 10 permits reserved in the last
    70 s per campus). Owner DSN; the two workers of C-W21(c) connect with
    the worker's own `_connect`. The 70-s horizon of C-W22 is
    `acceptance_…`, outside default discovery (PR-97): it is a witness of B's
    `eh_budget`, and its real waits are better spent outside the shard.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _cards(self, n):
        cards = [gh.handoff_web(self)[1] for _ in range(n)]
        gh.handoff_fold(self)
        return cards

    def _permits(self):
        return self.conn.execute('SELECT count(*) FROM spine.emergency_handoff_permits WHERE tenant_id=%s',
                                 (db_util.TENANT,)).fetchone()[0]

    def _started(self, cards):
        return [card for card in cards if gh.cutc_attempts(self, card)]

    def _unpermitted_claims(self):
        return self.conn.execute(
            "SELECT count(*) FROM spine.emergency_handoff_outbox o WHERE o.tenant_id=%s "
            "AND o.state IN ('claimed','observed','reconcile') AND NOT EXISTS(SELECT 1 FROM "
            'spine.emergency_handoff_permits p WHERE p.tenant_id=o.tenant_id AND p.attempt_id=o.attempt_id '
            'AND p.generation=o.lease_generation)', (db_util.TENANT,)).fetchone()[0]

    def test_C_W21a_the_eleventh_start_is_held_oldest_first(self):
        """C-W21(a) — R13 (plan v2 §3.4 holds); Contract §8 family 7 "oldest-first".

        Failure modes: an eleventh start inside the window (a claim or a
        permit past the cap), a refused start counted as a failure or
        refunded, or the wrong episode held. Eleven queued episodes in one
        beat: ten permits and ten receipts; the NEWEST is held — no attempt,
        no claim, no permit, still `queued` — and counted `held.cap`.
        σ: wrap claim+permit in a savepoint and commit what precedes the
        refused step on `eh_budget` (the attempt row survives) → asserts on
        STATE. Role: owner DSN. First RED on B: "10 receipts" (0).
        """
        gh.cutc_ratify(self)
        cards = self._cards(11)
        path, fake = gh.cutc_fake(self)
        out = gh.cutc_beat(self, fake, 'fictional-cutc-w21')
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual(len(receipts), 10, out)
        self.assertEqual((calls, self._permits()), ({'accepted': 10}, 10))
        self.assertEqual((self._started(cards), gh.cutc_organ(out).get('held')), (cards[:10], {'drift': 0, 'cap': 1}))
        self.assertEqual(gh.cutc_episode(self, cards[-1])['phase'], 'queued')

    def test_C_W21b_nine_reserved_then_two_more_start_exactly_one(self):
        """C-W21(b) — R13, Contract §8 family 7's "9" of "9/10/11".

        Failure modes: the cap counted per beat rather than over the window,
        or off by one at its boundary. Nine starts in one beat; then two more
        episodes inside the same 70 s: exactly one starts (the tenth permit),
        the other is held with no attempt.
        σ: as C-W21(a) → asserts on STATE.
        Role: owner DSN. First RED on B: "9 receipts" after the first beat (0).
        """
        gh.cutc_ratify(self)
        self._cards(9)
        path, fake = gh.cutc_fake(self)
        first = gh.cutc_beat(self, fake, 'fictional-cutc-w21')
        self.assertEqual(len(gh.cutc_store(path, db_util.TENANT)[0]), 9, first)
        more = self._cards(2)
        second = gh.cutc_beat(self, fake, 'fictional-cutc-w21')
        self.assertEqual((len(gh.cutc_store(path, db_util.TENANT)[0]), self._permits()), (10, 10), second)
        self.assertEqual((len(self._started(more)), gh.cutc_organ(second).get('held')), (1, {'drift': 0, 'cap': 1}))

    def test_C_W21c_two_workers_race_for_the_tenth_start_and_one_wins(self):
        """C-W21(c) — R13, Contract §8 family 7's "concurrent workers" at the cap.

        Failure modes: two workers each read nine reservations and both
        start, or a claim commits without its permit. Nine starts, then two
        more episodes, then two workers (the worker's own `_connect`, one
        thread each, released together by a `threading.Barrier`) beat at
        once. `eh_budget` locks the tenant row, so exactly one more permit:
        ten in all, exactly one of the two episodes started, and no claimed,
        reconcile or observed row lacks the permit of its generation. The
        plan's "wrapper pause" is not used (door 4659 A1: any pause inside a
        performer transaction deadlocks against `_mark_beat`, and a pause
        before BEGIN would serialize the two and race nothing).
        σ: as C-W21(a) → asserts on STATE.
        Role: owner DSN. First RED on B: "9 receipts" after the first beat (0).
        """
        from packages.spine.worker import _connect, beat
        gh.cutc_ratify(self)
        self._cards(9)
        path, fake = gh.cutc_fake(self)
        first = gh.cutc_beat(self, fake, 'fictional-cutc-w21')
        self.assertEqual(len(gh.cutc_store(path, db_util.TENANT)[0]), 9, first)
        more = self._cards(2)
        start, results, threads = threading.Barrier(2), {}, []
        for name in ('left', 'right'):
            conn = _connect(db_util.DSN, db_util.TENANT)
            self.addCleanup(conn.close)
            gh.cutc_patient(conn)  # each waits for the other's locks to the end: a stalled worker is no contention

            def run(name=name, conn=conn):
                try:
                    start.wait(30)
                    results[name] = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-cutc-' + name)
                except Exception as exc:  # asserted below, never swallowed
                    results[name] = {'raised': f'{type(exc).__name__}: {exc}'}
            threads.append(threading.Thread(target=run, name='fictional-cutc-' + name))
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(60)
        self.assertFalse(any(t.is_alive() for t in threads), 'bound reached: a worker thread did not finish in 60 s')
        self.assertEqual((len(gh.cutc_store(path, db_util.TENANT)[0]), self._permits()), (10, 10), results)
        self.assertEqual((len(self._started(more)), self._unpermitted_claims()), (1, 0), results)

    def test_C_W22_the_seventy_second_horizon_on_a_held_clock(self):
        """C-W22's facts at the horizon's edge, in the suite: the database's
        clock is held (`held_clock`), and placed. Eleven episodes, ten start.
        One microsecond before the earliest reservation is 70 s old a beat
        still holds the eleventh, records its missed first deadline and pages
        it; at 70 s exactly it starts, and its governed contact says
        `first_deadline_met` false. The acceptance below is the same over
        real time.
        σ: `interval '70 seconds'` → `'60 seconds'` in `eh_budget`, or `>`
        → `>=` there → RED on STATE."""
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))
        gh.cutc_ratify(self)
        cards = self._cards(11)
        path, fake = gh.cutc_fake(self)
        held_clock.hold(self, self.conn)
        first = gh.cutc_beat(self, fake, 'fictional-cutc-w22')
        self.assertEqual(len(gh.cutc_store(path, db_util.TENANT)[0]), 10, first)
        held = cards[-1]
        horizon = self.conn.execute("SELECT min(reserved_at)+interval '70 seconds' FROM "
                                    'spine.emergency_handoff_permits WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0]
        held_clock.move_to(horizon - timedelta(microseconds=1), self.conn)
        probe = gh.cutc_beat(self, fake, 'fictional-cutc-w22')
        episode = gh.cutc_episode(self, held)
        self.assertEqual((gh.cutc_attempts(self, held), episode['phase']), ([], 'queued'), probe)
        self.assertIsNotNone(episode['first_deadline_missed_at'])
        self.assertIn(episode['episode_id'], [p['subject_id'] for p in gh.cutc_pages(self)])
        held_clock.move_to(horizon, self.conn)
        late = gh.cutc_beat(self, fake, 'fictional-cutc-w22')
        self.assertEqual([g['first_deadline_met'] for g in gh.cutc_governed(self, held)], [False], late)

    def acceptance_C_W22_the_seventy_second_horizon_retains_a_cap_missed_deadline(self):
        """C-W22 — explicit acceptance (PR-97): R13 over real time; Contract §8
        family 6 "after first deadline" and family 7 "cap-induced missed
        deadline retained".

        A witness of B's code (`eh_budget`, the deadline guards) run through
        the worker. Failure modes: the horizon is 60 s where the contract
        promises 70; a held episode's missed first deadline is not recorded
        or paged; its eventual contact claims it met the deadline. Eleven
        episodes, ten start, the newest is held. In the window after every
        reservation is more than 60 s old but the earliest is less than 70 s
        old, a beat still holds it — and records its missed deadline and
        pages it (an on-call contact is configured); once the earliest
        reservation is 70 s old, it starts, and its governed contact fact
        says `first_deadline_met` false.
        σ (B code, in a scratch worktree, once the performer exists):
        `interval '70 seconds'` → `'60 seconds'` in `eh_budget` → asserts on
        STATE (the held episode starts inside the window).
        Role: owner DSN. Real wait: ~72 s.
        First assertion on B: "10 receipts" (0) — setup-shaped: on B the
        schedule needs the performer, so this RED is not the witness's own.
        """
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))
        gh.cutc_ratify(self)
        cards = self._cards(11)
        path, fake = gh.cutc_fake(self)
        first = gh.cutc_beat(self, fake, 'fictional-cutc-w22')
        self.assertEqual(len(gh.cutc_store(path, db_util.TENANT)[0]), 10, first)
        held = cards[-1]
        span = self.conn.execute("SELECT extract(epoch FROM max(reserved_at)-min(reserved_at)) FROM "
                                 'spine.emergency_handoff_permits WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0]
        self.assertLess(float(span), 8.0, 'the ten reservations must fall within 8 s for the 60-70 s window to exist')
        window = ("SELECT clock_timestamp()>=max(reserved_at)+interval '61 seconds' FROM "
                  'spine.emergency_handoff_permits WHERE tenant_id=%s')
        gh.cutc_until(self, window, (db_util.TENANT,), 90, 'every reservation older than 61 s')
        probe = gh.cutc_beat(self, fake, 'fictional-cutc-w22')
        inside = self.conn.execute("SELECT clock_timestamp()<min(reserved_at)+interval '70 seconds' FROM "
                                   'spine.emergency_handoff_permits WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0]
        self.assertIs(inside, True, 'the probe beat left the 60-70 s window; the witness measured nothing')
        episode = gh.cutc_episode(self, held)
        self.assertEqual((gh.cutc_attempts(self, held), episode['phase']), ([], 'queued'), probe)
        self.assertIsNotNone(episode['first_deadline_missed_at'])
        self.assertIn(episode['episode_id'], [p['subject_id'] for p in gh.cutc_pages(self)])
        gh.cutc_until(self, "SELECT clock_timestamp()>=min(reserved_at)+interval '70 seconds' FROM "
                      'spine.emergency_handoff_permits WHERE tenant_id=%s', (db_util.TENANT,), 30,
                      'the earliest reservation 70 s old')
        late = gh.cutc_beat(self, fake, 'fictional-cutc-w22')
        governed = gh.cutc_governed(self, held)
        self.assertEqual([g['first_deadline_met'] for g in governed], [False], late)


class GovernedHandoffCutCConfirmation(unittest.TestCase):
    """PR-117 Cut C, family 9: C-W23 (a, b with d, c) — the human's
    confirmation racing dispatch (plan v2 §4 "Human confirmation", B2; R7).

    Confirmation is always the incumbent route (`POST /api/console/cards/
    {card}/handoff-confirmed` → `release.confirm_handoff`), whose staging row
    fires B's SQL mirror. C-W23(e) is not here: it has no σ of its own (door
    4659 A8) and rides in C-W2's waits, disclosed there. Owner DSN.
    """
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def test_C_W23a_a_confirmation_during_the_fence_waits_and_keeps_the_history(self):
        """C-W23(a) — R7, fence first: a schedule over B/incumbent code.

        Failure modes: a confirmation lands inside the fence's window and
        either erases the entry the fence is recording or lets a later
        contact start. During the real `accept` (a wrapper on this fake
        instance) a second, logged-in client posts the confirmation; its
        `UPDATE spine.cards` waits on the fence's card lock — seen in
        `pg_stat_activity` before the real call proceeds. Expected: the
        receipt is recorded, the confirmation then succeeds (200), the
        attempt keeps its `observed` history, the episode is
        `human_confirmed` with P false, and a later beat starts nothing.
        σ (performer code; its RED is owed once the performer exists, in a
        scratch worktree): commit the fence after `eh_validate_entry` and
        call `accept` outside it — the confirmation stops waiting → STATE.
        On B it is RED only because the performer is absent.
        Role: owner DSN. First RED on B: "receipts = 1" (0).
        """
        from fastapi.testclient import TestClient
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        confirmer = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(confirmer.close)
        login = confirmer.post('/api/console/session/login', json={'handle': 'dean-rivera', 'password': 'meridian-sandbox'})
        self.assertEqual(login.status_code, 200, login.text)
        watch = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(watch.close)
        seen, real_accept = {}, fake.accept

        def confirm():
            seen['response'] = confirmer.post('/api/console/cards/' + card + '/handoff-confirmed', json=gh.CUTC_CONFIRM)

        def accept(request, *, entry):
            seen['thread'] = threading.Thread(target=confirm)
            seen['thread'].start()
            deadline = time.monotonic() + 60  # it only ends a hang
            while not seen.get('waited') and seen['thread'].is_alive() and time.monotonic() < deadline:
                seen['waited'] = watch.execute(
                    "SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE wait_event_type='Lock' AND query LIKE %s)",
                    ("%spine.cards SET overlay = 'handoff_confirmed'%",)).fetchone()[0]
                time.sleep(0.02)
            return real_accept(request, entry=entry)
        fake.accept = accept
        out = gh.cutc_beat(self, fake, 'fictional-cutc-w23a')
        if 'thread' in seen:
            seen['thread'].join(120)
        receipts, calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual(len(receipts), 1, out)
        self.assertEqual((seen.get('waited'), seen['thread'].is_alive(), seen['response'].status_code), (True, False, 200))
        self.assertEqual([(a['status'], a['outcome'], a['outbox']['state']) for a in gh.cutc_attempts(self, card)],
                         [('observed', 'accepted', 'observed')])
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['recovery_pending']), ('human_confirmed', False))
        again = gh.cutc_beat(self, fake, 'fictional-cutc-w23a')
        self.assertEqual((gh.cutc_store(path, db_util.TENANT)[1], len(gh.cutc_attempts(self, card))), ({'accepted': 1}, 1), again)

    def test_C_W23b_a_confirmation_between_intent_and_fence_reconciles_then_cancels(self):
        """C-W23(b) and (d) — R7, confirmation between B and C (B2).

        Failure modes: (b) a confirmation after B's claim and before the fence
        is overridden by the fence (it calls), or the claimed row is
        cancelled although it may have been entered; (d) the reconciliation
        obligation it leaves is never discharged. `cutc_barrier` posts the
        confirmation at C.1: B's SQL mirror makes the episode
        `human_confirmed` with P true and the `claimed` row `reconcile`; the
        fence refuses (C.2's re-read first; door 4659 A9) — zero calls. After
        the lease, D's lookup `not_seen` settles `cancelled`,
        recovery_completed{not_seen}, P false, failures == [].
        σ for (d): D skips `human_confirmed` episodes → asserts on STATE (P
        never closes). (b) is a schedule over B's mirror; its σ (remove the
        mirror's `claimed → reconcile` arm in 0127) needs the performer to
        reach this point, so its RED is owed, not measured here.
        Role: owner DSN. Stepped over: one 10-s lease.
        First RED on B: "outbox `reconcile`" (no row).
        """
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        responses = []
        with cutc_barrier(lambda: responses.append(gh.cutc_post(self, '/cards/' + card + '/handoff-confirmed', gh.CUTC_CONFIRM))):
            first = gh.cutc_beat(self, fake, 'fictional-cutc-w23b')
        self.assertEqual([a['outbox']['state'] for a in gh.cutc_attempts(self, card)], ['reconcile'], first)
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['recovery_pending'], [r.status_code for r in responses]),
                         ('human_confirmed', True, [200]))
        self.assertEqual(gh.cutc_store(path, db_util.TENANT), ([], {}))
        gh.cutc_leases_expired(self)
        second = gh.cutc_beat(self, fake, 'fictional-cutc-w23b')
        self.assertEqual(([a['outbox']['state'] for a in gh.cutc_attempts(self, card)],
                          gh.cutc_episode(self, card)['recovery_pending'], gh.cutc_organ(second).get('failures')),
                         (['cancelled'], False, []), second)
        self.assertEqual([f['data'] for f in gh.cutc_facts(self, card) if f['operation'] == 'recovery_completed'],
                         [{'outcome': 'not_seen'}])
        self.assertEqual(gh.cutc_store(path, db_util.TENANT), ([], {}))

    def test_C_W23c_a_nested_confirmation_that_rolls_back_leaves_the_episode(self):
        """C-W23(c) — R7's third schedule: a witness of incumbent code, GREEN on B by construction.

        Failure mode: `confirm_handoff` called inside a caller's transaction
        commits on its own, so a confirmation the caller rolled back still
        releases the episode. The episode is B's typed store discovery (a
        fixture, not the worker's act); `confirm_handoff` runs inside an
        outer `conn.transaction()` that raises; inside, B's mirror has made
        the episode `human_confirmed`; afterwards the episode, its facts, the
        card's overlay and the staging rows are exactly as before.
        σ (incumbent `release.py`, measured in a scratch copy): make
        `confirm_handoff` commit on its own connection → asserts on STATE.
        Role: owner DSN. No performer involved; no RED on B (disclosed).
        """
        from packages.spine.triage.release import confirm_handoff
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)',
                              (db_util.TENANT, card))
        before = (gh.cutc_episode(self, card), gh.cutc_facts(self, card))

        class Undo(Exception):
            pass
        with self.assertRaises(Undo):
            with self.conn.transaction():
                confirm_handoff(self.conn, tenant_id=db_util.TENANT, card_id=card, actor_ref='dean-rivera',
                                reason='Fictional named human completed the handoff.')
                self.assertEqual(gh.cutc_episode(self, card)['phase'], 'human_confirmed')
                raise Undo
        self.assertEqual((gh.cutc_episode(self, card), gh.cutc_facts(self, card)), before)
        self.assertEqual(self.conn.execute(
            "SELECT overlay,(SELECT count(*) FROM spine.event_staging s WHERE s.tenant_id=c.tenant_id AND s.card_id=c.card_id "
            "AND s.literal='redirect.handoff_confirmed') FROM spine.cards c WHERE c.tenant_id=%s AND c.card_id=%s",
            (db_util.TENANT, card)).fetchone(), ('contact_attempted', 0))
