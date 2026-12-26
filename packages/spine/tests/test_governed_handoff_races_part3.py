"""Governed handoff Cut C cadence & driven-path race tests (part 3 of 3).

Split from `test_governed_handoff_races.py` to keep each DB test module
balanced under ~120s. Shared apparatus lives in
`governed_handoff_races_common.py`.
"""
import dataclasses
import importlib
import json
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import governed_handoff_common as gh
from packages.spine.tests.governed_handoff_races_common import (
    CutCCursor,
    CutCLiveAckLoss,
    PerformerCureHelpers,
)


class GovernedHandoffCutCPerformerCureCadence(unittest.TestCase):
    """PR-142 cadence restoration witnesses split from `GovernedHandoffCutCPerformerCure`
    (AM2-W1: 60-s cadence; AM2-W4: 10-s lease reconciliation)."""
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    _oncall = PerformerCureHelpers._oncall
    _probe = PerformerCureHelpers._probe

    def test_AM2_W1_a_refused_contact_then_a_seamless_advance_resumes_at_the_current_contact_on_a_new_store(self):
        """AM2-W1 — E-19 end to end (PR-138; plan v2 §5.1), in place of E-W6.

        Failure modes: FM-1 — after a refused contact 0, an advance and a
        no-seam manualization at index 1 with no attempt there, the seam's
        return leaves the ladder parked: never contacted again, never
        exhausted, no further page. FM-8 — the seam returns on a NEW store
        identity, and a nomination that matches an older attempt's store
        excludes the episode. FM-2 (the probe) — the store admits
        `awaiting_human` at an index with no attempt.
        Construction: E-W6's — a two-contact authority whose first contact
        the fake refuses, an on-call row; a beat on the first store →
        refused at 0; after entry_at + 60 s (stepped), a beat with no seam
        → advanced, then manual `adapter_missing` at 1, one page. That half
        holds before the amendment too: the ladder is stopped and a human is
        paged. Then a probe asking `awaiting_human`, a SECOND store with a
        fresh identity, and one beat on it.
        Surface: the organ's `restored`; the staged `seam_restored` facts as
        (data, attempt_id); the route read `GET /api/console/cards/{card_id}/
        emergency-handoff`; the attempts' `expected_store_uuid` through
        `gh.cutc_attempts` (the route does not expose it); each store's calls
        (`gh.cutc_store(path1, db_util.TENANT)[1]`, `…(path2, …)[1]`);
        `spine.pages`; the probe, asserted LAST.
        What E-W6 held is kept: the three assertions before the seam returns
        are its own, and a parking at `awaiting_human` is refused end to end
        (σ2 below: asked for, the store refuses it) and by the probe.
        σ1 (0127's `seam_restored` read back to the latest attempt) → RED at
        "restored 1": the organ asks queued, the store requires
        awaiting_human. σ2 (`_restore`'s read back to the latest attempt) →
        RED there: the organ asks awaiting_human, the store requires queued.
        σ3 (`_RESTORABLE`'s read alone back to the latest attempt) → RED
        there: index 0's store is the first store's, so the store filter
        excludes the episode. σ4 (0127's no-attempt arm without its
        `NEW.phase<>'queued'` refusal) → RED only at the probe.
        First RED on 8e9a12da: "restored 1" (restored 0; the episode still
        manual_required/adapter_missing at 1, one page)."""
        gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))
        _, card = gh.cutc_card(self)
        self._oncall()
        path1, fake1 = gh.cutc_fake(self, refused=(gh.CUTC_DESK['contact_ref'],))
        first = gh.cutc_beat(self, fake1, 'fictional-am2-w1')
        attempts = gh.cutc_attempts(self, card)
        self.assertEqual([(a['contact_index'], a['status'], a['outcome']) for a in attempts],
                         [(0, 'observed', 'refused')], first)
        gh.cutc_after_entry(self, attempts[0]['attempt_id'])
        seamless = gh.cutc_beat(self, None, 'fictional-am2-w1')
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['contact_index'],
                          len(gh.cutc_attempts(self, card))), ('manual_required', 'adapter_missing', 1, 1), seamless)
        self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [episode['episode_id']])
        probe = self._probe("UPDATE spine.emergency_handoffs SET phase='awaiting_human',manual_reason=NULL "
                            'WHERE tenant_id=%s AND episode_id=%s', (db_util.TENANT, episode['episode_id']))
        path2, fake2 = gh.cutc_fake(self)
        back = gh.cutc_beat(self, fake2, 'fictional-am2-w1')
        self.assertEqual(gh.cutc_organ(back).get('restored'), 1,
                         (gh.cutc_organ(back), gh.cutc_episode(self, card), gh.cutc_pages(self)))
        self.assertEqual([(f['data'], f['attempt_id']) for f in gh.cutc_facts(self, card)
                          if f['operation'] == 'seam_restored'],
                         [({'from_reason': 'adapter_missing', 'restored_phase': 'queued', 'resolution': 'no_intent'},
                           None)])
        gh.handoff_login(self)
        read = self.client.get('/api/console/cards/' + card + '/emergency-handoff').json()['episode']
        self.assertEqual((read['phase'], read['contact_index'], [(a['contact_index'], a['status'], a['outcome'],
                                                                  a['outbox_state']) for a in read['attempts']]),
                         ('awaiting_human', 1, [(0, 'observed', 'refused', 'observed'),
                                                (1, 'observed', 'accepted', 'observed')]))
        self.assertEqual([a['expected_store_uuid'] for a in gh.cutc_attempts(self, card)],
                         [fake1.store_uuid, fake2.store_uuid])
        self.assertEqual((gh.cutc_store(path1, db_util.TENANT)[1], gh.cutc_store(path2, db_util.TENANT)[1]),
                         ({'refused': 1}, {'accepted': 1}))
        self.assertEqual([p['subject_id'] for p in gh.cutc_pages(self)], [episode['episode_id']])
        self.assertEqual(probe, ('23514', 'eh_episode_transition'))

    def test_AM2_W4_a_known_refused_current_attempt_is_restored_to_awaiting_human_on_its_pinned_cadence(self):
        """AM2-W4 — S2's refused-current arm (door 4699's A3 of its first
        report; plan v2 §5.4; door 4678's drive D10).

        Failure mode: FM-7 — a known-refused CURRENT attempt is not restored
        to `awaiting_human` on its pinned cadence, because a rewritten read
        misses an observed attempt.
        Construction: a two-contact authority whose first contact the fake
        refuses; one beat with the fake's class `accept` wrapped, as P-W3
        wraps it: the real accept commits a refused receipt, then the
        wrapper returns `Lookup('unavailable')` (TC U4) → `backend_unavailable`
        with recovery owed; after the stepped lease, one beat with the real
        fake: arm 2 looks up the refusal and closes the recovery, arm 3
        restores.
        Apparatus, not observation: the wrapper forces TC U4's "committed,
        then unavailable". The frozen fake reaches that state only if its own
        COMMIT acknowledgement fails (`handoff_fake.py`'s `except` after its
        COMMIT: "A failed commit acknowledgement does not assert that nothing
        was accepted"), which this campaign has not observed.
        Surface: the staged `seam_restored` facts as (data, attempt_id); the
        organ's `recovered`, `restored` and `failures`; the route read
        `GET /api/console/cards/{card_id}/emergency-handoff`; the episode's
        `next_due_at` against attempt 0's `entry_at`, by SQL; the fake's
        calls.
        GREEN on 8e9a12da BY CONSTRUCTION (there the latest attempt IS the
        current one); its σ is mandatory: 0127's amended `seam_restored` read
        narrowed to unobserved attempts (`… AND x.status<>'observed'`) → the
        store reads none and requires queued, the organ asks awaiting_human,
        the refusal is filed → RED at the first assertion after the lease."""
        from packages.spine.triage.handoff_fake import GovernedHandoffFake, Lookup
        gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self, refused=(gh.CUTC_DESK['contact_ref'],))
        real = GovernedHandoffFake.accept

        def refused_but_unavailable(fake_self, request, *, entry):
            real(fake_self, request, entry=entry)
            return Lookup('unavailable')
        with patch.object(GovernedHandoffFake, 'accept', refused_but_unavailable):
            first = gh.cutc_beat(self, fake, 'fictional-am2-w4')
        attempts = gh.cutc_attempts(self, card)
        self.assertEqual([(x['contact_index'], x['status'], x['actual_result_kind'], x['result_provenance'],
                           x['outbox']['state']) for x in attempts],
                         [(0, 'prepared', 'unavailable', 'accept_result', 'reconcile')], first)
        episode = gh.cutc_episode(self, card)
        self.assertEqual((episode['phase'], episode['manual_reason'], episode['recovery_pending']),
                         ('manual_required', 'backend_unavailable', True))
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'refused': 1})
        gh.cutc_leases_expired(self)
        back = gh.cutc_beat(self, fake, 'fictional-am2-w4')
        organ = gh.cutc_organ(back)
        self.assertEqual([(f['data'], f['attempt_id']) for f in gh.cutc_facts(self, card)
                          if f['operation'] == 'seam_restored'],
                         [({'from_reason': 'backend_unavailable', 'restored_phase': 'awaiting_human',
                            'resolution': 'refused'}, attempts[0]['attempt_id'])], (organ, back['errors']))
        self.assertEqual((organ.get('recovered'), organ.get('restored'), organ.get('failures')), (1, 1, []), back)
        gh.handoff_login(self)
        read = self.client.get('/api/console/cards/' + card + '/emergency-handoff').json()['episode']
        self.assertEqual((read['phase'], read['contact_index'], read['recovery_pending'],
                          [(x['contact_index'], x['status'], x['outcome'], x['outbox_state']) for x in read['attempts']]),
                         ('awaiting_human', 0, False, [(0, 'observed', 'refused', 'observed')]))
        self.assertIs(self.conn.execute(
            "SELECT h.next_due_at=a.entry_at+interval '60 seconds' FROM spine.emergency_handoffs h"
            ' JOIN spine.emergency_handoff_attempts a ON (a.tenant_id,a.episode_id)=(h.tenant_id,h.episode_id)'
            ' WHERE h.tenant_id=%s AND h.card_id=%s AND a.contact_index=0', (db_util.TENANT, card)).fetchone()[0], True)
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'refused': 1})


