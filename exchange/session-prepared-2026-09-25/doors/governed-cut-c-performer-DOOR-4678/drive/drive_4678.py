"""DOOR 4678's scratch drives of the performer's unwitnessed paths (report-only apparatus;
never committed). Fictional campuses only. Run from the scratch worktree's root with
SPINE_TEST_WORKER=4678. No clock override, no trigger disablement, no edit of any worktree."""
import dataclasses
import importlib
import json
import time
import unittest
from contextlib import contextmanager
from datetime import timedelta
from unittest.mock import patch
from uuid import UUID

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as gr


def show(tag, **kw):
    print(tag, json.dumps(kw, default=str, sort_keys=True), flush=True)


class LiveAckLoss(psycopg.Connection):
    """Apparatus: forwards the fence's COMMIT (the transaction that ran
    eh_validate_entry), reads its result, then raises a no-sqlstate
    OperationalError while the connection stays OPEN (Decision A5's live case)."""
    cutc_before_statement = None
    fired = False

    def _exec_command(self, command, result_format=psycopg.pq.Format.TEXT):
        raw = command if isinstance(command, bytes) else b''
        if raw.startswith(b'BEGIN'):
            self.cutc_seen = []
        elif raw == b'COMMIT' and not self.fired and any('eh_validate_entry' in s for s in self.cutc_seen):
            self.fired = True
            yield from super()._exec_command(command, result_format)
            raise psycopg.OperationalError('fictional acknowledgment loss on a live connection')
        return (yield from super()._exec_command(command, result_format))


