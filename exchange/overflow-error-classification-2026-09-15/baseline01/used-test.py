"""Overflow input defects are distinct from failures of the intake engine.

The table-specific DELETE grant below is a disposable diagnostic prerequisite,
not a proposed production privilege. Existing0116 still lacks that permission.
"""
import json
import unittest
import uuid
from unittest import mock

import psycopg

from packages.spine.intake import damper, worker
from packages.spine.tenancy import tenant_transaction
from packages.spine.tests import db_util

T = db_util.TENANT


class OverflowErrorClassification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.admin.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        cls.admin.execute('GRANT DELETE ON spine.intake_overflow TO spine_app')

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()
        db_util.stop_db()

    def setUp(self):
        self.admin.execute('DROP TRIGGER IF EXISTS fictional_fault ON spine.reports')
        self.admin.execute('GRANT INSERT ON spine.reports TO spine_app')
        self.admin.execute('GRANT DELETE ON spine.intake_overflow TO spine_app')
        for table in ('intake_meta.content_keys','spine.intake_overflow',
                      'spine.staging_quarantine','spine.event_staging','spine.reports',
                      'spine.dek_registry','spine.cards'):
            self.admin.execute('DELETE FROM '+table)

    def queued(self, **changes):
        payload=dict(source_channel='member_sms',verification_tier='unverified',
                     reporter_ref='reporter@example.edu',content_text='A fictional uneven step '+str(uuid.uuid4()),
                     provenance={'source':'member_sms','chain':'direct'})
        payload.update(changes)
        oid=self.admin.execute('INSERT INTO spine.intake_overflow(tenant_id,payload) VALUES(%s,%s) RETURNING overflow_id',
                               (T,json.dumps(payload))).fetchone()[0]
        return oid,payload

    def snapshot(self):
        return {table:self.admin.execute('SELECT COALESCE(jsonb_agg(v ORDER BY v::text),\'[]\'::jsonb) FROM (SELECT to_jsonb(t) v FROM '+table+' t) rows').fetchone()[0]
                for table in ('spine.intake_overflow','spine.staging_quarantine','spine.event_staging',
                              'spine.reports','spine.dek_registry','spine.cards')}

    def drain(self, *, limit=1, timeout=None):
        with psycopg.connect(db_util.DSN,autocommit=True) as conn:
            conn.execute('SET ROLE spine_app')
            with tenant_transaction(conn,tenant_id=T):
                if timeout is not None:
                    conn.execute("SELECT set_config('statement_timeout',%s,true)",(timeout,))
                return damper.drain_overflow(conn,tenant_id=T,source_channel='member_sms',limit=limit)

    def assert_recovery_once(self, oid):
        out=self.drain()
        self.assertEqual(len(out),1)
        self.assertEqual(out[0]['overflow_id'],str(oid))
        self.assertEqual(self.drain(),[])
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.reports').fetchone()[0],1)
        self.assertEqual(self.admin.execute("SELECT count(*) FROM spine.event_staging WHERE literal='report.received'").fetchone()[0],1)
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.staging_quarantine').fetchone()[0],0)

    def test_actual_destination_permission_failure_keeps_input_and_recovers_once(self):
        oid,_=self.queued();before=self.snapshot()
        self.admin.execute('REVOKE INSERT ON spine.reports FROM spine_app')
        try:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.drain()
            self.assertEqual(self.snapshot(),before)
        finally:
            self.admin.execute('GRANT INSERT ON spine.reports TO spine_app')
        self.assert_recovery_once(oid)

    def test_actual_sql_faults_after_report_insert_are_not_payload_failures(self):
        # Real engine errors after the report INSERT, not patched Python errors.
        statements=[('table','PERFORM 1 FROM spine.fictional_missing_relation','42P01'),
                    ('column','PERFORM fictional_missing_column FROM spine.reports','42703'),
                    ('function','PERFORM spine.fictional_missing_function()','42883'),
                    ('arithmetic','PERFORM 1/0','22012'),
                    ('constraint',"RAISE EXCEPTION 'Fictional internal constraint' USING ERRCODE='23514', CONSTRAINT='fictional_internal_constraint'",'23514')]
        for label,statement,state in statements:
            with self.subTest(label=label):
                self.setUp();oid,_=self.queued();before=self.snapshot()
                self.admin.execute('CREATE OR REPLACE FUNCTION spine.fictional_intake_fault() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN '+statement+'; RETURN NEW; END $$')
                self.admin.execute('CREATE TRIGGER fictional_fault AFTER INSERT ON spine.reports FOR EACH ROW EXECUTE FUNCTION spine.fictional_intake_fault()')
                try:
                    with self.assertRaises(psycopg.Error) as caught:
                        self.drain()
                    self.assertEqual(caught.exception.sqlstate,state)
                    self.assertEqual(self.snapshot(),before)
                finally:
                    self.admin.execute('DROP TRIGGER fictional_fault ON spine.reports')
                self.assert_recovery_once(oid)

    def test_actual_statement_cancellation_keeps_input_and_recovers_once(self):
        oid,_=self.queued();before=self.snapshot()
        self.admin.execute('CREATE OR REPLACE FUNCTION spine.fictional_intake_fault() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN PERFORM pg_sleep(1); RETURN NEW; END $$')
        self.admin.execute('CREATE TRIGGER fictional_fault AFTER INSERT ON spine.reports FOR EACH ROW EXECUTE FUNCTION spine.fictional_intake_fault()')
        try:
            with self.assertRaises(psycopg.errors.QueryCanceled):
                self.drain(timeout='100ms')
            self.assertEqual(self.snapshot(),before)
        finally:
            self.admin.execute('DROP TRIGGER fictional_fault ON spine.reports')
        self.assert_recovery_once(oid)

    def test_unknown_and_retryable_performer_failures_propagate_unchanged(self):
        errors=[ValueError('Fictional implementation fault'),KeyError('internal_missing_key'),
                TypeError('Fictional implementation fault'),RuntimeError('Fictional implementation fault'),
                psycopg.errors.DeadlockDetected('Fictional deadlock'),
                psycopg.errors.SerializationFailure('Fictional serialization retry'),
                psycopg.InterfaceError('Fictional closed connection'),MemoryError('Fictional memory failure'),
                TimeoutError('Fictional timeout')]
        for error in errors:
            with self.subTest(error=type(error).__name__):
                self.setUp();oid,_=self.queued();before=self.snapshot()
                with mock.patch.object(damper,'intake_report',side_effect=error):
                    with self.assertRaises(type(error)) as caught:
                        self.drain()
                self.assertIs(caught.exception,error)
                self.assertEqual(self.snapshot(),before)
                self.assert_recovery_once(oid)

    def test_explicit_malformed_input_is_preserved_and_neighbor_progresses(self):
        defects=[{'provenance':{}},{'content_text':None},{'content_text':[]},
                 {'verification_tier':[]},{'reporter_ref':{'invalid':'shape'}},
                 {'occurred_at':'not-a-date'}]
        for defect in defects:
            with self.subTest(defect=defect):
                self.setUp();oid,payload=self.queued(**defect);good,_=self.queued()
                out=self.drain(limit=2)
                self.assertEqual([r['overflow_id'] for r in out],[str(good)])
                rows=self.admin.execute("SELECT staging_row,reason FROM spine.staging_quarantine WHERE staging_row->>'overflow_id'=%s",(str(oid),)).fetchall()
                self.assertEqual(len(rows),1)
                self.assertEqual(rows[0][0]['payload'],payload)
                self.assertIn('undrainable intake_overflow row:',rows[0][1])
                self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.intake_overflow').fetchone()[0],0)

    def test_known_missing_content_and_valid_legacy_time_and_blank_ref(self):
        oid,payload=self.queued();del payload['content_text']
        self.admin.execute('UPDATE spine.intake_overflow SET payload=%s WHERE overflow_id=%s',(json.dumps(payload),oid))
        good,_=self.queued(occurred_at='2026-W31-5',reporter_ref='  ')
        out=self.drain(limit=2)
        self.assertEqual([row['overflow_id'] for row in out],[str(good)])
        self.assertEqual(self.admin.execute("SELECT count(*) FROM spine.staging_quarantine WHERE staging_row->>'overflow_id'=%s",(str(oid),)).fetchone()[0],1)
        actual=self.admin.execute('SELECT reporter_ref,occurred_at::date::text FROM spine.reports WHERE report_id=%s',(out[0]['report_id'],)).fetchone()
        self.assertEqual(actual,(None,'2026-07-31'))

    def test_worker_retry_boundary_remains_distinct_from_input_classification(self):
        # Retryable world errors still back off; a programming fault stays loud.
        connection=mock.Mock()
        fault=psycopg.errors.UndefinedColumn('Fictional schema mismatch')
        with mock.patch.object(worker,'_connect',return_value=connection), \
                mock.patch.object(worker,'drain_tick',side_effect=fault), \
                mock.patch.object(worker.time,'sleep') as sleep:
            with self.assertRaises(psycopg.errors.UndefinedColumn) as caught:
                worker.run_forever('fictional-unused-dsn',tenant_id=T)
            self.assertIs(caught.exception,fault)
            sleep.assert_not_called()
