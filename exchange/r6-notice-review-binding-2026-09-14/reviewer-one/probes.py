"""Independent bounded HTTP/real-PG probes; fictional isolated database only."""
import unittest
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event
from unittest.mock import patch

import psycopg
from psycopg.types.json import Jsonb
from fastapi.testclient import TestClient
from packages.spine.api import console_api, session
from packages.spine.api.app import app
from packages.spine.tests import test_console_instruction as f
from packages.spine.tests.test_approval_review import ApprovalReview


class IndependentNotice(unittest.TestCase):
    # Reuse only the existing fictional database/campus/draft fixtures.
    @classmethod
    def setUpClass(cls):
        ApprovalReview.setUpClass.__func__(cls)

    @classmethod
    def tearDownClass(cls):
        ApprovalReview.tearDownClass.__func__(cls)

    setUp = ApprovalReview.setUp
    _drafted = ApprovalReview._drafted
    _sign_in = ApprovalReview._sign_in

    def review(self, n, act, reason='Fictional independent review.'):
        suffix = 'approval-review' if act == 'approve' else 'reject-review'
        r = self.client.post(f'/api/console/notices/{n}/{suffix}', json={'reason': reason})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def body(self, r, act):
        return dict(reason=r['reason'], review_commitment=r['approval']['commitment'],
                    action_commitment=r['commitment']) if act == 'approve' else dict(
                    reason=r['reason'], review_commitment=r['commitment'])

    def send(self, n, act, r, **overrides):
        return self.client.post(f'/api/console/notices/{n}/{act}', json=self.body(r, act) | overrides)

    def untouched(self, card, notice):
        self.assertEqual(self.conn.execute('SELECT state,approval_id FROM spine.notices WHERE notice_id=%s',
                                         (notice,)).fetchone(), ('draft', None))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.approvals WHERE card_id=%s',
                                         (card,)).fetchone()[0], 0)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE card_id=%s AND literal IN ('notice.approved','notice.rejected')",
                                         (card,)).fetchone()[0], 0)

    @contextmanager
    def connection(self):
        from packages.spine.tests import db_util
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT set_config('app.tenant_id',%s,false)", (f.T1,))
            yield c

    def wait_blocked(self, waiter, blocker):
        limit = time.monotonic() + 5
        while time.monotonic() < limit:
            if blocker.info.backend_pid in self.conn.execute('SELECT pg_blocking_pids(%s)',
                    (waiter.info.backend_pid,)).fetchone()[0]:
                return
            time.sleep(.02)
        self.fail('Expected PostgreSQL blocking dependency not observed')

    def test_unicode_reason_identity_and_raw_to_recorded_projection(self):
        # NBSP and figure-space are Python strip characters. BOM is not.
        raw = '\u00a0\u2007Fictional reason.\ufeff\u00a0'
        for act in ('approve', 'reject'):
            with self.subTest(act=act):
                card, n = self._drafted(); self._sign_in()
                r = self.review(n, act, raw)
                self.assertEqual(r['reason'], raw)
                if act == 'reject':
                    self.assertEqual(r['recorded_reason'], 'Fictional reason.\ufeff')
                # Same normalized reason cannot substitute a different raw review.
                self.assertEqual(self.send(n, act, r, reason=raw.strip()).status_code, 409)
                self.untouched(card, n)
                self.assertEqual(self.send(n, act, r).status_code, 200)
                if act == 'approve':
                    stored = self.conn.execute('SELECT reason FROM spine.approvals WHERE card_id=%s', (card,)).fetchone()[0]
                    self.assertEqual(stored, raw)
                else:
                    stored = self.conn.execute("SELECT payload->>'reason' FROM spine.event_staging WHERE card_id=%s AND literal='notice.rejected'", (card,)).fetchone()[0]
                    self.assertEqual(stored, raw.strip())

    def test_refusal_real_renderer_failure_hidden_selection_and_no_assessment(self):
        card, n = self._drafted(); self._sign_in()
        self.conn.execute('UPDATE spine.notices SET harm_correction=true,template_slots=%s WHERE notice_id=%s',
                          (Jsonb({'unused': 'Fictional first value.'}), n))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.impact_snapshots WHERE card_id=%s AND harm_correction=true',
                                         (card,)).fetchone()[0], 0)
        r = self.review(n, 'reject')
        self.assertIsNone(r['words']['body']); self.assertIsInstance(r['words']['refusal'], str)
        self.conn.execute('UPDATE spine.notices SET template_slots=%s WHERE notice_id=%s',
                          (Jsonb({'unused': 'Fictional hidden change.'}), n))
        changed = self.review(n, 'reject')
        self.assertEqual(r['words'], changed['words'])
        self.assertNotEqual(r['commitment'], changed['commitment'])
        self.assertEqual(self.send(n, 'reject', r).status_code, 409)
        self.untouched(card, n)
        self.assertEqual(self.send(n, 'reject', changed).status_code, 200)

    def test_target_actor_extra_fields_and_cross_act_tokens_cannot_authorize(self):
        card, n = self._drafted(); card2, n2 = self._drafted(); self._sign_in()
        a, r = self.review(n, 'approve'), self.review(n, 'reject')
        self.assertEqual(self.send(n2, 'reject', r).status_code, 409)
        self.assertEqual(self.send(n2, 'approve', a).status_code, 409)
        self.assertEqual(self.send(n, 'reject', r, review_commitment=a['commitment']).status_code, 409)
        self.assertEqual(self.send(n, 'approve', a, action_commitment=r['commitment']).status_code, 409)
        for act, review in (('approve', a), ('reject', r)):
            self.assertEqual(self.send(n, act, review, actor=review['actor']).status_code, 422)
        self.untouched(card, n); self.untouched(card2, n2)

    def test_campus_wait_precedes_expiry_recheck_for_prepare_get_and_final(self):
        for act, phase in (('approve','get'), ('approve','prepare'), ('approve','final'),
                           ('reject','prepare'), ('reject','final')):
            with self.subTest(act=act, phase=phase):
                card, n = self._drafted(); self._sign_in(); r = self.review(n, act)
                cookie = dict(self.client.cookies); opened = []; entered = Event()
                clock = [time.time()]; original = console_api._conn; verify = session._verify_token
                @contextmanager
                def capture():
                    with original() as c:
                        opened.append(c); entered.set(); yield c
                def clock_verify(token):
                    with patch.object(session.time, 'time', return_value=clock[0]):
                        return verify(token)
                def request():
                    suffix = 'approval-review' if act == 'approve' else 'reject-review'
                    with TestClient(app, cookies=cookie) as client:
                        if phase == 'get': return client.get(f'/api/console/notices/{n}/approval-review')
                        return client.post(f'/api/console/notices/{n}/{act if phase == "final" else suffix}',
                            json=self.body(r, act) if phase == 'final' else {'reason':r['reason']})
                with self.connection() as blocker, ThreadPoolExecutor(max_workers=1) as pool:
                    blocker.execute('BEGIN')
                    blocker.execute('SELECT 1 FROM spine.tenants WHERE tenant_id=%s FOR UPDATE', (f.T1,))
                    with patch.object(console_api, '_conn', capture), patch.object(session, '_verify_token', side_effect=clock_verify):
                        future = pool.submit(request)
                        try:
                            self.assertTrue(entered.wait(5)); self.wait_blocked(opened[0], blocker)
                            clock[0] += session.SESSION_TTL_SECONDS + 1
                        finally: blocker.commit()
                        response = future.result(timeout=8)
                self.assertEqual(response.status_code, 401, response.text); self.untouched(card, n)

    def test_operator_and_campus_mutation_wait_until_both_business_acts_finish(self):
        for act in ('approve','reject'):
            for table, column, ident in (('operators','operator_id',None), ('tenants','tenant_id',f.T1)):
                with self.subTest(act=act, table=table):
                    card, n = self._drafted(); self._sign_in(); r = self.review(n,act)
                    key = ident or r['actor']['operator_id']
                    old = self.conn.execute(f'SELECT display_name FROM spine.{table} WHERE {column}=%s',(key,)).fetchone()[0]
                    entered, release = Event(), Event(); signing = []
                    store_name = 'record_approval' if act == 'approve' else 'reject_notice'
                    store = getattr(console_api, store_name); cookie = dict(self.client.cookies)
                    def paused(c, **kw):
                        signing.append(c); entered.set()
                        if not release.wait(5): raise RuntimeError('Probe pause not released')
                        return store(c, **kw)
                    def final():
                        with TestClient(app,cookies=cookie) as client:
                            return client.post(f'/api/console/notices/{n}/{act}',json=self.body(r,act))
                    with self.connection() as writer, ThreadPoolExecutor(max_workers=2) as pool:
                        with patch.object(console_api, store_name, side_effect=paused):
                            result = pool.submit(final); self.assertTrue(entered.wait(5))
                            changing = pool.submit(writer.execute, f'UPDATE spine.{table} SET display_name=%s WHERE {column}=%s',
                                                   ('Fictional changed display', key))
                            try: self.wait_blocked(writer, signing[0])
                            finally: release.set()
                            response = result.result(timeout=8); changing.result(timeout=8)
                    try:
                        self.assertEqual(response.status_code,200,response.text)
                        self.assertEqual(response.json()['approved_by' if act == 'approve' else 'rejected_by'],r['actor']['handle'])
                    finally:
                        self.conn.execute(f'UPDATE spine.{table} SET display_name=%s WHERE {column}=%s',(old,key))

    def test_approval_refusal_race_has_one_transition_and_one_event(self):
        card, n = self._drafted(); self._sign_in()
        reviews = {act:self.review(n,act) for act in ('approve','reject')}
        cookie = dict(self.client.cookies)
        def request(act):
            with TestClient(app,cookies=cookie) as client:
                return client.post(f'/api/console/notices/{n}/{act}',json=self.body(reviews[act],act))
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses = list(pool.map(request, ('approve','reject')))
        self.assertEqual(sorted(x.status_code for x in responses),[200,409],[x.text for x in responses])
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE card_id=%s AND literal IN ('notice.approved','notice.rejected')",(card,)).fetchone()[0],1)
        state = self.conn.execute('SELECT state FROM spine.notices WHERE notice_id=%s',(n,)).fetchone()[0]
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.approvals WHERE card_id=%s',(card,)).fetchone()[0],int(state == 'approved'))

    def test_suppressed_cas_rolls_back_approval_insert_and_refusal_event(self):
        self.conn.execute("CREATE FUNCTION spine.reviewer_one_skip_transition() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN IF NEW.state IN ('approved','rejected') THEN RETURN NULL; END IF; RETURN NEW; END $$")
        self.conn.execute('CREATE TRIGGER reviewer_one_skip_transition BEFORE UPDATE ON spine.notices FOR EACH ROW EXECUTE FUNCTION spine.reviewer_one_skip_transition()')
        try:
            for act in ('approve','reject'):
                card,n=self._drafted(); self._sign_in(); r=self.review(n,act)
                response=self.send(n,act,r)
                self.assertEqual(response.status_code,409,response.text); self.untouched(card,n)
        finally:
            self.conn.execute('DROP TRIGGER reviewer_one_skip_transition ON spine.notices')
            self.conn.execute('DROP FUNCTION spine.reviewer_one_skip_transition()')
