"""Real ordered lifecycle races, v1 historical reads, and ordinary SQL controls.

Profiles are explicit scheduling/process-control instruments. They never replace
an observer, response, clock, product function, returned value or typed owner.
The actual watchdog retains the original 6/30-second manifest settings.
"""
from contextlib import contextmanager
from dataclasses import asdict,replace
from decimal import Decimal
import json
import sys
import time
import unittest
from uuid import UUID,uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb
import inference_effective_spend_contracts as prior
import inference_dispatch_composition as composition
import inference_terminal_store as terminal_store
import inference_late_observations as late
import inference_attempt_store as attempts
import appeal_security_fence as fence
from inference_terminal_values import TerminalSnapshot
from packages.spine.understand import client
from inference_ordered_wire import PGRelay,RELAY_PORT

METHODS=(
 'test_actual_whole_frame_prefix_and_independent_partial_replacement',
 'test_identical_final_suppressed_and_additional_refusal_retained',
 'test_final_publication_precedes_actual_parse_deadline_and_database',
 'test_timely_owned_completion_survives_delayed_settlement',
 'test_process_control_after_final_publication_preserves_original',
 'test_ordered_cursor_guards_and_exact_retry_without_second_health',
 'test_actual_ordered_commit_ack_loss_reconciles_original_uuid',
 'test_genuine_preupgrade_decimal_history_and_v2_decimal_controls',
)
OLD_TENANT=UUID('ef000000-0000-4000-8000-000000000001')
OLD_ATTEMPT=UUID('ef000000-0000-4000-8000-000000000301')


def configure(*,admin_dsn,app_dsn):
    prior.configure(admin_dsn=admin_dsn,app_dsn=app_dsn)


