"""Actual accounting/observation transactions; no late producer authenticity.

Dispatch controls use real capture and loopback. Changed observation values are
explicit typed fixture inputs to the real closed consumer, never an invented
naturally late callback or replacement product function.
"""
from dataclasses import replace
from datetime import datetime,timedelta,timezone
from decimal import Decimal,localcontext
import json
import unittest
from uuid import UUID,uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb
import inference_terminal_contracts as prior
import inference_late_observations as late
import inference_dispatch_composition as composition
import qualification_store as registry
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.understand import spend,pass_basis as basis
from packages.spine.understand.client import WireObservation
from inference_terminal_values import capture_terminal
import inference_terminal_store as terminal_store
from inference_effective_spend_wire import PGRelay,RELAY_PORT

METHODS=(
 'test_terminal_projection_union_and_original_utc_month',
 'test_exact_numeric_cap_latest_prices_and_no_ceiling',
 'test_per_field_supplementation_flags_order_and_no_call',
 'test_observation_atomicity_concurrency_and_real_commit_ack_loss',
 'test_ordinary_observation_guards_and_historical_reconciliation',
 'test_bounded_issue_discovery_and_preterminal_upgrade_history',
 'test_terminal_numeric_price_precision',
)
LEGACY_TENANT=UUID('ee000000-0000-4000-8000-000000000001')


def configure(*,admin_dsn,app_dsn):
    prior.configure(admin_dsn=admin_dsn,app_dsn=app_dsn)


