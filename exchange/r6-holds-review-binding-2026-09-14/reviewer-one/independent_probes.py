"""Reviewer-owned finite fictional PG probes; no product changes."""
import json
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from fastapi.testclient import TestClient
from psycopg.types.json import Jsonb
from packages.spine.tests.test_holds_review import HoldsReview, TENANT, HANDLE
from packages.spine.api import console_api
from packages.spine.api.app import app

class IndependentHolds(HoldsReview):
    def test_literal_fk_wait_occurs_before_cookie_reauthentication(self):
        for act,literal in [('audience_discharge','protect.obligation_discharged'),
                            ('notice_resolve','notice.resolved')]:
            with self.subTest(act=act):
                card,target,path=self._fixture(act); review=self._review(path)
                with self._connection() as blocker:
                    blocker.execute('BEGIN')
                    blocker.execute('SELECT literal FROM spine.event_literals WHERE literal=%s FOR UPDATE',(literal,))
                    response=self._http_wait(path,review,blocker,expires=True)
                self.assertEqual(response.status_code,401,response.text)
                self.assertEqual(self._state(act,card,target),'unserved' if act=='audience_discharge' else 'notice_active')
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone(),(0,))

    def test_locked_unrelated_card_task_does_not_block_named_resolution(self):
        import sys
        resolve=sys.modules['packages.spine.escalation'].resolve_stale_task
        card,task,path=self._fixture('stale_resolve')
        other_card,other_task,_=self._fixture('stale_resolve')
        with self._connection() as blocker,self._connection() as resolving,ThreadPoolExecutor(max_workers=1) as pool:
            blocker.execute('BEGIN')
            blocker.execute('SELECT task_id FROM spine.escalation_tasks WHERE task_id=%s FOR UPDATE',(other_task,))
            blocker.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR UPDATE',(other_card,))
            try:
                result=pool.submit(resolve,resolving,tenant_id=TENANT,task_id=task,actor_ref=HANDLE,reason='The named fictional clock was reviewed.').result(timeout=3)
                self.assertIsNone(result)
            finally: blocker.rollback()
        self.assertEqual(self.conn.execute('SELECT stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),(False,))
        self.assertIsNone(self._state('stale_resolve',other_card,other_task))

    def test_review_public_shapes_hide_history_and_child_details(self):
        marker='FICTIONAL-PRIVATE-PROBE-ONLY'
        card,task,path=self._fixture('stale_resolve')
        historical=self._task(card,kind='previous-fictional-clock')
        self.conn.execute('UPDATE spine.escalation_tasks SET resolved_at=now(),resolved_by=%s,resolution_note=%s WHERE task_id=%s',(HANDLE,marker,historical))
        review=self._review(path)
        self.assertEqual(set(review),{'format','act','actor','target','proposal','commitment'})
        self.assertEqual(set(review['target']),{'task','open_tasks','stale_pending'})
        self.assertEqual(len(review['target']['open_tasks']),1)
        self.assertNotIn(marker,json.dumps(review))
        card,notice,path=self._fixture('notice_resolve')
        delivery=self._delivery(notice,marker)
        self.conn.execute('UPDATE spine.delivery_projections SET detail=%s WHERE delivery_id=%s',(marker,delivery))
        review=self._review(path)
        self.assertEqual(set(review['target']),{'notice','words','audience','queued_rows_to_withdraw'})
        self.assertEqual(review['target']['queued_rows_to_withdraw'],1)
        self.assertNotIn(marker,json.dumps(review))
        self.assertNotIn(str(delivery),json.dumps(review))
        self.assertEqual(self._final(path,review).status_code,200)

    def test_result_verification_rolls_back_mutated_database_evidence(self):
        for act,name in [('audience_discharge','discharge_audience'),('notice_resolve','resolve_notice')]:
            with self.subTest(act=act):
                card,target,path=self._fixture(act)
                if act=='notice_resolve':self._delivery(target,'fictional-queued-recipient')
                review=self._review(path); original=getattr(console_api,name)
                def mutate(*args,**kwargs):
                    result=original(*args,**kwargs)
                    args[0].execute("UPDATE spine.event_staging SET payload = payload || %s::jsonb WHERE staging_id=%s",(json.dumps({'reason':'A different fictional reason.'}),result['_record'][0]))
                    return result
                with patch.object(console_api,name,side_effect=mutate),TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
                    response=client.post(path,json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
                self.assertEqual(response.status_code,500,response.text)
                self.assertEqual(self._state(act,card,target),'unserved' if act=='audience_discharge' else 'notice_active')
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone(),(0,))
                if act=='notice_resolve':self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE notice_id=%s',(target,)).fetchone(),('queued',))

    def test_fault_injected_prior_matching_record_is_not_current_insert(self):
        # Fault containment diagnostic, not a claim that production RETURNING
        # currently substitutes a prior row. The real performer still runs.
        for act,name in [('audience_discharge','discharge_audience'),('notice_resolve','resolve_notice')]:
            with self.subTest(act=act):
                card,target,path=self._fixture(act);review=self._review(path)
                actor=review['actor']['handle'];reason=review['proposal']['recorded_reason']
                payload={'reason':reason,'_actor':{'type':'human','ref':actor}}
                if act=='audience_discharge':literal='protect.obligation_discharged';payload.update(audience_ref='0',ratified_by=actor)
                else:literal='notice.resolved';payload.update(notice_id=target,actor_ref=actor,held_rows_withdrawn=0)
                prior=self.conn.execute('INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) VALUES (%s,%s,%s,%s) RETURNING staging_id,tenant_id,card_id,literal,payload,created_at',(TENANT,card,literal,Jsonb(payload))).fetchone()
                original=getattr(console_api,name)
                def replace_record(*args,**kwargs):
                    result=original(*args,**kwargs)
                    return dict(result,_record=prior)
                with patch.object(console_api,name,side_effect=replace_record),TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
                    response=client.post(path,json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
                print('PRIOR-ROW FAULT',json.dumps({'act':act,'status':response.status_code,'returned_prior':response.status_code==200 and response.json()['record']['staging_id']==str(prior[0]),'staging_rows':self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0]}),flush=True)
                self.assertEqual(response.status_code,500,'Fault containment: an older matching staging row is not this INSERT RETURNING. '+response.text)
