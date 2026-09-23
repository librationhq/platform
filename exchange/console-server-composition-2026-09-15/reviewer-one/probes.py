"""Fictional composition probes; no reset deletes or disabled runtime guards."""
import unittest
from packages.spine.tests import test_notice_action_review as notice_fixture
from packages.spine.tests import test_quarantine_review as quarantine_fixture


class CombinedProtocols(unittest.TestCase):
    setUpClass=classmethod(notice_fixture.NoticeActionReview.setUpClass.__func__)
    @classmethod
    def tearDownClass(cls):
        cls.client.close()
        notice_fixture.NoticeActionReview.tearDownClass.__func__(cls)
    _drafted=notice_fixture.NoticeActionReview._drafted
    _sign_in=notice_fixture.NoticeActionReview._sign_in
    _type=notice_fixture.NoticeActionReview._type
    _review=notice_fixture.NoticeActionReview._review
    _body=notice_fixture.NoticeActionReview._body
    _confirm=notice_fixture.NoticeActionReview._confirm
    _assert_unsigned=notice_fixture.NoticeActionReview._assert_unsigned
    quarantine=quarantine_fixture.QuarantineReview.quarantine
    prepare=quarantine_fixture.QuarantineReview.prepare
    prepared=quarantine_fixture.QuarantineReview.prepared
    final=quarantine_fixture.QuarantineReview.final
    snapshot=quarantine_fixture.QuarantineReview.snapshot
    def setUp(self):
        # Different UUID targets per method; the existing named fixture creates
        # no global reset. This is separate evidence, not a repair of its tests.
        self.assertEqual(self._sign_in().status_code,200)

    def test_quarantine_success_coexists_with_named_terminal_refusal_and_later_notice_refusal(self):
        qid=self.quarantine();qr=self.prepared(qid)
        card,notice=self._drafted();old=self._review(notice)
        answer=self.final(qid,qr);self.assertEqual(answer.status_code,200,answer.text)
        result=answer.json();self.assertEqual(result['disposition'],'admitted')
        self.assertEqual(self.conn.execute('SELECT card_id::text FROM spine.reports WHERE report_id=%s',(result['report_id'],)).fetchone(),(result['card_id'],))
        self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
        self.conn.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE card_id=%s",(card,))
        self.assertEqual(self._confirm(notice,old).status_code,409)
        fresh=self._review(notice)
        before=self.snapshot()
        refused=self._confirm(notice,fresh)
        self.assertEqual(refused.status_code,409,refused.text)
        self.assertEqual(refused.json()['detail'],'This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming.')
        self.assertEqual(self.snapshot(),before)
        self._assert_unsigned(card,notice)
        reject=self._review(notice,'reject');ended=self._confirm(notice,reject,'reject')
        self.assertEqual(ended.status_code,200,ended.text)
        self.assertEqual(self.conn.execute('SELECT state FROM spine.notices WHERE notice_id=%s',(notice,)).fetchone(),('rejected',))
        self.assertEqual(self.conn.execute('SELECT reconciled_by FROM spine.staging_quarantine WHERE quarantine_id=%s',(qid,)).fetchone(),(qr['actor']['handle'],))

    def test_one_changed_actor_invalidates_both_protocols_without_cross_receipt_effect(self):
        qid=self.quarantine();qr=self.prepared(qid);card,notice=self._drafted();nr=self._review(notice)
        actor=qr['actor']['operator_id'];old=self.conn.execute('SELECT display_name FROM spine.operators WHERE operator_id=%s',(actor,)).fetchone()[0]
        before=self.snapshot()
        self.conn.execute("UPDATE spine.operators SET display_name='Changed Fictional Operator' WHERE operator_id=%s",(actor,))
        try:
            self.assertEqual(self.final(qid,qr).status_code,409)
            self.assertEqual(self._confirm(notice,nr).status_code,409)
            self.assertEqual(self.snapshot(),before);self._assert_unsigned(card,notice)
        finally:self.conn.execute('UPDATE spine.operators SET display_name=%s WHERE operator_id=%s',(old,actor))
        self.assertEqual(self.final(qid,self.prepared(qid)).status_code,200)
        self.assertEqual(self._confirm(notice,self._review(notice)).status_code,200)

    def test_private_quarantine_refusal_does_not_weaken_notice_commitment_domain(self):
        qid=self.quarantine(payload={'source_channel':{'private':'hidden@example.edu'}})
        before=self.snapshot();refused=self.prepare(qid)
        self.assertEqual(refused.status_code,409,refused.text)
        self.assertNotIn('hidden@example.edu',refused.text);self.assertEqual(self.snapshot(),before)
        valid=self.quarantine();qr=self.prepared(valid)
        card,notice=self._drafted();nr=self._review(notice)
        bad=self._confirm(notice,nr,action_commitment=qr['commitment'])
        self.assertEqual(bad.status_code,409,bad.text);self._assert_unsigned(card,notice)
        self.assertEqual(self.final(valid,dict(qr,commitment=nr['commitment'])).status_code,409)
        self.assertEqual(self.conn.execute('SELECT reconciled_at FROM spine.staging_quarantine WHERE quarantine_id=%s',(valid,)).fetchone(),(None,))
        self.assertEqual(self._confirm(notice,nr).status_code,200)
