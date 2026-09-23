"""Maintained causal attribution and coherent snapshot regressions."""
import json
import unittest
from pathlib import Path
import psycopg
from packages.spine.tests.test_console_freeze import FreezeRoute,T1
from packages.spine.tests import db_util
from packages.spine.notify.freeze import set_freeze
from packages.spine.console.posture import read_send_posture

class PostureCausality(unittest.TestCase):
    setUpClass=classmethod(FreezeRoute.setUpClass.__func__)
    tearDownClass=classmethod(FreezeRoute.tearDownClass.__func__)
    setUp=FreezeRoute.setUp
    _switch=FreezeRoute._switch

    def test_older_transaction_last_freeze_has_its_actual_attribution(self):
        records=[]
        for scope in (T1,None):
            with psycopg.connect(db_util.DSN,autocommit=True) as earlier:
                earlier.execute("SELECT set_config('app.tenant_id',%s,false)",(T1,))
                earlier.execute('BEGIN')
                earlier_start=earlier.execute('SELECT now()').fetchone()[0]
                try:
                    with self.conn.transaction():
                        set_freeze(self.conn,tenant_id=scope,frozen=True,actor_ref='earlier-flip',reason='Fictional earlier stop in the newer transaction.')
                        set_freeze(self.conn,tenant_id=scope,frozen=False,actor_ref='earlier-lift',reason='Fictional lift before the final stop.')
                    set_freeze(earlier,tenant_id=scope,frozen=True,actor_ref='final-flip',reason='Fictional final stop in the older transaction.')
                    earlier.commit()
                    posture=read_send_posture(self.conn,tenant_id=T1).model_dump(mode='json')
                    rows=self.conn.execute("SELECT episode_id,episode_seq,actor_ref,reason,at FROM spine.send_freeze_episodes WHERE scope=%s AND (tenant_id=%s OR %s='global') ORDER BY episode_seq DESC LIMIT 3",('global' if scope is None else 'tenant',T1,'global' if scope is None else 'tenant')).fetchall()
                    self.assertEqual(rows[0][2],'final-flip')
                    self.assertEqual(rows[0][4],earlier_start)
                    self.assertEqual(posture['thrown_by'],'final-flip')
                    records.append({'scope':'global' if scope is None else 'tenant','actual_last_episode':{'id':str(rows[0][0]),'seq':rows[0][1],'actor':rows[0][2],'at':rows[0][4].isoformat()},'displayed_posture':posture,'episode_actors_by_descending_insert_order':[row[2] for row in rows]})
                finally:
                    earlier.rollback()
                    set_freeze(self.conn,tenant_id=scope,frozen=False,actor_ref='fixture',reason='End the fictional diagnostic stop.')


    def test_reader_returns_one_snapshot_of_state_heartbeat_and_attribution(self):
        from contextlib import contextmanager
        self.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(T1,))
        set_freeze(self.conn,tenant_id=T1,frozen=True,actor_ref='initial-campus',reason='Fictional initial campus stop.')
        initial=read_send_posture(self.conn,tenant_id=T1).model_dump(mode='json')
        with psycopg.connect(db_util.DSN,autocommit=True) as writer:
            writer.execute("SELECT set_config('app.tenant_id',%s,false)",(T1,))
            fired=[]
            class Cursor:
                def __init__(self,cur):self.cur=cur
                def execute(inner,sql,params=None):
                    result=inner.cur.execute(sql,params)
                    if not fired:
                        fired.append(True)
                        with writer.transaction():
                            set_freeze(writer,tenant_id=None,frozen=True,actor_ref='new-global',reason='Fictional platform stop before the new campus stop.')
                            set_freeze(writer,tenant_id=T1,frozen=False,actor_ref='campus-lift',reason='Fictional intervening campus lift.')
                            set_freeze(writer,tenant_id=T1,frozen=True,actor_ref='new-campus',reason='Fictional new campus stop only under the global stop.')
                    return result
                def fetchone(inner):return inner.cur.fetchone()
            class Connection:
                @contextmanager
                def cursor(inner):
                    with self.conn.cursor() as cur:yield Cursor(cur)
            try:
                mixed=read_send_posture(Connection(),tenant_id=T1).model_dump(mode='json')
                after=read_send_posture(self.conn,tenant_id=T1).model_dump(mode='json')
                self.assertFalse(initial['frozen_globally']);self.assertEqual(initial['thrown_by'],'initial-campus')
                self.assertIn((mixed['frozen_globally'],mixed['thrown_by']),[(False,'initial-campus'),(True,'new-global')])
                self.assertTrue(after['frozen_globally']);self.assertEqual(after['thrown_by'],'new-global')
                evidence={'initial':initial,'mixed_reader_result':mixed,'after':after,'boundary':'After fence SELECT, before heartbeat SELECT; actual supported writer transaction committed all three flips.'}

            finally:
                set_freeze(self.conn,tenant_id=T1,frozen=False,actor_ref='fixture',reason='End fictional campus snapshot probe.')
                set_freeze(self.conn,tenant_id=None,frozen=False,actor_ref='fixture',reason='End fictional global snapshot probe.')

    def _new_campus(self):
        import uuid
        campus=str(uuid.uuid4())
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
                          (campus,'fictional-'+campus,'Fictional Causal Campus'))
        return campus

    def _pointer(self, scope):
        if scope is None:
            return self.conn.execute("SELECT current_episode_id FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()[0]
        return self.conn.execute('SELECT current_episode_id FROM spine.tenant_send_freeze WHERE tenant_id=%s',(scope,)).fetchone()[0]

    def _flip(self, frozen, scope=T1, actor='fictional-operator',reason='Fictional causal transition.'):
        set_freeze(self.conn,tenant_id=scope,frozen=frozen,actor_ref=actor,reason=reason)

    def test_first_insert_forces_pointer_and_uses_episode_time_despite_explicit_row_time(self):
        from datetime import datetime,timezone
        import uuid
        campus=self._new_campus();supplied=uuid.uuid4();old_time=datetime(2001,1,1,tzinfo=timezone.utc)
        self.conn.execute("INSERT INTO spine.send_freeze_episodes(episode_id,scope,tenant_id,action,actor_ref,reason) VALUES(%s,'tenant',%s,'frozen','fictional-forged','Fictional unbound record.')",(supplied,campus))
        with self.conn.transaction():
            self.conn.execute("SELECT set_config('app.freeze_actor','fictional-current',true),set_config('app.freeze_reason','  Exact raw grounds.  ',true)")
            at=self.conn.execute('SELECT now()').fetchone()[0]
            self.conn.execute('INSERT INTO spine.tenant_send_freeze(tenant_id,frozen,version,updated_at,current_episode_id,thrown_by,reason) VALUES(%s,true,37,%s,%s,%s,%s)',(campus,old_time,supplied,'ignored','ignored'))
        row=self.conn.execute('SELECT current_episode_id,version,updated_at FROM spine.tenant_send_freeze WHERE tenant_id=%s',(campus,)).fetchone()
        self.assertNotEqual(row[0],supplied);self.assertEqual(row[1:],(37,old_time))
        posture=read_send_posture(self.conn,tenant_id=campus)
        self.assertEqual(posture.attribution_source,'episode');self.assertEqual(posture.at,at)
        self.assertEqual(posture.thrown_by,'fictional-current');self.assertEqual(posture.reason,'  Exact raw grounds.  ')

    def test_pointer_only_changes_refuse_and_real_flips_override_caller_ids(self):
        import uuid
        for scope in (T1,None):
            self._flip(True,scope);first=self._pointer(scope)
            table='spine.send_policy' if scope is None else 'spine.tenant_send_freeze'
            predicate="policy_key='global_send_freeze'" if scope is None else 'tenant_id=%s'
            params=() if scope is None else (scope,)
            with self.assertRaises(psycopg.errors.RaiseException):
                with self.conn.transaction():
                    self.conn.execute("SELECT set_config('app.freeze_actor','fictional-operator',true),set_config('app.freeze_reason','Fictional pointer attempt.',true)")
                    self.conn.execute(f'UPDATE {table} SET current_episode_id=%s WHERE {predicate}',(uuid.uuid4(),*params))
            self.assertEqual(self._pointer(scope),first)
            with self.conn.transaction():
                self.conn.execute("SELECT set_config('app.freeze_actor','fictional-operator',true),set_config('app.freeze_reason','Fictional real lift.',true)")
                change="value='{\"frozen\":false}'" if scope is None else 'frozen=false'
                self.conn.execute(f'UPDATE {table} SET {change},current_episode_id=%s WHERE {predicate}',(first,*params))
            lifted=self._pointer(scope);self.assertNotEqual(first,lifted)
            self.assertEqual(self.conn.execute('SELECT action FROM spine.send_freeze_episodes WHERE episode_id=%s',(lifted,)).fetchone()[0],'unfrozen')

    def test_upsert_replica_and_do_nothing_preserve_one_actual_episode_per_flip(self):
        campus=self._new_campus()
        self.conn.execute('SET session_replication_role=replica')
        try:
            with self.conn.transaction():
                ids=[]
                for frozen in (True,False,True):
                    self._flip(frozen,campus);ids.append(self._pointer(campus))
                self.assertEqual(len(set(ids)),3)
                before=self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(campus,)).fetchone()[0]
                self.conn.execute("INSERT INTO spine.tenant_send_freeze(tenant_id,frozen,thrown_by,reason) VALUES(%s,true,'ignored','ignored') ON CONFLICT DO NOTHING",(campus,))
                self.assertEqual(self._pointer(campus),ids[-1])
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(campus,)).fetchone()[0],before)
            posture=read_send_posture(self.conn,tenant_id=campus)
            self.assertEqual(posture.attribution_source,'episode')
            self.assertEqual(self.conn.execute('SELECT action FROM spine.send_freeze_episodes WHERE episode_id=%s',(ids[-1],)).fetchone()[0],'frozen')
        finally:self.conn.execute('SET session_replication_role=origin')

    def test_episode_identity_rewrite_or_suppression_rolls_back_the_entire_flip(self):
        for outcome in ('NEW.episode_id := gen_random_uuid(); RETURN NEW;','RETURN NULL;'):
            for scope in (T1,None):
                before=self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes').fetchone()[0]
                self.conn.execute(f'CREATE OR REPLACE FUNCTION pg_temp.change_episode_identity() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN {outcome} END $$')
                self.conn.execute('CREATE TRIGGER fictional_identity_failure BEFORE INSERT ON spine.send_freeze_episodes FOR EACH ROW EXECUTE FUNCTION pg_temp.change_episode_identity()')
                try:
                    with self.assertRaises(psycopg.errors.RaiseException):self._flip(True,scope)
                    posture=read_send_posture(self.conn,tenant_id=T1)
                    self.assertFalse(posture.frozen_for_campus);self.assertFalse(posture.frozen_globally)
                    self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes').fetchone()[0],before)
                finally:self.conn.execute('DROP TRIGGER fictional_identity_failure ON spine.send_freeze_episodes')

    def test_app_role_retains_isolation_and_fake_episodes_cannot_take_attribution(self):
        own=self._new_campus();foreign=self._new_campus()
        self._flip(True,foreign,actor='fictional-foreign')
        with psycopg.connect(db_util.DSN,autocommit=True) as app:
            app.execute('SET ROLE spine_app');app.execute("SELECT set_config('app.tenant_id',%s,false)",(own,))
            set_freeze(app,tenant_id=own,frozen=True,actor_ref='fictional-own',reason='Fictional owned stop.')
            for scope,tenant in (('tenant',own),('global',None)):
                app.execute("INSERT INTO spine.send_freeze_episodes(scope,tenant_id,action,actor_ref,reason,at) VALUES(%s,%s,'frozen','fictional-forged','Fictional fabricated unbound episode.','2099-01-01')",(scope,tenant))
            posture=read_send_posture(app,tenant_id=own)
            self.assertEqual(posture.attribution_source,'episode');self.assertEqual(posture.thrown_by,'fictional-own')
            self.assertEqual(app.execute('SELECT count(*) FROM spine.tenant_send_freeze WHERE tenant_id=%s',(foreign,)).fetchone()[0],0)
            self.assertEqual(app.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(foreign,)).fetchone()[0],0)
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                set_freeze(app,tenant_id=foreign,frozen=False,actor_ref='fictional-forged',reason='Fictional cross-campus attempt.')
            self.assertIsNone(read_send_posture(app,tenant_id=foreign).thrown_by)
            set_freeze(app,tenant_id=None,frozen=True,actor_ref='fictional-global',reason='Fictional existing global SQL authority.')
            try:
                self.assertEqual(read_send_posture(app,tenant_id=own).thrown_by,'fictional-global')
                self.assertEqual(read_send_posture(app,tenant_id=foreign).scope,'global')
            finally:set_freeze(app,tenant_id=None,frozen=False,actor_ref='fixture',reason='End fictional existing global SQL exercise.')

    def test_nonfreeze_policy_cannot_carry_pointer_and_guards_need_no_exemptions(self):
        import uuid
        with self.assertRaises(psycopg.errors.CheckViolation):
            self.conn.execute("UPDATE spine.send_policy SET current_episode_id=%s WHERE policy_key='blast_radius_cap'",(uuid.uuid4(),))
        definers=self.conn.execute("SELECT n.nspname,p.proname FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE p.prosecdef AND n.nspname NOT IN ('pg_catalog','information_schema') AND n.nspname NOT LIKE 'pg_%'").fetchall()
        self.assertEqual(definers,[])
        self.assertEqual(self.conn.execute("SELECT count(*) FROM pg_constraint WHERE contype='f' AND condeferrable AND condeferred AND confrelid='spine.send_freeze_episodes'::regclass AND conrelid IN ('spine.send_policy'::regclass,'spine.tenant_send_freeze'::regclass)").fetchone()[0],2)
        self.assertEqual(self.conn.execute("SELECT tgname,tgenabled FROM pg_trigger WHERE tgname IN ('send_policy_freeze_names_its_human','send_policy_freeze_is_an_episode','tenant_send_freeze_names_its_human','tenant_send_freeze_is_an_episode') ORDER BY tgname").fetchall(),[(name,'A') for name in sorted(('send_policy_freeze_names_its_human','send_policy_freeze_is_an_episode','tenant_send_freeze_names_its_human','tenant_send_freeze_is_an_episode'))])
        self.assertEqual(self.conn.execute("SELECT policyname FROM pg_policies WHERE schemaname='spine' AND tablename='send_freeze_episodes' ORDER BY policyname").fetchall(),[('global_episodes_visible',),('tenant_isolation',)])
        self.assertEqual(self.conn.execute("SELECT has_table_privilege('spine_app','spine.send_freeze_episodes','SELECT,INSERT,UPDATE'),has_table_privilege('spine_app','spine.send_freeze_episodes','DELETE')").fetchone(),(True,False))


