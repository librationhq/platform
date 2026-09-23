"""Independent, finite real-PostgreSQL dispatch review probes; fictional only."""
import threading
import time
import unittest
from datetime import datetime, timezone

import psycopg
from fastapi.testclient import TestClient
from packages.spine.api.app import app
from packages.spine.tests import db_util
from packages.spine.tests.test_dispatch_review import DispatchReview, TENANT, HANDLE
from packages.spine.workorder.store import close_work_order


class ReviewerTwo(unittest.TestCase):
    setUpClass = classmethod(DispatchReview.setUpClass.__func__)
    tearDownClass = classmethod(DispatchReview.tearDownClass.__func__)
    _sign_in = DispatchReview._sign_in
    _card = DispatchReview._card
    _assignment = DispatchReview._assignment
    _assignment_row = DispatchReview._assignment_row
    _review = DispatchReview._review
    _confirm = DispatchReview._confirm
    _count = DispatchReview._count
    _workorder = DispatchReview._workorder

    def _request(self, url, reviewed):
        outputs = []
        cookie = dict(self.client.cookies)
        def send():
            try:
                with TestClient(app, cookies=cookie) as client:
                    outputs.append(client.post(url, json={**reviewed['proposal'],
                        'review_commitment': reviewed['commitment']}))
            except BaseException as error:
                outputs.append(error)
        thread = threading.Thread(target=send)
        thread.start()
        return thread, outputs

    def _wait_for_real_block(self, blocker):
        holder = blocker.execute('SELECT pg_backend_pid()').fetchone()[0]
        end = time.monotonic() + 10
        while time.monotonic() < end:
            with self.conn.cursor() as cur:
                cur.execute('SELECT EXISTS (SELECT 1 FROM pg_stat_activity '
                    'WHERE %s = ANY(pg_blocking_pids(pid)))', (holder,))
                if cur.fetchone()[0]:
                    return
            time.sleep(.02)
        self.fail('request did not actually wait behind this owned PostgreSQL lock')

    def _finish_request(self, thread, outputs):
        thread.join(10)
        self.assertFalse(thread.is_alive(), 'owned request failed to finish')
        self.assertEqual(len(outputs), 1)
        if isinstance(outputs[0], BaseException):
            raise outputs[0]
        return outputs[0]

    def test_minutes_start_after_the_actual_card_lock_wait(self):
        self._sign_in()
        card = self._card()
        url = f'/api/console/cards/{card}/assign'
        reviewed = self._review(url, {'assignee_ref': HANDLE, 'ack_minutes': 7})
        blocker = psycopg.connect(db_util.DSN)
        thread = None
        try:
            blocker.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR UPDATE', (card,))
            thread, outputs = self._request(url, reviewed)
            self._wait_for_real_block(blocker)
            self.assertEqual(outputs, [])
            released_at = datetime.now(timezone.utc)
            blocker.commit()
            response = self._finish_request(thread, outputs)
            self.assertEqual(response.status_code, 200, response.text)
            with self.conn.cursor() as cur:
                cur.execute('SELECT assigned_at,ack_deadline FROM spine.assignment_states '
                            'WHERE card_id=%s AND state=\'assigned\'', (card,))
                assigned_at, deadline = cur.fetchone()
            self.assertGreaterEqual(assigned_at, released_at)
            self.assertEqual((deadline-assigned_at).total_seconds(), 7*60)
            self.assertEqual(self._count(card), 1)
            print('CLOCK: assignment starts after observed input-lock release; exact 420-second window.', flush=True)
        finally:
            blocker.rollback()
            blocker.close()
            if thread is not None:
                thread.join(10)

    def test_own_workorder_close_finishes_while_review_holds_card_and_old_ack_refuses(self):
        self._sign_in()
        card, assignment = self._assignment()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base='active',resolve='owner_assigned' WHERE card_id=%s", (card,))
        wo = self._workorder(card, 'status_synced')
        url = f'/api/console/assignments/{assignment}/acknowledge'
        reviewed = self._review(url)
        self.assertEqual(reviewed['target']['resolve_after'], 'in_progress')
        blocker = psycopg.connect(db_util.DSN)
        thread = None
        try:
            blocker.execute('SELECT wo_id FROM spine.work_orders WHERE wo_id=%s FOR UPDATE', (wo,))
            thread, outputs = self._request(url, reviewed)
            self._wait_for_real_block(blocker)
            # This actual existing store writes work-order state plus its
            # staging row while the candidate holds the card's UPDATE lock.
            blocker.execute("SET LOCAL lock_timeout='2s'")
            close_work_order(blocker, tenant_id=TENANT, wo_id=wo,
                             reason='Fictional own-store lease closure.')
            blocker.commit()
            response = self._finish_request(thread, outputs)
            self.assertEqual(response.status_code, 409, response.text)
            self.assertEqual(self._assignment_row(card)[1], 'assigned')
            with self.conn.cursor() as cur:
                cur.execute('SELECT resolve FROM spine.cards WHERE card_id=%s', (card,))
                self.assertEqual(cur.fetchone()[0], 'owner_assigned')
            renewed = self._review(url)
            self.assertEqual(renewed['target']['resolve_after'], 'acknowledged')
            self.assertEqual(self._confirm(url, renewed).status_code, 200)
            with self.conn.cursor() as cur:
                cur.execute('SELECT resolve FROM spine.cards WHERE card_id=%s', (card,))
                self.assertEqual(cur.fetchone()[0], 'acknowledged')
            print('RACE: actual own-store close finishes, old in-progress review refuses, renewed ack makes only acknowledged.', flush=True)
        finally:
            blocker.rollback()
            blocker.close()
            if thread is not None:
                thread.join(10)

    def test_ambiguous_latest_workorder_refuses_without_act_and_unique_latest_can_be_reviewed(self):
        self._sign_in()
        card, assignment = self._assignment()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base='active',resolve='owner_assigned' WHERE card_id=%s", (card,))
        first = self._workorder(card, 'closed', 'workorder.record_poll')
        second = self._workorder(card, 'closed', 'workorder.close')
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.work_orders SET created_at='2026-09-14T00:00:00Z' WHERE card_id=%s", (card,))
        before = self._count(card)
        url = f'/api/console/assignments/{assignment}/acknowledge'
        response = self.client.post(url+'-review', json={})
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(self._count(card), before)
        self.assertEqual(self._assignment_row(card)[1], 'assigned')
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.work_orders SET created_at=created_at+interval '1 second' WHERE wo_id=%s", (second,))
        renewed = self._review(url)
        self.assertEqual(renewed['target']['resolve_after'], 'acknowledged')
        self.assertEqual(self._count(card), before)
        self.assertEqual(self._confirm(url, renewed).status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute('SELECT resolve FROM spine.cards WHERE card_id=%s', (card,))
            self.assertEqual(cur.fetchone()[0], 'acknowledged')
        self.assertNotEqual(first, second)
        print('AMBIGUITY: competing latest closures refuse without a write; unique own-close latest stays acknowledged.', flush=True)
