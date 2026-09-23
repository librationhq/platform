"""Prepared independent PostgreSQL contracts; not executed during preparation.

Actual dispatch module, selected owner/fence, and source-bound send extraction.
Administrative synthetic rows establish structure, not approval/renderer proof.
Only the fictional adapter and an explicit post-close fault replace an external
outcome; no SQL, parser, clock, owner, planner or business function is mocked.
"""
from contextlib import contextmanager
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb

import appeal_security_fence as fence
import dispatch_owner_send as send
import dispatch_owner_artifact as artifact
from packages.spine import tenancy
from packages.spine.notify import dispatch, cascade, provider

_CONFIG = None
FAILURE_NOTICES = {'late': '00000000-0000-4000-8000-000000009701',
                   'commit': '00000000-0000-4000-8000-000000009702'}


def configure(admin_dsn, app_dsn):
    global _CONFIG
    admin, app = urlsplit(admin_dsn), urlsplit(app_dsn)
    for value in (admin, app):
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port is None or value.path != '/postgres' or value.fragment
                or parse_qs(value.query, keep_blank_values=True) != {'connect_timeout': ['3']}):
            raise ValueError('Explicit isolated loopback PostgreSQL DSNs required.')
    if (admin.port != app.port or admin.username != 'postgres' or admin.password != 'test'
            or app.username != 'spine_app' or app.password != 'fictional-dispatch-owner'):
        raise ValueError('Separate fictional bootstrap and ordinary credentials required.')
    _CONFIG = admin_dsn, app_dsn


def bounded_dsn(dsn, name, extra=''):
    return make_conninfo(dsn, application_name=name,
        options='-c statement_timeout=12000 -c lock_timeout=10000 -c timezone=UTC' + extra)


class AdapterBoundaryReached(Exception):
    """The fictional adapter observed entry; no provider result was produced."""


class PostCloseFailure(Exception):
    """Injected Python failure AFTER a real successful connection context exit."""


class PostCloseConnection(psycopg.Connection):
    def __exit__(self, exc_type, exc, traceback):
        result = super().__exit__(exc_type, exc, traceback)
        if exc_type is None:
            if not self.closed:
                raise AssertionError('The real connection exit did not close.')
            raise PostCloseFailure('Fictional post-close failure; real commit already completed.')
        return result  # Never replace an existing body/commit failure.


class NeverAdapter:
    def __init__(self):
        self.calls = 0

    def send(self, *, endpoint, body, client_ref):
        self.calls += 1
        raise AssertionError('This path must not reach even a fictional adapter.')


class Job:
    def __init__(self, dsn, tenant, action):
        self.name = 'dispatch-owner-job-' + uuid4().hex
        self.legacy_name = self.name + '-legacy'
        self.value = self.error = None
        self.done = threading.Event()

        def run():
            try:
                with psycopg.connect(bounded_dsn(dsn, self.legacy_name), autocommit=True) as conn:
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
                    self.value = action(conn, self.name)
            except BaseException as exc:
                self.error = exc
            finally:
                self.done.set()

        self.thread = threading.Thread(target=run, name=self.name)
        self.thread.start()

    def result(self):
        self.thread.join(15)
        if self.thread.is_alive():
            raise AssertionError('Owned dispatch thread did not finish within 15 seconds.')
        if self.error is not None:
            raise self.error
        return self.value


class DispatchOwnerContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError('configure(admin_dsn,app_dsn) is required; no implicit runtime.')
        cls.admin_dsn, cls.app_dsn = _CONFIG

    def setUp(self):
        self.admin = psycopg.connect(bounded_dsn(self.admin_dsn, 'dispatch-owner-bootstrap'), autocommit=True)
        self.addCleanup(self.admin.close)
        self.observer = psycopg.connect(bounded_dsn(self.admin_dsn, 'dispatch-owner-observer'), autocommit=True)
        self.addCleanup(self.observer.close)
        self.app = psycopg.connect(bounded_dsn(self.app_dsn, 'dispatch-owner-probe'), autocommit=True)
        self.addCleanup(self.app.close)
        self.legacy = psycopg.connect(bounded_dsn(self.app_dsn, 'dispatch-owner-legacy'), autocommit=True)
        self.addCleanup(self.legacy.close)
        self.jobs = []
        self.addCleanup(self._cleanup_jobs)
        self.tenant = self._tenant()
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(self.app.execute('SELECT current_user,rolsuper,rolbypassrls FROM pg_roles '
            'WHERE rolname=current_user').fetchone(), ('spine_app', False, False))
        self.assertIs(dispatch.psycopg, psycopg)
        self.assertIs(dispatch.tenant_transaction, tenancy.tenant_transaction)
        self.assertIs(dispatch.enter_security_admission, fence.enter_security_admission)
        self.assertIs(fence.assert_tenant_transaction, tenancy.assert_tenant_transaction)
        self.assertIs(send.dispatch_preparation, dispatch.dispatch_preparation)
        self.assertIs(send.claim_for_send, dispatch.claim_for_send)
        self.assertIs(send._verify_hold_epoch, dispatch._verify_hold_epoch)
        self.assertIs(send._assert_connection_contract, dispatch._assert_connection_contract)
        self.assertIs(send.plan_channels, cascade.plan_channels)
        self.assertIs(send.artifact_hash, artifact.artifact_hash)
        self.assertIs(send.SendRefused, provider.SendRefused)
        self.assertIs(send.SendAmbiguous, provider.SendAmbiguous)

    def _tenant(self):
        tenant = str(uuid4())
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic,timezone) '
            "VALUES(%s,%s,'Fictional Cadwell College',true,'UTC')",
            (tenant, 'dispatch-owner-fixture-' + tenant))
        with tenancy.tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)', (tenant,))
        return tenant

    def _fixture(self, count=2, *, notice=None):
        item = {k: str(uuid4()) for k in ('card', 'notice', 'approval', 'snapshot', 'outbox', 'token')}
        if notice is not None:
            item['notice'] = notice
        item['members'] = ['dispatch-member-%02d' % i for i in range(count)]
        release = 'dispatch-fixture/' + uuid4().hex
        self.admin.execute('INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) '
            "VALUES(%s,'graph','fictional-structural-fixture',CURRENT_DATE,'Not a graph producer proof')", (release,))
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            self.admin.execute("INSERT INTO spine.cards(tenant_id,card_id,base) VALUES(%s,%s,'triaged')",
                               (self.tenant, item['card']))
            self.admin.execute('INSERT INTO spine.audiences(tenant_id,card_id,audience_idx,status) '
                "VALUES(%s,%s,0,'unserved')", (self.tenant, item['card']))
            traces = []
            for index, member in enumerate(item['members']):
                membership = str(uuid4())
                self.admin.execute('INSERT INTO spine.memberships(tenant_id,membership_id,member_ref,'
                    'entity_ref,relation,valid_from,source,as_of) '
                    "VALUES(%s,%s,%s,%s,'residence',now()-interval '1 day',"
                    "'fictional-fixture',now()-interval '1 minute')",
                    (self.tenant, membership, member, 'dispatch-place-' + item['card']))
                traces.append({'reason_refs': [membership]})
                endpoint = '+155501%02d' % index
                existing = self.admin.execute('SELECT endpoint,opted_out FROM spine.member_contacts '
                    "WHERE tenant_id=%s AND member_ref=%s AND channel='sms' AND superseded_at IS NULL",
                    (self.tenant, member)).fetchone()
                if existing is None:
                    self.admin.execute('INSERT INTO spine.member_contacts(tenant_id,member_ref,channel,'
                        'endpoint,source,as_of,mirrored_at) '
                        "VALUES(%s,%s,'sms',%s,'fictional-fixture',now(),now())",
                        (self.tenant, member, endpoint))
                else:
                    self.assertEqual(existing, (endpoint, False))
            self.admin.execute('INSERT INTO spine.impact_snapshots(tenant_id,snapshot_id,card_id,'
                'criteria_version,graph_release_ref,memberships_digest,threshold_versions,'
                'recipient_count,inclusion_traces) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                (self.tenant, item['snapshot'], item['card'], 'fictional-fixture-v1', release,
                 bytes(32), Jsonb({'fixture': 'structural-only'}), count, Jsonb(traces)))
            # The all-NULL selection is the schema's historical shape, not a
            # claim that the current template producer can mint this row.
            item['artifact'] = {'recipient_count': count, 'criteria_version': 'fictional-fixture-v1',
                'snapshot_id': item['snapshot'], 'criteria_trace': [], 'sample': [],
                'sample_suppressed': True, 'k_threshold': 5, 'template_release': None,
                'template_id': None, 'template_slots': None, 'instruction': None,
                'rendered_body': 'Fictional dispatch ownership fixture.',
                'link_rule': 'fictional-structural-fixture-only'}
            self.admin.execute('INSERT INTO spine.approvals(tenant_id,approval_id,card_id,approver_ref,'
                'reason,rendering_hash,artifact) VALUES(%s,%s,%s,%s,%s,%s,%s)',
                (self.tenant, item['approval'], item['card'], 'fictional-human',
                 'Fictional structural approval; no real signer',
                 artifact.artifact_hash(item['artifact']), Jsonb(item['artifact'])))
            self.admin.execute('INSERT INTO spine.approval_tokens(tenant_id,token_id,approval_id,kind,digest) '
                "VALUES(%s,%s,%s,'case',%s)", (self.tenant, item['token'], item['approval'], bytes(32)))
            self.admin.execute('INSERT INTO spine.notices(tenant_id,notice_id,card_id,audience_idx,'
                'owner_ref,state,approval_id,expiry,urgency) '
                "VALUES(%s,%s,%s,0,'fictional-owner','approved',%s,clock_timestamp()+interval '1 hour','urgent')",
                (self.tenant, item['notice'], item['card'], item['approval']))
            self.admin.execute('INSERT INTO spine.outbox(tenant_id,outbox_id,side_effect_type,payload_ref) '
                "VALUES(%s,%s,'notice.dispatch',%s)",
                (self.tenant, item['outbox'], Jsonb({'notice_id': item['notice']})))
        return item

    def _state(self, item):
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            outbox = self.observer.execute('SELECT state,claimant,attempt_count,payload_ref,lease_expires_at '
                'FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s',
                (self.tenant, item['outbox'])).fetchone()
            notice = self.observer.execute('SELECT state,expiry,approval_id,xmin::text FROM spine.notices '
                'WHERE tenant_id=%s AND notice_id=%s', (self.tenant, item['notice'])).fetchone()
            rows = self.observer.execute('SELECT recipient_ref,channel,state,attempt_count,receipt_ref,endpoint '
                'FROM spine.delivery_projections WHERE tenant_id=%s AND notice_id=%s ORDER BY recipient_ref,channel',
                (self.tenant, item['notice'])).fetchall()
            staged = self.observer.execute('SELECT staging_id,literal,payload,xmin::text FROM spine.event_staging '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq',
                (self.tenant, item['card'])).fetchall()
        return {'outbox': outbox, 'notice': notice, 'delivery': rows, 'staging': staged}

    def _context(self, conn=None):
        return (self.legacy if conn is None else conn).execute(
            "SELECT current_setting('app.tenant_id',true),current_setting('app.tenant_transaction',true),"
            "current_setting('app.case_source_fence',true)").fetchone()

    def _send(self, item, adapter, *, conn=None, dsn=None, name='dispatch-owner-preparation'):
        return send.run_send(self.legacy if conn is None else conn, tenant_id=self.tenant,
            outbox_id=item['outbox'], claimant='fictional-worker', adapter=adapter,
            preparation_dsn=bounded_dsn(self.app_dsn, name) if dsn is None else dsn)

    @contextmanager
    def _observe_connect(self, *, post_close=False):
        actual, opened = psycopg.connect, []
        def observe(*args, **kwargs):
            conn = PostCloseConnection.connect(*args, **kwargs) if post_close else actual(*args, **kwargs)
            opened.append(conn)
            self.addCleanup(conn.close)
            return conn
        with patch.object(dispatch.psycopg, 'connect', observe):
            yield opened

    def _assert_prepared(self, item, *, state='dispatching'):
        got = self._state(item)
        self.assertEqual(got['outbox'][0], 'executed')
        self.assertEqual(got['notice'][0], state)
        self.assertEqual(str(got['notice'][2]), item['approval'])
        dispatched = [s for s in got['staging'] if s[1] == 'notice.dispatched']
        self.assertEqual(len(dispatched), 1)
        stage = dispatched[0]
        self.assertEqual(got['outbox'][3]['dispatch_preparation'], {
            'format': 'dispatch-preparation/v1', 'staging_id': str(stage[0]),
            'card_id': item['card'], 'notice_id': item['notice'], 'approval_id': item['approval']})
        self.assertEqual(stage[2]['dispatch_outbox_id'], item['outbox'])
        self.assertEqual(stage[2]['signed_count'], len(item['members']))
        self.assertEqual(stage[2]['recipient_count'], len(item['members']))
        self.assertEqual(stage[2]['withdrawn_count'], 0)
        self.assertEqual(stage[2]['_actor'], {'type': 'system_job', 'ref': 'notify.send'})
        self.assertEqual([r[0] for r in got['delivery']], item['members'])
        self.assertTrue(all(r[1] == 'sms' and r[4] is None for r in got['delivery']))
        return got

    def _assert_rolled_back_released(self, item, before):
        after = self._state(item)
        self.assertEqual(after['notice'], before['notice'])
        self.assertEqual(after['delivery'], before['delivery'])
        self.assertEqual(after['staging'], before['staging'])
        self.assertEqual(after['outbox'], ('pending', None, before['outbox'][2] + 1,
                                         before['outbox'][3], None))

    def _claim(self, item, claimant, seconds=60):
        return dispatch.claim_for_send(self.legacy, tenant_id=self.tenant,
            outbox_id=item['outbox'], claimant=claimant, lease_seconds=seconds)

    def _direct_prepare(self, conn, name, item, claimant, gate=None):
        # Context-level witness: legal yielded SQL, not a replacement run_send.
        with dispatch.dispatch_preparation(conn, tenant_id=self.tenant, outbox_id=item['outbox'],
                claimant=claimant, preparation_dsn=bounded_dsn(self.app_dsn, name)) as work:
            with work.cursor() as cur:
                tenancy.assert_tenant_transaction(cur, self.tenant)
                self.assertEqual(cur.execute('SELECT spine.case_source_fence_mode(%s::uuid)',
                    (self.tenant,)).fetchone(), ('admission',))
                cur.execute("UPDATE spine.notices SET state='dispatching' WHERE tenant_id=%s "
                    "AND notice_id=%s AND state='approved'", (self.tenant, item['notice']))
                self.assertEqual(cur.rowcount, 1)
                if gate is not None:
                    cur.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s,0))', (gate,))
        self.assertTrue(work.closed)
        return True

    def _job(self, action, tenant=None):
        job = Job(self.app_dsn, tenant or self.tenant, action)
        self.jobs.append(job)
        return job

    def _cleanup_jobs(self):
        for job in self.jobs:
            if job.thread.is_alive():
                self.observer.execute('SELECT pg_cancel_backend(pid) FROM pg_stat_activity '
                    'WHERE application_name=ANY(%s) AND pid<>pg_backend_pid()', ([job.name, job.legacy_name],))
                job.thread.join(15)
            self.assertFalse(job.thread.is_alive(), 'Owned dispatch thread was not reaped.')

    def _blocked(self, job, blocker, fragment):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            rows = self.observer.execute('SELECT pid,query,pg_blocking_pids(pid) FROM pg_stat_activity '
                'WHERE application_name=%s', (job.name,)).fetchall()
            if len(rows) == 1 and blocker in rows[0][2]:
                self.assertIn(fragment, rows[0][1])
                return rows[0][0]
            if job.done.is_set():
                self.fail('Subject ended before expected PostgreSQL wait: ' + repr(job.error))
            time.sleep(.02)
        self.fail('Expected PostgreSQL blocker not observed within five seconds.')

    def _past_lease(self, item):
        deadline = time.monotonic() + 6
        while time.monotonic() < deadline:
            if self.observer.execute('SELECT lease_expires_at<=clock_timestamp() FROM spine.outbox '
                    'WHERE tenant_id=%s AND outbox_id=%s', (self.tenant, item['outbox'])).fetchone()[0]:
                return
            time.sleep(.02)
        self.fail('The actual database clock did not pass the short lease.')

    def test_entry_refusal_and_actual_checkout_owner_failure(self):
        item, adapter = self._fixture(), NeverAdapter()
        before, context = self._state(item), self._context()
        for dsn in ('', '  '):
            with self.subTest(dsn=repr(dsn)), self._observe_connect() as opened:
                with self.assertRaises(ValueError):
                    self._send(item, adapter, dsn=dsn)
                self.assertEqual(opened, [])
                self.assertEqual(self._state(item), before)
        with self._observe_connect() as opened:
            with self.assertRaises(ValueError):
                dispatch._require_preparation_entry(self.legacy, tenant_id=self.tenant, preparation_dsn=None)
            with self.legacy.transaction():
                self.legacy.execute('CREATE TEMP TABLE dispatch_owner_sentinel(value integer) ON COMMIT DROP')
                self.legacy.execute('INSERT INTO dispatch_owner_sentinel VALUES(7)')
                with self.assertRaises(ValueError):
                    self._send(item, adapter)
                self.assertEqual(self.legacy.execute('SELECT value FROM dispatch_owner_sentinel').fetchall(), [(7,)])
                self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.INTRANS)
            self.assertEqual(opened, [])
        other = self._tenant()
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (other,))
        with self._observe_connect() as opened:
            with self.assertRaises(tenancy.TenantContextError):
                self._send(item, adapter)
            self.assertEqual(opened, [])
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        with psycopg.connect(bounded_dsn(self.app_dsn, 'dispatch-owner-nonauto')) as nonauto:
            with self._observe_connect() as opened:
                with self.assertRaises(ValueError):
                    self._send(item, adapter, conn=nonauto)
                self.assertEqual(opened, [])
                self.assertEqual(nonauto.info.transaction_status, TransactionStatus.IDLE)
        with psycopg.connect(bounded_dsn(self.app_dsn, 'dispatch-owner-rr'), autocommit=True) as rr:
            rr.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
            rr.execute('SET default_transaction_isolation TO \'repeatable read\'')
            with self._observe_connect() as opened:
                with self.assertRaises(ValueError):
                    self._send(item, adapter, conn=rr)
                self.assertEqual(opened, [])
        closed = psycopg.connect(bounded_dsn(self.app_dsn, 'dispatch-owner-closed'), autocommit=True)
        closed.close()
        with self._observe_connect() as opened:
            with self.assertRaises(ValueError):
                self._send(item, adapter, conn=closed)
            self.assertEqual(opened, [])
        self.assertEqual(self._state(item), before)
        inherited = bounded_dsn(self.app_dsn, 'dispatch-owner-inherited', ' -c app.tenant_id=' + self.tenant)
        with self._observe_connect() as opened:
            with self.assertRaises(tenancy.TenantContextError):
                self._send(item, adapter, dsn=inherited)
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self._assert_rolled_back_released(item, before)
        self.assertEqual(self._context(), context)
        self.assertEqual(adapter.calls, 0)

    def test_actual_send_zero_and_adapter_entry_after_commit_and_close(self):
        zero, never = self._fixture(0), NeverAdapter()
        with self._observe_connect() as opened:
            result = self._send(zero, never)
        self.assertEqual(result, {'notice_id': zero['notice'], 'accepted': 0, 'failed': 0,
            'ambiguous': 0, 'unroutable': 0, 'withheld': 0, 'suppressed': 0, 'deferred': 0, 'withdrawn': 0})
        self.assertEqual(never.calls, 0)
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self._assert_prepared(zero, state='notice_active')
        item, context, entries = self._fixture(), self._context(), []
        test = self
        class Probe:
            def send(self, *, endpoint, body, client_ref):
                got = test._assert_prepared(item)
                test.assertEqual([r[2] for r in got['delivery']], ['sending', 'queued'])
                test.assertEqual([r[3] for r in got['delivery']], [1, 0])
                test.assertEqual(len(opened), 1)
                test.assertTrue(opened[0].closed)
                test.assertEqual(test.legacy.info.transaction_status, TransactionStatus.IDLE)
                test.assertEqual(test._context(), context)
                with tenancy.tenant_transaction(test.app, tenant_id=test.tenant):
                    test.app.execute("SET LOCAL lock_timeout='300ms'")
                    fence.enter_security_admission(test.app, tenant_id=test.tenant)
                test.assertEqual(endpoint, '+15550100')
                test.assertTrue(body.startswith(item['artifact']['rendered_body'] + '\nhttps://notice.example.edu/n/'))
                test.assertIsInstance(client_ref, str)
                entries.append(client_ref)
                raise AdapterBoundaryReached('Fictional adapter observation; no send attempted.')
        with patch.dict(send.os.environ, {'SPINE_PAGE_BASE_URL': 'https://notice.example.edu'}):
            with self._observe_connect() as opened:
                with self.assertRaises(AdapterBoundaryReached):
                    self._send(item, Probe())
        self.assertEqual(len(entries), 1)
        got = self._assert_prepared(item)
        self.assertEqual(got['outbox'][2], 0)
        self.assertEqual([r[2] for r in got['delivery']], ['sending', 'queued'])

    def test_real_source_order_and_other_tenant_noninterference(self):
        item = self._fixture(0)
        self._claim(item, 'order')
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            job = self._job(lambda conn, name: self._direct_prepare(conn, name, item, 'order'))
            self._blocked(job, self.app.info.backend_pid, 'enter_case_security_admission')
            with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
                key = 'approval-lineage:v1:' + self.tenant + ':' + item['card'] + ':0'
                self.assertTrue(self.admin.execute('SELECT pg_try_advisory_xact_lock(hashtextextended(%s,0))',
                                                  (key,)).fetchone()[0])
                self.admin.execute('SELECT notice_id FROM spine.notices WHERE tenant_id=%s AND notice_id=%s '
                    'FOR UPDATE NOWAIT', (self.tenant, item['notice'])).fetchone()
                self.admin.execute('SELECT outbox_id FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s '
                    'FOR UPDATE NOWAIT', (self.tenant, item['outbox'])).fetchone()
        self.assertTrue(job.result())
        item = self._fixture(0)
        self._claim(item, 'downstream')
        other = self._tenant()
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('SELECT notice_id FROM spine.notices WHERE tenant_id=%s AND notice_id=%s '
                'FOR UPDATE', (self.tenant, item['notice']))
            first = self._job(lambda conn, name: self._direct_prepare(conn, name, item, 'downstream'))
            first_pid = self._blocked(first, self.admin.info.backend_pid, 'FOR UPDATE')
            def writer(conn, name):
                with psycopg.connect(bounded_dsn(self.app_dsn, name), autocommit=True) as work:
                    with tenancy.tenant_transaction(work, tenant_id=self.tenant):
                        fence.enter_source_write(work, tenant_id=self.tenant)
                return True
            second = self._job(writer)
            self._blocked(second, first_pid, 'enter_case_source_write')
            with tenancy.tenant_transaction(self.app, tenant_id=other):
                self.app.execute("SET LOCAL lock_timeout='300ms'")
                fence.enter_security_admission(self.app, tenant_id=other)
                self.assertEqual(self.app.execute('SELECT count(*) FROM spine.notices WHERE notice_id=%s',
                    (item['notice'],)).fetchone(), (0,))
        self.assertTrue(first.result())
        self.assertTrue(second.result())

    def test_replacement_and_duplicate_claim_release_never_reset_winner(self):
        item = self._fixture(0)
        self._claim(item, 'attempt-A', 2)
        with tenancy.tenant_transaction(self.app, tenant_id=self.tenant):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            old = self._job(lambda conn, name: self._direct_prepare(conn, name, item, 'attempt-A'))
            self._blocked(old, self.app.info.backend_pid, 'enter_case_security_admission')
            self._past_lease(item)
            self.assertEqual(dispatch.recover_expired_claims(self.legacy, tenant_id=self.tenant), 1)
            self._claim(item, 'attempt-B')
        with self.assertRaises(dispatch.EpochStale):
            old.result()
        got = self._state(item)
        self.assertEqual(got['outbox'][:3], ('claimed', 'attempt-B', 1))
        self.assertEqual(got['notice'][0], 'approved')
        self.assertTrue(self._direct_prepare(self.legacy, 'dispatch-owner-winner', item, 'attempt-B'))
        self.assertEqual(self._state(item)['outbox'][:3], ('executed', 'attempt-B', 1))
        duplicate = self._fixture(0)
        self._claim(duplicate, 'same-attempt')
        gate = 'dispatch-owner-duplicate-' + uuid4().hex
        with self.admin.transaction():
            self.admin.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s,0))', (gate,))
            first = self._job(lambda conn, name: self._direct_prepare(conn, name, duplicate, 'same-attempt', gate))
            first_pid = self._blocked(first, self.admin.info.backend_pid, 'pg_advisory_xact_lock')
            second = self._job(lambda conn, name: self._direct_prepare(conn, name, duplicate, 'same-attempt'))
            self._blocked(second, first_pid, 'enter_case_security_admission')
        self.assertTrue(first.result())
        with self.assertRaises(dispatch.EpochStale):
            second.result()
        self.assertEqual(self._state(duplicate)['outbox'][:3], ('executed', 'same-attempt', 0))
        with self.assertRaises(dispatch.EpochStale):
            self._send(duplicate, NeverAdapter())
        self.assertEqual(self._state(duplicate)['outbox'][:3], ('executed', 'same-attempt', 0))

    def test_late_sql_commit_and_post_close_failures_have_distinct_durability(self):
        for mode, expected in (('late', 'PX942'), ('commit', 'PX952')):
            with self.subTest(mode=mode):
                item = self._fixture(2, notice=FAILURE_NOTICES[mode])
                before, adapter = self._state(item), NeverAdapter()
                with self._observe_connect(post_close=(mode == 'commit')) as opened:
                    with self.assertRaises(psycopg.Error) as failure:
                        self._send(item, adapter, name='dispatch-owner-' + mode)
                self.assertEqual(failure.exception.sqlstate, expected)
                self.assertEqual(len(opened), 1)
                self.assertTrue(opened[0].closed)
                self.assertEqual(adapter.calls, 0)
                self._assert_rolled_back_released(item, before)
        item, adapter = self._fixture(), NeverAdapter()
        with self._observe_connect(post_close=True) as opened:
            with self.assertRaises(PostCloseFailure):
                self._send(item, adapter, name='dispatch-owner-post-close')
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self.assertEqual(adapter.calls, 0)
        got = self._assert_prepared(item)
        self.assertEqual(got['outbox'][2], 0)
        self.assertEqual([r[2] for r in got['delivery']], ['queued', 'queued'])

    def test_context_final_lease_and_epoch_checks_follow_observed_yielded_wait(self):
        for mode in ('lease', 'epoch'):
            with self.subTest(mode=mode):
                item = self._fixture(0)
                before = self._state(item)
                self._claim(item, 'final-' + mode, 3 if mode == 'lease' else 60)
                gate = 'dispatch-owner-final-' + uuid4().hex
                with self.admin.transaction():
                    self.admin.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s,0))', (gate,))
                    job = self._job(lambda conn, name: self._direct_prepare(conn, name, item, 'final-' + mode, gate))
                    self._blocked(job, self.admin.info.backend_pid, 'pg_advisory_xact_lock')
                    if mode == 'lease':
                        self._past_lease(item)
                    else:
                        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
                            self.observer.execute('UPDATE spine.approval_tokens SET revoked_at=clock_timestamp() '
                                'WHERE tenant_id=%s AND token_id=%s', (self.tenant, item['token']))
                with self.assertRaises(dispatch.EpochStale) as failure:
                    job.result()
                expected = 'lease expired during preparation' if mode == 'lease' else 'authority changed during preparation'
                self.assertIn(expected, str(failure.exception))
                self._assert_rolled_back_released(item, before)