class Drive4678(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _attempts(self, card):
        return [(a['contact_index'], a['status'], a['outcome'], a['uncertainty_cause'], a['result_provenance'],
                 a['outbox']['state'], a['outbox']['lease_generation'], len(a['permits']))
                for a in gh.cutc_attempts(self, card)]

    def _ep(self, card):
        e = gh.cutc_episode(self, card) or {}
        return {k: e.get(k) for k in ('phase', 'manual_reason', 'contact_index', 'recovery_pending',
                                      'origin_basis', 'origin_at', 'first_due_at', 'page_status', 'next_due_at')}

    # ── D1: TC U1 callback_error — an exception escapes fake.accept itself ──
    def test_D1_callback_error_is_reconciled_by_lookup_never_a_second_accept(self):
        from packages.spine.triage.handoff_fake import GovernedHandoffFake
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        calls = {'accept': 0}

        def raising(self_, request, *, entry):
            calls['accept'] += 1
            raise RuntimeError('fictional callback fault')
        with patch.object(GovernedHandoffFake, 'accept', raising):
            out = gh.cutc_beat(self, fake, 'fictional-d1')
        organ, episode = gh.cutc_organ(out), gh.cutc_episode(self, card)
        show('D1_FIRST', organ=organ, errors=out['errors'], accept_calls=calls['accept'],
             attempts=self._attempts(card), episode=self._ep(card), store=gh.cutc_store(path, db_util.TENANT))
        self.assertEqual(calls['accept'], 1)
        self.assertNotIn('emergency_handoff', out['errors'])
        self.assertEqual(organ.get('failures'), [{'episode_id': episode['episode_id'], 'error': 'RuntimeError'}])
        self.assertEqual([a[:6] for a in self._attempts(card)],
                         [(0, 'prepared', None, 'callback_error', None, 'reconcile')])
        self.assertTrue(episode['recovery_pending'])
        self.assertEqual(gh.cutc_store(path, db_util.TENANT), ([], {}))
        gh.cutc_leases_expired(self)
        out2 = gh.cutc_beat(self, fake, 'fictional-d1')
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        show('D1_AFTER_LEASE', organ=gh.cutc_organ(out2), errors=out2['errors'], attempts=self._attempts(card),
             episode=self._ep(card), store_calls=store_calls, operations=gh.cutc_operations(self, card))
        self.assertEqual((len(receipts), store_calls), (1, {'accepted': 1}))
        self.assertEqual(receipts[0]['entry']['lease_generation'], 2)

    # ── D2: the fence's capability check refuses (store_refused) before any lookup ──
    def test_D2_capability_mismatch_calls_nothing_and_leaves_the_claim_to_D(self):
        from packages.spine.triage import handoff
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        counts = gh.cutc_counting(fake)
        real = handoff.load_authority

        def skewed(*args, **kwargs):  # a capability whose contact differs from the prepared request
            return dataclasses.replace(real(*args, **kwargs), contacts=(('fictional-other-desk', '555-0199'),))
        with patch.object(handoff, 'load_authority', skewed):
            out = gh.cutc_beat(self, fake, 'fictional-d2')
        organ, episode = gh.cutc_organ(out), gh.cutc_episode(self, card)
        show('D2_FIRST', organ=organ, errors=out['errors'], counts=dict(counts),
             attempts=self._attempts(card), episode=self._ep(card))
        self.assertEqual(dict(counts), {'lookup': 0, 'accept': 0})
        self.assertEqual(organ.get('failures'), [{'episode_id': episode['episode_id'], 'error': 'HandoffRefused'}])
        self.assertEqual([a[5:] for a in self._attempts(card)], [('claimed', 1, 1)])
        gh.cutc_leases_expired(self)
        out2 = gh.cutc_beat(self, fake, 'fictional-d2')
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        show('D2_AFTER_LEASE', organ=gh.cutc_organ(out2), attempts=self._attempts(card), store_calls=store_calls)
        self.assertEqual((len(receipts), store_calls), (1, {'accepted': 1}))
        self.assertEqual(receipts[0]['entry']['lease_generation'], 2)

    # ── D3: S2 restoration when the latest attempt is a known refusal ──
    def test_D3_restoration_after_a_refused_contact_and_a_seamless_advance(self):
        gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self, refused=(gh.CUTC_DESK['contact_ref'],))
        first = gh.cutc_beat(self, fake, 'fictional-d3')
        attempts = gh.cutc_attempts(self, card)
        show('D3_BEAT1', organ=gh.cutc_organ(first), attempts=self._attempts(card), episode=self._ep(card))
        self.assertEqual([(a['status'], a['outcome']) for a in attempts], [('observed', 'refused')])
        gh.cutc_after_entry(self, attempts[0]['attempt_id'])
        seamless = gh.cutc_beat(self, None, 'fictional-d3')  # the worker runs without its seam
        show('D3_BEAT2_NO_SEAM', organ=gh.cutc_organ(seamless), errors=seamless['errors'],
             attempts=self._attempts(card), episode=self._ep(card))
        restored = gh.cutc_beat(self, fake, 'fictional-d3')  # the seam is back
        show('D3_BEAT3_SEAM_BACK', organ=gh.cutc_organ(restored), errors=restored['errors'],
             attempts=self._attempts(card), episode=self._ep(card))
        later = []
        for n in range(3):
            time.sleep(2)
            o = gh.cutc_beat(self, fake, 'fictional-d3')
            later.append(gh.cutc_organ(o))
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        show('D3_LATER', organs=later, attempts=self._attempts(card), episode=self._ep(card),
             store_calls=store_calls, operations=gh.cutc_operations(self, card),
             pages=[(p['subject_id'], p['sent_at']) for p in gh.cutc_pages(self)])
        # The contract's expectation: after seam restoration the ladder continues —
        # contact 1 is contacted (or the episode is honestly manual), never parked.
        self.assertEqual(store_calls, {'refused': 1, 'accepted': 1})

    # ── D4: Decision A5, live connection, the fence DID commit ──
    def test_D4_uncertain_fence_ack_on_a_live_connection_after_commit(self):
        from packages.spine.worker import beat
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        counts = gh.cutc_counting(fake)
        conn = LiveAckLoss.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.cursor_factory = gr.CutCCursor
        conn.cutc_seen = []
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
        with self.assertLogs('packages.spine.triage.handoff', level='WARNING') as logs:
            out = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-d4')
        receipts, store_calls = gh.cutc_store(path, db_util.TENANT)
        show('D4_FIRST', fired=conn.fired, closed=conn.closed, organ=gh.cutc_organ(out), errors=out['errors'],
             counts=dict(counts), logs=logs.output, attempts=self._attempts(card), store_calls=store_calls)
        self.assertTrue(conn.fired)
        self.assertFalse(conn.closed)
        self.assertEqual((len(receipts), store_calls), (1, {'accepted': 1}))
        self.assertEqual(counts['accept'], 1)
        self.assertEqual([a[1:5] for a in self._attempts(card)], [('observed', 'accepted', None, 'accept_result')])
        self.assertEqual(gh.cutc_organ(out).get('failures'), [])
        out2 = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-d4')
        show('D4_SECOND', organ=gh.cutc_organ(out2), counts=dict(counts), store_calls=gh.cutc_store(path, db_util.TENANT)[1])
        self.assertEqual((counts['accept'], gh.cutc_store(path, db_util.TENANT)[1]), (1, {'accepted': 1}))

    # ── D5: S1, pass 2b's once-only origin correction, through the worker's beat ──
    def test_D5_origin_correction_once_through_the_beat(self):
        gh.handoff_ratify(self); gh.handoff_fold(self)
        r = self.client.post('/api/reports', json={'content_text': 'There is a fire near the fictional library'})
        self.assertEqual(r.status_code, 200, r.text)
        report, card = r.json()['report_id'], r.json()['card_id']
        with psycopg.connect(db_util.DSN, autocommit=True) as producer:
            producer.execute("SELECT set_config('app.tenant_id',%s,false)", (db_util.TENANT,))
            with producer.transaction():
                early = producer.execute('SELECT transaction_timestamp()').fetchone()[0]
                # B's typed store discovery as the fixture act (as C-W11's `_discovered`):
                # no compatible stage is visible yet, so the origin is discovery_only.
                self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)',
                                  (db_util.TENANT, card))

                @contextmanager
                def borrowed_connection():
                    yield producer
                with patch.object(self.api, '_conn', borrowed_connection):
                    self.assertTrue(self.api.deflection_rendered(UUID(report)).sealed)
        before = self._ep(card)
        path, fake = gh.cutc_fake(self)
        out = gh.cutc_beat(self, fake, 'fictional-d5')
        after = self._ep(card)
        show('D5', early=early, before=before, organ=gh.cutc_organ(out), errors=out['errors'], after=after,
             operations=gh.cutc_operations(self, card))
        self.assertEqual(before['origin_basis'], 'discovery_only')
        self.assertEqual(gh.cutc_organ(out).get('origin_corrected'), 1)
        self.assertEqual(after['origin_basis'], 'callback_stage')
        self.assertEqual(gh.cutc_operations(self, card).count('origin_corrected'), 1)
        again = gh.cutc_beat(self, fake, 'fictional-d5')
        show('D5_AGAIN', organ=gh.cutc_organ(again), operations=gh.cutc_operations(self, card))
        self.assertEqual(gh.cutc_operations(self, card).count('origin_corrected'), 1)
        self.assertEqual(gh.cutc_organ(again).get('failures'), [])

    # ── D7: plan item 3b(i) — an exception in pass 5 after passes 1–4 committed ──
    def test_D7_a_page_pass_failure_loses_the_earlier_counts(self):
        from packages.spine import paging
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-handoff-oncall'))
        path, fake = gh.cutc_fake(self)

        def failing(*args, **kwargs):
            raise RuntimeError('fictional page transaction fault')
        # the episode is owed a page at once only if manual; use no seam so U0 manualizes it
        with patch.object(paging, '_page', failing):
            out = gh.cutc_beat(self, None, 'fictional-d7')
        show('D7', organ_present='emergency_handoff' in out, organ=out.get('emergency_handoff'),
             errors=out['errors'], episode=self._ep(card), operations=gh.cutc_operations(self, card))


    # ── D8: S2 restoration with NO attempt (U0 on a seamless beat, then the seam returns) ──
    def test_D8_restoration_without_an_attempt_then_dispatch(self):
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        first = gh.cutc_beat(self, None, 'fictional-d8')
        ep1 = self._ep(card)
        second = gh.cutc_beat(self, fake, 'fictional-d8')
        show('D8', first=gh.cutc_organ(first), second=gh.cutc_organ(second), ep1=ep1, ep2=self._ep(card),
             attempts=self._attempts(card), store_calls=gh.cutc_store(path, db_util.TENANT)[1],
             operations=gh.cutc_operations(self, card))
        self.assertEqual((ep1['phase'], ep1['manual_reason']), ('manual_required', 'adapter_missing'))
        self.assertIn('seam_restored', gh.cutc_operations(self, card))
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})

    # ── D9: callback_error AFTER the fake committed, then S5a (known outcome closes P in one commit) ──
    def test_D9_callback_error_after_a_real_accept_then_known_history_closes_recovery(self):
        from packages.spine.triage.handoff_fake import GovernedHandoffFake
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        real_accept = GovernedHandoffFake.accept

        def accept_then_raise(self_, request, *, entry):
            real_accept(self_, request, entry=entry)
            raise RuntimeError('fictional fault after the fake committed')
        with patch.object(GovernedHandoffFake, 'accept', accept_then_raise):
            out = gh.cutc_beat(self, fake, 'fictional-d9')
        show('D9_FIRST', organ=gh.cutc_organ(out), errors=out['errors'], attempts=self._attempts(card),
             episode=self._ep(card), store_calls=gh.cutc_store(path, db_util.TENANT)[1])
        self.assertEqual([a[:6] for a in self._attempts(card)],
                         [(0, 'prepared', None, 'callback_error', None, 'reconcile')])
        self.assertTrue(self._ep(card)['recovery_pending'])
        gh.cutc_leases_expired(self)
        out2 = gh.cutc_beat(self, fake, 'fictional-d9')
        show('D9_AFTER_LEASE', organ=gh.cutc_organ(out2), errors=out2['errors'], attempts=self._attempts(card),
             episode=self._ep(card), store_calls=gh.cutc_store(path, db_util.TENANT)[1],
             operations=gh.cutc_operations(self, card), governed=len(gh.cutc_governed(self, card)))
        self.assertEqual([a[1:6] for a in self._attempts(card)],
                         [('observed', 'accepted', 'callback_error', 'lookup_result', 'observed')])
        self.assertFalse(self._ep(card)['recovery_pending'])
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'accepted': 1})
        self.assertEqual(gh.cutc_organ(out2).get('failures'), [])
        self.assertIn('recovery_completed', gh.cutc_operations(self, card))

if __name__ == '__main__':
    unittest.main(verbosity=2)
