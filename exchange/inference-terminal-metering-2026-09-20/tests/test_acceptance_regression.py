"""Actual fictional accepted U1 mechanics plus exact predecessor regressions.

SQL-negative fixtures assert structural protection, never raw-wire authenticity.
All positive completions come from the real capture/transport/composition path.
"""
from dataclasses import FrozenInstanceError, replace
import json
import hashlib
import time
import unittest
from uuid import UUID, uuid4

import psycopg
from pydantic import ValidationError
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb
import inference_dispatch_composition_contracts as prior
import inference_dispatch_composition as composition
import inference_stage_acceptance as acceptance
import inference_attempt_store as attempts
from inference_stage_completion import (OwnedStageCompletion, CompletionUnavailable,
    identity_projection, metering_projection)
import qualification_store as registry
import qualification_candidates as values
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.store import envelope
from packages.spine.understand import runs, pass_basis as basis
from inference_stage_acceptance_wire import PGRelay, RELAY_PORT

METHODS=(
 'test_owned_completion_precedes_settlement_and_late_recording',
 'test_atomic_actual_positive_and_decline_with_fixed_ids',
 'test_withdrawal_both_orders_expiry_wait_and_source_loss',
 'test_real_sql_faults_and_exact_lost_acceptance_commit_ack',
 'test_ordinary_sql_structural_guards_and_null_negatives',
 'test_tagged_event_birth_mutation_cleanup_and_retained_identity',
 'test_historical_identity_is_not_current_use_or_new_completion',
 'test_wire_identity_minimization_and_int64_per_field_usage',
)


def configure(*,admin_dsn,app_dsn):
    prior.configure(admin_dsn=admin_dsn,app_dsn=app_dsn)


