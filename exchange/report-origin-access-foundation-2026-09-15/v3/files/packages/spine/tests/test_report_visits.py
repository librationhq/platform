"""Actual visited-card ancestry, independent of the report's current location."""
from concurrent.futures import ThreadPoolExecutor
import unittest
import uuid

import psycopg
from packages.spine.tests import db_util
from packages.spine.tests import test_report_origin as origin_fixtures
from packages.spine.store.envelope import shred_envelope


class ReportVisits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    setUp=origin_fixtures.ReportOrigin.setUp
    tearDown=origin_fixtures.ReportOrigin.tearDown
    report=origin_fixtures.ReportOrigin.report
    run_copy=origin_fixtures.ReportOrigin.run_copy
    evidence=origin_fixtures.ReportOrigin.evidence
    app=origin_fixtures.ReportOrigin.app
    wait_locked=origin_fixtures.ReportOrigin.wait_locked

    def edges(self, report):
        return {str(r[0]) for r in self.conn.execute(
            'SELECT card_id FROM spine.report_card_ancestry WHERE tenant_id=%s AND report_id=%s',
            (self.tenant,report))}

    def move(self, report, card, *, conn=None):
        (conn or self.conn).execute('UPDATE spine.reports SET card_id=%s WHERE tenant_id=%s AND report_id=%s',
                                   (card,self.tenant,report))

    def shred(self, card):
        dek=str(self.conn.execute("INSERT INTO spine.dek_registry(tenant_id,card_id,person_ref,"
            "data_class,wrapped_dek,salt_commitment) VALUES(%s,%s,'anonymous','report_content',"
            "'\\x01','\\x02') RETURNING dek_id",(self.tenant,card)).fetchone()[0])
        shred_envelope(self.conn,tenant_id=self.tenant,dek_id=dek)

    def test_each_intermediate_card_remains_a_shred_ancestor(self):
        for index in range(3):
            with self.subTest(shredded_visit=index):
                report,birth=self.report(); _,middle=self.report(); _,current=self.report(); _,target=self.report()
                with self.app() as app:
                    self.move(report,middle,conn=app)
                    self.run_copy(target,['report:'+report],conn=app)
                    self.move(report,current,conn=app)
                self.assertEqual(self.edges(report),{birth,middle,current})
                self.assertFalse(self.evidence(target)[0][0])
                # Each card retains an ordinary fixture report so the actual
                # shred has content to erase even after the source moved on.
                if index==0: self.report(card=birth)
                self.shred((birth,middle,current)[index])
                self.assertEqual(self.evidence(target),[(True,None,None)])

    def test_rollback_noop_and_repeated_visits_do_not_invent_edges(self):
        report,birth=self.report(); _,middle=self.report(); _,last=self.report()
        self.move(report,birth)
        self.assertEqual(self.edges(report),{birth})
        with self.app() as app:
            app.execute('BEGIN')
            self.move(report,middle,conn=app)
            app.execute('ROLLBACK')
        self.assertEqual(self.edges(report),{birth})
        for card in (middle,birth,middle,last,last): self.move(report,card)
        self.assertEqual(self.edges(report),{birth,middle,last})

    def test_edge_cannot_name_unrelated_card_tenant_or_missing_report(self):
        report,birth=self.report(); _,unrelated=self.report()
        other=str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                          "VALUES(%s,%s,'Other Fictional Campus',true)",(other,other))
        foreign=str(self.conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                                      (other,)).fetchone()[0])
        with self.app() as app:
            for tenant,rid,card in [(self.tenant,report,unrelated),(self.tenant,report,foreign),
                                     (other,report,birth),(self.tenant,str(uuid.uuid4()),birth)]:
                with self.subTest(tenant=tenant,card=card), self.assertRaises(psycopg.Error):
                    app.execute('INSERT INTO spine.report_card_ancestry(tenant_id,report_id,card_id) '
                                'VALUES(%s,%s,%s)',(tenant,rid,card))
            with self.assertRaises(psycopg.errors.ForeignKeyViolation): self.move(report,foreign,conn=app)
            self.assertEqual(self.edges(report),{birth})
            for command in ('SELECT * FROM spine.report_card_ancestry',
                            'UPDATE spine.report_card_ancestry SET card_id=card_id',
                            'DELETE FROM spine.report_card_ancestry','TRUNCATE spine.report_card_ancestry'):
                with self.subTest(command=command), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    app.execute(command)

    def test_legacy_observation_cannot_promote_unknown_history(self):
        tenant='00000000-0000-4000-8000-00000000a131'
        report='00000000-0000-4000-8000-00000000c131'
        prior='00000000-0000-4000-8000-00000000b131'
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
        current=str(self.conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                                     (tenant,)).fetchone()[0])
        self.conn.execute('UPDATE spine.reports SET card_id=%s WHERE report_id=%s',(current,report))
        with self.app() as app:
            app.execute("SELECT set_config('app.tenant_id',%s,false)",(tenant,))
            app.execute('INSERT INTO spine.report_card_ancestry(tenant_id,report_id,card_id) '
                        'VALUES(%s,%s,%s) ON CONFLICT DO NOTHING',(tenant,report,current))
        self.assertIsNone(self.conn.execute('SELECT origin_card_id FROM spine.reports WHERE report_id=%s',
                                           (report,)).fetchone()[0])
        self.assertEqual(self.evidence(prior),[(True,None,None)]*3)

    def test_competing_moves_keep_every_committed_visit_only(self):
        for commit in (True,False):
            with self.subTest(commit=commit):
                report,birth=self.report(); _,middle=self.report(); _,last=self.report(); _,target=self.report()
                self.run_copy(target,['report:'+report])
                with self.app() as first,self.app() as second:
                    first.execute('BEGIN'); self.move(report,middle,conn=first)
                    with ThreadPoolExecutor(1) as pool:
                        future=pool.submit(self.move,report,last,conn=second)
                        try: self.wait_locked(second)
                        finally: first.execute('COMMIT' if commit else 'ROLLBACK')
                        future.result(timeout=7)
                self.assertEqual(self.edges(report),{birth,last,middle} if commit else {birth,last})
                self.shred(middle)
                self.assertEqual(self.evidence(target)[0][0],commit)

    def test_raw_delete_keeps_edges_but_never_resolves_a_replacement(self):
        report,birth=self.report(); _,middle=self.report(); _,target=self.report()
        self.move(report,middle); self.run_copy(target,['report:'+report])
        self.conn.execute('DELETE FROM spine.reports WHERE report_id=%s',(report,))
        self.assertEqual(self.edges(report),{birth,middle})
        self.assertEqual(self.evidence(target),[(True,None,None)])
        with self.assertRaises(psycopg.errors.UniqueViolation): self.report(report_id=report,card=middle)

    def test_replica_mode_records_moves_and_keeps_edges_immutable(self):
        report,birth=self.report(); _,middle=self.report()
        with self.conn.transaction():
            self.conn.execute('SET LOCAL session_replication_role=replica')
            self.move(report,middle)
            with self.assertRaises(psycopg.Error),self.conn.transaction():
                self.conn.execute('DELETE FROM spine.report_card_ancestry WHERE report_id=%s',(report,))
        self.assertEqual(self.edges(report),{birth,middle})

    def test_copy_and_move_same_transaction_cannot_escape_middle_shred(self):
        report,birth=self.report(); _,middle=self.report(); _,last=self.report(); _,target=self.report()
        with self.app() as app,app.transaction():
            self.move(report,middle,conn=app)
            self.run_copy(target,['report:'+report],conn=app)
            self.move(report,last,conn=app)
        self.assertEqual(self.edges(report),{birth,middle,last})
        self.shred(middle)
        self.assertEqual(self.evidence(target),[(True,None,None)])

    def test_explicit_insert_only_acl_and_no_remaining_seed_policies(self):
        for table in ('report_identity_reservations','report_card_ancestry'):
            for privilege in ('SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER'):
                with self.subTest(table=table,privilege=privilege):
                    actual=self.conn.execute('SELECT has_table_privilege(%s,%s,%s)',
                        ('spine_app','spine.'+table,privilege)).fetchone()[0]
                    self.assertEqual(actual,privilege=='INSERT')
            enabled,forced=self.conn.execute('SELECT relrowsecurity,relforcerowsecurity '
                'FROM pg_class WHERE oid=%s::regclass',('spine.'+table,)).fetchone()
            self.assertTrue(enabled and forced)
        self.assertEqual(self.conn.execute("SELECT count(*) FROM pg_policy "
            "WHERE polname LIKE 'report_origin_seed_%'").fetchone()[0],0)
        self.assertEqual(self.conn.execute("SELECT pg_get_userbyid(relowner) FROM pg_class "
            "WHERE oid='console.card_evidence'::regclass").fetchone()[0],'spine_console_owner')
        for column in ('tenant_id','report_id','card_id'):
            self.assertTrue(self.conn.execute('SELECT has_column_privilege(%s,%s,%s,%s)',
                ('spine_console_owner','spine.report_card_ancestry',column,'SELECT')).fetchone()[0])

    def test_two_tenant_seed_reserves_observed_ids_without_claiming_origins(self):
        expected={('00000000-0000-4000-8000-00000000'+rid,
                   '00000000-0000-4000-8000-00000000'+tenant)
                  for rid,tenant in [('c131','a131'),('d131','a131'),('c132','a132'),('d132','a132')]}
        actual=self.conn.execute('SELECT report_id::text,tenant_id::text '
            'FROM spine.report_identity_reservations WHERE tenant_id=ANY(%s::uuid[])',
            (['00000000-0000-4000-8000-00000000a131','00000000-0000-4000-8000-00000000a132'],)).fetchall()
        self.assertEqual(set(actual),expected)
        self.assertEqual(self.conn.execute('SELECT report_id::text FROM spine.reports '
            'WHERE origin_card_id IS NULL ORDER BY report_id').fetchall(),
            [('00000000-0000-4000-8000-00000000c131',),('00000000-0000-4000-8000-00000000c132',)])
        with self.app() as app:
            app.execute("SELECT set_config('app.tenant_id','00000000-0000-4000-8000-00000000a132',false)")
            self.assertEqual(app.execute('SELECT DISTINCT tenant_id::text FROM spine.reports').fetchall(),
                             [('00000000-0000-4000-8000-00000000a132',)])
        self.conn.execute("SELECT set_config('app.tenant_id','00000000-0000-4000-8000-00000000a132',false)")
        self.assertEqual(self.evidence('00000000-0000-4000-8000-00000000b132'),[(True,None,None)])
