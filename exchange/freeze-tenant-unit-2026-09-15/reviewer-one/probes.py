"""Independent current-state refusal, post-receipt rollback and waited-ABA controls."""
from contextlib import contextmanager
import unittest
from unittest.mock import patch
from packages.spine.api import console_api
from packages.spine.notify.freeze import set_freeze
from packages.spine.tests import db_util, test_console_freeze as base
from packages.spine.tests import test_freeze_review as reviews
from packages.spine.tests import test_freeze_transactions as transactions

observations=[]

class IndependentFreeze(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_freeze_fixture(cls)
    tearDownClass=classmethod(base.FreezeRoute.tearDownClass.__func__)
    setUp=base.FreezeRoute.setUp
    _switch=base.FreezeRoute._switch
    _episodes=base.FreezeRoute._episodes
    _frozen=base.FreezeRoute._frozen
    _sign_in=base.FreezeRoute._sign_in
    _review=reviews.FreezeReview._review
    _confirm=reviews.FreezeReview._confirm
    _set=reviews.FreezeReview._set
    _connection=reviews.FreezeReview._connection
    _wait_for_blocker=reviews.FreezeReview._wait_for_blocker
    _http_wait=reviews.FreezeReview._http_wait

    @contextmanager
    def _pooled(self):
        with transactions.FreezeTransactions._pooled(self) as pool:
            query="SELECT coalesce(current_setting('app.freeze_actor',true),''),coalesce(current_setting('app.freeze_reason',true),''),current_setting('statement_timeout')"
            with pool.connection() as c:before=c.execute(query).fetchone()
            yield pool
            with pool.connection() as c:after=c.execute(query).fetchone()
            self.assertEqual(after,before)
            self.assertEqual(before,('','','0'))
            observations.append({'case':'freeze-local-settings-return','before':before,'after':after})

    def _row(self):
        return self.conn.execute('SELECT frozen,version,current_episode_id,thrown_by,reason,updated_at FROM spine.tenant_send_freeze WHERE tenant_id=%s',(base.T1,)).fetchone()

    def test_concurrent_already_there_refusal_requires_current_cookie(self):
        self.assertEqual(self._sign_in().status_code,200)
        with self._pooled():
            for act in ('freeze','lift'):
                for prepare in (True,False):
                    for expired in (False,True):
                        with self.subTest(act=act,prepare=prepare,expired=expired):
                            before_state=act=='lift'
                            if self._frozen()!=before_state:self._set(self.conn,before_state,'campus')
                            review=self._review(act);before=self._episodes()
                            private_reason='Fictional concurrent operator grounds.'
                            with self._connection() as blocker:
                                blocker.execute('BEGIN')
                                set_freeze(blocker,tenant_id=base.T1,frozen=not before_state,
                                    actor_ref='fictional-concurrent-seat',reason=private_reason)
                                response=self._http_wait(review,blocker,expires=expired,prepare=prepare)
                            self.assertEqual(response.status_code,401 if expired else 409,response.text)
                            if expired:self.assertNotIn(private_reason,response.text)
                            elif act=='freeze':self.assertIn(private_reason,response.text)
                            else:self.assertNotIn(private_reason,response.text)
                            # Exactly the independent writer committed; the refused request
                            # cannot replace its human/reason or create a second episode.
                            self.assertEqual(len(self._episodes()),len(before)+1)
                            self.assertEqual(self._switch(),(not before_state,'fictional-concurrent-seat',private_reason))
                            observations.append({'case':'waited-already-there','act':act,'prepare':prepare,
                                'expired_while_blocked':expired,'http':response.status_code,'body':response.json(),
                                'independent_writer_episodes':1,'request_episodes':0})

    def test_owner_loss_after_verified_episode_rolls_back_both_acts(self):
        self.assertEqual(self._sign_in().status_code,200)
        with self._pooled():
            for act in ('freeze','lift'):
                with self.subTest(act=act):
                    review=self._review(act);before=self._episodes();row_before=self._row();verified=[]
                    original=console_api.recorded_episode
                    def lose_owner(cur,**kw):
                        episode=original(cur,**kw);verified.append(episode['episode_id'])
                        cur.execute("SELECT set_config('app.tenant_transaction','fictional-lost-owner',true)")
                        return episode
                    with patch.object(console_api,'recorded_episode',side_effect=lose_owner):
                        response=self._confirm(review)
                    self.assertEqual(response.status_code,409,response.text)
                    self.assertEqual(response.json(),{'detail':'The active tenant transaction context no longer matches its owner.'})
                    self.assertEqual(len(verified),1)
                    self.assertEqual(self._row(),row_before);self.assertEqual(self._episodes(),before)
                    self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE episode_id=%s',(verified[0],)).fetchone()[0],0)
                    result=self._confirm(review);self.assertEqual(result.status_code,200,result.text)
                    self.assertEqual(len(self._episodes()),len(before)+1)
                    self.assertEqual(result.json()['episode']['reason'],review['proposal']['reason'])
                    observations.append({'case':'owner-lost-after-exact-episode','act':act,'http':409,
                        'prior_full_row_and_episodes_preserved':True,'recovery_http':200,'recovery_episodes':1})

    def test_actual_writer_ABA_while_waiting_invalidates_equal_public_review(self):
        self.assertEqual(self._sign_in().status_code,200)
        with self._pooled():
            for scope in ('campus',None):
                with self.subTest(scope=scope):
                    review=self._review();before=self._episodes()
                    with self._connection() as blocker:
                        blocker.execute('BEGIN');self._set(blocker,True,scope);self._set(blocker,False,scope)
                        response=self._http_wait(review,blocker)
                    self.assertEqual(response.status_code,409,response.text)
                    self.assertFalse(self._frozen())
                    expected_writer_episodes=2 if scope=='campus' else 0
                    self.assertEqual(len(self._episodes()),len(before)+expected_writer_episodes)
                    fresh=self._review(reason=review['proposal']['reason'])
                    self.assertEqual({k:v for k,v in fresh.items() if k!='commitment'},
                                     {k:v for k,v in review.items() if k!='commitment'})
                    self.assertNotEqual(fresh['commitment'],review['commitment'])
                    observations.append({'case':'ABA-after-real-wait','scope':'campus' if scope else 'global',
                        'http':409,'equal_public_review':True,'different_commitment':True,'request_episodes':0})
            accepted=self._confirm(fresh);self.assertEqual(accepted.status_code,200,accepted.text)
