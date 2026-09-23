"""Independent fictional PostgreSQL probes of the frozen campus binding."""
from contextlib import contextmanager
import os
import unittest
from unittest.mock import patch

from packages.spine.api import console_api
from packages.spine.notify.freeze import set_freeze
from packages.spine.tests.test_console_freeze import FreezeRoute, T1
from packages.spine.tests import db_util
import psycopg


class IndependentFreeze(unittest.TestCase):
    @classmethod
    def setUpClass(cls): FreezeRoute.setUpClass.__func__(cls)
    @classmethod
    def tearDownClass(cls): FreezeRoute.tearDownClass.__func__(cls)
    setUp=FreezeRoute.setUp
    _switch=FreezeRoute._switch
    _sign_in=FreezeRoute._sign_in

    def prepare(self,act='freeze',reason='  Fictional reason.  '):
        p='/api/console/send-posture/freeze'+('/lift' if act=='lift' else '')+'-review'
        r=self.client.post(p,json={'reason':reason})
        self.assertEqual(r.status_code,200,r.text)
        return r.json()

    def confirm(self,r,**change):
        p='/api/console/send-posture/freeze'+('/lift' if r['act']=='lift' else '')
        return self.client.post(p,json={'reason':r['proposal']['reason'],'review_commitment':r['commitment']}|change)

    def state(self):
        row=self.conn.execute('SELECT frozen,version,thrown_by,reason,updated_at FROM spine.tenant_send_freeze WHERE tenant_id=%s',(T1,)).fetchone()
        episodes=self.conn.execute('SELECT episode_id FROM spine.send_freeze_episodes WHERE tenant_id=%s ORDER BY episode_seq',(T1,)).fetchall()
        return row,episodes

    @contextmanager
    def connection(self):
        with psycopg.connect(db_util.DSN,autocommit=True) as c:
            c.execute("SELECT set_config('app.tenant_id',%s,false)",(T1,))
            yield c

    def test_raw_unicode_scope_guards_and_unchanged_global_row(self):
        raw='\u00a0\u2007Fictional reason.\u200b\ufeff\u00a0'
        actor=self._sign_in().json()
        global_before=self.conn.execute("SELECT value,version,updated_at FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()
        for act in ('freeze','lift'):
            r=self.prepare(act,raw);before=self.state()
            self.assertEqual(r['proposal']['reason'],raw)
            for extra in ({'scope':'global'},{'tenant_id':T1},{'actor':actor}):
                self.assertEqual(self.confirm(r,**extra).status_code,422)
            self.assertEqual(self.confirm(r,reason=raw.strip()).status_code,409)
            self.assertEqual(self.state(),before)
            response=self.confirm(r);self.assertEqual(response.status_code,200,response.text)
            episode=response.json()['episode']
            self.assertEqual(episode['reason'],raw);self.assertEqual(episode['actor_ref'],actor['handle'])
            self.assertEqual(episode['scope'],'tenant');self.assertEqual(episode['tenant_id'],T1)
            self.assertEqual(self.conn.execute('SELECT reason FROM spine.send_freeze_episodes WHERE episode_id=%s',(episode['episode_id'],)).fetchone()[0],raw)
        self.assertEqual(self.conn.execute("SELECT value,version,updated_at FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone(),global_before)

    def test_uppercase_uuid_config_has_same_lawful_final_as_canonical_control(self):
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        tenant='ABCDEFAB-0000-4000-8000-000000000001'
        self.conn.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',(tenant,'fictional-uppercase-campus','Fictional Uppercase Campus'))
        self.conn.execute("INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash) SELECT %s,handle,display_name,password_hash FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",(tenant,T1))
        with patch.dict(os.environ,SPINE_TENANT_ID=tenant):
            login=self._sign_in();self.assertEqual(login.status_code,200,login.text)
            review=self.prepare()
            self.assertEqual(review['actor'],login.json())
            self.assertEqual(review['actor']['tenant_id'],tenant)
            self.assertEqual(review['target']['tenant_id'],tenant)
            with TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
                upper=client.post('/api/console/send-posture/freeze',json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
            if upper.status_code==200:
                result=upper.json()
                self.assertEqual(result['target'],review['target'])
                self.assertEqual(result['episode']['tenant_id'],tenant)
                self.assertEqual(result['episode']['actor_ref'],review['actor']['handle'])
                self.assertEqual(result['episode']['reason'],review['proposal']['reason'])
                stored=self.conn.execute('SELECT tenant_id,actor_ref,reason FROM spine.send_freeze_episodes WHERE episode_id=%s',(result['episode']['episode_id'],)).fetchone()
                self.assertEqual(str(stored[0]),tenant.lower())
                self.assertEqual(stored[1:],(review['actor']['handle'],review['proposal']['reason']))
            else:
                self.assertIsNone(self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone())
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(tenant,)).fetchone()[0],0)
        with patch.dict(os.environ,SPINE_TENANT_ID=tenant.lower()):
            self._sign_in()
            # Maintained cure witness: if uppercase starts working, lift the
            # same campus lawfully before the lowercase positive control.
            if upper.status_code==200:
                lifted=self.confirm(self.prepare('lift'))
                self.assertEqual(lifted.status_code,200,lifted.text)
            canonical=self.confirm(self.prepare())
            self.assertEqual(canonical.status_code,200,canonical.text)
        self.assertEqual(upper.status_code,200,f'Uppercase final: {upper.status_code} {upper.text}; canonical control: {canonical.status_code}. Login and preparation both succeeded.')

    def test_receipt_guard_rejects_zero_or_two_new_episodes_with_full_rollback(self):
        self._sign_in();r=self.prepare();before=self.state();original=console_api.set_freeze
        def doubled(c,**kw):
            original(c,**kw)
            # Explicit test-only fault injection in the owned database. This
            # is not presented as a supported production episode writer.
            c.execute("INSERT INTO spine.send_freeze_episodes(scope,tenant_id,action,actor_ref,reason,at) SELECT scope,tenant_id,action,actor_ref,reason,at FROM spine.send_freeze_episodes WHERE tenant_id=%s ORDER BY episode_seq DESC LIMIT 1",(T1,))
        for replacement in (lambda *a,**k:None,doubled):
            with patch.object(console_api,'set_freeze',side_effect=replacement):
                with self.assertRaisesRegex(RuntimeError,'could not be verified'):
                    self.confirm(r)
            self.assertEqual(self.state(),before)
        self.assertEqual(self.confirm(r).status_code,200)

    def test_posture_state_mismatch_rolls_back_real_flip_and_episode(self):
        self._sign_in();r=self.prepare();before=self.state();read=console_api.read_send_posture
        def wrong(c,**kw):
            posture=read(c,**kw)
            return posture.model_copy(update={'sends_open':not posture.sends_open})
        with patch.object(console_api,'read_send_posture',side_effect=wrong):
            with self.assertRaisesRegex(RuntimeError,'could not be verified'):
                self.confirm(r)
        self.assertEqual(self.state(),before)

    def test_heartbeat_is_not_a_review_invalidator(self):
        self._sign_in();r=self.prepare()
        previous=self.conn.execute('SELECT last_beat_at FROM spine.tenants WHERE tenant_id=%s',(T1,)).fetchone()[0]
        try:
            self.conn.execute("UPDATE spine.tenants SET last_beat_at='2026-09-14T00:00:00Z' WHERE tenant_id=%s",(T1,))
            fresh=self.prepare(reason=r['proposal']['reason'])
            self.assertEqual(fresh,r)
            result=self.confirm(r);self.assertEqual(result.status_code,200,result.text)
            self.assertTrue(result.json()['posture']['frozen_for_campus'])
        finally:self.conn.execute('UPDATE spine.tenants SET last_beat_at=%s WHERE tenant_id=%s',(previous,T1))

    def test_exact_new_episode_does_not_cure_known_nested_posture_attribution(self):
        self._sign_in()
        with self.connection() as earlier_started,self.connection() as later_started:
            earlier_started.execute('BEGIN')
            old_start=earlier_started.execute('SELECT now()').fetchone()[0]
            # Both are supported writer calls, committed before the older
            # transaction performs its later actual switch mutation.
            set_freeze(later_started,tenant_id=T1,frozen=True,actor_ref='earlier-fictional-stop',reason='Earlier fictional episode.')
            set_freeze(later_started,tenant_id=T1,frozen=False,actor_ref='earlier-fictional-stop',reason='Earlier fictional lift.')
            @contextmanager
            def use_older_transaction():yield earlier_started
            try:
                with patch.object(console_api,'_conn',use_older_transaction):
                    r=self.prepare();response=self.confirm(r)
                    self.assertEqual(response.status_code,200,response.text)
                    result=response.json()
                    self.assertEqual(result['episode']['actor_ref'],r['actor']['handle'])
                    self.assertEqual(result['episode']['reason'],r['proposal']['reason'])
                    self.assertEqual(result['episode']['at'],old_start.isoformat())
                    self.assertEqual(result['posture']['thrown_by'],'earlier-fictional-stop')
                    self.assertNotEqual(result['posture']['thrown_by'],result['episode']['actor_ref'])
                earlier_started.commit()
            finally:earlier_started.rollback()
