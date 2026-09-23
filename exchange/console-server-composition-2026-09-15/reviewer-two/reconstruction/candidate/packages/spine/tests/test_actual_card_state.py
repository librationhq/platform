"""Actual tuple loading and narrow scalar effects, on fictional PostgreSQL."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json,time,unittest,uuid
from unittest import mock
import psycopg
from packages.spine.route import apply
from packages.spine.statespec.model import Aud,Base,CardState,Notice,NoticeObj,Overlay,Protect,Resolve
from packages.spine.terminal_holds import lock_hold_cards
from packages.spine.tests import db_util
from packages.spine.tests import test_console_holds as holds_fixture
from packages.spine.tests import test_verification as verification_fixture
from packages.spine.tests import test_workorder as workorder_fixture

T=holds_fixture.TENANT

class ActualCardState(unittest.TestCase):
    setUpClass=classmethod(holds_fixture.Holds.setUpClass.__func__)
    tearDownClass=classmethod(holds_fixture.Holds.tearDownClass.__func__)
    _card=holds_fixture.Holds._card
    _audience=holds_fixture.Holds._audience
    _live_notice=holds_fixture.Holds._live_notice

    def change(self,card,**kw):
        assert set(kw)<=set(('base','resolve','protect','overlay','prior_terminal','stale_pending'))
        self.conn.execute('UPDATE spine.cards SET '+','.join(k+'=%s' for k in kw)+' WHERE card_id=%s',(*kw.values(),card))

    def state(self,card):
        return self.conn.execute('SELECT base,resolve,protect,overlay,prior_terminal,stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone()

    def events(self,card):
        return self.conn.execute('SELECT literal,payload FROM spine.event_staging WHERE card_id=%s ORDER BY staging_seq',(card,)).fetchall()

    def commit(self,card,name='routing_exception',**kw):
        return apply.commit_action(kw.pop('conn',self.conn),kw.pop('tenant',T),card,name,
            {'_actor':{'type':'human','ref':'operator@example.edu'}},kw.pop('expect_base','triaged'),**kw)

    def connection(self):
        c=psycopg.connect(db_util.DSN,autocommit=True)
        c.execute("SELECT set_config('app.tenant_id',%s,false)",(T,))
        c.execute("SET statement_timeout='8s'")
        return c

    def blocked(self,waiter,holder):
        until=time.monotonic()+4
        while time.monotonic()<until:
            if holder.info.backend_pid in self.conn.execute('SELECT pg_blocking_pids(%s)',(waiter.info.backend_pid,)).fetchone()[0]:return
            time.sleep(.01)
        self.fail('Expected parent-lock wait was not observed')

    def test_base_only_actions_preserve_real_resolve_and_protect(self):
        for name in ('operator_ratify','routing_exception','early_not_campus'):
            with self.subTest(name=name):
                card=self._card(overlay='handoff_confirmed')
                self.change(card,resolve='work_done',protect='guiding')
                before=self.state(card)
                self.commit(card,name,**({'literal':'claim.ratified'} if name=='operator_ratify' else {}))
                self.assertEqual(self.state(card)[1:],before[1:])

    def test_expected_resolve_is_only_an_assertion_not_an_effect_mode(self):
        states=[]
        for expectation in (None,'none'):
            card=self._card();self.change(card,protect='guiding')
            self.commit(card,'routing_success',expect_resolve=expectation)
            states.append(self.state(card))
        self.assertEqual(states,[('active','owner_assigned','impact_assessing','none',None,False)]*2)

    def test_resolve_guard_reads_actual_axis_without_optional_expectation(self):
        card=self._card(base='active',overlay='engaged',stale=True)
        self.change(card,resolve='owner_assigned',protect='guiding');self._audience(card,-7)
        self.commit(card,'resolve_ack',expect_base='active')
        self.assertEqual(self.state(card),('active','acknowledged','guiding','engaged',None,True))
        self.assertEqual(self.events(card),[])

    def test_complete_projection_uses_dense_signed_sparse_audience_mapping(self):
        card=self._card(overlay='contact_attempted',stale=True)
        self.change(card,resolve='work_done',protect='guiding')
        for idx,status in [(-2147483648,'served'),(-1,'unserved'),(2147483647,'discharged')]:
            self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx,status,discharged_by,discharge_reason) VALUES(%s,%s,%s,%s,%s,%s)',(T,card,idx,status,'operator@example.edu' if status=='discharged' else None,'No longer owed.' if status=='discharged' else None))
        expected=[]
        for idx,state in [(-1,'draft'),(2147483647,'withdrawn'),(-2147483648,'pending_approval'),(-1,'rejected')]:
            n=str(uuid.uuid4());expected.append((n,NoticeObj(Notice(state),{-2147483648:0,-1:1,2147483647:2}[idx])))
            self.conn.execute('INSERT INTO spine.notices(notice_id,tenant_id,card_id,audience_idx,state,owner_ref) VALUES(%s,%s,%s,%s,%s,%s)',(n,T,card,idx,state,'operator@example.edu'))
        action=apply._action('operator_ratify');seen=[]
        with mock.patch.object(apply,'_action',return_value=action._replace(guard=lambda s:seen.append(s) or action.guard(s))):
            self.commit(card,'operator_ratify',literal='claim.ratified')
        self.assertEqual(seen,[CardState(Base.TRIAGED,Resolve.WORK_DONE,Protect.GUIDING,Overlay.CONTACT_ATTEMPTED,(Aud.SERVED,Aud.UNSERVED,Aud.DISCHARGED),tuple(n for _,n in sorted(expected)),None,True)])

    def test_real_holds_refuse_early_disposition_before_any_state_or_event(self):
        for hold in ('audience','notice','overlay','stale'):
            with self.subTest(hold=hold):
                card=self._card(overlay='engaged' if hold=='overlay' else 'none',stale=hold=='stale')
                if hold in ('audience','notice'):
                    self._audience(card,-1)
                    if hold=='notice':
                        self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
                        self._live_notice(card,idx=-1)
                before=self.state(card),self.events(card)
                with self.assertRaises(ValueError):self.commit(card,'early_not_campus')
                self.assertEqual((self.state(card),self.events(card)),before)

    def test_reopened_origin_is_loaded_then_unsupported_action_refuses(self):
        card=self._card();self.change(card,base='reopened_for_correction',resolve='work_done',protect='guiding',prior_terminal='closed_not_campus')
        before=self.state(card)
        with self.conn.transaction(),self.conn.cursor() as cur:
            loaded=apply._load_state(cur,T,card)
            self.assertEqual((loaded.base,loaded.resolve,loaded.protect,loaded.prior_terminal),
                             (Base.REOPENED_FOR_CORRECTION,Resolve.WORK_DONE,Protect.GUIDING,Base.CLOSED_NOT_CAMPUS))
        with self.assertRaises(ValueError):self.commit(card,'reopen_verdict_error',expect_base='reopened_for_correction')
        self.assertEqual(self.state(card),before);self.assertEqual(self.events(card),[])

    def test_generic_engine_refuses_unsupported_workflows(self):
        for name in ('overlay_engage','stale_escalate','merge','late_not_campus','resolve_pending_proof','seal_proof','close_unverified','reopen_for_correction','reterminalize','protect_complete','no_impact_determination','guide','impact_estimated_1aud','discharge_audience_0','notice_draft_aud0','notice_approve_0'):
            with self.subTest(name=name):
                card=self._card(base='active');self.change(card,protect='guiding',resolve='work_done');self._audience(card)
                before=self.state(card),self.events(card)
                with self.assertRaises(ValueError):self.commit(card,name,expect_base='active')
                self.assertEqual((self.state(card),self.events(card)),before)

    def test_unimplemented_effect_is_refused_whole_even_for_supported_name(self):
        for field,value in [('overlay',Overlay.ENGAGED),('stale_pending',True),('prior_terminal',Base.RESOLVED),('audiences',(Aud.SERVED,)),('notices',(NoticeObj(Notice.DRAFT,0),))]:
            with self.subTest(field=field):
                card=self._card();before=self.state(card)
                action=apply._action('routing_exception')
                with mock.patch.object(apply,'_action',return_value=action._replace(effect=lambda s:replace(action.effect(s),**{field:value}))):
                    with self.assertRaises(ValueError):self.commit(card)
                self.assertEqual(self.state(card),before);self.assertEqual(self.events(card),[])

    def test_event_failure_rolls_back_complete_tuple_and_implicated_scope(self):
        card=self._card();self.change(card,protect='guiding',resolve='work_done')
        before=self.state(card)
        self.conn.execute('UPDATE spine.cards SET implicated_refs=%s WHERE card_id=%s',(['prior-fictional-seat'],card))
        with mock.patch.object(apply,'_literal',return_value='route.not_a_ratified_literal'):
            with self.assertRaises(psycopg.errors.ForeignKeyViolation):self.commit(card,implicated_refs=['fictional-seat'])
        self.assertEqual(self.state(card),before);self.assertEqual(self.events(card),[])
        self.assertEqual(self.conn.execute('SELECT implicated_refs FROM spine.cards WHERE card_id=%s',(card,)).fetchone()[0],['prior-fictional-seat'])

    def test_internal_effect_and_surrounding_event_rollback_together(self):
        card=self._card(base='active');self.change(card,resolve='owner_assigned',protect='guiding');before=self.state(card)
        with self.assertRaisesRegex(RuntimeError,'outer rollback'):
            with self.conn.transaction():
                self.commit(card,'resolve_ack',expect_base='active',expect_resolve='owner_assigned')
                self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'assign.acknowledged','{}')",(T,card))
                raise RuntimeError('outer rollback')
        self.assertEqual(self.state(card),before);self.assertEqual(self.events(card),[])
        with self.assertRaises(ValueError):self.commit(card,'resolve_ack',expect_base='active',literal='assign.acknowledged')

    def test_refinement_membership_does_not_choose_first_or_reratification(self):
        card=self._card()
        with self.assertRaises(ValueError):self.commit(card,'operator_ratify')
        with self.assertRaises(ValueError):self.commit(card,'operator_ratify',literal='route.resolved')
        self.commit(card,'operator_ratify',literal='claim.reratified')
        self.assertEqual([r[0] for r in self.events(card)],['claim.reratified'])

    def test_parent_wait_reads_new_axes_and_new_hold(self):
        for hold in (False,True):
            with self.subTest(hold=hold),self.connection() as left,self.connection() as right,ThreadPoolExecutor(max_workers=1) as pool:
                card=self._card();left.execute('BEGIN')
                with left.cursor() as cur:lock_hold_cards(cur,tenant_id=T,card_ids=[card])
                left.execute("UPDATE spine.cards SET resolve='work_done',protect='guiding' WHERE card_id=%s",(card,))
                if hold:self._audience(card,-8,conn=left)
                future=pool.submit(self.commit,card,'early_not_campus' if hold else 'routing_exception',conn=right)
                self.blocked(right,left);left.commit()
                if hold:
                    with self.assertRaises(ValueError):future.result(5)
                    self.assertEqual(self.state(card)[0],'triaged')
                else:
                    future.result(5);self.assertEqual(self.state(card)[0],'routing_exception')
                self.assertEqual(self.state(card)[1:3],('work_done','guiding'))

    def test_expected_state_assertions_use_postwait_actual_values(self):
        for axis,new in [('base','routing_exception'),('resolve','acknowledged')]:
            with self.subTest(axis=axis),self.connection() as left,self.connection() as right,ThreadPoolExecutor(max_workers=1) as pool:
                card=self._card(base='active' if axis=='resolve' else 'triaged')
                if axis=='resolve':self.change(card,resolve='owner_assigned')
                left.execute('BEGIN');left.execute('UPDATE spine.cards SET '+axis+'=%s WHERE card_id=%s',(new,card))
                future=pool.submit(self.commit,card,'resolve_ack' if axis=='resolve' else 'routing_exception',conn=right,expect_base='active' if axis=='resolve' else 'triaged',expect_resolve='owner_assigned' if axis=='resolve' else None)
                self.blocked(right,left);left.commit()
                with self.assertRaises(ValueError):future.result(5)
                self.assertEqual(self.events(card),[])

    def test_no_expected_resolve_uses_postwait_resolve_for_guard(self):
        card=self._card(base='active');self.change(card,resolve='owner_assigned',protect='guiding')
        with self.connection() as left,self.connection() as right,ThreadPoolExecutor(max_workers=1) as pool:
            left.execute('BEGIN');left.execute("UPDATE spine.cards SET resolve='acknowledged' WHERE card_id=%s",(card,))
            future=pool.submit(self.commit,card,'resolve_start',conn=right,expect_base='active')
            self.blocked(right,left);left.commit();future.result(5)
        self.assertEqual(self.state(card)[1:3],('in_progress','guiding'))

    def test_parent_evaluator_never_waits_on_existing_child_row_lock(self):
        card=self._card();self._audience(card,-1);self.conn.execute("UPDATE spine.audiences SET status='served' WHERE card_id=%s",(card,))
        with self.connection() as left,self.connection() as right,ThreadPoolExecutor(max_workers=1) as pool:
            left.execute('BEGIN');left.execute('SELECT * FROM spine.audiences WHERE card_id=%s FOR UPDATE',(card,))
            future=pool.submit(self.commit,card,'early_not_campus',conn=right)
            try:future.result(2)
            finally:left.rollback()
        self.assertEqual(self.state(card)[0],'closed_not_campus')

    def test_terminal_wins_and_later_child_cannot_commit_incompatible_hold(self):
        card=self._card()
        with self.connection() as right,ThreadPoolExecutor(max_workers=1) as pool:
            def child():
                with right.transaction():self._audience(card,-9,conn=right)
            with self.conn.transaction():
                self.commit(card,'early_not_campus');future=pool.submit(child);self.blocked(right,self.conn)
            with self.assertRaises(psycopg.errors.CheckViolation):future.result(5)
        self.assertEqual(self.state(card)[0],'closed_not_campus')
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.audiences WHERE card_id=%s',(card,)).fetchone()[0],0)

    def test_tenant_missing_visibility_and_non_read_committed_refuse(self):
        card=self._card()
        for tenant,target in [(holds_fixture.RIVAL,card),(T,str(uuid.uuid4()))]:
            with self.subTest(tenant=tenant),self.assertRaises(ValueError):self.commit(target,tenant=tenant)
        self.commit(card,tenant=T.upper())
        for isolation in ('REPEATABLE READ','SERIALIZABLE'):
            card=self._card()
            with self.connection() as c,self.assertRaisesRegex(ValueError,'READ COMMITTED'):
                with c.transaction():c.execute('SET TRANSACTION ISOLATION LEVEL '+isolation);self.commit(card,conn=c)

    def test_hidden_notice_anchor_refuses_instead_of_ignoring_the_child(self):
        card=self._card();self._audience(card,-99)
        self.conn.execute("INSERT INTO spine.notices(tenant_id,card_id,audience_idx,owner_ref) VALUES(%s,%s,-99,'operator@example.edu')",(T,card))
        before=self.state(card),self.events(card)
        # A temporary restrictive visibility policy is rolled back with the
        # refused engine call. The notice remains visible; its anchor does not.
        with self.assertRaisesRegex(ValueError,'notice audience'):
            with self.conn.transaction():
                self.conn.execute('CREATE POLICY state_fixture_hidden_anchor ON spine.audiences AS RESTRICTIVE FOR SELECT TO spine_app USING(audience_idx <> -99)')
                self.conn.execute('SET LOCAL ROLE spine_app')
                self.commit(card)
        self.assertEqual((self.state(card),self.events(card)),before)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM pg_policies WHERE policyname='state_fixture_hidden_anchor'").fetchone()[0],0)
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app');self.commit(card)
        self.assertEqual(self.state(card)[0],'routing_exception')


class ActualCallers(unittest.TestCase):
    setUpClass=classmethod(verification_fixture.Attestation.setUpClass.__func__)
    tearDownClass=classmethod(verification_fixture.Attestation.tearDownClass.__func__)
    _routed_card=workorder_fixture.WorkOrderTest._routed_card
    _linked=workorder_fixture.WorkOrderTest._linked
    _acknowledged=workorder_fixture.WorkOrderTest._acknowledged

    def test_real_assignment_poll_and_verification_keep_nondefault_axes(self):
        from packages.spine.workorder.contract import PollResult
        from packages.spine.workorder.store import record_poll
        from packages.spine.verification import attest_verification
        T1=db_util.TENANT
        for poll_first in (False,True):
            with self.subTest(poll_first=poll_first):
                card,wo,ref=self._linked()
                self.conn.execute("UPDATE spine.cards SET protect='guiding',overlay='engaged',stale_pending=true WHERE card_id=%s",(card,))
                self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,-1)',(T1,card))
                if not poll_first:self._acknowledged(card)
                record_poll(self.conn,tenant_id=T1,wo_id=wo,result=PollResult(their_ref=ref,status='closed'))
                if poll_first:self._acknowledged(card)
                self.assertEqual(self.conn.execute('SELECT resolve,protect,overlay,stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('work_done','guiding','engaged',True))
                self.conn.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(%s,%s,'claim.ratified',%s)",(T1,card,json.dumps({'issue_class':'condition.security_hardware','_actor':{'type':'human','ref':'operator@example.edu'}})))
                out=attest_verification(self.conn,tenant_id=T1,card_id=card,actor_ref='operator@example.edu',reason_code=verification_fixture.A_CODE,evidence='A fictional instrument test was witnessed.')
                self.assertEqual(out['resolve'],'verified_resolved')
                self.assertEqual(self.conn.execute('SELECT protect,overlay,stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('guiding','engaged',True))

    def test_real_ratification_and_reratification_keep_axes_and_literal_choice(self):
        from packages.spine.triage.ratify import ratify
        T1=db_util.TENANT
        card=str(self.conn.execute("INSERT INTO spine.cards(tenant_id,base,resolve,protect,overlay,stale_pending) VALUES(%s,'triage_review','work_done','guiding','engaged',true) RETURNING card_id",(T1,)).fetchone()[0])
        kw=dict(tenant_id=T1,card_id=card,issue_class='access.entrance',entity_ref='asset-opener-aspen-w',urgency='urgent',safety_adjacent=True,actor_ref='operator@example.edu',reason='The fictional door was inspected.')
        ratify(self.conn,**kw);ratify(self.conn,**kw)
        self.assertEqual(self.conn.execute('SELECT base,resolve,protect,overlay,stale_pending FROM spine.cards WHERE card_id=%s',(card,)).fetchone(),('triaged','work_done','guiding','engaged',True))
        self.assertEqual(self.conn.execute('SELECT literal FROM spine.event_staging WHERE card_id=%s ORDER BY staging_seq',(card,)).fetchall(),[('claim.ratified',),('claim.reratified',)])
