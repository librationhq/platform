"""Fictional real-DB attempt/owned-health mechanics; no dispatch or trust claim.

Whole qualified fixture helpers are reused; load_tests selects only this suite.
The one lease schedule uses the real 120-second database clock, never a fake.
"""
from dataclasses import replace
import json
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb
import pass_input_contracts as capture_fixture
import pass_basis_contracts as pass_fixture
import qualification_candidates as values
import qualification_store as qualifications
import inference_attempt_store as attempts
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.understand import pass_basis as basis, runs

METHODS = (
    'test_actual_current_admission_identity_dependencies_and_absence',
    'test_both_withdrawal_orders_and_global_nowait_owner_unwind',
    'test_half_open_has_exactly_one_owned_probe_and_retry_clock',
    'test_real_expiry_replacement_and_delayed_outcomes_preserve_new_owner',
    'test_historical_cleanup_after_withdrawal_expiry_and_supersession',
    'test_closed_facts_samples_and_exact_terminal_reconciliation',
    'test_real_terminal_insert_and_commit_faults_are_atomic',
    'test_ordinary_roles_foreign_references_and_production_refuse',
)


def configure(*, admin_dsn, app_dsn):
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-pass-capture')):
        v = urlparse(dsn)
        if (v.scheme != 'postgresql' or v.hostname != '127.0.0.1' or v.port != 9876
                or v.path != '/postgres' or v.fragment or v.username != user or v.password != password
                or parse_qsl(v.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the fictional attempt-store 9876 fixture.')
    capture_fixture._CONFIG = admin_dsn, app_dsn


class Job:
    def __init__(self, owner, dsn, work):
        self.conn = self.result = self.error = None
        self.ready, self.done = threading.Event(), threading.Event()
        self.name = 'attempt-' + uuid4().hex
        def run():
            try:
                self.conn = owner.connect(dsn)
                self.conn.execute('SELECT set_config(\'application_name\',%s,false)', (self.name,))
                self.pid = self.conn.info.backend_pid
                self.ready.set()
                self.result = work(self.conn)
            except BaseException as exc:
                self.error = exc
            finally:
                self.ready.set()
                if self.conn is not None:
                    self.conn.close()
                self.done.set()
        self.thread = threading.Thread(target=run, name=self.name, daemon=False)
        self.thread.start()


class AttemptStoreContracts(pass_fixture.PassBasisContracts):
    def setUp(self):
        super().setUp()
        self.attempt_jobs = []
        self.addCleanup(self.cleanup_attempt_jobs)
        self.runner_dsn = make_conninfo(self.app_dsn, user='attempt_fixture_runner',
                                       password='fictional-attempt-runner')
        self.other_dsn = make_conninfo(self.app_dsn, user='attempt_fixture_other',
                                      password='fictional-attempt-other')
        self.issuer_dsn = make_conninfo(self.app_dsn, user='qual_fixture_issuer',
                                       password='fictional-qualification-issuer')
        self.router_dsn = make_conninfo(self.app_dsn, user='qual_fixture_router',
                                       password='fictional-qualification-router')
        for name, dsn in (('runner', self.runner_dsn), ('other', self.other_dsn),
                          ('issuer', self.issuer_dsn), ('route_writer', self.router_dsn)):
            c = self.connect(dsn); setattr(self, name, c); self.addCleanup(c.close)
            self.assertEqual(c.execute('SELECT rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,rolreplication '
                'FROM pg_roles WHERE rolname=current_user').fetchone(), (False,)*5)
            self.assertEqual(c.execute('SELECT count(*) FROM pg_roles WHERE (rolsuper OR rolbypassrls) '
                'AND pg_has_role(current_user,oid,\'MEMBER\')').fetchone(), (0,))
        self.scope = uuid4()
        self.bootstrap_scope(self.scope, self.tenant)
        self.configs = {}
        # Route revisions are global. Publish both before admitting any attempt;
        # neither route changes during a schedule unless that change is the test.
        self.routes = {step: self.route(step, provider) for step, provider in
                       (('u1', 'anthropic'), ('u2', 'moonshot'))}
        self.publish('u1'); self.publish('u2')
        for provider in ('anthropic', 'moonshot'):
            # Explicit disposable mutable-health starting state, not a model sample
            # or rewriting immutable attempt/probe acquisition history.
            self.admin.execute('INSERT INTO spine.provider_health(provider) VALUES(%s) ON CONFLICT DO NOTHING',
                               (provider,))
            self.admin.execute('UPDATE spine.provider_health SET outcomes=\'[]\'::jsonb,opened_at=NULL,'
                'probing=false,probe_tenant_id=NULL,probe_attempt_id=NULL,probe_nonce=NULL,'
                'probe_acquired_at=NULL,updated_at=clock_timestamp() WHERE provider=%s', (provider,))
        self.owned(self.app, lambda c:c.execute("UPDATE spine.cards SET base='understanding' "
            'WHERE tenant_id=%s AND card_id=%s', (self.tenant,self.card)))
        self.initial = dict(card=self.card, handle=self.handle, cap=self.cap)

    def bootstrap_scope(self, scope, tenant):
        def work(c):
            fence.enter_security_admission(c, tenant_id=tenant)
            c.execute('INSERT INTO spine.inference_qualification_scopes(scope_id,tenant_id,issuer_role) '
                "VALUES(%s,%s,'qual_fixture_issuer')", (scope,tenant))
            c.execute('INSERT INTO spine.inference_attempt_scopes(scope_id,runner_role) '
                "VALUES(%s,'attempt_fixture_runner')", (scope,))
        self.owned(self.admin, work, tenant=tenant)

    def artifact(self, name):
        return values.ArtifactRef(name, 'fictional-v1', 'a'*64)

    def now_ms(self):
        return self.admin.execute('SELECT floor(extract(epoch FROM clock_timestamp())*1000)::bigint').fetchone()[0]

    def route(self, step, provider):
        return self.route_writer.execute('INSERT INTO spine.ai_model_routing '
            '(step,rank,provider,model_id,model_version,authority,cite,ratified_at) '
            "VALUES(%s,0,%s,%s,'fictional-v1','FOUNDER_RATIFIED','FIXTURE 2026-09-19',"
            "(SELECT coalesce(max(ratified_at),DATE '2200-01-01')+1 FROM spine.ai_model_routing)) RETURNING routing_id",
            (step,provider,'fictional-'+uuid4().hex)).fetchone()[0]

    def publish(self, step, *, lifetime_ms=600000):
        route = self.routes[step]
        provider, model, version = self.admin.execute('SELECT provider,model_id,model_version '
            'FROM spine.ai_model_routing WHERE routing_id=%s', (route,)).fetchone()
        if provider == 'anthropic':
            settings = values.RequestSettings('anthropic','api.anthropic.com',443,'/v1/messages',True,
                'max_tokens',64,True,None,None,6,30)
        else:
            settings = values.RequestSettings('openai_compat','api.moonshot.ai',443,'/v1/chat/completions',True,
                'max_completion_tokens',64,True,True,None,6,30)
        manifest = values.BackendManifestCandidate(uuid4(),3,values.StageScope(step,
            self.artifact('fixture-prompt'),self.artifact('fixture-schema'),settings,
            self.artifact('fixture-policy')),provider,model,version,'fictional-evaluated','fictional-v1',
            None,None,self.artifact('fixture-identity'),'cloud','fictional-region',
            self.artifact('fixture-retention'),self.artifact('fixture-capability'),self.artifact('fixture-policy'),True)
        now = self.now_ms()
        candidate = values.QualificationCandidate(uuid4(),7,values.manifest_commitment(manifest),
            values.EvaluationEvidence(*[self.artifact('fixture-'+n) for n in
                ('corpus','cohort','grading','floors','results')]),now,now-1000,now+lifetime_ms,None)
        configuration = uuid4()
        prior_epoch = self.configs.get(step,{}).get('epoch',0)
        def work(c):
            qualifications.store_fictional_configuration(c,tenant_id=self.tenant,scope_id=self.scope,
                configuration_id=configuration,manifest=manifest,routing_id=route)
            qualifications.publish_fictional_qualification(c,tenant_id=self.tenant,scope_id=self.scope,
                configuration_id=configuration,candidate=candidate,
                signature=values.UnverifiedSignature('fictional-unverified','fictional-key',b'not-a-signature'),
                verifier_evidence=self.artifact('fictional-verifier'),expected_epoch=0)
            return qualifications.activate_fictional_configuration(c,tenant_id=self.tenant,scope_id=self.scope,
                stage=step,configuration_id=configuration,qualification_id=candidate.qualification_id,
                expected_epoch=prior_epoch)
        epoch = self.owned(self.issuer,work)
        value = dict(configuration=configuration,manifest=manifest,candidate=candidate,epoch=epoch,
                     provider=provider,route=route)
        self.configs[step] = value
        return value

    def new_case(self):
        card = uuid4()
        self.owned(self.app,lambda c:c.execute("INSERT INTO spine.cards(card_id,tenant_id,base) VALUES(%s,%s,'understanding')",
                                             (card,self.tenant)))
        self.report('Fictional attempt input.',card=card)
        cap = self.capture(card=card)
        handle = self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=card,captured=cap))
        return dict(card=card,handle=handle,cap=cap)

    def prior_u1(self, case):
        def work(c):
            rid,out = runs.record_step(c,tenant_id=str(self.tenant),card_id=str(case['card']),step='u1',
                model_id='fictional-model',model_version='fictional-v1',prompt='Fictional bounded prompt.',
                input_refs=list(case['cap'].source_refs),source_refs=list(case['cap'].source_refs),
                response={'abstained':True,'cause':'low_confidence','detail':'Fictional decline'},
                pass_handle=case['handle'])
            self.assertTrue(out.abstained)
            return UUID(rid)
        return self.owned(self.app,work)

    def args(self, case, *, step='u1', identity=None, dependencies=()):
        return dict(tenant_id=self.tenant,scope_id=self.scope,card_id=case['card'],
            pass_id=case['handle'].pass_id,step=step,attempt_id=identity or uuid4(),
            expected_manifest_commitment=values.manifest_commitment(self.configs[step]['manifest']),
            dependency_run_ids=tuple(dependencies))

    def admit(self, args, conn=None):
        return self.owned(conn or self.runner,lambda c:attempts.admit_fictional_attempt(c,**args))

    def health(self, identity, conn=None):
        return self.owned(conn or self.runner,lambda c:attempts.admit_fictional_health(c,
            tenant_id=self.tenant,attempt_id=identity))

    def validate(self, identity, conn=None):
        return self.owned(conn or self.runner,lambda c:attempts.revalidate_fictional_attempt(c,
            tenant_id=self.tenant,attempt_id=identity))

    def release(self, identity):
        return self.owned(self.runner,lambda c:attempts.release_owned_probe(c,
            tenant_id=self.tenant,attempt_id=identity))

    def settle(self, identity, facts, *, settlement=None, conn=None):
        return self.owned(conn or self.runner,lambda c:attempts.settle_fictional_attempt(c,
            tenant_id=self.tenant,attempt_id=identity,settlement_id=settlement or uuid4(),facts=facts))

    def withdraw(self, step='u1', conn=None):
        return self.owned(conn or self.issuer,lambda c:qualifications.withdraw_fictional_qualification(c,
            tenant_id=self.tenant,scope_id=self.scope,qualification_id=self.configs[step]['candidate'].qualification_id,
            expected_epoch=1,reason_evidence=self.artifact('fictional-withdrawal')))

    def snapshot(self, provider='anthropic'):
        return self.admin.execute('SELECT outcomes,opened_at,probing,probe_tenant_id,probe_attempt_id,'
            'probe_nonce,probe_acquired_at,updated_at FROM spine.provider_health WHERE provider=%s',
            (provider,)).fetchone()

    def history(self, table, identity):
        self.assertIn(table,('inference_attempts','inference_attempt_health_admissions',
            'inference_attempt_probe_releases','inference_attempt_settlements'))
        return self.admin.execute('SELECT to_jsonb(t) FROM spine.'+table+' t '
            'WHERE tenant_id=%s AND attempt_id=%s',(self.tenant,identity)).fetchone()

    def open_fixture(self, provider='anthropic'):
        # A declared initial breaker state, not a generated model observation.
        # Actual probe clocks are always produced by the real admission function.
        self.admin.execute("UPDATE spine.provider_health SET opened_at=clock_timestamp()-interval '31 seconds' "
            'WHERE provider=%s AND probing=false', (provider,))

    def wait_until_ms(self, target):
        end = time.monotonic()+max(5,(target-self.now_ms())/1000+5)
        while self.now_ms() <= target:
            self.assertLess(time.monotonic(),end,'Actual database clock did not reach the bounded deadline.')
            time.sleep(.05)

    def start(self, dsn, work):
        j = Job(self,dsn,work); self.attempt_jobs.append(j)
        self.assertTrue(j.ready.wait(3)); self.assertIsNotNone(j.conn)
        return j

    def finish(self, j, error=None):
        self.assertTrue(j.done.wait(8),repr(j.error)); j.thread.join(1)
        self.assertFalse(j.thread.is_alive())
        if error is None:
            if j.error is not None: raise j.error
        else:
            self.assertIsInstance(j.error,error)
        return j.result

    def cleanup_attempt_jobs(self):
        alive=[]
        for j in self.attempt_jobs:
            j.thread.join(.2)
            if j.thread.is_alive() and j.conn is not None:
                try: j.conn.cancel()
                except psycopg.Error: pass
                j.thread.join(15)
            if j.thread.is_alive(): alive.append(j.name)
        self.assertEqual(alive,[])

    def facts(self, outcome='completed_valid', **changes):
        payload=dict(outcome=outcome,call_started=True,transport_started=True,request_write_attempted=True,
            terminal_seen=True,refusal_signals=(),error_code=None,cleanup_error_code=None,
            tokens_in=17,tokens_in_source='reported',tokens_out=0,tokens_out_source='reported',
            latency_ms=12,observed_at_ms=self.now_ms())
        if outcome in ('not_dispatched','qualification_unavailable'):
            payload.update(call_started=False,transport_started=False,request_write_attempted=False,
                terminal_seen=False,tokens_in=None,tokens_in_source='unknown',tokens_out=None,
                tokens_out_source='unknown',latency_ms=None)
        payload.update(changes)
        return attempts.SettlementFacts(**payload)

    def prepare(self, *, step='u1', health=True):
        case=self.new_case()
        deps=(self.prior_u1(case),) if step=='u2' else ()
        args=self.args(case,step=step,dependencies=deps)
        admission=self.admit(args)
        admitted=self.health(args['attempt_id']) if health else None
        return case,args,admission,admitted

    def other_tenant_arguments(self):
        # Actual bootstrap/capture/pass/qualification for a second synthetic campus.
        # No shared source fence can accidentally serialize its health operation.
        names=('tenant','scope','card','taxonomy','graph','configs')
        saved={name:getattr(self,name) for name in names}
        try:
            self.tenant,self.scope,self.card=uuid4(),uuid4(),uuid4()
            self.taxonomy='fictional-attempt-taxonomy-'+self.tenant.hex
            self.graph='fictional-attempt-graph-'+self.tenant.hex
            self.configs={}
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                "VALUES(%s,%s,'Fictional second attempt campus',true)",
                (self.tenant,'capture-'+self.tenant.hex))
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',(self.tenant,))
            self.bootstrap_scope(self.scope,self.tenant)
            self.owned(self.source,self.seed_releases)
            self.publish('u1')
            case=self.new_case()
            args=self.args(case)
            self.admit(args)
            return args
        finally:
            for name,value in saved.items(): setattr(self,name,value)

    def test_actual_current_admission_identity_dependencies_and_absence(self):
        args=self.args(self.initial)
        admitted=self.admit(args)
        self.assertEqual(self.admit(args),admitted)
        self.assertEqual((admitted.pass_generation,admitted.candidate_generation,
            admitted.configuration_epoch,admitted.authorization_epoch),(self.handle.generation,7,1,1))
        self.assertEqual((admitted.qualification_status,admitted.qualification_reason),
                         ('not_assessed','fictional_unverified'))
        before=self.snapshot()
        for changes in ({'attempt_id':uuid4()},{'expected_manifest_commitment':'0'*64},
                        {'dependency_run_ids':(uuid4(),)},{'step':'u5'}):
            with self.subTest(changes=tuple(changes)):
                bad={**args,**changes}
                with self.assertRaises((attempts.AttemptUnavailable,qualifications.QualificationUnavailable,psycopg.Error)):
                    self.admit(bad)
                if bad['attempt_id']!=args['attempt_id']:
                    self.assertIsNone(self.history('inference_attempts',bad['attempt_id']))
        self.assertEqual(self.snapshot(),before)
        prior=self.prior_u1(self.initial)
        u2=self.args(self.initial,step='u2',dependencies=(prior,))
        # Correct known stage plus an extra unknown identity must not be reduced
        # to the known stage set by an IN/ANY filter. No u2 admission exists yet.
        extra={**u2,'attempt_id':uuid4(),
               'dependency_run_ids':tuple(sorted((prior,uuid4()),key=str))}
        with self.assertRaisesRegex(psycopg.Error,'dependenc'): self.admit(extra)
        self.assertIsNone(self.history('inference_attempts',extra['attempt_id']))
        second=self.admit(u2)
        self.assertEqual(second.dependency_run_ids,(prior,))
        other_case=self.new_case(); alien=self.prior_u1(other_case)
        with self.assertRaises(psycopg.Error):
            self.admit(self.args(self.new_case(),step='u2',dependencies=(alien,)))
        # Absent scope authority cannot mutate either admission or provider health.
        empty_scope=uuid4(); self.bootstrap_scope(empty_scope,self.tenant)
        empty={**self.args(self.new_case()),'scope_id':empty_scope}
        with self.assertRaises(qualifications.QualificationUnavailable): self.admit(empty)
        self.assertIsNone(self.history('inference_attempts',empty['attempt_id']))
        self.assertEqual(self.snapshot(),before)
        # Ordinary changed content preserves captured current-head request identity.
        changed=self.new_case()
        self.owned(self.app,lambda c:c.execute("UPDATE spine.reports SET content_text='Fictional edited prose.' "
            'WHERE tenant_id=%s AND card_id=%s',(self.tenant,changed['card'])))
        captured_attempt=self.admit(self.args(changed))
        self.assertEqual(captured_attempt.pass_id,changed['handle'].pass_id)
        rid=self.prior_u1(changed)
        final=self.owned(self.app,lambda c:basis.finish_pass(c,pass_handle=changed['handle'],run_refs={'u1':rid},
            literal='understand.pipeline_degraded',payload={'steps_degraded':['u1'],'gated_at_u1':False,
                'needs_operator':True,'cause':['low_confidence'],'_actor':dict(basis.ACTOR)},
            route='triage_review',conclusion_id=uuid4()))
        self.assertEqual(final.source_status,'stale')
        # A new unavailable head, unlike an ordinary edit, blocks old admission.
        self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,
            card_id=changed['card'],captured=None))
        with self.assertRaisesRegex(psycopg.Error,'pass is not current'): self.validate(captured_attempt.attempt_id)
        with self.assertRaises((attempts.AttemptUnavailable,psycopg.Error)):
            self.admit(self.args(changed))
        self.withdraw()
        withdrawn=self.args(self.new_case())
        with self.assertRaises(qualifications.QualificationUnavailable): self.admit(withdrawn)
        self.assertIsNone(self.history('inference_attempts',withdrawn['attempt_id']))
        short=self.publish('u1',lifetime_ms=500)
        self.wait_until_ms(short['candidate'].expires_at_ms)
        expired=self.args(self.new_case())
        with self.assertRaises(qualifications.QualificationUnavailable): self.admit(expired)
        self.assertIsNone(self.history('inference_attempts',expired['attempt_id']))
        self.assertEqual(self.snapshot(),before)

    def test_both_withdrawal_orders_and_global_nowait_owner_unwind(self):
        args=self.args(self.initial)
        with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
            got=attempts.admit_fictional_attempt(self.runner,**args)
            waiter=self.start(self.issuer_dsn,lambda c:self.withdraw(conn=c))
            self.blocked(waiter,self.runner)
        self.assertEqual(self.finish(waiter),2)
        self.assertEqual(self.history('inference_attempts',args['attempt_id'])[0]['attempt_id'],str(got.attempt_id))
        with self.assertRaises(qualifications.QualificationUnavailable): self.validate(got.attempt_id)
        self.publish('u1')
        blocked_args=self.args(self.new_case())
        with tenancy.tenant_transaction(self.issuer,tenant_id=str(self.tenant)):
            qualifications.withdraw_fictional_qualification(self.issuer,tenant_id=self.tenant,
                scope_id=self.scope,qualification_id=self.configs['u1']['candidate'].qualification_id,
                expected_epoch=1,reason_evidence=self.artifact('fictional-second-withdrawal'))
            waiter=self.start(self.runner_dsn,lambda c:self.admit(blocked_args,conn=c))
            self.blocked(waiter,self.issuer)
        self.finish(waiter,qualifications.QualificationUnavailable)
        self.assertIsNone(self.history('inference_attempts',blocked_args['attempt_id']))
        self.publish('u1')
        fresh=self.args(self.new_case())
        with self.admin.transaction():
            self.admin.execute('SELECT revision FROM spine.inference_routing_revision FOR UPDATE')
            with self.assertRaises(psycopg.errors.LockNotAvailable): self.admit(fresh)
            # The NOWAIT propagated beyond tenant_transaction; a new ordinary
            # source owner completes while the unrelated global lock remains held.
            check=self.start(self.app_dsn,lambda c:self.owned(c,lambda db:
                fence.enter_source_write(db,tenant_id=self.tenant)))
            self.finish(check)
            self.assertIsNone(self.history('inference_attempts',fresh['attempt_id']))
        self.assertIsNotNone(self.admit(fresh))
        self.assertEqual(self.snapshot()[0],[])
        # Time is resampled after an actual provider-row wait, not just at the
        # earlier current-qualification read. The expired call earns no probe.
        short=self.publish('u1',lifetime_ms=1600)
        waiting=self.args(self.new_case()); self.admit(waiting)
        before=self.snapshot()
        with self.admin.transaction():
            self.admin.execute("SELECT provider FROM spine.provider_health WHERE provider='anthropic' FOR UPDATE")
            waiter=self.start(self.runner_dsn,lambda c:self.health(waiting['attempt_id'],conn=c))
            self.blocked(waiter,self.admin)
            self.wait_until_ms(short['candidate'].expires_at_ms)
        self.finish(waiter,psycopg.Error)
        self.assertIn('qualification expired or unavailable',str(waiter.error))
        self.assertIsNone(self.history('inference_attempt_health_admissions',waiting['attempt_id']))
        self.assertEqual(self.snapshot(),before)

    def blocked_pair(self, first, second, owner):
        jobs=(first,second); holder=owner.info.backend_pid
        participants={first.pid,second.pid,holder}
        self.assertEqual(len(participants),3)
        end=time.monotonic()+4; last=[]
        while time.monotonic()<end:
            for job in jobs:self.assertFalse(job.done.is_set(),repr(job.error))
            last=self.observer.execute('SELECT pid,pg_blocking_pids(pid),wait_event_type,state,query '
                'FROM pg_stat_activity WHERE pid=ANY(%s) ORDER BY pid',
                (sorted(participants),)).fetchall()
            rows={row[0]:row for row in last}
            if (set(rows)==participants and rows[holder][1]==[]
                    and rows[holder][3]=='idle in transaction'
                    and all(rows[job.pid][2:4]==('Lock','active')
                        and 'spine.admit_fictional_attempt_health' in rows[job.pid][4]
                        for job in jobs)):
                edges={pid:set(row[1]) for pid,row in rows.items()}
                def reaches_holder(pid,seen):
                    if pid==holder:return True
                    if pid in seen or not edges[pid] or not edges[pid]<=participants:return False
                    return all(reaches_holder(blocker,seen|{pid}) for blocker in edges[pid])
                if all(reaches_holder(job.pid,set()) for job in jobs):
                    for job in jobs:self.assertFalse(job.done.is_set(),repr(job.error))
                    print('ATTEMPT_BLOCKING_CHAIN '+json.dumps(dict(holder=holder,
                        waiters=[job.pid for job in jobs],
                        edges={str(pid):sorted(blockers) for pid,blockers in edges.items()},
                        queries={str(pid):row[4][:100] for pid,row in rows.items()})),flush=True)
                    return
            time.sleep(.02)
        self.fail('Actual bounded PostgreSQL blocker paths were not observed: '+repr(last))

    def test_half_open_has_exactly_one_owned_probe_and_retry_clock(self):
        first=self.args(self.initial); self.admit(first)
        second=self.other_tenant_arguments()
        self.open_fixture()
        with self.admin.transaction():
            self.admin.execute("SELECT provider FROM spine.provider_health WHERE provider='anthropic' FOR UPDATE")
            a=self.start(self.runner_dsn,lambda c:self.health(first['attempt_id'],conn=c))
            b=self.start(self.runner_dsn,lambda c:self.owned(c,lambda db:
                attempts.admit_fictional_health(db,tenant_id=second['tenant_id'],attempt_id=second['attempt_id']),
                tenant=second['tenant_id']))
            self.blocked_pair(a,b,self.admin)
        receipts=[self.finish(a),self.finish(b)]
        self.assertEqual(sorted(r.decision for r in receipts),['breaker_open','probe'])
        winner=next(r for r in receipts if r.decision=='probe')
        loser=next(r for r in receipts if r.decision=='breaker_open')
        before=self.snapshot()
        retry=self.owned(self.runner,lambda c:attempts.admit_fictional_health(c,
            tenant_id=winner.tenant_id,attempt_id=winner.attempt_id),tenant=winner.tenant_id)
        self.assertEqual(retry,winner); self.assertEqual(self.snapshot(),before)
        self.assertEqual(before[2:7],(True,winner.tenant_id,winner.attempt_id,winner.probe_nonce,winner.acquired_at))
        with self.assertRaisesRegex(psycopg.Error,'not admitted by provider health'):
            self.owned(self.runner,lambda c:attempts.revalidate_fictional_attempt(c,
                tenant_id=loser.tenant_id,attempt_id=loser.attempt_id),tenant=loser.tenant_id)
        print('ATTEMPT_HALF_OPEN '+json.dumps(dict(winner=str(winner.attempt_id),loser=str(loser.attempt_id),
            nonce=str(winner.probe_nonce),acquired_at=winner.acquired_at.isoformat())),flush=True)

    def test_real_expiry_replacement_and_delayed_outcomes_preserve_new_owner(self):
        ordinary_calls=[self.prepare() for _ in range(4)]
        self.assertEqual([item[3].decision for item in ordinary_calls],['closed']*4)
        ordinary=ordinary_calls[0][1]
        self.open_fixture('anthropic'); self.open_fixture('moonshot')
        _,old_a,_,probe_a=self.prepare()
        _,old_b,_,probe_b=self.prepare(step='u2')
        self.assertEqual((probe_a.decision,probe_b.decision),('probe','probe'))
        clocks=(probe_a.acquired_at,probe_b.acquired_at)
        deadline=max(clocks)
        started=time.monotonic()
        # The helper under test created these clocks. No SQL updates them.
        # Poll outside every owner; no provider or health row lock is held.
        bound=time.monotonic()+126
        while not self.admin.execute("SELECT clock_timestamp()>%s+interval '120 seconds'",(deadline,)).fetchone()[0]:
            self.assertLess(time.monotonic(),bound,'Actual lease failed to expire within 126 seconds.')
            time.sleep(.25)
        elapsed=self.admin.execute('SELECT extract(epoch FROM clock_timestamp()-%s)',(deadline,)).fetchone()[0]
        self.assertGreaterEqual(elapsed,120)
        for old in (old_a,old_b):
            with self.assertRaisesRegex(psycopg.Error,'no longer owns its live probe'): self.validate(old['attempt_id'])
        _,new_a,_,replacement_a=self.prepare()
        _,new_b,_,replacement_b=self.prepare(step='u2')
        self.assertEqual((replacement_a.decision,replacement_b.decision),('probe','probe'))
        self.assertNotEqual(replacement_a.probe_nonce,probe_a.probe_nonce)
        self.assertNotEqual(replacement_b.probe_nonce,probe_b.probe_nonce)
        a_before=self.snapshot('anthropic'); b_before=self.snapshot('moonshot')
        released=self.release(old_a['attempt_id'])
        self.assertFalse(released.released_current)
        self.assertEqual(self.release(old_a['attempt_id']),released)
        self.assertEqual(self.snapshot('anthropic'),a_before)
        genuine=self.facts('transport_error',terminal_seen=False,error_code='socket_error')
        old_receipt=self.settle(old_b['attempt_id'],genuine)
        self.assertIs(old_receipt.health_sample,False)
        b_after=self.snapshot('moonshot')
        self.assertEqual(b_after[2:7],b_before[2:7])
        self.assertEqual(b_after[0],b_before[0]+[[False,12]])
        # Previously ordinary-admitted, unresolved work is a real first sample,
        # although another attempt now owns a probe. It cannot renew that lease.
        delayed_facts=self.facts(); terminal=uuid4()
        delayed=self.settle(ordinary['attempt_id'],delayed_facts,settlement=terminal)
        a_after=self.snapshot('anthropic')
        self.assertIs(delayed.health_sample,True)
        self.assertEqual(a_after[2:7],a_before[2:7])
        self.assertEqual(a_after[0],a_before[0]+[[True,12]])
        self.assertEqual(self.settle(ordinary['attempt_id'],delayed_facts,settlement=terminal),delayed)
        self.assertEqual(self.snapshot('anthropic'),a_after)
        with self.assertRaises(psycopg.Error):
            self.settle(ordinary['attempt_id'],replace(delayed_facts,tokens_out=9),settlement=terminal)
        self.assertEqual(self.snapshot('anthropic'),a_after)
        # Four favorable delayed samples legitimately close the rolling window,
        # but that must not let a new call bypass an already-owned live probe.
        for number,item in enumerate(ordinary_calls[1:],start=2):
            self.assertIs(self.settle(item[1]['attempt_id'],self.facts()).health_sample,True)
            observed=self.snapshot('anthropic')
            self.assertEqual(observed[0],[[True,12]]*number)
            self.assertEqual(observed[2:7],a_before[2:7])
        self.assertIsNone(self.snapshot('anthropic')[1])
        _,denied,_,denial=self.prepare()
        self.assertEqual(denial.decision,'breaker_open')
        with self.assertRaisesRegex(psycopg.Error,'not admitted by provider health'):
            self.validate(denied['attempt_id'])
        self.assertEqual(self.snapshot('anthropic')[2:7],a_before[2:7])
        # Live successors remain valid, demonstrating the old clocks did not
        # leak into replacement currentness or an unrelated window update.
        self.assertIsNotNone(self.validate(new_a['attempt_id']))
        self.assertIsNotNone(self.validate(new_b['attempt_id']))
        print('ATTEMPT_REAL_LEASE '+json.dumps(dict(database_elapsed_seconds=str(elapsed),
            wall_wait_seconds=time.monotonic()-started,old_a=str(old_a['attempt_id']),
            new_a=str(new_a['attempt_id']),old_b=str(old_b['attempt_id']),new_b=str(new_b['attempt_id']),
            old_acquired=[v.isoformat() for v in clocks],
            replacements=[replacement_a.acquired_at.isoformat(),replacement_b.acquired_at.isoformat()])),flush=True)

    def test_historical_cleanup_after_withdrawal_expiry_and_supersession(self):
        for cause in ('withdrawn','expired','superseded_pass'):
            with self.subTest(cause=cause):
                # Two independent actual probes let release/no-call and genuine
                # terminal observation remain distinct and truthful operations.
                if cause=='expired':
                    q1=self.publish('u1',lifetime_ms=1400)
                    q2=self.publish('u2',lifetime_ms=1400)
                self.open_fixture('anthropic'); self.open_fixture('moonshot')
                a_case,a,_,pa=self.prepare()
                b_case,b,_,pb=self.prepare(step='u2')
                self.assertEqual((pa.decision,pb.decision),('probe','probe'))
                if cause=='withdrawn':
                    self.withdraw('u1'); self.withdraw('u2')
                elif cause=='expired':
                    self.wait_until_ms(max(q1['candidate'].expires_at_ms,q2['candidate'].expires_at_ms))
                else:
                    for case in (a_case,b_case):
                        self.owned(self.app,lambda c,case=case:basis.begin_pass(c,tenant_id=self.tenant,
                            card_id=case['card'],captured=None))
                for args in (a,b):
                    with self.assertRaises((attempts.AttemptUnavailable,qualifications.QualificationUnavailable,psycopg.Error)):
                        self.validate(args['attempt_id'])
                    with self.assertRaises((attempts.AttemptUnavailable,qualifications.QualificationUnavailable,psycopg.Error)):
                        self.health(args['attempt_id'])
                released=self.release(a['attempt_id'])
                self.assertTrue(released.released_current)
                no_call=self.facts('qualification_unavailable',qualification_at_acceptance='unavailable',
                                   qualification_reason=cause)
                self.assertIsNone(self.settle(a['attempt_id'],no_call).health_sample)
                observed=self.facts('transport_error',error_code='socket_error',terminal_seen=False,
                    qualification_at_acceptance='unavailable',qualification_reason=cause)
                result=self.settle(b['attempt_id'],observed)
                self.assertIs(result.health_sample,False)
                self.assertEqual(result.facts,observed)
                for provider in ('anthropic','moonshot'):
                    row=self.snapshot(provider)
                    self.assertEqual(row[2:7],(False,None,None,None,None))
                for step in ('u1','u2'): self.publish(step)

    def test_closed_facts_samples_and_exact_terminal_reconciliation(self):
        cases=(
            (self.facts('local_failure',call_started=False,transport_started=False,
                request_write_attempted=False,terminal_seen=False,error_code='request_encoding',
                latency_ms=None,tokens_in=None,tokens_in_source='unknown',tokens_out=None,tokens_out_source='unknown'),None),
            (self.facts('local_failure',terminal_seen=False,error_code='response_cleanup',
                cleanup_error_code='response_cleanup'),None),
            (self.facts('qualification_unavailable',qualification_at_acceptance='unavailable',
                qualification_reason='missing_binding'),None),
            (self.facts(),True),
            (self.facts('model_declined_valid'),True),
            (self.facts('transport_error',terminal_seen=False,error_code='api_error',
                refusal_signals=('anthropic_stop_reason_refusal',),tokens_out=None,tokens_out_source='unknown'),False),
        )
        for facts,wanted in cases:
            with self.subTest(outcome=facts.outcome,error=facts.error_code):
                _,args,admission,health=self.prepare(health=facts.call_started)
                before=self.snapshot(); terminal=uuid4()
                result=self.settle(args['attempt_id'],facts,settlement=terminal)
                self.assertIs(result.health_sample,wanted)
                self.assertEqual(result.facts,facts)
                after=self.snapshot()
                expected=before[0] if wanted is None else (before[0]+[[wanted,facts.latency_ms]])[-10:]
                self.assertEqual(after[0],expected)
                if wanted is None: self.assertEqual(after,before)
                self.assertEqual(self.settle(args['attempt_id'],facts,settlement=terminal),result)
                self.assertEqual(self.snapshot(),after)
                record=self.owned(self.runner,lambda c:attempts.read_fictional_attempt(c,
                    tenant_id=self.tenant,attempt_id=args['attempt_id']))
                self.assertEqual((record.admission,record.health,record.settlement),(admission,health,result))
                for new_id,new_facts in ((uuid4(),facts),(terminal,replace(facts,observed_at_ms=facts.observed_at_ms+1))):
                    with self.assertRaises(psycopg.Error):
                        self.settle(args['attempt_id'],new_facts,settlement=new_id)
                    self.assertEqual(self.snapshot(),after)
        with self.assertRaises(attempts.AttemptUnavailable):
            self.owned(self.runner,lambda c:attempts.read_fictional_attempt(c,
                tenant_id=self.tenant,attempt_id=uuid4()))
        # Actual unchanged window calculation, not a second oracle value fed to
        # product code: 4 outcomes at the real 1/2 floor opens the breaker.
        self.assertIsNone(self.snapshot()[1])
        _,args,_,health=self.prepare()
        self.assertEqual(health.decision,'closed')
        self.settle(args['attempt_id'],self.facts('transport_error',error_code='socket_error',terminal_seen=False))
        opened=self.snapshot()
        self.assertEqual(opened[0],[[True,12],[True,12],[False,12],[False,12]])
        self.assertIsNotNone(opened[1])
        _,denied,_,receipt=self.prepare()
        self.assertEqual(receipt.decision,'breaker_open')
        with self.assertRaises(psycopg.Error): self.settle(denied['attempt_id'],self.facts())
        self.assertEqual(self.snapshot(),opened)
        self.pretransport_deadline_controls()

    def pretransport_deadline_controls(self):
        # Separate provider window: retain every prior anthropic floor/race
        # assertion and row. These are closed observation fixtures, not a real
        # transport run or a new product clock/budget.
        untouched=self.snapshot('anthropic')
        for cause,latency in (('first_progress',6001),('hard_timeout',30001)):
            with self.subTest(before_transport=cause):
                self.open_fixture('moonshot')
                _,args,_,probe=self.prepare(step='u2')
                self.assertEqual(probe.decision,'probe')
                before=self.snapshot('moonshot')
                facts=self.facts(cause,transport_started=False,request_write_attempted=False,
                    terminal_seen=False,tokens_in=None,tokens_in_source='unknown',
                    tokens_out=None,tokens_out_source='unknown',latency_ms=latency)
                terminal=uuid4()
                receipt=self.settle(args['attempt_id'],facts,settlement=terminal)
                self.assertIsNone(receipt.health_sample)
                self.assertEqual(receipt.facts,facts)
                stored=self.history('inference_attempt_settlements',args['attempt_id'])[0]
                self.assertEqual(stored['facts'],facts.wire())
                self.assertIsNone(stored['health_sample'])
                after=self.snapshot('moonshot')
                self.assertEqual(after[0],before[0])
                self.assertEqual(after[1],before[1])
                self.assertEqual(after[2:7],(False,None,None,None,None))
                self.assertEqual(self.settle(args['attempt_id'],facts,settlement=terminal),receipt)
                self.assertEqual(self.snapshot('moonshot'),after)
        # Entry to real transport, even without request writing, preserves the
        # existing failure samples. Connection/socket failure is not erased.
        for cause,error,latency in (('first_progress',None,6001),('hard_timeout',None,30001),
                                    ('transport_error','socket_error',12)):
            with self.subTest(after_transport=cause):
                self.open_fixture('moonshot')
                _,args,_,probe=self.prepare(step='u2')
                self.assertEqual(probe.decision,'probe')
                before=self.snapshot('moonshot')
                facts=self.facts(cause,transport_started=True,request_write_attempted=False,
                    terminal_seen=False,error_code=error,tokens_in=None,tokens_in_source='unknown',
                    tokens_out=None,tokens_out_source='unknown',latency_ms=latency)
                receipt=self.settle(args['attempt_id'],facts)
                self.assertIs(receipt.health_sample,False)
                self.assertEqual(receipt.facts,facts)
                after=self.snapshot('moonshot')
                self.assertEqual(after[0],before[0]+[[False,latency]])
                self.assertEqual(after[2:7],(False,None,None,None,None))
        # Give the mirrored Python/SQL negative controls an actual admitted,
        # unsettled probe; incidental missing identity cannot explain refusal.
        self.open_fixture('moonshot')
        _,args,_,probe=self.prepare(step='u2')
        self.assertEqual(probe.decision,'probe')
        baseline=self.snapshot('moonshot')
        facts=self.facts('first_progress',transport_started=False,request_write_attempted=False,
            terminal_seen=False,tokens_in=None,tokens_in_source='unknown',
            tokens_out=None,tokens_out_source='unknown',latency_ms=6001)
        cases=({'outcome':'completed_valid'},{'outcome':'model_declined_valid'},
            {'outcome':'transport_error','error_code':'socket_error'},
            {'outcome':'truncated'},{'outcome':'invalid_output'},
            {'outcome':'refusal','refusal_signals':('anthropic_stop_reason_refusal',)},
            {'refusal_signals':('anthropic_stop_reason_refusal',)})
        for changes in cases:
            with self.subTest(contradictory=changes):
                with self.assertRaises(attempts.AttemptUnavailable): replace(facts,**changes)
                raw=facts.wire()
                raw.update({key:list(value) if key=='refusal_signals' else value
                            for key,value in changes.items()})
                with self.assertRaisesRegex(psycopg.Error,'Invalid closed attempt settlement'):
                    self.owned(self.runner,lambda c,raw=raw:(
                        fence.enter_security_admission(c,tenant_id=self.tenant),
                        c.execute('SELECT spine.settle_fictional_inference_attempt(%s,%s,%s,%s)',
                            (self.tenant,args['attempt_id'],uuid4(),Jsonb(raw)))))
                self.assertIsNone(self.history('inference_attempt_settlements',args['attempt_id']))
                self.assertEqual(self.snapshot('moonshot'),baseline)
        valid=self.settle(args['attempt_id'],facts)
        self.assertIsNone(valid.health_sample)
        self.assertEqual(valid.facts,facts)
        self.assertEqual(self.snapshot('moonshot')[0],baseline[0])
        self.assertEqual(self.snapshot('moonshot')[2:7],(False,None,None,None,None))
        self.assertEqual(self.snapshot('anthropic'),untouched)

    def test_real_terminal_insert_and_commit_faults_are_atomic(self):
        for mode,code in (('insert','PX991'),('commit','PX992')):
            with self.subTest(mode=mode):
                self.open_fixture()
                _,args,_,probe=self.prepare()
                self.assertEqual(probe.decision,'probe')
                before=self.snapshot(); terminal=uuid4(); facts=self.facts()
                returned=None
                with self.assertRaises(psycopg.Error) as caught:
                    with tenancy.tenant_transaction(self.runner,tenant_id=str(self.tenant)):
                        self.runner.execute('SELECT set_config(\'application_name\',%s,true)',
                            ('attempt-fixture-'+mode+'-fault',))
                        returned=attempts.settle_fictional_attempt(self.runner,tenant_id=self.tenant,
                            attempt_id=args['attempt_id'],settlement_id=terminal,facts=facts)
                self.assertEqual(caught.exception.sqlstate,code)
                self.assertEqual(returned is not None,mode=='commit')
                self.assertIsNone(self.history('inference_attempt_settlements',args['attempt_id']))
                self.assertEqual(self.snapshot(),before)
                self.assertIsNotNone(self.validate(args['attempt_id']))
                result=self.settle(args['attempt_id'],facts,settlement=terminal)
                self.assertIs(result.health_sample,True)
                after=self.snapshot()
                self.assertEqual(after[0],before[0]+[[True,12]])
                self.assertEqual(after[2:7],(False,None,None,None,None))
                print('ATTEMPT_TERMINAL_FAULT '+json.dumps(dict(mode=mode,sqlstate=code,
                    returned_before_rollback=returned is not None,settlement=str(terminal))),flush=True)

    def test_ordinary_roles_foreign_references_and_production_refuse(self):
        args=self.args(self.initial); actual=self.admit(args); self.health(args['attempt_id'])
        before=self.snapshot()
        for name in ('admit_attempt','revalidate_attempt'):
            with self.assertRaises(qualifications.ProductionQualificationUnavailable): getattr(attempts,name)()
        for operation in (
            lambda c:attempts.admit_fictional_attempt(c,**{**args,'attempt_id':uuid4()}),
            lambda c:attempts.read_fictional_attempt(c,tenant_id=self.tenant,attempt_id=args['attempt_id']),
            lambda c:attempts.release_owned_probe(c,tenant_id=self.tenant,attempt_id=args['attempt_id'])):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege): self.owned(self.other,operation)
        foreign=uuid4()
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            "VALUES(%s,%s,'Fictional excluded campus',true)",(foreign,'capture-'+foreign.hex))
        self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',(foreign,))
        with self.assertRaises((attempts.AttemptUnavailable,psycopg.errors.InsufficientPrivilege)):
            self.owned(self.runner,lambda c:attempts.read_fictional_attempt(c,
                tenant_id=foreign,attempt_id=args['attempt_id']),tenant=foreign)
        self.assertEqual(self.owned(self.runner,lambda c:c.execute('SELECT count(*) FROM spine.inference_attempts '
            'WHERE attempt_id=%s',(args['attempt_id'],)).fetchone(),tenant=foreign),(0,))
        for sql,params in (
            ('UPDATE spine.provider_health SET probing=false WHERE provider=%s',('anthropic',)),
            ('UPDATE spine.inference_attempts SET step=%s WHERE tenant_id=%s AND attempt_id=%s',('u2',self.tenant,args['attempt_id'])),
            ('UPDATE spine.inference_configuration_heads SET configuration_epoch=0,configuration_id=NULL,'
             'qualification_id=NULL WHERE scope_id=%s AND stage=%s',(self.scope,'u1')),
            ('INSERT INTO spine.inference_attempt_scopes(scope_id,runner_role) VALUES(%s,%s)',(uuid4(),'attempt_fixture_runner'))):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.owned(self.runner,lambda c,sql=sql,params=params:c.execute(sql,params))
        for changes in ({'call_started':1},{'tokens_in':True},{'outcome':'vendor prose'},
            {'outcome':'completed_valid','terminal_seen':False},
            {'outcome':'transport_error','error_code':'response_cleanup'},
            {'refusal_signals':('fictional raw vendor text',)}):
            with self.assertRaises(attempts.AttemptUnavailable): replace(self.facts(),**changes)
        # Direct malformed SQL bypasses Python construction only as a robustness
        # control; the fixed definer validates closed facts before any mutation.
        invalid=self.facts().wire(); invalid['call_started']='true'
        with self.assertRaisesRegex(psycopg.Error,'Invalid closed attempt settlement'):
            self.owned(self.runner,lambda c:(fence.enter_security_admission(c,tenant_id=self.tenant),
                c.execute('SELECT spine.settle_fictional_inference_attempt(%s,%s,%s,%s)',
                    (self.tenant,args['attempt_id'],uuid4(),Jsonb(invalid)))))
        self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.owned(self.runner,lambda c:attempts.read_fictional_attempt(c,
            tenant_id=self.tenant,attempt_id=args['attempt_id'])).admission,actual)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(AttemptStoreContracts(name) for name in METHODS)
