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
                      'spine.dek_registry'):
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


# Maker-authored caller regression. Reuse the existing public fixture helpers;
# keep its TestCase module-qualified so ordinary discovery does not duplicate it.
import os
from fastapi.testclient import TestClient
from packages.spine.tests import test_quarantine_review as quarantine_fixture


class QuarantineReporterValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ['SPINE_DATABASE_URL'] = db_util.DSN
        os.environ['SPINE_TENANT_ID'] = T
        os.environ['SPINE_SESSION_SECRET'] = 'fictional-reporter-validation-secret'
        from packages.spine.api.app import app
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.conn = cls.connection()

    connection = classmethod(quarantine_fixture.QuarantineReview.connection.__func__)
    tearDownClass = classmethod(quarantine_fixture.QuarantineReview.tearDownClass.__func__)
    setUp = quarantine_fixture.QuarantineReview.setUp
    signin = quarantine_fixture.QuarantineReview.signin
    quarantine = quarantine_fixture.QuarantineReview.quarantine
    prepare = quarantine_fixture.QuarantineReview.prepare
    prepared = quarantine_fixture.QuarantineReview.prepared
    final = quarantine_fixture.QuarantineReview.final
    snapshot = quarantine_fixture.QuarantineReview.snapshot
    backlog = quarantine_fixture.QuarantineReview.backlog

    def _private_fields_absent(self, response, marker):
        self.assertNotIn(marker, response.text)
        def check(value):
            if isinstance(value, dict):
                self.assertFalse(set(value) & {'reporter_ref', 'content_text', 'payload',
                                              'staging_row', 'provenance', 'staging_id'})
                for child in value.values(): check(child)
            elif isinstance(value, list):
                for child in value: check(child)
        check(response.json())

    def test_malformed_reporter_is_refused_before_review_without_effect(self):
        marker = 'private-reporter-cure@example.edu'
        self.backlog()
        malformed = (False, 0, [], {}, True, 555.018,
                     [marker], {'private_marker': marker})
        for value in malformed:
            with self.subTest(value_type=type(value).__name__, falsey=not value):
                qid = self.quarantine(payload={'reporter_ref': value})
                before = self.snapshot()
                listed = self.client.get('/api/console/quarantine')
                self.assertEqual(listed.status_code, 200, listed.text)
                self._private_fields_absent(listed, marker)
                with mock.patch.object(damper, 'submit_report',
                        side_effect=AssertionError('Preparation attempted admission')):
                    response = self.prepare(qid)
                # Preserve the existing generic validator wording. No source
                # field/value is added to either public JSON projection.
                self.assertEqual(response.status_code, 409, response.text)
                self.assertEqual(response.json(), {'detail': 'reporter_ref must be a string or None'})
                self._private_fields_absent(response, marker)
                self.assertEqual(self.snapshot(), before)

    def test_anonymous_blank_and_visible_reporters_keep_existing_normalization(self):
        marker = 'lawful-reporter-cure@example.edu'
        for value in (None, '', ' \t\u00a0 ', '\u200b', '  ' + marker + '  '):
            with self.subTest(value=value):
                self.setUp()
                qid = self.quarantine(payload={'reporter_ref': value})
                original = self.conn.execute('SELECT staging_row FROM spine.staging_quarantine '
                    'WHERE quarantine_id=%s', (qid,)).fetchone()[0]
                before = self.snapshot()
                preparation = self.prepare(qid)
                self.assertEqual(preparation.status_code, 200, preparation.text)
                self._private_fields_absent(preparation, marker)
                self.assertEqual(self.snapshot(), before)
                response = self.final(qid, preparation.json())
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json()['disposition'], 'admitted')
                self._private_fields_absent(response, marker)
                landed = self.conn.execute('SELECT reporter_ref FROM spine.reports WHERE report_id=%s',
                    (response.json()['report_id'],)).fetchone()[0]
                self.assertEqual(landed, marker if value == '  ' + marker + '  ' else None)
                self.assertEqual(self.conn.execute('SELECT staging_row FROM spine.staging_quarantine '
                    'WHERE quarantine_id=%s', (qid,)).fetchone()[0], original)

    def test_corrected_private_reporter_recovers_once_with_exact_binding(self):
        marker = 'repaired-reporter-cure@example.edu'
        qid = self.quarantine(payload={'reporter_ref': {'private_marker': marker}})
        before = self.snapshot()
        refused = self.prepare(qid)
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertEqual(refused.json(), {'detail': 'reporter_ref must be a string or None'})
        self._private_fields_absent(refused, marker)
        self.assertEqual(self.snapshot(), before)
        self.conn.execute('UPDATE spine.staging_quarantine SET staging_row='
            'jsonb_set(staging_row,%s,%s::jsonb) WHERE quarantine_id=%s',
            ('{payload,reporter_ref}', json.dumps(marker), qid))
        review = self.prepared(qid)
        # An unseen lawful reporter change must still invalidate that artifact.
        self.conn.execute('UPDATE spine.staging_quarantine SET staging_row='
            'jsonb_set(staging_row,%s,%s::jsonb) WHERE quarantine_id=%s',
            ('{payload,reporter_ref}', json.dumps(None), qid))
        before = self.snapshot()
        changed = self.final(qid, review)
        self.assertEqual(changed.status_code, 409, changed.text)
        self._private_fields_absent(changed, marker)
        self.assertEqual(self.snapshot(), before)
        current = self.prepared(qid)
        self.assertEqual(current['target'], review['target'])
        self.assertNotEqual(current['commitment'], review['commitment'])
        result = self.final(qid, current)
        self.assertEqual(result.status_code, 200, result.text)
        self.assertEqual(result.json()['disposition'], 'admitted')
        self._private_fields_absent(result, marker)
        self.assertEqual(self.conn.execute('SELECT reporter_ref FROM spine.reports WHERE report_id=%s',
            (result.json()['report_id'],)).fetchone(), (None,))
        self.assertEqual(self.final(qid, current).status_code, 409)
        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.reports').fetchone(), (1,))
        self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging "
            "WHERE literal='quarantine.readmitted'").fetchone(), (1,))
