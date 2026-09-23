"""Independent finite freeze receipt, auth precedence and protected-commit probes."""
import os,time,unittest,json
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
from packages.spine.api import console_api,session
from packages.spine.api.app import app
from packages.spine.tests.test_freeze_review import FreezeReview
from packages.spine.tests.test_console_freeze import T1
from packages.spine.notify.freeze import set_freeze

observations=[]
class IndependentFreeze(unittest.TestCase):
    setUpClass=classmethod(FreezeReview.setUpClass.__func__)
    tearDownClass=classmethod(FreezeReview.tearDownClass.__func__)
    setUp=FreezeReview.setUp
    _switch=FreezeReview._switch
    _episodes=FreezeReview._episodes
    _frozen=FreezeReview._frozen
    _sign_in=FreezeReview._sign_in
    _connection=FreezeReview._connection
    _wait_for_blocker=FreezeReview._wait_for_blocker
    _review=FreezeReview._review
    _confirm=FreezeReview._confirm
    _new_campus=FreezeReview._new_campus

    def test_first_insert_multiple_real_episodes_rolls_back_and_same_review_survives_gaps(self):
        tenant=self._new_campus()
        with patch.dict(os.environ,SPINE_TENANT_ID=tenant):
            self._sign_in();review=self._review(reason='\u00a0Fictional reason with preserved edges.\u00a0')
            original=console_api.set_freeze
            def three(conn,**kwargs):
                original(conn,**kwargs)
                original(conn,**dict(kwargs,frozen=False))
                original(conn,**kwargs)
                self.assertEqual(conn.execute('SELECT frozen,version FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone(),(True,3))
                self.assertEqual(conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(tenant,)).fetchone()[0],3)
            with patch.object(console_api,'set_freeze',three):
                with self.assertRaisesRegex(RuntimeError,'result could not be verified'):self._confirm(review)
            self.assertIsNone(self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone())
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(tenant,)).fetchone()[0],0)
            # These three sequence numbers were consumed; a count-based receipt is invalid.
            fresh=self._review(reason=review['proposal']['reason']);self.assertEqual(fresh,review)
            result=self._confirm(review);self.assertEqual(result.status_code,200,result.text)
            ep=result.json()['episode'];row=self.conn.execute('SELECT episode_id,reason FROM spine.send_freeze_episodes WHERE tenant_id=%s',(tenant,)).fetchall()
            self.assertEqual([(str(r[0]),r[1]) for r in row],[(ep['episode_id'],review['proposal']['reason'])])
            self.assertEqual(self.conn.execute('SELECT frozen,version FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone(),(True,1))
            observations.append({'case':'multiple-episode-first-arrival','rejected_real_episodes':3,'rollback_absent':True,'retry_status':result.status_code,'exact_single_receipt':True})

    def test_expired_waiting_request_gets_no_standing_actor_even_if_other_writer_froze(self):
        for prepare in (True,False):
            with self.subTest(prepare=prepare):
                if self._frozen():set_freeze(self.conn,tenant_id=T1,frozen=False,actor_ref='fixture-reader',reason='Fictional reset.')
                self._sign_in();review=self._review();cookie=dict(self.client.cookies)
                entered=Event();opened=[];now=[time.time()];original_conn=console_api._conn;original_verify=session._verify_token
                @contextmanager
                def connection():
                    with original_conn() as conn:opened.append(conn);entered.set();yield conn
                def verify(token):
                    with patch.object(session.time,'time',return_value=now[0]):return original_verify(token)
                def send():
                    with TestClient(app,cookies=cookie) as client:
                        path='/api/console/send-posture/freeze'+('-review' if prepare else '')
                        body={'reason':review['proposal']['reason']}
                        if not prepare:body['review_commitment']=review['commitment']
                        return client.post(path,json=body)
                with self._connection() as writer:
                    writer.execute('BEGIN')
                    set_freeze(writer,tenant_id=T1,frozen=True,actor_ref='fictional-private-standing-owner',reason='Fictional private standing grounds.')
                    with ThreadPoolExecutor(max_workers=1) as pool,patch.object(console_api,'_conn',connection),patch.object(session,'_verify_token',side_effect=verify):
                        future=pool.submit(send)
                        try:
                            self.assertTrue(entered.wait(5));self._wait_for_blocker(opened[0],writer)
                            now[0]+=session.SESSION_TTL_SECONDS+1
                        finally:writer.commit()
                        result=future.result(timeout=8)
                self.assertEqual(result.status_code,401,result.text)
                self.assertNotIn('fictional-private-standing-owner',result.text);self.assertNotIn('private standing grounds',result.text)
                self.assertEqual(self._switch()[1],'fictional-private-standing-owner')
                self.assertEqual(self._episodes()[-1],('frozen','fictional-private-standing-owner','Fictional private standing grounds.'))
                observations.append({'case':'expired-versus-noop','phase':'prepare' if prepare else 'final','status':result.status_code,'private_actor_disclosed':False})

    def test_renamed_campus_first_arrival_wait_refuses_without_creating_row(self):
        tenant=self._new_campus()
        with patch.dict(os.environ,SPINE_TENANT_ID=tenant):
            self._sign_in();review=self._review();cookie=dict(self.client.cookies)
            entered=Event();opened=[];original=console_api._conn
            @contextmanager
            def connection():
                with original() as conn:opened.append(conn);entered.set();yield conn
            def send():
                with TestClient(app,cookies=cookie) as client:
                    return client.post('/api/console/send-posture/freeze',json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
            with self._connection() as directory:
                directory.execute('BEGIN');directory.execute('UPDATE spine.tenants SET display_name=%s WHERE tenant_id=%s',('Fictional Changed Campus',tenant))
                with ThreadPoolExecutor(max_workers=1) as pool,patch.object(console_api,'_conn',connection):
                    future=pool.submit(send)
                    try:self.assertTrue(entered.wait(5));self._wait_for_blocker(opened[0],directory)
                    finally:directory.commit()
                    result=future.result(timeout=8)
            self.assertEqual(result.status_code,409,result.text)
            self.assertIsNone(self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone())
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(tenant,)).fetchone()[0],0)
            fresh=self._review();self.assertNotEqual(review['commitment'],fresh['commitment'])
            self.assertEqual(fresh['target']['campus_name'],'Fictional Changed Campus')
            self.assertIn('Fictional Changed Campus',fresh['actor']['seat'])
            self.assertEqual(self._confirm(fresh).status_code,200)
            observations.append({'case':'campus-name-first-arrival-wait','stale_status':409,'stale_created_row':False,'fresh_status':200})

    def test_http_final_retains_both_scope_locks_through_receipt_and_posture(self):
        self._sign_in();review=self._review();cookie=dict(self.client.cookies)
        reached=Event();release=Event();opened=[];original=console_api.recorded_episode
        def paused(cur,**kwargs):
            receipt=original(cur,**kwargs);opened.append(cur.connection);reached.set()
            if not release.wait(8):raise RuntimeError('Reviewer synchronization timeout')
            return receipt
        def send():
            with TestClient(app,cookies=cookie) as client:
                return client.post('/api/console/send-posture/freeze',json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
        with self._connection() as campus,self._connection() as global_writer,ThreadPoolExecutor(max_workers=3) as pool,patch.object(console_api,'recorded_episode',paused):
            final=pool.submit(send);self.assertTrue(reached.wait(5))
            campus_future=pool.submit(set_freeze,campus,tenant_id=T1,frozen=False,actor_ref='fictional-later-campus',reason='Fictional later lift.')
            global_future=pool.submit(set_freeze,global_writer,tenant_id=None,frozen=True,actor_ref='fictional-later-global',reason='Fictional later global stop.')
            try:
                self._wait_for_blocker(campus,opened[0]);self._wait_for_blocker(global_writer,opened[0])
                self.assertFalse(campus_future.done());self.assertFalse(global_future.done())
            finally:release.set()
            result=final.result(timeout=8);campus_future.result(timeout=8);global_future.result(timeout=8)
        try:
            self.assertEqual(result.status_code,200,result.text);body=result.json()
            self.assertTrue(body['posture']['frozen_for_campus']);self.assertFalse(body['posture']['frozen_globally'])
            self.assertEqual(body['episode']['actor_ref'],review['actor']['handle'])
            self.assertEqual(body['episode']['reason'],review['proposal']['reason'])
            self.assertFalse(self._frozen())
            self.assertTrue(self.conn.execute("SELECT (value->>'frozen')::boolean FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()[0])
            observations.append({'case':'final-locks-through-result','both_waits_measured':True,'result_status':200,'result_precedes_later_writers':True})
        finally:set_freeze(self.conn,tenant_id=None,frozen=False,actor_ref='fictional-fixture',reason='Fictional cleanup.')

    @classmethod
    def tearDownClass(cls):
        Path(__file__).with_name('observations.json').write_text(json.dumps(observations,indent=2)+'\n')
        FreezeReview.tearDownClass.__func__(cls)
