"""Real-role fictional registry mechanics; no provider or signature qualification."""
from dataclasses import replace
import json
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
import qualification_candidates as values
import qualification_store as store
from packages.spine import tenancy
import appeal_security_fence as fence

RETAINED_METHODS = (
    'test_absent_and_production_refuse_exact_fictional_roundtrip',
    'test_withdraw_republish_keeps_signed_generation_and_monotone_authorization',
    'test_configuration_replacement_history_reset_and_orphan_refuse',
    'test_real_roles_scope_and_actual_owner_boundary',
    'test_actual_routing_insert_exact_step_and_wildcard_invalidate',
    'test_both_current_read_and_withdrawal_commit_orders',
    'test_both_actual_route_insert_and_current_read_lock_orders',
    'test_nowait_unwinds_complete_owner_and_releases_tenant_fence',
    'test_expiry_after_real_source_wait_and_not_before',
    'test_real_insert_commit_faults_and_malformed_stored_candidate_refuse',
)
PROPOSED_METHODS = RETAINED_METHODS + ('test_multistage_unsorted_routes_withdrawal_and_same_candidate_epoch', 'test_multistage_missing_expired_and_not_yet_valid_refuse_whole_result', 'test_multistage_malformed_later_stage_keeps_valid_prefix_private', 'test_multistage_nowait_unwinds_prior_head_locks_and_source_owner')
METHODS = ('test_real_roles_scope_and_actual_owner_boundary', 'test_nowait_unwinds_complete_owner_and_releases_tenant_fence')  # Exact two-method selection; finite runner remains disabled.
_CONFIG = None


