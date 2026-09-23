"""Independent bounded origin/identity probes, fictional PostgreSQL only."""
from pathlib import Path
import json,uuid,unittest
import psycopg
from packages.spine.tests.test_report_origin import ReportOrigin
from packages.spine.store.envelope import shred_envelope

observations=[]
class IndependentOrigin(unittest.TestCase):
    setUpClass=classmethod(ReportOrigin.setUpClass.__func__)
    tearDownClass=classmethod(ReportOrigin.tearDownClass.__func__)
    setUp=ReportOrigin.setUp
    tearDown=ReportOrigin.tearDown
    report=ReportOrigin.report
    run_copy=ReportOrigin.run_copy
    evidence=ReportOrigin.evidence
    app=ReportOrigin.app

    def test_multirow_failure_rolls_back_earlier_report_and_reservation(self):
        _,card=self.report(); free=str(uuid.uuid4()); reserved=str(uuid.uuid4())
        with self.app() as app:
            self.run_copy(card,['report:'+reserved],conn=app)
            with self.assertRaises(psycopg.errors.UniqueViolation) as exc:
                app.execute("INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) VALUES (%s,%s,%s,'member_web','unverified','','{}','normal'),(%s,%s,%s,'member_web','unverified','','{}','normal')",(free,self.tenant,card,reserved,self.tenant,card))
            self.assertEqual(exc.exception.diag.message_primary,'Report identity is unavailable')
            self.assertIsNone(exc.exception.diag.message_detail)
            self.assertEqual(app.execute('SELECT report_id FROM spine.reports WHERE report_id IN (%s,%s)',(free,reserved)).fetchall(),[])
            self.assertEqual(self.report(conn=app,report_id=free,card=card)[0],free)
        observations.append({'case':'multirow-rollback','free_id_reusable_after_failed_statement':True,'reserved_id_blocked':True})

    def test_single_statement_cte_order_keeps_actual_birth_before_copy(self):
        _,card=self.report(); born=str(uuid.uuid4()); missing=str(uuid.uuid4())
        with self.app() as app:
            run=app.execute("WITH born AS (INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) VALUES (%s,%s,%s,'member_web','unverified','fictional CTE','{}','normal') RETURNING report_id) INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,prompt_hash,input_refs,output,source_refs) SELECT %s,%s,'u1','fixture','fixture','\\x01','[]','{}',jsonb_build_array('report:'||report_id::text) FROM born RETURNING run_id",(born,self.tenant,card,self.tenant,card)).fetchone()
            self.assertIsNotNone(run)
            self.assertEqual(self.evidence(card),[(False,{},b'\x01')])
            with self.assertRaises(psycopg.errors.UniqueViolation):
                app.execute("WITH copied AS (INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,prompt_hash,input_refs,output,source_refs) VALUES (%s,%s,'u1','fixture','fixture','\\x01','[]','{}',jsonb_build_array(%s::text)) RETURNING run_id) INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) SELECT %s,%s,%s,'member_web','unverified','fictional CTE','{}','normal' FROM copied",(self.tenant,card,'report:'+missing,missing,self.tenant,card))
            self.assertEqual(len(self.evidence(card)),1)
            self.report(conn=app,report_id=missing,card=card)
        observations.append({'case':'cte-order','birth_then_copy_readable':True,'copy_then_birth_atomic_refusal':True})

    def test_intermediate_card_shred_must_not_be_forgotten_after_second_move(self):
        report,birth=self.report(); _,middle=self.report(); _,current=self.report(); _,target=self.report()
        self.conn.execute('UPDATE spine.reports SET card_id=%s WHERE report_id=%s',(middle,report))
        self.run_copy(target,['report:'+report])
        self.assertFalse(self.evidence(target)[0][0])
        dek=str(self.conn.execute("INSERT INTO spine.dek_registry(tenant_id,card_id,person_ref,data_class,wrapped_dek,salt_commitment) VALUES(%s,%s,'anonymous','report_content','\\x01','\\x02') RETURNING dek_id",(self.tenant,middle)).fetchone()[0])
        shred_envelope(self.conn,tenant_id=self.tenant,dek_id=dek)
        hidden=self.evidence(target);self.assertEqual(hidden,[(True,None,None)])
        self.conn.execute('UPDATE spine.reports SET card_id=%s WHERE report_id=%s',(current,report))
        after=self.evidence(target)
        actualorigin=str(self.conn.execute('SELECT origin_card_id FROM spine.reports WHERE report_id=%s',(report,)).fetchone()[0])
        observations.append({'case':'intermediate-shred','birth_unchanged':actualorigin==birth,'after_shred_withheld':hidden[0][0],
                             'after_second_move_withheld':after[0][0],'claim_returned':after[0][1] is not None,'prompt_hash_returned':after[0][2] is not None})
        self.assertEqual(after,[(True,None,None)],'A copy made under a later card must not recover content after that card was shredded and the report moved again')

    def test_exact_migration_role_gate_refuses_no_super_or_bypass(self):
        # Test the exact privilege predicate, not an invented RDS role or a
        # grant of whole-table visibility. FORCE RLS stays enabled throughout.
        migration=Path(__file__).resolve().parent.parent/'files/db/migrations/0131_report_origins_do_not_move.sql'
        text=migration.read_text();fragment=text[text.index('DO $$ BEGIN'):text.index('END $$;')+len('END $$;')]
        role='origin_fixture_migrator_'+uuid.uuid4().hex
        self.conn.execute(f'CREATE ROLE {role} NOLOGIN NOSUPERUSER NOBYPASSRLS')
        try:
            self.conn.execute(f'SET ROLE {role}')
            flags=self.conn.execute('SELECT rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone()
            self.assertEqual(flags,(False,False))
            with self.assertRaises(psycopg.errors.InsufficientPrivilege) as exc:self.conn.execute(fragment)
            self.assertEqual(exc.exception.diag.message_primary,'Report identity migration requires complete visibility')
        finally:
            self.conn.execute('RESET ROLE');self.conn.execute(f'DROP ROLE {role}')
        self.assertEqual(self.conn.execute("SELECT relforcerowsecurity FROM pg_class WHERE oid='spine.reports'::regclass").fetchone(),(True,))
        observations.append({'case':'migration-role-predicate','no_super_no_bypass_refused':True,'force_rls_preserved':True})
