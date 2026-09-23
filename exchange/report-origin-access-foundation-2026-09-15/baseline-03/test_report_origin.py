"""Fictional real-PG witnesses for insertion identity and read-time ancestry.

The parent harness owns one isolated database; no provider or HTTP is used.
"""
import json
import unittest
import uuid

import psycopg

from packages.spine.tests import db_util
from packages.spine.intake.intake import intake_report
from packages.spine.store.envelope import shred_envelope


class ReportOrigin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        self.tenant = str(uuid.uuid4())
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                          "VALUES(%s,%s,'Origin Campus',true)",
                          (self.tenant, 'origin-'+self.tenant))
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))

    def tearDown(self):
        self.conn.close()

    def report(self, *, conn=None, report_id=None, card=None):
        conn = conn or self.conn
        if card is None:
            card = str(conn.execute("INSERT INTO spine.cards(tenant_id) VALUES(%s) "
                                    "RETURNING card_id", (self.tenant,)).fetchone()[0])
        row = conn.execute(
            "INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,"
            "verification_tier,content_text,provenance,intake_priority) VALUES(%s,%s,%s,'member_web',"
            "'unverified','fictional source text','{}','normal') RETURNING report_id",
            (report_id or str(uuid.uuid4()), self.tenant, card)).fetchone()
        return str(row[0]), str(card)

    def run_copy(self, card, refs, *, conn=None):
        return (conn or self.conn).execute(
            "INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,"
            "prompt_hash,input_refs,output,source_refs) VALUES(%s,%s,'u1','fixture',"
            "'fixture','\\x01','[]','{\"paraphrase\":\"fictional derived text\"}',%s) "
            "RETURNING run_id", (self.tenant, card, json.dumps(refs))).fetchone()[0]

    def evidence(self, card):
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_console_reader')
            return self.conn.execute(
                'SELECT evidence_withheld,claim,prompt_hash FROM console.card_evidence '
                'WHERE card_id=%s', (card,)).fetchall()

    def test_repoint_after_actual_shred_remains_withheld(self):
        # Real producer creates envelope and report, then real shred destroys it.
        made = intake_report(self.conn, tenant_id=self.tenant,
                              source_channel='member_web', verification_tier='unverified',
                              content_text='fictional origin words',
                              reporter_ref='origin@example.edu', intake_priority='normal',
                              provenance={'source':'member_web','chain':[]})
        rid, old = made['report_id'], made['card_id']
        _, current = self.report()
        self.run_copy(current, ['report:'+rid])
        self.assertEqual(self.evidence(current)[0][0], False)
        dek = str(self.conn.execute('SELECT dek_id FROM spine.dek_registry WHERE '
                                   'tenant_id=%s AND card_id=%s',
                                   (self.tenant, old)).fetchone()[0])
        shred_envelope(self.conn, tenant_id=self.tenant, dek_id=dek)
        self.assertEqual(self.evidence(current), [(True, None, None)])
        self.conn.execute('UPDATE spine.reports SET card_id=%s WHERE report_id=%s',
                          (current, rid))
        self.assertEqual(self.evidence(current), [(True, None, None)])

    def test_deleted_report_identity_cannot_be_reborn(self):
        rid, card = self.report()
        self.run_copy(card, ['report:'+rid])
        self.conn.execute('DELETE FROM spine.reports WHERE report_id=%s', (rid,))
        self.assertEqual(self.evidence(card), [(True, None, None)])
        with self.assertRaises(psycopg.Error):
            self.report(report_id=rid, card=card)
        self.assertEqual(self.evidence(card), [(True, None, None)])

    def test_missing_source_reference_cannot_acquire_a_later_report(self):
        _, card = self.report()
        missing = str(uuid.uuid4())
        self.run_copy(card, ['report:'+missing])
        self.assertEqual(self.evidence(card), [(True, None, None)])
        with self.assertRaises(psycopg.Error):
            self.report(report_id=missing, card=card)
        self.assertEqual(self.evidence(card), [(True, None, None)])
