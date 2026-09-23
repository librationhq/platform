"""Independent fictional PostgreSQL witnesses; no product implementation."""
import json
import unittest
import uuid
import psycopg
from packages.spine.tests import db_util
from packages.spine.tests.test_console_freeze import FreezeRoute,T1
from packages.spine.notify.freeze import set_freeze
from packages.spine.console.posture import read_send_posture


class IndependentPosture(unittest.TestCase):
    @classmethod
    def setUpClass(cls): FreezeRoute.setUpClass.__func__(cls)
    @classmethod
    def tearDownClass(cls): FreezeRoute.tearDownClass.__func__(cls)
    _switch=FreezeRoute._switch

    def setUp(self):
        FreezeRoute.setUp(self)
        if self.conn.execute("SELECT (value->>'frozen')::boolean FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()[0]:
            self.flip(None,False,'fictional-cleanup')

    def flip(self,scope,frozen,actor='fictional-current'):
        set_freeze(self.conn,tenant_id=scope,frozen=frozen,actor_ref=actor,reason='  Fictional exact causal grounds.  ')

    def state(self,scope):
        if scope is None:
            row=self.conn.execute("SELECT value,version,updated_at,current_episode_id FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()
        else:
            row=self.conn.execute('SELECT frozen,version,updated_at,current_episode_id,thrown_by,reason FROM spine.tenant_send_freeze WHERE tenant_id=%s',(scope,)).fetchone()
        history=self.conn.execute("SELECT episode_id,scope,tenant_id,action,actor_ref,reason,at,episode_seq FROM spine.send_freeze_episodes WHERE scope=%s AND tenant_id IS NOT DISTINCT FROM %s::uuid ORDER BY episode_seq",('global' if scope is None else 'tenant',scope)).fetchall()
        return row,history

    def new_campus(self):
        campus=str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',(campus,'fictional-'+campus,'Fictional Independent Campus'))
        return campus

    def test_savepoint_rollback_restores_prior_cause_and_commit_keeps_only_real_acts(self):
        class FictionalAbort(Exception): pass
        for scope in (T1,None):
            with self.conn.transaction():
                self.flip(scope,True,'fictional-first')
                before=self.state(scope)
                with self.assertRaises(FictionalAbort):
                    with self.conn.transaction():
                        self.flip(scope,False,'fictional-rolled-back-lift')
                        self.flip(scope,True,'fictional-rolled-back-stop')
                        self.assertEqual(read_send_posture(self.conn,tenant_id=T1).thrown_by,'fictional-rolled-back-stop')
                        raise FictionalAbort()
                self.assertEqual(self.state(scope),before)
                current=read_send_posture(self.conn,tenant_id=T1)
                self.assertEqual(current.attribution_source,'episode')
                self.assertEqual(current.thrown_by,'fictional-first')
                self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
            self.assertEqual(self.state(scope),before)
            self.flip(scope,False,'fictional-finished')
            opened=read_send_posture(self.conn,tenant_id=T1)
            self.assertTrue(opened.sends_open)
            self.assertIsNone(opened.attribution_source)
            self.assertIsNone(opened.thrown_by)

    def test_episode_failure_keeps_existing_pointer_epoch_and_history_exact(self):
        for scope in (T1,None):
            self.flip(scope,True,'fictional-existing')
            before=self.state(scope)
            for body in ('RETURN NULL;', 'NEW.episode_id := pg_catalog.gen_random_uuid(); RETURN NEW;'):
                self.conn.execute('CREATE OR REPLACE FUNCTION pg_temp.independent_episode_fault() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN '+body+' END $$')
                self.conn.execute('CREATE TRIGGER independent_episode_fault BEFORE INSERT ON spine.send_freeze_episodes FOR EACH ROW EXECUTE FUNCTION pg_temp.independent_episode_fault()')
                try:
                    with self.assertRaisesRegex(psycopg.errors.RaiseException,'the switch must name the actual freeze episode it recorded'):
                        self.flip(scope,False,'fictional-rejected-lift')
                    self.assertEqual(self.state(scope),before)
                    posture=read_send_posture(self.conn,tenant_id=T1)
                    self.assertEqual(posture.attribution_source,'episode')
                    self.assertEqual(posture.thrown_by,'fictional-existing')
                finally:
                    self.conn.execute('DROP TRIGGER independent_episode_fault ON spine.send_freeze_episodes')
            self.flip(scope,False,'fictional-valid-lift')

    def test_first_false_insert_and_conflict_do_nothing_do_not_adopt_a_pointer(self):
        campus=self.new_campus();before=self.state(campus);supplied=uuid.uuid4()
        with self.assertRaisesRegex(psycopg.errors.RaiseException,'first row seated OPEN'):
            with self.conn.transaction():
                self.conn.execute("SELECT set_config('app.freeze_actor','fictional-operator',true),set_config('app.freeze_reason','Fictional initial open attempt.',true)")
                self.conn.execute('INSERT INTO spine.tenant_send_freeze(tenant_id,frozen,current_episode_id) VALUES(%s,false,%s)',(campus,supplied))
        self.assertEqual(self.state(campus),before)
        self.flip(campus,True)
        standing=self.state(campus)
        with self.conn.transaction():
            self.conn.execute("SELECT set_config('app.freeze_actor','fictional-other',true),set_config('app.freeze_reason','Fictional discarded attempt.',true)")
            result=self.conn.execute('INSERT INTO spine.tenant_send_freeze(tenant_id,frozen,current_episode_id) VALUES(%s,false,%s) ON CONFLICT DO NOTHING RETURNING current_episode_id',(campus,supplied)).fetchall()
            self.assertEqual(result,[])
            self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
        self.assertEqual(self.state(campus),standing)
        with self.assertRaisesRegex(psycopg.errors.RaiseException,'moves nothing'):
            with self.conn.transaction():
                self.conn.execute("SELECT set_config('app.freeze_actor','fictional-other',true),set_config('app.freeze_reason','Fictional same-state attempt.',true)")
                self.conn.execute('INSERT INTO spine.tenant_send_freeze(tenant_id,frozen,current_episode_id) VALUES(%s,true,%s) ON CONFLICT(tenant_id) DO UPDATE SET frozen=excluded.frozen,current_episode_id=excluded.current_episode_id',(campus,supplied))
        self.assertEqual(self.state(campus),standing)

    def test_immediate_constraint_mode_observation_and_default_mode_control(self):
        observations=[]
        for scope in (T1,None):
            before=self.state(scope)
            error=None
            try:
                with self.conn.transaction():
                    self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
                    self.flip(scope,True,'fictional-immediate')
            except psycopg.errors.ForeignKeyViolation as exc:
                error=exc.sqlstate
            if error:
                self.assertEqual(self.state(scope),before)
                self.flip(scope,True,'fictional-default')
            result=read_send_posture(self.conn,tenant_id=T1)
            self.assertEqual(result.attribution_source,'episode')
            self.assertEqual(result.thrown_by,'fictional-default' if error else 'fictional-immediate')
            observations.append({'scope':'global' if scope is None else 'tenant','immediate_mode_sqlstate':error,'default_control_source':result.attribution_source})
            self.flip(scope,False,'fictional-control-lift')
        print('IMMEDIATE_MODE_DIAGNOSTIC '+json.dumps(observations,sort_keys=True),flush=True)
