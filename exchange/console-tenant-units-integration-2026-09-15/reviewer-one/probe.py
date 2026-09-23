"""Final65 cross-unit challenge, independently authored; fictional data only."""
from contextlib import contextmanager
import json
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

import psycopg
from psycopg_pool import ConnectionPool
from packages.spine.api import console_api, db, session
from packages.spine.intake import damper
from packages.spine.tenancy import assert_tenant_transaction, tenant_transaction
from packages.spine.tests import db_util
from packages.spine.tests import test_console_escalations as base
from packages.spine.tests import test_restore_reach_review as restore_fixture
from packages.spine.tests import test_freeze_review as freeze_fixture

observations=[]

class FinalComposition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        base.prepare_escalations_fixture(cls)

    @classmethod
    def tearDownClass(cls):
        cls.client.close();cls.conn.close();db_util.stop_db()

    _notice=base.Escalations._notice
    _row=base.Escalations._row
    _a_task_on_the_seat=base.Escalations._a_task_on_the_seat
    _task_row=base.Escalations._task_row
    _staged=base.Escalations._staged
    _task=restore_fixture.RestoreReachReview._task
    _review=restore_fixture.RestoreReachReview._review
    _close=restore_fixture.RestoreReachReview._close
    _unchanged=restore_fixture.RestoreReachReview._unchanged
    _freeze_review=freeze_fixture.FreezeReview._review
    _freeze_confirm=freeze_fixture.FreezeReview._confirm

    def setUp(self):
        response=base.Escalations._sign_in(self)
        identity=response.json()
        token=session.mint_token(UUID(identity['operator_id']).urn,identity['tenant_id'])
        claims=session._verify_token(token)
        self.assertEqual(claims['op'],UUID(identity['operator_id']).urn)
        self.assertEqual(claims['tid'],identity['tenant_id'])
        self.client.cookies.clear();self.client.cookies.set(session.SESSION_COOKIE,token)
        self.assertEqual(self.client.get('/api/console/session/whoami').json(),identity)

    def snapshot(self):
        tables=('spine.cards','spine.reports','spine.dek_registry','spine.event_staging',
            'spine.intake_overflow','spine.staging_quarantine','spine.restore_reach_tasks',
            'spine.tenant_send_freeze','spine.send_freeze_episodes','intake_meta.content_keys')
        return {table:self.conn.execute("SELECT coalesce(jsonb_agg(v ORDER BY v::text),'[]'::jsonb) "
            'FROM (SELECT to_jsonb(t) v FROM '+table+' t) s').fetchone()[0] for table in tables}

    def clean(self,pool,backend):
        with pool.connection() as conn:
            self.assertEqual(conn.info.backend_pid,backend)
            self.assertEqual(conn.info.transaction_status,psycopg.pq.TransactionStatus.IDLE)
            self.assertEqual(conn.execute("SELECT coalesce(current_setting('app.tenant_id',true),''),"
                "coalesce(current_setting('app.tenant_transaction',true),''),"
                "coalesce(current_setting('app.freeze_actor',true),''),"
                "coalesce(current_setting('app.freeze_reason',true),'')").fetchone(),('','','',''))
            self.assertEqual(conn.execute('SHOW statement_timeout').fetchone(),('11s',))
            self.assertEqual(conn.execute("SELECT count(*) FROM pg_locks WHERE pid=pg_backend_pid() AND locktype='advisory'").fetchone(),(0,))

    def test_intake_delete_refusals_leave_frozen_restore_unit_usable(self):
        def configure(conn):
            conn.execute('SET ROLE spine_app');conn.execute("SET statement_timeout='11s'")
        seen=[]
        owner=console_api.tenant_connection
        @contextmanager
        def witnessed(tenant):
            with owner(tenant) as conn:
                with conn.cursor() as cur:assert_tenant_transaction(cur,tenant)
                seen.append(conn.info.backend_pid)
                yield conn
        with ConnectionPool(db_util.DSN,kwargs={'autocommit':True},min_size=1,max_size=1,
                            timeout=.5,configure=configure) as pool:
            pool.wait(timeout=5)
            with pool.connection() as conn:
                backend=conn.info.backend_pid
                self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user').fetchone(),('spine_app',False,False))
                self.assertFalse(conn.execute("SELECT has_table_privilege(current_user,'spine.intake_overflow','DELETE')").fetchone()[0])
            with patch.object(db,'_connection',pool.connection),patch.object(console_api,'tenant_connection',witnessed):
                for malformed in (False,True):
                    with self.subTest(malformed_reporter=malformed):
                        task=self._task()
                        restore=self._review(task,'  Fictional residence-desk account.  ')
                        frozen=self._freeze_review('freeze',reason='Fictional bounded composition pause.')
                        frozen_response=self._freeze_confirm(frozen)
                        self.assertEqual(frozen_response.status_code,200,frozen_response.text)
                        freeze_before=self.conn.execute('SELECT to_jsonb(t) FROM spine.tenant_send_freeze t WHERE tenant_id=%s',(base.T1,)).fetchone()
                        episodes=self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes').fetchone()[0]
                        payload=dict(source_channel='member_sms',verification_tier='unverified',
                            reporter_ref={'private':'fictional@example.edu'} if malformed else 'fictional@example.edu',
                            content_text='A fictional uneven step '+str(uuid4()),
                            provenance={'source':'member_sms','chain':'direct'})
                        oid=self.conn.execute('INSERT INTO spine.intake_overflow(tenant_id,payload) VALUES(%s,%s) RETURNING overflow_id',
                            (base.T1,json.dumps(payload))).fetchone()[0]
                        before=self.snapshot();performer=damper.intake_report;completed=[]
                        def measured(*args,**kwargs):
                            result=performer(*args,**kwargs);completed.append(result);return result
                        with patch.object(damper,'intake_report',side_effect=measured):
                            with self.assertRaises(psycopg.errors.InsufficientPrivilege) as error:
                                with pool.connection() as conn:
                                    self.assertEqual(conn.info.backend_pid,backend)
                                    with tenant_transaction(conn,tenant_id=base.T1):
                                        damper.drain_overflow(conn,tenant_id=base.T1,source_channel='member_sms',limit=1)
                        self.assertEqual(error.exception.sqlstate,'42501')
                        self.assertEqual(len(completed),0 if malformed else 1)
                        self.assertEqual(self.snapshot(),before)
                        self.clean(pool,backend)
                        self._unchanged(task)
                        closed=self._close(task,restore)
                        self.assertEqual(closed.status_code,200,closed.text)
                        self.assertEqual(self._close(task,restore).status_code,409)
                        claims=self._staged(task)
                        self.assertEqual(len(claims),1)
                        self.assertEqual(claims[0]['resolved_reason'],restore['reason'])
                        self.assertEqual(claims[0]['resolved_by'],restore['actor']['handle'])
                        self.assertEqual(self.conn.execute('SELECT to_jsonb(t) FROM spine.tenant_send_freeze t WHERE tenant_id=%s',(base.T1,)).fetchone(),freeze_before)
                        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes').fetchone()[0],episodes)
                        lift=self._freeze_review('lift',reason='Fictional bounded composition recovery.')
                        lifted=self._freeze_confirm(lift)
                        self.assertEqual(lifted.status_code,200,lifted.text)
                        self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes').fetchone()[0],episodes+1)
                        self.assertEqual(self.conn.execute('SELECT payload FROM spine.intake_overflow WHERE overflow_id=%s',(oid,)).fetchone()[0],payload)
                        self.clean(pool,backend)
                        # Fixture cleanup preserves the production-role refusal;
                        # no additional application privilege is granted.
                        self.conn.execute('DELETE FROM spine.intake_overflow WHERE overflow_id=%s',(oid,))
                        observations.append(dict(malformed_reporter=malformed,actual_sqlstate='42501',
                            performer_completed=len(completed),full_snapshot_unchanged=True,
                            restore_http=closed.status_code,restore_claims=1,duplicate_http=409,
                            freeze_survived_restore=True,lift_http=lifted.status_code,backend=backend,
                            signed_operator_urn=True,context_empty=True,advisory_locks=0,extra_delete_grant=False))
            self.assertTrue(seen);self.assertEqual(set(seen),{backend});self.clean(pool,backend)
