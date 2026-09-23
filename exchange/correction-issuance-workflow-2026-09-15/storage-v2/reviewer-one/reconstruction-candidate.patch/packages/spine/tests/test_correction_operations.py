"""Fictional PG witnesses for durable issuance identity and original input."""
from concurrent.futures import ThreadPoolExecutor
import json
import time
import unittest
from unittest import mock
from uuid import uuid4

import psycopg

from packages.spine.notify.correction import stage_correction
from packages.spine.notify import correction_operations as operations
from packages.spine.notify.compose import artifact_hash, record_approval
from packages.spine.notify.lifecycle import withdraw_from_approved_notice
from packages.spine.store import fold
from packages.spine.store.fold_receipts import resolve_fold_receipt
from packages.spine.tests import db_util, test_correction_receipt as receipt_fixture
from packages.spine.tests import test_confession as notice_fixture


class CorrectionOperations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        receipt_fixture.CorrectionReceipt.setUp(self)
        self.operator = str(self.conn.execute(
            'INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash) '
            "VALUES(%s,'operator.correction','Fictional correction operator',crypt('fixture',gen_salt('bf'))) "
            'RETURNING operator_id', (self.tenant,),
        ).fetchone()[0])

    def connection(self, *, app=True):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        if app:
            conn.execute('SET ROLE spine_app')
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        conn.execute("SET statement_timeout='5s'")
        return conn

    def associate(self, conn, staged, *, operation=None, operator=None, issued_by=None):
        operation = operation or str(uuid4())
        return str(conn.execute(
            'INSERT INTO spine.correction_issuance_operations '
            '(tenant_id,operation_id,operator_id,card_id,staging_id,issued_by) '
            'VALUES(%s,%s,%s,%s,%s,%s) RETURNING operation_id',
            (self.tenant, operation, operator or self.operator, self.card,
             staged.binding.staging_id, issued_by or self.args['actor_ref']),
        ).fetchone()[0])

    def issue(self):
        with self.conn.transaction():
            staged = stage_correction(self.conn, **self.args)
            operation = self.associate(self.conn, staged)
        return operation, staged

    def outcome(self, staged):
        return resolve_fold_receipt(self.conn, tenant_id=self.tenant, binding=staged.binding)

    def test_pending_original_payload_and_subject_cannot_move(self):
        _, staged = self.issue()
        for clause, args in (
            ("payload=jsonb_set(payload,'{reason}',%s::jsonb)", (json.dumps('A different fictional reason.'),)),
            ('card_id=%s', (str(uuid4()),)),
            ("literal='notice.drafted'", ()),
            ('folded=true', ()),
        ):
            with self.subTest(clause=clause), self.assertRaises(psycopg.Error):
                self.conn.execute('UPDATE spine.event_staging SET '+clause+' WHERE staging_id=%s',
                                  (*args, staged.binding.staging_id))
        self.assertEqual(self.outcome(staged), {'status':'pending'})
        self.assertEqual(self.conn.execute('SELECT payload->>\'reason\' FROM spine.event_staging '
            'WHERE staging_id=%s', (staged.binding.staging_id,)).fetchone()[0], self.args['reason'])

    def test_atomic_handoff_seals_actual_original_and_allows_raw_cleanup(self):
        operation, staged = self.issue()
        self.assertEqual(fold.fold_staging(self.conn, tenant_id=self.tenant), {'sealed':1,'quarantined':0})
        result = self.outcome(staged)
        self.assertEqual(result['status'], 'sealed')
        row = self.conn.execute('SELECT payload,fold_staging_id FROM spine.events WHERE event_id=%s',
                                (result['event_id'],)).fetchone()
        self.assertEqual(row[0]['reason'], self.args['reason'])
        self.assertEqual(str(row[1]), staged.binding.staging_id)
        owner = self.connection(app=False)
        owner.execute("UPDATE spine.event_staging SET payload='{}' WHERE staging_id=%s",
                      (staged.binding.staging_id,))
        owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s', (staged.binding.staging_id,))
        self.assertEqual(self.outcome(staged), result)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.correction_issuance_operations '
            'WHERE operation_id=%s', (operation,)).fetchone()[0], 1)

    def test_deleted_pending_identity_cannot_be_inserted_or_updated_back(self):
        operation, staged = self.issue()
        owner = self.connection(app=False)
        payload = owner.execute('SELECT payload FROM spine.event_staging WHERE staging_id=%s',
                                (staged.binding.staging_id,)).fetchone()[0]
        owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s', (staged.binding.staging_id,))
        self.assertEqual(self.outcome(staged), {'status':'unavailable'})
        with self.assertRaises(psycopg.Error):
            self.conn.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                "VALUES(%s,%s,%s,'correction.issued',%s)",
                (staged.binding.staging_id,self.tenant,self.card,json.dumps(payload)))
        other = stage_correction(self.conn, **self.args)
        with self.assertRaises(psycopg.Error):
            self.conn.execute('UPDATE spine.event_staging SET staging_id=%s WHERE staging_id=%s',
                              (staged.binding.staging_id,other.binding.staging_id))
        with self.assertRaises(psycopg.Error):
            self.associate(self.conn, other, operation=operation)
        self.assertEqual(self.outcome(staged), {'status':'unavailable'})

    def test_metadata_cannot_be_rebound_removed_or_truncated_even_in_replica_mode(self):
        operation, staged = self.issue()
        owner = self.connection(app=False)
        owner.execute("SET session_replication_role='replica'")
        for sql, args in (
            ('UPDATE spine.correction_issuance_operations SET staging_id=%s WHERE operation_id=%s',
             (str(uuid4()),operation)),
            ('DELETE FROM spine.correction_issuance_operations WHERE operation_id=%s',(operation,)),
            ('TRUNCATE spine.correction_issuance_operations',()),
        ):
            with self.subTest(sql=sql), self.assertRaises(psycopg.Error):
                owner.execute(sql,args)
        self.assertEqual(self.outcome(staged), {'status':'pending'})

    def test_operation_and_stage_rollback_together(self):
        class Abort(Exception): pass
        with self.assertRaises(Abort), self.conn.transaction():
            staged = stage_correction(self.conn, **self.args)
            operation = self.associate(self.conn, staged)
            raise Abort()
        self.assertEqual(self.outcome(staged), {'status':'unavailable'})
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.correction_issuance_operations '
            'WHERE operation_id=%s',(operation,)).fetchone()[0],0)

    def test_association_requires_actual_pending_actor_and_tenant(self):
        staged = stage_correction(self.conn, **self.args)
        for changes in ({'operator':str(uuid4())},{'issued_by':'another.operator'}):
            with self.subTest(changes=changes), self.assertRaises(psycopg.Error):
                self.associate(self.conn,staged,**changes)
        fold.fold_staging(self.conn,tenant_id=self.tenant)
        with self.assertRaises(psycopg.Error):
            self.associate(self.conn,staged)

    def test_quarantine_transfer_remains_exact_then_redaction_is_unavailable(self):
        _, staged = self.issue()
        with mock.patch.object(fold,'_canonical',side_effect=ValueError('Fictional fold failure')):
            self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),{'sealed':0,'quarantined':1})
        result = self.outcome(staged)
        self.assertEqual(result['status'],'quarantined')
        self.conn.execute("UPDATE spine.staging_quarantine SET staging_row='{}' WHERE quarantine_id=%s",
                          (result['quarantine_id'],))
        self.assertEqual(self.outcome(staged),{'status':'unavailable'})

    def test_supported_handoff_wait_keeps_original_input_until_fold(self):
        _, staged = self.issue()
        owner = self.connection()
        reader = self.connection()
        owner.execute('BEGIN')
        owner.execute('SELECT staging_id FROM spine.event_staging WHERE staging_id=%s FOR UPDATE',
                      (staged.binding.staging_id,))
        with ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(fold.fold_staging,reader,tenant_id=self.tenant)
            deadline=time.monotonic()+3
            while time.monotonic()<deadline:
                waiting=self.conn.execute('SELECT %s=ANY(pg_blocking_pids(%s))',
                    (owner.info.backend_pid,reader.info.backend_pid)).fetchone()[0]
                if waiting:break
                time.sleep(.01)
            self.assertTrue(waiting,'actual source-row wait not observed')
            owner.execute('COMMIT')
            self.assertEqual(future.result(timeout=5),{'sealed':1,'quarantined':0})
        self.assertEqual(self.outcome(staged)['status'],'sealed')

    def test_old_repeatable_read_cannot_rewrite_newly_bound_input(self):
        staged = stage_correction(self.conn, **self.args)
        old = self.connection()
        old.execute('BEGIN ISOLATION LEVEL REPEATABLE READ')
        old.execute('SELECT count(*) FROM spine.correction_issuance_operations').fetchone()
        self.associate(self.conn, staged)
        with self.assertRaises(psycopg.Error):
            old.execute("UPDATE spine.event_staging SET payload=jsonb_set(payload,'{reason}',%s::jsonb) "
                        'WHERE staging_id=%s', (json.dumps('A changed reason.'), staged.binding.staging_id))
        old.execute('ROLLBACK')

    def test_old_repeatable_read_cannot_reinsert_deleted_operation_identity(self):
        staged = stage_correction(self.conn, **self.args)
        old = self.connection()
        old.execute('BEGIN ISOLATION LEVEL REPEATABLE READ')
        old.execute('SELECT count(*) FROM spine.correction_issuance_operations').fetchone()
        self.associate(self.conn, staged)
        payload = self.conn.execute('SELECT payload FROM spine.event_staging WHERE staging_id=%s',
                                    (staged.binding.staging_id,)).fetchone()[0]
        self.connection(app=False).execute('DELETE FROM spine.event_staging WHERE staging_id=%s',
                                          (staged.binding.staging_id,))
        with self.assertRaises(psycopg.Error):
            old.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) '
                        "VALUES(%s,%s,%s,'correction.issued',%s)",
                        (staged.binding.staging_id,self.tenant,self.card,json.dumps(payload)))
        old.execute('ROLLBACK')

    def test_nested_operation_record_returns_actual_identity_and_read_only_receipt_is_allowed(self):
        operation = str(uuid4())
        with self.assertRaisesRegex(ValueError, 'owned transaction'), self.conn.cursor() as cur:
            operations.lock_operation(cur, tenant_id=self.tenant, operation_id=operation)
        with self.conn.transaction(), self.conn.cursor() as cur:
            self.assertIsNone(operations.lock_operation(cur, tenant_id=self.tenant, operation_id=operation))
            staged = stage_correction(self.conn, **self.args)
            with self.conn.transaction():
                row = operations.record_operation(cur, tenant_id=self.tenant, operation_id=operation,
                    operator_id=self.operator, staged=staged, captured=dict.fromkeys(operations.FIELDS))
            self.assertEqual(str(row['staging_id']), staged.binding.staging_id)
            self.assertEqual(row['issued_by'], self.args['actor_ref'])
        old = self.connection()
        old.execute('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY')
        self.assertEqual(resolve_fold_receipt(old,tenant_id=self.tenant,binding=staged.binding),
                         {'status':'pending'})
        old.execute('ROLLBACK')

    def test_absent_key_wait_and_equivalent_uuid_retry_find_one_actual_stage(self):
        operation = str(uuid4())
        first, second = self.connection(), self.connection()
        first.execute('BEGIN')
        with first.cursor() as cur:
            self.assertIsNone(operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation))
            staged = stage_correction(first, **self.args)
            operations.record_operation(cur,tenant_id=self.tenant,operation_id=operation,
                operator_id=self.operator,staged=staged,captured=dict.fromkeys(operations.FIELDS))
        def recover():
            with second.transaction(), second.cursor() as cur:
                return operations.lock_operation(cur,tenant_id=self.tenant.upper(),operation_id=operation.upper())
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(recover)
            deadline=time.monotonic()+3
            while time.monotonic()<deadline:
                waiting=self.conn.execute('SELECT %s=ANY(pg_blocking_pids(%s))',
                    (first.info.backend_pid,second.info.backend_pid)).fetchone()[0]
                if waiting:break
                time.sleep(.01)
            self.assertTrue(waiting,'the actual absent-key advisory wait did not occur')
            first.execute('COMMIT')
            row=future.result(timeout=5)
        self.assertEqual(str(row['staging_id']),staged.binding.staging_id)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s '
            "AND literal='correction.issued'",(self.tenant,)).fetchone()[0],1)

    def test_repeatable_read_refuses_new_staging_identity_and_operation_insertion(self):
        staged = stage_correction(self.conn, **self.args)
        old = self.connection()
        for write in ('new staging','new operation','move unrelated staging'):
            with self.subTest(write=write):
                old.execute('BEGIN ISOLATION LEVEL REPEATABLE READ')
                with self.assertRaises(psycopg.Error):
                    if write == 'new staging':
                        old.execute("INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) "
                                    "VALUES(%s,%s,'notice.drafted','{}')",(self.tenant,self.card))
                    elif write == 'new operation':
                        self.associate(old,staged)
                    else:
                        old.execute('UPDATE spine.event_staging SET staging_id=%s WHERE staging_id=%s',
                                    (str(uuid4()),staged.binding.staging_id))
                old.execute('ROLLBACK')

    def blocked(self, owner, waiter):
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            if self.conn.execute('SELECT %s=ANY(pg_blocking_pids(%s))',
                    (owner.info.backend_pid,waiter.info.backend_pid)).fetchone()[0]:
                return
            time.sleep(.01)
        self.fail('The expected real transaction wait did not occur')

    def ownership_commit_race(self, mode, *, rollback=False):
        # Maintained from independent reviewer one's probes/fold_followup:
        # the BEFORE lookup precedes a real conflicting staging-key wait.
        staged=stage_correction(self.conn,**self.args)
        original=self.conn.execute('SELECT payload FROM spine.event_staging WHERE staging_id=%s',
                                   (staged.binding.staging_id,)).fetchone()[0]
        changed={**original,'reason':'A different fictional reason introduced during cleanup.'}
        other=stage_correction(self.conn,**{**self.args,'reason':changed['reason']}) if mode=='update' else None
        extra_id=str(uuid4()) if mode=='bulk' else None
        owner=self.connection(app=False)
        writer=self.connection()
        owner.execute('BEGIN')
        operation=str(uuid4())
        with owner.cursor() as cur:
            self.assertIsNone(operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation))
            operations.record_operation(cur,tenant_id=self.tenant,operation_id=operation,
                operator_id=self.operator,staged=staged,captured=dict.fromkeys(operations.FIELDS))
        owner.execute('DELETE FROM spine.event_staging WHERE staging_id=%s',(staged.binding.staging_id,))
        def write():
            try:
                if mode in ('insert','bulk'):
                    values=[(staged.binding.staging_id,self.tenant,self.card,json.dumps(changed))]
                    if extra_id:values.insert(0,(extra_id,self.tenant,self.card,json.dumps(changed)))
                    writer.execute('INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) VALUES '+
                        ','.join(["(%s,%s,%s,'correction.issued',%s)"]*len(values)),
                        tuple(v for row in values for v in row))
                else:
                    writer.execute('UPDATE spine.event_staging SET staging_id=%s WHERE staging_id=%s',
                                   (staged.binding.staging_id,other.binding.staging_id))
                return {'accepted':True}
            except psycopg.Error as exc:
                return {'accepted':False,'sqlstate':exc.sqlstate,'message':str(exc)}
        with ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(write)
            try:self.blocked(owner,writer)
            finally:owner.execute('ROLLBACK' if rollback else 'COMMIT')
            result=future.result(timeout=6)
        result['outcome_before_fold']=self.outcome(staged)
        result['fold']=fold.fold_staging(self.conn,tenant_id=self.tenant)
        result['outcome']=self.outcome(staged)
        if result['outcome']['status']=='sealed':
            result['sealed_reason']=self.conn.execute("SELECT payload->>'reason' FROM spine.events WHERE event_id=%s",
                                                     (result['outcome']['event_id'],)).fetchone()[0]
        with self.conn.transaction(),self.conn.cursor() as cur:
            retained=operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation)
        result['retained_staging_id']=str(retained['staging_id']) if retained else None
        print(json.dumps({'mode':mode,'owner_rollback':rollback,**result}),flush=True)
        self.assertFalse(result['accepted'],'The identity must not be reusable after a real ownership/key wait')
        if rollback:
            self.assertIsNone(retained)
            self.assertEqual(result['sqlstate'],'23505')
            self.assertEqual(result['outcome']['status'],'sealed')
            self.assertEqual(result['sealed_reason'],self.args['reason'])
        else:
            self.assertEqual(result['outcome_before_fold'],{'status':'unavailable'})
            self.assertEqual(result['outcome'],{'status':'unavailable'})
            self.assertEqual(result['retained_staging_id'],staged.binding.staging_id)
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.events WHERE fold_staging_id=%s',
                                              (staged.binding.staging_id,)).fetchone()[0],0)
        if extra_id:
            self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE staging_id=%s',
                                              (extra_id,)).fetchone()[0],0)
        if other:
            self.assertEqual(self.outcome(other)['status'],'sealed')

    def test_insert_cannot_reuse_deleted_pending_id_after_commit_wait(self):
        self.ownership_commit_race('insert')

    def test_identity_update_cannot_reuse_deleted_pending_id_after_commit_wait(self):
        self.ownership_commit_race('update')

    def test_bulk_insert_rolls_back_earlier_unowned_row_after_ownership_wait(self):
        self.ownership_commit_race('bulk')

    def test_owner_rollback_retains_original_for_both_waiting_writes(self):
        for mode in ('insert','update'):
            with self.subTest(mode=mode):self.ownership_commit_race(mode,rollback=True)

    def test_one_transaction_stage_operation_fold_and_cleanup_keeps_exact_sealed_source(self):
        with self.conn.transaction(),self.conn.cursor() as cur:
            operation=str(uuid4())
            operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation)
            staged=stage_correction(self.conn,**self.args)
            operations.record_operation(cur,tenant_id=self.tenant,operation_id=operation,
                operator_id=self.operator,staged=staged,captured=dict.fromkeys(operations.FIELDS))
            self.assertEqual(fold.fold_staging(self.conn,tenant_id=self.tenant),{'sealed':1,'quarantined':0})
            result=self.outcome(staged)
        self.connection(app=False).execute('DELETE FROM spine.event_staging WHERE staging_id=%s',
                                          (staged.binding.staging_id,))
        self.assertEqual(self.outcome(staged),result)
        self.assertEqual(self.conn.execute("SELECT payload->>'reason' FROM spine.events WHERE event_id=%s",
                                          (result['event_id'],)).fetchone()[0],self.args['reason'])

    def test_before_and_after_guards_are_always_with_fresh_snapshot_function(self):
        rows=self.conn.execute("SELECT t.tgname,t.tgtype,t.tgenabled,p.provolatile FROM pg_trigger t "
            "JOIN pg_proc p ON p.oid=t.tgfoid WHERE t.tgrelid='spine.event_staging'::regclass "
            "AND t.tgname IN ('correction_operation_keeps_input','correction_operation_keeps_input_after') "
            'ORDER BY t.tgname').fetchall()
        self.assertEqual(rows,[('correction_operation_keeps_input',23,'A','v'),
                               ('correction_operation_keeps_input_after',21,'A','v')])

    def test_operator_deactivation_winning_row_wait_refuses_capture_and_rolls_back(self):
        owner=self.connection(app=False);writer=self.connection()
        owner.execute('BEGIN')
        owner.execute('SELECT 1 FROM spine.operators WHERE operator_id=%s FOR UPDATE',(self.operator,))
        operation=str(uuid4());holder={}
        def issue():
            try:
                with writer.transaction(),writer.cursor() as cur:
                    operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation)
                    staged=stage_correction(writer,**self.args);holder['id']=staged.binding.staging_id
                    operations.record_operation(cur,tenant_id=self.tenant,operation_id=operation,
                        operator_id=self.operator,staged=staged,captured=dict.fromkeys(operations.FIELDS))
                return None
            except psycopg.Error as exc:return exc.sqlstate
        with ThreadPoolExecutor(max_workers=1) as pool:
            future=pool.submit(issue)
            try:
                self.blocked(owner,writer)
                owner.execute('UPDATE spine.operators SET active=false WHERE operator_id=%s',(self.operator,))
            finally:owner.execute('COMMIT')
            self.assertIsNotNone(future.result(timeout=6))
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.correction_issuance_operations '
                                          'WHERE operation_id=%s',(operation,)).fetchone()[0],0)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE staging_id=%s',
                                          (holder['id'],)).fetchone()[0],0)

    def test_foreign_session_cannot_read_or_lock_retained_operation(self):
        operation,staged=self.issue();foreign=self.connection()
        foreign.execute("SELECT set_config('app.tenant_id',%s,false)",(str(uuid4()),))
        self.assertEqual(foreign.execute('SELECT operation_id FROM spine.correction_issuance_operations '
                                        'WHERE operation_id=%s',(operation,)).fetchall(),[])
        with self.assertRaises(Exception),foreign.transaction(),foreign.cursor() as cur:
            operations.lock_operation(cur,tenant_id=self.tenant,operation_id=operation)
        self.assertEqual(self.outcome(staged),{'status':'pending'})


