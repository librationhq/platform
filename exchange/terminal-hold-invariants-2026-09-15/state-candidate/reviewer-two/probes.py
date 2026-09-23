"""Independent PG counterexamples; no imported maker TestCase or tests."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import time
import unittest
import uuid

import psycopg
from packages.spine.tests import db_util
from packages.spine.route.apply import commit_action, _load_state
from packages.spine.assign.store import assign_card, acknowledge
from packages.spine.console.dispatch_review import locked_dispatch_review
from packages.spine.statespec.model import Aud, Notice

TENANT = '00000000-0000-4000-8000-000000004303'
RIVAL = '00000000-0000-4000-8000-000000004304'
HANDLE = 'reviewer-example'


class ActualStateIndependent(unittest.TestCase):
    observations = []

    @classmethod
    def connect(cls, tenant=TENANT):
        c = psycopg.connect(db_util.DSN, autocommit=True)
        c.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        c.execute("SET statement_timeout='7s'")
        return c

    @classmethod
    def setUpClass(cls):
        cls.conn = cls.connect()
        for tenant, slug in ((TENANT, 'independent-state'), (RIVAL, 'independent-rival')):
            cls.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
                             (tenant, slug, 'Fictional Review Campus'))
        cls.operator = str(cls.conn.execute("INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash) VALUES(%s,%s,'Fictional Operator',crypt('fixture-only',gen_salt('bf'))) RETURNING operator_id", (TENANT, HANDLE)).fetchone()[0])
        cls.actor = dict(operator_id=cls.operator, handle=HANDLE, display_name='Fictional Operator',
                         tenant_id=TENANT, seat='Fictional Review Campus · Fictional Operator')

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def card(self, *, tenant=TENANT, base='triaged', resolve='work_done', protect='guiding'):
        return str(self.conn.execute('INSERT INTO spine.cards(tenant_id,base,resolve,protect) VALUES(%s,%s,%s,%s) RETURNING card_id',
                                    (tenant, base, resolve, protect)).fetchone()[0])

    def audience(self, card, idx=-7, status='unserved', conn=None, tenant=TENANT):
        (conn or self.conn).execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx,status) VALUES(%s,%s,%s,%s)',
                                    (tenant, card, idx, status))

    def commit(self, card, action='early_not_campus', conn=None, **kw):
        args = dict(tenant_id=TENANT, card_id=card, action_name=action,
                    payload={'_actor': {'type': 'human', 'ref': 'operator@example.edu'}}, expect_base='triaged')
        args.update(kw)
        return commit_action(conn or self.conn, **args)

    def state(self, card):
        return self.conn.execute('SELECT base,resolve,protect,overlay,prior_terminal,stale_pending FROM spine.cards WHERE tenant_id=%s AND card_id=%s', (TENANT, card)).fetchone()

    def literals(self, card):
        return self.conn.execute('SELECT literal FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq', (TENANT, card)).fetchall()

    def blocked(self, waiter, owner):
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline:
            if owner.info.backend_pid in self.conn.execute('SELECT pg_blocking_pids(%s)', (waiter.info.backend_pid,)).fetchone()[0]:
                return
            time.sleep(.01)
        self.fail('The intended parent-gate wait was not observed')

    def test_same_transaction_ending_and_signed_sparse_refs_are_actual(self):
        card = self.card()
        for idx in (-2147483648, 2147483647):
            self.audience(card, idx)
        self.conn.execute("INSERT INTO spine.notices(tenant_id,card_id,audience_idx,owner_ref,state) VALUES(%s,%s,2147483647,%s,'draft')", (TENANT, card, HANDLE))
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.audiences SET status='served' WHERE tenant_id=%s AND card_id=%s", (TENANT, card))
            self.conn.execute("UPDATE spine.notices SET state='rejected' WHERE tenant_id=%s AND card_id=%s", (TENANT, card))
            with self.conn.cursor() as cur:
                loaded = _load_state(cur, TENANT, card)
            self.assertEqual(loaded.audiences, (Aud.SERVED, Aud.SERVED))
            self.assertEqual([(n.audience, n.state) for n in loaded.notices], [(1, Notice.REJECTED)])
            self.commit(card)
        self.assertEqual(self.state(card)[:3], ('closed_not_campus', 'work_done', 'guiding'))
        self.assertEqual(self.literals(card), [('report.dispositioned',)])

    def test_failed_json_after_update_rolls_back_savepoint_then_real_action_succeeds(self):
        card = self.card()
        with self.conn.transaction():
            with self.assertRaises(TypeError):
                self.commit(card, payload={'cannot_serialize': object()})
            self.assertEqual(self.state(card)[:3], ('triaged', 'work_done', 'guiding'))
            self.assertEqual(self.literals(card), [])
            self.commit(card, 'routing_exception')
        self.assertEqual(self.state(card)[:3], ('routing_exception', 'work_done', 'guiding'))
        self.assertEqual(self.literals(card), [('route.exception',)])

    def test_child_ends_first_parent_wait_rechecks_and_other_cards_do_not_contaminate(self):
        card = self.card()
        self.audience(card)
        other = self.card()
        self.audience(other)
        rival = self.card(tenant=RIVAL)
        self.audience(rival, tenant=RIVAL)
        with self.connect() as left, self.connect() as right, ThreadPoolExecutor(max_workers=1) as pool:
            left.execute('BEGIN')
            left.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR NO KEY UPDATE', (TENANT, card))
            left.execute("UPDATE spine.audiences SET status='served' WHERE tenant_id=%s AND card_id=%s", (TENANT, card))
            future = pool.submit(self.commit, card, conn=right)
            self.blocked(right, left)
            left.commit()
            future.result(4)
        self.assertEqual(self.state(card)[0], 'closed_not_campus')
        self.assertEqual(self.state(other)[0], 'triaged')
        self.assertEqual(self.literals(other), [])

    def test_child_update_started_first_cannot_commit_after_terminal_wins(self):
        card = self.card()
        self.audience(card, status='served')
        with self.connect() as child, self.connect() as parent, ThreadPoolExecutor(max_workers=1) as pool:
            child.execute('BEGIN')
            child.execute("UPDATE spine.audiences SET status='unserved' WHERE tenant_id=%s AND card_id=%s", (TENANT, card))
            # Existing child UPDATE is in flight; the engine must not wait for it.
            future = pool.submit(self.commit, card, conn=parent)
            future.result(3)
            with self.assertRaises(psycopg.errors.CheckViolation):
                child.commit()
        self.assertEqual(self.state(card)[0], 'closed_not_campus')
        self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE tenant_id=%s AND card_id=%s', (TENANT, card)).fetchall(), [('served',)])
        self.assertEqual(self.literals(card), [('report.dispositioned',)])

    def test_two_engines_only_winner_has_effect_and_event(self):
        card = self.card()
        with self.connect() as first, self.connect() as second, ThreadPoolExecutor(max_workers=1) as pool:
            first.execute('BEGIN')
            self.commit(card, 'routing_exception', conn=first)
            future = pool.submit(self.commit, card, 'routing_success', conn=second)
            self.blocked(second, first)
            first.commit()
            with self.assertRaisesRegex(ValueError, 'something else has moved it'):
                future.result(4)
        self.assertEqual(self.state(card)[:3], ('routing_exception', 'work_done', 'guiding'))
        self.assertEqual(self.literals(card), [('route.exception',)])

    def test_tenant_confusion_and_missing_parent_refuse_before_state_details(self):
        card = self.card(tenant=RIVAL)
        with self.connect() as c:
            with c.transaction():
                c.execute('SET LOCAL ROLE spine_app')
                messages = []
                for target in (card, str(uuid.uuid4())):
                    with self.assertRaises(ValueError) as got:
                        self.commit(target, conn=c)
                    messages.append(str(got.exception))
                self.assertEqual(messages, ['No card is readable in this campus for this action'] * 2)
        self.assertEqual(self.literals(card), [])

    def assigned(self):
        card = self.card(base='active', resolve='owner_assigned')
        now = datetime.now(timezone.utc)
        assignment = assign_card(self.conn, tenant_id=TENANT, card_id=card,
            assignee_ref=HANDLE, assigned_by=HANDLE, now=now, ack_deadline=now + timedelta(minutes=30))
        return card, assignment, now

    def reviewed_ack(self, c, target, card, now, reauthorize):
        with c.transaction(), c.cursor() as cur:
            result = locked_dispatch_review(cur, tenant_id=TENANT, target_id=target, act='assignment_ack',
                actor=self.actor, proposal={}, review_key=b'fictional-review-key', reauthorize=reauthorize)
            acknowledge(c, tenant_id=TENANT, card_id=card, now=now)
            return result

    def test_reviewed_dispatch_refreshes_authority_after_parent_wait_before_ack(self):
        card, assignment, now = self.assigned()
        calls = []
        with self.connect() as left, self.connect() as right, ThreadPoolExecutor(max_workers=1) as pool:
            left.execute('BEGIN')
            left.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE', (TENANT, card))
            def revoked():
                calls.append('postwait reauthorization refused')
                raise PermissionError('fictional expired session')
            future = pool.submit(self.reviewed_ack, right, assignment, card, now, revoked)
            self.blocked(right, left)
            self.assertEqual(calls, [])
            left.commit()
            with self.assertRaisesRegex(PermissionError, 'expired session'):
                future.result(4)
        self.assertEqual(calls, ['postwait reauthorization refused'])
        self.assertEqual(self.state(card)[1:3], ('owner_assigned', 'guiding'))
        self.assertEqual(self.literals(card), [('assign.assigned',)])
        self.assertEqual(self.conn.execute('SELECT state FROM spine.assignment_states WHERE assignment_id=%s', (assignment,)).fetchone()[0], 'assigned')

    def test_reviewed_ack_engine_has_no_late_existing_child_row_wait(self):
        card, assignment, now = self.assigned()
        self.audience(card)
        calls = []
        with self.connect() as child, self.connect() as parent, ThreadPoolExecutor(max_workers=1) as pool:
            child.execute('BEGIN')
            child.execute('SELECT audience_idx FROM spine.audiences WHERE tenant_id=%s AND card_id=%s FOR UPDATE', (TENANT, card))
            def current():
                calls.append('current')
                return dict(self.actor), b'fictional-review-key'
            future = pool.submit(self.reviewed_ack, parent, assignment, card, now, current)
            try:
                result = future.result(3)
            finally:
                child.rollback()
        self.assertEqual(calls, ['current'])
        self.assertEqual(result['target']['resolve_after'], 'acknowledged')
        self.assertEqual(self.state(card)[1:3], ('acknowledged', 'guiding'))
        self.assertEqual(self.literals(card), [('assign.assigned',), ('assign.acknowledged',)])
        self.observations.append('Reviewed acknowledgment completed under existing child FOR UPDATE without a post-reauthorization row wait; callback is a fictional server-authority seam, not an HTTP/cookie qualification.')
