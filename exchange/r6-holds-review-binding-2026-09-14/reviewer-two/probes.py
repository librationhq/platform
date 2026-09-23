import unittest,json
from pathlib import Path
from packages.spine.tests.test_holds_review import HoldsReview,TENANT,HANDLE
from packages.spine.tests import db_util

OBS=[]
class Independent(unittest.TestCase):
    setUpClass=classmethod(HoldsReview.setUpClass.__func__)
    _card=HoldsReview._card;_audience=HoldsReview._audience;_live_notice=HoldsReview._live_notice
    _task=HoldsReview._task;_sign_in=HoldsReview._sign_in;setUp=HoldsReview.setUp
    _fixture=HoldsReview._fixture;_review=HoldsReview._review;_final=HoldsReview._final;_state=HoldsReview._state
    _connection=HoldsReview._connection;_wait_for_blocker=HoldsReview._wait_for_blocker;_http_wait=HoldsReview._http_wait
    @classmethod
    def tearDownClass(cls):
        try:
            constraints=cls.conn.execute("SELECT conname,pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid='spine.event_staging'::regclass AND contype='f' ORDER BY conname").fetchall()
            OBS.append({'actual_event_staging_foreign_keys':constraints})
            (Path(__file__).parent/'observations.json').write_text(json.dumps(OBS,indent=2,default=str)+'\n')
        finally:HoldsReview.tearDownClass.__func__(cls)
    def test_expiry_after_literal_fk_lock_wait_refuses_without_any_staging(self):
        for act,literal in [('audience_discharge','protect.obligation_discharged'),('notice_resolve','notice.resolved')]:
            with self.subTest(act=act):
                card,target,path=self._fixture(act);r=self._review(path)
                with self._connection() as blocker:
                    blocker.execute('BEGIN');blocker.execute('SELECT literal FROM spine.event_literals WHERE literal=%s FOR UPDATE',(literal,))
                    got=self._http_wait(path,r,blocker,expires=True)
                self.assertEqual(got.status_code,401,got.text)
                self.assertEqual(self._state(act,card,target),'unserved' if act=='audience_discharge' else 'notice_active')
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],0)
                OBS.append({'literal_wait_expiry':act,'status':got.status_code,'staged':0})
    def test_display_name_change_while_business_lock_waits_requires_fresh_review(self):
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            with self.subTest(act=act):
                card,target,path=self._fixture(act);r=self._review(path)
                old=self.conn.execute('SELECT display_name FROM spine.operators WHERE tenant_id=%s AND handle=%s',(TENANT,HANDLE)).fetchone()[0]
                try:
                    with self._connection() as blocker:
                        blocker.execute('BEGIN')
                        if act=='stale_resolve':blocker.execute('SELECT task_id FROM spine.escalation_tasks WHERE task_id=%s FOR UPDATE',(target,))
                        elif act=='notice_resolve':blocker.execute('SELECT notice_id FROM spine.notices WHERE notice_id=%s FOR UPDATE',(target,))
                        else:blocker.execute('SELECT audience_idx FROM spine.audiences WHERE card_id=%s FOR UPDATE',(card,))
                        got=self._http_wait(path,r,blocker,change=lambda:self.conn.execute("UPDATE spine.operators SET display_name='New Fictional Display' WHERE tenant_id=%s AND handle=%s",(TENANT,HANDLE)))
                    self.assertEqual(got.status_code,409,got.text)
                    self.assertEqual(self._state(act,card,target),None if act=='stale_resolve' else 'unserved' if act=='audience_discharge' else 'notice_active')
                    fresh=self._review(path);self.assertEqual(fresh['actor']['display_name'],'New Fictional Display')
                    self.assertNotEqual(fresh['commitment'],r['commitment']);self.assertEqual(self._final(path,fresh).status_code,200)
                    OBS.append({'postwait_actor_change':act,'stale_status':409,'fresh_status':200})
                finally:self.conn.execute('UPDATE spine.operators SET display_name=%s WHERE tenant_id=%s AND handle=%s',(old,TENANT,HANDLE))
    def test_http_then_direct_other_task_serializes_and_each_receipt_describes_its_own_snapshot(self):
        from concurrent.futures import ThreadPoolExecutor
        from contextlib import contextmanager
        from threading import Event
        from unittest.mock import patch
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.api import console_api
        from packages.spine.escalation import resolve_stale_task
        card,task,path=self._fixture('stale_resolve');other=self._task(card,kind='approval_waiting');r=self._review(path)
        entered,release=Event(),Event();opened=[];original_conn=console_api._conn;performer=console_api.resolve_stale_task
        @contextmanager
        def connection():
            with original_conn() as c:
                c.execute("SET statement_timeout='6000ms'");opened.append(c);yield c
        def pause(*args,**kwargs):
            entered.set()
            if not release.wait(4):raise RuntimeError('independent fixture release timed out')
            return performer(*args,**kwargs)
        def send():
            with TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as c:
                return c.post(path,json={'reason':r['proposal']['reason'],'review_commitment':r['commitment']})
        with self._connection() as direct,ThreadPoolExecutor(max_workers=2) as pool,patch.object(console_api,'_conn',connection),patch.object(console_api,'resolve_stale_task',side_effect=pause):
            http=pool.submit(send)
            try:
                self.assertTrue(entered.wait(4));second=pool.submit(resolve_stale_task,direct,tenant_id=TENANT,task_id=other,actor_ref=HANDLE,reason='Second raw task note. ')
                self._wait_for_blocker(direct,opened[0])
            finally:release.set()
            got=http.result(timeout=8);self.assertEqual(got.status_code,200,got.text);self.assertIsNone(second.result(timeout=8))
        self.assertTrue(got.json()['stale_pending'])
        actual=self.conn.execute('SELECT stale_pending,(SELECT count(*) FROM spine.escalation_tasks t WHERE t.card_id=c.card_id AND resolved_at IS NULL) FROM spine.cards c WHERE card_id=%s',(card,)).fetchone()
        self.assertEqual(actual,(False,0));self.assertEqual(got.json()['task_id'],task)
        self.assertEqual(self.conn.execute('SELECT resolution_note FROM spine.escalation_tasks WHERE task_id=%s',(other,)).fetchone()[0],'Second raw task note. ')
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],0)
        OBS.append({'mixed_resolvers':{'first_receipt_stale_pending':got.json()['stale_pending'],'final_card':actual,'default_direct_result':None,'staged_events':0}})
    def test_negative_audience_index_and_immutable_receipt_follow_actual_insert_with_raw_projection(self):
        from uuid import UUID
        card=self._card();self._audience(card,idx=-3);path=f'/api/console/cards/{card.upper()}/audiences/-3/discharge'
        raw='\u00a0\u2007Exact fictional reason.\u2003 '
        r=self._review(path,raw);self.assertEqual(r['target']['audience']['card_id'],str(UUID(card)));self.assertEqual(r['target']['audience']['audience_idx'],-3)
        expected={'audience_ref':'-3','reason':raw.strip(),'ratified_by':HANDLE,'_actor':{'type':'human','ref':HANDLE}}
        old=self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'protect.obligation_discharged',%s) RETURNING staging_id",(TENANT,card,json.dumps(expected))).fetchone()[0]
        bad=self.client.post(path,json={'reason':raw.strip(),'review_commitment':r['commitment']});self.assertEqual(bad.status_code,409)
        got=self._final(path,r);self.assertEqual(got.status_code,200,got.text);body=got.json();self.assertNotEqual(body['record']['staging_id'],str(old));self.assertEqual(body['reason'],raw);self.assertEqual(body['recorded_reason'],raw.strip())
        actual=self.conn.execute('SELECT payload,created_at FROM spine.event_staging WHERE staging_id=%s',(body['record']['staging_id'],)).fetchone()
        self.assertEqual(actual[0],expected);self.assertEqual(actual[1].isoformat(),body['record']['at'])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],2)
        OBS.append({'negative_audience_index':-3,'path_uuid':card.upper(),'result_card_id':body['card_id'],'raw_preserved':True,'projection':raw.strip(),'prior_matching_record_reused':False})
    def test_structurally_valid_other_task_result_is_not_accepted_and_write_rolls_back(self):
        from unittest.mock import patch
        from packages.spine.api import console_api
        from packages.spine.escalation import resolve_stale_task
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        card,task,path=self._fixture('stale_resolve');other=self._task(card,kind='approval_waiting');raw='Exact fictional resolution.'
        wrong=resolve_stale_task(self.conn,tenant_id=TENANT,task_id=other,actor_ref=HANDLE,reason=raw,with_record=True)
        r=self._review(path,raw);performer=console_api.resolve_stale_task
        def mismatched(*args,**kwargs):performer(*args,**kwargs);return wrong
        with patch.object(console_api,'resolve_stale_task',side_effect=mismatched),TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as c:
            got=c.post(path,json={'reason':raw,'review_commitment':r['commitment']})
        self.assertEqual(got.status_code,500);self.assertIsNone(self._state('stale_resolve',card,task))
        self.assertTrue(self.conn.execute('SELECT stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone()[0])
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],0)
        self.assertEqual(self._final(path,r).status_code,200)
        OBS.append({'wrong_plausible_task_result':{'status':500,'target_rollback':True,'prior_other_task_unchanged':True,'retry_same_review_after_rollback':200}})