class LegacyPosture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        migrations=db_util.MIGRATIONS
        db_util.MIGRATIONS=[p for p in migrations if p.name[:4]<='0083']
        try:db_util.start_db()
        finally:db_util.MIGRATIONS=migrations
        cls.conn=psycopg.connect(db_util.DSN,autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id',%s,false)",(T1,))
        with cls.conn.transaction():
            for scope in (T1,None):
                for frozen,actor in ((True,'legacy-first'),(False,'legacy-lift'),(True,'legacy-current')):
                    set_freeze(cls.conn,tenant_id=scope,frozen=frozen,actor_ref=actor,reason='Fictional legacy grounds before sequence installation.')
            for scope,tenant in (('global',None),('tenant',T1)):
                cls.conn.execute("INSERT INTO spine.send_freeze_episodes(scope,tenant_id,action,actor_ref,reason) VALUES(%s,%s,'frozen','legacy-fabricated','Fictional direct-insert ceiling.')",(scope,tenant))
        cls.legacy=cls.conn.execute('SELECT episode_id,scope,tenant_id,action,actor_ref,reason,at FROM spine.send_freeze_episodes ORDER BY episode_id').fetchall()
        for migration in migrations:
            if migration.name[:4]<='0083':continue
            result=db_util._run('docker','exec','-i',db_util.CONTAINER,'psql','-U','postgres','-v','ON_ERROR_STOP=1','-q',stdin=migration.read_bytes())
            if result.returncode:raise RuntimeError(result.stderr.decode())

    @classmethod
    def tearDownClass(cls):
        cls.conn.close();db_util.stop_db()

    def test_upgrade_preserves_history_and_never_invents_legacy_pointer(self):
        self.assertEqual(self.conn.execute('SELECT episode_id,scope,tenant_id,action,actor_ref,reason,at FROM spine.send_freeze_episodes ORDER BY episode_id').fetchall(),self.legacy)
        self.assertIsNone(self.conn.execute("SELECT current_episode_id FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()[0])
        self.assertIsNone(self.conn.execute('SELECT current_episode_id FROM spine.tenant_send_freeze WHERE tenant_id=%s',(T1,)).fetchone()[0])
        global_posture=read_send_posture(self.conn,tenant_id=T1)
        self.assertEqual(global_posture.attribution_source,'unavailable');self.assertEqual(global_posture.scope,'global')
        self.assertIsNone(global_posture.thrown_by);self.assertIsNone(global_posture.reason);self.assertIsNone(global_posture.at)
        set_freeze(self.conn,tenant_id=None,frozen=False,actor_ref='fixture',reason='End fictional legacy global stop.')
        campus=read_send_posture(self.conn,tenant_id=T1)
        self.assertEqual(campus.attribution_source,'campus_record');self.assertEqual(campus.scope,'tenant')
        self.assertEqual(campus.thrown_by,'legacy-current')
        row=self.conn.execute('SELECT thrown_by,reason,updated_at FROM spine.tenant_send_freeze WHERE tenant_id=%s',(T1,)).fetchone()
        self.assertEqual((campus.thrown_by,campus.reason,campus.at),row)
        set_freeze(self.conn,tenant_id=T1,frozen=False,actor_ref='fixture',reason='End fictional legacy campus stop.')
        open_posture=read_send_posture(self.conn,tenant_id=T1)
        self.assertIsNone(open_posture.attribution_source);self.assertIsNone(open_posture.scope)
        set_freeze(self.conn,tenant_id=T1,frozen=True,actor_ref='fresh-campus',reason='Fictional actual forward transition.')
        self.assertEqual(read_send_posture(self.conn,tenant_id=T1).attribution_source,'episode')
        self.assertEqual(read_send_posture(self.conn,tenant_id=T1).thrown_by,'fresh-campus')
        set_freeze(self.conn,tenant_id=None,frozen=True,actor_ref='fresh-global',reason='Fictional actual forward global transition.')
        fresh=read_send_posture(self.conn,tenant_id=T1)
        self.assertEqual(fresh.attribution_source,'episode');self.assertEqual(fresh.thrown_by,'fresh-global')
        legacy_ids=[row[0] for row in self.legacy]
        self.assertEqual(self.conn.execute('SELECT episode_id,scope,tenant_id,action,actor_ref,reason,at FROM spine.send_freeze_episodes WHERE episode_id=ANY(%s) ORDER BY episode_id',(legacy_ids,)).fetchall(),self.legacy)
