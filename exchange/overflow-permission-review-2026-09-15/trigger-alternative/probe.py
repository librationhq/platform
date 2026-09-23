"""Hypothetical trigger semantics, not a production consume implementation."""
import json
import unittest
import uuid

import psycopg
from packages.spine.tests import db_util

OBSERVATIONS = []
T = db_util.TENANT


class TriggerAlternative(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.admin.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        cls.admin.execute("""
            CREATE FUNCTION spine.fictional_transfer_guard() RETURNS trigger
            LANGUAGE plpgsql VOLATILE SECURITY INVOKER
            SET search_path=pg_catalog,spine AS $$
            BEGIN
              IF OLD.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
                RAISE EXCEPTION 'Fictional scope mismatch' USING ERRCODE='23514';
              END IF;
              PERFORM 1 FROM spine.staging_quarantine q
               WHERE q.tenant_id=OLD.tenant_id
                 AND q.staging_row->>'source'='spine.intake_overflow'
                 AND q.staging_row->>'overflow_id'=OLD.overflow_id::text
                 AND q.staging_row->'payload'=OLD.payload FOR SHARE;
              IF NOT FOUND THEN
                RAISE EXCEPTION 'Fictional destination missing'
                  USING ERRCODE='23514', DETAIL=current_user;
              END IF;
              RETURN OLD;
            END $$;
            CREATE TRIGGER fictional_transfer_before_delete
              BEFORE DELETE ON spine.intake_overflow FOR EACH ROW
              EXECUTE FUNCTION spine.fictional_transfer_guard();
            ALTER TABLE spine.intake_overflow ENABLE ALWAYS TRIGGER fictional_transfer_before_delete;
            GRANT DELETE ON spine.intake_overflow TO spine_app;
        """)

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()
        db_util.stop_db()

    def queued(self):
        payload = {'source_channel':'member_sms','verification_tier':'unverified',
                   'content_text':'Fictional uneven step.','reporter_ref':'reporter@example.edu',
                   'provenance':{'source':'member_sms','chain':'direct'}}
        oid = self.admin.execute('INSERT INTO spine.intake_overflow(tenant_id,payload) VALUES(%s,%s) RETURNING overflow_id',
                                 (T,json.dumps(payload))).fetchone()[0]
        return oid,payload

    def app(self):
        conn=psycopg.connect(db_util.DSN,autocommit=True)
        conn.execute('SET ROLE spine_app')
        conn.execute("SET statement_timeout='3s'")
        return conn

    def failure(self, conn, sql, params=()):
        try:
            with conn.transaction():
                conn.execute("SELECT set_config('app.tenant_id',%s,true)",(T,))
                conn.execute(sql,params)
        except psycopg.Error as exc:
            return {'sqlstate':exc.sqlstate,'type':type(exc).__name__,
                    'detail':exc.diag.message_detail}
        self.fail('Expected statement to be refused: '+sql)

    def test_nonowner_cannot_bypass_guard_with_ddl_replica_or_truncate(self):
        oid,_=self.queued()
        with self.app() as conn:
            observed={}
            statements={
                'unguarded-delete':('DELETE FROM spine.intake_overflow WHERE overflow_id=%s',(oid,),'23514'),
                'disable-trigger':('ALTER TABLE spine.intake_overflow DISABLE TRIGGER fictional_transfer_before_delete',(),'42501'),
                'drop-trigger':('DROP TRIGGER fictional_transfer_before_delete ON spine.intake_overflow',(),'42501'),
                'replace-function':("CREATE OR REPLACE FUNCTION spine.fictional_transfer_guard() RETURNS trigger LANGUAGE plpgsql AS 'BEGIN RETURN OLD; END'",(),'42501'),
                'replica-role':("SET session_replication_role='replica'",(),'42501'),
                'truncate-cascade':('TRUNCATE spine.intake_overflow CASCADE',(),'42501'),
                'delete-tenant':('DELETE FROM spine.tenants WHERE tenant_id=%s',(T,),'42501'),
            }
            for label,(sql,params,state) in statements.items():
                with self.subTest(label=label):
                    observed[label]=self.failure(conn,sql,params)
                    self.assertEqual(observed[label]['sqlstate'],state)
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.intake_overflow WHERE overflow_id=%s',(oid,)).fetchone()[0],1)
        OBSERVATIONS.append({'case':'nonowner-bypass-attempts','results':observed,'queue_retained':True})

    def test_exact_guarded_transfer_and_rollback_work_but_later_destination_update_survives(self):
        oid,payload=self.queued()
        stored={'source':'spine.intake_overflow','overflow_id':str(oid),'payload':payload}
        with self.app() as conn:
            with self.assertRaisesRegex(RuntimeError,'fictional rollback'):
                with conn.transaction():
                    conn.execute("SELECT set_config('app.tenant_id',%s,true)",(T,))
                    conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) VALUES(%s,%s,%s)',
                                 (T,json.dumps(stored),'Fictional classification.'))
                    self.assertEqual(conn.execute('DELETE FROM spine.intake_overflow WHERE overflow_id=%s',(oid,)).rowcount,1)
                    raise RuntimeError('fictional rollback')
            self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.intake_overflow WHERE overflow_id=%s',(oid,)).fetchone()[0],1)
            self.assertEqual(self.admin.execute("SELECT count(*) FROM spine.staging_quarantine WHERE staging_row->>'overflow_id'=%s",(str(oid),)).fetchone()[0],0)
            with conn.transaction():
                conn.execute("SELECT set_config('app.tenant_id',%s,true)",(T,))
                qid=conn.execute('INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason) VALUES(%s,%s,%s) RETURNING quarantine_id',
                                 (T,json.dumps(stored),'Fictional classification.')).fetchone()[0]
                self.assertEqual(conn.execute('DELETE FROM spine.intake_overflow WHERE overflow_id=%s',(oid,)).rowcount,1)
                # A same-transaction row lock does not prohibit its holder's UPDATE.
                self.assertEqual(conn.execute("UPDATE spine.staging_quarantine SET staging_row=jsonb_set(staging_row,'{payload}','{}') WHERE quarantine_id=%s",(qid,)).rowcount,1)
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.intake_overflow WHERE overflow_id=%s',(oid,)).fetchone()[0],0)
        self.assertEqual(self.admin.execute("SELECT staging_row->'payload' FROM spine.staging_quarantine WHERE quarantine_id=%s",(qid,)).fetchone()[0],{})
        OBSERVATIONS.append({'case':'immediate-check-then-mutate','rollback_control':True,
                             'guarded_delete':1,'source_remaining':0,'destination_payload':{},
                             'meaning':'Immediate check alone does not protect final or historical destination evidence'})

    def test_hypothetical_cascade_still_fires_guard(self):
        # A NEW fixture-only FK/parent DELETE grant, not a claim the real schema has this path.
        self.admin.execute('CREATE TABLE spine.fictional_overflow_parent(id uuid PRIMARY KEY)')
        self.admin.execute('ALTER TABLE spine.intake_overflow ADD COLUMN fictional_parent uuid REFERENCES spine.fictional_overflow_parent(id) ON DELETE CASCADE')
        self.admin.execute('GRANT DELETE ON spine.fictional_overflow_parent TO spine_app')
        parent=uuid.uuid4();oid,_=self.queued()
        self.admin.execute('INSERT INTO spine.fictional_overflow_parent(id) VALUES(%s)',(parent,))
        self.admin.execute('UPDATE spine.intake_overflow SET fictional_parent=%s WHERE overflow_id=%s',(parent,oid))
        with self.app() as conn:
            denied=self.failure(conn,'DELETE FROM spine.fictional_overflow_parent WHERE id=%s',(parent,))
        self.assertEqual(denied['sqlstate'],'23514')
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.fictional_overflow_parent WHERE id=%s',(parent,)).fetchone()[0],1)
        self.assertEqual(self.admin.execute('SELECT count(*) FROM spine.intake_overflow WHERE overflow_id=%s',(oid,)).fetchone()[0],1)
        OBSERVATIONS.append({'case':'hypothetical-cascade','error':denied,'parent_retained':True,'queue_retained':True})
