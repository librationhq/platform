"""Real fictional U1 composition: owned SQL, actual finite sockets, no model trust."""
from dataclasses import replace
import json
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
import appeal_security_fence as fence
import pass_input_contracts as capture_fixture
import dispatch_source_contracts as source_fixture
import inference_dispatch_composition as composition
import inference_terminal_store as terminal_store
import inference_attempt_store as attempts
import qualification_store as registry
import qualification_candidates as values
from packages.spine.understand import pass_basis as basis, prompts, client
from packages.spine.understand.contracts import U1Relevance
from dispatch_pg_relay import PGRelay, HTTPPeer, DB_PORT, RELAY_PORT, HTTP_PORTS

METHODS=(
 'test_exact_capture_request_both_protocols_and_single_settlement',
 'test_local_binding_protection_stage_and_production_refusals',
 'test_withdrawal_after_prepared_and_after_connect_prevents_write',
 'test_ordinary_receipt_edits_and_growth_keep_captured_bytes',
 'test_original_deadline_includes_committed_database_wait',
 'test_same_attempt_concurrency_and_true_commit_ack_loss',
 'test_wire_refusal_partial_usage_truncation_and_socket_failure',
 'test_terminal_fault_rollback_and_exact_historical_reconciliation',
 'test_process_control_preserves_original_and_cleans_owned_probe',
 'test_same_candidate_authorization_epoch_change_refuses_both_live_phases',
 'test_provider_health_wait_rechecks_actual_qualification_expiry',
)


def configure(*,admin_dsn,app_dsn):
    for dsn,user,password in ((admin_dsn,'postgres','test'),
            (app_dsn,'spine_app','fictional-pass-capture')):
        v=urlparse(dsn)
        if (v.scheme!='postgresql' or v.hostname!='127.0.0.1' or v.port!=DB_PORT
                or v.path!='/postgres' or v.fragment or v.username!=user or v.password!=password
                or parse_qsl(v.query,keep_blank_values=True)!=[('connect_timeout','3')]):
            raise ValueError('Only the owned fictional composition fixture is admitted.')
    capture_fixture._CONFIG=admin_dsn,app_dsn


class CallJob:
    def __init__(self,work):
        self.result=self.error=None
        self.done=threading.Event()
        def run():
            try:self.result=work()
            except BaseException as exc:self.error=exc
            finally:self.done.set()
        self.thread=threading.Thread(target=run,name='fictional-composition-call',daemon=False)
        self.thread.start()