class OrderedContracts(prior.EffectiveContracts):
    @contextmanager
    def profile(self, callback):
        original=sys.getprofile()
        self.assertIsNone(original,'No other profile may be displaced.')
        sys.setprofile(callback)
        try:yield
        finally:sys.setprofile(original)

    def assert_once(self,case,peer,before,provider='anthropic',sample=False):
        self.assertEqual(len(peer.requests),1)
        for table in ('inference_attempt_settlements','inference_terminal_meters'):
            self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.'+table+
                ' WHERE tenant_id=%s AND attempt_id=%s',(self.tenant,case['attempt'])).fetchone(),(1,))
        self.assertIs(self.terminal(case)[0]['health_sample'],sample)
        after=self.snapshot(provider)
        if sample is None:
            # Existing policy: solely local failure is not provider evidence.
            # These controls hold no probe, so even updated_at must stay put.
            self.assertEqual(after,before)
        else:
            self.assertEqual(len(after[0]),len(before[0])+1)
            self.assertIs(after[0][-1][0],sample)

    def no_progress_frames(self):
        frames=self.frames();frames[1]={'type':'ping'}
        return frames

    def race(self,frames,frame_count,*,after=False,relay=None,late_fault=False,cause='first_progress',progress_schedule=None):
        case=self.case();provider=self.configs['u1']['manifest'].requested_provider
        settings=self.configs['u1']['manifest'].scope.settings
        self.assertEqual((settings.first_progress_seconds,settings.hard_timeout_seconds),(6,30))
        before=self.snapshot(provider);peer=self.peer(frames=frames)
        seen={};target=composition._Flight.observe_prefix.__code__
        persist=composition._Flight.persist_observation.__code__
        if late_fault:self.admin.execute('INSERT INTO spine.effective_observation_fixture_faults VALUES(%s,%s,%s)',
            (self.tenant,case['attempt'],'insert'))
        if relay is True:
            relay=PGRelay(case['attempt'],drop_phase='observation',deferred_observation=True)
            self.peers.append(relay)
        def probe(frame,event,arg):
            if frame.f_code is target and event==('return' if after else 'call'):
                flight=frame.f_locals['self'];observation=frame.f_locals['observation']
                n=observation.cursor.frame_count
                if event=='call' and progress_schedule and n in progress_schedule:
                    end=flight.started+progress_schedule[n]
                    while True:
                        remaining=end-time.monotonic()
                        if remaining<=0:break
                        time.sleep(min(.01,remaining))
                    self.assertIsNone(flight._decision)
                    seen.setdefault('scheduled_publications',[]).append((n,time.monotonic()-flight.started))
                if observation.cursor.frame_count==frame_count and 'held' not in seen:
                    # call: before lock acquisition; return: after with-lock exit.
                    # Holding the watchdog lock here would invalidate the race.
                    self.assertTrue(flight._terminal_lock.acquire(blocking=False))
                    flight._terminal_lock.release()
                    seen.update(held=True,flight=flight,publication=observation,entered=time.monotonic())
                    limit=flight.started+(settings.hard_timeout_seconds if cause=='hard_timeout' else settings.first_progress_seconds)+3
                    while True:
                        with flight._terminal_lock:decision=flight._decision
                        if decision is not None:break
                        if time.monotonic()>=limit:raise AssertionError('Actual watchdog failed to decide within real bound.')
                        time.sleep(.005)
                    seen['released']=time.monotonic();seen['decision']=decision
            if frame.f_code is persist and event=='call' and relay:
                self.assertNotIn('bound',seen)
                relay.expect_observation(frame.f_locals['observation'])
                seen['bound']=True
        try:
            with self.profile(probe):
                if late_fault or relay:
                    with self.assertRaises(composition.DispatchUncertain) as caught:self.dispatch(case,relay=relay)
                    receipt=caught.exception.receipt
                    if late_fault:
                        # The coordinator wraps SQL failures. Establish that
                        # this actual fixed final reaches the intended INSERT
                        # trigger, not a prior shape/operator failure.
                        with self.assertRaises(psycopg.Error) as fault:
                            self.append(receipt.late_observation)
                        self.assertEqual(fault.exception.sqlstate,'PX951')
                        self.assertEqual(fault.exception.diag.message_primary,'Fictional observation insert fault')
                else:receipt=self.dispatch(case)
        finally:
            if late_fault:self.admin.execute('DELETE FROM spine.effective_observation_fixture_faults '
                'WHERE tenant_id=%s AND attempt_id=%s',(self.tenant,case['attempt']))
        peer.close();self.assertTrue(seen.get('held'))
        self.assertEqual(receipt.facts.outcome,cause)
        self.assertIsNone(receipt.completion);self.assertIsNone(receipt.output)
        self.assertEqual(receipt.terminal_selected_at,seen['decision'].selected_at)
        self.assertIs(receipt.observation,seen['decision'].observation)
        self.assertGreaterEqual(receipt.final_observed_at,receipt.terminal_selected_at)
        self.assertEqual(receipt.settlement_status,'committed')
        self.assert_once(case,peer,before,provider)
        final=seen['flight']._final_observation
        self.assertIsNotNone(final);self.assertNotEqual(final.facts.exit_code,'in_progress')
        if receipt.late_observation:
            self.assertIs(receipt.late_observation.facts,final.facts)
            self.assertIs(receipt.late_observation.cursor,final.cursor)
            self.assertEqual(receipt.late_observation.observed_at_ms,seen['flight']._final_observed_at_ms)
        row=self.meter_row(case)
        self.assertEqual(row['observer_snapshot'],json.loads(json.dumps(receipt.terminal.observer_wire())))
        self.assertEqual(row['observer_version'],2)
        print('ORDERED_REAL_RACE '+json.dumps(dict(attempt=str(case['attempt']),protocol=final.facts.protocol,
            barrier_event='return' if after else 'call',barrier_frame=frame_count,
            held_seconds=seen['released']-seen['entered'],selected_at=receipt.terminal_selected_at,
            final_at=receipt.final_observed_at,decision_prefix=asdict(receipt.observation.facts),
            final=asdict(final.facts),cursor=final.cursor.wire(),late=receipt.late_status,
            first_progress_seconds=6,hard_timeout_seconds=30,scheduled_publications=seen.get('scheduled_publications',[]),instrument='profile publication barrier')),
            flush=True)
        return case,receipt,peer,seen,relay

    def test_actual_whole_frame_prefix_and_independent_partial_replacement(self):
        case,r,peer,seen,_=self.race(self.no_progress_frames(),3)
        self.assertEqual((r.observation.facts.tokens_in,r.observation.facts.tokens_out),(17,None))
        self.assertEqual((r.late_observation.facts.tokens_in,r.late_observation.facts.tokens_out),(17,5))
        self.assertEqual((r.observation.cursor.tokens_in_frame,r.observation.cursor.tokens_out_frame),(1,None))
        self.assertEqual((r.late_observation.cursor.tokens_in_frame,r.late_observation.cursor.tokens_out_frame),(1,3))
        self.assertEqual(r.late_status,'committed');self.assertEqual(len(self.observation_rows(case)),1)
        self.assertEqual(self.evidence().known_subtotal_usd,Decimal('0.000022'))
        original=self.meter_row(case);health=self.snapshot();value=r.late_observation
        self.assertEqual(self.append(value),self.read_observation(value))
        self.assertEqual(self.meter_row(case),original);self.assertEqual(self.snapshot(),health)
        self.routes['u1']=self.route('u1','moonshot');self.publish('u1')
        model=self.configs['u1']['manifest'].requested_model_id
        frames=[dict(model=model,choices=[],usage=dict(prompt_tokens=17,completion_tokens=5)),
                *[dict(choices=[dict(delta=dict(content=' '))]) for _ in range(7)],
                dict(choices=[],usage=dict(prompt_tokens=True,completion_tokens=2**63)),
                dict(choices=[],usage=dict(prompt_tokens=0,completion_tokens=None)),'[DONE]']
        schedule={n:4*(n-1) for n in range(2,9)}
        case,r,peer,seen,_=self.race(frames,10,cause='hard_timeout',progress_schedule=schedule)
        self.assertEqual([n for n,_ in seen['scheduled_publications']],list(schedule))
        self.assertGreaterEqual(r.terminal_selected_at-seen['flight'].started,30)
        self.assertEqual(seen['decision'].cause,'hard_timeout')
        self.assertEqual((r.observation.facts.tokens_in,r.observation.facts.tokens_out),(17,5))
        self.assertEqual((r.late_observation.facts.tokens_in,r.late_observation.facts.tokens_out),(0,5))
        self.assertEqual((r.observation.cursor.frame_count,r.observation.cursor.tokens_in_frame,
            r.observation.cursor.tokens_out_frame),(9,1,1))
        self.assertEqual((r.late_observation.cursor.tokens_in_frame,r.late_observation.cursor.tokens_out_frame),(10,1))
        self.assertIn('tokens_in',r.late_observation.facts.invalid_usage_fields)
        self.assertIn('tokens_out',r.late_observation.facts.overflow_usage_fields)
        self.assertEqual(self.evidence().known_subtotal_usd,Decimal('0.000027'))
        self.assertEqual(self.evidence().conflicting_terminal_count,0)

    def test_identical_final_suppressed_and_additional_refusal_retained(self):
        case,r,peer,seen,_=self.race(self.frames(),2,after=True)
        self.assertEqual(r.observation.facts,seen['flight']._final_observation.facts)
        self.assertIsNone(r.late_observation);self.assertEqual(r.late_status,'not_needed')
        self.assertEqual(self.observation_rows(case),[])
        frames=self.no_progress_frames();frames[2]={'type':'message_delta','delta':{'stop_reason':'refusal'}}
        case,r,peer,seen,_=self.race(frames,3)
        self.assertEqual(r.observation.facts.refusal_signals,())
        self.assertEqual(r.late_observation.facts.refusal_signals,('anthropic_stop_reason_refusal',))
        self.assertEqual((r.observation.cursor.tokens_in_frame,r.observation.cursor.tokens_out_frame),
            (r.late_observation.cursor.tokens_in_frame,r.late_observation.cursor.tokens_out_frame))
        self.assertEqual(r.late_status,'committed');self.assertEqual(len(self.observation_rows(case)),1)

    def test_final_publication_precedes_actual_parse_deadline_and_database(self):
        case=self.case();peer=self.peer(frames=self.frames());before=self.snapshot();seen={}
        def probe(frame,event,arg):
            if frame.f_code is composition._Flight.observe_final.__code__ and event=='return':
                seen['flight']=frame.f_locals['self'];seen['final_return']=time.monotonic()
            if frame.f_code is composition.parse_response.__code__ and event=='call' and 'parse_entry' not in seen:
                flight=seen['flight'];seen['parse_entry']=time.monotonic()
                self.assertEqual(flight.manifest.scope.settings.hard_timeout_seconds,30)
                end=flight.started+30.03
                while True:
                    remaining=end-time.monotonic()
                    if remaining<=0:break
                    time.sleep(min(.01,remaining))
                seen['parse_release']=time.monotonic()
        with self.profile(probe):r=self.dispatch(case)
        peer.close();self.assertEqual(r.facts.outcome,'hard_timeout')
        self.assertIsNotNone(r.completion);self.assertIsNone(r.output)
        self.assertIsNone(r.late_observation);self.assertEqual(r.late_status,'not_needed')
        self.assertLess(r.final_observed_at,seen['parse_entry'])
        self.assertLess(seen['parse_entry'],seen['parse_release'])
        self.assertGreaterEqual(r.terminal_selected_at,seen['parse_release'])
        self.assertIsNone(seen['flight']._decision)
        self.assertIs(r.observation,seen['flight']._final_observation)
        self.assertEqual(r.facts.observed_at_ms,seen['flight']._final_observed_at_ms)
        db_time=self.meter(case).logical_run_at.timestamp()*1000
        self.assertGreater(db_time,r.facts.observed_at_ms)
        self.assert_once(case,peer,before)
        print('ORDERED_DISTINCT_TIMES '+json.dumps(dict(final_mono=r.final_observed_at,
            parse_entry=seen['parse_entry'],parse_release=seen['parse_release'],selected_mono=r.terminal_selected_at,
            final_wall_ms=r.facts.observed_at_ms,database_wall_ms=db_time,
            barrier='actual parser entry',replaced_clock=False)),flush=True)

    def test_timely_owned_completion_survives_delayed_settlement(self):
        case=self.case();peer=self.peer(frames=self.frames());before=self.snapshot();seen={}
        def probe(frame,event,arg):
            if frame.f_code is composition._Flight.settle.__code__ and event=='call':
                self.assertNotIn('snapshot',seen)
                flight=frame.f_locals['self'];snapshot=frame.f_locals['snapshot']
                seen.update(snapshot=snapshot,entered=time.monotonic(),flight=flight)
                self.assertEqual(snapshot.facts.outcome,'completed_valid')
                self.assertLess(seen['entered'],flight.started+30)
                self.assertTrue(flight._completion_selected)
                end=flight.started+30.03
                while True:
                    remaining=end-time.monotonic()
                    if remaining<=0:break
                    time.sleep(min(.01,remaining))
                seen['released']=time.monotonic()
        with self.profile(probe):r=self.dispatch(case)
        peer.close();self.assertEqual(r.facts.outcome,'completed_valid')
        self.assertIsNotNone(r.output);self.assertIsNotNone(r.completion)
        self.assertIs(r.terminal,seen['snapshot'])
        self.assertLess(r.final_observed_at,r.completion.done_at)
        self.assertLess(r.completion.done_at,seen['entered'])
        self.assertLess(r.completion.done_at,r.completion.started_at+30)
        self.assertGreaterEqual(seen['released'],r.completion.started_at+30)
        self.assertEqual(r.terminal_selected_at,r.completion.done_at)
        self.assertEqual(r.facts.latency_ms,int((r.completion.done_at-r.completion.started_at)*1000))
        self.assertEqual(self.terminal(case)[0]['facts'],r.facts.wire())
        self.assertEqual(r.settlement_status,'committed');self.assertIsNone(r.late_observation)
        self.assert_once(case,peer,before,sample=True);health=self.snapshot();self.record(r,self.ids())
        run,event,association=self.stored(case,self.ids())
        self.assertEqual(association['result_kind'],'usable')
        self.assertEqual(run['latency_ms'],r.facts.latency_ms)
        self.assertEqual(self.snapshot(),health)
        print('ORDERED_DELAYED_SETTLEMENT '+json.dumps(dict(final_at=r.final_observed_at,
            owned_at=r.completion.done_at,settle_entry=seen['entered'],settle_release=seen['released'],
            database_wall_ms=self.meter(case).logical_run_at.timestamp()*1000,
            outcome=r.facts.outcome,instrument='settle-entry scheduling after actual owned completion',
            natural_database_wait_claim=False)),flush=True)

    def test_process_control_after_final_publication_preserves_original(self):
        for location,refusal in (('parse',False),('own',False),('own',True),('own','provider_error')):
            with self.subTest(location=location,refusal=refusal):
                case=self.case();before=self.snapshot();frames=self.frames(refusal=refusal is True)
                if refusal=='provider_error':frames.append({'type':'error','error':{'type':'rate_limit_error','message':'Fictional provider limit.'}});frames.pop(-2)
                peer=self.peer(frames=frames)
                control=SystemExit('fictional-postwire-control');seen={}
                target=(composition.parse_response if location=='parse' else composition._own_output).__code__
                def probe(frame,event,arg):
                    if frame.f_code is composition._Flight.observe_final.__code__ and event=='return':
                        seen['flight']=frame.f_locals['self']
                    if frame.f_code is target and event=='call' and 'fired' not in seen:
                        self.assertIsNotNone(seen['flight']._final_observation)
                        seen['fired']=True;raise control
                with self.profile(probe):
                    with self.assertRaises(SystemExit) as caught:self.dispatch(case)
                self.assertIs(caught.exception,control);self.assertTrue(seen['fired']);peer.close()
                m=self.meter(case);f=self.terminal(case)[0]['facts'];final=seen['flight']._final_observation
                self.assertEqual(f['outcome'],'transport_error' if refusal=='provider_error' else 'refusal' if refusal else 'local_failure')
                self.assertEqual(f['error_code'],'rate_limit_error' if refusal=='provider_error' else None)
                self.assertEqual((f['tokens_in'],f['tokens_out']),(17,5))
                self.assertEqual(m.observer()['facts'],json.loads(json.dumps(asdict(final.facts))))
                self.assertEqual(f['refusal_signals'],list(final.facts.refusal_signals))
                self.assertEqual(self.observation_rows(case),[]);self.assert_once(case,peer,before,
                    sample=False if refusal else None)
                print('ORDERED_POSTWIRE_CONTROL '+json.dumps(dict(location=location,refusal=refusal,
                    outcome=f['outcome'],exact_control_rethrown=True,original_final_retained=True)),flush=True)

    def ordered_sql(self,c,value,*,facts=None,cursor=None,**changes):
        fence.enter_security_admission(c,tenant_id=self.tenant)
        return c.execute('SELECT spine.store_fictional_ordered_observation(%s,%s,%s,%s,%s,%s,%s,%s)',
            (changes.get('tenant_id',value.tenant_id),changes.get('attempt_id',value.attempt_id),
             changes.get('settlement_id',value.settlement_id),changes.get('run_id',value.run_id),
             changes.get('observation_id',value.observation_id),changes.get('observed_at_ms',value.observed_at_ms),
             Jsonb(value.wire() if facts is None else facts),Jsonb(value.cursor.wire() if cursor is None else cursor))).fetchone()

    def test_ordered_cursor_guards_and_exact_retry_without_second_health(self):
        frames=self.no_progress_frames()
        case,r,peer,seen,_=self.race(frames,3,late_fault=True)
        self.assertEqual(r.late_status,'unconfirmed');self.assertEqual(self.observation_rows(case),[])
        v=r.late_observation;f=v.wire();cur=v.cursor.wire();original=self.meter_row(case);health=self.snapshot()
        # All are deliberately hostile structural SQL inputs, never observations
        # attributed to the real producer. Whole-prefix control distinguishes
        # frame 2 from prior incoming field frame 1.
        controls=[('request',{},dict(request_id=str(uuid4()))),
            ('missing incoming position',{},dict(tokens_in_frame=None)),
            ('regressed outgoing position',{},dict(tokens_out_frame=0)),
            ('equal position changed value',dict(tokens_in=18),{}),
            ('new position inside whole prefix',dict(tokens_in=18),dict(tokens_in_frame=2)),
            ('new outgoing position inside whole prefix',{},dict(tokens_out_frame=2)),
            ('regressed whole prefix',dict(frame_count=1),dict(frame_count=1,tokens_out_frame=1)),
            ('decimal position',{},dict(tokens_out_frame=3.0)),
            ('decimal facts',dict(tokens_out=5.0),{}),
            ('fractional facts',dict(tokens_out=5.5),{}),
            ('refusal shape',dict(refusal_signals=None),{}),
            ('protocol mismatch',dict(protocol='openai_compat'),{})]
        for label,fd,cd in controls:
            with self.subTest(label=label):
                with self.assertRaises(psycopg.Error) as refused:self.owned(self.runner,lambda c:
                    self.ordered_sql(c,v,facts={**f,**fd},cursor={**cur,**cd}))
                expected=('Linked observation protocol differs' if label=='protocol mismatch' else
                    'Linked observation shape unavailable' if label in ('decimal facts','fractional facts','refusal shape') else
                    'Ordered observation is not an additional same-request completion')
                self.assertEqual((refused.exception.sqlstate,refused.exception.diag.message_primary),('P0001',expected))
                self.assertEqual(self.observation_rows(case),[])
        for field in ('settlement_id','run_id'):
            with self.assertRaises(psycopg.Error) as refused:self.owned(self.runner,lambda c:
                self.ordered_sql(c,v,**{field:uuid4()}))
            self.assertEqual((refused.exception.sqlstate,refused.exception.diag.message_primary),
                ('P0001','Linked observation terminal identity differs'))
        with self.assertRaises(psycopg.Error) as unsequenced:self.owned(self.runner,lambda c:self.raw_observation(c,v))
        self.assertEqual((unsequenced.exception.sqlstate,unsequenced.exception.diag.message_primary),
            ('P0001','Unsequenced observation cannot attach to ordered terminal'))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.append(v,conn=self.other)
        stored=self.append(v);self.assertEqual(stored.observation_version,2)
        self.assertEqual(self.append(v),stored);self.assertEqual(len(self.observation_rows(case)),1)
        with self.assertRaises(psycopg.Error) as second:self.append(replace(v,observation_id=uuid4()))
        self.assertEqual((second.exception.sqlstate,second.exception.diag.constraint_name),
            ('23505','inference_one_ordered_final_observation'))
        for changed,message in ((replace(v,observed_at_ms=v.observed_at_ms+1),'Linked observation retry differs'),
                (replace(v,cursor=replace(v.cursor,tokens_out_frame=2)),
                 'Ordered observation is not an additional same-request completion')):
            with self.assertRaises(psycopg.Error) as refused:self.append(changed)
            self.assertEqual((refused.exception.sqlstate,refused.exception.diag.message_primary),('P0001',message))
        self.assertEqual(self.meter_row(case),original);self.assertEqual(self.snapshot(),health)
        self.assertEqual(len(peer.requests),1)
        print('ORDERED_CURSOR_NEGATIVES '+json.dumps(dict(controls=[x[0] for x in controls],
            prefix_frames=r.observation.cursor.frame_count,original_field_position=1,
            false_new_field_position=2,actual_new_field_position=3)),flush=True)

    def test_actual_ordered_commit_ack_loss_reconciles_original_uuid(self):
        case,r,peer,seen,relay=self.race(self.no_progress_frames(),3,relay=True)
        self.assertTrue(seen['bound']);self.assertTrue(relay.hit.is_set())
        self.assertEqual((relay.selected['tag'],relay.selected['ready'],relay.selected['dropped']),('COMMIT','I',True))
        v=r.late_observation;self.assertEqual(r.late_status,'unconfirmed')
        self.assertEqual(tuple(relay.selected[k] for k in ('attempt_id','tenant_id','settlement_id','run_id','observation_id')),
            tuple(str(x) for x in (case['attempt'],self.tenant,v.settlement_id,v.run_id,v.observation_id)))
        original=self.observation_rows(case);meter=self.meter_row(case);health=self.snapshot()
        self.assertEqual(len(original),1);stored=self.read_observation(v)
        self.assertEqual(stored.observation,v);self.assertEqual(self.append(v),stored)
        self.assertEqual(self.observation_rows(case),original);self.assertEqual(self.meter_row(case),meter)
        self.assertEqual(self.snapshot(),health);self.assertEqual(len(peer.requests),1)
        print('ORDERED_ACTUAL_ACK_LOSS '+json.dumps(relay.selected),flush=True);relay.close()
        # The unrelated startup/dispatch relay must also carry an automatic
        # final. Retain exact terminal IDs across separate real SQL owners.
        # This exact-history retry control adds no send or invented observation.
        transparent=PGRelay(case['attempt']);self.peers.append(transparent)
        terminal_conn=self.connect(make_conninfo(self.runner_dsn,port=RELAY_PORT,sslmode='disable',gssencmode='disable'))
        self.addCleanup(terminal_conn.close)
        self.owned(terminal_conn,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=r.terminal))
        terminal_pid=next(x['backend_pid'] for x in transparent.commits if x['phase']=='settlement')
        conn=self.connect(make_conninfo(self.runner_dsn,port=RELAY_PORT,sslmode='disable',gssencmode='disable'))
        self.addCleanup(conn.close)
        expected_terminal=tuple(getattr(r.terminal,k) for k in ('tenant_id','attempt_id','settlement_id',
            'dispatch_id','request_id','acceptance_id','run_id','staging_id'))
        self.assertEqual(transparent.terminal_binding,expected_terminal)
        for _ in range(2):self.assertEqual(self.append(v,conn=conn),stored)
        automatic=[x for x in transparent.commits if x['phase']=='observation']
        self.assertEqual(len(automatic),2);self.assertFalse(transparent.hit.is_set())
        for commit in automatic:
            self.assertNotEqual(commit['backend_pid'],terminal_pid)
            self.assertEqual((commit['tag'],commit['ready'],commit['dropped'],commit['automatic_pass_through']),
                ('COMMIT','I',False,True))
            self.assertEqual(tuple(commit[k] for k in ('attempt_id','tenant_id','settlement_id','run_id','observation_id','request_id')),
                tuple(str(x) for x in (case['attempt'],self.tenant,v.settlement_id,v.run_id,v.observation_id,r.request_id)))
        self.assertEqual(transparent.automatic_observation_ids,(self.tenant,v.settlement_id,v.run_id,v.observation_id))
        self.assertEqual(self.observation_rows(case),original);self.assertEqual(self.meter_row(case),meter)
        self.assertEqual(self.snapshot(),health);self.assertEqual(len(peer.requests),1)
        print('ORDERED_AUTOMATIC_PASS_THROUGH '+json.dumps(dict(terminal_ids=list(map(str,expected_terminal)),
            commits=automatic,extra_post=False,extra_health=False)),flush=True)
        transparent.close()

    def numeric_terminal_sql(self,c,s,*,ident=None,meter=None,observer=...,facts=None):
        fence.enter_security_admission(c,tenant_id=s.tenant_id)
        return c.execute('SELECT spine.store_fictional_ordered_terminal(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (s.tenant_id,s.attempt_id,s.settlement_id,s.dispatch_id,s.request_id,s.acceptance_id,s.run_id,s.staging_id,
             s.prompt_digest,Jsonb(s.identity.wire() if ident is None else ident),s.requested_echo,
             Jsonb(s.metering() if meter is None else meter),Jsonb(s.facts.wire() if facts is None else facts),
             Jsonb(s.observer_wire() if observer is ... else observer))).fetchone()

    def numeric_roundtrip(self,tenant,attempt,*,expected_version,snapshot=None,peer=None):
        def owned(fn):return self.owned(self.runner,fn,tenant=tenant)
        found=owned(lambda c:terminal_store.discover_fictional_terminal(c,tenant_id=tenant,attempt_id=attempt))
        ids=dict(acceptance_id=found.acceptance_id,run_id=found.run_id,staging_id=found.staging_id)
        self.assertEqual(found.observer_version,expected_version)
        self.assertEqual(found.identity.identity_count,1);self.assertIs(type(found.identity.identity_count),int)
        m=found.metering();self.assertEqual(m['tokens_in'],2**63-1)
        for key in ('version','prompt_chars','answer_chars','tokens_in','tokens_out','latency_ms'):
            self.assertIs(type(m[key]),int)
        self.assertEqual(owned(lambda c:terminal_store.read_fictional_terminal(c,tenant_id=tenant,
            attempt_id=attempt,settlement_id=found.settlement_id,**ids)),found)
        raw=self.admin.execute('SELECT identity_observation::text,metering::text,observer_snapshot::text '
            'FROM spine.inference_terminal_meters WHERE tenant_id=%s AND attempt_id=%s',(tenant,attempt)).fetchone()
        self.assertIn('9223372036854775807.0',raw[1]);self.assertIn('1.0',raw[0])
        health=self.snapshot()
        if snapshot is None:
            factrow=owned(lambda c:attempts.read_fictional_attempt(c,tenant_id=tenant,attempt_id=attempt)).settlement
            self.assertEqual(factrow.settlement_id,found.settlement_id)
            snapshot=TerminalSnapshot(tenant,attempt,found.settlement_id,found.dispatch_id,found.request_id,
                found.acceptance_id,found.run_id,found.staging_id,factrow.facts,found.prompt_digest,
                m['prompt_chars'],m['answer_chars'],found.identity,found.requested_echo,
                tuple(m['invalid_usage_fields']),tuple(m['overflow_usage_fields']),None)
        self.assertEqual(owned(lambda c:terminal_store.settle_fictional_terminal(c,snapshot=snapshot)),found)
        with self.assertRaises(psycopg.Error):owned(lambda c:terminal_store.settle_fictional_terminal(c,
            snapshot=replace(snapshot,requested_echo='mismatch')))
        self.assertEqual(owned(lambda c:terminal_store.project_fictional_nonpositive(c,tenant_id=tenant,
            attempt_id=attempt,settlement_id=found.settlement_id,**ids)),found)
        rows=self.admin.execute('SELECT r.tokens_in,r.tokens_out,r.created_at,x.run_id,x.staging_id,x.nonpositive_cause '
            'FROM spine.ai_runs r JOIN spine.inference_stage_results x ON x.run_id=r.run_id '
            'WHERE x.tenant_id=%s AND x.attempt_id=%s',(tenant,attempt)).fetchall()
        self.assertEqual(rows,[(2**63-1,0,found.logical_run_at,found.run_id,found.staging_id,'refusal')])
        self.assertEqual(self.admin.execute('SELECT identity_observation::text,metering::text,observer_snapshot::text '
            'FROM spine.inference_terminal_meters WHERE tenant_id=%s AND attempt_id=%s',(tenant,attempt)).fetchone(),raw)
        self.assertEqual(self.snapshot(),health)
        for table in ('inference_attempt_settlements','inference_terminal_meters','inference_stage_results'):
            self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s AND attempt_id=%s',
                (tenant,attempt)).fetchone(),(1,))
        if peer:self.assertEqual(len(peer.requests),1)
        return found

    def test_genuine_preupgrade_decimal_history_and_v2_decimal_controls(self):
        old=self.owned(self.runner,lambda c:c.execute('SELECT snapshot,terminal_snapshot,observation_snapshot,snapshot_text,terminal_text,observation_text '
            "FROM spine.ordered_legacy_fixture WHERE kind='decimal_v1'").fetchone(),tenant=OLD_TENANT)
        self.assertIsNotNone(old)
        def preimages():
            # Added nullable column is absent from the genuine old preimage.
            # Exclude only that field and establish its honest NULL value.
            self.assertEqual(self.admin.execute(
                'SELECT runner_diagnostic FROM spine.inference_terminal_meters '
                'WHERE tenant_id=%s AND attempt_id=%s', (OLD_TENANT,OLD_ATTEMPT)).fetchone(), (None,))
            return tuple(self.admin.execute('SELECT '+expr+' FROM spine.'+table+' x WHERE tenant_id=%s AND attempt_id=%s',
                (OLD_TENANT,OLD_ATTEMPT)).fetchone()[0] for table,expr in (
                ('inference_attempt_settlements','to_jsonb(x)'),
                ('inference_terminal_meters',"to_jsonb(x)-'observer_version'-'observer_snapshot'-'runner_diagnostic'"),
                ('inference_attempt_observations',"to_jsonb(x)-'observer_cursor'")))
        self.assertEqual(preimages(),old[:3])
        current_text=tuple(self.admin.execute('SELECT ('+expr+')::text FROM spine.'+table+' x WHERE tenant_id=%s AND attempt_id=%s',
            (OLD_TENANT,OLD_ATTEMPT)).fetchone()[0] for table,expr in (
            ('inference_attempt_settlements','to_jsonb(x)'),
            ('inference_terminal_meters',"to_jsonb(x)-'observer_version'-'observer_snapshot'-'runner_diagnostic'"),
            ('inference_attempt_observations',"to_jsonb(x)-'observer_cursor'")))
        self.assertEqual(current_text,old[3:])
        self.owned(self.issuer,lambda c:prior.registry.withdraw_fictional_qualification(c,tenant_id=OLD_TENANT,
            scope_id=UUID('ef000000-0000-4000-8000-000000000002'),
            qualification_id=UUID('ef000000-0000-4000-8000-000000000004'),expected_epoch=1,
            reason_evidence=self.artifact('fictional-ordered-history-withdrawal')),tenant=OLD_TENANT)
        found=self.numeric_roundtrip(OLD_TENANT,OLD_ATTEMPT,expected_version=1)
        self.assertIsNone(found.runner_diagnostic)
        oid=UUID('ef000000-0000-4000-8000-000000001301')
        value=self.owned(self.runner,lambda c:late.read_fictional_observation(c,tenant_id=OLD_TENANT,
            attempt_id=OLD_ATTEMPT,settlement_id=found.settlement_id,run_id=found.run_id,observation_id=oid),tenant=OLD_TENANT)
        self.assertEqual(value.observation_version,1);self.assertIsNone(value.observation.cursor)
        self.assertEqual(value.observation.facts.tokens_in,2**63-1)
        self.assertIs(type(value.observation.facts.tokens_in),int)
        self.assertEqual(self.owned(self.runner,lambda c:late.record_fictional_observation(c,
            observation=value.observation),tenant=OLD_TENANT),value)
        with self.assertRaises(psycopg.Error):self.owned(self.runner,lambda c:late.record_fictional_observation(c,
            observation=replace(value.observation,observed_at_ms=3)),tenant=OLD_TENANT)
        self.assertEqual(preimages(),old[:3])
        current_text=tuple(self.admin.execute('SELECT ('+expr+')::text FROM spine.'+table+' x WHERE tenant_id=%s AND attempt_id=%s',
            (OLD_TENANT,OLD_ATTEMPT)).fetchone()[0] for table,expr in (
            ('inference_attempt_settlements','to_jsonb(x)'),
            ('inference_terminal_meters',"to_jsonb(x)-'observer_version'-'observer_snapshot'-'runner_diagnostic'"),
            ('inference_attempt_observations',"to_jsonb(x)-'observer_cursor'")))
        self.assertEqual(current_text,old[3:])
        # V2 same decimal metadata, but real wire/strict observer facts. Inject
        # terminal INSERT failure solely to expose the ordinary SQL input lane.
        case=self.case();frames=self.frames(refusal=True)
        frames[0]['message']['usage']['input_tokens']=2**63-1;frames[2]['usage']['output_tokens']=0
        receipt,peer=self.fail_terminal(case,frames=frames);self.clear_fault(case);s=receipt.terminal
        ident=s.identity.wire();meter=s.metering();obs=s.observer_wire();health=self.snapshot()
        controls=[dict(ident={**ident,'identity_count':1.5}),dict(ident={**ident,'identity_count':None}),
            dict(meter={**meter,'tokens_in':2**63}),dict(meter={**meter,'tokens_in':1.5}),
            dict(meter={**meter,'tokens_in':None}),dict(meter={**meter,'version':None}),
            dict(facts={**s.facts.wire(),'latency_ms':1.0}),
            dict(observer={**obs,'facts':{**obs['facts'],'tokens_in':float(2**63-1)}}),
            dict(observer={**obs,'cursor':{**obs['cursor'],'tokens_in_frame':1.0}})]
        for delta in controls:
            with self.assertRaises(psycopg.Error):self.owned(self.runner,lambda c:self.numeric_terminal_sql(c,s,**delta))
            self.assertIsNone(self.meter_row(case));self.assertIsNone(self.terminal(case));self.assertEqual(self.snapshot(),health)
        # JSON text serializers preserve Decimal representation exactly; do not
        # route int64 max through float while creating the SQL fixture.
        def decimal_json(body,names):
            raw=json.dumps(body,separators=(',',':'))
            for name in names:
                value=body[name]
                if value is not None:raw=raw.replace('"'+name+'":'+str(value), '"'+name+'":'+str(value)+'.0')
            return raw
        di=decimal_json(ident,('version','identity_count','empty_identity_count','invalid_identity_count'))
        dm=decimal_json(meter,('version','prompt_chars','answer_chars','tokens_in','tokens_out','latency_ms'))
        def store(c):
            fence.enter_security_admission(c,tenant_id=self.tenant)
            c.execute('SELECT spine.store_fictional_ordered_terminal(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s::jsonb,%s,%s)',
                (s.tenant_id,s.attempt_id,s.settlement_id,s.dispatch_id,s.request_id,s.acceptance_id,s.run_id,s.staging_id,
                 s.prompt_digest,di,s.requested_echo,dm,Jsonb(s.facts.wire()),Jsonb(obs)))
        self.owned(self.runner,store)
        self.numeric_roundtrip(self.tenant,case['attempt'],expected_version=2,snapshot=s,peer=peer)
        self.assertEqual(len(self.snapshot()[0]),len(health[0])+1)
        print('ORDERED_DECIMAL_HISTORY '+json.dumps(dict(genuine_preupgrade_v1=True,
            v1_provenance='synthetic inputs through old guarded SQL before upgrade',v2_actual_post=1,
            exact_int64=2**63-1,stored_json_unchanged=True,guards=len(controls))),flush=True)


def load_tests(loader,tests,pattern):
    return unittest.TestSuite([*prior.load_tests(loader,tests,pattern),*(OrderedContracts(name) for name in METHODS)])
