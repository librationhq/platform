"""Independently authored finite SQL scheduling and adapter-identity probes.

Fictional tenants only. No maker test methods imported. Methods that assert the
transfer invariant intentionally fail if a destructive transaction commits.
"""
from contextlib import contextmanager
import json
import unittest
from uuid import uuid4

import psycopg
from packages.spine.tests import db_util
from packages.spine.tenancy import tenant_transaction
from packages.spine.intake import damper, receipt_intake

OBSERVATIONS = []


class IndependentIntake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        self.tenant = str(uuid4())
        self.owner = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.owner.close)
        self.owner.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.owner.execute(
            'INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
            (self.tenant, 'review-' + self.tenant, 'Fictional Independent Campus'))
        self.fields = dict(source_channel='member_web', reporter_ref='reviewer@example.edu',
                           verification_tier='unverified', content_text='The fictional ramp has a loose tile.',
                           occurred_at=None, provenance={'source':'member_web', 'chain':'direct'})

    @contextmanager
    def app(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            conn.execute('SET ROLE spine_app')
            conn.execute("SET statement_timeout='5s'")
            yield conn

    def accept(self, **changes):
        args = dict(self.fields)
        args.update(changes)
        with self.app() as conn:
            return receipt_intake.accept_receipt(conn, tenant_id=self.tenant, **args)

    def source(self, receipt):
        return self.owner.execute('SELECT overflow_id,payload,priority,enqueued_at,intake_receipt_id '
            'FROM spine.intake_overflow WHERE tenant_id=%s AND intake_receipt_id=%s',
            (self.tenant, receipt.receipt_id)).fetchone()

    def transfer(self, conn, row, destination):
        conn.execute('SELECT overflow_id FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s FOR UPDATE',
                     (self.tenant, row[0])).fetchone()
        if destination == 'report':
            return damper._land_queue_source(conn, tenant_id=self.tenant, row=row)['report_id']
        with conn.cursor() as cur:
            damper._quarantine_queue_source(cur, tenant_id=self.tenant, overflow_id=row[0],
                                           payload=row[1], intake_receipt_id=row[4])
        return str(conn.execute('SELECT quarantine_id FROM spine.staging_quarantine '
            'WHERE tenant_id=%s AND intake_overflow_origin=%s', (self.tenant,row[0])).fetchone()[0])

    def destructive_transaction(self, destination, mutation, flush):
        accepted = self.accept(affirmative_emergency_request=True)
        row = self.source(accepted)
        error = None
        dest_id = None
        try:
            with self.app() as conn, tenant_transaction(conn, tenant_id=self.tenant):
                dest_id = self.transfer(conn, row, destination)
                if flush:
                    conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
                if destination == 'report':
                    if mutation == 'update':
                        conn.execute("UPDATE spine.reports SET content_text='Different fictional content.' WHERE tenant_id=%s AND report_id=%s",
                                     (self.tenant, dest_id))
                    else:
                        conn.execute('DELETE FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
                                     (self.tenant, dest_id))
                elif mutation == 'update':
                    conn.execute("UPDATE spine.staging_quarantine SET staging_row='{}'::jsonb WHERE tenant_id=%s AND quarantine_id=%s",
                                 (self.tenant, dest_id))
                else:
                    conn.execute('DELETE FROM spine.staging_quarantine WHERE tenant_id=%s AND quarantine_id=%s',
                                 (self.tenant, dest_id))
        except psycopg.Error as exc:
            error = {'class':type(exc).__name__, 'sqlstate':exc.sqlstate, 'message':str(exc)}
        remaining = self.owner.execute('SELECT count(*) FROM spine.intake_overflow WHERE tenant_id=%s AND overflow_id=%s',
                                      (self.tenant, row[0])).fetchone()[0]
        receipt_state = self.owner.execute('SELECT source_kind,comparison_available FROM spine.intake_receipts '
            'WHERE tenant_id=%s AND receipt_id=%s', (self.tenant,accepted.receipt_id)).fetchone()
        OBSERVATIONS.append({'method':self.id(), 'destination':destination, 'mutation':mutation,
                             'flush_before_mutation':flush, 'committed':error is None, 'error':error,
                             'source_rows_after':remaining, 'receipt_state':receipt_state})
        self.assertIsNotNone(error, 'The original raw source was deleted and the destination was destroyed in one committed transaction')
        self.assertEqual(remaining, 1)

    def test_01_valid_transfer_and_recovery(self):
        key = str(uuid4())
        accepted = self.accept(request_id=key, affirmative_emergency_request=True)
        row = self.source(accepted)
        with self.app() as conn, tenant_transaction(conn, tenant_id=self.tenant):
            report = self.transfer(conn, row, 'report')
        recovered = self.accept(request_id=key, affirmative_emergency_request=True)
        self.assertEqual(accepted, recovered)
        got = self.owner.execute('SELECT source_kind,source_id,comparison_available,report_id,accepted_at FROM spine.intake_receipts '
            'WHERE tenant_id=%s AND receipt_id=%s', (self.tenant,accepted.receipt_id)).fetchone()
        self.assertEqual((got[0],str(got[1]),got[2],str(got[3])), ('report',report,True,report))
        self.assertIsNone(self.source(accepted))
        work = self.owner.execute('SELECT opened_at FROM spine.emergency_engagements WHERE tenant_id=%s AND receipt_id=%s',
                                 (self.tenant,accepted.receipt_id)).fetchone()
        self.assertEqual(work[0], got[4])
        OBSERVATIONS.append({'method':self.id(), 'one_receipt_recovered':True, 'clock_preserved':True})

    def test_02_default_deferred_report_mutation_rolls_back(self):
        self.destructive_transaction('report', 'update', False)

    def test_03_immediate_before_destination_refuses_and_preserves_source(self):
        accepted = self.accept(affirmative_emergency_request=True)
        row = self.source(accepted)
        error = None
        try:
            with self.app() as conn, tenant_transaction(conn, tenant_id=self.tenant):
                conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
                self.transfer(conn, row, 'report')
        except psycopg.Error as exc:
            error = {'sqlstate':exc.sqlstate, 'message':str(exc)}
        OBSERVATIONS.append({'method':self.id(), 'error':error, 'source_retained':self.source(accepted) is not None})
        self.assertIsNotNone(error)
        self.assertIsNotNone(self.source(accepted))

    def test_04_flushed_report_update_cannot_destroy_transfer(self):
        self.destructive_transaction('report', 'update', True)

    def test_05_flushed_report_delete_cannot_destroy_transfer(self):
        self.destructive_transaction('report', 'delete', True)

    def test_06_flushed_quarantine_update_cannot_destroy_transfer(self):
        self.destructive_transaction('quarantine', 'update', True)

    def test_07_flushed_quarantine_delete_cannot_destroy_transfer(self):
        self.destructive_transaction('quarantine', 'delete', True)

    def test_08_affirmative_is_not_an_extra_burst_exemption(self):
        tolerance = damper.BURST['identical_tolerance']
        self.assertLess(tolerance + 1, damper.ADMISSION['unverified_per_window'])
        results = {}
        # Separate real channel counters avoid resets or altered admission constants.
        for channel, affirmative, content, tag in (
            ('member_web',False,self.fields['content_text'],'ordinary'),
            ('member_sms',True,self.fields['content_text'],'affirmative_only'),
            ('campus_email',False,'There is smoke in the fictional hall.','lexical')):
            series = []
            for _ in range(tolerance + 1):
                fields = {**self.fields, 'source_channel':channel, 'content_text':content,
                          'provenance':{'source':channel,'chain':'direct'}}
                with self.app() as conn:
                    out = receipt_intake.submit_received_report(conn, tenant_id=self.tenant,
                        request_id=str(uuid4()), affirmative_emergency_request=affirmative, **fields)
                series.append(out['disposition'])
            results[tag] = series
        OBSERVATIONS.append({'method':self.id(), 'actual_burst':dict(damper.BURST),
                             'actual_admission':dict(damper.ADMISSION),'series':results})
        self.assertEqual(results['ordinary'][-1], 'overflowed')
        self.assertEqual(results['lexical'][-1], 'admitted')
        self.assertEqual(results['affirmative_only'][-1], 'overflowed', 'Affirmative-only input silently gained a burst exemption')

    def test_09_retry_retains_observation_and_rejects_changed_contact(self):
        key = str(uuid4())
        one = self.accept(request_id=key, provenance={**self.fields['provenance'],'endpoint_matched':False})
        same = self.accept(request_id=key, provenance={**self.fields['provenance'],'endpoint_matched':True,'time':'2026-09-16T00:00:00+00:00'})
        self.assertEqual(one,same)
        with self.assertRaises(receipt_intake.ReceiptInputMismatch):
            self.accept(request_id=key, reporter_ref='changed@example.edu')
        independent = self.accept(request_id=str(uuid4()))
        self.assertNotEqual(one.receipt_id,independent.receipt_id)
        count = self.owner.execute('SELECT count(*) FROM spine.intake_receipts WHERE tenant_id=%s',(self.tenant,)).fetchone()[0]
        self.assertEqual(count,2)
        OBSERVATIONS.append({'method':self.id(),'receipt_count':count,'changed_contact_refused':True})
