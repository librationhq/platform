"""Reviewer-authored finite PostgreSQL probes; fictional data only."""
import unittest
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch
from fastapi.testclient import TestClient
from packages.spine.api.app import app
from packages.spine.api import console_api
from packages.spine.tests import test_console_instruction as f
from packages.spine.tests.test_notice_action_review import NoticeActionReview as Fixture

class IndependentNoticeProbes(unittest.TestCase):
    setUpClass = classmethod(Fixture.setUpClass.__func__)
    tearDownClass = classmethod(Fixture.tearDownClass.__func__)
    setUp = Fixture.setUp
    _drafted = Fixture._drafted
    _sign_in = Fixture._sign_in
    _type = Fixture._type
    _assert_unsigned = Fixture._assert_unsigned
    _connection = Fixture._connection
    _wait_for_blocker = Fixture._wait_for_blocker
    _seal = Fixture._seal
    _review = Fixture._review
    _body = Fixture._body
    _confirm = Fixture._confirm
    _count = Fixture._count
    _http_wait = Fixture._http_wait
    _correction = Fixture._correction
    _freeze = Fixture._freeze
    _open_switch = Fixture._open_switch

    def test_expiry_after_campus_identity_wait_cannot_prepare_or_commit(self):
        for act in ('approve', 'reject'):
            for phase in ('prepare', 'final'):
                with self.subTest(act=act, phase=phase):
                    card, notice = self._drafted()
                    self._sign_in()
                    review = self._review(notice, act)
                    with self._connection() as blocker:
                        blocker.execute('BEGIN')
                        blocker.execute('SELECT tenant_id FROM spine.tenants WHERE tenant_id=%s FOR UPDATE', (f.T1,))
                        response = self._http_wait(notice, act, review, blocker, expires=True, phase=phase)
                    self.assertEqual(response.status_code, 401, response.text)
                    self._assert_unsigned(card, notice)
                    self.assertEqual(self._count(card, 'notice.rejected'), 0)
                    print('MEASURED campus-directory wait -> expired session ->', act, phase, response.status_code, flush=True)

    def test_opposing_finals_serialize_without_orphan_approval_in_both_orders(self):
        for winner in ('approve', 'reject'):
            with self.subTest(winner=winner):
                loser = 'reject' if winner == 'approve' else 'approve'
                card, notice = self._drafted()
                self._sign_in()
                reviews = {act: self._review(notice, act) for act in ('approve', 'reject')}
                cookies = dict(self.client.cookies)
                entered, release, losing_started = Event(), Event(), Event()
                connections = {}
                original = console_api.locked_notice_action
                @contextmanager
                def held(conn, **kwargs):
                    connections[kwargs['act']] = conn
                    if kwargs['act'] == loser:
                        losing_started.set()
                    with original(conn, **kwargs) as review:
                        if kwargs['act'] == winner:
                            entered.set()
                            if not release.wait(8):
                                raise RuntimeError('Reviewer winner-release timeout')
                        yield review
                def send(act):
                    with TestClient(app, cookies=cookies) as client:
                        return client.post(f'/api/console/notices/{notice}/{act}', json=self._body(reviews[act], act))
                with patch.object(console_api, 'locked_notice_action', held), ThreadPoolExecutor(max_workers=2) as pool:
                    first = pool.submit(send, winner)
                    try:
                        self.assertTrue(entered.wait(5))
                        second = pool.submit(send, loser)
                        self.assertTrue(losing_started.wait(5))
                        self._wait_for_blocker(connections[loser], connections[winner])
                    finally:
                        release.set()
                    won, lost = first.result(timeout=8), second.result(timeout=8)
                self.assertEqual(won.status_code, 200, won.text)
                self.assertEqual(lost.status_code, 409, lost.text)
                self.assertEqual(self._count(card, 'notice.approved'), int(winner == 'approve'))
                self.assertEqual(self._count(card, 'notice.rejected'), int(winner == 'reject'))
                approvals = self.conn.execute('SELECT count(*) FROM spine.approvals WHERE tenant_id=%s AND card_id=%s', (f.T1, card)).fetchone()[0]
                self.assertEqual(approvals, int(winner == 'approve'))
                state, approval_id = self.conn.execute('SELECT state, approval_id FROM spine.notices WHERE notice_id=%s', (notice,)).fetchone()
                self.assertEqual(state, 'approved' if winner == 'approve' else 'rejected')
                self.assertEqual(approval_id is not None, winner == 'approve')
                print('MEASURED opposing finals:', winner, '200;', loser, '409; approval rows=', approvals, flush=True)

    def test_rolled_back_freeze_episode_does_not_invalidate_a_review(self):
        for scope in (f.T1, None):
            with self.subTest(scope=scope):
                self._open_switch(scope)
                card, notice = self._correction()
                review = self._review(notice)
                with self._connection() as writer:
                    writer.execute('BEGIN')
                    self._freeze(writer, True, scope)
                    self._freeze(writer, False, scope)
                    writer.rollback()
                fresh = self._review(notice, reason=review['reason'])
                self.assertEqual(fresh, review)
                result = self._confirm(notice, review)
                self.assertEqual(result.status_code, 200, result.text)
                self.assertEqual(self._count(card, 'notice.approved'), 1)
                print('MEASURED rollback-only freeze episode:', 'global' if scope is None else 'campus', 'review unchanged, final 200', flush=True)

    def test_rejection_remains_available_while_approval_waits_on_lineage(self):
        from packages.spine.approval_lock import lock_lineage
        card, notice = self._drafted()
        self._sign_in()
        approve = self._review(notice)
        cookies = dict(self.client.cookies)
        entered, opened = Event(), []
        original_conn = console_api._conn
        @contextmanager
        def connection():
            with original_conn() as conn:
                opened.append(conn)
                entered.set()
                yield conn
        def approve_final():
            with TestClient(app, cookies=cookies) as client:
                return client.post(f'/api/console/notices/{notice}/approve', json=self._body(approve))
        with self._connection() as blocker:
            blocker.execute('BEGIN')
            with blocker.cursor() as cur:
                lock_lineage(cur, tenant_id=f.T1, card_id=card, harm_correction=False)
            with ThreadPoolExecutor(max_workers=2) as pool, patch.object(console_api, '_conn', connection):
                waiting = pool.submit(approve_final)
                try:
                    self.assertTrue(entered.wait(5))
                    self._wait_for_blocker(opened[0], blocker)
                    def refuse():
                        review = self._review(notice, 'reject')
                        return self._confirm(notice, review, 'reject')
                    refused = pool.submit(refuse).result(timeout=3)
                    self.assertEqual(refused.status_code, 200, refused.text)
                finally:
                    blocker.commit()
                result = waiting.result(timeout=8)
        self.assertEqual(result.status_code, 409, result.text)
        self.assertEqual(self._count(card, 'notice.approved'), 0)
        self.assertEqual(self._count(card, 'notice.rejected'), 1)
        print('MEASURED approval blocked on lineage; refusal prepares+commits 200 independently; approval resumes 409', flush=True)
