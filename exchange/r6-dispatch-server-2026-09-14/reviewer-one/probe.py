"""Independent, bounded Dispatch checks against the frozen candidate overlay.

Fictional PostgreSQL only. Uses existing fixture builders, not a new product path.
"""
import json
import unittest
import uuid
from datetime import datetime, timedelta, timezone

from packages.spine.assign.store import assign_card, acknowledge_on_behalf
from packages.spine.store.fold import fold_staging
from packages.spine.tests.test_console_dispatch import Dispatch, TENANT, RIVAL, HANDLE
from packages.spine.tests.test_dispatch_review import DispatchReview


class IndependentDispatch(unittest.TestCase):
    setUpClass = classmethod(Dispatch.setUpClass.__func__)
    tearDownClass = classmethod(Dispatch.tearDownClass.__func__)
    _card = Dispatch._card
    _page = Dispatch._page
    _sign_in = DispatchReview._sign_in
    _review = DispatchReview._review
    _confirm = DispatchReview._confirm
    _assignment = DispatchReview._assignment
    _count = DispatchReview._count
    _workorder = DispatchReview._workorder

    def test_placeholder_identity_and_reassignment_history_fold(self):
        self._sign_in()
        card = self._card()
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.assignment_states (tenant_id,card_id,state) "
                        "VALUES (%s,%s,'unassigned') RETURNING assignment_id", (TENANT, card))
            placeholder = str(cur.fetchone()[0])
        url = f'/api/console/cards/{card}/assign'
        reviewed = self._review(url, {'assignee_ref': HANDLE, 'ack_minutes': 30})
        self.assertEqual(reviewed['target']['assignment']['assignment_id'], placeholder)
        self.assertEqual(reviewed['target']['assignment']['state'], 'unassigned')
        assigned = self._confirm(url, reviewed)
        self.assertEqual(assigned.status_code, 200, assigned.text)
        self.assertEqual(assigned.json()['assignment_id'], placeholder)
        self.assertEqual(self._confirm(url, reviewed).status_code, 409)
        url = f'/api/console/assignments/{placeholder}/reassign'
        reviewed = self._review(url, {'assignee_ref': 'grounds-night', 'ack_minutes': 45,
                                     'reason': 'The next duty seat accepted this reassignment.'})
        moved = self._confirm(url, reviewed)
        self.assertEqual(moved.status_code, 200, moved.text)
        replacement = moved.json()['assignment_id']
        self.assertNotEqual(replacement, placeholder)
        self.assertEqual(self._confirm(url, reviewed).status_code, 409)
        fold_staging(self.conn, tenant_id=TENANT)
        with self.conn.cursor() as cur:
            cur.execute('SELECT literal,actor_type,actor_ref,payload FROM spine.events '
                        'WHERE tenant_id=%s AND card_id=%s ORDER BY seq', (TENANT, card))
            events = cur.fetchall()
            self.assertEqual([e[0] for e in events],
                             ['assign.assigned', 'assign.reassigned', 'assign.assigned'])
            self.assertTrue(all(e[1:3] == ('human', HANDLE) for e in events))
            self.assertEqual(events[0][3]['assignment_id'], placeholder)
            self.assertEqual(events[2][3]['assignment_id'], replacement)
            cur.execute('SELECT count(*) FROM spine.staging_quarantine WHERE tenant_id=%s', (TENANT,))
            self.assertEqual(cur.fetchone()[0], 0)

    def test_review_and_confirmation_keep_absent_cross_tenant_flat(self):
        self._sign_in()
        rival_card = self._card(conn=self.rival, tenant=RIVAL)
        rival_page = self._page(conn=self.rival, tenant=RIVAL, card_id=rival_card)
        now = datetime.now(timezone.utc)
        rival_assignment = assign_card(self.rival, tenant_id=RIVAL, card_id=rival_card,
            assignee_ref='rival-seat', assigned_by='rival-seat', now=now,
            ack_deadline=now + timedelta(minutes=30))
        for organ, actual, action, proposal in [
            ('pages', rival_page, 'acknowledge', {}),
            ('cards', rival_card, 'assign', {'assignee_ref': HANDLE, 'ack_minutes': 30}),
            ('assignments', rival_assignment, 'acknowledge', {}),
            ('assignments', rival_assignment, 'reassign', {'assignee_ref': HANDLE,
                 'ack_minutes': 30, 'reason': 'A fictional transfer.'}),
            ('assignments', rival_assignment, 'acknowledge-on-behalf',
                 {'reason': 'A fictional closure.'}),
        ]:
            for suffix in ('-review', ''):
                body = dict(proposal)
                if not suffix:
                    body['review_commitment'] = '0' * 64
                found = self.client.post(f'/api/console/{organ}/{actual}/{action}{suffix}', json=body)
                absent = self.client.post(f'/api/console/{organ}/{uuid.uuid4()}/{action}{suffix}', json=body)
                self.assertEqual((found.status_code, absent.status_code), (404, 404), found.text)
                self.assertEqual(found.json(), absent.json())

    def test_folded_catchup_fact_is_stable_and_on_behalf_does_not_start_work(self):
        self._sign_in()
        card, assignment = self._assignment()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base='active',resolve='owner_assigned' WHERE card_id=%s", (card,))
        self._workorder(card, 'closed', 'workorder.record_poll')
        url = f'/api/console/assignments/{assignment}/acknowledge'
        reviewed = self._review(url)
        self.assertEqual(reviewed['target']['resolve_after'], 'work_done')
        fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(self._review(url)['commitment'], reviewed['commitment'])
        self.assertEqual(self._confirm(url, reviewed).status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute('SELECT resolve FROM spine.cards WHERE card_id=%s', (card,))
            self.assertEqual(cur.fetchone()[0], 'work_done')
        card, assignment = self._assignment('facilities-day')
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base='active',resolve='owner_assigned' WHERE card_id=%s", (card,))
        self._workorder(card, 'closed', 'workorder.record_poll')
        url = f'/api/console/assignments/{assignment}/acknowledge-on-behalf'
        reviewed = self._review(url, {'reason': 'The seat reported receipt by radio.'})
        self.assertEqual(reviewed['target']['resolve_after'], 'owner_assigned')
        self.assertEqual(self._confirm(url, reviewed).status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute('SELECT resolve FROM spine.cards WHERE card_id=%s', (card,))
            self.assertEqual(cur.fetchone()[0], 'owner_assigned')

    def test_expiry_after_workorder_lock_wait_refuses_without_staging(self):
        import threading
        import time
        import psycopg
        from unittest.mock import patch
        from fastapi.testclient import TestClient
        from packages.spine.api import session
        from packages.spine.api.app import app
        from packages.spine.tests import db_util
        self._sign_in()
        card, assignment = self._assignment()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base='active',resolve='owner_assigned' WHERE card_id=%s", (card,))
        wo = self._workorder(card, 'status_synced')
        url = f'/api/console/assignments/{assignment}/acknowledge'
        reviewed = self._review(url)
        initial = self._count(card)
        blocker = psycopg.connect(db_util.DSN)
        blocker.execute('SELECT wo_id FROM spine.work_orders WHERE wo_id=%s FOR UPDATE', (wo,))
        cookie = dict(self.client.cookies)
        outcomes = []
        clock = [time.time()]
        original = session._verify_token
        def verify(token):
            with patch.object(session.time, 'time', return_value=clock[0]):
                return original(token)
        def send():
            try:
                with TestClient(app, cookies=cookie) as client:
                    outcomes.append(client.post(url, json={'review_commitment': reviewed['commitment']}))
            except BaseException as error:
                outcomes.append(error)
        thread = threading.Thread(target=send)
        try:
            with patch.object(session, '_verify_token', side_effect=verify):
                thread.start()
                blocked = False
                for _ in range(200):
                    with self.conn.cursor() as cur:
                        cur.execute("SELECT EXISTS(SELECT 1 FROM pg_stat_activity WHERE "
                            "wait_event_type='Lock' AND query LIKE 'SELECT wo_id, state, created_at%')")
                        blocked = cur.fetchone()[0]
                    if blocked:
                        break
                    time.sleep(.02)
                self.assertTrue(blocked, 'No actual work-order lock wait was observed')
                clock[0] += session.SESSION_TTL_SECONDS + 1
                blocker.rollback()
                thread.join(10)
            self.assertFalse(thread.is_alive())
            self.assertEqual(len(outcomes), 1)
            if isinstance(outcomes[0], BaseException):
                raise outcomes[0]
            self.assertEqual(outcomes[0].status_code, 401, outcomes[0].text)
            self.assertEqual(self._count(card), initial)
            with self.conn.cursor() as cur:
                cur.execute('SELECT state FROM spine.assignment_states WHERE assignment_id=%s', (assignment,))
                self.assertEqual(cur.fetchone()[0], 'assigned')
        finally:
            blocker.rollback()
            blocker.close()
            thread.join(10)

    def test_stale_commitment_rolls_back_and_does_not_rename_actor_or_reason(self):
        self._sign_in()
        card, assignment = self._assignment('facilities-day')
        url = f'/api/console/assignments/{assignment}/acknowledge-on-behalf'
        reason = '  The facilities seat reported receipt.  '
        reviewed = self._review(url, {'reason': reason})
        before = self._count(card)
        wrong = self._confirm(url, reviewed, reason=reason.strip())
        self.assertEqual(wrong.status_code, 409, wrong.text)
        self.assertEqual(self._count(card), before)
        self.assertEqual(self._confirm(url, reviewed).status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
                        "AND literal='assign.acknowledged_on_behalf'", (TENANT, card))
            payload = cur.fetchone()[0]
        self.assertEqual(payload['_actor'], {'type': 'human', 'ref': HANDLE})
        self.assertEqual(payload['reason'], reason)
        self.assertEqual(payload['for'], 'facilities-day')