class AcceptanceContracts(prior.CompositionContracts):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.runner.execute('SELECT relrowsecurity,relforcerowsecurity,'
            "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class WHERE "
            "oid='spine.inference_stage_results'::regclass").fetchone(),(True,True,False))
        self.assertEqual(self.runner.execute("SELECT has_table_privilege(current_user,'spine.inference_stage_results','INSERT'),"
            "has_table_privilege(current_user,'spine.inference_stage_results','UPDATE'),"
            "has_table_privilege(current_user,'spine.inference_stage_results','DELETE'),"
            "has_table_privilege(current_user,'spine.inference_stage_results','TRUNCATE')").fetchone(),(False,)*4)

    def dispatch(self,case,**changes):
        try:
            receipt=super().dispatch(case,**changes)
        except composition.DispatchUncertain as exc:
            self.result_receipt=exc.receipt
            raise
        self.result_receipt=receipt
        return receipt


    def ids(self):
        # New protocol positive IDs were reserved by the actual coordinator.
        # Deliberate wrong/new-ID tests still construct their own uuid4 changes.
        return dict(zip(('acceptance_id','run_id','staging_id'),self.result_receipt.projection_ids))

    def completed(self,*,frames=None,answer=None):
        case=self.case();peer=self.peer(frames=self.frames(answer=answer) if frames is None else frames)
        receipt=self.dispatch(case)
        self.assertIs(type(receipt.completion),OwnedStageCompletion)
        self.assertEqual(receipt.settlement_status,'committed')
        self.assertEqual(len(peer.requests),1)
        peer.close()
        return case,receipt

    def record(self,receipt,ids,*,conn=None):
        return self.owned(conn or self.runner,lambda c:acceptance.record_fictional_stage_result(
            c,completion=receipt.completion,**ids))

    def read(self,case,ids,*,conn=None):
        return self.owned(conn or self.runner,lambda c:acceptance.read_fictional_stage_result(c,
            tenant_id=self.tenant,attempt_id=case['attempt'],**ids))

    def current(self,case,ids):
        return self.owned(self.runner,lambda c:acceptance.require_current_fictional_results(c,
            pass_handle=case['handle'],run_refs={'u1':ids['run_id']}))

    def counts(self,case,ids):
        return tuple(self.admin.execute('SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s AND '+column+'=%s',
            (self.tenant,identity)).fetchone()[0] for table,column,identity in (
                ('ai_runs','run_id',ids['run_id']),('event_staging','staging_id',ids['staging_id']),
                ('inference_stage_results','attempt_id',case['attempt'])))

    def stored(self,case,ids):
        return tuple(self.admin.execute('SELECT to_jsonb(t) FROM spine.'+table+' t WHERE tenant_id=%s AND '+column+'=%s',
            (self.tenant,identity)).fetchone()[0] for table,column,identity in (
                ('ai_runs','run_id',ids['run_id']),('event_staging','staging_id',ids['staging_id']),
                ('inference_stage_results','attempt_id',case['attempt'])))

    def sql_parts(self,c,receipt,ids,*,model=None,version=None,event_card=...,ident=None,meter=None,actor=None,
                  insert_run=True,insert_event=True):
        """Explicit direct-SQL structural fixture; no claim of wire authentication."""
        done=receipt.completion;manifest=done.manifest
        fence.enter_security_admission(c,tenant_id=self.tenant)
        c.execute('SELECT spine.lock_fictional_attempt(%s,%s,true)',(self.tenant,done.attempt_id))
        ident=identity_projection(done).wire() if ident is None else ident
        meter=metering_projection(done) if meter is None else meter
        parsed=runs.parse_response('u1',done.decode())
        body,withheld=runs._withhold_prose(parsed.model_dump(mode='json'))
        if withheld:body['_prose_withheld']=withheld
        declined=body.get('abstained') is True
        literal='understand.abstained' if declined else 'understand.step_completed'
        model=manifest.requested_model_id if model is None else model
        version=manifest.requested_model_version if version is None else version
        refs=list(done.captured.source_refs)
        if insert_run:
            logical=c.execute('SELECT logical_run_at FROM spine.inference_terminal_meters '
                'WHERE tenant_id=%s AND attempt_id=%s',(self.tenant,done.attempt_id)).fetchone()
            if logical is None:raise AssertionError('This successor fixture requires the actual new-protocol meter.')
            c.execute('INSERT INTO spine.ai_runs(run_id,tenant_id,card_id,step,model_id,model_version,prompt_hash,'
                'input_refs,source_refs,output,confidence,tokens_in,tokens_out,tokens_estimated,latency_ms,'
                'provider,model_served,understanding_pass_id,result_acceptance_id,identity_projection_version,created_at) '
                "VALUES(%s,%s,%s,'u1',%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,NULL,%s,%s,1,%s)",
                (ids['run_id'],self.tenant,done.pass_handle.card_id,model,version,runs.prompt_hash(done.prompt),
                 Jsonb(refs),Jsonb(refs),Jsonb(body),getattr(parsed,'confidence',None),meter['tokens_in'],
                 meter['tokens_out'],meter['tokens_estimated'],meter['latency_ms'],manifest.requested_provider,
                 done.pass_handle.pass_id,ids['acceptance_id'],logical[0]))
        payload=dict(step='u1',ai_run_id=str(ids['run_id']),model=dict(id=model,version=version),
            model_requested=model,model_served=None,_actor=dict(type='ai_run',ref=str(ids['run_id'])),
            identity_projection_version=1,model_observation=ident,result_acceptance_id=str(ids['acceptance_id']))
        if declined:payload['cause']=body['cause']
        if actor is not None:payload['_actor']=actor
        if insert_event:
            c.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload,result_acceptance_id) '
                'VALUES(%s,%s,%s,%s,%s,%s)',(ids['staging_id'],self.tenant,done.pass_handle.card_id if event_card is ... else event_card,
                literal,Jsonb(payload),ids['acceptance_id']))
        return literal,ident,meter

    def sql_associate(self,c,receipt,ids,parts,**changes):
        done=receipt.completion;literal,ident,meter=parts
        return c.execute('SELECT spine.store_fictional_stage_result(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (self.tenant,done.attempt_id,changes.get('settlement_id',done.settlement_id),
             changes.get('dispatch_id',done.dispatch_id),changes.get('request_id',done.request_id),
             ids['acceptance_id'],ids['run_id'],ids['staging_id'],literal,Jsonb(ident),Jsonb(meter))).fetchone()

    def sql_trio(self,c,receipt,ids,**changes):
        return self.sql_associate(c,receipt,ids,self.sql_parts(c,receipt,ids,**changes))

    def test_owned_completion_precedes_settlement_and_late_recording(self):
        case=self.case();peer=self.peer(frames=self.frames())
        relay=PGRelay(case['attempt'],pause_phase='settlement');self.peers.append(relay)
        job=self.launch(lambda:self.dispatch(case,relay=relay,cleanup_timeout_seconds=30.0))
        self.assertTrue(relay.hit.wait(5))
        terminal=self.terminal(case);self.assertIsNotNone(terminal)
        error=self.finished(job,composition.DispatchUncertain,timeout=35)
        receipt=error.receipt;done=receipt.completion
        self.assertIs(type(done),OwnedStageCompletion)
        self.assertLess(done.done_at,done.started_at+done.manifest.scope.settings.hard_timeout_seconds)
        self.assertGreaterEqual(time.monotonic(),done.started_at+done.manifest.scope.settings.hard_timeout_seconds)
        self.assertEqual(done.facts.latency_ms,int((done.done_at-done.started_at)*1000))
        self.assertEqual(terminal[0]['facts'],done.facts.wire())
        original=done.output_bytes
        self.assertIs(type(receipt.output),prior.U1Relevance)
        with self.assertRaises(ValidationError) as frozen:
            receipt.output.rationale='Fictional mutable receipt replacement.'
        self.assertEqual([(e['type'],e['loc']) for e in frozen.exception.errors()],
            [('frozen_instance',('rationale',))])
        alternate_output=receipt.output.model_copy(update={
            'rationale':'Fictional mutable receipt replacement.',
            'campus_relevant':False,'confidence':0.12})
        alternate_receipt=replace(receipt,output=alternate_output)
        self.assertIsNot(alternate_receipt.output,receipt.output)
        self.assertIs(alternate_receipt.completion,done)
        self.assertTrue(receipt.output.campus_relevant)
        self.assertFalse(alternate_receipt.output.campus_relevant)
        self.assertEqual(done.output_bytes,original)
        with self.assertRaises(FrozenInstanceError):done.done_at=time.monotonic()
        relay.release.set();relay.close();peer.close()
        before=self.snapshot();ids=self.ids();result=self.record(alternate_receipt,ids)
        self.assertEqual(self.snapshot(),before);self.assertEqual(result.run_id,ids['run_id'])
        run,event,association=self.stored(case,ids)
        self.assertEqual(run['latency_ms'],done.facts.latency_ms)
        self.assertEqual(run['output']['campus_relevant'],done.decode()['campus_relevant'])
        self.assertEqual(run['output']['confidence'],done.decode()['confidence'])
        self.assertTrue(run['output']['campus_relevant'])
        self.assertNotEqual(run['output']['confidence'],alternate_receipt.output.confidence)
        self.assertNotIn('Fictional mutable receipt replacement.',json.dumps((run,event,association)))
        self.assertEqual(len(peer.requests),1)
        print('ACCEPTANCE_OWNED_CLOCK '+json.dumps(dict(latency_ms=run['latency_ms'],
            original_done_before_deadline=True,recorded_after_deadline=True,settlement_acknowledged=False)),flush=True)

    def test_atomic_actual_positive_and_decline_with_fixed_ids(self):
        for decline in (False,True):
            with self.subTest(decline=decline):
                answer=dict(abstained=True,cause='low_confidence',detail='Fictional uncertainty') if decline else None
                case,receipt=self.completed(answer=answer);ids=self.ids();health=self.snapshot()
                with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                    result=acceptance.record_fictional_stage_result(self.runner,completion=receipt.completion,**ids)
                    self.assertEqual(self.counts(case,ids),(0,0,0))
                    self.assertEqual((result.acceptance_id,result.run_id,result.staging_id),tuple(ids.values()))
                    contender_ids={**ids,'run_id':uuid4()} if decline else ids
                    waiter=self.start(self.runner_dsn,lambda c:self.record(receipt,contender_ids,conn=c))
                    self.blocked(waiter,self.runner)
                concurrent=self.finish(waiter,acceptance.StageAcceptanceUnavailable if decline else None)
                if not decline:self.assertEqual(concurrent,result)
                self.assertEqual(self.counts(case,ids),(1,1,1))
                run,event,row=self.stored(case,ids)
                self.assertEqual((run['result_acceptance_id'],event['result_acceptance_id'],row['acceptance_id']),
                    (str(ids['acceptance_id']),)*3)
                self.assertEqual(row['attempt_id'],str(case['attempt']))
                self.assertEqual(row['settlement_id'],str(receipt.settlement_id))
                self.assertEqual((row['qualification_status'],row['evidence_kind']),('not_assessed','fictional-unverified'))
                self.assertEqual(row['metering'],metering_projection(receipt.completion))
                self.assertEqual(event['literal'],'understand.abstained' if decline else 'understand.step_completed')
                self.assertEqual(self.current(case,ids),(result,))
                self.assertEqual(self.record(receipt,ids),result)
                self.assertEqual(self.stored(case,ids),(run,event,row));self.assertEqual(self.snapshot(),health)

    def test_withdrawal_both_orders_expiry_wait_and_source_loss(self):
        case,receipt=self.completed();ids=self.ids()
        with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
            result=acceptance.record_fictional_stage_result(self.runner,completion=receipt.completion,**ids)
            waiter=self.start(self.issuer_dsn,lambda c:self.withdraw(conn=c))
            self.blocked(waiter,self.runner)
        self.finish(waiter);self.assertEqual(self.read(case,ids),result)
        with self.assertRaises(registry.QualificationUnavailable):self.current(case,ids)
        self.publish('u1')
        case,receipt=self.completed();ids=self.ids();health=self.snapshot()
        with tenancy.tenant_transaction(self.issuer,tenant_id=str(self.tenant)):
            registry.withdraw_fictional_qualification(self.issuer,tenant_id=self.tenant,scope_id=self.scope,
                qualification_id=self.configs['u1']['candidate'].qualification_id,expected_epoch=1,
                reason_evidence=self.artifact('fictional-withdrawal'))
            waiter=self.start(self.runner_dsn,lambda c:self.record(receipt,ids,conn=c))
            self.blocked(waiter,self.issuer)
        self.finish(waiter,acceptance.StageAcceptanceUnavailable)
        self.assertEqual(self.counts(case,ids),(0,0,0));self.assertEqual(self.snapshot(),health)
        self.publish('u1',lifetime_ms=2500)
        case,receipt=self.completed();ids=self.ids();expires=self.configs['u1']['candidate'].expires_at_ms
        self.admin.execute('BEGIN')
        try:
            self.admin.execute('SELECT card_id FROM spine.cards WHERE tenant_id=%s AND card_id=%s FOR UPDATE',
                (self.tenant,case['card']))
            waiter=self.start(self.runner_dsn,lambda c:self.record(receipt,ids,conn=c))
            self.blocked(waiter,self.admin);self.wait_until_ms(expires+50)
        finally:self.admin.execute('ROLLBACK')
        self.finish(waiter,acceptance.StageAcceptanceUnavailable)
        self.assertEqual(self.counts(case,ids),(0,0,0));self.publish('u1')
        case=self.case();peer=self.peer(frames=self.frames());relay=self.relay(case,pause_phase='before_request')
        job=self.launch(lambda:self.dispatch(case,relay=relay));self.assertTrue(relay.hit.wait(5))
        self.shred(case['deks'][0][0]);relay.release.set();receipt=self.finished(job)
        self.assertEqual(receipt.facts.outcome,'completed_valid');self.assertEqual(len(peer.requests),1)
        ids=self.ids();health=self.snapshot()
        with self.assertRaises(acceptance.StageAcceptanceUnavailable):self.record(receipt,ids)
        self.assertEqual(self.counts(case,ids),(0,0,0));self.assertEqual(self.snapshot(),health)
        peer.close();relay.close()
        case,receipt=self.completed();ids=self.ids()
        with self.assertRaisesRegex(psycopg.Error,'Result protection unavailable'):
            with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                acceptance.record_fictional_stage_result(self.runner,completion=receipt.completion,**ids)
                envelope.shred_envelope(self.runner,tenant_id=str(self.tenant),dek_id=str(case['deks'][0][0]))
        self.assertEqual(self.counts(case,ids),(0,0,0))
        self.record(receipt,ids)  # the same-transaction source change rolled back too

    def test_real_sql_faults_and_exact_lost_acceptance_commit_ack(self):
        for mode,code in (('run','PX971'),('event','PX972'),('association','PX973'),('commit','PX974')):
            with self.subTest(mode=mode):
                case,receipt=self.completed();ids=self.ids();health=self.snapshot();terminal=self.terminal(case)
                self.admin.execute('INSERT INTO spine.acceptance_fixture_faults VALUES(%s,%s,%s)',
                    (self.tenant,ids['acceptance_id'],mode))
                with self.assertRaises(psycopg.Error) as caught:
                    self.owned(self.runner,lambda c:self.sql_trio(c,receipt,ids))
                self.assertEqual(caught.exception.sqlstate,code)
                with self.assertRaises((acceptance.StageAcceptanceUnavailable,psycopg.Error)) as actual:
                    self.record(receipt,ids)
                if mode=='commit':self.assertEqual(actual.exception.sqlstate,code)
                else:self.assertEqual(actual.exception.reason,'recording_unconfirmed')
                self.assertEqual(self.counts(case,ids),(0,0,0))
                self.assertEqual(self.terminal(case),terminal);self.assertEqual(self.snapshot(),health)
                self.admin.execute('DELETE FROM spine.acceptance_fixture_faults WHERE tenant_id=%s AND acceptance_id=%s',
                    (self.tenant,ids['acceptance_id']))
                self.record(receipt,ids);self.assertEqual(self.counts(case,ids),(1,1,1))
        case,receipt=self.completed();ids=self.ids();health=self.snapshot()
        relay=PGRelay(case['attempt'],drop_phase='acceptance',acceptance_ids=tuple(ids.values()));self.peers.append(relay)
        conn=self.connect(make_conninfo(self.runner_dsn,port=RELAY_PORT,sslmode='disable',gssencmode='disable'))
        self.addCleanup(conn.close)
        with self.assertRaises(psycopg.OperationalError):self.record(receipt,ids,conn=conn)
        self.assertTrue(relay.hit.is_set());self.assertEqual(relay.selected['tag'],'COMMIT')
        self.assertEqual(relay.selected['ready'],'I');self.assertTrue(relay.selected['dropped'])
        self.assertEqual(tuple(relay.selected[k] for k in ('acceptance_id','run_id','staging_id')),tuple(map(str,ids.values())))
        self.assertEqual(self.counts(case,ids),(1,1,1))
        original=self.stored(case,ids);result=self.read(case,ids)
        self.assertEqual(self.record(receipt,ids),result)
        self.assertEqual(self.stored(case,ids),original);self.assertEqual(self.snapshot(),health)
        with self.assertRaises(acceptance.StageAcceptanceUnavailable):self.record(receipt,{**ids,'run_id':uuid4()})
        print('ACCEPTANCE_ACK_LOSS '+json.dumps(relay.selected),flush=True)

    def test_ordinary_sql_structural_guards_and_null_negatives(self):
        case,receipt=self.completed();ids=self.ids();health=self.snapshot()
        other_card=self.new_card();base_ident=identity_projection(receipt.completion).wire()
        base_meter=metering_projection(receipt.completion)
        negatives=(
            ({'ident':{**base_ident,'raw_identity':None}},'Fictional result identity observations are insufficient'),
            ({'ident':{**base_ident,'model_echo_present':None}},'Fictional result identity observations are insufficient'),
            ({'meter':{**base_meter,'tokens_in_source':None,'tokens_estimated':True}},'Result metering rewrites the observed counterpart'),
            ({'meter':{**base_meter,'tokens_out_source':None,'tokens_estimated':True}},'Result metering rewrites the observed counterpart'),
            ({'model':'fictional-wrong-request'},'Result run differs'),
            ({'version':'fictional-wrong-version'},'Result run differs'),
            ({'event_card':other_card},'Result event differs'),
            ({'event_card':None},'Result event differs'),
            ({'actor':{'type':'system_job','ref':'fictional-wrong-actor'}},'Result event differs'),
        )
        for changes,message in negatives:
            with self.subTest(changes=tuple(changes)):
                with self.assertRaises(psycopg.Error) as caught:
                    self.owned(self.runner,lambda c:self.sql_trio(c,receipt,ids,**changes))
                self.assertEqual(caught.exception.diag.message_primary,message)
                self.assertEqual(self.counts(case,ids),(0,0,0))
        for key in ('settlement_id','dispatch_id','request_id'):
            with self.assertRaises(psycopg.Error) as caught:
                self.owned(self.runner,lambda c:self.sql_associate(c,receipt,ids,
                    self.sql_parts(c,receipt,ids),**{key:uuid4()}))
            self.assertEqual(caught.exception.diag.message_primary,
                'Result lacks a usable observed settlement' if key=='settlement_id' else 'Result lacks its original dispatch')
            self.assertEqual(self.counts(case,ids),(0,0,0))
        for insert_run,insert_event in ((True,False),(False,True),(True,True)):
            with self.subTest(unassociated=(insert_run,insert_event)):
                with self.assertRaises(psycopg.Error) as caught:
                    self.owned(self.runner,lambda c:self.sql_parts(c,receipt,ids,
                        insert_run=insert_run,insert_event=insert_event))
                if caught.exception.sqlstate=='23503':
                    self.assertIn(caught.exception.diag.constraint_name,
                        ('inference_result_run_association','inference_result_event_association'))
                else:
                    self.assertEqual(caught.exception.diag.message_primary,'Result member has no reciprocal association')
                self.assertEqual(self.counts(case,ids),(0,0,0))
        for kind,message in (('run','Result run reverse membership differs'),
                             ('event','Result event reverse membership differs')):
            with self.subTest(extra_same_birth_member=kind):
                extra={**ids,('run_id' if kind=='run' else 'staging_id'):uuid4()}
                with self.assertRaises(psycopg.Error) as caught:
                    with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                        self.sql_trio(self.runner,receipt,ids)
                        self.sql_parts(self.runner,receipt,extra,
                            insert_run=kind=='run',insert_event=kind=='event')
                self.assertEqual(caught.exception.diag.message_primary,message)
                self.assertEqual(self.counts(case,ids),(0,0,0))
                table,column=('ai_runs','run_id') if kind=='run' else ('event_staging','staging_id')
                self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.'+table+
                    ' WHERE tenant_id=%s AND '+column+'=%s',(self.tenant,extra[column])).fetchone(),(0,))
                self.assertEqual(self.snapshot(),health)
        with self.assertRaises(acceptance.StageAcceptanceUnavailable):self.record(receipt,ids,conn=self.other)
        with self.assertRaises(acceptance.StageAcceptanceUnavailable):self.record(receipt,ids,conn=self.app)
        with self.assertRaises(acceptance.StageAcceptanceUnavailable):
            with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                fence.enter_source_write(self.runner,tenant_id=self.tenant)
                acceptance.record_fictional_stage_result(self.runner,completion=receipt.completion,**ids)
        self.assertEqual(self.counts(case,ids),(0,0,0))
        with self.assertRaises(registry.ProductionQualificationUnavailable):acceptance.record_stage_result()
        self.owned(self.runner,lambda c:self.sql_trio(c,receipt,ids))  # structurally coherent ordinary SQL control
        self.assertEqual(self.counts(case,ids),(1,1,1));self.assertEqual(self.snapshot(),health)
        for sql in ('DELETE FROM spine.inference_stage_results WHERE tenant_id=%s',
                    'UPDATE spine.inference_stage_results SET evidence_kind=evidence_kind WHERE tenant_id=%s'):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.owned(self.runner,lambda c,sql=sql:c.execute(sql,(self.tenant,)))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.owned(self.runner,lambda c:c.execute('TRUNCATE spine.inference_stage_results'))
        foreign=uuid4()
        self.assertEqual(self.owned(self.runner,lambda c:c.execute('SELECT count(*) FROM spine.inference_stage_results '
            'WHERE tenant_id=%s',(self.tenant,)).fetchone(),tenant=foreign),(0,))

    def test_tagged_event_birth_mutation_cleanup_and_retained_identity(self):
        case,receipt=self.completed();ids=self.ids()
        with self.assertRaises(psycopg.Error) as caught:
            with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                self.sql_parts(self.runner,receipt,ids)
                self.runner.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s',
                    (self.tenant,ids['staging_id']))
        self.assertEqual(caught.exception.diag.message_primary,'Result event must survive its assembly owner')
        self.assertEqual(self.counts(case,ids),(0,0,0))
        for savepoint in (False,True):
            with self.subTest(savepoint=savepoint):
                with self.assertRaises(psycopg.Error) as caught:
                    with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                        if savepoint:
                            with self.runner.transaction():
                                acceptance.record_fictional_stage_result(self.runner,completion=receipt.completion,**ids)
                        else:acceptance.record_fictional_stage_result(self.runner,completion=receipt.completion,**ids)
                        self.runner.execute('SET CONSTRAINTS ALL IMMEDIATE')
                        self.runner.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s',
                            (self.tenant,ids['staging_id']))
                self.assertEqual(caught.exception.diag.message_primary,'Result event must survive its assembly owner')
                self.assertEqual(self.counts(case,ids),(0,0,0))
        result=self.record(receipt,ids);original=self.stored(case,ids)
        for sql,args in (
            ('UPDATE spine.event_staging SET payload=payload||%s WHERE tenant_id=%s AND staging_id=%s',
                (Jsonb({'fictional':'tamper'}),self.tenant,ids['staging_id'])),
            ('UPDATE spine.event_staging SET result_acceptance_id=%s WHERE tenant_id=%s AND staging_id=%s',
                (uuid4(),self.tenant,ids['staging_id']))):
            with self.assertRaises(psycopg.Error) as caught:self.owned(self.runner,lambda c:c.execute(sql,args))
            self.assertIn(caught.exception.diag.message_primary,('Result event source cannot change',
                'Result association cannot attach to historical members'))
        self.owned(self.runner,lambda c:c.execute('UPDATE spine.event_staging SET folded=true '
            'WHERE tenant_id=%s AND staging_id=%s',(self.tenant,ids['staging_id'])))
        self.assertEqual(self.owned(self.runner,lambda c:c.execute('DELETE FROM spine.event_staging '
            'WHERE tenant_id=%s AND staging_id=%s',(self.tenant,ids['staging_id'])).rowcount),1)
        self.assertEqual(self.counts(case,ids),(1,0,1));self.assertEqual(self.read(case,ids),result)
        self.assertEqual(self.record(receipt,ids),result);self.assertEqual(self.current(case,ids),(result,))
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.runner,lambda c:c.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                'VALUES(%s,%s,%s,%s,%s)',(ids['staging_id'],self.tenant,case['card'],original[1]['literal'],Jsonb(original[1]['payload']))))
        self.assertEqual(caught.exception.diag.message_primary,'A retained result staging identity cannot be reused')
        with self.assertRaises(psycopg.Error) as caught:
            with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                fence.enter_security_admission(self.runner,tenant_id=self.tenant)
                self.runner.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload,result_acceptance_id) '
                    'VALUES(%s,%s,%s,%s,%s,%s)',(ids['staging_id'],self.tenant,case['card'],original[1]['literal'],
                     Jsonb(original[1]['payload']),ids['acceptance_id']))
        self.assertEqual(caught.exception.diag.message_primary,'Result members require the same assembly owner')
        with self.assertRaises(psycopg.Error) as caught:
            with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                moving=uuid4()
                self.runner.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                    'VALUES(%s,%s,%s,%s,%s)',(moving,self.tenant,case['card'],original[1]['literal'],Jsonb(original[1]['payload'])))
                self.runner.execute('UPDATE spine.event_staging SET staging_id=%s WHERE tenant_id=%s AND staging_id=%s',
                    (ids['staging_id'],self.tenant,moving))
        self.assertEqual(caught.exception.diag.message_primary,'A retained result staging identity cannot be reused')
        self.assertEqual(self.counts(case,ids),(1,0,1))

    def test_historical_identity_is_not_current_use_or_new_completion(self):
        case,receipt=self.completed();ids=self.ids();result=self.record(receipt,ids);original=self.stored(case,ids)
        legacy=self.prior_u1(case)
        with self.assertRaises(CompletionUnavailable):self.current(case,{**ids,'run_id':legacy})
        for key in ids:
            with self.assertRaises(CompletionUnavailable):self.read(case,{**ids,key:uuid4()})
        self.edit_and_grow(case)
        self.assertEqual(self.current(case,ids),(result,))
        self.withdraw();self.assertEqual(self.read(case,ids),result);self.assertEqual(self.record(receipt,ids),result)
        with self.assertRaises(registry.QualificationUnavailable):self.current(case,ids)
        old=self.configs['u1']
        epoch=self.owned(self.issuer,lambda c:registry.publish_fictional_qualification(c,tenant_id=self.tenant,
            scope_id=self.scope,configuration_id=old['configuration'],candidate=old['candidate'],
            signature=values.UnverifiedSignature('fictional-unverified','fictional-key',b'not-a-signature'),
            verifier_evidence=self.artifact('fictional-verifier'),expected_epoch=2))
        self.assertEqual(epoch,3)  # same immutable candidate/manifest, new authority epoch: a real ABA
        with self.assertRaises(attempts.AttemptUnavailable):self.current(case,ids)
        self.assertEqual(self.read(case,ids),result)
        self.publish('u1')
        with self.assertRaises(attempts.AttemptUnavailable):self.current(case,ids)
        self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=case['card'],captured=None))
        self.assertEqual(self.read(case,ids),result);self.assertEqual(self.record(receipt,ids),result)
        self.assertEqual(self.stored(case,ids),original)
        with self.assertRaises(acceptance.StageAcceptanceUnavailable):
            self.record(replace(receipt,completion=replace(receipt.completion,request_id=uuid4())),ids)
        case2,receipt2=self.completed();ids2=self.ids();self.edit_and_grow(case2);self.record(receipt2,ids2)
        with self.assertRaises(CompletionUnavailable):self.current(case,{**ids,'run_id':ids2['run_id']})

    def test_wire_identity_minimization_and_int64_per_field_usage(self):
        sentinel='FICTIONAL_RAW_FINGERPRINT_MUST_NOT_PERSIST'
        self.routes['u1']=self.route('u1','moonshot');self.publish('u1')
        model=self.configs['u1']['manifest'].requested_model_id
        for incoming,outgoing in ((2**31-1,2**31),(2**63-1,0),(0,2**63-1),(None,0),(0,None),(None,None)):
            with self.subTest(incoming=incoming,outgoing=outgoing):
                text=json.dumps(self.answer());usage={}
                if incoming is not None:usage['prompt_tokens']=incoming
                if outgoing is not None:usage['completion_tokens']=outgoing
                frames=[dict(model=model,system_fingerprint=sentinel,choices=[dict(delta=dict(content=text))]),
                    dict(model=model,choices=[]),dict(choices=[],usage=usage),'[DONE]']
                case,receipt=self.completed(frames=frames);ids=self.ids();self.record(receipt,ids)
                run,event,row=self.stored(case,ids);meter=row['metering'];done=receipt.completion
                self.assertEqual(meter['tokens_in'],incoming if incoming is not None else
                    max(1,(len(done.prompt.system)+len(done.prompt.user))//4))
                self.assertEqual(meter['tokens_out'],outgoing if outgoing is not None else len(text)//4)
                self.assertEqual((meter['tokens_in_source'],meter['tokens_out_source']),
                    ('estimated' if incoming is None else 'reported','estimated' if outgoing is None else 'reported'))
                self.assertEqual(run['tokens_estimated'],incoming is None or outgoing is None)
                self.assertEqual((run['tokens_in'],run['tokens_out']),(meter['tokens_in'],meter['tokens_out']))
                self.assertEqual((run['model_served'],run['identity_projection_version']),(None,1))
                self.assertEqual(row['identity_observation']['raw_identity'],'omitted')
                self.assertTrue(row['identity_observation']['fingerprint_echo_present'])
                self.assertNotIn(sentinel,json.dumps((run,event,row)))
                self.assertNotIn(hashlib.sha256(sentinel.encode()).hexdigest(),json.dumps((run,event,row)))
        for invalid in (True,-1,2**63):
            frames=[dict(model=model,choices=[dict(delta=dict(content=json.dumps(self.answer())))]),
                dict(choices=[],usage=dict(prompt_tokens=invalid,completion_tokens=0)),'[DONE]']
            case,receipt=self.completed(frames=frames);ids=self.ids()
            self.assertIsNone(receipt.facts.tokens_in);self.assertEqual(receipt.facts.tokens_out,0)
            facts=receipt.observation.facts
            self.assertIn('tokens_in',facts.overflow_usage_fields if invalid==2**63 else facts.invalid_usage_fields)
            self.record(receipt,ids);run,event,row=self.stored(case,ids)
            self.assertEqual(row['metering']['tokens_in_source'],'estimated')
            self.assertEqual(row['metering']['tokens_out_source'],'reported')
            self.assertEqual(run['tokens_out'],0)
        for mode in ('missing','conflict','malformed','overflow','overflow_after_usage','refusal'):
            with self.subTest(identity=mode):
                frames=self.frames(refusal=mode=='refusal')
                if mode=='missing':frames[0].pop('model')
                elif mode=='conflict':frames.insert(1,dict(model='fictional-conflicting-echo',choices=[]))
                elif mode=='malformed':frames.insert(1,dict(model={'not':'a string'},choices=[]))
                elif mode in ('overflow','overflow_after_usage'):
                    # Original schedule stops before usage; the second proves that
                    # an already observed reported counterpart survives that stop.
                    index=1 if mode=='overflow' else 2
                    frames[index:index]=[dict(system_fingerprint='fictional-fingerprint-'+str(n),choices=[]) for n in range(34)]
                case,receipt=self.completed(frames=frames);ids=self.ids();health=self.snapshot()
                with self.assertRaises(acceptance.StageAcceptanceUnavailable):self.record(receipt,ids)
                self.assertEqual(self.counts(case,ids),(0,0,0));self.assertEqual(self.snapshot(),health)
                if mode in ('overflow','overflow_after_usage'):
                    facts=receipt.observation.facts
                    expected=(None,None) if mode=='overflow' else (17,5)
                    sources=('unknown','unknown') if mode=='overflow' else ('reported','reported')
                    self.assertEqual((receipt.facts.tokens_in,receipt.facts.tokens_out),expected)
                    self.assertEqual((receipt.facts.tokens_in_source,receipt.facts.tokens_out_source),sources)
                    self.assertEqual((facts.tokens_in,facts.tokens_out),expected)
                    self.assertTrue(facts.identity_overflow)
                    self.assertEqual(facts.identity_count,32)
                    self.assertEqual(facts.exit_code,'observation_limit')
                    self.assertEqual(receipt.facts.error_code,'identity_limit')
                    self.assertEqual(receipt.facts.outcome,'transport_error')
                    self.assertFalse(facts.terminal_seen)
                    self.assertFalse(receipt.facts.terminal_seen)
                    print('ACCEPTANCE_IDENTITY_LIMIT '+json.dumps(dict(schedule=mode,
                        tokens_in=receipt.facts.tokens_in,tokens_out=receipt.facts.tokens_out,
                        tokens_in_source=receipt.facts.tokens_in_source,tokens_out_source=receipt.facts.tokens_out_source,
                        identity_count=facts.identity_count,terminal_seen=facts.terminal_seen)),flush=True)
                else:self.assertEqual((receipt.facts.tokens_in,receipt.facts.tokens_out),(17,5))
        columns=self.admin.execute("SELECT attname,format_type(atttypid,atttypmod) FROM pg_attribute "
            "WHERE attrelid='spine.ai_runs'::regclass AND attname=ANY(%s) ORDER BY attname",
            (['tokens_in','tokens_out','latency_ms'],)).fetchall()
        self.assertEqual(columns,[('latency_ms','bigint'),('tokens_in','bigint'),('tokens_out','bigint')])


def load_tests(loader,tests,pattern):
    # Original regression method implementations and IDs are retained verbatim.
    return unittest.TestSuite([*(prior.CompositionContracts(name) for name in prior.METHODS),
        *(AcceptanceContracts(name) for name in METHODS)])
