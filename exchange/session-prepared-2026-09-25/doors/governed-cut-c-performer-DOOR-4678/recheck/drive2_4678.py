"""DOOR 4678's re-check drives at the cured tip (report-only apparatus, never committed).
D7b: my D7 re-aimed at the name the cured performer calls (`handoff._page`).
D10: S2 restoration of a known-refused CURRENT attempt (U4 then a known refusal by lookup).
D11: a three-contact authority, two refusals, an advance past index 1, then a seamless
beat and the seam's return. Fictional campuses only; no clock override; no worktree edit."""
import importlib
import json
import time
import unittest
from unittest.mock import patch

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh

THIRD = {'contact_ref': 'fictional-third-desk', 'endpoint': '555-0144'}


def show(tag, **kw):
    print(tag, json.dumps(kw, default=str, sort_keys=True), flush=True)


class Drive4678Recheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _attempts(self, card):
        return [(a['contact_index'], a['status'], a['outcome'], a['uncertainty_cause'], a['result_provenance'],
                 a['actual_result_kind'], a['outbox']['state'], a['outbox']['lease_generation'])
                for a in gh.cutc_attempts(self, card)]

    def _ep(self, card):
        e = gh.cutc_episode(self, card) or {}
        return {k: e.get(k) for k in ('phase', 'manual_reason', 'contact_index', 'recovery_pending',
                                      'page_status', 'page_id', 'next_due_at')}

    def _organ(self, out):
        o = gh.cutc_organ(out)
        return {k: v for k, v in o.items() if v and k not in ('held', 'pages')} | \
               {'held': o.get('held'), 'pages': o.get('pages')}

    def _oncall(self):
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, 'fictional-recheck-oncall'))

    def test_D7b_a_page_pass_fault_keeps_the_report_beside_the_error(self):
        from packages.spine.triage import handoff
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        self._oncall()

        def failing(*args, **kwargs):
            raise RuntimeError('fictional page transaction fault')
        with patch.object(handoff, '_page', failing):
            out = gh.cutc_beat(self, None, 'fictional-d7b')
        show('D7b', organ_present='emergency_handoff' in out, organ=out.get('emergency_handoff'),
             errors=out['errors'], episode=self._ep(card), operations=gh.cutc_operations(self, card))
        self.assertEqual(out['errors'].get('emergency_handoff'), 'RuntimeError: fictional page transaction fault')
        self.assertEqual(out['emergency_handoff']['manual'], {'adapter_missing': 1})

    def test_D10_a_known_refused_current_attempt_is_restored_to_awaiting_human_and_the_ladder_goes_on(self):
        from packages.spine.triage.handoff_fake import GovernedHandoffFake, Lookup
        gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self, refused=(gh.CUTC_DESK['contact_ref'],))
        real_accept = GovernedHandoffFake.accept

        def refused_but_unavailable(self_, request, *, entry):
            real_accept(self_, request, entry=entry)  # the store commits a refusal
            return Lookup('unavailable')             # the performer is told unavailable (TC U4)
        with patch.object(GovernedHandoffFake, 'accept', refused_but_unavailable):
            first = gh.cutc_beat(self, fake, 'fictional-d10')
        show('D10_BEAT1', organ=self._organ(first), errors=first['errors'], attempts=self._attempts(card),
             episode=self._ep(card), store_calls=gh.cutc_store(path, db_util.TENANT)[1])
        gh.cutc_leases_expired(self)
        second = gh.cutc_beat(self, fake, 'fictional-d10')
        facts = [f for f in gh.cutc_facts(self, card) if f['operation'] == 'seam_restored']
        show('D10_BEAT2', organ=self._organ(second), errors=second['errors'], attempts=self._attempts(card),
             episode=self._ep(card), operations=gh.cutc_operations(self, card),
             seam_restored_data=[f.get('data') for f in facts])
        attempts = gh.cutc_attempts(self, card)
        gh.cutc_after_entry(self, attempts[0]['attempt_id'])
        third = gh.cutc_beat(self, fake, 'fictional-d10')
        show('D10_BEAT3', organ=self._organ(third), errors=third['errors'], attempts=self._attempts(card),
             episode=self._ep(card), operations=gh.cutc_operations(self, card),
             store_calls=gh.cutc_store(path, db_util.TENANT)[1])
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'refused': 1, 'accepted': 1})

    def test_D11_three_contacts_two_refusals_an_advance_past_index_one_then_no_seam(self):
        gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND, THIRD))
        _, card = gh.cutc_card(self)
        self._oncall()
        path, fake = gh.cutc_fake(self, refused=(gh.CUTC_DESK['contact_ref'], gh.CUTC_SECOND['contact_ref']))
        b1 = gh.cutc_beat(self, fake, 'fictional-d11')
        show('D11_BEAT1', organ=self._organ(b1), attempts=self._attempts(card), episode=self._ep(card))
        gh.cutc_after_entry(self, gh.cutc_attempts(self, card)[0]['attempt_id'])
        b2 = gh.cutc_beat(self, fake, 'fictional-d11')
        show('D11_BEAT2', organ=self._organ(b2), attempts=self._attempts(card), episode=self._ep(card))
        gh.cutc_after_entry(self, gh.cutc_attempts(self, card)[1]['attempt_id'])
        b3 = gh.cutc_beat(self, None, 'fictional-d11')
        show('D11_BEAT3_NO_SEAM', organ=self._organ(b3), attempts=self._attempts(card), episode=self._ep(card))
        later = []
        for _ in range(3):
            time.sleep(2)
            later.append(self._organ(gh.cutc_beat(self, fake, 'fictional-d11')))
        show('D11_SEAM_BACK', organs=later, attempts=self._attempts(card), episode=self._ep(card),
             operations=gh.cutc_operations(self, card), store_calls=gh.cutc_store(path, db_util.TENANT)[1],
             pages=[(p['subject_id'], p['sent_at']) for p in gh.cutc_pages(self)])
        ep = self._ep(card)
        self.assertEqual((ep['phase'], ep['manual_reason'], ep['contact_index']), ('manual_required', 'adapter_missing', 2))
        self.assertEqual(gh.cutc_store(path, db_util.TENANT)[1], {'refused': 2})
        self.assertEqual([o.get('restored', 0) for o in later], [0, 0, 0])
        self.assertEqual(len(gh.cutc_pages(self)), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