class CorrectionOperationSource(unittest.TestCase):
    """Reuse only the named source fixture helpers, never its test suite."""
    _n = 0
    _seed_member = notice_fixture.Confession._seed_member
    _a_signed_notice = notice_fixture.Confession._a_signed_notice

    @classmethod
    def setUpClass(cls):
        notice_fixture.Confession.setUpClass.__func__(cls)
        cls.operator = str(cls.conn.execute(
            'INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash) '
            "VALUES(%s,'operator.correction','Fictional correction operator',crypt('fixture',gen_salt('bf'))) "
            'RETURNING operator_id', (notice_fixture.T,),
        ).fetchone()[0])

    @classmethod
    def tearDownClass(cls):
        notice_fixture.Confession.tearDownClass.__func__(cls)

    def source(self):
        card, notice, snapshot, person = self._a_signed_notice()
        fold.fold_staging(self.conn, tenant_id=notice_fixture.T)
        event = str(self.conn.execute('SELECT event_id FROM spine.events WHERE tenant_id=%s AND card_id=%s '
            "AND literal='notice.drafted' ORDER BY seq LIMIT 1", (notice_fixture.T,card)).fetchone()[0])
        approval = str(self.conn.execute('SELECT approval_id FROM spine.notices WHERE notice_id=%s',
                                        (notice,)).fetchone()[0])
        args = dict(tenant_id=notice_fixture.T, card_id=card, corrects_event_id=event,
                    corrects_notice_id=notice, reason='The fictional guidance omitted a detail.',
                    actor_ref='operator.correction', harmed_recipients=[person])
        capture = dict(source_notice_id=notice, source_approval_id=approval,
                       source_snapshot_id=snapshot, source_audience_idx=0)
        return args, capture

    def associate(self, staged, capture):
        operation = str(uuid4())
        self.conn.execute('INSERT INTO spine.correction_issuance_operations '
            '(tenant_id,operation_id,operator_id,card_id,staging_id,issued_by,source_notice_id,'
            'source_approval_id,source_snapshot_id,source_audience_idx) '
            'VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (notice_fixture.T,operation,self.operator,staged.binding.card_id,staged.binding.staging_id,
             'operator.correction',*(capture[k] for k in ('source_notice_id','source_approval_id',
                                                         'source_snapshot_id','source_audience_idx'))))
        return operation

    def test_actual_current_source_relation_can_be_captured(self):
        args, capture = self.source()
        with self.conn.transaction():
            staged = stage_correction(self.conn, **args)
            operation = self.associate(staged, capture)
        row = self.conn.execute('SELECT source_notice_id,source_approval_id,source_snapshot_id,'
            'source_audience_idx FROM spine.correction_issuance_operations WHERE operation_id=%s',
            (operation,)).fetchone()
        self.assertEqual(tuple(str(v) for v in row[:3]), tuple(capture[k] for k in
            ('source_notice_id','source_approval_id','source_snapshot_id')))
        self.assertEqual(row[3], 0)

    def test_uncaptured_named_source_and_no_harmed_people_remain_recordable(self):
        args, capture = self.source()
        capture.update(source_approval_id=None,source_snapshot_id=None,source_audience_idx=None)
        with self.conn.transaction():
            staged = stage_correction(self.conn, **{**args,'harmed_recipients':[]})
            self.associate(staged, capture)
        self.assertFalse(staged.harm_correction)

    def test_source_notice_must_match_actual_staged_reference(self):
        args, capture = self.source()
        staged = stage_correction(self.conn, **{**args,'corrects_notice_id':None})
        with self.assertRaises(psycopg.Error):
            self.associate(staged, capture)

    def capture(self, args):
        with self.conn.transaction(), self.conn.cursor() as cur:
            return operations.capture_source(cur,tenant_id=args['tenant_id'],card_id=args['card_id'],
                                             notice_id=args.get('corrects_notice_id'))

    def replace_artifact(self, args, artifact, digest, *, card=None):
        approval = str(self.conn.execute('INSERT INTO spine.approvals '
            '(tenant_id,card_id,approver_ref,reason,artifact,rendering_hash) '
            "VALUES(%s,%s,'operator.correction','A fictional replacement.',%s,%s) RETURNING approval_id",
            (notice_fixture.T,card or args['card_id'],json.dumps(artifact),digest)).fetchone()[0])
        self.conn.execute("UPDATE spine.notices SET state='pending_approval',approval_id=NULL WHERE notice_id=%s",
                          (args['corrects_notice_id'],))
        self.conn.execute("UPDATE spine.notices SET state='approved',approval_id=%s WHERE notice_id=%s",
                          (approval,args['corrects_notice_id']))
        return approval

    def test_helper_validates_actual_signed_relation_and_sparse_audience(self):
        args, capture = self.source()
        self.conn.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx) VALUES(%s,%s,-7)',
                          (notice_fixture.T,args['card_id']))
        self.conn.execute('UPDATE spine.notices SET audience_idx=-7 WHERE notice_id=%s',
                          (args['corrects_notice_id'],))
        self.assertEqual(self.capture(args),{**capture,'source_audience_idx':-7})
        self.assertEqual(self.capture({**args,'corrects_notice_id':None}),dict.fromkeys(operations.FIELDS))

    def test_missing_wrong_card_snapshot_and_bad_hash_are_uncaptured_not_issuance_gates(self):
        for defect in ('missing snapshot','other card snapshot','bad hash','wrong approval card'):
            with self.subTest(defect=defect):
                args, capture = self.source()
                artifact, digest = self.conn.execute('SELECT artifact,rendering_hash FROM spine.approvals '
                    'WHERE approval_id=%s',(capture['source_approval_id'],)).fetchone()
                other_card = None
                if defect == 'missing snapshot': artifact['snapshot_id']=str(uuid4())
                if defect in ('other card snapshot','wrong approval card'):
                    other, origin = self.source()
                    if defect == 'other card snapshot': artifact['snapshot_id']=origin['source_snapshot_id']
                    else: other_card=other['card_id']
                digest = b'0'*32 if defect == 'bad hash' else artifact_hash(artifact)
                self.replace_artifact(args,artifact,digest,card=other_card)
                expected={**dict.fromkeys(operations.FIELDS),'source_notice_id':args['corrects_notice_id']}
                self.assertEqual(self.capture(args),expected)
                with self.conn.transaction():
                    staged=stage_correction(self.conn,**args)
                    self.associate(staged,expected)

    def test_changed_source_relation_refuses_staging_and_metadata_together(self):
        args, capture = self.source()
        self.conn.execute("UPDATE spine.notices SET state='pending_approval',approval_id=NULL WHERE notice_id=%s",
                          (args['corrects_notice_id'],))
        record_approval(self.conn,tenant_id=notice_fixture.T,notice_id=args['corrects_notice_id'],
                        approver_ref='operator.correction',reason='The current fictional version.')
        fresh=self.capture(args)
        self.assertNotEqual(fresh['source_approval_id'],capture['source_approval_id'])
        with self.assertRaises(psycopg.Error), self.conn.transaction():
            staged=stage_correction(self.conn,**args)
            self.associate(staged,capture)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.event_staging WHERE staging_id=%s',
                                          (staged.binding.staging_id,)).fetchone()[0],0)

    def test_recorded_source_remains_exact_after_lawful_withdrawal_without_history_reselection(self):
        args, capture = self.source()
        with self.conn.transaction():
            staged=stage_correction(self.conn,**args)
            operation=self.associate(staged,capture)
        withdraw_from_approved_notice(self.conn,tenant_id=notice_fixture.T,notice_id=args['corrects_notice_id'],
                                      actor_ref='operator.correction',reason='Withdraw the fictional guidance.')
        self.assertEqual(self.capture(args),{**dict.fromkeys(operations.FIELDS),'source_notice_id':args['corrects_notice_id']})
        with self.conn.transaction(),self.conn.cursor() as cur:
            row=operations.lock_operation(cur,tenant_id=notice_fixture.T,operation_id=operation)
        self.assertEqual(str(row['source_approval_id']),capture['source_approval_id'])
        self.assertEqual(str(row['source_snapshot_id']),capture['source_snapshot_id'])


if __name__ == '__main__':
    unittest.main()
