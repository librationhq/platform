"""Real terminal transactions and restart projection, not priced-spend proof.

The five new families use actual loopback/capture producers and ordinary SQL.
Explicit discarded-input cases test the value boundary, not a natural crash.
"""
from dataclasses import replace
from datetime import timezone
import json
import unittest
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb
import inference_dispatch_composition_contracts as composition_tests
import inference_stage_acceptance_contracts as regression
import inference_dispatch_composition as composition
import inference_stage_acceptance as acceptance
import inference_terminal_store as terminal_store
from inference_terminal_values import capture_terminal,TerminalMeterUnavailable
import inference_attempt_store as attempts
import qualification_store as registry
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.understand import pass_basis as basis
from inference_stage_acceptance_wire import PGRelay,RELAY_PORT

METHODS=(
 'test_terminal_pair_faults_concurrency_and_real_lost_ack',
 'test_restart_nonpositive_projection_retains_time_identity_and_history',
 'test_per_field_observation_missing_basis_and_no_transport',
 'test_qualification_disposition_never_invents_local_or_source_causes',
 'test_ordinary_terminal_guards_and_reserved_positive_consumption',
)


def configure(*,admin_dsn,app_dsn):
    regression.configure(admin_dsn=admin_dsn,app_dsn=app_dsn)