class EffectiveContracts(prior.TerminalContracts):
    def setUp(self):
        super().setUp()
        self.policy_row=self.admin.execute('SELECT value::text,version,ratified_by,ratified_at '
            "FROM spine.send_policy WHERE policy_key='ai_spend_ceiling'").fetchone()
        self.assertIsNotNone(self.policy_row)
        self.addCleanup(self.restore_policy)
        self.set_policy()
        self.assertEqual(self.runner.execute("SELECT relrowsecurity,relforcerowsecurity,"
            "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class WHERE "
            "oid='spine.inference_attempt_observations'::regclass").fetchone(),(True,True,False))
        for privilege in ('INSERT','UPDATE','DELETE','TRUNCATE'):
            self.assertEqual(self.runner.execute('SELECT has_table_privilege(current_user,%s,%s)',
                ('spine.inference_attempt_observations',privilege)).fetchone(),(False,))

    def restore_policy(self):
        # Restore only disposable mutable policy, never immutable price/history.
        row=self.policy_row
        if self.admin.execute("SELECT 1 FROM spine.send_policy WHERE policy_key='ai_spend_ceiling'").fetchone():
            self.admin.execute("UPDATE spine.send_policy SET value=%s::jsonb,ratified_by=%s,ratified_at=%s "
                "WHERE policy_key='ai_spend_ceiling'",(row[0],row[2],row[3]))
        else:self.admin.execute('INSERT INTO spine.send_policy(policy_key,value,version,ratified_by,ratified_at) '
            "VALUES('ai_spend_ceiling',%s::jsonb,%s,%s,%s)",row)

    def set_policy(self,cap='200',incoming='1',outgoing='1'):
        self.admin.execute("UPDATE spine.send_policy SET value=jsonb_build_object('usd_month',%s::numeric,"
            "'usd_per_mtok_in',%s::numeric,'usd_per_mtok_out',%s::numeric) WHERE policy_key='ai_spend_ceiling'",
            (Decimal(cap),Decimal(incoming),Decimal(outgoing)))

    def evidence(self,*,now=None,tenant=None,conn=None):
        tenant=self.tenant if tenant is None else tenant
        return self.owned(conn or self.runner,lambda c:spend.effective_spend(c,tenant_id=tenant,now=now),tenant=tenant)

    def issues(self,*,tenant=None,now=None,after=None,limit=32):
        tenant=self.tenant if tenant is None else tenant
        return self.owned(self.runner,lambda c:spend.accounting_issues(c,tenant_id=tenant,now=now,
            after=after,limit=limit),tenant=tenant)

    def v1_dispatch(self,case,**kwargs):
        # Compatibility value fixture only: a real attempted dispatch suffers
        # an explicit terminal INSERT fault. The rolled-back terminal is then
        # created by the ordinary old SQL entry. No v2 history is rewritten.
        self.admin.execute('INSERT INTO spine.terminal_fixture_faults VALUES(%s,%s,%s)',
            (self.tenant,case['attempt'],'insert'))
        try:
            with self.assertRaises(composition.DispatchUncertain) as caught:
                self.dispatch(case,**kwargs)
            receipt=caught.exception.receipt
            self.assertIsNone(self.meter_row(case));self.assertIsNone(self.terminal(case))
        finally:self.clear_fault(case)
        snapshot=replace(receipt.terminal,observation=None)
        self.owned(self.runner,lambda c:self.terminal_sql(c,snapshot))
        found=self.meter(case);self.assertEqual(found.observer_version,1)
        self.assertIsNone(found.observer())
        self.owned(self.runner,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=snapshot))
        print('V1_COMPAT_FIXTURE '+json.dumps(dict(attempt=str(case['attempt']),
            source='actual old SQL after injected INSERT rollback',producer_lineage=False,
            preupgrade_history=False)),flush=True)
        return replace(receipt,terminal=snapshot,settlement_status='committed')

    def completed(self,*,frames=None):
        if self._testMethodName not in {
                'test_terminal_projection_union_and_original_utc_month',
                'test_per_field_supplementation_flags_order_and_no_call',
                'test_observation_atomicity_concurrency_and_real_commit_ack_loss',
                'test_ordinary_observation_guards_and_historical_reconciliation',
                'test_bounded_issue_discovery_and_preterminal_upgrade_history'}:
            return super().completed(frames=frames)
        case=self.case();peer=self.peer(frames=self.frames() if frames is None else frames)
        receipt=self.v1_dispatch(case);peer.close()
        self.assertIsNotNone(receipt.completion);self.assertEqual(len(peer.requests),1)
        return case,receipt

    def closed_observation(self,receipt,*,identity=None,seen=None,**changes):
        original=receipt.observation
        self.assertIs(type(original),WireObservation)
        # Explicit value-fixture mutation. It is NOT real late transport lineage.
        observation=WireObservation(replace(original.facts,**changes),original.identities)
        return late.capture_late_observation(tenant_id=self.tenant,attempt_id=receipt.attempt_id,
            settlement_id=receipt.settlement_id,run_id=receipt.projection_ids[1],
            observation_id=uuid4() if identity is None else identity,
            observed_at_ms=self.now_ms() if seen is None else seen,observation=observation)

    def append(self,value,*,conn=None):
        return self.owned(conn or self.runner,lambda c:late.record_fictional_observation(c,observation=value))

    def read_observation(self,value,*,conn=None):
        return self.owned(conn or self.runner,lambda c:late.read_fictional_observation(c,
            tenant_id=value.tenant_id,attempt_id=value.attempt_id,settlement_id=value.settlement_id,
            run_id=value.run_id,observation_id=value.observation_id))

    def observation_rows(self,case):
        return self.admin.execute('SELECT to_jsonb(o) FROM spine.inference_attempt_observations o '
            'WHERE tenant_id=%s AND attempt_id=%s ORDER BY observation_id',(self.tenant,case['attempt'])).fetchall()

    def raw_observation(self,c,value,*,facts=None,**changes):
        fence.enter_security_admission(c,tenant_id=self.tenant)
        return c.execute('SELECT spine.store_fictional_attempt_observation(%s,%s,%s,%s,%s,%s,%s)',
            (changes.get('tenant_id',value.tenant_id),changes.get('attempt_id',value.attempt_id),
             changes.get('settlement_id',value.settlement_id),changes.get('run_id',value.run_id),
             changes.get('observation_id',value.observation_id),changes.get('observed_at_ms',value.observed_at_ms),
             Jsonb(value.wire() if facts is None else facts))).fetchone()

    def legacy_run(self,*,when,incoming,outgoing,model='fictional-unpriced-legacy',provider=None):
        identity=uuid4();card=self.new_card()
        def work(c):
            fence.enter_source_write(c,tenant_id=self.tenant)
            c.execute('INSERT INTO spine.ai_runs(run_id,tenant_id,card_id,step,model_id,model_version,'
                'prompt_hash,input_refs,source_refs,output,tokens_in,tokens_out,provider,created_at) '
                "VALUES(%s,%s,%s,'u1',%s,'fictional-v1',decode(repeat('a',64),'hex'),'[]','[]',"
                "'{\"abstained\":true,\"cause\":\"transport_error\"}',%s,%s,%s,%s)",
                (identity,self.tenant,card,model,incoming,outgoing,provider,when))
        self.owned(self.runner,work)
        return identity

    def price(self,model,incoming,outgoing,*,authority='FOUNDER_RATIFIED',date='2300-01-01'):
        return self.admin.execute('INSERT INTO spine.ai_model_prices(provider,model_id,usd_per_mtok_in,'
            'usd_per_mtok_cached_in,usd_per_mtok_out,authority,cite,ratified_at) '
            "VALUES('anthropic',%s,%s::numeric,0,%s::numeric,%s,%s,%s) RETURNING price_id",
            (model,incoming,outgoing,authority,'FIXTURE 2026-09-20' if authority=='FOUNDER_RATIFIED' else None,date)).fetchone()[0]

    def test_terminal_projection_union_and_original_utc_month(self):
        case,receipt=self.completed();logical=self.meter(case).logical_run_at
        initial=self.evidence(now=logical)
        self.assertEqual((initial.status,initial.terminal_count,initial.legacy_run_count,
            initial.known_subtotal_usd),('resolved',1,0,Decimal('0.000022')))
        self.record(receipt,self.ids());self.assertEqual(self.evidence(now=logical),initial)
        start=initial.month_start;end=initial.month_end
        # Explicit legacy timestamps at both sides of the real UTC window.
        self.legacy_run(when=start,incoming=100,outgoing=0)
        self.legacy_run(when=end-timedelta(microseconds=1),incoming=200,outgoing=None)
        self.legacy_run(when=start-timedelta(microseconds=1),incoming=400,outgoing=0)
        self.legacy_run(when=end,incoming=800,outgoing=0)
        self.legacy_run(when=logical,incoming=None,outgoing=None)
        value=self.evidence(now=logical)
        self.assertEqual((value.terminal_count,value.legacy_run_count,value.known_subtotal_usd),(1,3,Decimal('0.000322')))
        self.assertEqual(self.evidence(now=logical.astimezone(timezone(timedelta(hours=14)))),value)
        # A supplied observation time in the next month is a fixture input, not
        # an elapsed-month claim. Charge attribution remains the actual terminal.
        observation=self.closed_observation(receipt,seen=int((end+timedelta(days=1)).timestamp()*1000))
        self.append(observation);self.assertEqual(self.evidence(now=logical),value)
        after=self.evidence(now=end);self.assertEqual((after.terminal_count,after.legacy_run_count,
            after.known_subtotal_usd),(0,1,Decimal('0.000800')))
        before=self.evidence(now=start-timedelta(microseconds=1));self.assertEqual((before.terminal_count,
            before.legacy_run_count,before.known_subtotal_usd),(0,1,Decimal('0.000400')))
        for naive in (datetime(2026,1,1),):
            with self.assertRaises(ValueError):self.evidence(now=naive)
        # Same requested tenant under a privileged read does not include others.
        foreign=self.evidence(tenant=uuid4(),now=logical,conn=self.admin)
        self.assertEqual((foreign.terminal_count,foreign.legacy_run_count,foreign.known_subtotal_usd),(0,0,Decimal(0)))
        print('EFFECTIVE_MONTH '+json.dumps(dict(logical=logical.isoformat(),start=start.isoformat(),end=end.isoformat(),
            arrival_time_is_explicit_fixture=True,elapsed_month_claim=False)),flush=True)

    def test_exact_numeric_cap_latest_prices_and_no_ceiling(self):
        case,receipt=self.completed();model=self.configs['u1']['manifest'].requested_model_id
        self.price(model,'3','15');self.assertEqual(self.evidence().known_subtotal_usd,Decimal('0.000126'))
        first=self.price(model,'2','4');second=self.price(model,'5','7')
        self.assertGreater(second,first);self.price(model,'999','999',authority='SEED',date='2400-01-01')
        self.assertEqual(self.evidence().known_subtotal_usd,Decimal('0.000120'))
        huge=2**63-1
        self.legacy_run(when=self.meter(case).logical_run_at,incoming=huge,outgoing=huge)
        exact=Decimal(huge)*2/Decimal(1000000)+Decimal('0.000120')
        self.assertEqual(self.evidence().known_subtotal_usd,exact)
        with localcontext() as decimal_context:
            decimal_context.prec=80
            for delta,expected in ((Decimal('0.00000000000000000001'),False),(Decimal(0),True),
                                   (Decimal('-0.00000000000000000001'),True)):
                self.set_policy(str(exact+delta))
                self.assertIs(self.owned(self.runner,lambda c:spend.spend_ceiling_reached(c,tenant_id=self.tenant)),expected)
        self.price(model,'NaN','7',date='2500-01-01')
        zero_model='fictional-zero-'+uuid4().hex
        self.price(zero_model,'Infinity','NaN')
        self.legacy_run(when=self.meter(case).logical_run_at,incoming=0,outgoing=0,
            model=zero_model,provider='anthropic')
        unavailable=self.evidence();self.assertEqual((unavailable.status,unavailable.pricing_unavailable_count),('unavailable',1))
        with self.assertRaises(spend.AccountingUnavailable) as caught:
            self.owned(self.runner,lambda c:spend.spend_this_month_usd(c,tenant_id=self.tenant))
        self.assertIn('nonfinite_price',caught.exception.reasons)
        policy=self.admin.execute("SELECT value::text,version,ratified_by,ratified_at FROM spine.send_policy WHERE policy_key='ai_spend_ceiling'").fetchone()
        self.admin.execute("DELETE FROM spine.send_policy WHERE policy_key='ai_spend_ceiling'")
        try:
            none=self.evidence();self.assertEqual((none.status,none.ceiling_usd,none.known_subtotal_usd,
                none.terminal_count,none.legacy_run_count),('no_ceiling',None,None,1,2))
            self.assertEqual(self.owned(self.runner,lambda c:spend.spend_this_month_usd(c,tenant_id=self.tenant)),0.0)
            self.assertIs(self.owned(self.runner,lambda c:spend.spend_ceiling_reached(c,tenant_id=self.tenant)),False)
        finally:self.admin.execute('INSERT INTO spine.send_policy(policy_key,value,version,ratified_by,ratified_at) '
            "VALUES('ai_spend_ceiling',%s::jsonb,%s,%s,%s)",policy)
        print('EFFECTIVE_DECIMAL '+json.dumps(dict(subtotal=str(exact),comparison='numeric Decimal',
            legacy_int64_sum_exceeds_int64=True)),flush=True)

    def test_terminal_numeric_price_precision(self):
        # Real loopback cumulative int64 usage, priced with finite fractional
        # rates. This covers the terminal branch separately from legacy runs.
        huge=2**63-1
        frames=self.frames()
        frames[0]['message']['usage']['input_tokens']=huge
        frames[2]['usage']['output_tokens']=huge-1
        case,receipt=self.completed(frames=frames)
        model=self.configs['u1']['manifest'].requested_model_id
        incoming=Decimal('0.1234567890123456789')
        outgoing=Decimal('7.0000000000000000001')
        self.price(model,str(incoming),str(outgoing))
        with localcontext() as ctx:
            ctx.prec=80
            exact=(Decimal(huge)*incoming+Decimal(huge-1)*outgoing)/Decimal(1000000)
            evidence=self.evidence(now=self.meter(case).logical_run_at)
            self.assertEqual((evidence.status,evidence.terminal_count,evidence.legacy_run_count),('resolved',1,0))
            self.assertEqual(evidence.known_subtotal_usd,exact)
            # The old division rounds before multiplication; the actual DB
            # control must differ, rather than relying on a copied SQL string.
            old_quotient=self.admin.execute('SELECT %s::numeric/1e6',(huge,)).fetchone()[0]
            self.assertNotEqual(old_quotient,Decimal(huge)/Decimal(1000000))
            for delta,reached in ((Decimal('1e-25'),False),(Decimal(0),True),(Decimal('-1e-25'),True)):
                self.set_policy(str(exact+delta))
                self.assertIs(self.owned(self.runner,lambda c:spend.spend_ceiling_reached(c,tenant_id=self.tenant)),reached)
            self.record(receipt,self.ids())
            self.assertEqual(self.evidence().known_subtotal_usd,exact)
        print('TERMINAL_EXACT_NUMERIC '+json.dumps(dict(actual_subtotal=str(evidence.known_subtotal_usd),
            exact=str(exact),old_numeric_quotient=str(old_quotient),counts=[huge,huge-1])),flush=True)

    def test_per_field_supplementation_flags_order_and_no_call(self):
        self.routes['u1']=self.route('u1','moonshot');self.publish('u1');model=self.configs['u1']['manifest'].requested_model_id
        frames=[dict(model=model,choices=[dict(delta=dict(content=json.dumps(self.answer())))]),'[DONE]']
        case,receipt=self.completed(frames=frames);original=self.meter_row(case);health=self.snapshot('moonshot')
        estimate=self.evidence();self.assertEqual(estimate.estimated_terminal_count,1)
        incoming=self.closed_observation(receipt,tokens_in=0,tokens_out=None)
        self.append(incoming);one=self.evidence();m=self.meter(case).metering()
        self.assertEqual(one.known_subtotal_usd,Decimal(m['tokens_out'])/1000000)
        self.assertEqual(one.estimated_terminal_count,1)
        outgoing=self.closed_observation(receipt,tokens_in=None,tokens_out=11)
        self.append(outgoing);self.append(self.closed_observation(receipt,tokens_in=0,tokens_out=11))
        final=self.evidence();self.assertEqual((final.status,final.known_subtotal_usd,final.estimated_terminal_count),
            ('resolved',Decimal('0.000011'),0))
        self.append(self.closed_observation(receipt,tokens_in=0,tokens_out=12))
        unknown=self.evidence();self.assertEqual((unknown.status,unknown.conflicting_terminal_count,
            unknown.known_subtotal_usd),('unavailable',1,Decimal(0)))
        item=self.issues().issues[0];self.assertEqual(dict(item.field_sources)['tokens_out'],'ordering_unavailable')
        self.assertEqual(self.meter_row(case),original);self.assertEqual(self.snapshot('moonshot'),health)
        # Real frame order: valid cumulative count followed by invalid/overflow.
        case2,receipt2=self.completed(frames=[dict(model=model,choices=[dict(delta=dict(content=json.dumps(self.answer())))]),
            dict(choices=[],usage=dict(prompt_tokens=17,completion_tokens=5)),
            dict(choices=[],usage=dict(prompt_tokens=True,completion_tokens=2**63)),'[DONE]'])
        self.assertEqual((receipt2.observation.facts.tokens_in,receipt2.observation.facts.tokens_out),(17,5))
        self.append(self.closed_observation(receipt2));flagged=self.evidence()
        self.assertEqual(flagged.flagged_late_field_count,2)
        self.assertEqual(flagged.known_subtotal_usd,Decimal('0.000022'))
        # Real pre-call boundary, not reported zero: late remote input conflicts.
        case3=self.case();self.open_fixture('moonshot');peer=self.peer(frames=self.frames());relay=self.relay(case3,drop_phase='before_connect')
        receipt3=self.v1_dispatch(case3,relay=relay);relay.close();peer.close()
        self.assertFalse(receipt3.facts.transport_started);self.assertEqual(peer.accepts,0)
        self.assertEqual(self.meter(case3).metering()['status'],'not_called')
        before=self.evidence()
        # Deliberately contradictory closed fixture data, based on a real wire
        # observation but associated here as a value-boundary negative. This is
        # not a claim that the no-call coordinator observed network activity.
        contradiction=late.capture_late_observation(tenant_id=self.tenant,attempt_id=case3['attempt'],
            settlement_id=receipt3.settlement_id,run_id=receipt3.projection_ids[1],observation_id=uuid4(),
            observed_at_ms=self.now_ms(),observation=WireObservation(receipt2.observation.facts,receipt2.observation.identities))
        self.append(contradiction)
        after=self.evidence();self.assertEqual(after.conflicting_terminal_count,before.conflicting_terminal_count+1)
        statuses={x.attempt_id:dict(x.field_sources) for x in self.issues().issues}
        self.assertEqual(statuses[case3['attempt']],dict(tokens_in='contradictory_no_transport',tokens_out='contradictory_no_transport'))
        # Actual wire/failure facts and actual capture/store; the missing
        # observation input is deliberately discarded, not a natural crash.
        case4=self.case();self.open_fixture('moonshot')
        frames=[dict(model=model,choices=[dict(delta=dict(content=json.dumps(self.answer())))]),
            *[dict(system_fingerprint='fictional-overflow-'+str(n),choices=[]) for n in range(34)]]
        receipt4,_=self.fail_terminal(case4,frames=frames);self.clear_fault(case4)
        old=receipt4.terminal
        unresolved=capture_terminal(tenant_id=self.tenant,attempt_id=case4['attempt'],settlement_id=old.settlement_id,
            dispatch_id=old.dispatch_id,request_id=old.request_id,acceptance_id=old.acceptance_id,
            run_id=old.run_id,staging_id=old.staging_id,facts=receipt4.facts,prompt=receipt4.completion.prompt,
            observation=None,requested_model_id=model)
        self.owned(self.runner,lambda c:self.terminal_sql(c,unresolved))
        self.assertEqual(self.meter(case4).observer_version,1)
        self.owned(self.runner,lambda c:terminal_store.settle_fictional_terminal(c,snapshot=unresolved))
        health4=self.snapshot('moonshot');before4=self.evidence();self.assertEqual(before4.unresolved_terminal_count,1)
        self.append(self.closed_observation(receipt4,tokens_out=0))
        after4=self.evidence();self.assertEqual(after4.unresolved_terminal_count,0)
        self.assertEqual(self.snapshot('moonshot'),health4)
        self.assertEqual(self.meter(case4).metering()['status'],'unresolved')

    def test_observation_atomicity_concurrency_and_real_commit_ack_loss(self):
        case,receipt=self.completed();value=self.closed_observation(receipt);health=self.snapshot();meter=self.meter_row(case)
        for mode,code in (('insert','PX951'),('commit','PX952')):
            self.admin.execute('INSERT INTO spine.effective_observation_fixture_faults VALUES(%s,%s,%s)',(self.tenant,case['attempt'],mode))
            with self.assertRaises(psycopg.Error) as fault:self.append(value)
            self.assertEqual(fault.exception.sqlstate,code);self.assertEqual(self.observation_rows(case),[])
            self.assertEqual(self.snapshot(),health);self.assertEqual(self.meter_row(case),meter)
            self.admin.execute('DELETE FROM spine.effective_observation_fixture_faults WHERE tenant_id=%s AND attempt_id=%s',
                (self.tenant,case['attempt']))
        with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
            first=late.record_fictional_observation(self.runner,observation=value)
            waiter=self.start(self.runner_dsn,lambda c:self.append(value,conn=c));self.blocked(waiter,self.runner)
            self.assertEqual(self.observation_rows(case),[])
        self.assertEqual(self.finish(waiter),first);self.assertEqual(len(self.observation_rows(case)),1)
        with self.assertRaises(psycopg.Error) as changed:self.append(replace(value,observed_at_ms=value.observed_at_ms+1))
        self.assertEqual(changed.exception.diag.message_primary,'Linked observation retry differs')
        other=self.closed_observation(receipt)
        relay=PGRelay(case['attempt'],drop_phase='observation',observation_ids=(self.tenant,other.settlement_id,other.run_id,other.observation_id))
        self.peers.append(relay)
        conn=self.connect(make_conninfo(self.runner_dsn,port=RELAY_PORT,sslmode='disable',gssencmode='disable'));self.addCleanup(conn.close)
        with self.assertRaises(psycopg.OperationalError):self.append(other,conn=conn)
        self.assertTrue(relay.hit.is_set());self.assertEqual((relay.selected['tag'],relay.selected['ready'],relay.selected['dropped']),('COMMIT','I',True))
        self.assertEqual(tuple(relay.selected[k] for k in ('attempt_id','tenant_id','settlement_id','run_id','observation_id')),
            tuple(str(x) for x in (case['attempt'],self.tenant,other.settlement_id,other.run_id,other.observation_id)))
        saved=self.read_observation(other);self.assertIsNotNone(saved);original=self.observation_rows(case)
        self.assertEqual(self.append(other),saved);self.assertEqual(self.observation_rows(case),original)
        self.assertEqual(self.snapshot(),health);self.assertEqual(self.meter_row(case),meter)
        self.assertEqual(self.counts(case,self.ids()),(0,0,0))
        print('OBSERVATION_ACK_LOSS '+json.dumps(relay.selected),flush=True);relay.close()

    def test_ordinary_observation_guards_and_historical_reconciliation(self):
        case,receipt=self.completed();value=self.closed_observation(receipt);body=value.wire();health=self.snapshot()
        negatives=(dict(protocol='unknown'),dict(protocol='openai_compat'),dict(protocol=None),dict(tokens_in=2**63),
            dict(tokens_out=True),dict(error_code='invented'),dict(cleanup_error_code=None,extra='unbounded'),
            dict(refusal_signals=None),dict(invalid_usage_fields=['tokens_out','tokens_in']),dict(identity_count=33),
            dict(observation_version=1),dict(terminal_seen=None))
        for delta in negatives:
            expected='Linked observation protocol differs' if delta.get('protocol') in ('unknown','openai_compat') else 'Linked observation shape unavailable'
            with self.assertRaises(psycopg.Error) as caught:
                self.owned(self.runner,lambda c:self.raw_observation(c,value,facts={**body,**delta}))
            self.assertEqual(caught.exception.diag.message_primary,expected);self.assertEqual(self.observation_rows(case),[])
        for field in ('settlement_id','run_id'):
            with self.assertRaises(psycopg.Error) as caught:self.owned(self.runner,lambda c:self.raw_observation(c,value,**{field:uuid4()}))
            self.assertEqual(caught.exception.diag.message_primary,'Linked observation terminal identity differs')
        with self.assertRaises(psycopg.Error) as absent:
            self.owned(self.runner,lambda c:self.raw_observation(c,value,observation_id=None))
        self.assertEqual(absent.exception.diag.message_primary,'Linked observation shape unavailable')
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.append(value,conn=self.other)
        stored=self.append(value);self.assertEqual(stored.observation_version,1);original=self.observation_rows(case)
        self.withdraw();self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=case['card'],captured=None))
        self.shred(case['deks'][0][0]);self.assertEqual(self.read_observation(value),stored);self.assertEqual(self.append(value),stored)
        with self.assertRaises(late.ObservationUnavailable):self.read_observation(replace(value,run_id=uuid4()))
        for sql in ('UPDATE spine.inference_attempt_observations SET observed_at_ms=observed_at_ms WHERE tenant_id=%s',
                    'DELETE FROM spine.inference_attempt_observations WHERE tenant_id=%s'):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.owned(self.runner,lambda c:c.execute(sql,(self.tenant,)))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):self.owned(self.runner,lambda c:c.execute('TRUNCATE spine.inference_attempt_observations'))
        foreign=uuid4();self.assertEqual(self.owned(self.runner,lambda c:c.execute('SELECT count(*) FROM spine.inference_attempt_observations '
            'WHERE tenant_id=%s',(self.tenant,)).fetchone(),tenant=foreign),(0,))
        self.assertEqual(self.observation_rows(case),original);self.assertEqual(self.snapshot(),health)
        with self.assertRaises(registry.ProductionQualificationUnavailable):late.record_observation()
        self.assertNotIn(self.configs['u1']['manifest'].requested_model_id,json.dumps(original,default=str))

    def test_bounded_issue_discovery_and_preterminal_upgrade_history(self):
        cases=[]
        for _ in range(3):
            case,receipt=self.completed();self.append(self.closed_observation(receipt,tokens_out=6));cases.append((case,receipt))
        collected=[];cursor=None
        while True:
            page=self.issues(limit=1,after=cursor);collected.extend(page.issues)
            if page.next_after is None:break
            cursor=page.next_after
        self.assertEqual({x.attempt_id for x in collected},{case['attempt'] for case,_ in cases})
        self.assertEqual(len(collected),3)
        for item in collected:self.assertEqual(dict(item.field_sources)['tokens_out'],'ordering_unavailable')
        case,receipt=cases[0]
        ids=self.owned(self.runner,lambda c:late.list_fictional_observation_ids(c,tenant_id=self.tenant,attempt_id=case['attempt'],limit=1))
        self.assertEqual(len(ids),1)
        self.assertEqual(self.owned(self.runner,lambda c:late.list_fictional_observation_ids(c,tenant_id=self.tenant,
            attempt_id=case['attempt'],after_observation_id=ids[0],limit=1)),())
        for invalid in (0,101,True):
            with self.assertRaises(ValueError):self.issues(limit=invalid)
        # Actual saved predecessor rows survived installing terminal+late schema.
        legacy=self.owned(self.runner,lambda c:c.execute('SELECT kind,attempt_id,settlement_id,snapshot '
            'FROM spine.effective_legacy_fixture ORDER BY kind').fetchall(),tenant=LEGACY_TENANT)
        self.assertEqual(len(legacy),4)
        for kind,attempt,settlement,snapshot in legacy:
            current=self.admin.execute('SELECT to_jsonb(s) FROM spine.inference_attempt_settlements s '
                'WHERE tenant_id=%s AND attempt_id=%s',(LEGACY_TENANT,attempt)).fetchone()
            self.assertEqual(None if current is None else current[0],snapshot)
        for when in (datetime(2026,1,15,tzinfo=timezone.utc),datetime(2027,2,15,tzinfo=timezone.utc)):
            old=self.evidence(tenant=LEGACY_TENANT,now=when)
            self.assertEqual((old.status,old.terminal_count,old.unallocated_legacy_count,old.unsettled_attempt_count),
                ('unavailable',0,1,1))
            issue=self.issues(tenant=LEGACY_TENANT,now=when).issues
            self.assertEqual(len(issue),1);self.assertEqual(issue[0].kind,'unallocated_legacy')
            self.assertEqual(issue[0].attempt_id,UUID('ee000000-0000-4000-8000-000000000301'))
            self.assertIsNone(issue[0].logical_run_at);self.assertIsNone(issue[0].run_id)
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.inference_terminal_meters WHERE tenant_id=%s',
            (LEGACY_TENANT,)).fetchone(),(0,))
        # The fourth predecessor settlement has its exact real association/run.
        # It contributes once in the run's actual month and is not unallocated.
        associated=self.admin.execute('SELECT r.created_at,r.tokens_in,r.tokens_out,x.attempt_id '
            'FROM spine.inference_stage_results x JOIN spine.ai_runs r ON r.run_id=x.run_id '
            'WHERE x.tenant_id=%s AND x.attempt_id=%s',
            (LEGACY_TENANT,UUID('ee000000-0000-4000-8000-000000000304'))).fetchone()
        self.assertIsNotNone(associated);self.assertEqual(associated[1:3],(30,10))
        allocated=self.evidence(tenant=LEGACY_TENANT,now=associated[0])
        self.assertEqual((allocated.terminal_count,allocated.legacy_run_count,allocated.unallocated_legacy_count,
            allocated.unsettled_attempt_count,allocated.known_subtotal_usd),(0,1,1,1,Decimal('0.000040')))
        self.assertNotIn(associated[3],{item.attempt_id for item in self.issues(tenant=LEGACY_TENANT,now=associated[0]).issues})
        print('LEGACY_UPGRADE '+json.dumps(dict(actual_preterminal_rows=3,unsettled=1,associated_runs=1,
            input_facts='declared synthetic SQL',provider_call=False,month_unknown=True)),flush=True)


def load_tests(loader,tests,pattern):
    return unittest.TestSuite([*prior.load_tests(loader,tests,pattern),*(EffectiveContracts(name) for name in METHODS)])
