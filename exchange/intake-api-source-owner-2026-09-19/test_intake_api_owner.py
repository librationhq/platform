"""Four real HTTP/PG ownership regressions; external exact-schema launcher required.

No DB, socket, process, environment or client is created on import. The launcher
must collect OBSERVATIONS, bind whole modules and qualify the runtime separately.
The only HTTP transport is in-process TestClient; product functions are not patched.
"""
from contextlib import closing
import os
import threading
import time
import unittest
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api.app import app
from packages.spine.tenancy import tenant_transaction


ADMIN_DSN = None
APP_DSN = None
OBSERVATIONS = []
TEXT = "The fixture hallway light is dim."
REPORTER = "fixture-reporter@example.edu"


def configure(*, admin_dsn, app_dsn):
    global ADMIN_DSN, APP_DSN
    for dsn, user, password in (
            (admin_dsn, 'postgres', 'test'),
            (app_dsn, 'intake_api_app', 'fictional-intake-api')):
        u = urlsplit(dsn)
        if (u.scheme != 'postgresql' or u.hostname != '127.0.0.1'
                or u.port != 9857 or u.path != '/postgres'
                or u.username != user or u.password != password
                or parse_qs(u.query) != {'connect_timeout': ['3']}):
            raise ValueError('Use only the exact owned fictional DB9857 DSNs.')
    ADMIN_DSN, APP_DSN = admin_dsn, app_dsn


