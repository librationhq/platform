"""Three Holds confirmations on real fictional PostgreSQL; no handoff claim."""
import unittest
from packages.spine.tests import db_util, test_console_holds as base
from packages.spine.tests.test_console_holds import TENANT, RIVAL, HANDLE

class HoldsReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_holds_fixture(cls)
    tearDownClass = classmethod(base.Holds.tearDownClass.__func__)
    _card = base.Holds._card
    _audience = base.Holds._audience
    _live_notice = base.Holds._live_notice
    _task = base.Holds._task
    _sign_in = base.Holds._sign_in
    _post = base.Holds._post

    def setUp(self):
        self._sign_in()

    def _fixture(self, act):
        card=self._card()
        if act=='stale_resolve':
            target=self._task(card)
            path=f'/api/console/stale/{target}/resolve'
        else:
            self._audience(card)
            target=self._live_notice(card) if act=='notice_resolve' else card
            path=(f'/api/console/notices/{target}/resolve' if act=='notice_resolve'
                  else f'/api/console/cards/{card}/audiences/0/discharge')
        return card,target,path

    def _review(self,path,reason='  Reviewed this exact obligation.  '):
        response=self.client.post(path+'-review',json={'reason':reason})
        self.assertEqual(response.status_code,200,response.text)
        return response.json()

    def _final(self,path,review,**changes):
        return self.client.post(path,json=dict(reason=review['proposal']['reason'],
            review_commitment=review['commitment'],**changes))

    def _state(self,act,card,target):
        if act=='audience_discharge':
            return self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s',(card,)).fetchone()[0]
        if act=='notice_resolve':
            return self.conn.execute('SELECT state FROM spine.notices WHERE notice_id=%s',(target,)).fetchone()[0]
        return self.conn.execute('SELECT resolved_at FROM spine.escalation_tasks WHERE task_id=%s',(target,)).fetchone()[0]

    def test_reason_only_can_no_longer_discharge(self):
        card,target,path=self._fixture('audience_discharge')
        self.assertEqual(self.client.post(path,json={'reason':'Unreviewed.'}).status_code,422)
        self.assertEqual(self._state('audience_discharge',card,target),'unserved')

    def test_reason_only_can_no_longer_end_notice(self):
        card,target,path=self._fixture('notice_resolve')
        self.assertEqual(self.client.post(path,json={'reason':'Unreviewed.'}).status_code,422)
        self.assertEqual(self._state('notice_resolve',card,target),'notice_active')

    def test_reason_only_can_no_longer_resolve_task(self):
        card,target,path=self._fixture('stale_resolve')
        self.assertEqual(self.client.post(path,json={'reason':'Unreviewed.'}).status_code,422)
        self.assertIsNone(self._state('stale_resolve',card,target))

    def test_prepare_is_read_only_and_final_records_exact_result(self):
        for act,before,after in [('audience_discharge','unserved','discharged'),
                                  ('notice_resolve','notice_active','notice_resolved'),
                                  ('stale_resolve',None,'resolved')]:
            with self.subTest(act=act):
                card,target,path=self._fixture(act)
                identity=self.client.get('/api/console/session').json()
                review=self._review(path)
                self.assertEqual(review['format'],'holds-action-review/v1')
                self.assertEqual(review['act'],act)
                self.assertEqual(set(review['actor']),{'operator_id','tenant_id','handle','display_name','seat'})
                self.assertEqual(review['actor']['handle'],HANDLE)
                self.assertEqual(self._state(act,card,target),before)
                response=self._final(path,review)
                self.assertEqual(response.status_code,200,response.text)
                result=response.json();self.assertEqual(result['format'],'holds-action-result/v1')
                self.assertEqual(result['act'],act)
                self.assertEqual(result['reason'],review['proposal']['reason'])
                if act=='stale_resolve':
                    self.assertIsNotNone(self._state(act,card,target))
                    self.assertEqual(result['resolved_by'],HANDLE)
                    self.assertFalse(result['stale_pending'])
                else:
                    self.assertEqual(self._state(act,card,target),after)
                    row=self.conn.execute('SELECT payload,created_at FROM spine.event_staging WHERE staging_id=%s',
                        (result['record']['staging_id'],)).fetchone()
                    self.assertEqual(row[0]['_actor'],{'type':'human','ref':HANDLE})
                    self.assertEqual(row[0]['reason'],result['recorded_reason'])
                    self.assertEqual(row[1].isoformat(),result['record']['at'])
                self.assertEqual(self._final(path,review).status_code,409)

    def _connection(self):
        import psycopg
        from packages.spine.tests import db_util
        c=psycopg.connect(db_util.DSN,autocommit=True)
        c.execute("SELECT set_config('app.tenant_id',%s,false)",(TENANT,))
        c.execute("SET statement_timeout='6000ms'")
        return c

    def _wait_for_blocker(self, waiting, blocker):
        import time
        end=time.monotonic()+4
        while time.monotonic()<end:
            if blocker.info.backend_pid in self.conn.execute('SELECT pg_blocking_pids(%s)',
                (waiting.info.backend_pid,)).fetchone()[0]:return
            time.sleep(.01)
        self.fail('Expected the real PostgreSQL lock wait')

    def _http_wait(self,path,review,blocker,*,expires=False,change=None,prepare=False):
        from contextlib import contextmanager
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event
        import time
        from unittest.mock import patch
        from fastapi.testclient import TestClient
        from packages.spine.api import console_api,session
        from packages.spine.api.app import app
        cookie=dict(self.client.cookies);opened=[];entered=Event();clock=[time.time()]
        original=console_api.tenant_connection;verify=session._verify_token
        @contextmanager
        def connection(tenant):
            with original(tenant) as c:
                c.execute("SET LOCAL statement_timeout='6000ms'")
                opened.append(c);entered.set();yield c
        def verify_at(token):
            with patch.object(session.time,'time',return_value=clock[0]):return verify(token)
        def send():
            with TestClient(app,cookies=cookie,raise_server_exceptions=False) as client:
                body={'reason':review['proposal']['reason']}
                if not prepare:body['review_commitment']=review['commitment']
                return client.post(path+('-review' if prepare else ''),json=body)
        with ThreadPoolExecutor(max_workers=1) as pool,patch.object(console_api,'tenant_connection',connection),patch.object(session,'_verify_token',side_effect=verify_at):
            future=pool.submit(send)
            try:
                self.assertTrue(entered.wait(4));self._wait_for_blocker(opened[0],blocker)
                if expires:clock[0]+=session.SESSION_TTL_SECONDS+1
                if change:change()
            finally:blocker.commit()
            return future.result(timeout=8)

    def test_exact_reason_target_and_commitment_binding(self):
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            with self.subTest(act=act):
                card,target,path=self._fixture(act);review=self._review(path)
                for body in [dict(reason=review['proposal']['reason'].strip(),review_commitment=review['commitment']),
                    dict(reason=review['proposal']['reason'],review_commitment='0'*64)]:
                    self.assertEqual(self.client.post(path,json=body).status_code,409)
                other=self._fixture(act)[2]
                self.assertEqual(self._final(other,review).status_code,409)
                self.assertEqual(self._final(path,review).status_code,200)

    def test_session_expiry_after_every_business_and_directory_lock(self):
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            for parent in (False,True):
                for prepare in (False,True):
                    with self.subTest(act=act,parent=parent,prepare=prepare):
                        card,target,path=self._fixture(act);review=self._review(path)
                        with self._connection() as blocker:
                            blocker.execute('BEGIN')
                            if parent and act=='stale_resolve':sql='SELECT 1 FROM spine.cards WHERE card_id=%s FOR UPDATE';params=(card,)
                            elif parent or act=='audience_discharge':sql='SELECT 1 FROM spine.audiences WHERE card_id=%s FOR UPDATE';params=(card,)
                            elif act=='notice_resolve':sql='SELECT 1 FROM spine.notices WHERE notice_id=%s FOR UPDATE';params=(target,)
                            else:sql='SELECT 1 FROM spine.escalation_tasks WHERE task_id=%s FOR UPDATE';params=(target,)
                            blocker.execute(sql,params)
                            response=self._http_wait(path,review,blocker,expires=True,prepare=prepare)
                        self.assertEqual(response.status_code,401,response.text)
                        self.assertEqual(self._state(act,card,target),None if act=='stale_resolve' else 'unserved' if act=='audience_discharge' else 'notice_active')
        for table,column in [('operators','operator_id'),('tenants','tenant_id')]:
            card,target,path=self._fixture('stale_resolve');review=self._review(path)
            with self._connection() as blocker:
                blocker.execute('BEGIN');blocker.execute(f'SELECT 1 FROM spine.{table} WHERE {column}=%s FOR UPDATE',
                    (review['actor'][column],))
                response=self._http_wait(path,review,blocker,expires=True)
            self.assertEqual(response.status_code,401,response.text)

    def test_changed_actor_disabled_actor_and_valid_wait_control(self):
        for change,expected in [('renamed',409),('disabled',401),('none',200)]:
            for act in ('audience_discharge','notice_resolve','stale_resolve'):
                with self.subTest(act=act,change=change):
                    card,target,path=self._fixture(act);review=self._review(path);actor=review['actor']
                    with self._connection() as blocker:
                        blocker.execute('BEGIN')
                        clause="display_name='Changed Fictional Seat'" if change=='renamed' else 'active=false' if change=='disabled' else 'active=active'
                        blocker.execute(f'UPDATE spine.operators SET {clause} WHERE operator_id=%s',(actor['operator_id'],))
                        response=self._http_wait(path,review,blocker)
                    try:self.assertEqual(response.status_code,expected,response.text)
                    finally:self.conn.execute('UPDATE spine.operators SET active=true,display_name=%s WHERE operator_id=%s',(actor['display_name'],actor['operator_id']))

    def test_full_actor_and_key_changes_refuse_old_review(self):
        import os
        from unittest.mock import patch
        from packages.spine.api import session
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            card,target,path=self._fixture(act);review=self._review(path)
            old=self.conn.execute('SELECT display_name FROM spine.tenants WHERE tenant_id=%s',(TENANT,)).fetchone()[0]
            self.conn.execute("UPDATE spine.tenants SET display_name='Changed Fictional Campus' WHERE tenant_id=%s",(TENANT,))
            try:self.assertEqual(self._final(path,review).status_code,409)
            finally:self.conn.execute('UPDATE spine.tenants SET display_name=%s WHERE tenant_id=%s',(old,TENANT))
            with patch.dict(os.environ,SPINE_SESSION_SECRET='different-fictional-key'):
                self.client.cookies.clear();self.client.cookies.set(session.SESSION_COOKIE,session.mint_token(review['actor']['operator_id'],TENANT))
                self.assertEqual(self._final(path,review).status_code,409)
            self._sign_in()

    def test_configured_uuid_spelling_is_exact_actor_identity(self):
        import os
        from unittest.mock import patch
        from packages.spine.api import session
        # Original fixture UUID includes hex letters, so uppercase is a real difference.
        self.assertNotEqual(TENANT,TENANT.upper())
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            card,target,path=self._fixture(act)
            with patch.dict(os.environ,SPINE_TENANT_ID=TENANT.upper()):
                self._sign_in();review=self._review(path)
                self.assertEqual(review['actor']['tenant_id'],TENANT.upper())
                self.assertEqual(self._final(path,review).status_code,200)
                self.client.cookies.set(session.SESSION_COOKIE,session.mint_token(review['actor']['operator_id'],RIVAL))
                self.assertEqual(self.client.post(path+'-review',json={'reason':'Other campus.'}).status_code,401)
            self._sign_in()

    def test_reason_predicates_and_recorded_python_representation(self):
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            card,target,path=self._fixture(act)
            for reason in ('','x'*(513 if act=='stale_resolve' else 2001)):
                self.assertEqual(self.client.post(path+'-review',json={'reason':reason}).status_code,422)
            self.assertEqual(self.client.post(path+'-review',json={'reason':'   '}).status_code,409 if act=='stale_resolve' else 422)
            reason='\u0085 Reason\nwith existing raw controls. \u0085' if act=='stale_resolve' else '\ufeff  Exact decoded reason.  '
            review=self._review(path,reason)
            self.assertEqual(review['proposal']['reason'],reason)
            if act!='stale_resolve':self.assertEqual(review['proposal']['recorded_reason'],reason.strip())
            result=self._final(path,review);self.assertEqual(result.status_code,200,result.text)
            self.assertEqual(result.json()['reason'],reason)

    def _delivery(self,notice,person='fictional-recipient',state='queued',conn=None):
        return (conn or self.conn).execute('INSERT INTO spine.delivery_projections '
            '(tenant_id,notice_id,recipient_ref,channel,state,endpoint) VALUES (%s,%s,%s,\'sms\',%s,\'555-0101\') RETURNING delivery_id',
            (TENANT,notice,person,state)).fetchone()[0]

    def test_notice_queued_set_binding_started_rows_and_atomic_events(self):
        card,notice,path=self._fixture('notice_resolve')
        first=self._delivery(notice);self._delivery(notice,'already-started','sending')
        review=self._review(path)
        self.assertEqual(review['target']['queued_rows_to_withdraw'],1)
        self.assertIsNone(review['target']['words']['body'])
        self.assertIsNotNone(review['target']['words']['refusal'])
        self.conn.execute("UPDATE spine.delivery_projections SET state='sending' WHERE delivery_id=%s",(first,))
        self._delivery(notice,'new-same-count')
        fresh=self._review(path)
        self.assertEqual(fresh['target'],review['target'])
        self.assertNotEqual(fresh['commitment'],review['commitment'])
        self.assertEqual(self._final(path,review).status_code,409)
        result=self._final(path,fresh);self.assertEqual(result.status_code,200,result.text)
        self.assertEqual(result.json()['held_rows_withdrawn'],1)
        self.assertEqual(self.conn.execute("SELECT state,count(*) FROM spine.delivery_projections WHERE notice_id=%s GROUP BY state ORDER BY state",(notice,)).fetchall(),[('endpoint_suppressed',1),('sending',2)])
        self.assertEqual(self.conn.execute("SELECT literal,count(*) FROM spine.event_staging WHERE card_id=%s GROUP BY literal ORDER BY literal",(card,)).fetchall(),[('delivery.endpoint_suppressed',1),('notice.resolved',1)])

    def test_expiry_after_delivery_lock_and_material_notice_audience_changes(self):
        card,notice,path=self._fixture('notice_resolve');delivery=self._delivery(notice);review=self._review(path)
        with self._connection() as blocker:
            blocker.execute('BEGIN');blocker.execute('SELECT 1 FROM spine.delivery_projections WHERE delivery_id=%s FOR UPDATE',(delivery,))
            response=self._http_wait(path,review,blocker,expires=True)
        self.assertEqual(response.status_code,401,response.text)
        self.conn.execute("UPDATE spine.notices SET owner_ref='another-fictional-seat' WHERE notice_id=%s",(notice,))
        self.assertEqual(self._final(path,review).status_code,409)
        review=self._review(path)
        self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
        self.assertEqual(self._final(path,review).status_code,409)

    def test_task_secondary_set_and_cardless_results(self):
        card,task,path=self._fixture('stale_resolve');second=self._task(card,kind='approval_waiting')
        review=self._review(path);self.assertTrue(review['proposal']['stale_pending'])
        from packages.spine.api import console_api
        console_api.resolve_stale_task(self.conn,tenant_id=TENANT,task_id=second,actor_ref=HANDLE,reason='Handled another clock.')
        self.assertEqual(self._final(path,review).status_code,409)
        self.assertEqual(self._final(path,self._review(path)).status_code,200)
        task=self._task(None);path=f'/api/console/stale/{task}/resolve';review=self._review(path)
        self.assertIsNone(review['target']['task']['card_id']);self.assertIsNone(review['proposal']['stale_pending'])
        result=self._final(path,review);self.assertEqual(result.status_code,200,result.text)
        self.assertIsNone(result.json()['stale_pending'])

    def test_result_mismatch_rolls_back_state_event_and_delivery_changes(self):
        from unittest.mock import patch
        from packages.spine.api import console_api
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        for act,name in [('audience_discharge','discharge_audience'),('notice_resolve','resolve_notice'),('stale_resolve','resolve_stale_task')]:
            card,target,path=self._fixture(act)
            if act=='notice_resolve':self._delivery(target)
            review=self._review(path);original=getattr(console_api,name)
            def corrupted(*args,**kwargs):
                out=original(*args,**kwargs)
                return tuple(out[:-1])+(None,) if act=='stale_resolve' else dict(out,_record=None)
            with patch.object(console_api,name,side_effect=corrupted),TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
                response=client.post(path,json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
            self.assertEqual(response.status_code,500,response.text)
            self.assertEqual(self._state(act,card,target),None if act=='stale_resolve' else 'unserved' if act=='audience_discharge' else 'notice_active')
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],0)
            if act=='notice_resolve':self.assertEqual(self.conn.execute('SELECT state FROM spine.delivery_projections WHERE notice_id=%s',(target,)).fetchone()[0],'queued')

    def test_unsupported_repeatable_read_refuses_without_mutation(self):
        from contextlib import contextmanager
        from unittest.mock import patch
        from packages.spine.api import console_api
        from packages.spine.console.holds_review import REVIEW_REFUSED
        original=console_api._conn
        locked=console_api.locked_holds_review
        observed=[]
        @contextmanager
        def connection(tenant):
            with original() as conn:
                conn.execute("SET default_transaction_isolation TO 'repeatable read'")
                with conn.transaction():
                    yield conn
        @contextmanager
        def observe_isolation(conn,**kwargs):
            isolation=conn.execute('SHOW transaction_isolation').fetchone()[0]
            try:
                with locked(conn,**kwargs) as review:
                    yield review
            except ValueError as exc:
                observed.append((isolation,str(exc)))
                raise
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            card,target,path=self._fixture(act)
            with patch.object(console_api,'tenant_connection',connection), \
                    patch.object(console_api,'locked_holds_review',observe_isolation):
                response=self.client.post(path+'-review',json={'reason':'A bounded review.'})
            self.assertEqual(response.status_code,409,response.text)
            # The helper itself must reject the actual unsupported isolation;
            # a later owner-guard refusal alone is not this witness.
            self.assertEqual(observed[-1],('repeatable read',REVIEW_REFUSED))
            self.assertEqual(self._state(act,card,target),None if act=='stale_resolve'
                else 'unserved' if act=='audience_discharge' else 'notice_active')
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',
                (card,)).fetchone()[0],0)
        self.assertEqual(len(observed),3)

    def _new_child(self,act,card,target,conn):
        if act=='audience_discharge':
            return conn.execute("INSERT INTO spine.notices (tenant_id,card_id,audience_idx,owner_ref) VALUES (%s,%s,0,'fictional-seat') RETURNING notice_id",(TENANT,card)).fetchone()[0]
        if act=='notice_resolve':return self._delivery(target,'concurrent-child',conn=conn)
        return conn.execute("INSERT INTO spine.escalation_tasks (tenant_id,card_id,kind) VALUES (%s,%s,'new-fk-probe') RETURNING task_id",(TENANT,card)).fetchone()[0]

    def test_committed_insert_during_parent_wait_invalidates_review(self):
        # NO KEY UPDATE blocks our FOR UPDATE while allowing FK KEY SHARE.
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            with self.subTest(act=act):
                card,target,path=self._fixture(act);review=self._review(path)
                table,key,value=('audiences','card_id',card) if act=='audience_discharge' else ('notices','notice_id',target) if act=='notice_resolve' else ('cards','card_id',card)
                with self._connection() as blocker,self._connection() as writer:
                    blocker.execute('BEGIN');blocker.execute(f'SELECT 1 FROM spine.{table} WHERE {key}=%s FOR NO KEY UPDATE',(value,))
                    response=self._http_wait(path,review,blocker,change=lambda:self._new_child(act,card,target,writer))
                self.assertEqual(response.status_code,409,response.text)
                self.assertEqual(self._state(act,card,target),None if act=='stale_resolve' else 'unserved' if act=='audience_discharge' else 'notice_active')

    def test_parent_update_lock_fences_later_insert_until_our_commit(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event
        from unittest.mock import patch
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.console import holds_review
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            with self.subTest(act=act):
                card,target,path=self._fixture(act);review=self._review(path)
                reached=Event();release=Event();locked=[];original=holds_review.locked_actor
                def paused(cur,**kwargs):
                    locked.append(cur.connection);reached.set()
                    if not release.wait(5):raise RuntimeError('test wait expired')
                    return original(cur,**kwargs)
                def final():
                    with TestClient(app,cookies=dict(self.client.cookies)) as client:
                        return client.post(path,json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
                with self._connection() as writer,ThreadPoolExecutor(max_workers=2) as pool,patch.object(holds_review,'locked_actor',side_effect=paused):
                    writer.execute('BEGIN')
                    future=pool.submit(final)
                    try:
                        self.assertTrue(reached.wait(4))
                        inserting=pool.submit(self._new_child,act,card,target,writer)
                        self._wait_for_blocker(writer,locked[0])
                    finally:release.set()
                    response=future.result(timeout=8);inserting.result(timeout=8)
                    writer.rollback()  # This is an FK lock witness, not new send authority.
                self.assertEqual(response.status_code,200,response.text)

    def test_same_target_concurrent_confirmations_record_only_one_act(self):
        from concurrent.futures import ThreadPoolExecutor
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            card,target,path=self._fixture(act);review=self._review(path);cookies=dict(self.client.cookies)
            def final():
                with TestClient(app,cookies=cookies) as client:
                    return client.post(path,json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
            with ThreadPoolExecutor(max_workers=2) as pool:
                a=pool.submit(final);b=pool.submit(final);responses=[a.result(timeout=8),b.result(timeout=8)]
            self.assertEqual(sorted(r.status_code for r in responses),[200,409])
            if act!='stale_resolve':self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],1)

    def test_two_task_reviews_refuse_changed_secondary_state_then_finish(self):
        from concurrent.futures import ThreadPoolExecutor
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        card,task,path=self._fixture('stale_resolve');other=self._task(card,kind='another-clock')
        second=f'/api/console/stale/{other}/resolve';reviews=[self._review(path),self._review(second)]
        cookies=dict(self.client.cookies)
        def final(i):
            with TestClient(app,cookies=cookies) as client:
                return client.post([path,second][i],json={'reason':reviews[i]['proposal']['reason'],'review_commitment':reviews[i]['commitment']})
        with ThreadPoolExecutor(max_workers=2) as pool:
            a=pool.submit(final,0);b=pool.submit(final,1);responses=[a.result(timeout=8),b.result(timeout=8)]
        self.assertEqual(sorted(r.status_code for r in responses),[200,409])
        still=[path,second][next(i for i,r in enumerate(responses) if r.status_code==409)]
        self.assertEqual(self._final(still,self._review(still)).status_code,200)
        self.assertEqual(self.conn.execute('SELECT stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),(False,))

    def test_supported_internal_open_waits_without_cycle_and_preserves_new_debt(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event
        from unittest.mock import patch
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        from packages.spine.api import console_api
        from packages.spine.console import holds_review
        import sys
        escalation=sys.modules['packages.spine.escalation']
        card,task,path=self._fixture('stale_resolve');review=self._review(path)
        reached=Event();release=Event();locked=[];original=holds_review.locked_actor
        def pause(cur,**kwargs):
            locked.append(cur.connection);reached.set()
            if not release.wait(5):raise RuntimeError('test wait expired')
            return original(cur,**kwargs)
        def final():
            with TestClient(app,cookies=dict(self.client.cookies)) as client:
                return client.post(path,json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
        with self._connection() as writer,ThreadPoolExecutor(max_workers=2) as pool,patch.object(holds_review,'locked_actor',side_effect=pause):
            a=pool.submit(final)
            try:
                self.assertTrue(reached.wait(4))
                b=pool.submit(escalation._open,writer,tenant_id=TENANT,card_id=card,kind='new-supported-clock',literal='notice.stale_escalated',payload={})
                self._wait_for_blocker(writer,locked[0])
            finally:release.set()
            response=a.result(timeout=8);created=b.result(timeout=8)
        self.assertEqual(response.status_code,200,response.text)
        self.assertFalse(response.json()['stale_pending'])
        self.assertEqual(created,1)
        self.assertEqual(self.conn.execute('SELECT stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),(True,))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.escalation_tasks WHERE card_id=%s AND resolved_at IS NULL',(card,)).fetchone()[0],1)

    def test_flat_misses_cookieless_and_extra_identity_are_refused(self):
        from uuid import uuid4
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            card,target,path=self._fixture(act)
            self.assertEqual(self.client.post(path+'-review',json={'reason':'No supplied actor.','actor_ref':HANDLE}).status_code,422)
            self.client.cookies.clear()
            self.assertEqual(self.client.post(path+'-review',json={'reason':'No cookie.'}).status_code,401)
            self._sign_in()
            missing=path.replace(target,str(uuid4()))
            expected=409 if act=='stale_resolve' else 404
            absent=self.client.post(missing+'-review',json={'reason':'Missing target.'})
            self.assertEqual(absent.status_code,expected)
            rivalcard=self._card(conn=self.rival,tenant=RIVAL)
            if act=='audience_discharge':
                self._audience(rivalcard,conn=self.rival,tenant=RIVAL);rival=rivalcard
            elif act=='notice_resolve':
                self._audience(rivalcard,conn=self.rival,tenant=RIVAL);rival=self._live_notice(rivalcard,conn=self.rival,tenant=RIVAL)
            else:rival=self._task(rivalcard,conn=self.rival,tenant=RIVAL)
            cross=self.client.post(path.replace(target,rival)+'-review',json={'reason':'Missing target.'})
            self.assertEqual((cross.status_code,cross.json()),(absent.status_code,absent.json()))

    def test_existing_terminal_hold_witness_now_refuses(self):
        # The predecessor defect witness now requires the committed-state floor.
        base.Holds.test_cross_table_terminal_holds_refuse_and_roll_back(self)

    _holds=base.Holds._holds

    def test_changed_target_after_wait_does_not_mask_expired_session(self):
        for act in ('audience_discharge','notice_resolve','stale_resolve'):
            card,target,path=self._fixture(act);review=self._review(path)
            with self._connection() as blocker:
                blocker.execute('BEGIN')
                if act=='audience_discharge':blocker.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
                elif act=='notice_resolve':blocker.execute("UPDATE spine.notices SET state='expired' WHERE notice_id=%s",(target,))
                else:blocker.execute("UPDATE spine.escalation_tasks SET resolved_at=now(),resolved_by='fictional-seat',resolution_note='Handled previously.' WHERE task_id=%s",(target,))
                result=self._http_wait(path,review,blocker,expires=True)
            self.assertEqual(result.status_code,401,result.text)

    def test_returned_stage_identifies_actual_insert_despite_prior_matching_stage(self):
        from psycopg.types.json import Jsonb
        for act in ('audience_discharge','notice_resolve'):
            card,target,path=self._fixture(act);review=self._review(path)
            actor=review['actor']['handle'];reason=review['proposal']['recorded_reason']
            payload={'reason':reason,'_actor':{'type':'human','ref':actor}}
            if act=='audience_discharge':literal='protect.obligation_discharged';payload.update(audience_ref='0',ratified_by=actor)
            else:literal='notice.resolved';payload.update(notice_id=target,actor_ref=actor,held_rows_withdrawn=0)
            prior=self.conn.execute('INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) VALUES (%s,%s,%s,%s) RETURNING staging_id',
                (TENANT,card,literal,Jsonb(payload))).fetchone()[0]
            result=self._final(path,review);self.assertEqual(result.status_code,200,result.text)
            self.assertNotEqual(result.json()['record']['staging_id'],str(prior))
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal=%s',(TENANT,card,literal)).fetchone()[0],2)

    def test_direct_two_task_resolvers_clear_after_the_last_closure(self):
        # Force both old task updates before either card predicate; a corrected
        # second resolver instead visibly waits for the first task-set lock.
        from concurrent.futures import ThreadPoolExecutor
        from contextlib import contextmanager
        from threading import Event
        import time,sys
        card,first,path=self._fixture('stale_resolve');second=self._task(card,kind='second-direct-clock')
        entered=[Event(),Event()];finished=[Event(),Event()];allow_update=Event();allow_commit=Event()
        class Cursor:
            def __init__(self,cur,i):self.cur=cur;self.i=i
            def __getattr__(self,name):return getattr(self.cur,name)
            def execute(self,sql,params=None):
                special='UPDATE spine.cards c SET stale_pending = false' in sql
                if special:
                    entered[self.i].set()
                    if not allow_update.wait(5):raise RuntimeError('test update wait expired')
                result=self.cur.execute(sql,params)
                if special:
                    finished[self.i].set()
                    if not allow_commit.wait(5):raise RuntimeError('test commit wait expired')
                return result
        class Connection:
            def __init__(self,c,i):self.c=c;self.i=i
            def transaction(self):return self.c.transaction()
            @contextmanager
            def cursor(self):
                with self.c.cursor() as cur:yield Cursor(cur,self.i)
        with self._connection() as a,self._connection() as b,ThreadPoolExecutor(max_workers=2) as pool:
            def resolve(c,i,task):
                return sys.modules['packages.spine.escalation'].resolve_stale_task(Connection(c,i),
                    tenant_id=TENANT,task_id=task,actor_ref=HANDLE,reason='Answered this independent task.')
            fa=pool.submit(resolve,a,0,first)
            try:
                self.assertTrue(entered[0].wait(4))
                fb=pool.submit(resolve,b,1,second)
                end=time.monotonic()+4;serialized=False
                while time.monotonic()<end:
                    blocked=self.conn.execute('SELECT pg_blocking_pids(%s)',(b.info.backend_pid,)).fetchone()[0]
                    if a.info.backend_pid in blocked:serialized=True;break
                    if entered[1].is_set():break
                    time.sleep(.01)
                self.assertTrue(serialized or entered[1].is_set())
                allow_update.set()
                if not serialized:
                    self.assertTrue(finished[0].wait(4));self.assertTrue(finished[1].wait(4))
            finally:allow_update.set();allow_commit.set()
            self.assertIsNone(fa.result(timeout=8));self.assertIsNone(fb.result(timeout=8))
        self.assertEqual(self.conn.execute('SELECT stale_pending,(SELECT count(*) FROM spine.escalation_tasks WHERE card_id=%s AND resolved_at IS NULL) FROM spine.cards WHERE card_id=%s',(card,card)).fetchone(),(False,0))
        self.assertEqual(self.conn.execute('SELECT resolved_by,resolution_note FROM spine.escalation_tasks WHERE task_id=ANY(%s::uuid[]) ORDER BY task_id',([first,second],)).fetchall(),[(HANDLE,'Answered this independent task.')]*2)

    def test_discharge_preparation_itself_refuses_every_in_flight_state(self):
        from packages.spine.statespec.model import NOTICE_IN_FLIGHT
        for state in sorted(s.value for s in NOTICE_IN_FLIGHT):
            card=self._card();self._audience(card);self._live_notice(card,state=state)
            response=self.client.post(f'/api/console/cards/{card}/audiences/0/discharge-review',json={'reason':'Review the current obligation.'})
            self.assertEqual(response.status_code,409,response.text)
            self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s',(card,)).fetchone(),('unserved',))

    def test_direct_resolution_refuses_new_membership_after_parent_wait(self):
        from concurrent.futures import ThreadPoolExecutor
        import sys
        resolve=sys.modules['packages.spine.escalation'].resolve_stale_task
        card,task,path=self._fixture('stale_resolve')
        with self._connection() as blocker,self._connection() as resolver,self._connection() as writer,ThreadPoolExecutor(max_workers=1) as pool:
            blocker.execute('BEGIN');blocker.execute('SELECT 1 FROM spine.cards WHERE card_id=%s FOR NO KEY UPDATE',(card,))
            future=pool.submit(resolve,resolver,tenant_id=TENANT,task_id=task,actor_ref=HANDLE,reason='Resolve the named clock.')
            try:
                self._wait_for_blocker(resolver,blocker)
                self._new_child('stale_resolve',card,task,writer)
            finally:blocker.commit()
            with self.assertRaisesRegex(ValueError,'task set changed'):future.result(timeout=8)
        self.assertIsNone(self._state('stale_resolve',card,task))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.escalation_tasks WHERE card_id=%s AND resolved_at IS NULL',(card,)).fetchone()[0],2)

    def test_supported_open_started_first_finishes_then_direct_resolution_refuses_changed_set(self):
        from concurrent.futures import ThreadPoolExecutor
        import sys
        escalation=sys.modules['packages.spine.escalation']
        card,task,path=self._fixture('stale_resolve')
        with self._connection() as blocker,self._connection() as opener,self._connection() as resolver,ThreadPoolExecutor(max_workers=2) as pool:
            blocker.execute('BEGIN');blocker.execute('SELECT 1 FROM spine.cards WHERE card_id=%s FOR NO KEY UPDATE',(card,))
            opening=pool.submit(escalation._open,opener,tenant_id=TENANT,card_id=card,kind='concurrent-supported-clock',literal='notice.stale_escalated',payload={'probe':True})
            try:
                self._wait_for_blocker(opener,blocker)
                resolving=pool.submit(escalation.resolve_stale_task,resolver,tenant_id=TENANT,task_id=task,actor_ref=HANDLE,reason='Resolve the named clock.')
                self._wait_for_blocker(resolver,blocker)
            finally:blocker.commit()
            self.assertEqual(opening.result(timeout=8),1)
            with self.assertRaisesRegex(ValueError,'task set changed'):resolving.result(timeout=8)
        self.assertIsNone(self._state('stale_resolve',card,task))
        tasks=self.conn.execute('SELECT task_id FROM spine.escalation_tasks WHERE card_id=%s AND resolved_at IS NULL ORDER BY task_id',(card,)).fetchall()
        for row in tasks:escalation.resolve_stale_task(self.conn,tenant_id=TENANT,task_id=str(row[0]),actor_ref=HANDLE,reason='Reviewed the current clock.')
        self.assertEqual(self.conn.execute('SELECT stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),(False,))

    def test_direct_helper_requires_transaction_and_preserves_unique_open_dedup(self):
        import sys
        escalation=sys.modules['packages.spine.escalation']
        card,task,path=self._fixture('stale_resolve')
        with self.conn.cursor() as cur:
            with self.assertRaisesRegex(ValueError,'enclosing transaction'):
                escalation.lock_stale_resolution(cur,tenant_id=TENANT,task_id=task)
        self.assertEqual(escalation._open(self.conn,tenant_id=TENANT,card_id=card,kind='waiting_card',literal='report.stale_escalated',payload={'probe':True}),0)
        self.assertIsNone(escalation.resolve_stale_task(self.conn,tenant_id=TENANT,task_id=task,actor_ref=HANDLE,reason='Preserve the default direct result.'))
