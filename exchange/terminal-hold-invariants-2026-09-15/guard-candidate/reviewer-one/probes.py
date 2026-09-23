"""Independent challenges; finite fixture reuse, no product edits or providers."""
from concurrent.futures import ThreadPoolExecutor
import unittest
import psycopg
from packages.spine.tests import test_console_holds as hold_fixtures
from packages.spine.tests import test_holds_review as holds_cases
from packages.spine.tests import test_notice_action_review as notice_cases
from packages.spine.tests import test_terminal_holds as candidate_cases
from packages.spine.terminal_holds import lock_hold_cards

TENANT=hold_fixtures.TENANT

class StorageChecks(unittest.TestCase):
    setUpClass=classmethod(hold_fixtures.Holds.setUpClass.__func__)
    tearDownClass=classmethod(hold_fixtures.Holds.tearDownClass.__func__)
    _card=hold_fixtures.Holds._card
    _audience=hold_fixtures.Holds._audience
    _live_notice=hold_fixtures.Holds._live_notice
    _connection=holds_cases.HoldsReview._connection
    _wait_for_blocker=holds_cases.HoldsReview._wait_for_blocker

    def ended(self,card):
        self.conn.execute("INSERT INTO spine.audiences(tenant_id,card_id,audience_idx,status) VALUES(%s,%s,0,'served')",(TENANT,card))

    def test_protect_complete_wins_and_late_approved_notice_refuses_i6(self):
        card=self._card(base='active');self.ended(card)
        with self._connection() as parent,self._connection() as child,ThreadPoolExecutor(max_workers=1) as pool:
            parent.execute('BEGIN')
            parent.execute("UPDATE spine.cards SET protect='protect_complete' WHERE card_id=%s",(card,))
            def publish():
                with child.transaction():self._live_notice(card,conn=child,state='approved')
            f=pool.submit(publish)
            try:self._wait_for_blocker(child,parent)
            finally:parent.commit()
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:f.result(timeout=8)
            self.assertEqual(caught.exception.diag.constraint_name,'card_hold_i6')
        self.assertEqual(self.conn.execute('SELECT base,protect FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('active','protect_complete'))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.notices WHERE card_id=%s',(card,)).fetchone()[0],0)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.approvals WHERE card_id=%s',(card,)).fetchone()[0],0)

    def test_new_audience_wins_and_waiting_protect_complete_refuses_i1(self):
        card=self._card(base='active')
        with self._connection() as child,self._connection() as parent,ThreadPoolExecutor(max_workers=1) as pool:
            child.execute('BEGIN');self._audience(card,conn=child)
            child.execute('SET CONSTRAINTS ALL IMMEDIATE')
            def complete():
                with parent.transaction():parent.execute("UPDATE spine.cards SET protect='protect_complete' WHERE card_id=%s",(card,))
            f=pool.submit(complete)
            try:self._wait_for_blocker(parent,child)
            finally:child.commit()
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:f.result(timeout=8)
            self.assertEqual(caught.exception.diag.constraint_name,'card_hold_i1')
        self.assertEqual(self.conn.execute('SELECT protect FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('none',))
        self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s',(card,)).fetchone(),('unserved',))

    def test_reopened_final_state_allows_approved_correction_and_reterminal_refuses(self):
        card=self._card();self.ended(card)
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.cards SET base='closed_not_campus',protect='protect_complete' WHERE card_id=%s",(card,))
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.cards SET base='active' WHERE card_id=%s",(card,))
            self._live_notice(card,state='approved')
            self.conn.execute("UPDATE spine.cards SET base='reopened_for_correction',prior_terminal='closed_not_campus' WHERE card_id=%s",(card,))
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            with self.conn.transaction():
                self.conn.execute("UPDATE spine.cards SET base='closed_not_campus',prior_terminal=NULL WHERE card_id=%s",(card,))
        self.assertEqual(caught.exception.diag.constraint_name,'card_hold_i5')
        self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('reopened_for_correction',))

    def test_savepoint_rolled_back_child_does_not_leave_a_phantom_hold(self):
        card=self._card()
        with self.conn.transaction():
            self.conn.execute('SAVEPOINT discarded_child');self._audience(card)
            self.conn.execute('ROLLBACK TO SAVEPOINT discarded_child')
            self.conn.execute("UPDATE spine.cards SET base='closed_not_campus',protect='protect_complete' WHERE card_id=%s",(card,))
            self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.audiences WHERE card_id=%s',(card,)).fetchone()[0],0)

    def test_invoker_context_changed_after_write_refuses_at_deferred_commit(self):
        card=self._card()
        with self._connection() as c:
            c.execute('SET ROLE spine_app')
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                with c.transaction():
                    self._audience(card,conn=c)
                    c.execute("SET LOCAL app.tenant_id='00000000-0000-4000-8000-000000000001'")
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.audiences WHERE card_id=%s',(card,)).fetchone()[0],0)

    def test_literal_current_parent_tuple_and_transaction_requirement(self):
        card=self._card()
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError):lock_hold_cards(cur,tenant_id=TENANT,card_ids=[card])
        with self.conn.transaction(),self.conn.cursor() as cur:
            self.conn.execute("UPDATE spine.cards SET base='reopened_for_correction',resolve='in_progress',protect='guiding',overlay='engaged',prior_terminal='closed_not_campus',stale_pending=true WHERE card_id=%s",(card,))
            self.assertEqual(lock_hold_cards(cur,tenant_id=TENANT,card_ids=[card.upper(),card]),
                {card:('reopened_for_correction','in_progress','guiding','engaged','closed_not_campus',True)})

    def test_existing_approval_fk_holders_serialize_without_upgrade_deadlock(self):
        # Independent two concurrent commits, rather than forcing the first
        # validator with SET CONSTRAINTS before starting the second commit.
        card=self._card();self._audience(card)
        with self._connection() as a,self._connection() as b,ThreadPoolExecutor(max_workers=2) as pool:
            a.execute('BEGIN');b.execute('BEGIN')
            self._live_notice(card,conn=a,state='approved');self._live_notice(card,conn=b,state='approved')
            left=pool.submit(a.commit);right=pool.submit(b.commit)
            left.result(timeout=8);right.result(timeout=8)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.notices WHERE card_id=%s',(card,)).fetchone()[0],2)