class IntakeAPIOwner(unittest.TestCase):
    def setUp(self):
        if ADMIN_DSN is None or APP_DSN is None:
            raise RuntimeError('External schema preparation and configure are required.')
        self.tenant = str(uuid4())
        self.tag = 'ia-' + uuid4().hex
        self.app_dsn = APP_DSN + '&application_name=' + self.tag
        old = {key: os.environ.get(key) for key in ('SPINE_DATABASE_URL', 'SPINE_TENANT_ID')}

        def restore():
            for key, value in old.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

        self.addCleanup(restore)
        os.environ['SPINE_DATABASE_URL'] = self.app_dsn
        os.environ['SPINE_TENANT_ID'] = self.tenant
        # Privileged fixture bootstrap is separate from every application call.
        with psycopg.connect(ADMIN_DSN, autocommit=True) as conn, conn.transaction():
            with conn.cursor() as cur:
                cur.execute('INSERT INTO spine.tenants '
                            '(tenant_id,slug,display_name,synthetic) VALUES (%s,%s,%s,true)',
                            (self.tenant, 'intake-owner-' + self.tenant, 'Fictional intake owner'))
                cur.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES (%s)',
                            (self.tenant,))
        with psycopg.connect(self.app_dsn, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles '
                            'WHERE rolname=current_user')
                self.assertEqual(cur.fetchone(), ('intake_api_app', False, False))
                cur.execute("SELECT current_setting('app.tenant_id',true), "
                            "current_setting('app.tenant_transaction',true)")
                self.assertTrue(all(value in (None, '') for value in cur.fetchone()))
                cur.execute('SELECT count(*) FROM spine.reports')
                self.assertEqual(cur.fetchone()[0], 0)

    def post(self):
        with closing(TestClient(app)) as client, client:
            return client.post('/api/reports', json={
                'reporter_ref': REPORTER, 'content_text': TEXT})

    def counts(self):
        # Independent privileged observer; never supplies the application owner.
        counts = {}
        with psycopg.connect(ADMIN_DSN, autocommit=True) as conn, conn.cursor() as cur:
            for table in ('spine.cards', 'spine.reports', 'spine.dek_registry',
                          'spine.event_staging', 'spine.intake_overflow',
                          'spine.report_identity_reservations',
                          'spine.report_card_ancestry', 'intake_meta.content_keys'):
                cur.execute('SELECT count(*) FROM ' + table + ' WHERE tenant_id=%s', (self.tenant,))
                counts[table] = cur.fetchone()[0]
        return counts

    def assert_admitted(self, response):
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(set(body), {'disposition', 'card_id', 'report_id',
                                    'emergency_redirect', 'safety_line_elevated'})
        self.assertEqual(body['disposition'], 'admitted')
        self.assertFalse(body['emergency_redirect'])
        self.assertIsInstance(body['safety_line_elevated'], bool)
        self.assertTrue(body['card_id'])
        self.assertTrue(body['report_id'])
        with psycopg.connect(self.app_dsn, autocommit=True) as conn, tenant_transaction(conn, tenant_id=self.tenant):
            with conn.cursor() as cur:
                cur.execute('SELECT card_id::text,source_channel,verification_tier,content_text,provenance '
                            'FROM spine.reports WHERE tenant_id=%s AND report_id=%s',
                            (self.tenant, body['report_id']))
                row = cur.fetchone()
                self.assertEqual(row[:4], (body['card_id'], 'member_web', 'unverified', TEXT))
                self.assertEqual(row[4]['source'], 'member_web')
                self.assertEqual(row[4]['chain'], 'direct')
                self.assertTrue(row[4]['time'])
                cur.execute("SELECT payload FROM spine.event_staging WHERE tenant_id=%s "
                            "AND card_id=%s AND literal='report.received'", (self.tenant, body['card_id']))
                rows = cur.fetchall()
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0][0]['_actor'], {'type': 'human', 'ref': REPORTER})
                self.assertEqual(rows[0][0]['content_commitment']['alg'], 'sha256-salted-v1')
                cur.execute('SELECT count(*) FROM spine.dek_registry WHERE tenant_id=%s AND card_id=%s',
                            (self.tenant, body['card_id']))
                self.assertEqual(cur.fetchone()[0], 1)
        return body

    def test_positive_HTTP_commits_exact_report_card_event_and_envelope(self):
        self.assert_admitted(self.post())
        counts = self.counts()
        for table in ('spine.cards', 'spine.reports', 'spine.event_staging', 'spine.dek_registry'):
            self.assertEqual(counts[table], 1)
        self.assertEqual(counts['spine.intake_overflow'], 0)

    def test_real_deferred_COMMIT_refuses_response_and_rolls_back_then_retry_succeeds(self):
        with psycopg.connect(ADMIN_DSN, autocommit=True) as conn, conn.cursor() as cur:
            cur.execute('INSERT INTO spine.intake_api_owner_faults(tenant_id) VALUES (%s)', (self.tenant,))
        before = self.counts()
        self.assertTrue(all(value == 0 for value in before.values()))
        # TestClient propagates the actual server exception; it cannot supply a
        # successful ReportOut before the tenant_connection context commits.
        with self.assertRaises(psycopg.Error) as refused:
            self.post()
        self.assertEqual(refused.exception.sqlstate, 'PX952')
        self.assertIn('Fictional intake outer commit refusal', str(refused.exception))
        OBSERVATIONS.append({'phase': 'actual_deferred_commit_refusal', 'sqlstate': refused.exception.sqlstate})
        self.assertEqual(self.counts(), before)
        with psycopg.connect(ADMIN_DSN, autocommit=True) as conn, conn.cursor() as cur:
            cur.execute('DELETE FROM spine.intake_api_owner_faults WHERE tenant_id=%s', (self.tenant,))
        self.assert_admitted(self.post())
        self.assertEqual(self.counts()['spine.reports'], 1)

    def test_existing_burst_queue_response_commits_without_inventing_a_card(self):
        self.assert_admitted(self.post())
        self.assert_admitted(self.post())
        response = self.post()
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body['disposition'], 'queued')
        self.assertIsNone(body['card_id'])
        self.assertIsNone(body['report_id'])
        self.assertFalse(body['emergency_redirect'])
        self.assertIsInstance(body['safety_line_elevated'], bool)
        counts = self.counts()
        self.assertEqual(counts['spine.cards'], 2)
        self.assertEqual(counts['spine.reports'], 2)
        self.assertEqual(counts['spine.event_staging'], 2)
        self.assertEqual(counts['spine.intake_overflow'], 1)
        with psycopg.connect(self.app_dsn, autocommit=True) as conn, tenant_transaction(conn, tenant_id=self.tenant):
            with conn.cursor() as cur:
                cur.execute('SELECT payload,not_before IS NOT NULL FROM spine.intake_overflow '
                            'WHERE tenant_id=%s', (self.tenant,))
                payload, deferred = cur.fetchone()
                self.assertEqual(payload['content_text'], TEXT)
                self.assertEqual(payload['reporter_ref'], REPORTER)
                self.assertEqual(payload['source_channel'], 'member_web')
                self.assertTrue(deferred)

    def test_actual_source_fence_wait_precedes_channel_lock_and_domain_writes(self):
        result = {}
        done = threading.Event()

        def request():
            try:
                result['response'] = self.post()
            except BaseException as exc:
                result['error'] = exc
            finally:
                done.set()

        thread = threading.Thread(target=request, name=self.tag, daemon=False)

        def reap():
            if thread.ident is None:
                return
            if thread.is_alive():
                # Exact fictional application_name, owned DB only. Never kill
                # an unrelated backend or replace target lock/SQL behavior.
                with psycopg.connect(ADMIN_DSN, autocommit=True) as conn, conn.cursor() as cur:
                    cur.execute('SELECT pg_cancel_backend(pid) FROM pg_stat_activity '
                                'WHERE datname=current_database() AND usename=%s AND application_name=%s',
                                ('intake_api_app', self.tag))
            thread.join(5)
            self.assertFalse(thread.is_alive(), 'Owned request thread did not finish.')

        self.addCleanup(reap)
        with psycopg.connect(ADMIN_DSN, autocommit=True) as holder, holder.transaction():
            with holder.cursor() as cur:
                cur.execute('SELECT tenant_id FROM spine.case_security_fences WHERE tenant_id=%s FOR UPDATE',
                            (self.tenant,))
                self.assertEqual(str(cur.fetchone()[0]), self.tenant)
            holder_pid = holder.info.backend_pid
            thread.start()
            observed = None
            deadline = time.monotonic() + 6
            with psycopg.connect(ADMIN_DSN, autocommit=True) as observer, observer.cursor() as cur:
                while time.monotonic() < deadline and not done.is_set():
                    cur.execute('SELECT pid,query,wait_event_type,pg_blocking_pids(pid) '
                                'FROM pg_stat_activity WHERE datname=current_database() '
                                'AND usename=%s AND application_name=%s', ('intake_api_app', self.tag))
                    for pid, query, kind, blockers in cur.fetchall():
                        if kind == 'Lock' and holder_pid in blockers:
                            observed = {'pid': pid, 'query': query, 'blockers': blockers,
                                        'holder_pid': holder_pid}
                            break
                    if observed is not None:
                        break
                    time.sleep(0.01)
            self.assertIsNotNone(observed, repr(result))
            self.assertIn('spine.enter_case_source_write(', observed['query'])
            self.assertFalse(done.is_set())
            # Actual independent advisory lock acquisition discriminates a
            # fence obtained too late inside intake_report after the damper.
            with psycopg.connect(ADMIN_DSN, autocommit=True) as probe, probe.transaction(), probe.cursor() as cur:
                cur.execute('SELECT pg_try_advisory_xact_lock(hashtext(%s))',
                            (self.tenant + ':member_web',))
                channel_free = cur.fetchone()[0]
                self.assertTrue(channel_free)
            self.assertTrue(all(value == 0 for value in self.counts().values()))
            OBSERVATIONS.append({'phase': 'actual_fence_wait_before_channel',
                                 **observed, 'channel_probe_acquired': channel_free})
        self.assertTrue(done.wait(8), 'Request did not resume after its actual blocker committed.')
        thread.join(1)
        self.assertFalse(thread.is_alive())
        self.assertNotIn('error', result, repr(result))
        self.assert_admitted(result['response'])
