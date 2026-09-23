"""Fictional PG witnesses for durable issuance identity and original input."""
from concurrent.futures import ThreadPoolExecutor
import json
import time
import unittest
from unittest import mock
from uuid import uuid4

import psycopg

from packages.spine.notify.correction import stage_correction
from packages.spine.store import fold
from packages.spine.store.fold_receipts import resolve_fold_receipt
from packages.spine.tests import db_util, test_correction_receipt as receipt_fixture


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


if __name__ == '__main__':
    unittest.main()
