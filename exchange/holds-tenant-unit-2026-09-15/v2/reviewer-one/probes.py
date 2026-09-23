"""Independent Holds successor counterexamples; fictional data, exact actual waits."""
import unittest
from unittest.mock import patch
from packages.spine.api import console_api
from packages.spine.tests import db_util, test_console_holds as base
from packages.spine.tests import test_holds_review as reviews
from packages.spine.tests import test_holds_transactions as transactions

observations=[]

class IndependentHolds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_holds_fixture(cls)
    tearDownClass=classmethod(base.Holds.tearDownClass.__func__)
    _card=base.Holds._card
    _audience=base.Holds._audience
    _live_notice=base.Holds._live_notice
    _task=base.Holds._task
    _sign_in=base.Holds._sign_in
    _post=base.Holds._post
    _fixture=reviews.HoldsReview._fixture
    _review=reviews.HoldsReview._review
    _final=reviews.HoldsReview._final
    _state=reviews.HoldsReview._state
    _connection=reviews.HoldsReview._connection
    _wait_for_blocker=reviews.HoldsReview._wait_for_blocker
    _http_wait=reviews.HoldsReview._http_wait
    _delivery=reviews.HoldsReview._delivery
    _pooled=transactions.HoldsTransactions._pooled

    def setUp(self):
        self._sign_in()

    def _events(self,card):
        return self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0]

    def test_literal_fk_wait_has_fresh_cookie_before_prepare_and_final(self):
        with self._pooled():
            for act,literal in [('audience_discharge','protect.obligation_discharged'),('notice_resolve','notice.resolved')]:
                for prepare in (True,False):
                    for expired in (True,False):
                        with self.subTest(act=act,prepare=prepare,expired=expired):
                            card,target,path=self._fixture(act);review=self._review(path)
                            with self._connection() as blocker:
                                blocker.execute('BEGIN')
                                blocker.execute('SELECT literal FROM spine.event_literals WHERE literal=%s FOR UPDATE',(literal,))
                                response=self._http_wait(path,review,blocker,expires=expired,prepare=prepare)
                            self.assertEqual(response.status_code,401 if expired else 200,response.text)
                            mutated=not prepare and not expired
                            self.assertEqual(self._events(card),1 if mutated else 0)
                            self.assertEqual(self._state(act,card,target),
                                ('discharged' if act=='audience_discharge' else 'notice_resolved') if mutated else
                                ('unserved' if act=='audience_discharge' else 'notice_active'))
                            if expired:
                                # The unchanged original cookie/target is valid again outside the
                                # bounded clock override: refusal did not silently mutate the target.
                                recovered=self._final(path,review)
                                self.assertEqual(recovered.status_code,200,recovered.text)
                            observations.append({'case':'actual-literal-lock','act':act,'prepare':prepare,
                                'expired_while_blocked':expired,'http':response.status_code,
                                'events_at_response':1 if mutated else 0,'expired_control_recovers':expired})

    def test_after_valid_receipt_owner_corruption_rolls_back_each_act(self):
        with self._pooled():
            for act in ('audience_discharge','notice_resolve','stale_resolve'):
                with self.subTest(act=act):
                    card,target,path=self._fixture(act)
                    delivery=self._delivery(target) if act=='notice_resolve' else None
                    review=self._review(path);verified=[];original=console_api.verified_holds_result
                    def corrupt_marker(cur,**kw):
                        result=original(cur,**kw);verified.append(result['act'])
                        cur.execute("SELECT set_config('app.tenant_transaction','fictional-lost-owner',true)")
                        return result
                    with patch.object(console_api,'verified_holds_result',side_effect=corrupt_marker):
                        response=self._final(path,review)
                    self.assertEqual(response.status_code,409,response.text)
                    self.assertEqual(verified,[act])
                    self.assertEqual(response.json()['detail'],'The active tenant transaction context no longer matches its owner.')
                    self.assertEqual(self._events(card),0)
                    self.assertEqual(self._state(act,card,target),None if act=='stale_resolve' else
                        'unserved' if act=='audience_discharge' else 'notice_active')
                    if delivery:self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE delivery_id=%s',(delivery,)).fetchone(),('queued',))
                    recovered=self._final(path,review)
                    self.assertEqual(recovered.status_code,200,recovered.text)
                    observations.append({'case':'marker-after-valid-receipt','act':act,'http':409,
                        'verified_before_fault':True,'events_after_failure':0,'recovery_http':200})

    def test_deleted_target_wait_cannot_mask_expired_session(self):
        with self._pooled():
            for act,table,key in [('audience_discharge','audiences','card_id'),('notice_resolve','notices','notice_id'),('stale_resolve','escalation_tasks','task_id')]:
                for expired in (False,True):
                    with self.subTest(act=act,expired=expired):
                        card,target,path=self._fixture(act);review=self._review(path)
                        ident=card if act=='audience_discharge' else target
                        with self._connection() as blocker:
                            blocker.execute('BEGIN')
                            blocker.execute(f'DELETE FROM spine.{table} WHERE {key}=%s',(ident,))
                            response=self._http_wait(path,review,blocker,expires=expired)
                        expected=401 if expired else 409 if act=='stale_resolve' else 404
                        self.assertEqual(response.status_code,expected,response.text)
                        self.assertEqual(self._events(card),0)
                        self.assertEqual(self.conn.execute(f'SELECT count(*) FROM spine.{table} WHERE {key}=%s',(ident,)).fetchone()[0],0)
                        observations.append({'case':'actual-deleted-target-wait','act':act,
                            'expired_while_blocked':expired,'http':response.status_code,
                            'body':response.json(),'events':0})
