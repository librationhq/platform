"""Committed-state predicates and actual lock waits; fictional PostgreSQL only."""
from concurrent.futures import ThreadPoolExecutor
import time, unittest, uuid
import psycopg
from packages.spine.tests import db_util
from packages.spine.tests import test_console_holds as holds_fixture
from packages.spine.tests.test_console_holds import TENANT
from packages.spine.tests import test_holds_review as holds_review_fixture
from packages.spine.tests import test_notice_action_review as notice_fixture
from packages.spine.tests import test_confession as correction_fixture

TERMINALS=('resolved','closed_unverified','closed_not_campus','merged')
LIVE=('approved','dispatching','notice_active')

class Storage(unittest.TestCase):
    setUpClass=classmethod(holds_fixture.Holds.setUpClass.__func__)
    tearDownClass=classmethod(holds_fixture.Holds.tearDownClass.__func__)
    _card=holds_fixture.Holds._card;_audience=holds_fixture.Holds._audience;_live_notice=holds_fixture.Holds._live_notice
    _connection=holds_review_fixture.HoldsReview._connection;_wait_for_blocker=holds_review_fixture.HoldsReview._wait_for_blocker

    def move(self,c,card,base='closed_not_campus',protect=None):
        resolve='verified_resolved' if base=='resolved' else 'closed_unverified' if base=='closed_unverified' else 'none'
        if protect is None:protect='protect_complete' if base=='resolved' else 'none'
        c.execute('UPDATE spine.cards SET base=%s,resolve=%s,protect=%s WHERE card_id=%s',(base,resolve,protect,card))

    def ended(self,card,c=None):
        (c or self.conn).execute("INSERT INTO spine.audiences(tenant_id,card_id,audience_idx,status) VALUES(%s,%s,-1,'served')",(TENANT,card))

    def test_all_terminal_bases_refuse_unserved_and_live(self):
        for base in TERMINALS:
            for kind in ('unserved',*LIVE):
                with self.subTest(base=base,kind=kind):
                    card=self._card();self._audience(card)
                    if kind!='unserved':
                        self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
                        self._live_notice(card,state=kind)
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        with self.conn.transaction():self.move(self.conn,card,base)
                    self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('triaged',))

    def test_terminal_insert_and_later_child_write_both_refuse(self):
        for base in TERMINALS:
            for child in ('unserved','live'):
                for together in (True,False):
                    with self.subTest(base=base,child=child,together=together):
                        card=str(uuid.uuid4())
                        def parent():
                            self.conn.execute('INSERT INTO spine.cards(card_id,tenant_id) VALUES(%s,%s)',(card,TENANT));self.move(self.conn,card,base)
                        if not together:
                            with self.conn.transaction():parent()
                        with self.assertRaises(psycopg.errors.CheckViolation):
                            with self.conn.transaction():
                                if together:parent()
                                if child=='unserved':self._audience(card)
                                else:self.ended(card);self._live_notice(card,idx=-1)

    def test_i1_every_base_and_reopened_has_no_blanket_exemption(self):
        for base in ('received','understanding','triage_review','triaged','routing_exception','active','resolved_pending_proof',*TERMINALS,'reopened_for_correction'):
            with self.subTest(base=base):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    with self.conn.transaction():
                        card=self._card();self._audience(card)
                        self.conn.execute("UPDATE spine.cards SET base=%s,protect='protect_complete',resolve=%s,prior_terminal=%s WHERE card_id=%s",(base,'verified_resolved' if base in ('resolved','resolved_pending_proof') else 'closed_unverified' if base=='closed_unverified' else 'none','resolved' if base=='reopened_for_correction' else None,card))

    def test_i6_active_only_preserves_reopened_correction_and_pending_scope(self):
        for base in ('active','reopened_for_correction','resolved_pending_proof'):
            card=self._card();self.ended(card)
            def write():
                self.conn.execute("UPDATE spine.cards SET base=%s,protect='protect_complete',resolve='verified_resolved',prior_terminal=%s WHERE card_id=%s",(base,'resolved' if base=='reopened_for_correction' else None,card))
                self._live_notice(card,idx=-1)
            if base=='active':
                with self.assertRaises(psycopg.errors.CheckViolation):
                    with self.conn.transaction():write()
            else:
                with self.conn.transaction():write()
                self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone()[0],base)

    def test_resting_notices_zero_and_ended_audiences_are_legal(self):
        for base in TERMINALS:
            for status in (None,'served','discharged'):
                with self.subTest(base=base,status=status),self.conn.transaction():
                    card=self._card()
                    if status:
                        self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx,status,discharged_by,discharge_reason) VALUES(%s,%s,-1,%s,%s,%s)',(TENANT,card,status,'operator' if status=='discharged' else None,'Obligation ended.' if status=='discharged' else None))
                        for state in ('draft','pending_approval'):
                            self.conn.execute('INSERT INTO spine.notices(tenant_id,card_id,audience_idx,state,owner_ref) VALUES(%s,%s,-1,%s,%s)',(TENANT,card,state,'operator'))
                    self.move(self.conn,card,base)

    def test_final_rows_not_obsolete_trigger_images(self):
        card=self._card()
        with self.conn.transaction():
            self.move(self.conn,card);self._audience(card)
            self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
        self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('closed_not_campus',))
        # Two queued parent images, only the landed final base controls I6.
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.cards SET base='active',protect='protect_complete' WHERE card_id=%s",(card,))
            self._live_notice(card)
            self.conn.execute("UPDATE spine.cards SET base='reopened_for_correction',prior_terminal='closed_not_campus' WHERE card_id=%s",(card,))

    def test_bad_final_rows_roll_back_event_approval_and_delivery(self):
        card=self._card();self._audience(card)
        before=self.conn.execute('SELECT count(*) FROM spine.approvals WHERE card_id=%s',(card,)).fetchone()[0]
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                notice=self._live_notice(card)
                self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'notice.resolved','{}')",(TENANT,card))
                self.conn.execute("INSERT INTO spine.delivery_projections(tenant_id,notice_id,recipient_ref,channel,state) VALUES(%s,%s,'person@example.edu','email','queued')",(TENANT,notice))
                self.move(self.conn,card)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.approvals WHERE card_id=%s',(card,)).fetchone()[0],before)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.notices WHERE card_id=%s',(card,)).fetchone()[0],0)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE card_id=%s',(card,)).fetchone()[0],0)

    def test_immediate_constraints_refuse_transient_bad_state_but_allow_good_final(self):
        card=self._card();self._audience(card)
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                self.move(self.conn,card);self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
            self.move(self.conn,card);self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')

    def test_replica_mode_cannot_bypass_and_no_when_filter(self):
        card=self._card();self._audience(card)
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                self.conn.execute("SET LOCAL session_replication_role='replica'");self.move(self.conn,card)
        rows=self.conn.execute("SELECT tgenabled,tgdeferrable,tginitdeferred,tgqual FROM pg_trigger WHERE tgname LIKE 'hold_invariants_%' ORDER BY tgname").fetchall()
        self.assertEqual(rows,[('A',True,True,None)]*3)

    def test_non_read_committed_refuses_even_currently_clean(self):
        for isolation in ('REPEATABLE READ','SERIALIZABLE'):
            with self.subTest(isolation=isolation),self._connection() as c:
                with self.assertRaises(psycopg.errors.FeatureNotSupported):
                    with c.transaction():
                        c.execute('SET TRANSACTION ISOLATION LEVEL '+isolation);self._card(conn=c)

    def test_app_role_reads_real_obligations_and_rejects_missing_visibility(self):
        card=self._card();self._audience(card)
        with self._connection() as c:
            c.execute('SET ROLE spine_app')
            with self.assertRaises(psycopg.errors.CheckViolation):
                with c.transaction():self.move(c,card)
            c.execute("SELECT set_config('app.tenant_id','00000000-0000-4000-8000-000000000001',false)")
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                c.execute('SELECT spine.check_card_hold_invariants(%s,%s)',(TENANT,card))

    def _race(self,first,second,first_commit=True):
        with self._connection() as left,self._connection() as right,ThreadPoolExecutor(max_workers=1) as pool:
            left.execute('BEGIN');first(left)
            future=pool.submit(lambda: self._transaction(right,second))
            self._wait_for_blocker(right,left)
            left.commit() if first_commit else left.rollback()
            return future

    def _transaction(self,c,action):
        with c.transaction():action(c)

    def test_terminal_wins_then_child_commit_refuses_after_wait(self):
        for kind in ('audience','notice'):
            with self.subTest(kind=kind):
                card=self._card();self.ended(card)
                def child(c):
                    if kind=='audience':self._audience(card,idx=2,conn=c)
                    else:self._live_notice(card,idx=-1,conn=c)
                future=self._race(lambda c:self.move(c,card),child)
                with self.assertRaises(psycopg.errors.CheckViolation):future.result()

    def test_child_wins_then_terminal_sees_fresh_committed_hold(self):
        for kind in ('audience','notice'):
            with self.subTest(kind=kind):
                card=self._card();self.ended(card)
                def child(c):
                    if kind=='audience':self._audience(card,idx=2,conn=c)
                    else:self._live_notice(card,idx=-1,conn=c)
                    c.execute('SET CONSTRAINTS ALL IMMEDIATE')
                future=self._race(child,lambda c:self.move(c,card))
                with self.assertRaises(psycopg.errors.CheckViolation):future.result()

    def test_two_existing_fk_holders_serialize_without_upgrade_deadlock(self):
        card=self._card()
        with self._connection() as a,self._connection() as b,ThreadPoolExecutor(max_workers=1) as pool:
            a.execute('BEGIN');b.execute('BEGIN')
            self._audience(card,idx=1,conn=a);self._audience(card,idx=2,conn=b)
            # Each already has the FK KEY SHARE; validation needs NO KEY UPDATE.
            a.execute('SET CONSTRAINTS ALL IMMEDIATE')
            f=pool.submit(b.commit);self._wait_for_blocker(b,a);a.commit();f.result(timeout=8)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.audiences WHERE card_id=%s',(card,)).fetchone()[0],2)

    def test_two_approval_fk_holders_also_complete_without_upgrade_cycle(self):
        card=self._card();self._audience(card)
        with self._connection() as a,self._connection() as b,ThreadPoolExecutor(max_workers=1) as pool:
            a.execute('BEGIN');b.execute('BEGIN')
            self._live_notice(card,conn=a,state='approved')
            self._live_notice(card,conn=b,state='approved')
            a.execute('SET CONSTRAINTS ALL IMMEDIATE')
            f=pool.submit(b.commit);self._wait_for_blocker(b,a);a.commit();f.result(timeout=8)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.notices WHERE card_id=%s',(card,)).fetchone()[0],2)

    def test_disjoint_cards_do_not_share_parent_gate(self):
        one=self._card();two=self._card()
        with self._connection() as a,self._connection() as b:
            a.execute('BEGIN');self.move(a,one)
            with b.transaction():self._audience(two,conn=b)
            a.commit()

    def test_parent_gate_never_waits_on_locked_child_to_evaluate(self):
        card=self._card();self.ended(card)
        with self._connection() as child:
            child.execute('BEGIN');child.execute("UPDATE spine.audiences SET status='unserved' WHERE card_id=%s",(card,))
            with self.conn.transaction():self.move(self.conn,card)
            with self.assertRaises(psycopg.errors.CheckViolation):child.commit()

    def test_sorted_multicard_set_before_writes(self):
        from packages.spine.terminal_holds import lock_hold_cards
        ids=[self._card(),self._card()]
        with self._connection() as a,self._connection() as b,ThreadPoolExecutor(max_workers=1) as pool:
            a.execute('BEGIN')
            with a.cursor() as cur:rows=lock_hold_cards(cur,tenant_id=TENANT,card_ids=ids[::-1])
            self.assertEqual(list(rows),sorted(ids))
            def other():
                with b.transaction(),b.cursor() as cur:
                    lock_hold_cards(cur,tenant_id=TENANT,card_ids=ids)
                    for card in ids:self._audience(card,conn=b)
            f=pool.submit(other);self._wait_for_blocker(b,a);a.commit();f.result(timeout=8)

    def test_child_relocation_validates_both_parents(self):
        one=self._card();two=self._card();self._audience(one)
        with self.conn.transaction():self.move(self.conn,two)
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():self.conn.execute('UPDATE spine.audiences SET card_id=%s WHERE card_id=%s',(two,one))

    def test_real_discharge_and_ending_win_before_terminal_recheck(self):
        from packages.spine.protect import discharge_audience
        from packages.spine.notify.lifecycle import resolve_notice
        for act in ('discharge','resolve'):
            card=self._card();self._audience(card)
            notice=self._live_notice(card) if act=='resolve' else None
            def end(c):
                if notice:resolve_notice(c,tenant_id=TENANT,notice_id=notice,actor_ref='operator',reason='The reviewed notice ends.')
                else:discharge_audience(c,tenant_id=TENANT,card_id=card,audience_idx=0,actor_ref='operator',reason='This obligation is no longer owed.')
                c.execute('SET CONSTRAINTS ALL IMMEDIATE')
            self._race(end,lambda c:self.move(c,card)).result()
            self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('closed_not_campus',))

    def test_terminal_first_refuses_existing_hold_then_real_release_proceeds(self):
        from packages.spine.protect import discharge_audience
        from packages.spine.notify.lifecycle import resolve_notice
        for act in ('discharge','resolve'):
            card=self._card();self._audience(card)
            notice=self._live_notice(card) if act=='resolve' else None
            with self._connection() as a,self._connection() as b,ThreadPoolExecutor(max_workers=1) as pool:
                a.execute('BEGIN');self.move(a,card)
                def ending():
                    with b.transaction():
                        if notice:resolve_notice(b,tenant_id=TENANT,notice_id=notice,actor_ref='operator',reason='The reviewed notice ends.')
                        else:discharge_audience(b,tenant_id=TENANT,card_id=card,audience_idx=0,actor_ref='operator',reason='The obligation ends.')
                f=pool.submit(ending);self._wait_for_blocker(b,a)
                with self.assertRaises(psycopg.errors.CheckViolation):a.commit()
                f.result(timeout=8)
            with self.conn.transaction():self.move(self.conn,card)

    def test_actual_stale_open_and_terminal_both_orders(self):
        from packages.spine.escalation import _open
        for first in ('terminal','open'):
            card=self._card()
            def opening(c):_open(c,tenant_id=TENANT,card_id=card,kind='fixture-clock',literal='report.stale_escalated',payload={'clock_minutes':1})
            if first=='terminal':
                future=self._race(lambda c:self.move(c,card),opening)
                with self.assertRaises(psycopg.errors.CheckViolation):future.result()
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.escalation_tasks WHERE card_id=%s',(card,)).fetchone()[0],0)
            else:
                future=self._race(opening,lambda c:self.move(c,card))
                with self.assertRaises(psycopg.errors.CheckViolation):future.result()

    def test_task_rows_are_not_a_new_i5_predicate(self):
        card=self._card()
        self.conn.execute("INSERT INTO spine.escalation_tasks(tenant_id,card_id,kind) VALUES(%s,%s,'legacy-flag-mismatch')",(TENANT,card))
        with self.conn.transaction():self.move(self.conn,card)
        self.assertEqual(self.conn.execute('SELECT stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),(False,))

    def test_actual_stale_resolution_then_terminal_and_no_child_lock_wait(self):
        from packages.spine.escalation import _open,resolve_stale_task
        from packages.spine.terminal_holds import lock_hold_cards
        card=self._card();_open(self.conn,tenant_id=TENANT,card_id=card,kind='fixture-clock',literal='report.stale_escalated',payload={'clock_minutes':1})
        task=str(self.conn.execute('SELECT task_id FROM spine.escalation_tasks WHERE card_id=%s',(card,)).fetchone()[0])
        def resolution(c):resolve_stale_task(c,tenant_id=TENANT,task_id=task,actor_ref='operator',reason='The task has been answered.')
        def terminal(c):
            with c.cursor() as cur:lock_hold_cards(cur,tenant_id=TENANT,card_ids=[card])
            self.move(c,card)
        self._race(resolution,terminal).result()

    def test_app_role_clean_write_and_cross_tenant_child_refusal(self):
        card=self._card()
        with self._connection() as c:
            c.execute('SET ROLE spine_app')
            with c.transaction():self._audience(card,conn=c)
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                c.execute("INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES('00000000-0000-4000-8000-000000000001',%s,99)",(card,))

    def test_legacy_preflight_refuses_without_rewriting_then_clean_install(self):
        migration=next(path for path in db_util.MIGRATIONS
                       if path.name=='0126_committed_cards_keep_their_holds.sql')
        card=self._card();self._audience(card)
        # A rollback-only simulation of the pre-install database, never deployed history.
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.conn.transaction():
                for table in ('cards','audiences','notices'):
                    self.conn.execute(f'ALTER TABLE spine.{table} DISABLE TRIGGER hold_invariants_{table}')
                self.move(self.conn,card)
                text=migration.read_text();preflight=text[text.index('-- PREFLIGHT BEGIN'):text.index('-- PREFLIGHT END')]
                self.conn.execute(preflight)
        self.assertEqual(self.conn.execute('SELECT base FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('triaged',))
        with self.conn.transaction():self.conn.execute(preflight)

class ReviewLocks(unittest.TestCase):
    setUpClass=classmethod(holds_fixture.Holds.setUpClass.__func__)
    tearDownClass=classmethod(holds_fixture.Holds.tearDownClass.__func__)
    setUp=holds_review_fixture.HoldsReview.setUp;_sign_in=holds_fixture.Holds._sign_in;_post=holds_fixture.Holds._post
    _card=holds_fixture.Holds._card;_audience=holds_fixture.Holds._audience;_live_notice=holds_fixture.Holds._live_notice;_task=holds_fixture.Holds._task
    _fixture=holds_review_fixture.HoldsReview._fixture;_review=holds_review_fixture.HoldsReview._review;_final=holds_review_fixture.HoldsReview._final
    _state=holds_review_fixture.HoldsReview._state;_http_wait=holds_review_fixture.HoldsReview._http_wait
    _connection=holds_review_fixture.HoldsReview._connection;_wait_for_blocker=holds_review_fixture.HoldsReview._wait_for_blocker
    def test_new_parent_wait_precedes_holds_session_check(self):
        for act in ('audience_discharge','notice_resolve'):
            for prepare in (False,True):
                with self.subTest(act=act,prepare=prepare):
                    card,target,path=self._fixture(act);review=self._review(path)
                    with self._connection() as blocker:
                        blocker.execute('BEGIN');blocker.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR NO KEY UPDATE',(card,))
                        response=self._http_wait(path,review,blocker,expires=True,prepare=prepare)
                    self.assertEqual(response.status_code,401,response.text)
                    self.assertEqual(self._state(act,card,target),'unserved' if act=='audience_discharge' else 'notice_active')

    def test_changed_parent_axes_invalidate_old_holds_review(self):
        for act in ('audience_discharge','notice_resolve'):
            card,target,path=self._fixture(act);review=self._review(path)
            self.conn.execute("UPDATE spine.cards SET overlay='engaged' WHERE card_id=%s",(card,))
            self.assertEqual(self._final(path,review).status_code,409)

class NoticeLocks(unittest.TestCase):
    setUpClass=classmethod(notice_fixture.NoticeActionReview.setUpClass.__func__)
    tearDownClass=classmethod(notice_fixture.NoticeActionReview.tearDownClass.__func__)
    setUp=notice_fixture.NoticeActionReview.setUp
    _drafted=notice_fixture.NoticeActionReview._drafted
    _sign_in=notice_fixture.NoticeActionReview._sign_in
    _assert_unsigned=notice_fixture.NoticeActionReview._assert_unsigned
    _connection=notice_fixture.NoticeActionReview._connection
    _wait_for_blocker=notice_fixture.NoticeActionReview._wait_for_blocker
    _review=notice_fixture.NoticeActionReview._review
    _body=notice_fixture.NoticeActionReview._body
    _confirm=notice_fixture.NoticeActionReview._confirm
    _count=notice_fixture.NoticeActionReview._count
    _http_wait=notice_fixture.NoticeActionReview._http_wait

    def test_new_parent_gate_precedes_approval_and_refusal_cookie_check(self):
        for act in ('approve','reject'):
            for phase in ('prepare','final'):
                with self.subTest(act=act,phase=phase):
                    card,notice=self._drafted();self._sign_in();review=self._review(notice,act)
                    with self._connection() as blocker:
                        blocker.execute('BEGIN');blocker.execute('SELECT card_id FROM spine.cards WHERE card_id=%s FOR NO KEY UPDATE',(card,))
                        response=self._http_wait(notice,act,review,blocker,expires=True,phase=phase)
                    self.assertEqual(response.status_code,401,response.text);self._assert_unsigned(card,notice)

    def test_new_parent_state_is_bound_for_both_notice_acts(self):
        for act in ('approve','reject'):
            card,notice=self._drafted();self._sign_in();review=self._review(notice,act)
            self.conn.execute("UPDATE spine.cards SET overlay='engaged' WHERE card_id=%s",(card,))
            self.assertEqual(self._confirm(notice,review,act).status_code,409)
            self._assert_unsigned(card,notice)

    def test_approval_over_terminal_refuses_at_commit_without_success_receipt(self):
        card,notice=self._drafted();self._sign_in()
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
            self.conn.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE card_id=%s",(card,))
        reviewed=self._review(notice)
        result=self._confirm(notice,reviewed)
        self.assertEqual(result.status_code,409,result.text);self._assert_unsigned(card,notice)
        self.assertEqual(self._count(card,'notice.approved'),0)

    def test_terminal_refusal_still_available_without_new_approval_prerequisite(self):
        card,notice=self._drafted();self._sign_in()
        with self.conn.transaction():
            self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
            self.conn.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE card_id=%s",(card,))
        review=self._review(notice,'reject');result=self._confirm(notice,review,'reject')
        self.assertEqual(result.status_code,200,result.text)

class CorrectionDependency(unittest.TestCase):
    setUpClass=classmethod(correction_fixture.Confession.setUpClass.__func__)
    tearDownClass=classmethod(correction_fixture.Confession.tearDownClass.__func__)
    _n=0
    _seed_member=correction_fixture.Confession._seed_member
    _a_signed_notice=correction_fixture.Confession._a_signed_notice
    _confession_snapshot=correction_fixture.Confession._confession_snapshot
    _card_counts=correction_fixture.Confession._card_counts

    def test_direct_correction_preserves_current_and_unimplemented_g4_boundaries(self):
        from packages.spine.tests.test_confession import T
        from packages.spine.notify.confession import compose_and_approve_confession
        from packages.spine.notify.lifecycle import withdraw_from_approved_notice
        from packages.spine.protect import discharge_audience
        for completed in (False,True):
            with self.subTest(completed=completed):
                card,notice,_,ref=self._a_signed_notice()
                snapshot=self._confession_snapshot(card,notice,ref)
                if completed:
                    withdraw_from_approved_notice(self.conn,tenant_id=T,notice_id=notice,
                        actor_ref='operator',reason='The approved notice is withdrawn.')
                    discharge_audience(self.conn,tenant_id=T,card_id=card,audience_idx=0,
                        actor_ref='operator',reason='This obligation is no longer owed.')
                    self.conn.execute("UPDATE spine.cards SET base='closed_not_campus',protect='protect_complete' WHERE card_id=%s",(card,))
                    self.conn.execute("UPDATE spine.cards SET base='reopened_for_correction',prior_terminal='closed_not_campus' WHERE card_id=%s",(card,))
                before=self._card_counts(card)
                def correction():return compose_and_approve_confession(self.conn,tenant_id=T,
                    card_id=card,confession_snapshot_id=snapshot,approver_ref='dean-rivera',
                    reason='Correct the guidance for the named harmed person.')
                if completed:
                    # The reviewed origin successor refuses the still-unimplemented G4
                    # path before minting, rather than reaching a false I1 conflict.
                    with self.assertRaisesRegex(ValueError,'Correction sending after a not-campus closure is not available through this path'):
                        correction()
                    self.assertEqual(self._card_counts(card),before)
                    self.assertEqual(self.conn.execute('SELECT status FROM spine.audiences WHERE card_id=%s',(card,)).fetchall(),[('discharged',)])
                else:self.assertIsInstance(correction(),str)