def configure(*, admin_dsn, reader_dsn):
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (reader_dsn, 'qual_fixture_reader', 'fictional-qualification-reader')):
        v = urlparse(dsn)
        if (v.scheme != 'postgresql' or v.hostname != '127.0.0.1' or v.port != 9874
                or v.path != '/postgres' or v.fragment or v.username != user or v.password != password
                or parse_qsl(v.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the fictional qualification-store 9874 fixture.')
    global _CONFIG
    _CONFIG = admin_dsn, reader_dsn


class Job:
    def __init__(self, test, dsn, work):
        self.conn = self.result = self.error = None
        self.ready, self.done = threading.Event(), threading.Event()
        self.name = 'q-' + uuid4().hex
        def run():
            try:
                self.conn = test.connect(dsn, application_name=self.name)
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


class QualificationStoreContracts(unittest.TestCase):
    def connect(self, dsn, **kw):
        return psycopg.connect(dsn, autocommit=True,
            options='-c statement_timeout=6000 -c lock_timeout=4500', **kw)

    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError('The finite instrument must configure its actual disposable database.')
        self.admin_dsn, self.reader_dsn = _CONFIG
        self.issuer_dsn = make_conninfo(self.reader_dsn, user='qual_fixture_issuer',
                                      password='fictional-qualification-issuer')
        self.other_dsn = make_conninfo(self.reader_dsn, user='qual_fixture_other',
                                     password='fictional-qualification-other')
        self.router_dsn = make_conninfo(self.reader_dsn, user='qual_fixture_router',
                                      password='fictional-qualification-router')
        self.admin = self.connect(self.admin_dsn)
        self.reader = self.connect(self.reader_dsn)
        self.issuer = self.connect(self.issuer_dsn)
        self.other = self.connect(self.other_dsn)
        self.route_writer = self.connect(self.router_dsn)
        for c in (self.admin, self.reader, self.issuer, self.other, self.route_writer):
            self.addCleanup(c.close)
        self.jobs = []
        self.addCleanup(self.cleanup_jobs)
        self.tenant, self.foreign, self.scope = uuid4(), uuid4(), uuid4()
        for tenant in (self.tenant, self.foreign):
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
                               (tenant, 'qual-' + tenant.hex, 'Fictional qualification campus'))
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)', (tenant,))
        self.admin.execute('INSERT INTO spine.inference_qualification_scopes '
            '(scope_id,tenant_id,issuer_role) VALUES(%s,%s,%s)',
            (self.scope, self.tenant, 'qual_fixture_issuer'))
        for c, role in ((self.reader,'qual_fixture_reader'), (self.issuer,'qual_fixture_issuer'),
                        (self.other,'qual_fixture_other'), (self.route_writer,'qual_fixture_router')):
            self.assertEqual(c.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles '
                'WHERE rolname=current_user').fetchone(), (role, False, False))
            self.assertEqual(c.execute("SELECT count(*) FROM pg_roles WHERE (rolsuper OR rolbypassrls) "
                "AND pg_has_role(current_user,oid,'MEMBER')").fetchone(), (0,))
        self.stage = 'u1'
        self.route_id = self.new_route(step=self.stage)
        self.configuration = uuid4()
        self.manifest = self.make_manifest()
        now = self.now_ms()
        self.candidate = values.QualificationCandidate(uuid4(), 7,
            values.manifest_commitment(self.manifest), values.EvaluationEvidence(*[
                self.artifact('fixture-'+n) for n in ('corpus','cohort','grading','floors','results')]),
            now, now-1000, now+60000, None)
        self.signature = values.UnverifiedSignature('fictional-not-verified', 'fictional-key', b'not-a-signature')
        self.verifier = self.artifact('fictional-verifier-observation')

    def cleanup_jobs(self):
        alive = []
        for job in self.jobs:
            job.thread.join(.2)
            if job.thread.is_alive() and job.conn is not None:
                try:
                    job.conn.cancel()
                except psycopg.Error:
                    pass
                job.thread.join(7)
            if job.thread.is_alive():
                alive.append(job.name)
        self.assertEqual(alive, [])

    def now_ms(self):
        return self.admin.execute('SELECT floor(extract(epoch FROM clock_timestamp())*1000)::bigint').fetchone()[0]

    def artifact(self, name):
        return values.ArtifactRef(name, 'fictional-v1', 'a'*64)

    def new_route(self, *, step='u1', model=None, conn=None, rank=0, authority='FOUNDER_RATIFIED'):
        # Unique later fictional dates retain the actual reader's date/id order.
        return (conn or self.route_writer).execute('INSERT INTO spine.ai_model_routing '
            '(step,rank,provider,model_id,model_version,authority,cite,ratified_at) '
            "VALUES(%s,%s,'anthropic',%s,'fictional-v1',%s,%s,"
            "(SELECT COALESCE(max(ratified_at),DATE '2200-01-01')+1 FROM spine.ai_model_routing)) RETURNING routing_id",
            (step,rank,model or 'fictional-'+uuid4().hex,authority,
             'FIXTURE 2026-09-19' if authority=='FOUNDER_RATIFIED' else None)).fetchone()[0]

    def make_manifest(self, *, route_id=None, stage=None):
        route = self.admin.execute('SELECT provider,model_id,model_version FROM spine.ai_model_routing '
                                  'WHERE routing_id=%s', (route_id or self.route_id,)).fetchone()
        settings = values.RequestSettings('anthropic','api.anthropic.com',443,'/v1/messages',True,
                                         'max_tokens',64,True,None,None,4,30)
        scope = values.StageScope(stage or self.stage,self.artifact('fixture-prompt'),
            self.artifact('fixture-schema'),settings,self.artifact('fixture-policy'))
        return values.BackendManifestCandidate(uuid4(),3,scope,*route,'fictional-evaluated','fictional-v1',
            None,None,self.artifact('fixture-identity'),'cloud','fictional-region',
            self.artifact('fixture-retention'),self.artifact('fixture-capability'),
            self.artifact('fixture-policy'),True)

    def owned(self, conn, work, tenant=None):
        with tenancy.tenant_transaction(conn, tenant_id=str(tenant or self.tenant)):
            return work(conn)

    def publish(self, conn=None, candidate=None):
        c = conn or self.issuer
        def work(c):
            store.store_fictional_configuration(c, tenant_id=self.tenant, scope_id=self.scope,
                configuration_id=self.configuration, manifest=self.manifest, routing_id=self.route_id)
            store.publish_fictional_qualification(c, tenant_id=self.tenant,scope_id=self.scope,
                configuration_id=self.configuration,candidate=candidate or self.candidate,
                signature=self.signature,verifier_evidence=self.verifier,expected_epoch=0)
            return store.activate_fictional_configuration(c,tenant_id=self.tenant,scope_id=self.scope,
                stage=self.stage,configuration_id=self.configuration,
                qualification_id=self.candidate.qualification_id,expected_epoch=0)
        return self.owned(c, work)

    def read(self, conn=None, stages=None):
        return self.owned(conn or self.reader, lambda c: store.read_fictional_current_locked(c,
            tenant_id=self.tenant,scope_id=self.scope,stages=stages or (self.stage,)))

    def withdraw(self, conn=None, expected_epoch=1):
        return self.owned(conn or self.issuer,lambda c:store.withdraw_fictional_qualification(c,
            tenant_id=self.tenant,scope_id=self.scope,qualification_id=self.candidate.qualification_id,
            expected_epoch=expected_epoch,reason_evidence=self.artifact('fixture-withdrawal')))

    def job(self, dsn, work):
        j=Job(self,dsn,work); self.jobs.append(j)
        self.assertTrue(j.ready.wait(3)); self.assertIsNotNone(j.conn)
        return j

    def done(self, job, error=None):
        self.assertTrue(job.done.wait(7), repr(job.error)); job.thread.join(1)
        self.assertFalse(job.thread.is_alive())
        if error is None:
            if job.error is not None:
                raise job.error
        else:
            self.assertIsInstance(job.error,error)
        return job.result

    def blocked(self, job, owner):
        end=time.monotonic()+3
        while time.monotonic()<end:
            row=self.admin.execute('SELECT pg_blocking_pids(pid),wait_event_type,query '
                'FROM pg_stat_activity WHERE pid=%s',(job.pid,)).fetchone()
            if row and owner.info.backend_pid in row[0] and row[1]=='Lock':
                print('QUALIFICATION_BLOCKED '+json.dumps(dict(waiter=job.pid,
                    blocker=owner.info.backend_pid,query=row[2][:120])),flush=True)
                return
            self.assertFalse(job.done.is_set(),repr(job.error)); time.sleep(.02)
        self.fail('No actual PostgreSQL blocker was observed.')

    def test_absent_and_production_refuse_exact_fictional_roundtrip(self):
        with self.assertRaises(store.QualificationUnavailable): self.read()
        for fn in (store.publish_configuration,store.publish_qualification,store.read_current_locked):
            with self.assertRaises(store.ProductionQualificationUnavailable): fn()
        self.assertEqual(self.publish(),1)
        result,=self.read()
        self.assertEqual((result.scope_id,result.stage,result.configuration_epoch,result.authorization_epoch,
            result.candidate_generation),(self.scope,'u1',1,1,7))
        self.assertEqual(values.manifest_bytes(result.manifest),values.manifest_bytes(self.manifest))
        self.assertEqual(values.envelope_bytes(result.qualification,result.signature),
                         values.envelope_bytes(self.candidate,self.signature))
        self.assertEqual(result.verifier_evidence,self.verifier)
        self.assertEqual(result.evidence_kind,'fictional-unverified')

    def test_withdraw_republish_keeps_signed_generation_and_monotone_authorization(self):
        self.publish(); before,=self.read()
        self.assertEqual(self.withdraw(),2)
        with self.assertRaises(store.QualificationUnavailable): self.read()
        again=self.owned(self.issuer,lambda c:store.publish_fictional_qualification(c,
            tenant_id=self.tenant,scope_id=self.scope,configuration_id=self.configuration,
            candidate=self.candidate,signature=self.signature,verifier_evidence=self.verifier,expected_epoch=2))
        self.assertEqual(again,3); after,=self.read()
        self.assertEqual(after.candidate_generation,7)
        self.assertNotEqual(after.authorization_epoch,before.authorization_epoch)
        history=self.admin.execute('SELECT authorization_epoch,state,candidate_generation '
            'FROM spine.inference_qualification_transitions WHERE scope_id=%s ORDER BY authorization_epoch',
            (self.scope,)).fetchall()
        self.assertEqual(history,[(1,'active',7),(2,'withdrawn',7),(3,'active',7)])

    def test_configuration_replacement_history_reset_and_orphan_refuse(self):
        self.publish()
        old_configuration=self.configuration
        self.configuration=uuid4(); self.manifest=replace(self.manifest,version=4)
        self.candidate=replace(self.candidate,qualification_id=uuid4(),
            manifest_commitment=values.manifest_commitment(self.manifest))
        self.owned(self.issuer,lambda c:store.store_fictional_configuration(c,tenant_id=self.tenant,
            scope_id=self.scope,configuration_id=self.configuration,manifest=self.manifest,routing_id=self.route_id))
        self.owned(self.issuer,lambda c:store.publish_fictional_qualification(c,tenant_id=self.tenant,
            scope_id=self.scope,configuration_id=self.configuration,candidate=self.candidate,signature=self.signature,
            verifier_evidence=self.verifier,expected_epoch=0))
        self.assertEqual(self.owned(self.issuer,lambda c:store.activate_fictional_configuration(c,
            tenant_id=self.tenant,scope_id=self.scope,stage=self.stage,configuration_id=self.configuration,
            qualification_id=self.candidate.qualification_id,expected_epoch=1)),2)
        with self.assertRaises(store.QualificationUnavailable):
            self.owned(self.issuer,lambda c:store.activate_fictional_configuration(c,
                tenant_id=self.tenant,scope_id=self.scope,stage=self.stage,configuration_id=self.configuration,
                qualification_id=self.candidate.qualification_id,expected_epoch=1))
        # Reach the actual head guard: valid source admission and a shape-valid
        # empty head ensure neither missing-fence nor CHECK failure can mask it.
        with self.assertRaises(psycopg.Error) as reset:
            def reset_head(c):
                fence.enter_security_admission(c,tenant_id=self.tenant)
                c.execute('UPDATE spine.inference_configuration_heads SET configuration_epoch=0, '
                    'configuration_id=NULL,qualification_id=NULL WHERE scope_id=%s AND stage=%s',
                    (self.scope,self.stage))
            self.owned(self.issuer,reset_head)
        self.assertEqual(reset.exception.diag.message_primary,
                         'Configuration head must advance to its new transition')
        for sql,args in (
            ('DELETE FROM spine.inference_configurations WHERE scope_id=%s',(self.scope,)),
            ('TRUNCATE spine.inference_qualification_transitions',()),
            ('UPDATE spine.inference_qualifications SET candidate_generation=8 WHERE scope_id=%s',(self.scope,)),
        ):
            with self.assertRaises(psycopg.Error):
                self.owned(self.issuer,lambda c:c.execute(sql,args))
        with self.assertRaises(psycopg.Error):
            def orphan(c):
                fence.enter_security_admission(c,tenant_id=self.tenant)
                c.execute('INSERT INTO spine.inference_configuration_transitions '
                    '(scope_id,stage,configuration_epoch,configuration_id,qualification_id) VALUES(%s,%s,3,%s,%s)',
                    (self.scope,self.stage,self.configuration,self.candidate.qualification_id))
            self.owned(self.issuer,orphan)
        self.assertEqual(self.read()[0].configuration_epoch,2)
        self.assertEqual(self.read()[0].manifest.version,4)
        self.assertEqual(self.admin.execute('SELECT configuration_id FROM spine.inference_configuration_transitions '
            'WHERE scope_id=%s ORDER BY configuration_epoch',(self.scope,)).fetchall(),
            [(old_configuration,),(self.configuration,)])

    def test_real_roles_scope_and_actual_owner_boundary(self):
        self.publish()
        for table in ('inference_qualification_scopes','inference_configurations','inference_qualifications',
                      'inference_configuration_heads','inference_qualification_heads'):
            self.assertEqual(self.reader.execute("SELECT relrowsecurity,relforcerowsecurity,"
                "pg_has_role(current_user,relowner,'MEMBER') FROM pg_class WHERE oid=%s::regclass",
                ('spine.'+table,)).fetchone(),(True,True,False))
        other_scope=uuid4()
        self.admin.execute('INSERT INTO spine.inference_qualification_scopes(scope_id,tenant_id,issuer_role) '
            'VALUES(%s,%s,%s)',(other_scope,self.foreign,'qual_fixture_other'))
        self.assertEqual(self.owned(self.other,lambda c:store.store_fictional_configuration(c,
            tenant_id=self.foreign,scope_id=other_scope,configuration_id=self.configuration,
            manifest=self.manifest,routing_id=self.route_id),tenant=self.foreign),self.configuration)
        for role in (self.reader,self.other):
            with self.assertRaises(psycopg.Error):
                self.owned(role,lambda c:store.withdraw_fictional_qualification(c,
                    tenant_id=self.tenant,scope_id=self.scope,qualification_id=self.candidate.qualification_id,
                    expected_epoch=1,reason_evidence=self.artifact('fixture-foreign')))
        for sql in ('UPDATE spine.inference_routing_revision SET revision=0',
                    'DELETE FROM spine.inference_qualification_scopes',
                    "SET ROLE qual_fixture_issuer"):
            with self.assertRaises(psycopg.Error): self.reader.execute(sql)
        with self.assertRaises(store.QualificationUnavailable):
            self.owned(self.reader,lambda c:store.read_fictional_current_locked(c,
                tenant_id=self.foreign,scope_id=self.scope,stages=('u1',)),tenant=self.foreign)
        with self.assertRaises(tenancy.TenantContextError):
            store.read_fictional_current_locked(self.reader,tenant_id=self.tenant,scope_id=self.scope,stages=('u1',))
        with self.reader.transaction():
            self.reader.execute("SELECT set_config('app.tenant_id',%s,true)",(str(self.tenant),))
            with self.assertRaises(tenancy.TenantContextError):
                store.read_fictional_current_locked(self.reader,tenant_id=self.tenant,scope_id=self.scope,stages=('u1',))

    def test_actual_routing_insert_exact_step_and_wildcard_invalidate(self):
        self.publish(); self.new_route(step=None)
        self.assertEqual(self.read()[0].routing_id,self.route_id)  # exact beats wildcard
        self.new_route(step='u1',rank=1); self.new_route(step='u1',authority='SEED')
        self.assertEqual(self.read()[0].routing_id,self.route_id)
        self.new_route(step='u1')
        with self.assertRaises(store.QualificationUnavailable): self.read()
        # A genuinely wildcard-selected second stage is invalidated by a later wildcard.
        self.stage='u8'; self.route_id=self.new_route(step=None)
        self.configuration=uuid4(); self.manifest=self.make_manifest(stage='u8')
        self.candidate=replace(self.candidate,qualification_id=uuid4(),
            manifest_commitment=values.manifest_commitment(self.manifest))
        self.publish(); self.assertEqual(self.read()[0].routing_id,self.route_id)
        self.new_route(step=None)
        with self.assertRaises(store.QualificationUnavailable): self.read()
        with self.assertRaises(psycopg.Error):
            self.admin.execute("UPDATE spine.ai_model_routing SET model_id='fictional-replacement' WHERE routing_id=%s",
                               (self.route_id,))

    def test_both_current_read_and_withdrawal_commit_orders(self):
        self.publish()
        with tenancy.tenant_transaction(self.reader,tenant_id=str(self.tenant)):
            first=store.read_fictional_current_locked(self.reader,tenant_id=self.tenant,
                scope_id=self.scope,stages=('u1',))
            job=self.job(self.issuer_dsn,lambda c:self.withdraw(c))
            self.blocked(job,self.reader); self.assertEqual(first[0].authorization_epoch,1)
        self.assertEqual(self.done(job),2)
        with self.assertRaises(store.QualificationUnavailable): self.read()
        self.owned(self.issuer,lambda c:store.publish_fictional_qualification(c,
            tenant_id=self.tenant,scope_id=self.scope,configuration_id=self.configuration,
            candidate=self.candidate,signature=self.signature,verifier_evidence=self.verifier,expected_epoch=2))
        with tenancy.tenant_transaction(self.issuer,tenant_id=str(self.tenant)):
            store.withdraw_fictional_qualification(self.issuer,tenant_id=self.tenant,
                scope_id=self.scope,qualification_id=self.candidate.qualification_id,
                expected_epoch=3,reason_evidence=self.artifact('fixture-withdrawal'))
            job=self.job(self.reader_dsn,lambda c:self.read(c)); self.blocked(job,self.issuer)
        self.done(job,store.QualificationUnavailable)

    def test_both_actual_route_insert_and_current_read_lock_orders(self):
        self.publish()
        with self.route_writer.transaction():
            self.new_route(step='u1',conn=self.route_writer)
            with self.assertRaises(psycopg.errors.LockNotAvailable): self.read()
        with self.assertRaises(store.QualificationUnavailable): self.read()
        # Reconfigure this scope to the actually current route before the converse schedule.
        self.route_id=self.new_route(step='u1'); self.configuration=uuid4(); self.manifest=self.make_manifest()
        self.candidate=replace(self.candidate,qualification_id=uuid4(),
            manifest_commitment=values.manifest_commitment(self.manifest))
        self.owned(self.issuer,lambda c:store.store_fictional_configuration(c,tenant_id=self.tenant,
            scope_id=self.scope,configuration_id=self.configuration,manifest=self.manifest,routing_id=self.route_id))
        self.owned(self.issuer,lambda c:store.publish_fictional_qualification(c,tenant_id=self.tenant,
            scope_id=self.scope,configuration_id=self.configuration,candidate=self.candidate,signature=self.signature,
            verifier_evidence=self.verifier,expected_epoch=0))
        self.owned(self.issuer,lambda c:store.activate_fictional_configuration(c,tenant_id=self.tenant,
            scope_id=self.scope,stage='u1',configuration_id=self.configuration,
            qualification_id=self.candidate.qualification_id,expected_epoch=1))
        with tenancy.tenant_transaction(self.reader,tenant_id=str(self.tenant)):
            store.read_fictional_current_locked(self.reader,tenant_id=self.tenant,scope_id=self.scope,stages=('u1',))
            job=self.job(self.router_dsn,lambda c:self.new_route(step='u1',conn=c))
            self.blocked(job,self.reader)
        self.assertIsInstance(self.done(job),int)
        with self.assertRaises(store.QualificationUnavailable): self.read()

    def test_nowait_unwinds_complete_owner_and_releases_tenant_fence(self):
        self.publish()
        with self.issuer.transaction():
            # Explicit fixture-only global row-lock holder: no source owner yet.
            # Its real RLS tenant and actual row are checked, not inferred.
            self.issuer.execute("SELECT set_config('app.tenant_id',%s,true)",(str(self.tenant),))
            row=self.issuer.execute('SELECT authorization_epoch FROM spine.inference_qualification_heads '
                'WHERE scope_id=%s AND qualification_id=%s FOR UPDATE',
                (self.scope,self.candidate.qualification_id)).fetchone()
            self.assertEqual(row,(1,))
            with self.assertRaises(psycopg.errors.LockNotAvailable): self.read()
            # Independent ordinary connection proves the reader did not retain source X.
            self.owned(self.other,lambda c:fence.enter_security_admission(c,tenant_id=self.tenant))
        self.assertEqual(self.read()[0].authorization_epoch,1)

    def test_expiry_after_real_source_wait_and_not_before(self):
        self.candidate=replace(self.candidate,expires_at_ms=self.now_ms()+1800)
        self.publish()
        with tenancy.tenant_transaction(self.issuer,tenant_id=str(self.tenant)):
            fence.enter_security_admission(self.issuer,tenant_id=self.tenant)
            job=self.job(self.reader_dsn,lambda c:self.read(c)); self.blocked(job,self.issuer)
            self.assertLess(self.now_ms(),self.candidate.expires_at_ms)
            remaining=max(0,(self.candidate.expires_at_ms-self.now_ms())/1000)+.1
            self.admin.execute('SELECT pg_sleep(%s)',(remaining,))
        self.done(job,store.QualificationUnavailable)
        self.candidate=replace(self.candidate,generation=8,issued_at_ms=self.now_ms(),
            not_before_ms=self.now_ms()+30000,expires_at_ms=self.now_ms()+60000)
        self.owned(self.issuer,lambda c:store.publish_fictional_qualification(c,
            tenant_id=self.tenant,scope_id=self.scope,configuration_id=self.configuration,
            candidate=self.candidate,signature=self.signature,verifier_evidence=self.verifier,expected_epoch=1))
        with self.assertRaises(store.QualificationUnavailable): self.read()

    def test_real_insert_commit_faults_and_malformed_stored_candidate_refuse(self):
        for name,sqlstate in (('qual-fixture-insert-fault','PX981'),('qual-fixture-commit-fault','PX982')):
            self.issuer.execute("SELECT set_config('application_name',%s,false)",(name,))
            try:
                with self.assertRaises(psycopg.Error) as caught: self.publish()
                self.assertEqual(caught.exception.sqlstate,sqlstate)
            finally:
                self.issuer.execute("RESET application_name")
            self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.inference_configurations WHERE scope_id=%s',
                (self.scope,)).fetchone(),(0,))
            with self.assertRaises(store.QualificationUnavailable): self.read()
        self.publish(); original=self.read()[0]
        # Fixture issuer inserts a new immutable malformed record; no immutable record is edited.
        bad=uuid4()
        def malformed(c):
            fence.enter_security_admission(c,tenant_id=self.tenant)
            c.execute('INSERT INTO spine.inference_configurations '
                '(scope_id,configuration_id,stage,routing_id,manifest_bytes) VALUES(%s,%s,%s,%s,%s)',
                (self.scope,bad,'u1',self.route_id,b'{}'))
            store.activate_fictional_configuration(c,tenant_id=self.tenant,scope_id=self.scope,
                stage='u1',configuration_id=bad,qualification_id=self.candidate.qualification_id,expected_epoch=1)
        with self.assertRaises(store.QualificationUnavailable): self.owned(self.issuer,malformed)
        after=self.read()[0]
        self.assertEqual((after.configuration_id,after.configuration_epoch,after.authorization_epoch),
                         (original.configuration_id,original.configuration_epoch,original.authorization_epoch))
        # Independent retained bad-byte cases. Each new scope first passes a
        # real current read. Direct issuer SQL then makes coherent references
        # current without calling the activation parser under test above.
        saved=(self.scope,self.configuration,self.manifest,self.candidate)
        try:
            for bad_kind in ('manifest','envelope'):
                with self.subTest(current_read_bytes=bad_kind):
                    self.scope=uuid4(); self.configuration=uuid4()
                    self.manifest=replace(saved[2],manifest_id=uuid4())
                    self.candidate=replace(saved[3],qualification_id=uuid4(),
                        manifest_commitment=values.manifest_commitment(self.manifest))
                    self.admin.execute('INSERT INTO spine.inference_qualification_scopes '
                        '(scope_id,tenant_id,issuer_role) VALUES(%s,%s,%s)',
                        (self.scope,self.tenant,'qual_fixture_issuer'))
                    self.publish(); valid=self.read()[0]
                    self.assertEqual((valid.configuration_id,valid.configuration_epoch,
                        valid.authorization_epoch,valid.qualification.qualification_id),
                        (self.configuration,1,1,self.candidate.qualification_id))
                    prior_configuration=self.admin.execute('SELECT * FROM spine.inference_configurations '
                        'WHERE scope_id=%s AND configuration_id=%s',(self.scope,self.configuration)).fetchone()
                    prior_qualification=self.admin.execute('SELECT * FROM spine.inference_qualifications '
                        'WHERE scope_id=%s AND qualification_id=%s AND candidate_generation=%s',
                        (self.scope,self.candidate.qualification_id,self.candidate.generation)).fetchone()
                    prior_transition=self.admin.execute('SELECT * FROM spine.inference_configuration_transitions '
                        'WHERE scope_id=%s AND stage=%s AND configuration_epoch=1',(self.scope,self.stage)).fetchone()
                    bad_configuration=uuid4(); bad_manifest=replace(self.manifest,manifest_id=uuid4(),version=4)
                    bad_qualification=replace(self.candidate,qualification_id=uuid4(),generation=8,
                        manifest_commitment=values.manifest_commitment(bad_manifest))
                    manifest_raw=b'{}' if bad_kind=='manifest' else values.manifest_bytes(bad_manifest)
                    envelope_raw=b'{}' if bad_kind=='envelope' else values.envelope_bytes(bad_qualification,self.signature)
                    def install_bad_current(c):
                        fence.enter_security_admission(c,tenant_id=self.tenant)
                        c.execute('SELECT spine.lock_fictional_inference_routing(%s)',(self.scope,))
                        self.assertEqual(c.execute('SELECT configuration_epoch FROM spine.inference_configuration_heads '
                            'WHERE scope_id=%s AND stage=%s FOR UPDATE',
                            (self.scope,self.stage)).fetchone(),(1,))
                        c.execute('INSERT INTO spine.inference_configurations '
                            '(scope_id,configuration_id,stage,routing_id,manifest_bytes) VALUES(%s,%s,%s,%s,%s)',
                            (self.scope,bad_configuration,self.stage,self.route_id,manifest_raw))
                        c.execute('INSERT INTO spine.inference_qualification_heads(scope_id,qualification_id) VALUES(%s,%s)',
                            (self.scope,bad_qualification.qualification_id))
                        c.execute('INSERT INTO spine.inference_qualifications '
                            '(scope_id,qualification_id,candidate_generation,configuration_id,envelope_bytes,'
                            'verifier_name,verifier_version,verifier_sha256) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
                            (self.scope,bad_qualification.qualification_id,bad_qualification.generation,
                             bad_configuration,envelope_raw,self.verifier.name,self.verifier.version,self.verifier.sha256))
                        c.execute('INSERT INTO spine.inference_qualification_transitions '
                            '(scope_id,qualification_id,authorization_epoch,candidate_generation,state,reason_name,reason_version,reason_sha256) '
                            "VALUES(%s,%s,1,%s,'active',%s,%s,%s)",(self.scope,bad_qualification.qualification_id,
                             bad_qualification.generation,self.verifier.name,self.verifier.version,self.verifier.sha256))
                        c.execute("UPDATE spine.inference_qualification_heads SET authorization_epoch=1,candidate_generation=%s,state='active' "
                            'WHERE scope_id=%s AND qualification_id=%s',
                            (bad_qualification.generation,self.scope,bad_qualification.qualification_id))
                        c.execute('INSERT INTO spine.inference_configuration_transitions '
                            '(scope_id,stage,configuration_epoch,configuration_id,qualification_id) VALUES(%s,%s,2,%s,%s)',
                            (self.scope,self.stage,bad_configuration,bad_qualification.qualification_id))
                        c.execute('UPDATE spine.inference_configuration_heads SET configuration_epoch=2,configuration_id=%s,qualification_id=%s '
                            'WHERE scope_id=%s AND stage=%s',
                            (bad_configuration,bad_qualification.qualification_id,self.scope,self.stage))
                    self.owned(self.issuer,install_bad_current)
                    # Prove that the exact joined rows exist and were made current;
                    # an absent/incoherent FK cannot satisfy the parser refusal.
                    observed=self.admin.execute('SELECT c.configuration_id,h.configuration_epoch,q.qualification_id,'
                        'q.candidate_generation,q.configuration_id FROM spine.inference_configuration_heads h '
                        'JOIN spine.inference_configurations c ON c.scope_id=h.scope_id AND c.configuration_id=h.configuration_id '
                        'JOIN spine.inference_qualification_heads qh ON qh.scope_id=h.scope_id AND qh.qualification_id=h.qualification_id '
                        'JOIN spine.inference_qualifications q ON q.scope_id=qh.scope_id AND q.qualification_id=qh.qualification_id '
                        'AND q.candidate_generation=qh.candidate_generation '
                        "WHERE h.scope_id=%s AND h.stage=%s AND qh.state='active'",(self.scope,self.stage)).fetchone()
                    self.assertEqual(observed,(bad_configuration,2,bad_qualification.qualification_id,8,bad_configuration))
                    with self.assertRaises(store.QualificationUnavailable) as malformed_current:
                        self.read()
                    self.assertEqual(str(malformed_current.exception),
                        'Fictional configuration bytes are unavailable.' if bad_kind=='manifest'
                        else 'Fictional qualification bytes are unavailable.')
                    self.assertEqual(self.admin.execute('SELECT * FROM spine.inference_configurations '
                        'WHERE scope_id=%s AND configuration_id=%s',(self.scope,self.configuration)).fetchone(),prior_configuration)
                    self.assertEqual(self.admin.execute('SELECT * FROM spine.inference_qualifications '
                        'WHERE scope_id=%s AND qualification_id=%s AND candidate_generation=%s',
                        (self.scope,self.candidate.qualification_id,self.candidate.generation)).fetchone(),prior_qualification)
                    self.assertEqual(self.admin.execute('SELECT * FROM spine.inference_configuration_transitions '
                        'WHERE scope_id=%s AND stage=%s AND configuration_epoch=1',(self.scope,self.stage)).fetchone(),prior_transition)
        finally:
            self.scope,self.configuration,self.manifest,self.candidate=saved
        self.assertEqual(self.read()[0].configuration_id,original.configuration_id)
        # Direct fixture-issuer robustness control: canonical but incoherent
        # candidate bytes cannot become current merely through SQL references.
        bad_candidate=replace(self.candidate,generation=8,manifest_commitment='b'*64)
        def wrong_binding(c):
            fence.enter_security_admission(c,tenant_id=self.tenant)
            c.execute('INSERT INTO spine.inference_qualifications '
                '(scope_id,qualification_id,candidate_generation,configuration_id,envelope_bytes,'
                'verifier_name,verifier_version,verifier_sha256) VALUES(%s,%s,8,%s,%s,%s,%s,%s)',
                (self.scope,self.candidate.qualification_id,self.configuration,
                 values.envelope_bytes(bad_candidate,self.signature),
                 self.verifier.name,self.verifier.version,self.verifier.sha256))
            c.execute('INSERT INTO spine.inference_qualification_transitions '
                '(scope_id,qualification_id,authorization_epoch,candidate_generation,state,reason_name,reason_version,reason_sha256) '
                "VALUES(%s,%s,2,8,'active',%s,%s,%s)",(self.scope,self.candidate.qualification_id,
                 self.verifier.name,self.verifier.version,self.verifier.sha256))
            c.execute("UPDATE spine.inference_qualification_heads SET authorization_epoch=2,candidate_generation=8,state='active' "
                'WHERE scope_id=%s AND qualification_id=%s',(self.scope,self.candidate.qualification_id))
        self.owned(self.issuer,wrong_binding)
        with self.assertRaises(store.QualificationUnavailable): self.read()
        self.assertEqual(bytes(self.admin.execute('SELECT envelope_bytes FROM spine.inference_qualifications '
            'WHERE scope_id=%s AND qualification_id=%s AND candidate_generation=7',
            (self.scope,self.candidate.qualification_id)).fetchone()[0]),
            values.envelope_bytes(self.candidate,self.signature))

    def multistage_fixture(self, *, published=('u1', 'u3', 'u8')):
        scope = uuid4()
        self.admin.execute('INSERT INTO spine.inference_qualification_scopes '
            '(scope_id,tenant_id,issuer_role) VALUES(%s,%s,%s)',
            (scope,self.tenant,'qual_fixture_issuer'))
        # Both exact rows precede the newer wildcard: precedence must win over
        # its later ratification date. No exact U8 is manufactured or deleted.
        routes = {'u1': self.route_id, 'u3': self.new_route(step='u3'), 'u8': self.new_route(step=None)}
        now = self.now_ms()
        subjects = {}
        for step in ('u1', 'u3', 'u8'):
            manifest = self.make_manifest(route_id=routes[step], stage=step)
            candidate = replace(self.candidate, qualification_id=uuid4(),
                manifest_commitment=values.manifest_commitment(manifest),
                issued_at_ms=now, not_before_ms=now-1000, expires_at_ms=now+60000)
            subjects[step] = dict(configuration=uuid4(), route=routes[step],
                                  manifest=manifest, candidate=candidate)
        for step in published:
            self.assertEqual(self.publish_multistage_subject(scope,step,subjects[step]),1)
        return scope,subjects

    def publish_multistage_subject(self, scope, step, subject):
        def write(c):
            store.store_fictional_configuration(c,tenant_id=self.tenant,scope_id=scope,
                configuration_id=subject['configuration'],manifest=subject['manifest'],routing_id=subject['route'])
            store.publish_fictional_qualification(c,tenant_id=self.tenant,scope_id=scope,
                configuration_id=subject['configuration'],candidate=subject['candidate'],
                signature=self.signature,verifier_evidence=self.verifier,expected_epoch=0)
            return store.activate_fictional_configuration(c,tenant_id=self.tenant,scope_id=scope,
                stage=step,configuration_id=subject['configuration'],
                qualification_id=subject['candidate'].qualification_id,expected_epoch=0)
        return self.owned(self.issuer,write)

    def read_multistage(self, scope, stages=('u8', 'u1', 'u3')):
        return self.owned(self.reader,lambda c:store.read_fictional_current_locked(c,
            tenant_id=self.tenant,scope_id=scope,stages=stages))

    def assert_multistage(self, scope, subjects, result, *, stages=('u1', 'u3', 'u8'), authorization=None):
        authorization = authorization or {}
        self.assertEqual(tuple(v.stage for v in result),stages)
        self.assertEqual(len({v.checked_at_ms for v in result}),1)
        revision = self.admin.execute('SELECT revision FROM spine.inference_routing_revision').fetchone()[0]
        for value in result:
            expected = subjects[value.stage]
            self.assertEqual((value.scope_id,value.configuration_id,value.configuration_epoch,
                value.authorization_epoch,value.candidate_generation,value.routing_id,value.routing_revision),
                (scope,expected['configuration'],1,authorization.get(value.stage,1),
                 expected['candidate'].generation,expected['route'],revision))
            self.assertEqual(values.manifest_bytes(value.manifest),values.manifest_bytes(expected['manifest']))
            self.assertEqual(values.envelope_bytes(value.qualification,value.signature),
                             values.envelope_bytes(expected['candidate'],self.signature))
            self.assertEqual(value.verifier_evidence,self.verifier)
            self.assertEqual(value.evidence_kind,'fictional-unverified')

    def assert_multistage_refused(self, scope, message=None):
        returned = []
        with self.assertRaises(store.QualificationUnavailable) as caught:
            returned.append(self.read_multistage(scope))
        self.assertEqual(returned,[])  # No valid prefix escapes a later-stage failure.
        self.assertEqual(self.reader.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
        if message is not None:
            self.assertEqual(str(caught.exception),message)

    def test_multistage_unsorted_routes_withdrawal_and_same_candidate_epoch(self):
        scope,subjects = self.multistage_fixture()
        before = self.read_multistage(scope)
        self.assert_multistage(scope,subjects,before)
        self.assertEqual([self.admin.execute('SELECT step FROM spine.ai_model_routing WHERE routing_id=%s',
            (subjects[s]['route'],)).fetchone()[0] for s in ('u1','u3','u8')],['u1','u3',None])
        # Still newer irrelevant rows must not displace exact rank-zero ratification.
        self.new_route(step='u3',rank=1)
        self.new_route(step='u1',authority='SEED')
        self.assert_multistage(scope,subjects,self.read_multistage(scope))
        subject = subjects['u3']
        retained = values.envelope_bytes(subject['candidate'],self.signature)
        self.assertEqual(self.owned(self.issuer,lambda c:store.withdraw_fictional_qualification(c,
            tenant_id=self.tenant,scope_id=scope,qualification_id=subject['candidate'].qualification_id,
            expected_epoch=1,reason_evidence=self.artifact('fixture-multistage-withdrawal'))),2)
        self.assert_multistage_refused(scope)
        self.assert_multistage(scope,subjects,self.read_multistage(scope,('u8','u1')),stages=('u1','u8'))
        self.assertEqual(self.owned(self.issuer,lambda c:store.publish_fictional_qualification(c,
            tenant_id=self.tenant,scope_id=scope,configuration_id=subject['configuration'],
            candidate=subject['candidate'],signature=self.signature,verifier_evidence=self.verifier,
            expected_epoch=2)),3)
        after = self.read_multistage(scope)
        self.assert_multistage(scope,subjects,after,authorization={'u3':3})
        self.assertEqual(before[1].authorization_epoch,1)
        self.assertEqual(after[1].candidate_generation,before[1].candidate_generation)
        self.assertEqual(bytes(self.admin.execute('SELECT envelope_bytes FROM spine.inference_qualifications '
            'WHERE scope_id=%s AND qualification_id=%s AND candidate_generation=%s',
            (scope,subject['candidate'].qualification_id,subject['candidate'].generation)).fetchone()[0]),retained)
        self.assertEqual(self.admin.execute('SELECT authorization_epoch,state,candidate_generation FROM '
            'spine.inference_qualification_transitions WHERE scope_id=%s AND qualification_id=%s '
            'ORDER BY authorization_epoch',(scope,subject['candidate'].qualification_id)).fetchall(),
            [(1,'active',7),(2,'withdrawn',7),(3,'active',7)])
        print('QUALIFICATION_MULTISTAGE routes_exact_and_wildcard unsorted_to_sorted authorization_1_2_3',flush=True)

    def test_multistage_missing_expired_and_not_yet_valid_refuse_whole_result(self):
        scope,subjects = self.multistage_fixture(published=('u1','u3'))
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.inference_configuration_heads '
            "WHERE scope_id=%s AND stage='u8'",(scope,)).fetchone()[0],0)
        self.assert_multistage_refused(scope)
        self.assert_multistage(scope,subjects,self.read_multistage(scope,('u3','u1')),stages=('u1','u3'))
        subject = subjects['u8']
        now = self.now_ms()
        subject['candidate'] = replace(subject['candidate'],issued_at_ms=now,
            not_before_ms=now-1000,expires_at_ms=now+1800)
        self.assertEqual(self.publish_multistage_subject(scope,'u8',subject),1)
        self.assert_multistage(scope,subjects,self.read_multistage(scope))
        self.assertLess(self.now_ms(),subject['candidate'].expires_at_ms)
        self.admin.execute('SELECT pg_sleep(%s)',
            (max(0,(subject['candidate'].expires_at_ms-self.now_ms())/1000)+.1,))
        self.assertGreaterEqual(self.now_ms(),subject['candidate'].expires_at_ms)
        self.assert_multistage_refused(scope)
        self.assert_multistage(scope,subjects,self.read_multistage(scope,('u3','u1')),stages=('u1','u3'))
        prior = values.envelope_bytes(subject['candidate'],self.signature)
        now = self.now_ms()
        upcoming = replace(subject['candidate'],generation=8,issued_at_ms=now,
                           not_before_ms=now+30000,expires_at_ms=now+60000)
        self.assertEqual(self.owned(self.issuer,lambda c:store.publish_fictional_qualification(c,
            tenant_id=self.tenant,scope_id=scope,configuration_id=subject['configuration'],
            candidate=upcoming,signature=self.signature,verifier_evidence=self.verifier,expected_epoch=1)),2)
        self.assertLess(self.now_ms(),upcoming.not_before_ms)
        self.assert_multistage_refused(scope)
        self.assert_multistage(scope,subjects,self.read_multistage(scope,('u3','u1')),stages=('u1','u3'))
        self.assertEqual(bytes(self.admin.execute('SELECT envelope_bytes FROM spine.inference_qualifications '
            'WHERE scope_id=%s AND qualification_id=%s AND candidate_generation=7',
            (scope,subject['candidate'].qualification_id)).fetchone()[0]),prior)
        print('QUALIFICATION_MULTISTAGE absent expired_by_actual_db_clock future_interval whole_result_refused',flush=True)

    def test_multistage_malformed_later_stage_keeps_valid_prefix_private(self):
        for bad_kind in ('manifest','envelope'):
            with self.subTest(bad_kind=bad_kind):
                scope,subjects = self.multistage_fixture()
                self.assert_multistage(scope,subjects,self.read_multistage(scope))
                subject = subjects['u8']
                original = self.admin.execute('SELECT manifest_bytes FROM spine.inference_configurations '
                    'WHERE scope_id=%s AND configuration_id=%s',(scope,subject['configuration'])).fetchone()[0]
                bad_configuration = uuid4()
                bad_manifest = replace(subject['manifest'],manifest_id=uuid4(),version=4)
                bad_candidate = replace(subject['candidate'],qualification_id=uuid4(),generation=8,
                    manifest_commitment=values.manifest_commitment(bad_manifest))
                manifest_raw = b'{}' if bad_kind=='manifest' else values.manifest_bytes(bad_manifest)
                envelope_raw = b'{}' if bad_kind=='envelope' else values.envelope_bytes(bad_candidate,self.signature)
                def install(c):
                    # Same ordinary issuer fixture mechanism as retained test10:
                    # new immutable malformed bytes, coherent live references,
                    # actual head transitions; no guard is disabled or bypassed.
                    fence.enter_security_admission(c,tenant_id=self.tenant)
                    c.execute('SELECT spine.lock_fictional_inference_routing(%s)',(scope,))
                    self.assertEqual(c.execute('SELECT configuration_epoch FROM spine.inference_configuration_heads '
                        "WHERE scope_id=%s AND stage='u8' FOR UPDATE",(scope,)).fetchone(),(1,))
                    c.execute('INSERT INTO spine.inference_configurations '
                        '(scope_id,configuration_id,stage,routing_id,manifest_bytes) VALUES(%s,%s,%s,%s,%s)',
                        (scope,bad_configuration,'u8',subject['route'],manifest_raw))
                    c.execute('INSERT INTO spine.inference_qualification_heads(scope_id,qualification_id) VALUES(%s,%s)',
                        (scope,bad_candidate.qualification_id))
                    c.execute('INSERT INTO spine.inference_qualifications '
                        '(scope_id,qualification_id,candidate_generation,configuration_id,envelope_bytes,'
                        'verifier_name,verifier_version,verifier_sha256) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
                        (scope,bad_candidate.qualification_id,8,bad_configuration,envelope_raw,
                         self.verifier.name,self.verifier.version,self.verifier.sha256))
                    c.execute('INSERT INTO spine.inference_qualification_transitions '
                        '(scope_id,qualification_id,authorization_epoch,candidate_generation,state,reason_name,reason_version,reason_sha256) '
                        "VALUES(%s,%s,1,8,'active',%s,%s,%s)",(scope,bad_candidate.qualification_id,
                         self.verifier.name,self.verifier.version,self.verifier.sha256))
                    c.execute("UPDATE spine.inference_qualification_heads SET authorization_epoch=1,candidate_generation=8,state='active' "
                        'WHERE scope_id=%s AND qualification_id=%s',(scope,bad_candidate.qualification_id))
                    c.execute('INSERT INTO spine.inference_configuration_transitions '
                        '(scope_id,stage,configuration_epoch,configuration_id,qualification_id) VALUES(%s,%s,2,%s,%s)',
                        (scope,'u8',bad_configuration,bad_candidate.qualification_id))
                    c.execute('UPDATE spine.inference_configuration_heads SET configuration_epoch=2,configuration_id=%s,qualification_id=%s '
                        "WHERE scope_id=%s AND stage='u8'",(bad_configuration,bad_candidate.qualification_id,scope))
                self.owned(self.issuer,install)
                joined = self.admin.execute('SELECT c.configuration_id,h.configuration_epoch,q.qualification_id,'
                    'q.candidate_generation,q.configuration_id,c.manifest_bytes,q.envelope_bytes '
                    'FROM spine.inference_configuration_heads h JOIN spine.inference_configurations c '
                    'ON c.scope_id=h.scope_id AND c.configuration_id=h.configuration_id '
                    'JOIN spine.inference_qualification_heads qh ON qh.scope_id=h.scope_id AND qh.qualification_id=h.qualification_id '
                    'JOIN spine.inference_qualifications q ON q.scope_id=qh.scope_id AND q.qualification_id=qh.qualification_id '
                    "AND q.candidate_generation=qh.candidate_generation WHERE h.scope_id=%s AND h.stage='u8' AND qh.state='active'",
                    (scope,)).fetchone()
                self.assertEqual(joined[:5],(bad_configuration,2,bad_candidate.qualification_id,8,bad_configuration))
                self.assertEqual(tuple(bytes(v) for v in joined[5:]),(manifest_raw,envelope_raw))
                self.assert_multistage_refused(scope,'Fictional configuration bytes are unavailable.'
                    if bad_kind=='manifest' else 'Fictional qualification bytes are unavailable.')
                self.assert_multistage(scope,subjects,self.read_multistage(scope,('u3','u1')),stages=('u1','u3'))
                self.assertEqual(self.admin.execute('SELECT manifest_bytes FROM spine.inference_configurations '
                    'WHERE scope_id=%s AND configuration_id=%s',(scope,subject['configuration'])).fetchone()[0],original)
                print('QUALIFICATION_MULTISTAGE malformed_later_'+bad_kind+' coherent_current_row no_prefix_return',flush=True)

    def test_multistage_nowait_unwinds_prior_head_locks_and_source_owner(self):
        scope,subjects = self.multistage_fixture()
        self.assert_multistage(scope,subjects,self.read_multistage(scope))
        with self.issuer.transaction():
            # Fixture-only holder of the later sorted configuration head. It
            # owns no tenant fence, so the actual reader reaches the NOWAIT loop.
            self.issuer.execute("SELECT set_config('app.tenant_id',%s,true)",(str(self.tenant),))
            self.assertEqual(self.issuer.execute('SELECT configuration_epoch FROM spine.inference_configuration_heads '
                "WHERE scope_id=%s AND stage='u8' FOR UPDATE",(scope,)).fetchone(),(1,))
            self.assert_multistage(scope,subjects,self.read_multistage(scope,('u3','u1')),stages=('u1','u3'))
            with self.assertRaises(psycopg.errors.LockNotAvailable) as caught:
                self.read_multistage(scope)
            self.assertEqual(caught.exception.sqlstate,'55P03')
            self.assertEqual(self.reader.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
            def independently_reacquire(c):
                fence.enter_security_admission(c,tenant_id=self.tenant)
                return c.execute('SELECT stage,configuration_epoch FROM spine.inference_configuration_heads '
                    "WHERE scope_id=%s AND stage IN ('u1','u3') ORDER BY stage FOR UPDATE NOWAIT",
                    (scope,)).fetchall()
            self.assertEqual(self.owned(self.other,independently_reacquire),[('u1',1),('u3',1)])
        self.assert_multistage(scope,subjects,self.read_multistage(scope))
        print('QUALIFICATION_MULTISTAGE later_head_nowait whole_owner_unwound independent_fence_and_heads',flush=True)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(QualificationStoreContracts(name) for name in METHODS)