class TerminalContracts(regression.AcceptanceContracts):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.runner.execute('SELECT relrowsecurity,relforcerowsecurity,'
            "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class WHERE "
            "oid='spine.inference_terminal_meters'::regclass").fetchone(),(True,True,False))
        for privilege in ('INSERT','UPDATE','DELETE','TRUNCATE'):
            self.assertEqual(self.runner.execute('SELECT has_table_privilege(current_user,%s,%s)',
                ('spine.inference_terminal_meters',privilege)).fetchone(),(False,))
        self.assertEqual(self.runner.execute("SELECT has_function_privilege(current_user,"
            "'spine.check_fictional_attempt_qualification(spine.inference_attempts)','EXECUTE')").fetchone(),(True,))

    def meter_row(self,case):
        row=self.admin.execute('SELECT to_jsonb(m) FROM spine.inference_terminal_meters m '
            'WHERE tenant_id=%s AND attempt_id=%s',(self.tenant,case['attempt'])).fetchone()
        return None if row is None else row[0]

    def meter(self,case,*,conn=None):
        return self.owned(conn or self.runner,lambda c:terminal_store.discover_fictional_terminal(c,
            tenant_id=self.tenant,attempt_id=case['attempt']))

    def project(self,case,ids,settlement_id,*,conn=None):
        return self.owned(conn or self.runner,lambda c:terminal_store.project_fictional_nonpositive(c,
            tenant_id=self.tenant,attempt_id=case['attempt'],settlement_id=settlement_id,**ids))

    def terminal_sql(self,c,s,*,meter=None,ident=None,**changes):
        fence.enter_security_admission(c,tenant_id=self.tenant)
        return c.execute('SELECT spine.store_fictional_terminal_meter(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (changes.get('tenant_id',s.tenant_id),changes.get('attempt_id',s.attempt_id),
             changes.get('settlement_id',s.settlement_id),changes.get('dispatch_id',s.dispatch_id),
             changes.get('request_id',s.request_id),changes.get('acceptance_id',s.acceptance_id),
             changes.get('run_id',s.run_id),changes.get('staging_id',s.staging_id),
             changes.get('prompt_digest',s.prompt_digest),Jsonb(s.identity.wire() if ident is None else ident),
             changes.get('requested_echo',s.requested_echo),Jsonb(s.metering() if meter is None else meter),
             Jsonb(changes.get('facts',s.facts.wire())))).fetchone()

    def fail_terminal(self,case,*,frames=None,table='terminal_fixture_faults',kind='insert'):
        self.admin.execute('INSERT INTO spine.'+table+' VALUES(%s,%s,%s)',(self.tenant,case['attempt'],kind))
        peer=self.peer(frames=self.frames() if frames is None else frames)
        with self.assertRaises(composition.DispatchUncertain) as caught:self.dispatch(case)
        peer.close();receipt=caught.exception.receipt
        self.assertIsNotNone(receipt.terminal);self.assertIsNone(self.terminal(case));self.assertIsNone(self.meter_row(case))
        self.assertEqual(len(peer.requests),1)
        return receipt,peer

    def clear_fault(self,case,table='terminal_fixture_faults'):
        self.admin.execute('DELETE FROM spine.'+table+' WHERE tenant_id=%s AND attempt_id=%s',
            (self.tenant,case['attempt']))

    def test_terminal_pair_faults_concurrency_and_real_lost_ack(self):
        for table,mode,code in (('terminal_fixture_faults','insert','PX961'),
                ('terminal_fixture_faults','commit','PX962'),('dispatch_fixture_faults','insert','PX981'),
                ('dispatch_fixture_faults','commit','PX982')):
            with self.subTest(table=table,mode=mode):
                case=self.case();self.open_fixture();before=self.snapshot()[0]
                receipt,peer=self.fail_terminal(case,table=table,kind=mode)
                held=self.snapshot();self.assertEqual(held[0],before)
                self.assertEqual(held[3:5],(self.tenant,case['attempt']))
                with self.assertRaises(psycopg.Error) as error:
                    self.owned(self.runner,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=receipt.terminal))
                self.assertEqual(error.exception.sqlstate,code)
                self.assertIsNone(self.meter_row(case));self.assertIsNone(self.terminal(case));self.assertEqual(self.snapshot(),held)
                self.clear_fault(case,table)
                if table=='terminal_fixture_faults' and mode=='insert':
                    # Two real owners contend for the same snapshot under the source fence.
                    with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                        first=terminal_store.settle_fictional_terminal(self.runner,snapshot=receipt.terminal)
                        contender=self.start(self.runner_dsn,lambda c:self.owned(c,lambda db:
                            terminal_store.settle_fictional_terminal(db,snapshot=receipt.terminal)))
                        self.blocked(contender,self.runner)
                        self.assertIsNone(self.meter_row(case));self.assertIsNone(self.terminal(case))
                    self.assertEqual(self.finish(contender),first)
                else:self.owned(self.runner,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=receipt.terminal))
                after=self.snapshot();original=self.meter_row(case);settled=self.terminal(case)
                self.assertEqual(len(after[0]),len(before)+1);self.assertEqual(after[2:7],(False,None,None,None,None))
                self.assertEqual(original['settlement_id'],str(receipt.settlement_id))
                self.owned(self.runner,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=receipt.terminal))
                for field in ('settlement_id','acceptance_id','run_id','staging_id'):
                    with self.assertRaises(psycopg.Error) as changed:
                        self.owned(self.runner,lambda c,field=field:terminal_store.settle_fictional_terminal(c,
                            snapshot=replace(receipt.terminal,**{field:uuid4()})))
                    self.assertEqual(changed.exception.diag.message_primary,'Terminal retry identity or snapshot differs')
                self.assertEqual(self.snapshot(),after);self.assertEqual(self.meter_row(case),original)
                self.assertEqual(self.terminal(case),settled);self.assertEqual(len(peer.requests),1)
        case=self.case();peer=self.peer(frames=self.frames());relay=self.relay(case,drop_phase='settlement')
        with self.assertRaises(composition.DispatchUncertain) as uncertain:self.dispatch(case,relay=relay)
        receipt=uncertain.exception.receipt;self.assertTrue(relay.hit.is_set())
        self.assertEqual((relay.selected['tag'],relay.selected['ready'],relay.selected['dropped']),('COMMIT','I',True))
        self.assertEqual(tuple(relay.selected[k] for k in ('settlement_id','dispatch_id','request_id','acceptance_id','run_id','staging_id')),
            tuple(str(getattr(receipt.terminal,k)) for k in ('settlement_id','dispatch_id','request_id','acceptance_id','run_id','staging_id')))
        original=self.meter_row(case);health=self.snapshot();self.assertIsNotNone(original)
        self.assertEqual(self.meter(case).settlement_id,receipt.settlement_id)
        self.owned(self.runner,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=receipt.terminal))
        self.assertEqual(self.meter_row(case),original);self.assertEqual(self.snapshot(),health)
        self.assertEqual(len(peer.requests),1)
        print('TERMINAL_ACK_LOSS '+json.dumps(relay.selected),flush=True)
        relay.close();peer.close()

    def test_restart_nonpositive_projection_retains_time_identity_and_history(self):
        for mode,cause in (('refusal','refusal'),('truncated','transport_error'),('socket','transport_error'),
                           ('identity','qualification_unavailable')):
            with self.subTest(mode=mode):
                case=self.case();self.open_fixture();peer=None
                if mode!='socket':
                    frames=self.frames(refusal=mode=='refusal',truncate=mode=='truncated')
                    if mode=='identity':frames[0]['message']['model']='fictional-mismatched-model'
                    peer=self.peer(frames=frames)
                receipt=self.dispatch(case);ids=dict(zip(('acceptance_id','run_id','staging_id'),receipt.projection_ids))
                settlement=receipt.settlement_id;logical=self.meter(case).logical_run_at
                self.assertEqual(receipt.facts.outcome,'completed_valid' if mode=='identity' else mode if mode in ('refusal','truncated') else 'transport_error')
                if peer:peer.close();self.assertEqual(len(peer.requests),1)
                original_meter=self.meter_row(case);original_terminal=self.terminal(case);health=self.snapshot()
                del receipt  # Recovery below uses the stored basis, not this transient completion.
                self.edit_and_grow(case)
                self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=case['card'],captured=None))
                self.owned(self.app,lambda c:c.execute("UPDATE spine.cards SET base='triaged' WHERE tenant_id=%s AND card_id=%s",
                    (self.tenant,case['card'])))
                self.shred(case['deks'][0][0]);card_before=self.admin.execute('SELECT to_jsonb(c) FROM spine.cards c WHERE card_id=%s',(case['card'],)).fetchone()
                fresh=self.connect(self.runner_dsn);self.addCleanup(fresh.close)
                fresh.execute("SET TIME ZONE 'Pacific/Kiritimati'")
                found=self.meter(case,conn=fresh)
                self.assertEqual((found.acceptance_id,found.run_id,found.staging_id),tuple(ids.values()))
                self.assertEqual(found.logical_run_at,logical)
                result=self.project(case,ids,settlement,conn=fresh)
                self.assertEqual(result,found)
                run,event,row=self.stored(case,ids)
                self.assertEqual((row['result_kind'],row['nonpositive_cause'],event['literal']),('nonpositive',cause,'understand.abstained'))
                self.assertEqual(run['input_refs'],list(case['cap'].source_refs));self.assertEqual(run['source_refs'],run['input_refs'])
                self.assertEqual(run['output']['cause'],cause)
                if mode=='truncated':self.assertEqual(run['output']['failure_kind'],'truncated')
                stamps=self.owned(fresh,lambda c:c.execute("SELECT r.created_at,m.logical_run_at,e.created_at,"
                    "date_trunc('month',r.created_at AT TIME ZONE 'UTC')=date_trunc('month',m.logical_run_at AT TIME ZONE 'UTC') "
                    'FROM spine.ai_runs r JOIN spine.inference_terminal_meters m ON m.run_id=r.run_id '
                    'JOIN spine.event_staging e ON e.staging_id=m.staging_id WHERE r.run_id=%s',(ids['run_id'],)).fetchone())
                self.assertEqual(stamps[0],logical);self.assertEqual(stamps[1],logical)
                self.assertGreater(stamps[2],logical);self.assertTrue(stamps[3])
                self.assertEqual(self.admin.execute('SELECT to_jsonb(c) FROM spine.cards c WHERE card_id=%s',(case['card'],)).fetchone(),card_before)
                with self.assertRaises(regression.CompletionUnavailable):self.current(case,ids)
                self.assertEqual(self.project(case,ids,settlement,conn=fresh),found)
                self.assertEqual(self.stored(case,ids),(run,event,row));self.assertEqual(self.meter_row(case),original_meter)
                self.assertEqual(self.terminal(case),original_terminal);self.assertEqual(self.snapshot(),health)
                self.owned(self.runner,lambda c:c.execute('UPDATE spine.event_staging SET folded=true WHERE staging_id=%s',(ids['staging_id'],)))
                self.owned(self.runner,lambda c:c.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(ids['staging_id'],)))
                self.assertEqual(self.project(case,ids,settlement),found);self.assertEqual(self.counts(case,ids),(1,0,1))
                print('TERMINAL_RESTART '+json.dumps(dict(mode=mode,cause=cause,
                    original_logical_utc=logical.astimezone(timezone.utc).isoformat(),original_month_preserved=True,
                    elapsed_month_boundary_tested=False)),flush=True)
        # A real COMMIT response loss in the separate nonpositive projection owner.
        case=self.case();self.open_fixture();peer=self.peer(frames=self.frames(refusal=True));receipt=self.dispatch(case);peer.close()
        ids=dict(zip(('acceptance_id','run_id','staging_id'),receipt.projection_ids));health=self.snapshot()
        relay=PGRelay(case['attempt'],drop_phase='acceptance',acceptance_ids=tuple(ids.values()));self.peers.append(relay)
        conn=self.connect(make_conninfo(self.runner_dsn,port=RELAY_PORT,sslmode='disable',gssencmode='disable'));self.addCleanup(conn.close)
        with self.assertRaises(psycopg.OperationalError):self.project(case,ids,receipt.settlement_id,conn=conn)
        self.assertTrue(relay.hit.is_set());self.assertTrue(relay.selected['dropped']);self.assertEqual(self.counts(case,ids),(1,1,1))
        original=self.stored(case,ids);self.project(case,ids,receipt.settlement_id)
        self.assertEqual(self.stored(case,ids),original);self.assertEqual(self.snapshot(),health);self.assertEqual(len(peer.requests),1)
        print('TERMINAL_PROJECTION_ACK_LOSS '+json.dumps(relay.selected),flush=True);relay.close()

    def test_per_field_observation_missing_basis_and_no_transport(self):
        self.routes['u1']=self.route('u1','moonshot');self.publish('u1');model=self.configs['u1']['manifest'].requested_model_id
        for incoming,outgoing in ((0,0),(None,0),(0,None),(None,None),(2**63-1,0)):
            usage={k:v for k,v in (('prompt_tokens',incoming),('completion_tokens',outgoing)) if v is not None}
            answer=json.dumps(self.answer());frames=[dict(model=model,choices=[dict(delta=dict(content=answer))]),
                dict(choices=[],usage=usage),'[DONE]']
            case,receipt=self.completed(frames=frames);m=self.meter(case).metering()
            expected=(incoming if incoming is not None else max(1,(len(receipt.completion.prompt.system)+len(receipt.completion.prompt.user))//4),
                outgoing if outgoing is not None else len(answer)//4)
            self.assertEqual((m['tokens_in'],m['tokens_out']),expected)
            self.assertEqual((m['tokens_in_source'],m['tokens_out_source']),
                ('reported' if incoming is not None else 'estimated','reported' if outgoing is not None else 'estimated'))
            self.assertEqual(m['status'],'resolved');self.record(receipt,self.ids())
        for invalid in (True,-1,2**63):
            frames=[dict(model=model,choices=[dict(delta=dict(content=json.dumps(self.answer())))]),
                dict(choices=[],usage=dict(prompt_tokens=invalid,completion_tokens=0)),'[DONE]']
            case,receipt=self.completed(frames=frames);m=self.meter(case).metering()
            self.assertIn('tokens_in',m['overflow_usage_fields'] if invalid==2**63 else m['invalid_usage_fields'])
            self.assertEqual((m['tokens_in_source'],m['tokens_out_source'],m['tokens_out']),('estimated','reported',0))
        case=self.case();self.open_fixture('moonshot')
        peer=self.peer(frames=[dict(model=model,choices=[]),'[DONE]']);receipt=self.dispatch(case);peer.close()
        m=self.meter(case).metering()
        self.assertTrue(receipt.facts.transport_started);self.assertEqual((m['answer_chars'],m['tokens_out'],m['tokens_out_source']),(0,0,'estimated'))
        case=self.case();self.open_fixture('moonshot');peer=self.peer(frames=self.frames());relay=self.relay(case,drop_phase='before_connect')
        receipt=self.dispatch(case,relay=relay);m=self.meter(case).metering();relay.close();peer.close()
        self.assertFalse(receipt.facts.call_started);self.assertFalse(receipt.facts.transport_started);self.assertEqual(peer.accepts,0)
        self.assertEqual((m['status'],m['tokens_in'],m['tokens_out'],m['tokens_in_source'],m['tokens_out_source']),
            ('not_called',None,None,'not_called','not_called'))
        # Explicit value-boundary absence: actual transport facts, deliberately
        # discarded observation input. This is not a naturally reproduced crash.
        for missing in ('observation','prompt'):
            case=self.case();self.open_fixture('moonshot')
            frames=[dict(model=model,choices=[dict(delta=dict(content=json.dumps(self.answer())))]),
                *[dict(system_fingerprint='fictional-overflow-'+str(n),choices=[]) for n in range(34)]]
            receipt,peer=self.fail_terminal(case,frames=frames);self.clear_fault(case)
            self.assertEqual((receipt.facts.tokens_in,receipt.facts.tokens_out),(None,None))
            original=receipt.terminal
            snapshot=capture_terminal(tenant_id=self.tenant,attempt_id=case['attempt'],settlement_id=receipt.settlement_id,
                dispatch_id=receipt.dispatch_id,request_id=receipt.request_id,
                acceptance_id=original.acceptance_id,run_id=original.run_id,staging_id=original.staging_id,
                facts=receipt.facts,prompt=None if missing=='prompt' else receipt.completion.prompt,
                observation=None if missing=='observation' else receipt.observation,requested_model_id=model)
            self.owned(self.runner,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=snapshot))
            found=self.meter(case);self.assertEqual(found.metering()['status'],'unresolved')
            self.assertIsNone(found.metering()['tokens_out' if missing=='observation' else 'tokens_in'])
            ids=dict(acceptance_id=found.acceptance_id,run_id=found.run_id,staging_id=found.staging_id);health=self.snapshot()
            with self.assertRaises(TerminalMeterUnavailable):self.project(case,ids,found.settlement_id)
            self.assertEqual(self.counts(case,ids),(0,0,0));self.assertEqual(self.snapshot(),health);self.assertEqual(len(peer.requests),1)
            if missing=='prompt':self.assertIsNone(found.prompt_digest)
            print('TERMINAL_EXPLICIT_MISSING_INPUT '+json.dumps(dict(missing=missing,natural_coordinator_loss=False,
                metering=found.metering())),flush=True)

    def test_qualification_disposition_never_invents_local_or_source_causes(self):
        case=self.case();peer=self.peer(frames=self.frames());control=SystemExit('fictional-terminal-control')
        def stop():raise control
        with self.assertRaises(SystemExit) as stopped:self.dispatch(case,on_progress=stop)
        self.assertIs(stopped.exception,control);peer.close()
        found=self.meter(case);self.assertIsNotNone(found)
        self.assertEqual(self.terminal(case)[0]['facts']['outcome'],'local_failure')
        ids=dict(acceptance_id=found.acceptance_id,run_id=found.run_id,staging_id=found.staging_id)
        with self.assertRaises(psycopg.Error) as local:self.project(case,ids,found.settlement_id)
        self.assertEqual(local.exception.diag.message_primary,'No nonpositive stage disposition is established')
        self.assertEqual(self.counts(case,ids),(0,0,0));self.assertEqual(len(peer.requests),1)
        for changed in ('none','pass','source'):
            case,receipt=self.completed();ids=self.ids();health=self.snapshot()
            if changed=='pass':self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=case['card'],captured=None))
            elif changed=='source':self.shred(case['deks'][0][0])
            with self.assertRaises(psycopg.Error) as caught:self.project(case,ids,receipt.settlement_id)
            self.assertEqual(caught.exception.sqlstate,'P0001')
            self.assertEqual(caught.exception.diag.message_primary,'No nonpositive stage disposition is established')
            self.assertEqual(self.counts(case,ids),(0,0,0));self.assertEqual(self.snapshot(),health)
        case,receipt=self.completed();ids=self.ids();health=self.snapshot()
        with self.admin.transaction():
            self.admin.execute('SELECT revision FROM spine.inference_routing_revision FOR UPDATE')
            with self.assertRaises(psycopg.errors.LockNotAvailable):self.project(case,ids,receipt.settlement_id)
            check=self.start(self.app_dsn,lambda c:self.owned(c,lambda db:fence.enter_source_write(db,tenant_id=self.tenant)))
            self.finish(check)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.project(case,ids,receipt.settlement_id,conn=self.other)
        self.assertEqual(self.counts(case,ids),(0,0,0));self.assertEqual(self.snapshot(),health)
        with tenancy.tenant_transaction(self.issuer,tenant_id=str(self.tenant)):
            registry.withdraw_fictional_qualification(self.issuer,tenant_id=self.tenant,scope_id=self.scope,
                qualification_id=self.configs['u1']['candidate'].qualification_id,expected_epoch=1,
                reason_evidence=self.artifact('fictional-terminal-withdrawal'))
            waiter=self.start(self.runner_dsn,lambda c:self.project(case,ids,receipt.settlement_id,conn=c))
            self.blocked(waiter,self.issuer)
        self.finish(waiter)
        row=self.stored(case,ids)[2]
        self.assertEqual((row['nonpositive_cause'],row['nonpositive_reason']),('qualification_unavailable','current_binding_unavailable'))
        self.assertEqual(self.snapshot(),health);self.publish('u1')
        case=self.case();peer=self.peer(frames=self.frames(refusal=True));receipt=self.dispatch(case);peer.close();ids=self.ids()
        with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
            terminal_store.project_fictional_nonpositive(self.runner,tenant_id=self.tenant,attempt_id=case['attempt'],
                settlement_id=receipt.settlement_id,**ids)
            waiter=self.start(self.issuer_dsn,lambda c:self.withdraw(conn=c));self.blocked(waiter,self.runner)
        self.finish(waiter);self.assertEqual(self.stored(case,ids)[2]['nonpositive_cause'],'refusal');self.publish('u1',lifetime_ms=2500)
        case,receipt=self.completed();ids=self.ids();self.wait_until_ms(self.configs['u1']['candidate'].expires_at_ms+20)
        self.project(case,ids,receipt.settlement_id)
        self.assertEqual(self.stored(case,ids)[2]['nonpositive_reason'],'current_binding_unavailable')

    def test_ordinary_terminal_guards_and_reserved_positive_consumption(self):
        case=self.case();receipt,peer=self.fail_terminal(case);self.clear_fault(case);s=receipt.terminal;before=self.snapshot()
        # New direct legacy settlement cannot commit without the reciprocal meter.
        with self.assertRaises(psycopg.Error) as legacy:
            self.owned(self.runner,lambda c:attempts.settle_fictional_attempt(c,tenant_id=self.tenant,
                attempt_id=case['attempt'],settlement_id=s.settlement_id,facts=s.facts))
        self.assertEqual(legacy.exception.diag.message_primary,'Exact terminal meter and settlement are required')
        self.assertIsNone(self.terminal(case));self.assertEqual(self.snapshot(),before)
        m=s.metering();ident=s.identity.wire()
        for changes,message in (({'meter':{**m,'tokens_in':18}},'Terminal shape unavailable'),
                ({'meter':{**m,'tokens_in_source':None}},'Terminal shape unavailable'),
                ({'meter':{**m,'invalid_usage_fields':None}},'Terminal shape unavailable'),
                ({'meter':{**m,'tokens_out':2**63}},'Terminal shape unavailable'),
                ({'ident':{**ident,'raw_identity':None}},'Terminal shape unavailable'),
                ({'acceptance_id':None},'Terminal shape unavailable'),
                ({'dispatch_id':uuid4()},'Terminal request identity differs')):
            with self.assertRaises(psycopg.Error) as error:self.owned(self.runner,lambda c:self.terminal_sql(c,s,**changes))
            self.assertEqual(error.exception.diag.message_primary,message)
            self.assertIsNone(self.meter_row(case));self.assertIsNone(self.terminal(case));self.assertEqual(self.snapshot(),before)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.owned(self.other,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=s))
        self.owned(self.runner,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=s))
        ids=dict(acceptance_id=s.acceptance_id,run_id=s.run_id,staging_id=s.staging_id);original=self.meter_row(case);health=self.snapshot()
        with self.assertRaises(acceptance.StageAcceptanceUnavailable):self.record(receipt,{**ids,'run_id':uuid4()})
        self.assertEqual(self.counts(case,ids),(0,0,0));self.record(receipt,ids)
        run,event,row=self.stored(case,ids);self.assertEqual(row['result_kind'],'usable')
        self.assertEqual(run['created_at'],original['logical_run_at'])
        self.assertEqual(self.current(case,ids)[0].run_id,s.run_id)
        for sql in ('UPDATE spine.inference_terminal_meters SET metering=metering WHERE tenant_id=%s',
                    'DELETE FROM spine.inference_terminal_meters WHERE tenant_id=%s'):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.owned(self.runner,lambda c:c.execute(sql,(self.tenant,)))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.owned(self.runner,lambda c:c.execute('TRUNCATE spine.inference_terminal_meters'))
        foreign=uuid4()
        self.assertEqual(self.owned(self.runner,lambda c:c.execute('SELECT count(*) FROM spine.inference_terminal_meters '
            'WHERE tenant_id=%s',(self.tenant,)).fetchone(),tenant=foreign),(0,))
        with self.assertRaises(TerminalMeterUnavailable):
            self.owned(self.runner,lambda c:terminal_store.read_fictional_terminal(c,tenant_id=self.tenant,
                attempt_id=case['attempt'],settlement_id=s.settlement_id,**{**ids,'staging_id':uuid4()}))
        self.assertEqual(self.meter_row(case),original);self.assertEqual(self.snapshot(),health);self.assertEqual(len(peer.requests),1)
        with self.assertRaises(registry.ProductionQualificationUnavailable):terminal_store.settle_terminal()
        self.assertNotIn('Fictional captured elevator access report.',json.dumps(original))
        self.assertEqual(len(bytes.fromhex(original['prompt_hash'][2:])),32)


def load_tests(loader,tests,pattern):
    return unittest.TestSuite([*(composition_tests.CompositionContracts(name) for name in composition_tests.METHODS),
        *(regression.AcceptanceContracts(name) for name in regression.METHODS),*(TerminalContracts(name) for name in METHODS)])