class HoldsChecks(unittest.TestCase):
    setUpClass=classmethod(hold_fixtures.Holds.setUpClass.__func__)
    tearDownClass=classmethod(hold_fixtures.Holds.tearDownClass.__func__)
    setUp=holds_cases.HoldsReview.setUp
    _sign_in=hold_fixtures.Holds._sign_in
    _post=hold_fixtures.Holds._post
    _card=hold_fixtures.Holds._card
    _audience=hold_fixtures.Holds._audience
    _live_notice=hold_fixtures.Holds._live_notice
    _task=hold_fixtures.Holds._task
    _fixture=holds_cases.HoldsReview._fixture
    _review=holds_cases.HoldsReview._review
    _final=holds_cases.HoldsReview._final
    _state=holds_cases.HoldsReview._state
    _connection=holds_cases.HoldsReview._connection
    _wait_for_blocker=holds_cases.HoldsReview._wait_for_blocker
    _http_wait=holds_cases.HoldsReview._http_wait

    def test_unchanged_postwait_cookie_witness(self):
        candidate_cases.ReviewLocks.test_new_parent_wait_precedes_holds_session_check(self)

    def test_resolve_axis_change_invalidates_both_exact_holds_reviews(self):
        for act in ('audience_discharge','notice_resolve'):
            card,target,path=self._fixture(act);review=self._review(path)
            self.conn.execute("UPDATE spine.cards SET resolve='owner_assigned' WHERE card_id=%s",(card,))
            response=self._final(path,review)
            self.assertEqual(response.status_code,409,response.text)
            self.assertEqual(self._state(act,card,target),'unserved' if act=='audience_discharge' else 'notice_active')

class NoticeChecks(unittest.TestCase):
    setUpClass=classmethod(notice_cases.NoticeActionReview.setUpClass.__func__)
    tearDownClass=classmethod(notice_cases.NoticeActionReview.tearDownClass.__func__)
    setUp=notice_cases.NoticeActionReview.setUp
    _drafted=notice_cases.NoticeActionReview._drafted
    _sign_in=notice_cases.NoticeActionReview._sign_in
    _assert_unsigned=notice_cases.NoticeActionReview._assert_unsigned
    _review=notice_cases.NoticeActionReview._review
    _body=notice_cases.NoticeActionReview._body
    _confirm=notice_cases.NoticeActionReview._confirm
    _count=notice_cases.NoticeActionReview._count
    _connection=notice_cases.NoticeActionReview._connection
    _wait_for_blocker=notice_cases.NoticeActionReview._wait_for_blocker
    _http_wait=notice_cases.NoticeActionReview._http_wait

    def test_unchanged_postwait_cookie_witness(self):
        candidate_cases.NoticeLocks.test_new_parent_gate_precedes_approval_and_refusal_cookie_check(self)

    def test_actual_named_floor_maps_to_exact_refusal_and_rolls_back(self):
        from packages.spine.notify.notice_action_review import APPROVAL_REFUSED
        card,notice=self._drafted();self._sign_in()
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
            self.conn.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE card_id=%s",(card,))
        reviewed=self._review(notice)
        response=self._confirm(notice,reviewed)
        self.assertEqual((response.status_code,response.json()),(409,{'detail':APPROVAL_REFUSED}))
        self._assert_unsigned(card,notice)
        self.assertEqual(self._count(card,'notice.approved'),0)

    def test_unrelated_real_check_is_not_relabelled_as_a_named_hold_refusal(self):
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        card,notice=self._drafted();self._sign_in()
        reviewed=self._review(notice,reason='Fictional unrelated check probe.')
        self.conn.execute("ALTER TABLE spine.approvals ADD CONSTRAINT independent_nonhold_probe CHECK(reason<>'Fictional unrelated check probe.')")
        try:
            with TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
                response=client.post(f'/api/console/notices/{notice}/approve',json=self._body(reviewed))
            self.assertEqual(response.status_code,500,response.text)
            self._assert_unsigned(card,notice)
            self.assertEqual(self._count(card,'notice.approved'),0)
        finally:self.conn.execute('ALTER TABLE spine.approvals DROP CONSTRAINT independent_nonhold_probe')
