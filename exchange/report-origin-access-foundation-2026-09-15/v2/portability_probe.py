"""Complete candidate migration, actual narrow local owner; no RDS simulation."""
import json
import unittest

import psycopg
from packages.spine.tests import db_util


class CompleteMigrationOwner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def test_complete_migration_as_source_owner(self):
        observations={}
        with psycopg.connect(db_util.DSN,autocommit=True) as conn:
            setup=[
                'CREATE ROLE origin_maintenance_owner NOSUPERUSER NOBYPASSRLS NOLOGIN',
                'GRANT USAGE,CREATE ON SCHEMA spine TO origin_maintenance_owner',
                'GRANT REFERENCES ON spine.tenants TO origin_maintenance_owner',
                'ALTER TABLE spine.reports OWNER TO origin_maintenance_owner',
                'ALTER TABLE spine.ai_runs OWNER TO origin_maintenance_owner',
            ]
            for statement in setup: conn.execute(statement)
            observations['fixture_setup']=setup
            observations['source_state']=conn.execute(
                "SELECT relname,pg_get_userbyid(relowner),relrowsecurity,relforcerowsecurity "
                "FROM pg_class WHERE oid IN ('spine.reports'::regclass,'spine.ai_runs'::regclass) "
                'ORDER BY relname').fetchall()
            observations['view_owner']=conn.execute(
                "SELECT pg_get_userbyid(relowner) FROM pg_class WHERE oid='console.card_evidence'::regclass"
            ).fetchone()[0]
            observations['app_can_become_owner']=conn.execute(
                "SELECT pg_has_role('spine_app','origin_maintenance_owner','MEMBER')"
            ).fetchone()[0]
            observations['owner_can_become_view_owner']=conn.execute(
                "SELECT pg_has_role('origin_maintenance_owner','spine_console_owner','MEMBER')"
            ).fetchone()[0]
            observations['event_triggers_before']=conn.execute(
                'SELECT evtname,evtenabled FROM pg_event_trigger ORDER BY evtname').fetchall()
            conn.execute('SET ROLE origin_maintenance_owner')
            observations['actual_role']=conn.execute(
                'SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user'
            ).fetchone()
            error=None
            try:
                conn.execute(self.sql_path.read_text())
            except psycopg.Error as exc:
                error={'sqlstate':exc.sqlstate,'message':exc.diag.message_primary,
                       'context':exc.diag.context}
                conn.execute('ROLLBACK')
            observations['complete_migration_error']=error
            observations['installed']=error is None
            conn.execute('RESET ROLE')
            observations['after_attempt']=conn.execute(
                "SELECT EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid='spine.reports'::regclass "
                "AND attname='origin_card_id' AND NOT attisdropped),"
                "to_regclass('spine.report_identity_reservations')::text,"
                "to_regclass('spine.report_card_ancestry')::text,"
                "(SELECT count(*) FROM pg_policy WHERE polname LIKE 'report_origin_seed_%')"
            ).fetchone()
            observations['force_after']=conn.execute(
                "SELECT relname,relrowsecurity,relforcerowsecurity FROM pg_class "
                "WHERE oid IN ('spine.reports'::regclass,'spine.ai_runs'::regclass) ORDER BY relname"
            ).fetchall()
            observations['event_triggers_after']=conn.execute(
                'SELECT evtname,evtenabled FROM pg_event_trigger ORDER BY evtname').fetchall()
            visible={}
            with conn.transaction():
                conn.execute('SET LOCAL ROLE spine_app')
                for tenant in ['00000000-0000-4000-8000-00000000a131',db_util.TENANT]:
                    conn.execute("SELECT set_config('app.tenant_id',%s,true)",(tenant,))
                    visible[tenant]=conn.execute(
                        'SELECT DISTINCT tenant_id::text FROM spine.reports ORDER BY 1').fetchall()
            observations['app_scope_after']=visible
            self.output_path.write_text(json.dumps(observations,indent=2)+'\n')
            self.assertEqual(observations['actual_role'],('origin_maintenance_owner',False,False))
            self.assertFalse(observations['app_can_become_owner'])
            self.assertFalse(observations['owner_can_become_view_owner'])
            self.assertEqual(observations['event_triggers_before'],observations['event_triggers_after'])
            self.assertTrue(all(enabled and forced for _,enabled,forced in observations['force_after']))
            self.assertEqual(visible['00000000-0000-4000-8000-00000000a131'],
                             [('00000000-0000-4000-8000-00000000a131',)])
            self.assertEqual(visible[db_util.TENANT],[])
            if error: self.assertEqual(observations['after_attempt'],(False,None,None,0))
            self.assertIsNone(error,'Complete migration was not qualified for this maintenance role')
