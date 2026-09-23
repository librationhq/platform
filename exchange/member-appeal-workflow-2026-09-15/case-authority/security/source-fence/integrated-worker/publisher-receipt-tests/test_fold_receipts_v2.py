"""Fictional actual-PG witnesses for exact internal fold outcomes."""
from concurrent.futures import Future
from contextlib import contextmanager
from dataclasses import replace
import json
import time
import threading
import unittest
from uuid import uuid4

import psycopg
from psycopg.conninfo import conninfo_to_dict
from packages.spine.store import fold
from packages.spine.tenancy import tenant_transaction
from packages.spine.store.fold_receipts import (
    FoldBinding, FoldOutcomeWriteFailed, FOLD_OUTCOME_SQLSTATE, resolve_fold_receipt)


# The external reviewed launcher owns this disposable database and schema.
# No db_util, Docker startup, ambient database URL, or extra database grant.
_CONFIG = None


def configure(admin_dsn, app_dsn):
    global _CONFIG
    if _CONFIG is not None:
        raise RuntimeError('The receipt fixture was already configured.')
    for dsn, user, password in (
            (admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-integrated-ratification')):
        actual = conninfo_to_dict(dsn)
        expected = {'host': '127.0.0.1', 'port': '9857', 'dbname': 'postgres',
                    'user': user, 'password': password}
        if actual != expected:
            raise ValueError('Expected the exact owned loopback receipt fixture DSN.')
    _CONFIG = (admin_dsn, app_dsn)


def _connect(dsn):
    return psycopg.connect(
        dsn, autocommit=True, connect_timeout=3,
        options='-c statement_timeout=16000 -c lock_timeout=13000 '
                '-c idle_in_transaction_session_timeout=20000')


@contextmanager
def owned_pool(*connections):
    """One real call per supplied connection, with tracked bounded cleanup."""
    jobs = []
    class Pool:
        def submit(self, function, *args, **kwargs):
            conn = (getattr(function, '__self__', None)
                    or (args[0] if args else None))
            if (not any(conn is item for item in connections)
                    or any(conn is prior[0] for prior in jobs)):
                raise ValueError('Fixture job must own one distinct supplied connection.')
            future = Future()
            def invoke():
                if not future.set_running_or_notify_cancel():
                    return
                try:
                    future.set_result(function(*args, **kwargs))
                except BaseException as exc:
                    future.set_exception(exc)
            thread = threading.Thread(target=invoke, daemon=True,
                                      name='fictional-fold-receipt')
            jobs.append((conn, future, thread))
            thread.start()
            return future
    try:
        yield Pool()
    finally:
        cancellation_errors = []
        for conn, future, thread in jobs:
            if not future.done():
                future.cancel()
                try:
                    conn.cancel_safe(timeout=2)
                except BaseException as exc:
                    cancellation_errors.append(type(exc).__name__)
        deadline = time.monotonic() + 18
        for conn, future, thread in jobs:
            thread.join(max(0, deadline - time.monotonic()))
        if any(thread.is_alive() for _, _, thread in jobs):
            raise AssertionError('Owned receipt fixture thread did not terminate.')
        if cancellation_errors:
            raise AssertionError('Receipt fixture cancellation failed: '
                                 + ','.join(cancellation_errors))


class FoldReceipts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError('configure(admin_dsn, app_dsn) is required.')
        if psycopg.pq.version() < 170000:
            raise RuntimeError('Bounded cancellation requires the qualified libpq >=17.')

    def setUp(self):
        self.tenant = str(uuid4())
        self.owner = _connect(_CONFIG[0])
        self.addCleanup(self.owner.close)
        self.owner.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.owner.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                           "VALUES(%s,%s,'Fictional fold fixture',true)",
                           (self.tenant, 'fold-' + self.tenant))
        self.owner.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',
                           (self.tenant,))
        self.conn = self.connection()
        self.addCleanup(self.conn.close)
        self.card = self.new_card()

    def new_card(self):
        # Seed only the fixture card through the actual current transaction owner.
        # Ordinary fold/receipt callers below retain their original session scope.
        with _connect(_CONFIG[1]) as seed, tenant_transaction(seed, tenant_id=self.tenant):
            return str(seed.execute(
                'INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                (self.tenant,)).fetchone()[0])

    def connection(self):
        conn = _connect(_CONFIG[1])
        try:
            role = conn.execute('SELECT current_user,session_user,rolsuper,rolbypassrls '
                                'FROM pg_roles WHERE rolname=current_user').fetchone()
            if role != ('spine_app', 'spine_app', False, False):
                raise AssertionError('Expected the ordinary directly authenticated app role.')
            conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            return conn
        except BaseException:
            conn.close()
            raise

    def stage(self, *, card=True, literal='notice.drafted', actor=True, payload=None):
        cid = self.card if card is True else card
        body = dict(payload or {'fixture': 'same fictional payload'})
        if actor is True:
            actor = {'type': 'system_job', 'ref': 'fixture.fold'}
        if actor is not None:
            body['_actor'] = actor
        sid = str(self.conn.execute(
            'INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
            'VALUES(%s,%s,%s,%s) RETURNING staging_id',
            (self.tenant,cid,literal,json.dumps(body))).fetchone()[0])
        return FoldBinding(sid,cid,literal,actor)

    def result(self, binding):
        return resolve_fold_receipt(self.conn,tenant_id=self.tenant,binding=binding)

    def count(self, table):
        assert table in {'events','event_staging_outcomes','staging_quarantine'}
        return self.conn.execute('SELECT count(*) FROM spine.' + table +
                                 ' WHERE tenant_id=%s',(self.tenant,)).fetchone()[0]

    def test_exact_success_receipts_for_identical_payloads(self):
        a,b=self.stage(),self.stage()
        self.assertEqual(self.result(a), {'status':'pending'})
        self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),
                         {'sealed':2,'quarantined':0})
        ra,rb=self.result(a),self.result(b)
        self.assertEqual(ra['status'],'sealed')
        self.assertEqual(rb['status'],'sealed')
        self.assertNotEqual(ra['event_id'],rb['event_id'])
        for binding,result in [(a,ra),(b,rb)]:
            row=self.conn.execute('SELECT fold_staging_id,card_id,actor_type,actor_ref '
                'FROM spine.events WHERE tenant_id=%s AND event_id=%s',
                (self.tenant,result['event_id'])).fetchone()
            self.assertEqual(tuple(map(str,row)),
                (binding.staging_id,self.card,'system_job','fixture.fold'))

    def test_missing_wrong_actor_literal_subject_and_legacy_are_unavailable(self):
        a=self.stage()
        for b in [replace(a,staging_id=str(uuid4())),replace(a,card_id=None),
                  replace(a,literal='notice.approved'),replace(a,actor=None),
                  replace(a,actor={'type':'system_job','ref':'someone-else'})]:
            self.assertEqual(self.result(b),{'status':'unavailable'})
        self.conn.execute('UPDATE spine.event_staging SET folded=true WHERE staging_id=%s',
                          (a.staging_id,))
        self.assertEqual(self.result(a),{'status':'unavailable'})

    def test_quarantine_is_exact_and_reconciliation_does_not_change_it(self):
        b=self.stage(literal='notice.approved',actor=None)
        self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),
                         {'sealed':0,'quarantined':1})
        result=self.result(b)
        self.assertEqual(result['status'],'quarantined')
        self.assertEqual(set(result),{'status','quarantine_id'})
        self.conn.execute('UPDATE spine.staging_quarantine SET reconciled_at=now(),'
            "reconciled_by='operator.fixture',reconciled_reason='Fictional review' "
            'WHERE tenant_id=%s AND quarantine_id=%s',
            (self.tenant,result['quarantine_id']))
        self.assertEqual(self.result(b),result)

    def test_actual_null_card_success_and_quarantine_remain_null(self):
        a=self.stage(card=None,literal='degrade.entered',actor=None,
                     payload={'scope':'system'})
        b=self.stage(card=None,literal='report.received',actor=None)
        self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),
                         {'sealed':1,'quarantined':1})
        self.assertEqual(self.result(a)['status'],'sealed')
        self.assertEqual(self.result(b)['status'],'quarantined')
        self.assertIsNone(self.conn.execute('SELECT card_id FROM spine.events '
            'WHERE fold_staging_id=%s',(a.staging_id,)).fetchone()[0])
        self.assertEqual(self.result(replace(a,card_id=self.card)),{'status':'unavailable'})

    def test_explicit_machine_actor_is_not_promoted_or_newly_refused(self):
        b=self.stage(literal='correction.issued')
        self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),
                         {'sealed':1,'quarantined':0})
        self.assertEqual(self.result(b)['status'],'sealed')
        self.assertEqual(self.result(replace(b,actor={'type':'human','ref':'fixture.fold'})),
                         {'status':'unavailable'})

    def test_current_tenant_guard_and_actual_app_rls(self):
        b=self.stage()
        self.assertEqual(self.conn.execute('SELECT rolbypassrls,rolsuper FROM pg_roles '
            'WHERE rolname=current_user').fetchone(),(False,False))
        foreign=str(uuid4())
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(foreign,))
        with self.assertRaises(psycopg.Error):
            fold.fold_staging(self.conn,tenant_id=self.tenant)
        with self.assertRaises(ValueError):
            resolve_fold_receipt(self.conn,tenant_id=self.tenant,binding=b)
        self.assertEqual(resolve_fold_receipt(self.conn,tenant_id=foreign,binding=b),
                         {'status':'unavailable'})
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
        self.assertEqual(self.count('events'),0)
        self.assertEqual(self.result(b),{'status':'pending'})

    def test_outcome_source_and_quarantine_identity_are_immutable(self):
        a=self.stage(); b=self.stage(literal='notice.approved',actor=None)
        fold.fold_staging(self.conn,tenant_id=self.tenant)
        qid=self.result(b)['quarantine_id']
        statements=[
            ('UPDATE spine.event_staging_outcomes SET event_id=event_id WHERE staging_id=%s',(a.staging_id,)),
            ('UPDATE spine.event_staging SET folded=false WHERE staging_id=%s',(a.staging_id,)),
            ('UPDATE spine.staging_quarantine SET fold_staging_id=NULL WHERE quarantine_id=%s',(qid,)),
        ]
        for sql,args in statements:
            with self.subTest(sql=sql),self.assertRaises(psycopg.Error):
                self.conn.execute(sql,args)
        with self.assertRaises(psycopg.Error):
            self.owner.execute('TRUNCATE spine.event_staging_outcomes')
        self.assertEqual(self.count('event_staging_outcomes'),2)

    def test_sealed_receipt_survives_raw_cleanup_and_completed_id_cannot_recur(self):
        b=self.stage()
        fold.fold_staging(self.conn,tenant_id=self.tenant)
        result=self.result(b)
        self.conn.execute("UPDATE spine.event_staging SET payload='{}' WHERE staging_id=%s",
                          (b.staging_id,))
        self.assertEqual(self.result(b),result)
        self.owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(b.staging_id,))
        self.assertEqual(self.result(b),result)
        with self.assertRaises(psycopg.Error):
            self.conn.execute('INSERT INTO spine.event_staging(tenant_id,staging_id,card_id,literal,payload) '
                "VALUES(%s,%s,%s,'notice.drafted','{}')",(self.tenant,b.staging_id,self.card))
        self.assertEqual(self.count('event_staging_outcomes'),1)
        self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),{'sealed':0,'quarantined':0})

    def test_quarantine_binding_cannot_return_after_redaction_or_deletion(self):
        b=self.stage(literal='notice.approved',actor=None)
        fold.fold_staging(self.conn,tenant_id=self.tenant)
        result=self.result(b);qid=result['quarantine_id']
        original=self.conn.execute('SELECT staging_row FROM spine.staging_quarantine '
                                  'WHERE quarantine_id=%s',(qid,)).fetchone()[0]
        self.owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(b.staging_id,))
        self.assertEqual(self.result(b),result)
        self.conn.execute("UPDATE spine.staging_quarantine SET staging_row='{}' WHERE quarantine_id=%s",(qid,))
        self.assertEqual(self.result(b),{'status':'unavailable'})
        with self.assertRaises(psycopg.Error):
            self.conn.execute('UPDATE spine.staging_quarantine SET fold_binding_available=true '
                              'WHERE quarantine_id=%s',(qid,))
        self.conn.execute('UPDATE spine.staging_quarantine SET staging_row=%s WHERE quarantine_id=%s',
                          (json.dumps(original),qid))
        self.assertEqual(self.result(b),{'status':'unavailable'})
        self.owner.execute('DELETE FROM spine.staging_quarantine WHERE quarantine_id=%s',(qid,))
        self.assertEqual(self.result(b),{'status':'unavailable'})
        self.assertEqual(self.count('event_staging_outcomes'),1)
        with self.assertRaises(psycopg.Error):
            self.conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,quarantine_id,staging_row,reason) '
                "VALUES(%s,%s,'{}','Fictional reused ID')",(self.tenant,qid))

    def test_privileged_explicit_tenant_sequencer_contract_is_preserved(self):
        b=self.stage()
        self.owner.execute("SELECT set_config('app.tenant_id','',false)")
        self.assertEqual(fold.fold_staging(self.owner,tenant_id=self.tenant),{'sealed':1,'quarantined':0})
        self.assertEqual(self.result(b)['status'],'sealed')

    def test_old_quarantine_origin_cannot_be_backfilled(self):
        b=self.stage()
        qid=self.conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) '
            "VALUES(%s,'{}','Fictional legacy fixture') RETURNING quarantine_id",
            (self.tenant,)).fetchone()[0]
        with self.assertRaises(psycopg.Error):
            self.conn.execute('UPDATE spine.staging_quarantine SET fold_staging_id=%s '
                              'WHERE quarantine_id=%s',(b.staging_id,qid))

    def test_equal_unrelated_event_cannot_be_attached_and_receipt_fault_rolls_back(self):
        a=self.stage()
        fold.fold_staging(self.conn,tenant_id=self.tenant)
        first=self.result(a)['event_id']
        b=self.stage()
        with self.assertRaises(psycopg.Error):
            self.conn.execute('INSERT INTO spine.event_staging_outcomes(tenant_id,staging_id,event_id) '
                              'VALUES(%s,%s,%s)',(self.tenant,b.staging_id,first))
        with self.outcome_fault(),self.assertRaises(FoldOutcomeWriteFailed):
            fold.fold_staging(self.conn,tenant_id=self.tenant)
        self.assertEqual(self.count('events'),1)
        self.assertEqual(self.count('event_staging_outcomes'),1)
        self.assertEqual(self.count('staging_quarantine'),0)
        self.assertEqual(self.result(b),{'status':'pending'})

    def test_quarantine_receipt_fault_rolls_back_original_source(self):
        b=self.stage(literal='notice.approved',actor=None)
        with self.outcome_fault(),self.assertRaises(FoldOutcomeWriteFailed):
            fold.fold_staging(self.conn,tenant_id=self.tenant)
        self.assertEqual(self.count('staging_quarantine'),0)
        self.assertEqual(self.count('event_staging_outcomes'),0)
        self.assertEqual(self.result(b),{'status':'pending'})

    def test_outer_transaction_rollback_does_not_publish_any_outcome(self):
        b=self.stage()
        with self.assertRaisesRegex(RuntimeError,'fixture rollback'):
            with self.conn.transaction():
                fold.fold_staging(self.conn,tenant_id=self.tenant)
                self.assertEqual(self.result(b)['status'],'sealed')
                raise RuntimeError('fixture rollback')
        self.assertEqual(self.count('events'),0)
        self.assertEqual(self.result(b),{'status':'pending'})

    def _wait_lock(self,pid):
        until=time.monotonic()+8
        while time.monotonic()<until:
            row=self.owner.execute('SELECT wait_event_type FROM pg_stat_activity WHERE pid=%s',
                                   (pid,)).fetchone()
            if row and row[0]=='Lock': return
            time.sleep(.01)
        self.fail('Owned fold did not reach the expected database lock wait')

    def test_changed_source_during_lock_wait_is_folded_current_not_captured(self):
        b=self.stage()
        with self.connection() as worker,owned_pool(worker) as pool:
            with self.conn.transaction():
                self.conn.execute('SELECT 1 FROM spine.event_staging WHERE staging_id=%s FOR UPDATE',
                                  (b.staging_id,))
                future=pool.submit(fold.fold_staging,worker,tenant_id=self.tenant)
                self._wait_lock(worker.info.backend_pid)
                self.conn.execute('UPDATE spine.event_staging SET payload=%s WHERE staging_id=%s',
                    (json.dumps({'fixture':'new current value','_actor':{'type':'human','ref':'operator.current'}}),
                     b.staging_id))
            self.assertEqual(future.result(timeout=8),{'sealed':1,'quarantined':0})
        self.assertEqual(self.result(b),{'status':'unavailable'})
        current=replace(b,actor={'type':'human','ref':'operator.current'})
        self.assertEqual(self.result(current)['status'],'sealed')
        self.assertEqual(self.conn.execute('SELECT payload FROM spine.events WHERE fold_staging_id=%s',
            (b.staging_id,)).fetchone()[0],{'fixture':'new current value'})

    def test_deleted_source_during_wait_is_not_sealed(self):
        b=self.stage()
        # spine_app correctly has no DELETE. This controlled owner mutation tests
        # the actual application's fold against disappearance, without any grant.
        with self.connection() as worker,owned_pool(worker) as pool:
            with self.owner.transaction():
                self.owner.execute('SELECT 1 FROM spine.event_staging WHERE staging_id=%s FOR UPDATE',
                                   (b.staging_id,))
                future=pool.submit(fold.fold_staging,worker,tenant_id=self.tenant)
                self._wait_lock(worker.info.backend_pid)
                self.owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(b.staging_id,))
            self.assertEqual(future.result(timeout=8),{'sealed':0,'quarantined':0})
        self.assertEqual(self.count('events'),0)
        self.assertEqual(self.result(b),{'status':'unavailable'})

    def test_two_actual_app_folders_publish_one_outcome_per_source(self):
        b=self.stage()
        with self.connection() as first,self.connection() as second,owned_pool(first,second) as pool:
            with self.conn.transaction():
                self.conn.execute('SELECT 1 FROM spine.event_staging WHERE staging_id=%s FOR UPDATE',
                                  (b.staging_id,))
                f1=pool.submit(fold.fold_staging,first,tenant_id=self.tenant)
                self._wait_lock(first.info.backend_pid)
                f2=pool.submit(fold.fold_staging,second,tenant_id=self.tenant)
                self._wait_lock(second.info.backend_pid)
            results=[f1.result(timeout=8),f2.result(timeout=8)]
        self.assertEqual(sorted(r['sealed'] for r in results),[0,1])
        self.assertEqual(self.count('event_staging_outcomes'),1)
        self.assertEqual(self.result(b)['status'],'sealed')

    def test_fold_first_keeps_observed_actor_when_later_raw_edit_waits(self):
        b=self.stage();entered=threading.Event();release=threading.Event()
        class PausedCursor(psycopg.Cursor):
            def execute(cursor,query,*args,**kwargs):
                result=super().execute(query,*args,**kwargs)
                if isinstance(query,str) and query.startswith('INSERT INTO spine.events '):
                    entered.set()
                    if not release.wait(8):raise AssertionError('Fixture release was not signalled')
                return result
        with self.connection() as worker,self.connection() as writer,owned_pool(worker,writer) as pool:
            worker.cursor_factory=PausedCursor
            f1=pool.submit(fold.fold_staging,worker,tenant_id=self.tenant)
            self.assertTrue(entered.wait(8))
            f2=pool.submit(writer.execute,'UPDATE spine.event_staging SET payload=%s '
                'WHERE staging_id=%s',(json.dumps({'_actor':{'type':'human','ref':'operator.later'}}),b.staging_id))
            try:self._wait_lock(writer.info.backend_pid)
            finally:release.set()
            self.assertEqual(f1.result(timeout=8),{'sealed':1,'quarantined':0})
            f2.result(timeout=8)
        self.assertEqual(self.result(b)['status'],'sealed')
        self.assertEqual(self.result(replace(b,actor={'type':'human','ref':'operator.later'})),
                         {'status':'unavailable'})

    def test_source_changes_before_selection_use_the_current_binding(self):
        b=self.stage()
        new={'type':'human','ref':'operator.before'}
        self.conn.execute('UPDATE spine.event_staging SET payload=%s WHERE staging_id=%s',
            (json.dumps({'_actor':new}),b.staging_id))
        fold.fold_staging(self.conn,tenant_id=self.tenant)
        self.assertEqual(self.result(b),{'status':'unavailable'})
        self.assertEqual(self.result(replace(b,actor=new))['status'],'sealed')

    def test_quarantine_initial_binding_is_derived_not_claimed(self):
        b=self.stage()
        qid=self.conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason,fold_binding_available) '
            "VALUES(%s,'{}','Fictional legacy shape',true) RETURNING quarantine_id",(self.tenant,)).fetchone()[0]
        self.assertFalse(self.conn.execute('SELECT fold_binding_available FROM spine.staging_quarantine '
                                         'WHERE quarantine_id=%s',(qid,)).fetchone()[0])
        with self.assertRaises(psycopg.Error):
            self.conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason,fold_staging_id) '
                "VALUES(%s,'{}','Fictional mismatched original',%s)",(self.tenant,b.staging_id))

    def test_legacy_origin_and_wrong_subject_actor_cannot_claim_a_pending_source(self):
        b=self.stage()
        other_card=self.new_card()
        # These SQL-valid fabricated rows are deliberate substitution attempts,
        # not a claim that their fixture canonical bytes form a verified chain.
        for origin,card,ref in [(None,self.card,'fixture.fold'),
                               (b.staging_id,other_card,'fixture.fold'),
                               (b.staging_id,self.card,'operator.wrong')]:
            with self.subTest(origin=origin,card=card,ref=ref):
                with self.assertRaises(psycopg.Error),self.conn.transaction():
                    eid=self.conn.execute('INSERT INTO spine.events '
                        '(tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash,fold_staging_id) '
                        "VALUES(%s,1,%s,'notice.drafted','system_job',%s,%s,%s,%s,%s) RETURNING event_id",
                        (self.tenant,card,ref,json.dumps({'fixture':'same fictional payload'}),
                         b'fictional invalid proof',b'fictional invalid proof',origin)).fetchone()[0]
                    self.conn.execute('INSERT INTO spine.event_staging_outcomes(tenant_id,staging_id,event_id) '
                        'VALUES(%s,%s,%s)',(self.tenant,b.staging_id,eid))
                self.assertEqual(self.count('events'),0)
                self.assertEqual(self.count('event_staging_outcomes'),0)
                self.assertEqual(self.result(b),{'status':'pending'})

    def test_immediate_constraint_override_fails_atomically_and_default_remains_usable(self):
        b=self.stage()
        # A diagnostic of an unsupported override, not acceptance of that mode.
        with self.conn.transaction():
            self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
            with self.assertRaises(FoldOutcomeWriteFailed):
                fold.fold_staging(self.conn,tenant_id=self.tenant)
        self.assertEqual(self.count('events'),0)
        self.assertEqual(self.count('staging_quarantine'),0)
        self.assertEqual(self.result(b),{'status':'pending'})
        self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),{'sealed':1,'quarantined':0})

    def test_deleting_source_before_fold_commit_refuses_and_rolls_back_whole_transaction(self):
        b=self.stage()
        with self.assertRaises(psycopg.Error),self.owner.transaction():
            fold.fold_staging(self.owner,tenant_id=self.tenant)
            self.owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(b.staging_id,))
        self.assertEqual(self.count('events'),0)
        self.assertEqual(self.count('event_staging_outcomes'),0)
        self.assertEqual(self.result(b),{'status':'pending'})

    @contextmanager
    def outcome_fault(self,sqlstate='P0001'):
        assert sqlstate in {'P0001','57014'}
        name='fixture_fold_fault_'+uuid4().hex
        self.owner.execute(f"CREATE FUNCTION spine.{name}() RETURNS trigger LANGUAGE plpgsql AS $$ "
            f"BEGIN RAISE EXCEPTION 'Fictional receipt failure' USING ERRCODE='{sqlstate}'; END $$")
        self.owner.execute(f'CREATE TRIGGER {name} BEFORE INSERT ON spine.event_staging_outcomes '
                           f'FOR EACH ROW EXECUTE FUNCTION spine.{name}()')
        try:yield
        finally:
            self.owner.execute(f'DROP TRIGGER {name} ON spine.event_staging_outcomes')
            self.owner.execute(f'DROP FUNCTION spine.{name}()')

    def insert_origin_event(self,b):
        import hashlib
        actor=b.actor or {'type':'system_job','ref':'unattributed'}
        payload={'fixture':'same fictional payload'}
        envelope={'tenant_id':self.tenant,'seq':1,'card_id':b.card_id,
                  'literal':b.literal,'actor':actor,'payload':payload}
        canonical=fold._canonical(envelope)
        return self.conn.execute('INSERT INTO spine.events '
            '(tenant_id,seq,card_id,literal,actor_type,actor_ref,payload,canonical_bytes,row_hash,fold_staging_id) '
            'VALUES(%s,1,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING event_id',
            (self.tenant,b.card_id,b.literal,actor['type'],actor['ref'],json.dumps(payload),
             canonical,hashlib.sha256(canonical).digest(),b.staging_id)).fetchone()[0]

    def test_nonnull_event_origin_cannot_precede_source_insertion(self):
        b=FoldBinding(str(uuid4()),self.card,'notice.drafted',{'type':'system_job','ref':'fixture.fold'})
        with self.conn.transaction():
            with self.assertRaises(psycopg.Error) as raised,self.conn.transaction():
                self.insert_origin_event(b)
            self.assertEqual(raised.exception.sqlstate,FOLD_OUTCOME_SQLSTATE)
            self.assertEqual(self.count('events'),0)
            self.assertEqual(self.count('event_staging_outcomes'),0)
            self.assertEqual(self.result(b),{'status':'unavailable'})

    def test_origin_insert_associates_immediately_and_cannot_commit_uncompleted_source(self):
        b=self.stage()
        with self.assertRaises(psycopg.Error),self.conn.transaction():
            eid=self.insert_origin_event(b)
            self.assertEqual(str(self.conn.execute('SELECT event_id FROM spine.event_staging_outcomes '
                'WHERE tenant_id=%s AND staging_id=%s',(self.tenant,b.staging_id)).fetchone()[0]),str(eid))
            # No later explicit association or folded marker: commit must fail.
        self.assertEqual(self.count('events'),0)
        self.assertEqual(self.result(b),{'status':'pending'})

    def test_quarantine_origin_cannot_commit_uncompleted_source(self):
        b=self.stage(literal='notice.approved',actor=None)
        original={'staging_id':b.staging_id,'card_id':b.card_id,'literal':b.literal,
                  'payload':{'fixture':'same fictional payload'}}
        with self.assertRaises(psycopg.Error),self.conn.transaction():
            qid=self.conn.execute('INSERT INTO spine.staging_quarantine '
                '(tenant_id,staging_row,reason,fold_staging_id) VALUES(%s,%s,%s,%s) RETURNING quarantine_id',
                (self.tenant,json.dumps(original),'Fictional manual fixture',b.staging_id)).fetchone()[0]
            self.assertEqual(str(self.conn.execute('SELECT quarantine_id FROM spine.event_staging_outcomes '
                'WHERE tenant_id=%s AND staging_id=%s',(self.tenant,b.staging_id)).fetchone()[0]),str(qid))
        self.assertEqual(self.count('staging_quarantine'),0)
        self.assertEqual(self.result(b),{'status':'pending'})

    def test_source_cannot_be_recreated_between_origin_and_transaction_completion(self):
        b=self.stage()
        with self.assertRaises(psycopg.Error),self.owner.transaction():
            # The event is inserted as spine_app; maintenance DELETE is the old
            # owner-only right. Both share this explicit transaction for the
            # strongest source-replacement attempt without broadening grants.
            self.owner.execute('SET LOCAL ROLE spine_app')
            original=self.conn
            try:
                self.conn=self.owner
                self.insert_origin_event(b)
            finally:self.conn=original
            self.owner.execute('RESET ROLE')
            self.owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(b.staging_id,))
            self.owner.execute('INSERT INTO spine.event_staging(tenant_id,staging_id,card_id,literal,payload,folded) '
                'VALUES(%s,%s,%s,%s,%s,true)',(self.tenant,b.staging_id,b.card_id,b.literal,
                json.dumps({'fixture':'same fictional payload','_actor':b.actor})))
        self.assertEqual(self.count('events'),0)
        self.assertEqual(self.count('event_staging_outcomes'),0)
        self.assertEqual(self.result(b),{'status':'pending'})

    def test_completed_staging_identity_cannot_be_reused_by_update(self):
        a=self.stage();fold.fold_staging(self.conn,tenant_id=self.tenant)
        receipt=self.result(a)
        self.owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(a.staging_id,))
        b=self.stage()
        with self.assertRaises(psycopg.Error):
            self.conn.execute('UPDATE spine.event_staging SET staging_id=%s WHERE staging_id=%s',
                              (a.staging_id,b.staging_id))
        self.assertEqual(self.result(a),receipt)
        self.assertEqual(self.result(b),{'status':'pending'})

    def test_completed_quarantine_identity_cannot_be_reused_by_update(self):
        a=self.stage(literal='notice.approved',actor=None)
        fold.fold_staging(self.conn,tenant_id=self.tenant)
        qid=self.result(a)['quarantine_id']
        self.owner.execute('DELETE FROM spine.staging_quarantine WHERE quarantine_id=%s',(qid,))
        other=self.conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) '
            "VALUES(%s,'{}','Fictional legacy null origin') RETURNING quarantine_id",(self.tenant,)).fetchone()[0]
        with self.assertRaises(psycopg.Error):
            self.conn.execute('UPDATE spine.staging_quarantine SET quarantine_id=%s WHERE quarantine_id=%s',(qid,other))
        self.assertIsNone(self.conn.execute('SELECT fold_staging_id FROM spine.staging_quarantine '
                                           'WHERE quarantine_id=%s',(other,)).fetchone()[0])
        self.assertEqual(self.result(a),{'status':'unavailable'})

    def test_association_query_cancellation_is_not_misreported_as_poison_source(self):
        b=self.stage()
        with self.outcome_fault('57014'),self.assertRaises(FoldOutcomeWriteFailed):
            fold.fold_staging(self.conn,tenant_id=self.tenant)
        self.assertEqual(self.count('events'),0)
        self.assertEqual(self.count('staging_quarantine'),0)
        self.assertEqual(self.result(b),{'status':'pending'})


