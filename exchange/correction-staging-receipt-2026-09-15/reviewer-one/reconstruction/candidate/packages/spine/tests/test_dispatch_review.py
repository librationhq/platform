"""R6 dispatch review: real HTTP, real local PostgreSQL, fictional campus."""
import unittest
from datetime import datetime, timedelta, timezone

from packages.spine.assign.store import assign_card
from packages.spine.tests.test_console_dispatch import Dispatch, TENANT, HANDLE


class DispatchReview(unittest.TestCase):
    setUpClass = classmethod(Dispatch.setUpClass.__func__)
    tearDownClass = classmethod(Dispatch.tearDownClass.__func__)
    _card = Dispatch._card
    _page = Dispatch._page
    def _sign_in(self):
        from packages.spine.tests.test_console_dispatch import PW
        self.client.cookies.clear()
        response = self.client.post('/api/console/session/login',
            json={'handle':HANDLE,'password':PW})
        self.assertEqual(response.status_code,200,response.text)
    _page_row = Dispatch._page_row
    _assignment_row = Dispatch._assignment_row
    _staged = Dispatch._staged

    def _assignment(self, assignee=HANDLE):
        card = self._card()
        now = datetime.now(timezone.utc)
        assignment = assign_card(self.conn, tenant_id=TENANT, card_id=card,
            assignee_ref=assignee, assigned_by=HANDLE, now=now,
            ack_deadline=now + timedelta(minutes=30))
        return card, assignment

    def test_missing_review_cannot_acknowledge_page(self):
        page = self._page()
        self._sign_in()
        response = self.client.post(f"/api/console/pages/{page}/acknowledge", json={})
        self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual(self._page_row(page), (None, None))

    def _review(self, url, proposal=None):
        response = self.client.post(url + '-review', json=proposal or {})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _confirm(self, url, reviewed, **changes):
        return self.client.post(url, json={**reviewed['proposal'],
            'review_commitment': reviewed['commitment'], **changes})

    def _count(self, card):
        with self.conn.cursor() as cur:
            cur.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s',
                        (TENANT, card))
            return cur.fetchone()[0]

    def test_all_five_acts_require_review_and_preparation_is_read_only(self):
        self._sign_in()
        card, assignment = self._assignment()
        page = self._page()
        fresh = self._card()
        cases = [
            (f'/api/console/pages/{page}/acknowledge', {}, 'page_ack'),
            (f'/api/console/assignments/{assignment}/acknowledge', {}, 'assignment_ack'),
            (f'/api/console/assignments/{assignment}/acknowledge-on-behalf', {'reason':'  Desk confirmed  '}, 'on_behalf'),
            (f'/api/console/assignments/{assignment}/reassign', {'reason':'Desk change','assignee_ref':'grounds-night','ack_minutes':45}, 'reassign'),
            (f'/api/console/cards/{fresh}/assign', {'assignee_ref':'grounds-night','ack_minutes':30}, 'assign'),
        ]
        before = self._count(card)
        for url, proposal, act in cases:
            with self.subTest(act=act):
                refused = self.client.post(url, json=proposal)
                self.assertEqual(refused.status_code, 422, refused.text)
                reviewed = self._review(url, proposal)
                self.assertEqual(reviewed['proposal'], proposal)
                self.assertEqual(reviewed['act'], act)
                self.assertEqual(set(reviewed['actor']),
                    {'operator_id','handle','display_name','tenant_id','seat'})
                self.assertEqual(reviewed['actor']['handle'], HANDLE)
                self.assertEqual(len(reviewed['commitment']), 64)
                if reviewed['target']['assignment'] is not None:
                    self.assertEqual(set(reviewed['target']['assignment']),
                        {'assignment_id','card_id','assignee_ref','assigned_at','ack_deadline','state'})
        self.assertEqual(self._count(card), before)
        self.assertIsNone(self._assignment_row(fresh))
        self.assertEqual(self._page_row(page), (None,None))
        self.assertEqual(self._assignment_row(card)[1], 'assigned')

    def test_roundtrip_five_acts_and_exact_actor_attribution(self):
        self._sign_in()
        page = self._page()
        url = f'/api/console/pages/{page}/acknowledge'
        response = self._confirm(url, self._review(url))
        self.assertEqual(response.json(), {'page_id':page,'acknowledged_by':HANDLE})
        card, assignment = self._assignment()
        url = f'/api/console/assignments/{assignment}/acknowledge'
        response = self._confirm(url, self._review(url))
        self.assertEqual(response.json()['acknowledged_by'], HANDLE)
        self.assertEqual(self._assignment_row(card)[1], 'assignee_acknowledged')
        card, assignment = self._assignment('facilities-day')
        url = f'/api/console/assignments/{assignment}/acknowledge-on-behalf'
        reason = '  Desk reached the assignee  '
        response = self._confirm(url, self._review(url, {'reason':reason}))
        self.assertEqual(response.json()['on_behalf_of'], 'facilities-day')
        self.assertEqual(response.json()['acknowledged_by'], HANDLE)
        events = self._staged('assign.acknowledged_on_behalf','reason',reason)
        self.assertEqual(len(events),1)
        self.assertEqual(events[0]['_actor'],{'type':'human','ref':HANDLE})
        self.assertEqual(events[0]['for'],'facilities-day')
        card = self._card()
        proposal = {'assignee_ref':HANDLE,'ack_minutes':45}
        url = f'/api/console/cards/{card}/assign'
        response = self._confirm(url, self._review(url,proposal))
        self.assertEqual(response.status_code,200,response.text)
        assigned = response.json()['assignment_id']
        row = self._assignment_row(card)
        self.assertEqual((row[5]-row[4]).total_seconds(),45*60)
        url = f'/api/console/assignments/{assigned}/reassign'
        response = self._confirm(url,self._review(url,{
            'assignee_ref':'grounds-night','ack_minutes':15,'reason':'Shift changed'}))
        self.assertEqual(response.status_code,200,response.text)
        self.assertNotEqual(response.json()['assignment_id'],assigned)
        self.assertEqual(response.json()['reassigned_by'],HANDLE)
        self.assertEqual(self._count(card),3)

    def test_strict_minutes_reason_and_identity_edges(self):
        self._sign_in()
        card = self._card()
        url = f'/api/console/cards/{card}/assign'
        for value in (True,False,'30',30.0,1.5,0,-1,525601):
            for suffix in ('','-review'):
                body = dict(assignee_ref=HANDLE,ack_minutes=value)
                if not suffix:
                    body['review_commitment']='0'*64
                response=self.client.post(url+suffix,json=body)
                self.assertEqual(response.status_code,422,(value,response.text))
        for minutes in (1,525600):
            self._review(url,dict(assignee_ref=HANDLE,ack_minutes=minutes))
        _, assignment = self._assignment()
        for act in ('reassign','acknowledge-on-behalf'):
            url=f'/api/console/assignments/{assignment}/{act}'
            base={'assignee_ref':HANDLE,'ack_minutes':30} if act=='reassign' else {}
            for reason in ('','\u200b','\n', 'x\ny'):
                response=self.client.post(url+'-review',json={**base,'reason':reason})
                self.assertEqual(response.status_code,422,response.text)
        page=self._page()
        for suffix in ('','-review'):
            response=self.client.post(f'/api/console/pages/{page}/acknowledge'+suffix,
                json={'actor':HANDLE,'review_commitment':'0'*64} if not suffix else {'actor':HANDLE})
            self.assertEqual(response.status_code,422,response.text)

    def test_exact_page_target_and_all_returned_context_changes_refuse(self):
        self._sign_in()
        page=self._page()
        url=f'/api/console/pages/{page}/acknowledge'
        reviewed=self._review(url)
        other=self._page()
        self.assertEqual(self._confirm(f'/api/console/pages/{other}/acknowledge',reviewed).status_code,409)
        for column, expression in [('contact_ref',"'oncall-day'"),
                ('stale_sealed_at','now()'),('subject_id','gen_random_uuid()'),
                ('ack_deadline',"ack_deadline + interval '1 minute'")]:
            reviewed=self._review(url)
            with self.conn.cursor() as cur:
                cur.execute(f'UPDATE spine.pages SET {column}={expression} WHERE page_id=%s',(page,))
            refused=self._confirm(url,reviewed)
            self.assertEqual(refused.status_code,409,refused.text)
            self.assertEqual(self._page_row(page),(None,None))

    def test_proposal_changes_and_live_assignment_fields_refuse(self):
        self._sign_in()
        card, assignment=self._assignment()
        url=f'/api/console/assignments/{assignment}/reassign'
        proposal=dict(assignee_ref='grounds-night',ack_minutes=30,reason='Shift changed')
        reviewed=self._review(url,proposal)
        for change in ({'reason':'Shift changed '},{'ack_minutes':31},{'assignee_ref':HANDLE},
                       {'review_commitment':'0'*64}):
            response=self._confirm(url,reviewed,**change)
            self.assertEqual(response.status_code,409,response.text)
        for column, expression in [('assigned_by',"'facilities-day'"),
                                  ('ack_deadline',"ack_deadline + interval '1 minute'")]:
            reviewed=self._review(url,proposal)
            with self.conn.cursor() as cur:
                cur.execute(f'UPDATE spine.assignment_states SET {column}={expression} '
                            'WHERE assignment_id=%s',(assignment,))
            self.assertEqual(self._confirm(url,reviewed).status_code,409)
        self.assertEqual(self._count(card),1)

    def test_card_state_and_active_assignment_replacement_refuse_old_review(self):
        from packages.spine.assign.store import reassign
        self._sign_in()
        card, assignment=self._assignment()
        url=f'/api/console/assignments/{assignment}/acknowledge'
        reviewed=self._review(url)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET protect='impact_assessing' WHERE card_id=%s",(card,))
        self.assertEqual(self._confirm(url,reviewed).status_code,409)
        reviewed=self._review(url)
        now=datetime.now(timezone.utc)
        replacement=reassign(self.conn,tenant_id=TENANT,card_id=card,
            new_assignee_ref='grounds-night',by=HANDLE,reason='Shift change',
            now=now,ack_deadline=now+timedelta(minutes=30))
        refused=self._confirm(url,reviewed)
        self.assertEqual(refused.status_code,409,refused.text)
        with self.conn.cursor() as cur:
            cur.execute('SELECT state,acknowledged_at FROM spine.assignment_states '
                        'WHERE assignment_id=%s',(replacement,))
            self.assertEqual(cur.fetchone(),('assigned',None))

    def test_changed_cookie_actor_directory_and_key_are_not_rebound(self):
        import os
        from unittest.mock import patch
        from packages.spine.api import session
        self._sign_in()
        page=self._page()
        url=f'/api/console/pages/{page}/acknowledge'
        reviewed=self._review(url)
        with self.conn.cursor() as cur:
            cur.execute('SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle=%s',
                        (TENANT,'grounds-night'))
            other=str(cur.fetchone()[0])
        self.client.cookies.clear()
        self.client.cookies.set(session.SESSION_COOKIE,session.mint_token(other,TENANT))
        self.assertEqual(self._confirm(url,reviewed).status_code,409)
        self._sign_in()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.operators SET display_name='Renamed Seat' "
                        'WHERE tenant_id=%s AND handle=%s',(TENANT,HANDLE))
        try:
            self.assertEqual(self._confirm(url,reviewed).status_code,409)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.operators SET display_name='Dean Rivera' "
                            'WHERE tenant_id=%s AND handle=%s',(TENANT,HANDLE))
        with patch.dict(os.environ,SPINE_SESSION_SECRET='rotated-fictional-test-key'):
            self.client.cookies.clear()
            self.client.cookies.set(session.SESSION_COOKIE,
                session.mint_token(reviewed['actor']['operator_id'],TENANT))
            self.assertEqual(self._confirm(url,reviewed).status_code,409)
        self.assertEqual(self._page_row(page),(None,None))

    def test_proposed_seat_disabled_or_replaced_refuses_assignment(self):
        self._sign_in()
        card=self._card()
        url=f'/api/console/cards/{card}/assign'
        proposal=dict(assignee_ref='grounds-night',ack_minutes=30)
        reviewed=self._review(url,proposal)
        with self.conn.cursor() as cur:
            cur.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle=%s',
                        (TENANT,'grounds-night'))
        try:
            response=self._confirm(url,reviewed)
            self.assertEqual(response.status_code,409,response.text)
        finally:
            with self.conn.cursor() as cur:
                cur.execute('UPDATE spine.operators SET active=true WHERE tenant_id=%s AND handle=%s',
                            (TENANT,'grounds-night'))
        with self.conn.cursor() as cur:
            cur.execute('UPDATE spine.operators SET operator_id=gen_random_uuid() '
                        'WHERE tenant_id=%s AND handle=%s',(TENANT,'grounds-night'))
        self.assertEqual(self._confirm(url,reviewed).status_code,409)
        self.assertIsNone(self._assignment_row(card))

    def test_staging_failure_rolls_back_the_existing_business_act(self):
        import psycopg
        self._sign_in()
        card=self._card()
        url=f'/api/console/cards/{card}/assign'
        reviewed=self._review(url,dict(assignee_ref=HANDLE,ack_minutes=30))
        with self.conn.cursor() as cur:
            cur.execute("CREATE FUNCTION pg_temp.refuse_dispatch_event() RETURNS trigger "
                        "LANGUAGE plpgsql AS $$ BEGIN IF NEW.literal = 'assign.assigned' "
                        "THEN RAISE EXCEPTION 'fictional dispatch staging failure'; END IF; "
                        "RETURN NEW; END $$")
            cur.execute("CREATE TRIGGER dispatch_event_failure BEFORE INSERT ON "
                        "spine.event_staging FOR EACH ROW EXECUTE FUNCTION "
                        "pg_temp.refuse_dispatch_event()")
        try:
            with self.assertRaises(psycopg.errors.RaiseException):
                self._confirm(url,reviewed)
            self.assertIsNone(self._assignment_row(card))
            self.assertEqual(self._count(card),0)
        finally:
            with self.conn.cursor() as cur:
                cur.execute('DROP TRIGGER dispatch_event_failure ON spine.event_staging')
        self.assertEqual(self._confirm(url,reviewed).status_code,200)

    def test_two_concurrent_reassignments_one_review_record_one_intended_act(self):
        from concurrent.futures import ThreadPoolExecutor
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        self._sign_in()
        card, assignment=self._assignment()
        url=f'/api/console/assignments/{assignment}/reassign'
        reviewed=self._review(url,dict(assignee_ref='grounds-night',ack_minutes=30,reason='Shift change'))
        cookie=dict(self.client.cookies)
        def send():
            with TestClient(app,cookies=cookie) as client:
                return client.post(url,json={**reviewed['proposal'],'review_commitment':reviewed['commitment']})
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(lambda _:send(),range(2)))
        self.assertEqual(sorted(r.status_code for r in results),[200,409],[r.text for r in results])
        self.assertEqual(self._count(card),3)
        with self.conn.cursor() as cur:
            cur.execute('SELECT state,count(*) FROM spine.assignment_states WHERE card_id=%s GROUP BY state',(card,))
            self.assertEqual(dict(cur.fetchall()),{'assigned':1,'reassigned':1})

    def test_real_card_lock_wait_expiry_refuses_and_valid_control_succeeds(self):
        import threading
        import time
        import psycopg
        from unittest.mock import patch
        from packages.spine.api import session
        from packages.spine.tests import db_util
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        for expires,disabled in ((True,False),(False,False),(False,True)):
            with self.subTest(expires=expires,disabled=disabled):
                self._sign_in()
                card=self._card()
                url=f'/api/console/cards/{card}/assign'
                reviewed=self._review(url,dict(assignee_ref=HANDLE,ack_minutes=30))
                cookie=dict(self.client.cookies)
                blocker=psycopg.connect(db_util.DSN)
                blocker.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR UPDATE',(card,))
                outcome=[]
                clock=[time.time()]
                original=session._verify_token
                calls=[]
                def verify(token):
                    with patch.object(session.time,'time',return_value=clock[0]):
                        result=original(token)
                    calls.append(result)
                    return result
                def send():
                    try:
                        with TestClient(app,cookies=cookie) as client:
                            outcome.append(client.post(url,json={**reviewed['proposal'],'review_commitment':reviewed['commitment']}))
                    except BaseException as error:
                        outcome.append(error)
                thread=threading.Thread(target=send)
                try:
                    with patch.object(session,'_verify_token',side_effect=verify):
                        thread.start()
                        blocked=False
                        for _ in range(100):
                            with self.conn.cursor() as cur:
                                cur.execute("SELECT EXISTS (SELECT 1 FROM pg_stat_activity WHERE "
                                            "wait_event_type='Lock' AND query LIKE 'SELECT card_id, base,%')")
                                blocked=cur.fetchone()[0]
                            if blocked:
                                break
                            time.sleep(.02)
                        self.assertTrue(blocked,'request never waited on actual card lock')
                        if expires:
                            clock[0]+=session.SESSION_TTL_SECONDS+1
                        if disabled:
                            with self.conn.cursor() as cur:
                                cur.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s',
                                            (reviewed['actor']['operator_id'],))
                        blocker.rollback()
                        thread.join(10)
                    self.assertFalse(thread.is_alive())
                    self.assertEqual(len(outcome),1)
                    if isinstance(outcome[0],BaseException):
                        raise outcome[0]
                    self.assertIsNotNone(calls[0])
                    self.assertGreaterEqual(len(calls),2)
                    self.assertEqual(outcome[0].status_code,401 if expires or disabled else 200,outcome[0].text)
                    self.assertEqual(self._count(card),0 if expires or disabled else 1)
                finally:
                    blocker.rollback()
                    blocker.close()
                    thread.join(10)
                    if disabled:
                        with self.conn.cursor() as cur:
                            cur.execute('UPDATE spine.operators SET active=true WHERE operator_id=%s',
                                        (reviewed['actor']['operator_id'],))

    def _workorder(self,card,state='status_synced',closed_by=None):
        import uuid
        import json
        with self.conn.cursor() as cur:
            cur.execute('INSERT INTO spine.work_orders (tenant_id,card_id,state,their_ref,'
                        'idempotency_key,packet_sha256) VALUES (%s,%s,%s,%s,%s,%s) RETURNING wo_id',
                        (TENANT,card,state,'fictional-work-order',str(uuid.uuid4()),'f'*64))
            wo=str(cur.fetchone()[0])
            if closed_by:
                cur.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) "
                            "VALUES (%s,%s,'workorder.closed',%s)",
                            (TENANT,card,json.dumps({'wo_id':wo,'_actor':{'type':'system_job','ref':closed_by}})))
            return wo

    def test_ack_review_exactly_states_existing_workorder_catchup_result(self):
        self._sign_in()
        for state,closer,result in [(None,None,'acknowledged'),
                ('linked',None,'acknowledged'),('status_synced',None,'in_progress'),
                ('closed','workorder.close','acknowledged'),
                ('closed','workorder.record_poll','work_done')]:
            with self.subTest(state=state,closer=closer):
                card,assignment=self._assignment()
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.cards SET base='active',resolve='owner_assigned' "
                                'WHERE card_id=%s',(card,))
                if state:
                    self._workorder(card,state,closer)
                url=f'/api/console/assignments/{assignment}/acknowledge'
                reviewed=self._review(url)
                self.assertEqual(reviewed['target']['resolve_after'],result)
                response=self._confirm(url,reviewed)
                self.assertEqual(response.status_code,200,response.text)
                with self.conn.cursor() as cur:
                    cur.execute('SELECT resolve FROM spine.cards WHERE card_id=%s',(card,))
                    self.assertEqual(cur.fetchone()[0],result)

    def test_ack_catchup_inputs_changed_after_review_refuse(self):
        self._sign_in()
        card,assignment=self._assignment()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base='active',resolve='owner_assigned' WHERE card_id=%s",(card,))
        url=f'/api/console/assignments/{assignment}/acknowledge'
        reviewed=self._review(url)
        wo=self._workorder(card,'status_synced')
        self.assertEqual(self._confirm(url,reviewed).status_code,409)
        reviewed=self._review(url)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.work_orders SET state='closed' WHERE wo_id=%s",(wo,))
        self.assertEqual(self._confirm(url,reviewed).status_code,409)
        reviewed=self._review(url)
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) "
                        "VALUES (%s,%s,'workorder.closed',jsonb_build_object('wo_id',%s::text," 
                        "'_actor',jsonb_build_object('type','system_job','ref','workorder.record_poll')))",
                        (TENANT,card,wo))
        self.assertEqual(self._confirm(url,reviewed).status_code,409)
        self.assertEqual(self._assignment_row(card)[1],'assigned')

    def test_locks_hold_reviewed_inputs_through_final_store_write(self):
        import threading
        import psycopg
        from unittest.mock import patch
        from fastapi.testclient import TestClient
        from packages.spine.api import console_api
        from packages.spine.api.app import app
        from packages.spine.tests import db_util
        self._sign_in()
        card,assignment=self._assignment()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base='active',resolve='owner_assigned' WHERE card_id=%s",(card,))
        wo=self._workorder(card,'closed','workorder.record_poll')
        url=f'/api/console/assignments/{assignment}/acknowledge'
        reviewed=self._review(url)
        cookie=dict(self.client.cookies)
        held,release=threading.Event(),threading.Event()
        original=console_api.verify_dispatch_review
        def verified(*args,**kwargs):
            original(*args,**kwargs)
            held.set()
            self.assertTrue(release.wait(10))
        outcomes=[]
        def send():
            try:
                with TestClient(app,cookies=cookie) as client:
                    outcomes.append(client.post(url,json={'review_commitment':reviewed['commitment']}))
            except BaseException as error:
                outcomes.append(error)
        thread=threading.Thread(target=send)
        rival=psycopg.connect(db_util.DSN,autocommit=True)
        rival.execute("SET lock_timeout='100ms'")
        try:
            with patch.object(console_api,'verify_dispatch_review',side_effect=verified):
                thread.start()
                self.assertTrue(held.wait(10))
                for query,params in [
                    ("UPDATE spine.cards SET protect='impact_assessing' WHERE card_id=%s",(card,)),
                    ("UPDATE spine.assignment_states SET assigned_by='grounds-night' WHERE assignment_id=%s",(assignment,)),
                    ("UPDATE spine.operators SET active=false WHERE operator_id=%s",(reviewed['actor']['operator_id'],)),
                    ("UPDATE spine.tenants SET display_name='Changed Campus' WHERE tenant_id=%s",(TENANT,)),
                    ("UPDATE spine.work_orders SET state='closed' WHERE wo_id=%s",(wo,)),
                    ("UPDATE spine.event_staging SET payload=jsonb_set(payload,'{_actor,ref}',"
                     "'\"workorder.close\"') WHERE tenant_id=%s AND card_id=%s "
                     "AND literal='workorder.closed'",(TENANT,card)),
                ]:
                    with self.assertRaises(psycopg.errors.LockNotAvailable):
                        rival.execute(query,params)
                # A newer work-order row is a membership change, not merely a
                # changed count; its card FK must wait behind the held card.
                with self.assertRaises(psycopg.errors.LockNotAvailable):
                    rival.execute("INSERT INTO spine.work_orders (tenant_id,card_id,state,their_ref,"
                        "idempotency_key,packet_sha256) VALUES (%s,%s,'closed','fictional-new',"
                        "gen_random_uuid()::text,%s)",(TENANT,card,'e'*64))
                release.set()
                thread.join(10)
            self.assertFalse(thread.is_alive())
            self.assertEqual(len(outcomes),1)
            if isinstance(outcomes[0],BaseException):
                raise outcomes[0]
            self.assertEqual(outcomes[0].status_code,200,outcomes[0].text)
        finally:
            release.set()
            thread.join(10)
            rival.close()

    def test_proposed_seat_lock_survives_until_assignment_write(self):
        import threading
        import psycopg
        from unittest.mock import patch
        from packages.spine.api import console_api
        from packages.spine.tests import db_util
        self._sign_in()
        card=self._card()
        url=f'/api/console/cards/{card}/assign'
        reviewed=self._review(url,dict(assignee_ref='grounds-night',ack_minutes=30))
        held,release=threading.Event(),threading.Event()
        original=console_api.verify_dispatch_review
        def verified(*args,**kwargs):
            original(*args,**kwargs)
            held.set()
            self.assertTrue(release.wait(10))
        outcomes=[]
        def send():
            try:
                outcomes.append(self._confirm(url,reviewed))
            except BaseException as error:
                outcomes.append(error)
        thread=threading.Thread(target=send)
        rival=psycopg.connect(db_util.DSN,autocommit=True)
        rival.execute("SET lock_timeout='100ms'")
        try:
            with patch.object(console_api,'verify_dispatch_review',side_effect=verified):
                thread.start()
                self.assertTrue(held.wait(10))
                with self.assertRaises(psycopg.errors.LockNotAvailable):
                    rival.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND handle=%s',
                                  (TENANT,'grounds-night'))
                release.set()
                thread.join(10)
            self.assertFalse(thread.is_alive())
            if isinstance(outcomes[0],BaseException):
                raise outcomes[0]
            self.assertEqual(outcomes[0].status_code,200,outcomes[0].text)
        finally:
            release.set()
            thread.join(10)
            rival.close()