class GovernedHandoffCutCDrivenPaths(unittest.TestCase):
    """PR-125 (3), door 4678 A4: the performer's paths its drive found to
    behave and no witness held — S1 through the beat (P-W1); TC U1's
    `callback_error` before any receipt (P-W2) and after the fake committed,
    closed by lookup in one commit (P-W3); Decision A5's committed live case
    (P-W4); the fence's capability refusal (P-W5). No-attempt restoration,
    the sixth path A4 names, is the cure's E-W6b. Owner DSN; one fresh
    fictional campus per method (the isolated store fixture)."""
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    _world = PerformerCureHelpers._world

    def _attempts(self, card):
        """(index, status, outcome, cause, provenance, outbox state, lease generation, permits) per attempt."""
        return [(a['contact_index'], a['status'], a['outcome'], a['uncertainty_cause'], a['result_provenance'],
                 a['outbox']['state'], a['outbox']['lease_generation'], len(a['permits']))
                for a in gh.cutc_attempts(self, card)]

    def _progress(self, card):
        """(operation, created_at) per staged progress fact; `created_at` is the
        staging transaction's `now()` (0096), so one value is one transaction."""
        return self.conn.execute(
            "SELECT payload->>'operation',created_at FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s"
            " AND literal='redirect.handoff_progress' ORDER BY staging_seq", (db_util.TENANT, card)).fetchall()

    def test_P_W1_an_earlier_callback_stage_corrects_a_discovery_only_origin_once_through_the_beat(self):
        """P-W1 — TC S1, the once-only origin correction, through the beat
        (door 4678's drive D5; pass 2b, `_record`).

        Failure mode: an episode discovered before its compatible callback
        stage was visible keeps its `discovery_only` fallback — no due time,
        so no first deadline ever — or is corrected more than once.
        Construction: B's Origin test (GovernedHandoffCutBOrigin). A head is
        ratified and folded and a member's web report posted; inside a
        producer transaction, the incumbent member_web callback pair is staged
        with `clock_timestamp()` (capturing `early`) before B's typed discovery
        commits (no stage visible yet: discovery_only, first_due_at null), then
        the producer advances the card overlay and commits. Pass 1 cannot build
        this state (the overlay and the stage commit together), hence the
        fixture act. Two beats, no seam.
        Surface: the organ's `origin_corrected` (R7: "S1 origin corrections
        written") and `failures`; the episode's origin columns; the staged
        progress operations.
        σ: `_record`'s S1 test `earlier < origin` → `earlier > origin` (the
        correction is never written) → RED at "origin_corrected 1".
        As driven on 419912b4; PR-125's R2 moved the pass-5 write that marks
        this manual episode unconfigured_contact, which nothing here reads."""
        gh.handoff_ratify(self)
        gh.handoff_fold(self)
        r = self.client.post('/api/reports', json={'content_text': 'There is a fire near the fictional library'})
        self.assertEqual(r.status_code, 200, r.text)
        report, card = r.json()['report_id'], r.json()['card_id']
        with psycopg.connect(db_util.DSN, autocommit=True) as producer:
            producer.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
            payload = json.dumps({'surface': 'member_web', 'report_ref': report,
                                  '_actor': {'type': 'system_job', 'ref': 'member_web_surface'}})
            with producer.transaction():
                # Genuine uncommitted-stage race: after #3128 switched
                # _seal_deflection to post-lock clock_timestamp(), stage the
                # incumbent member_web callback pair before discovery commits
                # so its clock_timestamp() precedes discovery's origin_at while
                # remaining invisible until producer commits.
                producer.execute(
                    "INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload,created_at)"
                    " VALUES(%s,%s,'redirect.deflection_sealed',%s,clock_timestamp())",
                    (db_util.TENANT, card, payload))
                early = producer.execute(
                    "INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload,created_at)"
                    " VALUES(%s,%s,'redirect.contact_attempted',%s,clock_timestamp())"
                    " RETURNING created_at",
                    (db_util.TENANT, card, payload)).fetchone()[0]
                self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)',
                                  (db_util.TENANT, card))
                producer.execute(
                    "UPDATE spine.cards SET overlay='contact_attempted'"
                    " WHERE tenant_id=%s AND card_id=%s AND overlay='engaged'",
                    (db_util.TENANT, card))
        before = gh.cutc_episode(self, card)
        self.assertEqual((before['origin_basis'], before['first_due_at']), ('discovery_only', None))
        out = gh.cutc_beat(self, None, 'fictional-paths-w1')
        organ, after = gh.cutc_organ(out), gh.cutc_episode(self, card)
        self.assertEqual(organ.get('origin_corrected'), 1, (out['errors'], organ))
        self.assertEqual((after['origin_basis'], after['origin_at'] is not None, after['first_due_at'] is not None),
                         ('callback_stage', True, True), after)
        self.assertEqual((after['origin_basis'], datetime.fromisoformat(after['origin_at']),
                          datetime.fromisoformat(after['first_due_at'])),
                         ('callback_stage', early, early + timedelta(seconds=60)))
        self.assertEqual(gh.cutc_operations(self, card).count('origin_corrected'), 1)
        again = gh.cutc_organ(gh.cutc_beat(self, None, 'fictional-paths-w1'))
        self.assertEqual((again.get('origin_corrected'), again.get('failures')), (0, []))
        self.assertEqual(gh.cutc_operations(self, card).count('origin_corrected'), 1)

    def test_P_W2_an_exception_out_of_accept_before_any_receipt_is_reconciled_and_accepted_once(self):
        """P-W2 — TC U1, "callback throws": an exception escapes `fake.accept`
        itself before the fake wrote anything (door 4678's drive D1).

        Failure mode: the escaped exception is read as a certain rollback —
        the claim stays `claimed` with no execution-uncertainty mark, so
        nothing records that an entry was possible — or it escapes the organ,
        or generation 1 is accepted again. Construction: a ready episode; the
        fake's `accept` raises RuntimeError for the first beat only (patched
        on its class, counted); after the stepped lease, one beat with the
        real fake, whose D looks up not_seen and whose B re-claims at
        generation 2.
        Surface: the organ's `failures` (R7: "and one per `callback_error`")
        and the beat's `errors`; the attempt, its outbox row and permits; the
        episode's recovery_pending; the fake's receipts and calls.
        σ: `_enter`'s `_CallbackError` handler without its
        `_uncertain(conn, t, attempt, "callback_error")` → RED at the attempt
        assertion (claimed, no cause)."""
        from packages.spine.triage.handoff_fake import GovernedHandoffFake
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        calls = []

        def raising(fake_self, request, *, entry):
            calls.append(entry)
            raise RuntimeError('fictional fault inside the callback')
        with patch.object(GovernedHandoffFake, 'accept', raising):
            out = gh.cutc_beat(self, fake, 'fictional-paths-w2')
        episode = gh.cutc_episode(self, card)
        self.assertEqual(len(calls), 1, out)
        self.assertEqual(gh.cutc_organ(out).get('failures'),
                         [{'episode_id': episode['episode_id'], 'error': 'RuntimeError'}], out['errors'])
        self.assertNotIn('emergency_handoff', out['errors'])
        self.assertEqual(self._attempts(card), [(0, 'prepared', None, 'callback_error', None, 'reconcile', 1, 1)])
        self.assertIs(episode['recovery_pending'], True)
        self.assertEqual(gh.cutc_store(path, db_util.TENANT), ([], {}))
        gh.cutc_leases_expired(self)
        later = gh.cutc_beat(self, fake, 'fictional-paths-w2')
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual((len(receipts), store_calls, len(calls)), (1, {'accepted': 1}, 1), later)
        self.assertEqual(receipts[0]['entry']['lease_generation'], 2)

    def test_P_W3_an_exception_after_the_fake_committed_is_closed_by_lookup_in_one_commit(self):
        """P-W3 — TC U1's `callback_error` AFTER the fake committed its
        receipt, then recovery closed by the known outcome in one commit
        (door 4678's drive D9). `_recover`'s comment names the close S5a; by
        TC's rows the pair it writes is S3's — the first known outcome, then
        recovery_completed, in one transaction.
        (PR-133 (2), 2026-09-30: the second 0127 amendment corrected that
        comment to name S3.)

        Failure mode: the known accepted outcome is found but the recovery it
        closes stays open (recovery_pending true, the episode out of pass 4
        for good), or it is closed in a separate commit, or it is found by a
        replayed accept instead of a lookup. Construction: a ready episode;
        the fake's real `accept` runs, then the callback raises (first beat
        only); after the stepped lease, one beat with the real fake.
        Surface: the attempt; the episode's recovery_pending; the staged
        progress operations and their transaction timestamps; the fake's
        calls; the organ's `failures`.
        What "one commit" rests on: the store's deferred check. Migration
        0127's `eh_validate_capture`, run at COMMIT by the deferred constraint
        trigger `zz_eh_exact_transition`, refuses `eh_recovery_consistency`
        whenever `recovery_pending` disagrees with the existence of a
        reconcile row, so with this episode's one attempt the observed
        outcome and the close of its recovery cannot commit apart. So no
        sabotage of the organ alone can redden the timestamp assertion; a
        split goes red earlier (door 4690's d3 split the pair into two
        commits: the first COMMIT was refused and the witness went red at the
        first assertion after the lease; its A3). The equal `created_at`
        values corroborate one transaction by timing only.
        σ: `_recover`'s close (TC's S3 pair) without its `UPDATE … SET
        recovery_pending=false` → RED at the first assertion after the lease
        (whatever the guard makes of it, the attempt is not observed
        accepted with P closed)."""
        from packages.spine.triage.handoff_fake import GovernedHandoffFake
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        real = GovernedHandoffFake.accept

        def accept_then_raise(fake_self, request, *, entry):
            real(fake_self, request, entry=entry)
            raise RuntimeError('fictional fault after the fake committed')
        with patch.object(GovernedHandoffFake, 'accept', accept_then_raise):
            out = gh.cutc_beat(self, fake, 'fictional-paths-w3')
        self.assertEqual(self._attempts(card), [(0, 'prepared', None, 'callback_error', None, 'reconcile', 1, 1)], out)
        self.assertIs(gh.cutc_episode(self, card)['recovery_pending'], True)
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})
        staged = len(self._progress(card))
        gh.cutc_leases_expired(self)
        later = gh.cutc_beat(self, fake, 'fictional-paths-w3')
        self.assertEqual((self._attempts(card), gh.cutc_episode(self, card)['recovery_pending']),
                         ([(0, 'observed', 'accepted', 'callback_error', 'lookup_result', 'observed', 1, 1)], False),
                         later)
        closing_facts = self._progress(card)[staged:]
        self.assertEqual([op for op, _ in closing_facts], ['outcome_observed', 'recovery_completed'])
        self.assertEqual(len({at for _, at in closing_facts}), 1, closing_facts)
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})
        self.assertEqual(gh.cutc_organ(later).get('failures'), [])

    def test_P_W4_a_lost_fence_acknowledgment_after_commit_on_a_live_connection_calls_nothing_more(self):
        """P-W4 — Decision A5 (PR-119; TC U1, "outcome commit acknowledgment
        is uncertain"), its committed half on a LIVE connection (door 4678's
        drive D4).

        Failure mode: the fence committed its accepted outcome and only the
        acknowledgment was lost, the connection still open; a performer that
        reads that as a rollback marks a known outcome uncertain, reports a
        failure, leaves by the world path, or calls again. Construction:
        `CutCLiveAckLoss` sends the COMMIT of the transaction that ran
        `eh_validate_entry`, reads its result, then raises. The connection is
        IDLE, so R6's `_unless_idle` leaves it open and the A5 probe runs;
        its refusal `eh_attempt_immutable` proves the fence committed. Then a
        second beat on the same connection.
        Surface: the handoff logger; what left the beat; the connection; the
        attempt; the organ's `failures`; the fake's instance calls and store.
        Its state — COMMIT read, then an error with no sqlstate on a
        connection that is open and IDLE — is the ruled case (PR-119 A5)
        built by the apparatus; a real lost acknowledgment reaches the client
        as a closed connection (door 4690 A5, by its reading of psycopg
        3.3.4), which is C-W9's case (`CutCWatch`'s 'lose_ack' closes the
        socket) and the world path's.
        σ: the probe's test `!= "eh_attempt_immutable"` → `==` (the proof of
        commit re-raised as an error) → RED at the log assertion (no WARNING).
        σ′ (R6's hunk over-reaching): `_unless_idle` closes any open
        connection → RED at "a dict left the beat"."""
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        counts = gh.cutc_counting(fake)
        conn = CutCLiveAckLoss.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.cursor_factory = CutCCursor
        conn.cutc_seen, conn.cutc_lose = [], lambda seen: any('eh_validate_entry' in s for s in seen)
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
        with self.assertLogs('packages.spine.triage.handoff', level='WARNING') as logs:
            left, _ = self._world(conn, fake, 'fictional-paths-w4')
            self.assertIsInstance(left, dict, (conn.fired, conn.closed, left))
        attempts = gh.cutc_attempts(self, card)
        self.assertEqual(logs.output, ['WARNING:packages.spine.triage.handoff:emergency_handoff: outcome ACK '
                                       'uncertain; attempt ' + attempts[0]['attempt_id'] + ' already observed'])
        self.assertEqual((conn.fired, conn.closed), (True, False))
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual((len(receipts), store_calls, counts['accept']), (1, {'accepted': 1}, 1))
        self.assertEqual([(a['status'], a['outcome'], a['uncertainty_cause'], a['result_provenance'])
                          for a in attempts], [('observed', 'accepted', None, 'accept_result')])
        self.assertEqual(gh.cutc_organ(left).get('failures'), [])
        again, _ = self._world(conn, fake, 'fictional-paths-w4')
        self.assertEqual((counts, gh.cutc_store(path, db_util.TENANT)[1]),
                         ({'lookup': 1, 'accept': 1}, {'accepted': 1}), again)

    def test_P_W5_the_fence_capability_check_refuses_before_any_lookup(self):
        """P-W5 — the fence's capability check (Contract §5 step C: re-read
        every guard before the same-id lookup; `_enter`, C.2), door 4678's
        drive D2.

        Failure mode: a prepared request that the authority C.1 loaded no
        longer binds is looked up and accepted anyway. Unreachable in
        production by the door's reading (the request snapshot is
        guard-derived from the same immutable artifact), so the construction
        is test-side, as `cutc_barrier`'s: `handoff.load_authority` patched to
        return the real authority with a different contact. One beat with the
        fake; then, after the stepped lease and with the real `load_authority`,
        one more (D looks up not_seen; B re-claims at generation 2).
        Surface: the fake's instance calls; the organ's `failures` (R7: "one
        per row move that raised any other refusal"); the attempt's outbox row
        and permits; the fake's receipts and calls.
        σ: the check's `_fail("store_refused", …)` → `pass` → RED at "zero
        lookups, zero accepts"."""
        from packages.spine.triage import handoff
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        counts = gh.cutc_counting(fake)
        real = handoff.load_authority

        def skewed(*args, **kwargs):
            return dataclasses.replace(real(*args, **kwargs), contacts=(('fictional-other-desk', '555-0199'),))
        with patch.object(handoff, 'load_authority', skewed):
            out = gh.cutc_beat(self, fake, 'fictional-paths-w5')
        episode = gh.cutc_episode(self, card)
        self.assertEqual(counts, {'lookup': 0, 'accept': 0}, out)
        self.assertEqual(gh.cutc_organ(out).get('failures'),
                         [{'episode_id': episode['episode_id'], 'error': 'HandoffRefused'}], out['errors'])
        self.assertEqual(self._attempts(card), [(0, 'prepared', None, None, None, 'claimed', 1, 1)])
        gh.cutc_leases_expired(self)
        later = gh.cutc_beat(self, fake, 'fictional-paths-w5')
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        self.assertEqual((len(receipts), store_calls), (1, {'accepted': 1}), later)
        self.assertEqual(receipts[0]['entry']['lease_generation'], 2)