METHODS = (
    'test_exact_success_receipts_for_identical_payloads',
    'test_missing_wrong_actor_literal_subject_and_legacy_are_unavailable',
    'test_quarantine_is_exact_and_reconciliation_does_not_change_it',
    'test_actual_null_card_success_and_quarantine_remain_null',
    'test_explicit_machine_actor_is_not_promoted_or_newly_refused',
    'test_current_tenant_guard_and_actual_app_rls',
    'test_outcome_source_and_quarantine_identity_are_immutable',
    'test_sealed_receipt_survives_raw_cleanup_and_completed_id_cannot_recur',
    'test_quarantine_binding_cannot_return_after_redaction_or_deletion',
    'test_privileged_explicit_tenant_sequencer_contract_is_preserved',
    'test_old_quarantine_origin_cannot_be_backfilled',
    'test_equal_unrelated_event_cannot_be_attached_and_receipt_fault_rolls_back',
    'test_quarantine_receipt_fault_rolls_back_original_source',
    'test_outer_transaction_rollback_does_not_publish_any_outcome',
    'test_changed_source_during_lock_wait_is_folded_current_not_captured',
    'test_deleted_source_during_wait_is_not_sealed',
    'test_two_actual_app_folders_publish_one_outcome_per_source',
    'test_fold_first_keeps_observed_actor_when_later_raw_edit_waits',
    'test_source_changes_before_selection_use_the_current_binding',
    'test_quarantine_initial_binding_is_derived_not_claimed',
    'test_legacy_origin_and_wrong_subject_actor_cannot_claim_a_pending_source',
    'test_immediate_constraint_override_fails_atomically_and_default_remains_usable',
    'test_deleting_source_before_fold_commit_refuses_and_rolls_back_whole_transaction',
    'test_nonnull_event_origin_cannot_precede_source_insertion',
    'test_origin_insert_associates_immediately_and_cannot_commit_uncompleted_source',
    'test_quarantine_origin_cannot_commit_uncompleted_source',
    'test_source_cannot_be_recreated_between_origin_and_transaction_completion',
    'test_completed_staging_identity_cannot_be_reused_by_update',
    'test_completed_quarantine_identity_cannot_be_reused_by_update',
    'test_association_query_cancellation_is_not_misreported_as_poison_source',
)


def load_tests(loader, tests, pattern):
    discovered = set(loader.getTestCaseNames(FoldReceipts))
    if discovered != set(METHODS) or len(METHODS) != 30:
        raise RuntimeError('The exact thirty-method receipt inventory changed.')
    return unittest.TestSuite(FoldReceipts(name) for name in METHODS)
