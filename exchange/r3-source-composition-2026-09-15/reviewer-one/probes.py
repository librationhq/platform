"""Two independently authored actual-PG intersection probes; fictional fixtures only."""
from contextlib import contextmanager
from dataclasses import replace
import json,unittest,uuid
from unittest.mock import patch
import psycopg
from psycopg.pq import TransactionStatus
from packages.spine.api import db
from packages.spine.intake.intake import intake_report
from packages.spine.store import fold
from packages.spine.store.fold_receipts import FoldBinding,FoldOutcomeWriteFailed,resolve_fold_receipt
from packages.spine.tests import db_util

observations=[]
TABLES=('cards','reports','dek_registry','event_staging','events','event_staging_outcomes',
        'staging_quarantine','chain_state','report_identity_reservations','report_card_ancestry','ai_runs')

class IndependentComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):db_util.start_db()
    @classmethod
    def tearDownClass(cls):db_util.stop_db()
    def setUp(self):
        self.tenant=str(uuid.uuid4())
        self.owner=psycopg.connect(db_util.DSN,autocommit=True);self.addCleanup(self.owner.close)
        self.owner.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Fictional composition review',true)",(self.tenant,'review-'+self.tenant))
        self.owner.execute("SELECT set_config('app.tenant_id',%s,false)",(self.tenant,))
        self.app=psycopg.connect(db_util.DSN,autocommit=True);self.addCleanup(self.app.close)
        self.app.execute('SET ROLE spine_app');self.app.execute("SET statement_timeout='11s'")
        self.assertEqual(self.app.execute('SELECT rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone(),(False,False))
        self.pid=self.app.info.backend_pid;self.initial_timeout=self.app.execute('SHOW statement_timeout').fetchone()[0]
        self.checkouts=0
        @contextmanager
        def checkout():
            self.clean();self.checkouts+=1;yield self.app
        self.provider=patch.object(db,'_connection',checkout);self.provider.start();self.addCleanup(self.provider.stop)
    def clean(self):
        self.assertEqual(self.app.info.transaction_status,TransactionStatus.IDLE)
        row=self.app.execute("SELECT current_setting('app.tenant_id',true),current_setting('app.tenant_transaction',true),current_setting('statement_timeout')").fetchone()
        self.assertTrue(all(v in (None,'') for v in row[:2]),row)
        self.assertEqual(row[2],self.initial_timeout);self.assertEqual(self.app.info.backend_pid,self.pid)
    def snapshot(self):
        return {t:self.owner.execute('SELECT coalesce(jsonb_agg(to_jsonb(r) ORDER BY to_jsonb(r)::text),\'[]\'::jsonb) FROM spine.'+t+' r WHERE tenant_id=%s',(self.tenant,)).fetchone()[0] for t in TABLES}
    def birth(self,conn):
        made=intake_report(conn,tenant_id=self.tenant,source_channel='member_web',reporter_ref='reviewer-fictional@example.edu',verification_tier='unverified',content_text='Fictional access ramp needs routine maintenance.',provenance={'source':'fictional-web','chain':[]},intake_priority='normal')
        row=conn.execute('SELECT origin_card_id::text FROM spine.reports WHERE tenant_id=%s AND report_id=%s',(self.tenant,made['report_id'])).fetchone()
        self.assertEqual(row,(made['card_id'],))
        stages=conn.execute("SELECT staging_id::text,literal,payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='report.received'",(self.tenant,made['card_id'])).fetchall()
        self.assertEqual(len(stages),1);sid,literal,payload=stages[0];self.assertNotEqual(sid,made['report_id'])
        return made,FoldBinding(sid,made['card_id'],literal,payload['_actor'])
    def resolve(self,conn,binding):return resolve_fold_receipt(conn,tenant_id=self.tenant,binding=binding)
    def evidence(self,card):
        with self.owner.transaction():
            self.owner.execute('SET LOCAL ROLE spine_console_reader')
            return self.owner.execute('SELECT evidence_withheld,claim,prompt_hash FROM console.card_evidence WHERE card_id=%s',(card,)).fetchall()
    def test_receipt_failure_rolls_back_actual_intake_origin_and_recovers(self):
        before=self.snapshot();made=None
        self.owner.execute("CREATE FUNCTION spine.fictional_r3_receipt_failure() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Fictional outcome association failure' USING ERRCODE='23514'; END $$")
        self.owner.execute('CREATE TRIGGER fictional_r3_receipt_failure BEFORE INSERT ON spine.event_staging_outcomes FOR EACH ROW EXECUTE FUNCTION spine.fictional_r3_receipt_failure()')
        try:
            with self.assertRaises(FoldOutcomeWriteFailed) as caught:
                with db.tenant_connection(self.tenant) as conn:
                    made,binding=self.birth(conn)
                    self.assertEqual(self.resolve(conn,binding),{'status':'pending'})
                    fold.fold_staging(conn,tenant_id=self.tenant)
            self.assertIsNotNone(made);self.assertEqual(caught.exception.__cause__.sqlstate,'P0F01')
            self.clean();self.assertEqual(self.snapshot(),before)
        finally:
            self.owner.execute('DROP TRIGGER fictional_r3_receipt_failure ON spine.event_staging_outcomes')
            self.owner.execute('DROP FUNCTION spine.fictional_r3_receipt_failure()')
        with db.tenant_connection(self.tenant) as conn:
            recovered,binding=self.birth(conn)
            self.assertEqual(fold.fold_staging(conn,tenant_id=self.tenant),{'sealed':1,'quarantined':0})
            receipt=self.resolve(conn,binding);self.assertEqual(receipt['status'],'sealed')
            self.assertEqual(self.resolve(conn,replace(binding,actor={'type':'human','ref':'wrong-fictional@example.edu'})),{'status':'unavailable'})
            self.assertEqual(fold.fold_staging(conn,tenant_id=self.tenant),{'sealed':0,'quarantined':0})
        self.clean();state=self.snapshot()
        for t in ('reports','report_identity_reservations','report_card_ancestry','events','event_staging_outcomes'):self.assertEqual(len(state[t]),1,t)
        self.assertEqual(state['staging_quarantine'],[])
        observations.append({'case':self.id(),'fault':'actual23514 outcome trigger converted to P0F01 and FoldOutcomeWriteFailed','actual_intake_returned_before_failure':True,'all_eleven_tables_rolled_back':True,'reservation_and_ancestry_rolled_back':True,'recovery_one_report_one_event_one_receipt':True,'wrong_actor_unavailable':True,'role':'spine_app','backend':self.pid,'idle_empty_context_timeout_restored':True})
    def test_deleted_report_cannot_substitute_source_while_fold_receipt_survives(self):
        with db.tenant_connection(self.tenant) as conn:
            made,binding=self.birth(conn)
            self.assertEqual(fold.fold_staging(conn,tenant_id=self.tenant),{'sealed':1,'quarantined':0})
            receipt=self.resolve(conn,binding);self.assertEqual(receipt['status'],'sealed')
            target=str(conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(self.tenant,)).fetchone()[0])
            conn.execute("INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,prompt_hash,input_refs,output,source_refs) VALUES(%s,%s,'u1','fictional','fixture','\\x01','[]',%s,%s)",(self.tenant,target,json.dumps({'paraphrase':'Fictional derived evidence'}),json.dumps(['report:'+made['report_id']])))
        self.clean();shown=self.evidence(target);self.assertEqual(len(shown),1);self.assertFalse(shown[0][0]);self.assertIsNotNone(shown[0][1]);self.assertIsNotNone(shown[0][2])
        # Owner-only raw lifecycle control; no production delete/merge authority is inferred.
        self.owner.execute('DELETE FROM spine.reports WHERE tenant_id=%s AND report_id=%s',(self.tenant,made['report_id']))
        self.assertEqual(self.evidence(target),[(True,None,None)])
        with db.tenant_connection(self.tenant) as conn:
            self.assertEqual(self.resolve(conn,binding),receipt)
            self.assertEqual(self.resolve(conn,replace(binding,card_id=target)),{'status':'unavailable'})
        before=self.snapshot()
        with self.assertRaises(psycopg.errors.UniqueViolation) as caught:
            with db.tenant_connection(self.tenant) as conn:
                transient=str(conn.execute('INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id',(self.tenant,)).fetchone()[0])
                conn.execute("INSERT INTO spine.reports(report_id,tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) VALUES(%s,%s,%s,'member_web','unverified','Fictional substitute report','{}','normal')",(made['report_id'],self.tenant,transient))
        self.assertEqual(caught.exception.sqlstate,'23505');self.clean();self.assertEqual(self.snapshot(),before)
        self.assertEqual(self.evidence(target),[(True,None,None)])
        with db.tenant_connection(self.tenant) as conn:
            healthy,newbinding=self.birth(conn);self.assertNotEqual(healthy['report_id'],made['report_id'])
            self.assertEqual(fold.fold_staging(conn,tenant_id=self.tenant),{'sealed':1,'quarantined':0})
            self.assertEqual(self.resolve(conn,newbinding)['status'],'sealed')
            self.assertEqual(self.resolve(conn,binding),receipt)
        self.clean();self.assertEqual(self.evidence(target),[(True,None,None)])
        observations.append({'case':self.id(),'lifecycle':'fixture-owner raw report DELETE after actual intake and fold','old_fold_receipt_still_sealed':True,'substituted_card_unavailable':True,'reused_report_id_sqlstate':'23505','failed_rebirth_and_transient_card_rolled_back':True,'old_derived_claim_and_hash_withheld':True,'new_identity_recovers':True,'role':'spine_app except explicit owner lifecycle control','backend':self.pid,'idle_empty_context_timeout_restored':True})