class CompositionContracts(source_fixture.DispatchSourceContracts):
    def setUp(self):
        super().setUp()
        self.calls=[];self.peers=[];self.terminal_receipts={}
        self.addCleanup(self.cleanup_calls)
        for table in ('inference_attempt_dispatches','inference_attempt_dispatch_phases'):
            self.assertEqual(self.runner.execute('SELECT relrowsecurity,relforcerowsecurity,'
                "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class WHERE oid=%s::regclass",
                ('spine.'+table,)).fetchone(),(True,True,False))
            self.assertEqual(self.runner.execute("SELECT has_table_privilege(current_user,%s,'UPDATE'),"
                "has_table_privilege(current_user,%s,'DELETE')",('spine.'+table,'spine.'+table)).fetchone(),
                (False,False))

    def cleanup_calls(self):
        for peer in reversed(self.peers):peer.close()
        for job in self.calls:
            job.thread.join(12)
            self.assertFalse(job.thread.is_alive(),'Actual dispatch survived finite cleanup.')
        self.assertEqual([e for p in self.peers for e in p.errors],[])

    def peer(self,**kwargs):
        value=HTTPPeer(**kwargs);self.peers.append(value);return value

    def relay(self,case,**kwargs):
        value=PGRelay(case['attempt'],**kwargs);self.peers.append(value);return value

    def launch(self,work):
        job=CallJob(work);self.calls.append(job);return job

    def finished(self,job,error=None,timeout=12):
        self.assertTrue(job.done.wait(timeout),'Actual dispatch did not terminate in bound.')
        job.thread.join(1);self.assertFalse(job.thread.is_alive())
        if error is None:
            if job.error is not None:raise job.error
            return job.result
        self.assertIsInstance(job.error,error)
        return job.error

    def case(self,*,receipt=False,with_dek=True):
        card=self.new_card()
        if receipt:
            receipt_id,report=self.receipt_report(card)
        else:
            report=self.report('Fictional captured elevator access report.',card=card);receipt_id=None
        deks=(self.ensure(card),) if with_dek else ()
        cap=self.capture(card=card)
        handle=self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=card,captured=cap))
        return dict(card=card,cap=cap,handle=handle,attempt=uuid4(),report=report,
                    receipt=receipt_id,deks=deks)

    def dispatch(self,case,*,relay=None,**changes):
        kwargs=dict(db_dsn=make_conninfo(self.runner_dsn,port=RELAY_PORT if relay else DB_PORT),
            tenant_id=self.tenant,scope_id=self.scope,pass_handle=case['handle'],captured=case['cap'],
            manifest=self.configs['u1']['manifest'],attempt_id=case['attempt'],
            physical_port=HTTP_PORTS[0],physical_tls=False,on_progress=lambda:None)
        kwargs.update(changes)
        try:
            receipt=composition.dispatch_fictional_attempt(**kwargs)
        except composition.DispatchUncertain as exc:
            self.terminal_receipts[case['attempt']]=exc.receipt
            raise
        self.terminal_receipts[case['attempt']]=receipt
        return receipt

    def settle(self,identity,facts,*,settlement=None,conn=None):
        # Actual terminal snapshot from this test's real dispatch, no synthetic facts.
        receipt=self.terminal_receipts[identity]
        self.assertEqual((receipt.facts,receipt.settlement_id),(facts,settlement))
        self.assertIsNotNone(receipt.terminal)
        def work(c):
            terminal_store.settle_fictional_terminal(c,snapshot=receipt.terminal)
            return attempts.read_fictional_attempt(c,tenant_id=self.tenant,attempt_id=identity).settlement
        return self.owned(conn or self.runner,work)

    def answer(self):
        return dict(campus_relevant=True,emergency_like=False,person_implicating=False,
                    rationale='Fictional access report.',confidence=0.91)

    def frames(self,*,answer=None,refusal=False,truncate=False):
        manifest=self.configs['u1']['manifest'];answer=self.answer() if answer is None else answer
        text=json.dumps(answer)
        if manifest.scope.settings.wire=='anthropic':
            frames=[{'type':'message_start','message':{'model':manifest.requested_model_id,
                'usage':{'input_tokens':17}}},
                {'type':'content_block_delta','delta':{'type':'text_delta','text':text}}]
            if not truncate:
                frames.extend([{'type':'message_delta','delta':{'stop_reason':'refusal' if refusal else 'end_turn'},
                                'usage':{'output_tokens':5}}, {'type':'message_stop'}])
        else:
            frames=[{'model':manifest.requested_model_id,'choices':[{'delta':{'content':text}}]}]
            if refusal:frames.append({'choices':[{'delta':{'refusal':'Fictional wire refusal'}}]})
            if not truncate:
                frames.extend([{'choices':[],'usage':{'prompt_tokens':17,'completion_tokens':5}},'[DONE]'])
        return frames

    def phases(self,case):
        return [row[0] for row in self.admin.execute('SELECT phase FROM spine.inference_attempt_dispatch_phases '
            'WHERE tenant_id=%s AND attempt_id=%s ORDER BY recorded_at,phase',
            (self.tenant,case['attempt'])).fetchall()]

    def terminal(self,case):
        return self.history('inference_attempt_settlements',case['attempt'])

    def no_open_dispatch_owner(self):
        self.assertEqual(self.admin.execute("SELECT count(*) FROM pg_stat_activity WHERE "
            "usename='attempt_fixture_runner' AND xact_start IS NOT NULL").fetchone(),(0,))

    def blocked_by(self,pid):
        deadline=time.monotonic()+2
        while time.monotonic()<deadline:
            rows=self.admin.execute("SELECT pid,pg_blocking_pids(pid) FROM pg_stat_activity WHERE "
                "usename='attempt_fixture_runner' AND %s=ANY(pg_blocking_pids(pid))",(pid,)).fetchall()
            if rows:
                self.assertEqual(len(rows),1)
                return rows[0]
            time.sleep(.01)
        self.fail('Expected actual dispatch blocking edge was not observed.')

    def assert_request(self,peer,case):
        self.assertEqual(len(peer.requests),1)
        line,headers,body=peer.requests[0];manifest=self.configs['u1']['manifest']
        settings=manifest.scope.settings;prompt=prompts.prompts_from_capture(case['cap'],'u1',{})
        self.assertEqual(line,('POST '+settings.path+' HTTP/1.1').encode())
        self.assertEqual(headers[b'host'],b'127.0.0.1:9890')
        expected=dict(model=manifest.requested_model_id,stream=True)
        if settings.wire=='anthropic':
            expected.update(max_tokens=64,system=prompt.system,messages=[dict(role='user',content=prompt.user)])
            self.assertEqual(headers[b'x-api-key'],b'fictional-dispatch')
        else:
            expected.update(max_completion_tokens=64,stream_options={'include_usage':True},
                messages=[dict(role='system',content=prompt.system),dict(role='user',content=prompt.user)])
            self.assertEqual(headers[b'authorization'],b'Bearer fictional-dispatch')
        self.assertEqual(body,json.dumps(dict(model=expected['model'],max_completion_tokens=64,stream=True,
                stream_options={'include_usage':True},messages=expected['messages'])).encode()
                if settings.wire=='openai_compat' else
            json.dumps(dict(model=expected['model'],max_tokens=64,stream=True,
                messages=expected['messages'],system=expected['system'])).encode())
        self.assertEqual(json.loads(body),expected)

    def assert_settled(self,case,receipt,outcome,*,sample):
        self.assertEqual(receipt.settlement_status,'committed')
        self.assertEqual(receipt.accepted_use,'not_established')
        self.assertEqual(receipt.facts.outcome,outcome)
        terminal=self.terminal(case);self.assertIsNotNone(terminal)
        self.assertEqual(terminal[0]['settlement_id'],str(receipt.settlement_id))
        self.assertEqual(terminal[0]['facts'],receipt.facts.wire())
        self.assertEqual(terminal[0]['health_sample'],sample)
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.ai_runs WHERE tenant_id=%s '
            'AND card_id=%s',(self.tenant,case['card'])).fetchone(),(0,))
        return terminal

    def test_exact_capture_request_both_protocols_and_single_settlement(self):
        for protocol in ('anthropic','openai_compat'):
            with self.subTest(protocol=protocol):
                if protocol=='openai_compat':
                    self.routes['u1']=self.route('u1','moonshot');self.publish('u1')
                case=self.case();peer=self.peer(frames=self.frames())
                receipt=self.dispatch(case)
                self.assertIsInstance(receipt.output,U1Relevance)
                self.assertEqual((receipt.facts.call_started,receipt.facts.transport_started,
                    receipt.facts.request_write_attempted,receipt.facts.terminal_seen),(True,)*4)
                self.assertEqual((receipt.facts.tokens_in,receipt.facts.tokens_out),(17,5))
                self.assert_settled(case,receipt,'completed_valid',sample=True)
                self.assert_request(peer,case)
                self.assertEqual(self.phases(case),['prepared','before_connect','before_request'])
                stored=self.admin.execute('SELECT capture_id,physical_host,physical_port,physical_tls FROM '
                    'spine.inference_attempt_dispatches WHERE tenant_id=%s AND attempt_id=%s',
                    (self.tenant,case['attempt'])).fetchone()
                self.assertEqual(stored,(case['cap'].capture_id,'127.0.0.1',9890,False))
                peer.close()

    def test_local_binding_protection_stage_and_production_refusals(self):
        peer=self.peer(frames=self.frames());before=self.snapshot()
        for mode,reason in (('no_dek','protection_unknown'),('shred','source_unavailable'),
                ('capture','capture_mismatch'),('stage','dependency_unavailable'),
                ('unknown_dependency','current_binding'),('manifest','current_binding')):
            with self.subTest(mode=mode):
                case=self.case(with_dek=mode!='no_dek');changes={}
                if mode=='shred':self.shred(case['deks'][0][0])
                if mode=='capture':changes['captured']=replace(case['cap'],capture_id=uuid4())
                if mode=='stage':changes['manifest']=self.configs['u2']['manifest']
                if mode=='unknown_dependency':
                    changes.update(manifest=self.configs['u2']['manifest'],
                        dependency_run_refs={'u1':uuid4()},
                        dependency_claims={'u1':U1Relevance.model_validate(self.answer())})
                if mode=='manifest':changes['manifest']=replace(self.configs['u1']['manifest'],manifest_id=uuid4())
                with self.assertRaises(client.DispatchStopped) as caught:self.dispatch(case,**changes)
                self.assertEqual(caught.exception.reason,reason)
                self.assertEqual(self.phases(case),[]);self.assertIsNone(self.terminal(case))
                self.assertIsNone(self.history('inference_attempts',case['attempt']))
        with self.assertRaises(registry.ProductionQualificationUnavailable):composition.dispatch_attempt()
        self.assertEqual(self.snapshot(),before);self.assertEqual(peer.accepts,0)

    def test_withdrawal_after_prepared_and_after_connect_prevents_write(self):
        for moment in ('prepared','connected','final_committed'):
            for kind in ('source','qualification'):
                with self.subTest(moment=moment,kind=kind):
                    case=self.case();peer=self.peer(frames=self.frames())
                    relay=self.relay(case,**({'pause_phase':'prepared'} if moment=='prepared' else
                        {'pause_phase':'before_request'} if moment=='final_committed' else {'startup_gate':True}))
                    job=self.launch(lambda:self.dispatch(case,relay=relay))
                    self.assertTrue(relay.hit.wait(5))
                    if moment!='prepared':self.assertTrue(peer.accepted.wait(2))
                    else:self.assertEqual(peer.accepts,0)
                    self.no_open_dispatch_owner()
                    if kind=='source':self.shred(case['deks'][0][0])
                    else:self.withdraw()
                    relay.release.set();receipt=self.finished(job)
                    if moment=='final_committed':
                        # Honest residual commit-to-write interval; no accepted-use claim.
                        self.assert_settled(case,receipt,'completed_valid',sample=True)
                        self.assertIsNone(receipt.stop_reason);self.assertTrue(receipt.facts.request_write_attempted)
                        self.assertEqual(len(peer.requests),1)
                        self.assertEqual(self.phases(case),['prepared','before_connect','before_request'])
                    else:
                        self.assert_settled(case,receipt,'local_failure',sample=None)
                        self.assertEqual(receipt.stop_reason,'source_unavailable' if kind=='source' else 'current_binding')
                        self.assertEqual(receipt.facts.transport_started,moment=='connected')
                        self.assertFalse(receipt.facts.request_write_attempted)
                        self.assertEqual(peer.requests,[])
                        self.assertEqual(self.phases(case),['prepared'] if moment=='prepared' else ['prepared','before_connect'])
                    if moment=='connected':self.assertTrue(relay.startup_resumed)
                    peer.close();relay.close()
                    if kind=='qualification':self.publish('u1')

    def edit_and_grow(self,case):
        self.owned(self.app,lambda c:c.execute('UPDATE spine.reports SET content_text=%s WHERE tenant_id=%s '
            'AND report_id=%s',('Fictional replacement NOT in captured bytes.',self.tenant,case['report'])))
        # One-to-one nibble encoding: 32 letters a-p, no accidental phone digits.
        suffix=''.join(chr(ord('a')+int(nibble,16)) for nibble in uuid4().hex)
        def grow(c):
            fence.enter_source_write(c,tenant_id=self.tenant)
            self.node(c,'fictional-'+suffix,'space','Fictional added place')
            c.execute('INSERT INTO spine.taxonomy_leaves(release_id,leaf,family,routing) '
                "VALUES(%s,%s,'service',false)",(self.taxonomy,'fictional.'+suffix))
        self.owned(self.source,grow)

    def test_ordinary_receipt_edits_and_growth_keep_captured_bytes(self):
        for moment in ('before_admission','after_prepared'):
            with self.subTest(moment=moment):
                case=self.case(receipt=True);peer=self.peer(frames=self.frames())
                if moment=='before_admission':
                    self.edit_and_grow(case);receipt=self.dispatch(case)
                else:
                    relay=self.relay(case,pause_phase='prepared')
                    job=self.launch(lambda:self.dispatch(case,relay=relay))
                    self.assertTrue(relay.hit.wait(5));self.edit_and_grow(case)
                    relay.release.set();receipt=self.finished(job);relay.close()
                self.assert_settled(case,receipt,'completed_valid',sample=True)
                self.assert_request(peer,case)
                self.assertNotIn(b'Fictional replacement NOT in captured bytes.',peer.requests[0][2])
                peer.close()

    def test_original_deadline_includes_committed_database_wait(self):
        case=self.case();peer=self.peer(frames=self.frames());relay=self.relay(case,pause_phase='prepared')
        started=time.monotonic();job=self.launch(lambda:self.dispatch(case,relay=relay))
        self.assertTrue(relay.hit.wait(5))
        error=self.finished(job,composition.DispatchUncertain,timeout=9)
        elapsed=time.monotonic()-started
        self.assertGreaterEqual(elapsed,5.5);self.assertLess(elapsed,10)
        self.assertEqual(error.receipt.stop_reason,'database_deadline')
        self.assertEqual(error.receipt.settlement_status,'claim_unconfirmed')
        self.assertEqual(error.receipt.phase,'unclaimed');self.assertIsNone(error.receipt.facts)
        self.assertEqual(self.phases(case),['prepared']);self.assertEqual(peer.accepts,0)
        self.assertIsNone(self.terminal(case));relay.release.set()
        print('DISPATCH_ORIGINAL_CLOCK '+json.dumps({'elapsed_seconds':elapsed,'phase':'prepared',
            'claim_committed':True,'acknowledged':False,'provider_accepts':peer.accepts}),flush=True)
        relay.close();peer.close()
        case=self.case();self.open_fixture();peer=self.peer(frames=self.frames())
        relay=self.relay(case,startup_gate=True);before=len(self.snapshot()[0])
        started=time.monotonic();job=self.launch(lambda:self.dispatch(case,relay=relay))
        self.assertTrue(relay.hit.wait(5));self.assertTrue(peer.accepted.wait(2))
        self.no_open_dispatch_owner()
        receipt=self.finished(job,timeout=10);elapsed=time.monotonic()-started
        self.assert_settled(case,receipt,'first_progress',sample=False)
        self.assertEqual(receipt.stop_reason,'database_deadline')
        self.assertEqual((receipt.facts.call_started,receipt.facts.transport_started,
            receipt.facts.request_write_attempted),(True,True,False))
        self.assertEqual(self.phases(case),['prepared','before_connect'])
        self.assertFalse(relay.startup_resumed);self.assertEqual(peer.requests,[])
        self.assertEqual(len(self.snapshot()[0]),before+1)
        self.assertEqual(self.snapshot()[2:7],(False,None,None,None,None))
        self.assertGreaterEqual(elapsed,5.5);self.assertLess(elapsed,11)
        relay.release.set()
        print('DISPATCH_ORIGINAL_CLOCK '+json.dumps({'elapsed_seconds':elapsed,'phase':'before_request_startup',
            'transport_started':True,'request_write_attempted':False,'outcome':receipt.facts.outcome,
            'health_sample':False}),flush=True)

    def test_same_attempt_concurrency_and_true_commit_ack_loss(self):
        raced=self.case();peer=self.peer(frames=self.frames())
        self.admin.execute('INSERT INTO spine.dispatch_fixture_barriers VALUES(%s,%s,101)',
            (self.tenant,raced['attempt']))
        self.admin.execute('SELECT pg_advisory_lock(721905,101)')
        try:
            first=self.launch(lambda:self.dispatch(raced))
            winner_pid,winner_blockers=self.blocked_by(self.admin.info.backend_pid)
            second=self.launch(lambda:self.dispatch(raced))
            loser_pid,loser_blockers=self.blocked_by(winner_pid)
            self.assertNotEqual(winner_pid,loser_pid)
            self.assertEqual(peer.accepts,0)
        finally:self.admin.execute('SELECT pg_advisory_unlock(721905,101)')
        receipt=self.finished(first)
        error=self.finished(second,client.DispatchStopped)
        self.assertEqual(error.reason,'already_claimed')
        self.assert_settled(raced,receipt,'completed_valid',sample=True)
        self.assertEqual(len(peer.requests),1)
        alias={**raced,'attempt':uuid4()}
        with self.assertRaises(client.DispatchStopped) as alternate:self.dispatch(alias)
        self.assertEqual(alternate.exception.reason,'current_binding')
        self.assertIsNone(self.history('inference_attempts',alias['attempt']))
        self.assertEqual(len(peer.requests),1)
        print('DISPATCH_CLAIM_RACE '+json.dumps({'holder':self.admin.info.backend_pid,
            'winner':[winner_pid,winner_blockers],'loser':[loser_pid,loser_blockers],
            'requests':len(peer.requests)}),flush=True)
        peer.close()
        case=self.case();self.open_fixture();peer=self.peer(frames=self.frames(),hold=True)
        first=self.launch(lambda:self.dispatch(case))
        self.assertTrue(peer.received.wait(5))
        self.no_open_dispatch_owner()
        self.assertEqual(self.snapshot()[3:5],(self.tenant,case['attempt']))
        with self.assertRaises(client.DispatchStopped) as caught:self.dispatch(case)
        self.assertEqual(caught.exception.reason,'already_claimed')
        other=self.case();held_health=self.snapshot();held_requests=list(peer.requests)
        self.assertEqual(held_health[2:5],(True,self.tenant,case['attempt']))
        self.assertIsNotNone(held_health[5]);self.assertIsNotNone(held_health[6])
        self.assertEqual(len(held_requests),1)
        denied=self.dispatch(other)
        self.assert_settled(other,denied,'not_dispatched',sample=None)
        self.assertEqual(denied.stop_reason,'breaker_open')
        self.assertEqual((denied.facts.call_started,denied.facts.transport_started,
            denied.facts.request_write_attempted,denied.facts.terminal_seen),(False,)*4)
        self.assertEqual(self.phases(other),['prepared'])
        self.assertEqual(self.admin.execute('SELECT decision,probe_nonce,acquired_at FROM '
            'spine.inference_attempt_health_admissions WHERE tenant_id=%s AND attempt_id=%s',
            (self.tenant,other['attempt'])).fetchall(),[('breaker_open',None,None)])
        self.assertEqual(self.admin.execute('SELECT settlement_id,health_sample FROM '
            'spine.inference_attempt_settlements WHERE tenant_id=%s AND attempt_id=%s',
            (self.tenant,other['attempt'])).fetchall(),[(denied.settlement_id,None)])
        self.assertIsNone(self.history('inference_attempt_probe_releases',other['attempt']))
        self.assertEqual(peer.accepts,1);self.assertEqual(peer.requests,held_requests)
        self.assertEqual(self.snapshot(),held_health)
        peer.response_release.set();receipt=self.finished(first)
        self.assert_settled(case,receipt,'completed_valid',sample=True)
        self.assertEqual(len(peer.requests),1);peer.close()
        for phase in ('prepared','before_connect','before_request','settlement'):
            with self.subTest(drop_phase=phase):
                case=self.case();peer=self.peer(frames=self.frames());relay=self.relay(case,drop_phase=phase)
                if phase in ('prepared','settlement'):
                    with self.assertRaises(composition.DispatchUncertain) as caught:self.dispatch(case,relay=relay)
                    receipt=caught.exception.receipt
                else:receipt=self.dispatch(case,relay=relay)
                self.assertTrue(relay.hit.is_set());self.assertEqual(relay.selected['phase'],phase)
                self.assertEqual((relay.selected['tag'],relay.selected['ready'],relay.selected['dropped']),('COMMIT','I',True))
                self.assertIsInstance(relay.selected['backend_pid'],int)
                self.assertIn('prepared',self.phases(case))
                if phase=='prepared':
                    self.assertEqual(receipt.settlement_status,'claim_unconfirmed');self.assertIsNone(self.terminal(case))
                elif phase=='settlement':
                    self.assertEqual(receipt.settlement_status,'unconfirmed')
                    self.assertEqual(self.terminal(case)[0]['settlement_id'],str(receipt.settlement_id))
                    health=self.snapshot()
                    exact=self.settle(case['attempt'],receipt.facts,settlement=receipt.settlement_id)
                    self.assertTrue(exact.health_sample);self.assertEqual(self.snapshot(),health)
                else:self.assert_settled(case,receipt,'local_failure',sample=None)
                self.assertEqual(len(peer.requests),1 if phase=='settlement' else 0)
                with self.assertRaises(client.DispatchStopped):self.dispatch(case)
                self.assertEqual(len(peer.requests),1 if phase=='settlement' else 0)
                print('DISPATCH_ACK_LOSS '+json.dumps(relay.selected),flush=True)
                relay.close();peer.close()

    def test_wire_refusal_partial_usage_truncation_and_socket_failure(self):
        for mode,outcome,sample in (('refusal','refusal',False),('truncated','truncated',False),
                ('decline','model_declined_valid',True),('socket','transport_error',False)):
            with self.subTest(mode=mode):
                case=self.case();peer=None;before=len(self.snapshot()[0])
                if mode!='socket':
                    answer={'abstained':True,'cause':'low_confidence','detail':'Fictional uncertainty'} if mode=='decline' else None
                    peer=self.peer(frames=self.frames(answer=answer,refusal=mode=='refusal',truncate=mode=='truncated'))
                receipt=self.dispatch(case)
                self.assert_settled(case,receipt,outcome,sample=sample)
                self.assertEqual(len(self.snapshot()[0]),before+(sample is not None))
                if mode=='refusal':
                    self.assertIsNone(receipt.output);self.assertTrue(receipt.facts.refusal_signals)
                    self.assertEqual((receipt.facts.tokens_in,receipt.facts.tokens_out),(17,5))
                    self.assertTrue(receipt.facts.terminal_seen)
                if mode=='truncated':
                    self.assertEqual(receipt.facts.tokens_in,17);self.assertIsNone(receipt.facts.tokens_out)
                    self.assertFalse(receipt.facts.terminal_seen)
                self.assertTrue(receipt.facts.transport_started)
                self.assertEqual(receipt.facts.request_write_attempted,mode!='socket')
                if peer:peer.close()

    def test_terminal_fault_rollback_and_exact_historical_reconciliation(self):
        for mode in ('insert','commit'):
            with self.subTest(mode=mode):
                case=self.case();self.open_fixture();peer=self.peer(frames=self.frames())
                self.admin.execute('INSERT INTO spine.dispatch_fixture_faults VALUES(%s,%s,%s)',
                    (self.tenant,case['attempt'],mode))
                before=self.snapshot()
                with self.assertRaises(composition.DispatchUncertain) as caught:self.dispatch(case)
                receipt=caught.exception.receipt
                self.assertEqual(receipt.settlement_status,'unconfirmed');self.assertEqual(receipt.facts.outcome,'completed_valid')
                self.assertIsNone(self.terminal(case));self.assertEqual(self.snapshot()[0],before[0])
                self.assertEqual(self.snapshot()[3:5],(self.tenant,case['attempt']))
                held=self.snapshot()
                with self.assertRaises(psycopg.Error) as fault:
                    self.settle(case['attempt'],receipt.facts,settlement=receipt.settlement_id)
                self.assertEqual(fault.exception.sqlstate,'PX981' if mode=='insert' else 'PX982')
                self.assertEqual(self.snapshot(),held);self.assertIsNone(self.terminal(case))
                self.admin.execute('DELETE FROM spine.dispatch_fixture_faults WHERE tenant_id=%s AND attempt_id=%s',
                    (self.tenant,case['attempt']))
                self.withdraw()
                result=self.settle(case['attempt'],receipt.facts,settlement=receipt.settlement_id)
                self.assertTrue(result.health_sample);after=self.snapshot()
                self.assertEqual(len(after[0]),len(before[0])+1);self.assertEqual(after[2:7],(False,None,None,None,None))
                self.assertEqual(self.settle(case['attempt'],receipt.facts,settlement=receipt.settlement_id),result)
                self.assertEqual(self.snapshot(),after);self.assertEqual(len(peer.requests),1)
                self.assertEqual(self.terminal(case)[0]['settlement_id'],str(receipt.settlement_id))
                print('DISPATCH_TERMINAL_FAULT '+json.dumps({'mode':mode,'sqlstate':fault.exception.sqlstate,
                    'settlement_id':str(receipt.settlement_id),'requests':len(peer.requests),
                    'reconciled_after_withdrawal':True}),flush=True)
                peer.close();self.publish('u1')

    def test_process_control_preserves_original_and_cleans_owned_probe(self):
        case=self.case();self.open_fixture();peer=self.peer(frames=self.frames());before=self.snapshot()[0]
        original=SystemExit('fictional-control-unwind')
        def stop():raise original
        with self.assertRaises(SystemExit) as caught:self.dispatch(case,on_progress=stop)
        self.assertIs(caught.exception,original)
        terminal=self.terminal(case);self.assertIsNotNone(terminal)
        self.assertEqual(terminal[0]['facts']['outcome'],'local_failure')
        self.assertEqual(terminal[0]['facts']['tokens_in'],17)
        self.assertIsNone(terminal[0]['health_sample'])
        self.assertEqual(self.snapshot()[0],before);self.assertEqual(self.snapshot()[2:7],(False,None,None,None,None))
        self.assertEqual(len(peer.requests),1)


    def test_same_candidate_authorization_epoch_change_refuses_both_live_phases(self):
        for moment in ('prepared', 'connected'):
            with self.subTest(moment=moment):
                if moment == 'connected':
                    self.publish('u1')  # fresh case; original candidate starts at epoch 1
                config = self.configs['u1']
                case = self.case(); peer = self.peer(frames=self.frames())
                relay = self.relay(case, **({'pause_phase':'prepared'} if moment == 'prepared'
                    else {'startup_gate':True}))
                try:
                    job = self.launch(lambda:self.dispatch(case, relay=relay))
                    self.assertTrue(relay.hit.wait(5))
                    if moment == 'connected':
                        self.assertTrue(peer.accepted.wait(2))
                    else:
                        self.assertEqual(peer.accepts, 0)
                    self.no_open_dispatch_owner()
                    original = self.history('inference_attempts', case['attempt'])[0]
                    health = self.snapshot()
                    self.assertEqual(original['authorization_epoch'], 1)
                    self.withdraw()
                    epoch = self.owned(self.issuer, lambda c:registry.publish_fictional_qualification(c,
                        tenant_id=self.tenant, scope_id=self.scope,
                        configuration_id=config['configuration'], candidate=config['candidate'],
                        signature=values.UnverifiedSignature('fictional-unverified','fictional-key',b'not-a-signature'),
                        verifier_evidence=self.artifact('fictional-verifier'), expected_epoch=2))
                    self.assertEqual(epoch, 3)
                    current, = self.owned(self.runner, lambda c:registry.read_fictional_current_locked(c,
                        tenant_id=self.tenant, scope_id=self.scope, stages=('u1',)))
                    self.assertEqual(current.manifest, config['manifest'])
                    self.assertEqual(current.qualification, config['candidate'])
                    self.assertEqual((current.configuration_id, current.configuration_epoch,
                        current.candidate_generation, current.authorization_epoch),
                        (config['configuration'], config['epoch'], config['candidate'].generation, 3))
                    self.assertEqual(self.history('inference_attempts', case['attempt'])[0], original)
                    relay.release.set(); receipt = self.finished(job)
                    self.assert_settled(case, receipt, 'local_failure', sample=None)
                    self.assertEqual(receipt.stop_reason, 'current_binding')
                    self.assertEqual((receipt.facts.call_started, receipt.facts.transport_started,
                        receipt.facts.request_write_attempted),
                        (moment == 'connected', moment == 'connected', False))
                    self.assertEqual(self.phases(case), ['prepared'] if moment == 'prepared'
                        else ['prepared','before_connect'])
                    self.assertEqual(peer.requests, [])
                    self.assertEqual(peer.accepts, 0 if moment == 'prepared' else 1)
                    self.assertEqual(self.snapshot(), health)
                    print('PHASE_AUTHORIZATION_ABA '+json.dumps(dict(moment=moment,
                        attempt_id=str(case['attempt']), initial_epoch=1, current_epoch=3,
                        same_candidate=True, same_manifest=True, stop_reason=receipt.stop_reason,
                        phases=self.phases(case), provider_accepts=peer.accepts, requests=len(peer.requests))),flush=True)
                finally:
                    relay.release.set(); relay.close(); peer.close()

    def test_provider_health_wait_rechecks_actual_qualification_expiry(self):
        self.publish('u1', lifetime_ms=5000)
        config = self.configs['u1']; expires = config['candidate'].expires_at_ms
        case = self.case(); peer = self.peer(frames=self.frames())
        relay = self.relay(case, pause_phase='prepared', health_error_tenant=self.tenant)
        blocker = self.connect(self.admin_dsn); self.addCleanup(blocker.close)
        health = self.snapshot(); began = False
        try:
            started = time.monotonic()
            job = self.launch(lambda:self.dispatch(case, relay=relay))
            self.assertTrue(relay.hit.wait(5))
            self.no_open_dispatch_owner()
            self.assertEqual(self.phases(case), ['prepared'])
            self.assertEqual(peer.accepts, 0)
            self.assertLess(self.now_ms(), expires)
            blocker.execute('BEGIN'); began = True
            row = blocker.execute('SELECT provider FROM spine.provider_health '
                'WHERE provider=%s FOR UPDATE', (config['provider'],)).fetchone()
            self.assertEqual(row, (config['provider'],))
            relay.release.set()
            waiter, blockers = self.blocked_by(blocker.info.backend_pid)
            observed = self.admin.execute('SELECT state,wait_event_type,query,'
                'floor(extract(epoch FROM clock_timestamp())*1000)::bigint '
                'FROM pg_stat_activity WHERE pid=%s', (waiter,)).fetchone()
            self.assertEqual(observed[:2], ('active','Lock'))
            self.assertIn('spine.admit_fictional_attempt_health(', observed[2])
            self.assertLess(observed[3], expires)
            self.assertFalse(job.done.is_set())
            self.assertIsNone(self.history('inference_attempt_health_admissions', case['attempt']))
            self.assertEqual(peer.accepts, 0)
            self.wait_until_ms(expires+40)
            released_at = self.now_ms()
            blocker.execute('ROLLBACK'); began = False
            receipt = self.finished(job)
            self.assert_settled(case, receipt, 'local_failure', sample=None)
            self.assertEqual(receipt.stop_reason, 'database_uncertain')
            self.assertEqual((receipt.facts.call_started, receipt.facts.transport_started,
                receipt.facts.request_write_attempted, receipt.facts.terminal_seen), (False,)*4)
            self.assertEqual(self.phases(case), ['prepared'])
            self.assertEqual(peer.accepts, 0); self.assertEqual(peer.requests, [])
            self.assertIsNone(self.history('inference_attempt_health_admissions', case['attempt']))
            self.assertIsNone(self.history('inference_attempt_probe_releases', case['attempt']))
            self.assertEqual(self.snapshot(), health)
            expected = dict(tenant_id=str(self.tenant), attempt_id=str(case['attempt']),
                backend_pid=waiter, sqlstate='PQL01')
            self.assertEqual(relay.health_errors, [expected])
            self.assertGreaterEqual(released_at, expires)
            print('PHASE_HEALTH_WAIT_EXPIRY '+json.dumps(dict(attempt_id=str(case['attempt']),
                blocker=blocker.info.backend_pid, waiter=waiter, blockers=blockers,
                observed_at_ms=observed[3], expires_at_ms=expires, released_at_ms=released_at,
                elapsed_seconds=time.monotonic()-started, actual_sqlstate=relay.health_errors[0]['sqlstate'],
                provider_accepts=peer.accepts, requests=len(peer.requests), phases=self.phases(case))),flush=True)
        finally:
            if began:
                blocker.execute('ROLLBACK')
            relay.release.set(); relay.close(); peer.close(); blocker.close()


def load_tests(loader,tests,pattern):
    return unittest.TestSuite(CompositionContracts(name) for name in METHODS)
