"""Finite real-PG tests of the prospective retention metadata schema only.

No import-time work. No worker, ratifier, publisher, provider or recovery module.
The separately reviewed runner supplies an owned, disposable local database.
"""
from __future__ import annotations

from contextlib import contextmanager
import json
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb

import appeal_security_fence as fence
from packages.spine.tenancy import tenant_transaction

_CONFIG = None
_SOURCE_ORIGIN = object()
CLAIM = 'claim.ratified'
OTHER = 'understand.step_completed'
PAYLOAD = {'fixture': 'fictional-retention-schema',
           '_actor': {'type': 'human', 'ref': 'fictional-retention-keeper'}}


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'retention_schema_app', 'fictional-retention-schema')):
        value = urlparse(dsn)
        if (value.scheme not in {'postgres', 'postgresql'} or value.hostname != '127.0.0.1'
                or value.port != 9850 or value.path != '/postgres' or value.fragment
                or value.username != user or value.password != password
                or parse_qsl(value.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the reviewed fictional roles on loopback port 9850.')
    _CONFIG = admin_dsn, app_dsn


class RollbackFixture(Exception):
    pass


class Job:
    """One thread owns its checkout, transaction and eventual close."""
    def __init__(self, connect, dsn, operation):
        self.ready, self.done = threading.Event(), threading.Event()
        self.connection = self.pid = self.result = self.error = None

        def run():
            try:
                self.connection = connect(dsn)
                self.pid = self.connection.info.backend_pid
                self.ready.set()
                self.result = operation(self.connection)
            except BaseException as exc:
                self.error = exc
            finally:
                self.ready.set()
                try:
                    if self.connection is not None:
                        self.connection.close()
                finally:
                    self.done.set()
        self.thread = threading.Thread(target=run, name='fictional-retention-schema', daemon=False)
        self.thread.start()


class RetentionSchemaContracts(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError('Use the separately reviewed finite PostgreSQL launcher.')
        self.admin_dsn, self.app_dsn = _CONFIG
        self.invalidator_dsn = make_conninfo(self.app_dsn, user='retention_schema_invalidator',
                                           password='fictional-retention-invalidator')
        self.jobs = []
        for name, dsn in (('admin', self.admin_dsn), ('observer', self.admin_dsn),
                          ('app', self.app_dsn), ('invalidator', self.invalidator_dsn)):
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.addCleanup(self.cleanup_jobs)
        for conn, role in ((self.app, 'retention_schema_app'),
                           (self.invalidator, 'retention_schema_invalidator')):
            self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls,rolinherit '
                'FROM pg_roles WHERE rolname=current_user').fetchone(), (role, False, False, False))
            self.assertFalse(conn.execute("SELECT pg_has_role(current_user,"
                "'ratification_source_writer','MEMBER')").fetchone()[0])
        self.tenant = self.new_tenant()
        self.card = str(uuid4())

    @staticmethod
    def connect(dsn):
        return psycopg.connect(make_conninfo(dsn, connect_timeout=3,
            options='-c statement_timeout=16000 -c lock_timeout=13000'), autocommit=True)

    @staticmethod
    def record(kind, **values):
        # Bounded evidence is captured and hashed in the runner's terminal file.
        print('RETENTION_OBSERVATION ' + json.dumps({'kind': kind, **values}, sort_keys=True), flush=True)

    def cleanup_jobs(self):
        alive = []
        for job in self.jobs:
            job.thread.join(timeout=1)
            if job.thread.is_alive() and job.connection is not None:
                try:
                    job.connection.cancel()
                except psycopg.Error:
                    pass
                job.thread.join(timeout=3)
            if job.thread.is_alive():
                alive.append(job.pid)
        self.assertEqual(alive, [], 'Owned database threads did not finish after cancellation.')

    def start(self, operation, *, invalidator=False):
        job = Job(self.connect, self.invalidator_dsn if invalidator else self.app_dsn, operation)
        self.jobs.append(job)
        self.assertTrue(job.ready.wait(timeout=3))
        self.assertIsNotNone(job.pid, repr(job.error))
        return job

    def finish(self, job, *, error=None, message=None):
        self.assertTrue(job.done.wait(timeout=4), 'Database job did not finish after owner release.')
        job.thread.join(timeout=1)
        self.assertFalse(job.thread.is_alive())
        if error is None:
            if job.error is not None:
                raise job.error
        else:
            self.assertIsInstance(job.error, error)
            if message is not None:
                self.assertIn(message, str(job.error))
        return job.result

    def wait_blocked(self, job, owner, *, schedule):
        deadline, throttle = time.monotonic() + 3, threading.Event()
        while time.monotonic() < deadline:
            row = self.observer.execute('SELECT pg_blocking_pids(pid),wait_event_type,wait_event '
                'FROM pg_stat_activity WHERE pid=%s', (job.pid,)).fetchone()
            if row is not None and owner.info.backend_pid in row[0]:
                self.assertEqual(row[1], 'Lock')
                locks = self.observer.execute('SELECT locktype,mode,granted FROM pg_locks '
                    'WHERE pid=%s AND NOT granted ORDER BY locktype,mode', (job.pid,)).fetchall()
                self.assertTrue(locks)
                self.record('blocked', schedule=schedule, waiting_pid=job.pid,
                            owner_pid=owner.info.backend_pid, blockers=row[0],
                            wait_event=row[2], ungranted_locks=locks)
                return
            self.assertFalse(job.done.is_set(), 'Required PostgreSQL blocker was not observed: '
                             + repr(job.error))
            throttle.wait(.02)  # Poll throttle, never the ordering assertion.
        self.fail('PostgreSQL did not identify the required blocker.')

    @contextmanager
    def held(self, conn, tenant, *, commit=True):
        try:
            with tenant_transaction(conn, tenant_id=tenant):
                yield conn
                if not commit:
                    raise RollbackFixture()
        except RollbackFixture:
            pass

    def new_tenant(self, *, covered=False):
        tenant = str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                "VALUES(%s,%s,'Fictional retention schema campus',true)",
                (tenant, 'retention-schema-' + tenant))
            # Privileged initial INSERT for a genuinely new fictional population.
            # No coverage UPDATE, app enable capability, or historical inference.
            if covered:
                self.admin.execute('INSERT INTO spine.case_security_fences '
                    '(tenant_id,ratification_capture_complete) VALUES(%s,true)', (tenant,))
            else:
                self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)', (tenant,))
        return tenant

    def owned(self, conn, tenant, operation):
        with tenant_transaction(conn, tenant_id=tenant):
            return operation(conn)

    def insert(self, conn, tenant, identity, *, card=None, literal=CLAIM):
        conn.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                     'VALUES(%s,%s,%s,%s,%s)', (identity, tenant, card, literal, Jsonb(PAYLOAD)))

    def source(self, *, tenant=None, card=None, literal=CLAIM):
        tenant = tenant or self.tenant
        identity = str(uuid4())
        self.owned(self.app, tenant,
            lambda c: self.insert(c, tenant, identity, card=card, literal=literal))
        return identity

    def state(self, tenant, card, *, conn=None):
        conn = conn or self.app
        return self.owned(conn, tenant, lambda c: c.execute(
            'SELECT * FROM spine.ratification_source_state(%s,%s)', (tenant, card)).fetchone())

    def rows(self, tenant, identity):
        def read(c):
            witness = c.execute('SELECT tenant_id::text,staging_id::text,card_id::text,literal '
                'FROM spine.ratification_staging_sources WHERE staging_id=%s', (identity,)).fetchall()
            raw = c.execute('SELECT card_id::text,literal,folded FROM spine.event_staging '
                'WHERE staging_id=%s', (identity,)).fetchall()
            return witness, raw
        return self.owned(self.app, tenant, read)

    def erase(self, tenant, identity):
        def remove(c):
            fence.enter_source_write(c, tenant_id=tenant)
            self.assertEqual(c.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',
                                      (identity,)).rowcount, 1)
        self.owned(self.app, tenant, remove)

    def publish(self, conn, tenant, identity, card, *, origin=_SOURCE_ORIGIN, literal=CLAIM,
                payload=None, complete=True):
        # Exact SQL association qualification only; deliberately not hash/fold proof.
        body = {'fixture': 'fictional-retention-schema'} if payload is None else payload
        event = conn.execute('INSERT INTO spine.events '
            '(tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash,fold_staging_id) '
            "VALUES(%s,(SELECT coalesce(max(seq),0)+1 FROM spine.events WHERE tenant_id=%s),"
            "%s,%s,'human','fictional-retention-keeper',%s,%s,%s,%s) RETURNING event_id::text",
            (tenant, tenant, card, literal, Jsonb(body), b'fictional schema fixture, not a proof',
             b'\x00'*32, identity if origin is _SOURCE_ORIGIN else origin)).fetchone()[0]
        if complete:
            conn.execute('UPDATE spine.event_staging SET folded=true WHERE staging_id=%s', (identity,))
        return event

    def quarantine(self, conn, tenant, identity):
        quarantine = conn.execute('INSERT INTO spine.staging_quarantine '
            '(tenant_id,staging_row,reason,fold_staging_id) '
            "SELECT tenant_id,jsonb_build_object('staging_id',staging_id::text,'card_id',card_id::text,"
            "'literal',literal,'payload',payload),'Fictional malformed source',staging_id "
            'FROM spine.event_staging WHERE staging_id=%s RETURNING quarantine_id::text',
            (identity,)).fetchone()[0]
        conn.execute('UPDATE spine.event_staging SET folded=true WHERE staging_id=%s', (identity,))
        return quarantine

    def test_capture_is_atomic_nullable_immutable_and_survives_raw_erasure(self):
        key = str(uuid4())
        with self.held(self.app, self.tenant, commit=False):
            self.insert(self.app, self.tenant, key, card=self.card)
            self.assertEqual(self.app.execute('SELECT count(*) FROM spine.ratification_staging_sources '
                'WHERE staging_id=%s', (key,)).fetchone(), (1,))
        self.assertEqual(self.rows(self.tenant, key), ([], []))
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            with tenant_transaction(self.app, tenant_id=self.tenant):
                self.app.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                    'VALUES(%s,%s,%s,%s,%s),(%s,%s,%s,%s,%s)',
                    (key,self.tenant,self.card,CLAIM,Jsonb(PAYLOAD),str(uuid4()),self.tenant,
                     self.card,'fictional.absent_literal',Jsonb(PAYLOAD)))
        self.assertEqual(self.rows(self.tenant, key), ([], []))
        null_key = self.source()
        self.assertEqual(self.rows(self.tenant, null_key)[0], [(self.tenant,null_key,None,CLAIM)])
        self.assertEqual(self.state(self.tenant, self.card), (False,False,False))
        with self.assertRaisesRegex(psycopg.errors.RaiseException, 'association cannot be changed'):
            self.owned(self.app, self.tenant, lambda c: c.execute(
                'UPDATE spine.event_staging SET card_id=%s WHERE staging_id=%s', (self.card,null_key)))
        self.owned(self.app,self.tenant,lambda c:self.quarantine(c,self.tenant,null_key))
        self.assertEqual(self.rows(self.tenant,null_key),
            ([(self.tenant,null_key,None,CLAIM)],[(None,CLAIM,True)]))
        self.assertEqual(self.state(self.tenant,self.card),(False,False,False))
        key = self.source(card=self.card)
        witness = self.rows(self.tenant, key)[0]
        self.assertEqual(self.state(self.tenant, self.card), (False,True,True))
        self.erase(self.tenant, key)
        self.assertEqual(self.rows(self.tenant, key), (witness, []))
        self.assertEqual(self.state(self.tenant, self.card), (False,True,True))
        for statement in ('UPDATE spine.ratification_staging_sources SET literal=literal',
                          'DELETE FROM spine.ratification_staging_sources',
                          'TRUNCATE spine.ratification_staging_sources'):
            with self.subTest(immutable=statement), self.assertRaisesRegex(
                    psycopg.errors.RaiseException, 'cannot be changed or erased'):
                self.owned(self.admin, self.tenant, lambda c: c.execute(statement))
        self.assertEqual(self.rows(self.tenant, key), (witness, []))

    def test_pending_exact_publication_and_quarantine_have_distinct_durable_states(self):
        tenant = self.new_tenant(covered=True)
        pending_card, published_card, quarantined_card = (str(uuid4()) for _ in range(3))
        pending = self.source(tenant=tenant, card=pending_card)
        self.assertEqual(self.state(tenant,pending_card), (True,True,True))
        published = self.source(tenant=tenant, card=published_card)
        for change in ({'origin':None}, {'origin':str(uuid4())}, {'card':str(uuid4())},
                       {'literal':'claim.reratified'}, {'payload':{'fixture':'fictional mismatch'}}):
            with self.subTest(bad_binding=change), self.assertRaises(psycopg.Error) as caught:
                arguments = {'card':published_card, **change}
                self.owned(self.app, tenant, lambda c: self.publish(c,tenant,published,**arguments))
            self.assertEqual(caught.exception.sqlstate, 'P0F01')
        with self.assertRaisesRegex(psycopg.errors.RaiseException, 'must commit with its completed'):
            self.owned(self.app, tenant,
                lambda c: self.publish(c,tenant,published,published_card,complete=False))
        self.assertEqual(self.state(tenant,published_card), (True,True,True))
        self.assertEqual(self.owned(self.app,tenant,lambda c:c.execute(
            'SELECT count(*) FROM spine.events WHERE tenant_id=%s',(tenant,)).fetchone()), (0,))
        event = self.owned(self.app,tenant,lambda c:self.publish(c,tenant,published,published_card))
        self.assertEqual(self.owned(self.app,tenant,lambda c:c.execute(
            'SELECT event_id::text,quarantine_id FROM spine.event_staging_outcomes WHERE staging_id=%s',
            (published,)).fetchone()), (event,None))
        self.assertEqual(self.state(tenant,published_card), (True,True,False))
        self.erase(tenant,published)
        self.assertEqual(self.state(tenant,published_card), (True,True,False))
        quarantined = self.source(tenant=tenant,card=quarantined_card)
        qid = self.owned(self.app,tenant,lambda c:self.quarantine(c,tenant,quarantined))
        self.assertEqual(self.owned(self.app,tenant,lambda c:c.execute(
            'SELECT event_id,quarantine_id::text FROM spine.event_staging_outcomes WHERE staging_id=%s',
            (quarantined,)).fetchone()), (None,qid))
        self.assertEqual(self.state(tenant,quarantined_card), (True,True,True))
        self.erase(tenant,quarantined)
        self.assertEqual(self.state(tenant,quarantined_card), (True,True,True))
        self.erase(tenant,pending)
        self.assertEqual(self.state(tenant,pending_card), (True,True,True))

    def test_ordinary_privileges_rls_and_coverage_cannot_self_enable(self):
        key = self.source(card=self.card)
        other = self.new_tenant(covered=True)
        foreign = self.source(tenant=other,card=self.card)
        with tenant_transaction(self.app,tenant_id=self.tenant):
            self.assertEqual(self.app.execute('SELECT staging_id::text FROM spine.ratification_staging_sources '
                'ORDER BY staging_id').fetchall(), [(key,)])
            self.assertEqual(self.app.execute('SELECT * FROM spine.ratification_source_state(%s,%s)',
                (other,self.card)).fetchone(), (False,False,False))
        self.assertEqual(self.app.execute('SELECT count(*) FROM spine.ratification_staging_sources').fetchone(),(0,))
        self.assertEqual(self.app.execute('SELECT * FROM spine.ratification_source_state(%s,%s)',
            (self.tenant,self.card)).fetchone(), (False,False,False))
        denied = [
            ('INSERT INTO spine.ratification_staging_sources VALUES(%s,%s,%s,%s)',
                (self.tenant,str(uuid4()),self.card,CLAIM)),
            ('UPDATE spine.ratification_staging_sources SET literal=literal',()),
            ('DELETE FROM spine.ratification_staging_sources',()),
            ('TRUNCATE spine.ratification_staging_sources',()),
            ('UPDATE spine.case_security_fences SET ratification_capture_complete=true WHERE tenant_id=%s',
                (self.tenant,)),
            ('INSERT INTO spine.case_security_fences(tenant_id,ratification_capture_complete) VALUES(%s,true)',
                (self.tenant,)),
            ('SELECT spine.invalidate_ratification_capture(%s)',(self.tenant,)),
            ('SELECT spine.capture_ratification_staging()',()),
            ('SET LOCAL ROLE ratification_source_writer',()),
        ]
        for statement,args in denied:
            with self.subTest(denied=statement), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.owned(self.app,self.tenant,lambda c:c.execute(statement,args))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            self.owned(self.app,self.tenant,lambda c:self.insert(c,other,str(uuid4()),card=self.card,literal=OTHER))
        self.assertEqual(self.state(self.tenant,self.card),(False,True,True))
        self.assertEqual(self.rows(other,foreign)[0],[(other,foreign,self.card,CLAIM)])
        caps = self.admin.execute("SELECT rolcanlogin,rolsuper,rolbypassrls,rolinherit,rolcreaterole,rolcreatedb "
            "FROM pg_roles WHERE rolname='ratification_source_writer'").fetchone()
        self.assertEqual(caps,(False,False,False,False,False,False))
        self.assertEqual(self.admin.execute("SELECT count(*) FROM pg_auth_members WHERE roleid="
            "'ratification_source_writer'::regrole").fetchone(),(0,))
        self.assertEqual(self.admin.execute("SELECT count(*) FROM pg_class WHERE relowner="
            "'ratification_source_writer'::regrole AND relkind IN ('r','p','v','m','f')").fetchone(),(0,))
        for role in ('retention_schema_app','retention_schema_invalidator','ratification_source_writer'):
            self.assertFalse(self.admin.execute("SELECT has_schema_privilege(%s,'spine','CREATE')",(role,)).fetchone()[0])
            self.assertEqual(self.admin.execute('SELECT count(*) FROM pg_class WHERE relowner=%s::regrole '
                "AND relkind IN ('r','p','v','m','f')",(role,)).fetchone(),(0,))
        self.assertEqual(self.admin.execute("SELECT relrowsecurity,relforcerowsecurity FROM pg_class "
            "WHERE oid='spine.ratification_staging_sources'::regclass").fetchone(),(True,True))
        guards = self.admin.execute("SELECT tgname,tgenabled FROM pg_trigger WHERE tgname=ANY(%s) ORDER BY tgname",
            (['keep_ratification_capture_coverage','keep_ratification_source_identity',
              'aa_ratification_staging_guard','zz_ratification_staging_capture','aa_ratification_origin'],)).fetchall()
        self.assertEqual(len(guards),5)
        self.assertTrue(all(mode=='A' for _,mode in guards))

    def test_coverage_invalidator_takes_actual_x_in_both_owner_orders(self):
        for first in ('invalidator','reader'):
            for commit in (True,False):
                for forged in (False,True):
                    schedule = dict(first=first,commit=commit,forged_marker=forged)
                    with self.subTest(**schedule):
                        tenant = self.new_tenant(covered=True)
                        def contender(c, *, first=first, forged=forged, tenant=tenant):
                            with tenant_transaction(c,tenant_id=tenant):
                                if forged:
                                    c.execute("SELECT set_config('app.case_source_fence',"
                                        "current_setting('app.tenant_transaction')||':'||%s||':admission',true)",
                                        (tenant,))
                                if first=='reader':
                                    c.execute('SELECT spine.invalidate_ratification_capture(%s)',(tenant,))
                                    return 'invalidated'
                                fence.enter_security_admission(c,tenant_id=tenant)
                                return c.execute('SELECT * FROM spine.ratification_source_state(%s,%s)',
                                                 (tenant,self.card)).fetchone()
                        owner = self.invalidator if first=='invalidator' else self.app
                        with self.held(owner,tenant,commit=commit):
                            if first=='invalidator':
                                owner.execute('SELECT spine.invalidate_ratification_capture(%s)',(tenant,))
                            else:
                                fence.enter_security_admission(owner,tenant_id=tenant)
                                self.assertEqual(owner.execute('SELECT * FROM spine.ratification_source_state(%s,%s)',
                                    (tenant,self.card)).fetchone(),(True,False,False))
                            job=self.start(contender,invalidator=first=='reader')
                            self.wait_blocked(job,owner,schedule=schedule)
                        result=self.finish(job)
                        if first=='invalidator':
                            self.assertEqual(result,(not commit,False,False))
                            covered=not commit
                        else:
                            self.assertEqual(result,'invalidated')
                            covered=False
                        self.assertEqual(self.state(tenant,self.card),(covered,False,False))
                        self.record('coverage_result',**schedule,covered=covered)

    def test_same_transaction_insert_delete_identity_reuse_matrix(self):
        for action in ('insert','move'):
            for when in ('before_delete','after_delete'):
                for commit in (True,False):
                    schedule=dict(action=action,when=when,commit=commit)
                    with self.subTest(**schedule):
                        tenant=self.new_tenant()
                        identity,other=str(uuid4()),str(uuid4())
                        if action=='move':
                            self.owned(self.app,tenant,lambda c:self.insert(c,tenant,other,literal=OTHER))
                        def contender(c, *, action=action, tenant=tenant, identity=identity, other=other):
                            with tenant_transaction(c,tenant_id=tenant):
                                if action=='insert':
                                    self.insert(c,tenant,identity,literal=OTHER)
                                else:
                                    self.assertEqual(c.execute('UPDATE spine.event_staging SET staging_id=%s '
                                        'WHERE staging_id=%s',(identity,other)).rowcount,1)
                            return 'committed'
                        with self.held(self.app,tenant,commit=commit):
                            self.insert(self.app,tenant,identity,card=self.card)
                            self.assertEqual(self.app.execute('SELECT count(*) FROM spine.ratification_staging_sources '
                                'WHERE staging_id=%s',(identity,)).fetchone(),(1,))
                            if when=='after_delete':
                                self.app.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(identity,))
                            job=self.start(contender)
                            self.wait_blocked(job,self.app,schedule=schedule)
                            if when=='before_delete':
                                self.app.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(identity,))
                                self.wait_blocked(job,self.app,schedule={**schedule,'phase':'after_delete'})
                        if commit:
                            self.finish(job,error=psycopg.errors.RaiseException,
                                        message='captured staging identity cannot be reused')
                            self.assertEqual(self.rows(tenant,identity),
                                ([(tenant,identity,self.card,CLAIM)],[]))
                        else:
                            self.assertEqual(self.finish(job),'committed')
                            self.assertEqual(self.rows(tenant,identity),([],[ (None,OTHER,False) ]))
                        if action=='move':
                            self.assertEqual(self.rows(tenant,other),
                                ([],[(None,OTHER,False)]) if commit else ([],[]))
                        self.record('same_transaction_result',**schedule,
                                    replacement_committed=not commit,witness_present=commit)

    def test_committed_source_erasure_reuse_and_nonclaim_compatibility_controls(self):
        for action in ('insert','move'):
            for commit in (True,False):
                schedule=dict(action=action,delete_commits=commit)
                with self.subTest(**schedule):
                    tenant=self.new_tenant()
                    identity=self.source(tenant=tenant,card=self.card)
                    other=self.source(tenant=tenant,literal=OTHER) if action=='move' else None
                    def contender(c, *, action=action, tenant=tenant, identity=identity, other=other):
                        with tenant_transaction(c,tenant_id=tenant):
                            if action=='insert': self.insert(c,tenant,identity,literal=OTHER)
                            else: c.execute('UPDATE spine.event_staging SET staging_id=%s WHERE staging_id=%s',
                                            (identity,other))
                        return 'committed'
                    with self.held(self.app,tenant,commit=commit):
                        fence.enter_source_write(self.app,tenant_id=tenant)
                        self.app.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(identity,))
                        job=self.start(contender)
                        self.wait_blocked(job,self.app,schedule=schedule)
                    self.finish(job,error=psycopg.errors.RaiseException if commit else psycopg.errors.UniqueViolation,
                        message='captured staging identity cannot be reused' if commit else None)
                    self.assertEqual(self.rows(tenant,identity), ([(tenant,identity,self.card,CLAIM)],
                        [] if commit else [(self.card,CLAIM,False)]))
                    self.record('committed_source_result',**schedule,replacement_committed=False)
        key=self.source(literal=OTHER)
        with tenant_transaction(self.app,tenant_id=self.tenant):
            self.app.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,literal,payload) '
                'VALUES(%s,%s,%s,%s) ON CONFLICT(staging_id) DO NOTHING',(key,self.tenant,OTHER,Jsonb(PAYLOAD)))
            self.app.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,literal,payload) '
                'VALUES(%s,%s,%s,%s) ON CONFLICT(staging_id) DO UPDATE SET payload=EXCLUDED.payload',
                (key,self.tenant,OTHER,Jsonb(PAYLOAD)))
        self.assertEqual(self.rows(self.tenant,key),([],[ (None,OTHER,False) ]))
        for isolation in ('REPEATABLE READ','SERIALIZABLE'):
            for action in ('insert','move'):
                with self.subTest(isolation=isolation,action=action), self.assertRaisesRegex(
                        psycopg.errors.RaiseException,'identity admission requires READ COMMITTED'):
                    # Direct SQL probes the schema tightening; the actual typed
                    # owner correctly refuses these isolation levels at entry.
                    with self.app.transaction():
                        self.app.execute('SET TRANSACTION ISOLATION LEVEL '+isolation)
                        self.app.execute("SELECT set_config('app.tenant_id',%s,true)",(self.tenant,))
                        if action=='insert': self.insert(self.app,self.tenant,str(uuid4()),literal=OTHER)
                        else:self.app.execute('UPDATE spine.event_staging SET staging_id=%s WHERE staging_id=%s',
                                              (str(uuid4()),key))
        self.assertEqual(self.rows(self.tenant,key),([],[ (None,OTHER,False) ]))
