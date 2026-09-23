"""Finite real-role storage/association tests; no pipeline/provider or authority."""
import json
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb
import pass_input_contracts as bootstrap
from packages.spine import tenancy
from packages.spine.understand import pass_basis as basis, prompts, runs
from packages.spine.store import fold
import appeal_security_fence as fence

METHODS = (
    'test_actual_run_map_pending_sealed_erasure_and_exact_retry',
    'test_new_incomplete_and_unavailable_starts_never_fall_back',
    'test_run_association_refuses_splicing_mutation_and_unavailable_capture',
    'test_source_changes_retain_actual_history_but_self_effects_do_not_stale',
    'test_finalization_insert_and_commit_faults_preserve_runs_and_original_retry',
    'test_taxonomy_both_writer_orders_unwind_or_read_fresh_without_new_runs',
    'test_supersession_and_late_observation_both_source_lock_orders',
    'test_pending_identity_reservation_survives_same_transaction_erasure_race',
    'test_owner_privileges_and_original_prose_are_not_persisted',
)


def configure(*, admin_dsn, app_dsn):
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-pass-capture')):
        v = urlparse(dsn)
        if (v.scheme != 'postgresql' or v.hostname != '127.0.0.1' or v.port != 9870
                or v.path != '/postgres' or v.fragment or v.username != user or v.password != password
                or parse_qsl(v.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the fictional pass-basis 9870 fixture.')
    # Reuse only the existing test bootstrap, not its ten test bodies or its
    # separately fixed-port configure entry. No product callable is replaced.
    bootstrap._CONFIG = admin_dsn, app_dsn


class Job:
    def __init__(self, owner, work):
        self.conn = None
        self.result = self.error = None
        self.ready, self.done = threading.Event(), threading.Event()
        def run():
            try:
                self.conn = owner.connect(owner.app_dsn)
                self.pid = self.conn.info.backend_pid
                self.ready.set()
                self.result = owner.owned(self.conn, work)
            except BaseException as exc:
                self.error = exc
            finally:
                self.ready.set()
                if self.conn is not None:
                    self.conn.close()
                self.done.set()
        self.thread = threading.Thread(target=run, daemon=False, name='fictional-pass-basis')
        self.thread.start()


class PassBasisContracts(bootstrap.PassInputContracts):
    def setUp(self):
        super().setUp()
        self.pass_jobs = []
        self.addCleanup(self.cleanup_pass_jobs)
        self.eraser = self.connect(make_conninfo(self.app_dsn, user='pass_fixture_eraser',
                                               password='fictional-pass-eraser'))
        self.addCleanup(self.eraser.close)
        self.racer = self.connect(make_conninfo(self.app_dsn, user='pass_fixture_race',
                                              password='fictional-pass-race'))
        self.addCleanup(self.racer.close)
        self.assertEqual(self.eraser.execute('SELECT current_user,rolsuper,rolbypassrls '
            'FROM pg_roles WHERE rolname=current_user').fetchone(), ('pass_fixture_eraser', False, False))
        self.assertEqual(self.racer.execute('SELECT current_user,rolsuper,rolbypassrls '
            'FROM pg_roles WHERE rolname=current_user').fetchone(), ('pass_fixture_race', False, False))
        self.assertEqual(self.racer.execute('SELECT count(*) FROM pg_roles WHERE '
            '(rolsuper OR rolbypassrls) AND pg_has_role(current_user,oid,\'MEMBER\')').fetchone(), (0,))
        for table in ('understanding_pass_heads','understanding_passes','understanding_pass_conclusions'):
            self.assertEqual(self.app.execute('SELECT relrowsecurity,relforcerowsecurity,'
                'pg_has_role(current_user,relowner,\'MEMBER\') FROM pg_class WHERE oid=%s::regclass',
                ('spine.'+table,)).fetchone(), (True, True, False))
        self.report('Fictional pass prose sentinel never stored in a basis.')
        self.cap = self.capture()
        self.handle = self.owned(self.app, lambda c: basis.begin_pass(c,
            tenant_id=self.tenant, card_id=self.card, captured=self.cap))

    def cleanup_pass_jobs(self):
        alive = []
        for j in self.pass_jobs:
            j.thread.join(1)
            if j.thread.is_alive() and j.conn is not None:
                try:
                    j.conn.cancel()
                except psycopg.Error:
                    pass
                j.thread.join(3)
            if j.thread.is_alive():
                alive.append(getattr(j, 'pid', None))
        self.assertEqual(alive, [])

    def job(self, work):
        j = Job(self, work)
        self.pass_jobs.append(j)
        self.assertTrue(j.ready.wait(3))
        self.assertIsNotNone(j.conn)
        return j

    def done(self, j, error=None):
        self.assertTrue(j.done.wait(5), repr(j.error))
        j.thread.join(1)
        self.assertFalse(j.thread.is_alive())
        if error is None:
            if j.error is not None:
                raise j.error
        else:
            self.assertIsInstance(j.error, error)
        return j.result

    def blocked(self, j, owner):
        end = time.monotonic()+4
        while time.monotonic()<end:
            row = self.observer.execute('SELECT pg_blocking_pids(pid),wait_event_type,query '
                'FROM pg_stat_activity WHERE pid=%s', (j.pid,)).fetchone()
            if row and owner.info.backend_pid in row[0] and row[1]=='Lock':
                print('PASS_BLOCKED '+json.dumps({'waiter':j.pid,'owner':owner.info.backend_pid,
                    'query':row[2][:100]}), flush=True)
                return
            self.assertFalse(j.done.is_set(), repr(j.error))
            time.sleep(.02)
        self.fail('Actual PostgreSQL blocker was not observed.')

    def record(self, c, *, handle=None, step='u1', refs=None, associated=True):
        h = handle or self.handle
        rr = list(self.cap.source_refs) if refs is None else refs
        rid, out = runs.record_step(c, tenant_id=str(self.tenant), card_id=str(self.card), step=step,
            model_id='fictional-model', model_version='fictional-v0', prompt='Fictional bounded prompt.',
            input_refs=rr+(['taxonomy:'+self.taxonomy] if step=='u2' else []), source_refs=rr,
            response={'abstained':True,'cause':'low_confidence','detail':'Fictional decline'},
            pass_handle=h if associated else None)
        self.assertTrue(out.abstained)
        return UUID(rid)

    def arguments(self, *, handle=None, refs=None, identity=None, error=False):
        payload={'steps_degraded':['u1'],'gated_at_u1':False,'needs_operator':True,
                 'cause':['low_confidence'],'_actor':dict(basis.ACTOR)}
        if error:
            payload['build_failed']='PassInputsUnavailable'
        return dict(pass_handle=handle or self.handle, run_refs=refs or {},
                    literal='understand.pipeline_degraded',payload=payload,route='triage_review',
                    conclusion_id=identity or uuid4())

    def current(self):
        return self.owned(self.app, lambda c:basis.read_current_pass_basis(c,
            tenant_id=self.tenant,card_id=self.card))

    def test_actual_run_map_pending_sealed_erasure_and_exact_retry(self):
        rid=self.owned(self.app,self.record); args=self.arguments(refs={'u1':rid})
        result=self.owned(self.app,lambda c:basis.finish_pass(c,**args))
        self.assertEqual((result.staging_id,result.current,result.source_status),
                         (args['conclusion_id'],True,'current'))
        self.assertEqual((self.current().status,self.current().receipt_status),('current','pending'))
        self.assertEqual(self.owned(self.app,lambda c:basis.finish_pass(c,**args)),result)
        folded=self.owned(self.app,lambda c:fold.fold_staging(c,tenant_id=str(self.tenant)))
        self.assertEqual(folded['quarantined'],0)
        self.assertEqual(self.current().receipt_status,'sealed')
        self.owned(self.eraser,lambda c:c.execute('DELETE FROM spine.event_staging '
            'WHERE tenant_id=%s AND staging_id=%s',(self.tenant,args['conclusion_id'])))
        self.assertEqual(self.owned(self.app,lambda c:basis.finish_pass(c,**args)),result)
        self.assertEqual(self.current().run_refs,(('u1',rid),))
        changed=dict(args,payload={**args['payload'],'build_failed':'DifferentError'})
        with self.assertRaises(basis.PassBasisUnavailable):
            self.owned(self.app,lambda c:basis.finish_pass(c,**changed))

    def test_new_incomplete_and_unavailable_starts_never_fall_back(self):
        rid=self.owned(self.app,self.record)
        self.owned(self.app,lambda c:basis.finish_pass(c,**self.arguments(refs={'u1':rid})))
        newer=self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=self.card,captured=None))
        self.assertEqual((self.current().status,self.current().handle),('incomplete',newer))
        self.assertFalse(self.owned(self.app,lambda c:basis.assert_current_effect(c,pass_handle=self.handle)))
        args=self.arguments(handle=newer,error=True)
        self.assertEqual(self.owned(self.app,lambda c:basis.finish_pass(c,**args)).source_status,'unavailable')
        self.assertEqual(self.current().status,'unavailable')
        with self.assertRaises(psycopg.Error):
            self.owned(self.app,lambda c:self.record(c,handle=newer))
        generation=newer.generation
        with self.assertRaisesRegex(RuntimeError,'fictional start rollback'):
            with tenancy.tenant_transaction(self.app,tenant_id=str(self.tenant)):
                basis.begin_pass(self.app,tenant_id=self.tenant,card_id=self.card,captured=self.cap)
                raise RuntimeError('fictional start rollback')
        self.assertEqual(self.current().handle.generation,generation)

    def test_run_association_refuses_splicing_mutation_and_unavailable_capture(self):
        rid=self.owned(self.app,self.record)
        newer=self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=self.card,captured=self.cap))
        with self.assertRaises(basis.PassBasisUnavailable):
            self.owned(self.app,lambda c:basis.finish_pass(c,**self.arguments(handle=newer,refs={'u1':rid})))
        with self.assertRaises(psycopg.Error):
            self.owned(self.app,lambda c:c.execute('UPDATE spine.ai_runs SET understanding_pass_id=%s '
                'WHERE tenant_id=%s AND run_id=%s',(newer.pass_id,self.tenant,rid)))
        with self.assertRaises(psycopg.Error):
            self.owned(self.app,lambda c:self.record(c,refs=['report:'+str(uuid4())]))
        late=self.owned(self.app,lambda c:self.record(c,handle=self.handle))
        self.assertNotEqual(late,rid)
        self.assertEqual(self.owned(self.app,lambda c:c.execute('SELECT understanding_pass_id '
            'FROM spine.ai_runs WHERE run_id=%s',(late,)).fetchone()),(self.handle.pass_id,))
        legacy=self.owned(self.app,lambda c:self.record(c,associated=False))
        self.assertEqual(self.owned(self.app,lambda c:c.execute('SELECT understanding_pass_id '
            'FROM spine.ai_runs WHERE run_id=%s',(legacy,)).fetchone()),(None,))
        with self.assertRaises(basis.PassBasisUnavailable):
            self.owned(self.app,lambda c:basis.finish_pass(c,**self.arguments(handle=newer,refs={'u1':legacy})))

    def test_source_changes_retain_actual_history_but_self_effects_do_not_stale(self):
        rid=self.owned(self.app,self.record)
        self.owned(self.app,lambda c:c.execute("UPDATE spine.cards SET base='understanding' "
            'WHERE tenant_id=%s AND card_id=%s',(self.tenant,self.card)))
        self.owned(self.app,lambda c:basis.finish_pass(c,**self.arguments(refs={'u1':rid})))
        self.assertEqual(self.current().status,'current')
        self.owned(self.app,lambda c:c.execute("UPDATE spine.reports SET content_text='Fictional changed input.' "
            'WHERE tenant_id=%s AND card_id=%s',(self.tenant,self.card)))
        late=self.owned(self.app,self.record)
        self.assertIsInstance(late,UUID)
        self.assertEqual(self.current().status,'stale')
        self.assertEqual(self.current().run_refs,(('u1',rid),))

    def test_finalization_insert_and_commit_faults_preserve_runs_and_original_retry(self):
        for fault,code in (('insert','PX971'),('commit','PX972')):
            with self.subTest(fault=fault):
                handle=self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,
                    card_id=self.card,captured=self.cap))
                rid=self.owned(self.app,lambda c:self.record(c,handle=handle))
                args=self.arguments(handle=handle,refs={'u1':rid}); returned=None
                with self.assertRaises(psycopg.Error) as error:
                    with tenancy.tenant_transaction(self.app,tenant_id=str(self.tenant)):
                        self.app.execute('SELECT set_config(\'application_name\',%s,true)',
                            ('pass-fixture-'+fault+'-fault',))
                        returned=basis.finish_pass(self.app,**args)
                self.assertEqual(error.exception.sqlstate,code)
                self.assertEqual(returned is not None,fault=='commit')
                self.assertEqual(self.current().status,'incomplete')
                self.assertEqual(self.owned(self.app,lambda c:c.execute('SELECT count(*) FROM spine.ai_runs '
                    'WHERE tenant_id=%s AND run_id=%s',(self.tenant,rid)).fetchone()),(1,))
                result=self.owned(self.app,lambda c:basis.finish_pass(c,**args))
                self.assertEqual(result.staging_id,args['conclusion_id'])
                print('PASS_FAULT '+code,flush=True)

    def test_taxonomy_both_writer_orders_unwind_or_read_fresh_without_new_runs(self):
        rid=self.owned(self.app,self.record);args=self.arguments(refs={'u1':rid})
        with tenancy.tenant_transaction(self.source,tenant_id=str(self.tenant)):
            self.source.execute('SELECT release_id FROM spine.releases WHERE release_id=%s FOR KEY SHARE',
                                (self.taxonomy,))
            j=self.job(lambda c:basis.finish_pass(c,**args))
            self.done(j,psycopg.errors.LockNotAvailable)
            # Actual source X was unwound; the original global-lock owner can
            # now acquire source write, without a timeout breaking a cycle.
            fence.enter_source_write(self.source,tenant_id=self.tenant)
            self.source.execute('SELECT tenant_id FROM spine.case_security_fences '
                'WHERE tenant_id=%s FOR KEY SHARE NOWAIT',(self.tenant,))
            print('PASS_TAXONOMY_NOWAIT_UNWOUND',flush=True)
        self.assertEqual(self.current().status,'incomplete')
        self.assertEqual(self.owned(self.app,lambda c:basis.finish_pass(c,**args)).source_status,'current')
        # A second actual pass tests the opposite source-first writer order.
        handle=self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=self.card,captured=self.cap))
        rid2=self.owned(self.app,lambda c:self.record(c,handle=handle));args2=self.arguments(handle=handle,refs={'u1':rid2})
        with tenancy.tenant_transaction(self.source,tenant_id=str(self.tenant)):
            fence.enter_source_write(self.source,tenant_id=self.tenant)
            self.source.execute('INSERT INTO spine.taxonomy_leaves(release_id,leaf,family,routing) '
                "VALUES(%s,'access.entrance','access',true)",(self.taxonomy,))
            j=self.job(lambda c:basis.finish_pass(c,**args2));self.blocked(j,self.source)
        self.assertEqual(self.done(j).source_status,'stale')
        self.assertEqual(self.current().status,'stale')
        # Error landing records history without waiting for global taxonomy
        # eligibility. It must not masquerade as a current routing basis.
        error_handle=self.owned(self.app,lambda c:basis.begin_pass(c,tenant_id=self.tenant,
            card_id=self.card,captured=self.cap))
        with tenancy.tenant_transaction(self.source,tenant_id=str(self.tenant)):
            self.source.execute('SELECT release_id FROM spine.releases WHERE release_id=%s FOR KEY SHARE',
                                (self.taxonomy,))
            j=self.job(lambda c:basis.finish_pass(c,**self.arguments(handle=error_handle,error=True)))
            result=self.done(j)
            self.assertEqual((result.current,result.source_status),(True,'unavailable'))
        self.assertEqual(self.owned(self.app,lambda c:c.execute('SELECT count(*) FROM spine.ai_runs '
            'WHERE tenant_id=%s AND card_id=%s',(self.tenant,self.card)).fetchone()),(2,))

    def test_supersession_and_late_observation_both_source_lock_orders(self):
        with tenancy.tenant_transaction(self.app,tenant_id=str(self.tenant)):
            old=self.record(self.app)
            j=self.job(lambda c:basis.begin_pass(c,tenant_id=self.tenant,card_id=self.card,captured=self.cap))
            self.blocked(j,self.app)
        newer=self.done(j)
        with tenancy.tenant_transaction(self.app,tenant_id=str(self.tenant)):
            newest=basis.begin_pass(self.app,tenant_id=self.tenant,card_id=self.card,captured=self.cap)
            j=self.job(lambda c:self.record(c,handle=self.handle));self.blocked(j,self.app)
        late=self.done(j)
        self.assertEqual(self.current().handle,newest)
        self.assertGreater(newest.generation,newer.generation)
        result=self.owned(self.app,lambda c:basis.finish_pass(c,**self.arguments(refs={'u1':old})))
        self.assertFalse(result.current)
        self.assertEqual(self.current().status,'incomplete')
        self.assertEqual(self.owned(self.app,lambda c:c.execute('SELECT understanding_pass_id FROM spine.ai_runs '
            'WHERE run_id=%s',(late,)).fetchone()),(self.handle.pass_id,))

    def test_pending_identity_reservation_survives_same_transaction_erasure_race(self):
        rid=self.owned(self.app,self.record); args=self.arguments(refs={'u1':rid})
        # Erasure role is ordinary and actually owns the deletion; first prove
        # same identity refuses after committed erasure, including other literal.
        self.owned(self.app,lambda c:basis.finish_pass(c,**args))
        self.owned(self.eraser,lambda c:c.execute('DELETE FROM spine.event_staging '
            'WHERE tenant_id=%s AND staging_id=%s',(self.tenant,args['conclusion_id'])))
        def insert(c,identity):
            return c.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                'VALUES(%s,%s,%s,\'understand.step_completed\',%s)',
                (identity,self.tenant,self.card,Jsonb({'_actor':basis.ACTOR})))
        with self.assertRaises(psycopg.Error):
            self.owned(self.app,lambda c:insert(c,args['conclusion_id']))
        self.assertEqual(self.current().status,'unavailable')
        # The invoker guard reserves (tenant, source), not all future global
        # raw UUID use. Another campus cannot satisfy the original receipt.
        other_tenant,other_card=uuid4(),uuid4()
        with tenancy.tenant_transaction(self.admin,tenant_id=str(other_tenant)):
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                "VALUES(%s,%s,'Fictional second pass campus',true)",
                (other_tenant,'capture-'+str(other_tenant)))
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',(other_tenant,))
        def other_insert(c):
            c.execute('INSERT INTO spine.cards(tenant_id,card_id) VALUES(%s,%s)',(other_tenant,other_card))
            return c.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                "VALUES(%s,%s,%s,'understand.step_completed',%s) RETURNING staging_id",
                (args['conclusion_id'],other_tenant,other_card,Jsonb({'_actor':basis.ACTOR}))).fetchone()
        self.assertEqual(self.owned(self.app,other_insert,tenant=other_tenant),(args['conclusion_id'],))
        self.assertEqual(self.current().status,'unavailable')
        with self.assertRaises(basis.PassBasisUnavailable):
            self.owned(self.app,lambda c:basis.finish_pass(c,**args))
        # A separate ordinary fictional role inherits only spine_app plus raw
        # DELETE for this same-transaction control. No role is adopted.
        for commit in (True,False):
            identity=uuid4()
            try:
                with tenancy.tenant_transaction(self.racer,tenant_id=str(self.tenant)):
                    h=basis.begin_pass(self.racer,tenant_id=self.tenant,card_id=self.card,captured=self.cap)
                    r=self.record(self.racer,handle=h)
                    basis.finish_pass(self.racer,**self.arguments(handle=h,refs={'u1':r},identity=identity))
                    self.racer.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s',
                                     (self.tenant,identity))
                    j=self.job(lambda c:insert(c,identity));self.blocked(j,self.racer)
                    if not commit:
                        raise RuntimeError('fictional rollback control')
            except RuntimeError as e:
                self.assertFalse(commit);self.assertEqual(str(e),'fictional rollback control')
            self.done(j,psycopg.Error if commit else None)

    def test_owner_privileges_and_original_prose_are_not_persisted(self):
        with self.assertRaises(tenancy.TenantContextError):
            basis.assert_current_effect(self.app,pass_handle=self.handle)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.owned(self.eraser,lambda c:c.execute('SELECT * FROM spine.understanding_passes'))
        value=self.owned(self.app,lambda c:c.execute('SELECT basis FROM spine.understanding_passes '
            'WHERE tenant_id=%s AND pass_id=%s',(self.tenant,self.handle.pass_id)).fetchone()[0])
        self.assertNotIn('prose sentinel',json.dumps(value))
        self.assertEqual(set(value),{'reports','versions','ancestry','receipts','cards','deks',
            'graph_release','graph_nodes','taxonomy_release','taxonomy_leaves'})
        with self.assertRaises(psycopg.Error):
            self.owned(self.app,lambda c:c.execute('UPDATE spine.understanding_passes SET pass_id=pass_id '
                'WHERE tenant_id=%s AND pass_id=%s',(self.tenant,self.handle.pass_id)))


def load_tests(loader, tests, pattern):
    # The inherited ten capture methods are already a separate suite; only
    # these nine new methods are selected, with no claim that they reran here.
    if len(METHODS)!=9 or len(set(METHODS))!=9 or any(n not in PassBasisContracts.__dict__ for n in METHODS):
        raise RuntimeError('Exact pass-basis method inventory changed.')
    return unittest.TestSuite(PassBasisContracts(n) for n in METHODS)
