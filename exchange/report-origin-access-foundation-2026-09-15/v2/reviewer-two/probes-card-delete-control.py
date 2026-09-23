"""Independent ancestry successors; fictional PostgreSQL only."""
import json
from pathlib import Path
import unittest
import uuid

import psycopg
from packages.spine.tests.test_report_origin import ReportOrigin
from packages.spine.tests.test_report_visits import ReportVisits
from report_origin_review_replay import IndependentOrigin

observations=[]


class AncestryReview(unittest.TestCase):
    setUpClass=classmethod(ReportOrigin.setUpClass.__func__)
    tearDownClass=classmethod(ReportOrigin.tearDownClass.__func__)
    setUp=ReportOrigin.setUp
    tearDown=ReportOrigin.tearDown
    report=ReportOrigin.report
    run_copy=ReportOrigin.run_copy
    evidence=ReportOrigin.evidence
    app=ReportOrigin.app
    edges=ReportVisits.edges
    move=ReportVisits.move
    shred=ReportVisits.shred

    # The exact original failing method, unchanged; no inherited discovery.
    test_original_multihop=IndependentOrigin.test_intermediate_card_shred_must_not_be_forgotten_after_second_move

    def foreign(self):
        tenant=str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                          "VALUES(%s,%s,'Fictional foreign campus',true)",(tenant,'foreign-'+tenant))
        card=str(self.conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',
                                   (tenant,)).fetchone()[0])
        return tenant,card

    def test_upsert_movement_keeps_birth_and_cross_tenant_reuse_refuses(self):
        report,birth=self.report();_,middle=self.report();_,last=self.report();_,target=self.report()
        with self.app() as app:
            returned=app.execute('INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,'
                'verification_tier,content_text,provenance,intake_priority) '
                "VALUES(%s,%s,%s,'member_web','unverified','fictional ignored insert','{}','normal') "
                'ON CONFLICT(report_id) DO UPDATE SET card_id=EXCLUDED.card_id '
                'RETURNING origin_card_id,card_id',(report,self.tenant,middle)).fetchone()
            self.run_copy(target,['report:'+report],conn=app)
            self.move(report,last,conn=app)
        self.assertEqual(tuple(map(str,returned)),(birth,middle))
        self.assertEqual(self.edges(report),{birth,middle,last})
        self.assertFalse(self.evidence(target)[0][0])
        self.shred(middle)
        self.assertEqual(self.evidence(target),[(True,None,None)])
        self.conn.execute('DELETE FROM spine.reports WHERE report_id=%s',(report,))
        other,card=self.foreign()
        with self.app() as app:
            app.execute("SELECT set_config('app.tenant_id',%s,false)",(other,))
            with self.assertRaises(psycopg.errors.UniqueViolation) as error:
                app.execute('INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,'
                    'verification_tier,content_text,provenance,intake_priority) '
                    "VALUES(%s,%s,%s,'member_web','unverified','fictional replacement','{}','normal')",
                    (report,other,card))
            self.assertEqual(error.exception.diag.message_primary,'Report identity is unavailable')
            self.assertIsNone(error.exception.diag.message_detail)
        self.assertEqual(self.edges(report),{birth,middle,last})
        self.assertEqual(self.evidence(target),[(True,None,None)])
        observations.append({'case':'upsert-and-foreign-reuse','birth_preserved':True,
            'all_three_edges':True,'claim_and_hash_withheld':True,'foreign_rebirth':'generic23505'})

    def test_multirow_move_failure_rolls_back_prior_edges_and_copy_transaction(self):
        first,a=self.report();second,b=self.report();_,candidate=self.report();_,target=self.report()
        _,foreign=self.foreign()
        self.run_copy(target,['report:'+first])
        with self.app() as app:
            with self.assertRaises(psycopg.Error),app.transaction():
                app.execute('UPDATE spine.reports SET card_id=CASE WHEN report_id=%s '
                    'THEN %s::uuid ELSE %s::uuid END WHERE report_id=ANY(%s::uuid[])',
                    (first,candidate,foreign,[first,second]))
            self.assertEqual(self.edges(first),{a})
            self.assertEqual(self.edges(second),{b})
            class Abort(Exception):pass
            with self.assertRaises(Abort),app.transaction():
                self.move(first,candidate,conn=app)
                self.run_copy(target,['report:'+first],conn=app)
                raise Abort()
        self.assertEqual(self.edges(first),{a})
        self.assertEqual(len(self.evidence(target)),1)
        self.shred(candidate)
        self.assertFalse(self.evidence(target)[0][0])
        self.assertIsNotNone(self.evidence(target)[0][1])
        self.assertIsNotNone(self.evidence(target)[0][2])
        observations.append({'case':'transaction-rollback','extra_edges':0,'extra_copy_rows':0,
            'unvisited_shred_withheld':False,'claim_and_hash_preserved':True})

    def test_existing_card_delete_guard_rolls_back_without_losing_ancestry(self):
        report,birth=self.report();_,middle=self.report();_,target=self.report()
        self.move(report,middle)
        self.run_copy(target,['report:'+report])
        before=self.evidence(target)
        self.assertFalse(before[0][0])
        with self.assertRaises(psycopg.errors.ForeignKeyViolation) as error:
            self.conn.execute('DELETE FROM spine.cards WHERE card_id=%s RETURNING card_id',(birth,))
        self.assertEqual(error.exception.diag.message_primary,'Card hold validation requires its readable parent')
        self.assertEqual(self.conn.execute('SELECT card_id::text FROM spine.cards WHERE card_id=%s',(birth,)).fetchone(),(birth,))
        self.assertEqual(self.edges(report),{birth,middle})
        self.assertEqual(self.evidence(target),before)
        observations.append({'case':'card-delete-rejected','existing_guard_sqlstate':'23503',
            'card_and_edges_retained':True,'claim_and_hash_unchanged':True,
            'missing_visited_card_branch_exercised':False})

    def test_effective_acl_and_restrictive_policy_preflight(self):
        privileges={}
        for name in ('report_identity_reservations','report_card_ancestry'):
            privileges[name]={p:self.conn.execute('SELECT has_table_privilege(%s,%s,%s)',
                ('spine_app','spine.'+name,p)).fetchone()[0]
                for p in ('SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER')}
            self.assertEqual({p for p,on in privileges[name].items() if on},{'INSERT'})
        self.assertEqual(self.conn.execute("SELECT count(*) FROM pg_policy WHERE polname LIKE 'report_origin_seed_%'").fetchone()[0],0)
        sql=(Path(__file__).resolve().parent.parent/'files/db/migrations/0131_report_origins_do_not_move.sql').read_text()
        fragment=sql[sql.index('DO $$ BEGIN'):sql.index('END $$;')+len('END $$;')]
        self.conn.execute(fragment)
        with self.conn.transaction():
            self.conn.execute('CREATE POLICY independent_restricted_seed ON spine.reports '
                              'AS RESTRICTIVE FOR SELECT TO CURRENT_USER USING(false)')
            with self.assertRaises(psycopg.errors.InsufficientPrivilege) as error,self.conn.transaction():
                self.conn.execute(fragment)
            self.assertEqual(error.exception.diag.message_primary,'Report identity migration requires complete visibility')
            self.conn.execute('DROP POLICY independent_restricted_seed ON spine.reports')
        self.assertTrue(self.conn.execute("SELECT relrowsecurity AND relforcerowsecurity FROM pg_class WHERE oid='spine.reports'::regclass").fetchone()[0])
        observations.append({'case':'acl-and-policy','effective_app_privileges':privileges,
            'restrictive_policy_refused':True,'source_force_enabled':True})
