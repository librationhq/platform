"""Additional actual missing-target and disabled-seat refusal controls."""
import importlib.util
from pathlib import Path
import threading
import time
import unittest
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient
from packages.spine.api import session
from packages.spine.api.app import app
from packages.spine.paging import acknowledge_page
from packages.spine.tests import db_util, test_console_dispatch as base

original_path=Path(__file__).resolve().parents[2]/'reviewer-one/probes.py'
spec=importlib.util.spec_from_file_location('original_dispatch_refusal_probes',original_path)
original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
observations=[]

class NeighboringRefusals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_dispatch_fixture(cls)
    tearDownClass=classmethod(base.Dispatch.tearDownClass.__func__)
    pool=original.IndependentDispatch.pool
    _sign_in=original.IndependentDispatch._sign_in
    _page=original.IndependentDispatch._page
    _review=original.IndependentDispatch._review
    _after_wait=original.IndependentDispatch._after_wait

    def test_deleted_page_wait_rechecks_expiry_before_flat_404(self):
        with self.pool():
            for expire in (False,True):
                with self.subTest(expire=expire):
                    self._sign_in();page=self._page()
                    url=f'/api/console/pages/{page}/acknowledge'
                    review=self._review(url)
                    blocker=psycopg.connect(db_util.DSN)
                    blocker.execute('DELETE FROM spine.pages WHERE page_id=%s',(page,))
                    response,detail=self._after_wait(blocker,url,
                        {'review_commitment':review['commitment']},expire)
                    count=self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
                        "AND literal='page.acknowledged' AND payload->>'page_id'=%s",(base.TENANT,page)).fetchone()[0]
                    observations.append(dict(case='deleted-page',status=response.status_code,body=response.json(),events=count,**detail))
                    self.assertEqual(response.status_code,401 if expire else 404,response.text)
                    self.assertNotIn(page,response.text)
                    self.assertEqual(count,0)

    def test_active_cookie_with_seat_disabled_while_target_waits_receives_401(self):
        with self.pool():
            self._sign_in();page=self._page()
            url=f'/api/console/pages/{page}/acknowledge';review=self._review(url)
            blocker=psycopg.connect(db_util.DSN)
            blocker.execute("SELECT set_config('app.tenant_id',%s,true)",(base.TENANT,))
            acknowledge_page(blocker,tenant_id=base.TENANT,page_id=page,actor_ref=base.HANDLE)
            cookies=dict(self.client.cookies);out=[];calls=[];verify=session._verify_token
            def checked(cookie):
                value=verify(cookie);calls.append(value is not None);return value
            def send():
                try:
                    with TestClient(app,cookies=cookies,raise_server_exceptions=False) as client:
                        out.append(client.post(url,json={'review_commitment':review['commitment']}))
                except BaseException as exc:out.append(exc)
            thread=threading.Thread(target=send);blocked=False
            try:
                with patch.object(session,'_verify_token',side_effect=checked):
                    thread.start();until=time.monotonic()+8
                    while time.monotonic()<until:
                        blocked=self.conn.execute('SELECT EXISTS(SELECT 1 FROM pg_stat_activity '
                            'WHERE %s=ANY(pg_blocking_pids(pid)))',(blocker.info.backend_pid,)).fetchone()[0]
                        if blocked:break
                        time.sleep(.02)
                    self.assertTrue(blocked)
                    self.conn.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s',
                        (base.TENANT,review['actor']['operator_id']))
                    blocker.commit();thread.join(10)
                self.assertFalse(thread.is_alive());self.assertEqual(len(out),1)
                if isinstance(out[0],BaseException):raise out[0]
                self.assertEqual(out[0].status_code,401,out[0].text)
                self.assertEqual(calls,[True,True],'cookie stayed valid; directory must supply refusal')
                self.assertNotIn(page,out[0].text)
                count=self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s "
                    "AND literal='page.acknowledged' AND payload->>'page_id'=%s",(base.TENANT,page)).fetchone()[0]
                self.assertEqual(count,1)
                observations.append({'case':'disabled-seat','actual_wait':blocked,'verification_calls':calls,
                    'status':out[0].status_code,'body':out[0].json(),'only_blocker_event':count})
            finally:
                blocker.rollback();blocker.close();thread.join(10)
                self.conn.execute('UPDATE spine.operators SET active=true WHERE tenant_id=%s AND operator_id=%s',
                    (base.TENANT,review['actor']['operator_id']))
