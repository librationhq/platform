"""Campus freeze review binding on a real, fictional local PostgreSQL."""
import unittest
from packages.spine.tests import db_util, test_console_freeze as fixtures
from packages.spine.tests import test_approval_review as approval

class FreezeReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        fixtures.prepare_freeze_fixture(cls)
    tearDownClass=classmethod(fixtures.FreezeRoute.tearDownClass.__func__)
    setUp=fixtures.FreezeRoute.setUp
    _switch=fixtures.FreezeRoute._switch
    _episodes=fixtures.FreezeRoute._episodes
    _frozen=fixtures.FreezeRoute._frozen
    _sign_in=fixtures.FreezeRoute._sign_in

    def test_reason_only_cannot_stop_campus_without_review(self):
        self._sign_in();before=self._episodes()
        response=self.client.post('/api/console/send-posture/freeze',json={'reason':'The proposal was never reviewed.'})
        self.assertEqual(response.status_code,422,response.text)
        self.assertFalse(self._frozen());self.assertEqual(self._episodes(),before)

    def test_equivalent_uuid_configuration_preserves_review_and_both_actual_acts(self):
        import os
        from unittest.mock import patch
        from packages.spine.tests.test_console_freeze import T1
        tenant = 'abcdefab-0000-4000-8000-000000000001'
        self.conn.execute('INSERT INTO spine.tenants '
            '(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
            (tenant,'fictional-canonical-campus','Fictional Canonical Campus'))
        self.conn.execute('INSERT INTO spine.operators '
            '(tenant_id,handle,display_name,password_hash) '
            'SELECT %s,handle,display_name,password_hash FROM spine.operators '
            "WHERE tenant_id=%s AND handle='dean-rivera'", (tenant,T1))
        for spelling in (tenant.upper(), tenant):
            with patch.dict(os.environ, SPINE_TENANT_ID=spelling):
                identity = self._sign_in().json()
                self.assertEqual(identity['tenant_id'], spelling)
                for act in ('freeze','lift'):
                    review = self._review(act)
                    self.assertEqual(review['target']['tenant_id'], spelling)
                    self.assertEqual(review['actor'], identity)
                    # A different UUID remains a different authority scope.
                    with patch.dict(os.environ, SPINE_TENANT_ID=T1):
                        self.assertEqual(self._confirm(review).status_code, 401)
                    response = self._confirm(review)
                    self.assertEqual(response.status_code, 200, response.text)
                    result = response.json()
                    self.assertEqual(result['target'], review['target'])
                    self.assertEqual(result['episode']['tenant_id'], spelling)
                    self.assertEqual(result['episode']['actor_ref'], identity['handle'])
                    self.assertEqual(result['episode']['reason'], review['proposal']['reason'])
                    self.assertEqual(result['episode']['action'], 'frozen' if act=='freeze' else 'unfrozen')
            rows = self.conn.execute('SELECT action,actor_ref,reason FROM '
                'spine.send_freeze_episodes WHERE tenant_id=%s ORDER BY episode_seq',
                (tenant,)).fetchall()
            pair = [('frozen',identity['handle'],'  Fictional exact grounds.  '),
                    ('unfrozen',identity['handle'],'  Fictional exact grounds.  ')]
            self.assertEqual(rows, pair if spelling==tenant.upper() else pair+pair)
            self.assertFalse(self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze '
                'WHERE tenant_id=%s', (tenant,)).fetchone()[0])

    _connection=approval.ApprovalReview._connection
    _wait_for_blocker=approval.ApprovalReview._wait_for_blocker

    def _review(self, act='freeze', reason='  Fictional exact grounds.  '):
        path='/api/console/send-posture/freeze'+('/lift' if act=='lift' else '')+'-review'
        response=self.client.post(path,json={'reason':reason})
        self.assertEqual(response.status_code,200,response.text)
        return response.json()

    def _confirm(self, review, **changes):
        path='/api/console/send-posture/freeze'+('/lift' if review['act']=='lift' else '')
        return self.client.post(path,json=dict(reason=review['proposal']['reason'],
            review_commitment=review['commitment'],**changes))

    def _set(self, conn, frozen, tenant=None):
        from packages.spine.notify.freeze import set_freeze
        from packages.spine.tests.test_console_freeze import T1
        set_freeze(conn,tenant_id=T1 if tenant=='campus' else tenant,frozen=frozen,
                   actor_ref='fictional-fixture',reason='Fictional concurrency exercise.')

    def test_both_reviews_read_only_and_exact_one_episode_receipt(self):
        from packages.spine.tests.test_console_freeze import T1
        from uuid import UUID
        identity=self._sign_in().json()
        for act in ('freeze','lift'):
            before=self._episodes();review=self._review(act)
            self.assertEqual(self._episodes(),before)
            self.assertEqual(review['actor'],identity)
            self.assertEqual(set(review),{'format','act','target','current','proposal','actor','commitment'})
            self.assertEqual(review['format'],'campus-send-review/v1')
            self.assertEqual(review['target']['tenant_id'],T1)
            self.assertEqual(review['proposal']['reason'],'  Fictional exact grounds.  ')
            self.assertEqual(review['current']['frozen_for_campus'],act=='lift')
            self.assertEqual(review['proposal']['frozen_for_campus'],act=='freeze')
            if act=='lift':
                self.assertEqual(review['current']['campus_stop']['actor_ref'],identity['handle'])
                self.assertEqual(review['current']['campus_stop']['reason'],'  Fictional exact grounds.  ')
            else:self.assertIsNone(review['current']['campus_stop'])
            response=self._confirm(review);self.assertEqual(response.status_code,200,response.text)
            result=response.json();episode=result['episode'];UUID(episode['episode_id'])
            self.assertEqual(result['format'],'campus-send-result/v1');self.assertEqual(result['act'],act)
            self.assertEqual(result['target'],review['target'])
            self.assertEqual(episode['action'],'frozen' if act=='freeze' else 'unfrozen')
            self.assertEqual(episode['actor_ref'],identity['handle']);self.assertEqual(episode['reason'],review['proposal']['reason'])
            self.assertEqual(episode['tenant_id'],T1);self.assertEqual(episode['scope'],'tenant')
            persisted=self.conn.execute('SELECT actor_ref,reason,at FROM spine.send_freeze_episodes WHERE episode_id=%s',(episode['episode_id'],)).fetchone()
            self.assertEqual(persisted[:2],(identity['handle'],review['proposal']['reason']))
            self.assertEqual(persisted[2].isoformat(),episode['at'])
            self.assertEqual(len(self._episodes()),len(before)+1)
            self.assertEqual(self._confirm(review).status_code,409)
            self.assertEqual(len(self._episodes()),len(before)+1)

    def test_campus_lift_under_global_freeze_remains_eligible_and_honest(self):
        self._sign_in();self._set(self.conn,True,'campus');self._set(self.conn,True)
        try:
            review=self._review('lift')
            self.assertTrue(review['current']['frozen_globally']);self.assertFalse(review['proposal']['sends_open'])
            response=self._confirm(review);self.assertEqual(response.status_code,200,response.text)
            self.assertFalse(response.json()['posture']['sends_open'])
            self.assertFalse(response.json()['posture']['frozen_for_campus'])
            self.assertEqual(response.json()['episode']['action'],'unfrozen')
            self.assertNotEqual(response.json()['episode']['actor_ref'],response.json()['posture']['thrown_by'])
        finally:self._set(self.conn,False)

    def test_raw_reason_and_commitment_tampering_do_not_record(self):
        self._sign_in();review=self._review();before=self._episodes()
        for body in ({'reason':review['proposal']['reason'].strip(),'review_commitment':review['commitment']},
                     {'reason':review['proposal']['reason'],'review_commitment':'0'*64}):
            response=self.client.post('/api/console/send-posture/freeze',json=body)
            self.assertEqual(response.status_code,409,response.text)
        self.assertEqual(self._episodes(),before);self.assertFalse(self._frozen())
        for extra in ({'actor_ref':'forged'},{'tenant_id':'00000000-0000-0000-0000-000000000001'}):
            response=self.client.post('/api/console/send-posture/freeze-review',json=dict(reason='Fictional grounds.',**extra))
            self.assertEqual(response.status_code,422,response.text)
        long=self._review(reason='x'*512)
        self.assertEqual(self._confirm(long).status_code,200)
        self.assertEqual(self.client.post('/api/console/send-posture/freeze/lift-review',json={'reason':'x'*513}).status_code,422)

    def test_campus_and_global_ABA_versions_invalidate_equal_public_review(self):
        self._sign_in()
        for scope in ('campus',None):
            review=self._review()
            self._set(self.conn,True,scope);self._set(self.conn,False,scope)
            fresh=self._review(reason=review['proposal']['reason'])
            self.assertEqual({k:v for k,v in review.items() if k!='commitment'},
                             {k:v for k,v in fresh.items() if k!='commitment'})
            self.assertNotEqual(review['commitment'],fresh['commitment'])
            before=self._episodes();self.assertEqual(self._confirm(review).status_code,409)
            self.assertEqual(self._episodes(),before)
        self.assertEqual(self._confirm(fresh).status_code,200)

    def test_full_identity_and_binding_key_changes_refuse_old_review(self):
        import os
        from unittest.mock import patch
        from packages.spine.api import session
        from packages.spine.tests.test_console_freeze import T1
        self._sign_in();review=self._review();actor=review['actor']
        self._sign_in(handle='ops-lead');self.assertEqual(self._confirm(review).status_code,409);self._sign_in()
        for table,key,column,value in (('operators','operator_id','display_name','Fictional Renamed Seat'),
                ('operators','operator_id','handle','fictional-renamed-handle'),
                ('tenants','tenant_id','display_name','Fictional Renamed Campus')):
            rowid=actor['operator_id'] if table=='operators' else T1
            before=self.conn.execute(f'SELECT {column} FROM spine.{table} WHERE {key}=%s',(rowid,)).fetchone()[0]
            self.conn.execute(f'UPDATE spine.{table} SET {column}=%s WHERE {key}=%s',(value,rowid))
            try:self.assertEqual(self._confirm(review).status_code,409)
            finally:self.conn.execute(f'UPDATE spine.{table} SET {column}=%s WHERE {key}=%s',(before,rowid))
        with patch.dict(os.environ,SPINE_SESSION_SECRET='rotated-fictional-session-key'):
            self.client.cookies.clear();self.client.cookies.set(session.SESSION_COOKIE,session.mint_token(actor['operator_id'],T1))
            self.assertEqual(self._confirm(review).status_code,409)
        self.assertFalse(self._frozen())

    def _http_wait(self, review, blocker, *, expires=False, prepare=False):
        from concurrent.futures import ThreadPoolExecutor
        from contextlib import contextmanager
        from threading import Event
        from unittest.mock import patch
        import time
        from fastapi.testclient import TestClient
        from packages.spine.api import console_api,session
        from packages.spine.api.app import app
        cookie=dict(self.client.cookies);entered=Event();opened=[];clock=[time.time()]
        original_conn=console_api.tenant_connection;original_verify=session._verify_token
        @contextmanager
        def connection(tenant_id):
            with original_conn(tenant_id) as conn:
                opened.append(conn);entered.set();yield conn
        def verify(token):
            with patch.object(session.time,'time',return_value=clock[0]):return original_verify(token)
        def send():
            with TestClient(app,cookies=cookie) as client:
                path='/api/console/send-posture/freeze'+('/lift' if review['act']=='lift' else '')
                body={'reason':review['proposal']['reason']}
                if prepare:path+='-review'
                else:body['review_commitment']=review['commitment']
                return client.post(path,json=body)
        with ThreadPoolExecutor(max_workers=1) as pool,patch.object(console_api,'tenant_connection',connection),patch.object(session,'_verify_token',side_effect=verify):
            future=pool.submit(send)
            try:
                self.assertTrue(entered.wait(5));self._wait_for_blocker(opened[0],blocker)
                if expires:clock[0]+=session.SESSION_TTL_SECONDS+1
            finally:blocker.commit()
            return future.result(timeout=8)

    def test_session_expires_after_each_real_dependency_lock_in_both_phases(self):
        from packages.spine.notify.freeze import lock_freeze_scope
        from packages.spine.tests.test_console_freeze import T1
        # Ensure the campus row exists without retaining a stop.
        if self._switch() is None:self._set(self.conn,True,'campus');self._set(self.conn,False,'campus')
        for act in ('freeze','lift'):
            if act=='lift':self._set(self.conn,True,'campus')
            for prepare in (True,False):
                for kind in ('global_scope','campus_scope','global_row','campus_row','operator','tenant'):
                    with self.subTest(act=act,prepare=prepare,lock=kind):
                        self._sign_in();review=self._review(act);before=self._episodes()
                        with self._connection() as blocker:
                            blocker.execute('BEGIN')
                            if kind.endswith('_scope'):
                                with blocker.cursor() as cur:lock_freeze_scope(cur,None if kind=='global_scope' else T1)
                            elif kind=='global_row':blocker.execute("SELECT 1 FROM spine.send_policy WHERE policy_key='global_send_freeze' FOR UPDATE")
                            elif kind=='campus_row':blocker.execute('SELECT 1 FROM spine.tenant_send_freeze WHERE tenant_id=%s FOR UPDATE',(T1,))
                            elif kind=='operator':blocker.execute('SELECT 1 FROM spine.operators WHERE operator_id=%s FOR UPDATE',(review['actor']['operator_id'],))
                            else:blocker.execute('SELECT 1 FROM spine.tenants WHERE tenant_id=%s FOR UPDATE',(T1,))
                            response=self._http_wait(review,blocker,expires=True,prepare=prepare)
                        self.assertEqual(response.status_code,401,response.text);self.assertEqual(self._episodes(),before)

    def test_actor_disable_rename_and_valid_wait_control(self):
        for change in ('disabled','renamed','none'):
            self._sign_in();review=self._review();actor=review['actor'];before=self._episodes()
            with self._connection() as blocker:
                blocker.execute('BEGIN')
                clause='active=false' if change=='disabled' else "display_name='Fictional Changed Seat'" if change=='renamed' else 'active=active'
                blocker.execute(f'UPDATE spine.operators SET {clause} WHERE operator_id=%s',(actor['operator_id'],))
                response=self._http_wait(review,blocker)
            try:
                self.assertEqual(response.status_code,401 if change=='disabled' else 409 if change=='renamed' else 200,response.text)
                if change!='none':self.assertEqual(self._episodes(),before)
            finally:self.conn.execute('UPDATE spine.operators SET active=true,display_name=%s WHERE operator_id=%s',(actor['display_name'],actor['operator_id']))

    def test_duplicate_concurrent_final_has_one_actual_episode(self):
        from concurrent.futures import ThreadPoolExecutor
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        for act in ('freeze','lift'):
            self._sign_in();review=self._review(act);before=self._episodes();cookie=dict(self.client.cookies)
            def send(_):
                with TestClient(app,cookies=cookie) as client:
                    return client.post('/api/console/send-posture/freeze'+('/lift' if act=='lift' else ''),json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
            with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(send,range(2)))
            self.assertEqual(sorted(r.status_code for r in results),[200,409],[r.text for r in results])
            self.assertEqual(len(self._episodes()),len(before)+1)
            success=next(r.json() for r in results if r.status_code==200)
            self.assertIsNotNone(self.conn.execute('SELECT 1 FROM spine.send_freeze_episodes WHERE episode_id=%s',(success['episode']['episode_id'],)).fetchone())

    def test_same_transaction_prior_episodes_are_below_exact_receipt_boundary(self):
        from contextlib import contextmanager
        from unittest.mock import patch
        from uuid import UUID
        from packages.spine.api import console_api, session
        from packages.spine.console.freeze_review import locked_freeze_review
        self._sign_in()
        cookie=self.client.cookies.get(session.SESSION_COOKIE)
        operator=session.require_operator(cookie)
        body=console_api.FreezeIn(reason='  Fictional exact grounds.  ',review_commitment='0'*64)
        original=console_api.tenant_connection;observed={}
        @contextmanager
        def connection(tenant_id):
            # Create a real owner first. Earlier episodes and the reviewed
            # final act share its actual transaction; no ambient unit is adopted.
            with original(tenant_id) as conn:
                self._set(conn,True,'campus');self._set(conn,False,'campus')
                observed['start']=conn.execute('SELECT now()').fetchone()[0]
                observed['prior']=conn.execute('SELECT episode_id FROM spine.send_freeze_episodes').fetchall()
                with locked_freeze_review(conn,tenant_id=tenant_id,frozen=True,reason=body.reason,
                        actor=session._whoami(operator).model_dump(),already_there=console_api._already_there,
                        reauthorize=lambda:(session._whoami(session._require_operator_in_transaction(conn,cookie)).model_dump(),session._secret())) as (review,_):
                    observed['review']=review
                    body.review_commitment=review['commitment']
                yield conn
                self.assertTrue(conn.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant_id,)).fetchone()[0])
        with patch.object(console_api,'tenant_connection',connection):
            result=console_api.console_throw_freeze(body=body,operator=operator,session_cookie=cookie)
        episode=result['episode']
        self.assertNotIn((UUID(episode['episode_id']),),observed['prior'])
        self.assertEqual(episode['at'],observed['start'].isoformat())
        self.assertEqual(episode['reason'],observed['review']['proposal']['reason'])
        self.assertTrue(self._frozen())

    def test_schema_failure_and_receipt_failure_roll_back_switch_and_episode(self):
        from unittest.mock import patch
        from packages.spine.api import console_api
        self._sign_in();review=self._review();before=self._episodes()
        self.conn.execute("CREATE OR REPLACE FUNCTION pg_temp.fail_freeze_episode() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Fictional episode failure'; END $$")
        self.conn.execute('CREATE TRIGGER freeze_review_failure BEFORE INSERT ON spine.send_freeze_episodes FOR EACH ROW EXECUTE FUNCTION pg_temp.fail_freeze_episode()')
        try:
            response=self._confirm(review);self.assertEqual(response.status_code,409,response.text)
            self.assertNotIn('CONTEXT',response.text);self.assertFalse(self._frozen());self.assertEqual(self._episodes(),before)
        finally:self.conn.execute('DROP TRIGGER freeze_review_failure ON spine.send_freeze_episodes')
        with patch.object(console_api,'recorded_episode',side_effect=RuntimeError('Fictional result verification failure')):
            with self.assertRaises(RuntimeError):self._confirm(review)
        self.assertFalse(self._frozen());self.assertEqual(self._episodes(),before)

    def _new_campus(self):
        from uuid import uuid4
        from packages.spine.tests.test_console_freeze import T1
        tenant=str(uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES (%s,%s,%s,true)',
                          (tenant,'fictional-'+tenant,'Fictional Fresh Campus'))
        self.conn.execute("INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash) SELECT %s,handle,display_name,password_hash FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",(tenant,T1))
        return tenant

    def test_absent_campus_review_and_first_insert_bind_version_and_identity(self):
        import os
        from unittest.mock import patch
        tenant=self._new_campus()
        with patch.dict(os.environ,SPINE_TENANT_ID=tenant):
            self._sign_in();review=self._review()
            self.assertEqual(review['target'],{'tenant_id':tenant,'campus_name':'Fictional Fresh Campus'})
            self.assertEqual(review['actor']['tenant_id'],tenant)
            self.assertIsNone(self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone())
            response=self._confirm(review);self.assertEqual(response.status_code,200,response.text)
            self.assertEqual(response.json()['episode']['tenant_id'],tenant)
            self.assertEqual(self.conn.execute('SELECT frozen,version FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone(),(True,1))
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(tenant,)).fetchone()[0],1)

    def test_writer_commit_while_final_waits_refuses_changed_campus_or_global(self):
        for scope in ('campus',None):
            self._sign_in();review=self._review()
            with self._connection() as blocker:
                blocker.execute('BEGIN');self._set(blocker,True,scope)
                response=self._http_wait(review,blocker)
            try:
                self.assertEqual(response.status_code,409,response.text)
                self.assertNotEqual(self._switch()[1] if self._switch() else None,review['actor']['handle'])
            finally:self._set(self.conn,False,scope)

    def test_target_and_global_writers_wait_but_other_campus_proceeds(self):
        from concurrent.futures import ThreadPoolExecutor
        from packages.spine.console.freeze_review import locked_freeze_review
        from packages.spine.api.console_api import _already_there
        from packages.spine.tests.test_console_freeze import T1
        other=self._new_campus();actor=self._sign_in().json()
        with self._connection() as reader,self._connection() as campus,self._connection() as global_writer,self._connection() as cross:
            cross.execute("SELECT set_config('app.tenant_id',%s,false)",(other,))
            with ThreadPoolExecutor(max_workers=3) as pool:
                with locked_freeze_review(reader,tenant_id=T1,frozen=True,reason='Fictional locked proposal.',
                        actor=actor,reauthorize=lambda:(actor,b'fictional-binding-key'),already_there=_already_there):
                    campus_future=pool.submit(self._set,campus,True,'campus')
                    global_future=pool.submit(self._set,global_writer,True)
                    cross_future=pool.submit(self._set,cross,True,other)
                    self._wait_for_blocker(campus,reader);self._wait_for_blocker(global_writer,reader)
                    cross_future.result(timeout=5)
                    self.assertFalse(campus_future.done());self.assertFalse(global_future.done())
                campus_future.result(timeout=8);global_future.result(timeout=8)
        self._set(self.conn,False,'campus');self._set(self.conn,False)
