"""Unexecuted real-PG atomic-tail contracts; no full-worker import/lifecycle.

The future reviewed root instrument supplies four exact extracted definitions,
the exact queue constant, and real selected module globals. Nothing here folds
events, calls a provider, imports the full worker, or replaces product logic.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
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

import worker_ratified_owner as adapter
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.notify.draft import assess_and_draft
from packages.spine.route.apply import route_card
from packages.spine.route.resolve import Assignment
from packages.spine.triage.ratify import RATIFICATION_LITERALS

NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
ONTOLOGY = 'synthetic-campus-ontology/v0'
POPULATED = 'ratified-fixture-populated'
EMPTY = 'ratified-fixture-empty'
SEAT = 'ratified-fixture-seat'
_CONFIG = None


def configure(admin_dsn, app_dsn):
    """The future owner supplies its isolated loopback target; no default port."""
    global _CONFIG
    admin, ordinary = urlsplit(admin_dsn), urlsplit(app_dsn)
    for value in (admin, ordinary):
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port is None or value.path != '/postgres' or value.fragment
                or parse_qs(value.query, keep_blank_values=True) != {'connect_timeout': ['3']}):
            raise ValueError('Explicit isolated loopback PostgreSQL DSNs are required.')
    if (admin.port != ordinary.port or admin.username != 'postgres'
            or admin.password != 'test' or ordinary.username != 'spine_app'
            or ordinary.password != 'fictional-worker-ratified'):
        raise ValueError('Separate fictional bootstrap and ordinary application credentials required.')
    _CONFIG = admin_dsn, app_dsn


class QueueJob:
    """One thread owns its real legacy checkout and invokes the actual queue."""
    def __init__(self, app_dsn, tenant):
        self.name = 'ratified-job-' + uuid4().hex
        self.legacy_name = self.name + '-legacy'
        self.output = None
        self.error = None
        self.done = threading.Event()
        def run():
            try:
                draft_dsn = make_conninfo(app_dsn, application_name=self.name,
                    options='-c statement_timeout=15000 -c lock_timeout=12000')
                with psycopg.connect(make_conninfo(app_dsn, application_name=self.legacy_name),
                                      autocommit=True) as conn:
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
                    self.output = adapter._route_ratified(conn, tenant_id=tenant,
                        draft_dsn=draft_dsn, window_at=lambda _now: 'business_hours', now=NOW)
            except BaseException as exc:
                self.error = exc
            finally:
                self.done.set()
        self.thread = threading.Thread(target=run, name=self.name)
        self.thread.start()

    def result(self):
        self.thread.join(18)
        if self.thread.is_alive():
            raise AssertionError('Owned queue thread did not finish within 18 seconds.')
        if self.error is not None:
            raise self.error
        if self.output is None:
            raise AssertionError('Owned queue thread returned no result.')
        return self.output


class WorkerRatifiedOwnerContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError('configure(admin_dsn, app_dsn) is required.')
        cls.admin_dsn, cls.app_dsn = _CONFIG

    def setUp(self):
        self.admin = psycopg.connect(self.admin_dsn, autocommit=True)
        self.observer = psycopg.connect(self.admin_dsn, autocommit=True)
        self.legacy = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(self.admin.close)
        self.addCleanup(self.observer.close)
        self.addCleanup(self.legacy.close)
        self.jobs = []
        self.addCleanup(self._cleanup_jobs)
        self.tenant = str(uuid4())
        self.release = 'ratified-owner-fixture/' + self.tenant
        self.admin.execute(
            'INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
            (self.tenant, 'ratified-owner-fixture-' + self.tenant, 'Fictional Cadwell College'))
        # Privileged bootstrap is separate from every ordinary application call.
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',
                               (self.tenant,))
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            self.admin.execute(
                'INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) '
                "VALUES(%s,'graph','fictional fixture','2026-08-12','atomic ratified-tail fixture')",
                (self.release,))
            self.admin.execute(
                'INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
                'VALUES(%s,%s,%s,%s)', (self.tenant, self.release, ONTOLOGY,
                    Jsonb({'source': 'synthetic fixture', 'ingestion_run': 'ratified-owner'})))
            for node, kind in ((POPULATED, 'space'), (EMPTY, 'space'), (SEAT, 'duty_seat')):
                self.admin.execute(
                    'INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,'
                    'node_type,label,epistemic_class,provenance) '
                    "VALUES(%s,%s,%s,%s,%s,'Fictional Cadwell fixture','asserted_fact',%s)",
                    (self.tenant, self.release, ONTOLOGY, node, kind,
                     Jsonb({'source_document': 'fictional-plan.pdf', 'page': 1})))
            for source in (POPULATED, EMPTY):
                self.admin.execute(
                    'INSERT INTO spine.graph_edges(tenant_id,release_id,ontology_release,edge_type,'
                    'src_node,dst_node,epistemic_class,provenance,attrs) '
                    "VALUES(%s,%s,%s,'route_to',%s,%s,'asserted_fact',%s,%s)",
                    (self.tenant, self.release, ONTOLOGY, source, SEAT,
                     Jsonb({'source_document': 'fictional-plan.pdf', 'page': 1}),
                     Jsonb({'issue_class': 'access.entrance'})))
            for i in range(3):
                self.admin.execute(
                    'INSERT INTO spine.memberships(tenant_id,member_ref,entity_ref,relation,'
                    'valid_from,source,as_of,mirrored_at) '
                    "VALUES(%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                    (self.tenant, 'fictional-ratified-member-' + str(i), POPULATED,
                     NOW-timedelta(days=30), NOW-timedelta(hours=1), NOW))
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(self.legacy.execute(
            'SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user'
        ).fetchone(), ('spine_app', False, False))
        self.assertIs(adapter.tenant_transaction, tenancy.tenant_transaction)
        self.assertIs(adapter.assert_session_tenant, tenancy.assert_session_tenant)
        self.assertIs(adapter.TenantContextError, tenancy.TenantContextError)
        self.assertIs(adapter.enter_security_admission, fence.enter_security_admission)
        self.assertIs(adapter.route_card, route_card)
        self.assertIs(adapter.assess_and_draft, assess_and_draft)
        self.assertIs(adapter.Assignment, Assignment)
        self.assertIs(adapter.RATIFICATION_LITERALS, RATIFICATION_LITERALS)
        self.assertIs(adapter.psycopg, psycopg)

    def _cleanup_jobs(self):
        for job in self.jobs:
            if job.thread.is_alive():
                self.observer.execute(
                    'SELECT pg_cancel_backend(pid) FROM pg_stat_activity '
                    'WHERE application_name=ANY(%s) AND pid<>pg_backend_pid()',
                    ([job.name, job.legacy_name],))
                job.thread.join(18)
            self.assertFalse(job.thread.is_alive(), 'Owned queue thread was not reaped.')

    def _card(self, *, card=None, entity=POPULATED, issue='access.entrance', ratified=True):
        card = card or str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.cards(tenant_id,card_id,base) '
                               "VALUES(%s,%s,'triaged')", (self.tenant, card))
            if ratified:
                seq = self.admin.execute(
                    'SELECT coalesce(max(seq),0)+1 FROM spine.events WHERE tenant_id=%s',
                    (self.tenant,)).fetchone()[0]
                event = str(uuid4())
                # Explicit structural input only. These are NOT canonical
                # folding, chain verification, trusted ratification or TSA bytes.
                raw = ('LOCAL STRUCTURAL RATIFICATION FIXTURE ' + event).encode()
                self.admin.execute(
                    'INSERT INTO spine.events(event_id,tenant_id,seq,card_id,literal,actor_type,'
                    'actor_ref,payload,canonical_bytes,row_hash) '
                    "VALUES(%s,%s,%s,%s,'claim.ratified','human','fictional-ratifier',%s,%s,%s)",
                    (event, self.tenant, seq, card, Jsonb({'issue_class': issue,
                     'entities': [entity], 'urgency': 'routine', 'safety_adjacent': False,
                     'reason': 'Fictional structural ratification fixture'}),
                     raw, hashlib.sha256(raw).digest()))
        return card

    def _queue(self, draft_dsn=None):
        return adapter._route_ratified(self.legacy, tenant_id=self.tenant,
            draft_dsn=draft_dsn or self.app_dsn, window_at=lambda _now: 'business_hours', now=NOW)

    def _state(self, card):
        # Independent committed observation, never the adapter work connection.
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            state = self.observer.execute(
                'SELECT base,resolve,protect FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                (self.tenant, card)).fetchone()
            staged = self.observer.execute(
                'SELECT literal,payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s '
                'ORDER BY staging_seq', (self.tenant, card)).fetchall()
            counts = tuple(self.observer.execute(
                'SELECT count(*) FROM spine.' + table + ' WHERE tenant_id=%s AND card_id=%s',
                (self.tenant, card)).fetchone()[0]
                for table in ('impact_snapshots', 'audiences', 'notices'))
        return state, staged, counts

    def _legacy_context(self):
        return self.legacy.execute("SELECT current_setting('app.tenant_id',true),"
            "current_setting('app.tenant_transaction',true),"
            "current_setting('app.case_source_fence',true)").fetchone()

    def _assert_legacy(self, before):
        self.assertFalse(self.legacy.closed)
        self.assertTrue(self.legacy.autocommit)
        self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self._legacy_context(), before)

    @contextmanager
    def _observe_real_connect(self):
        actual_connect = psycopg.connect
        attempts, opened = [], []
        def observe(*args, **kwargs):
            attempts.append(True)
            conn = actual_connect(*args, **kwargs)
            opened.append(conn)
            self.addCleanup(conn.close)
            return conn
        with patch.object(adapter.psycopg, 'connect', observe):
            yield attempts, opened

    def _assert_success(self, card, result, *, unclaimed=0):
        self.assertEqual(result, {'routed': 1, 'drafted': 1, 'unclaimed': unclaimed, 'failures': []})
        state, staged, counts = self._state(card)
        self.assertEqual(state, ('active', 'owner_assigned', 'impact_assessing'))
        self.assertEqual([x[0] for x in staged], ['route.resolved', 'impact.assessed', 'notice.drafted'])
        self.assertEqual(counts, (1, 1, 1))
        route = staged[0][1]
        self.assertEqual(route['owner_ref'], SEAT)
        self.assertEqual(route['graph_release'], self.release)
        self.assertEqual(route['rule_path'], [[POPULATED, 'route_to', SEAT]])
        self.assertEqual(route['reached'], [POPULATED])
        self.assertEqual(route['unknown_entities'], [])
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            row = self.observer.execute(
                'SELECT s.snapshot_id,s.recipient_count,n.notice_id,n.owner_ref,n.state,n.urgency '
                'FROM spine.impact_snapshots s JOIN spine.notices n '
                'ON n.tenant_id=s.tenant_id AND n.card_id=s.card_id '
                'WHERE s.tenant_id=%s AND s.card_id=%s', (self.tenant, card)).fetchone()
        self.assertEqual(str(row[0]), staged[1][1]['snapshot_id'])
        self.assertEqual(row[1], 3)
        self.assertEqual(str(row[2]), staged[2][1]['notice_id'])
        self.assertEqual(row[3:], (SEAT, 'draft', 'routine'))

    def test_real_assignment_draft_commit_and_unclaimed_queue_exclusion(self):
        unclaimed = self._card(ratified=False)
        card = self._card()
        before = self._legacy_context()
        with self._observe_real_connect() as (attempts, opened):
            result = self._queue()
        self.assertEqual(len(attempts), 1)
        self.assertTrue(opened[0].closed)
        self._assert_legacy(before)
        self._assert_success(card, result, unclaimed=1)
        self.assertEqual(self._state(unclaimed), (('triaged', 'none', 'none'), [], (0, 0, 0)))
        self.assertEqual(self._queue(), {'routed': 0, 'drafted': 0, 'unclaimed': 1, 'failures': []})

    def test_late_and_commit_refusals_roll_back_then_actual_queue_retries(self):
        for suffix, mode, message in (
            ('9001', 'ratified-fixture-late-refusal', 'Fictional ratified-tail late refusal'),
            ('9002', 'ratified-fixture-commit-refusal', 'Fictional ratified-tail commit refusal')):
            with self.subTest(boundary=mode):
                card = self._card(card='00000000-0000-4000-8000-00000000' + suffix)
                before = self._legacy_context()
                with self._observe_real_connect() as (attempts, opened):
                    result = self._queue(make_conninfo(self.app_dsn, application_name=mode))
                self.assertEqual(len(attempts), 1)
                self.assertTrue(opened[0].closed)
                self._assert_legacy(before)
                self.assertEqual((result['routed'], result['drafted'], result['unclaimed']), (0, 0, 0))
                self.assertEqual(len(result['failures']), 1)
                self.assertEqual(result['failures'][0]['card_id'], card)
                self.assertIn('RaiseException: ' + message, result['failures'][0]['error'])
                self.assertEqual(self._state(card), (('triaged', 'none', 'none'), [], (0, 0, 0)))
                self._assert_success(card, self._queue())
                self.assertEqual(self._queue(), {'routed': 0, 'drafted': 0, 'unclaimed': 0, 'failures': []})

    def test_zero_audience_is_committed_completion_without_a_notice(self):
        card = self._card(entity=EMPTY)
        self.assertEqual(self._queue(), {'routed': 1, 'drafted': 0, 'unclaimed': 0, 'failures': []})
        state, staged, counts = self._state(card)
        self.assertEqual(state, ('active', 'owner_assigned', 'impact_assessing'))
        self.assertEqual([x[0] for x in staged], ['route.resolved', 'impact.assessed'])
        self.assertEqual(counts, (1, 0, 0))
        self.assertEqual(staged[1][1]['recipient_count'], 0)
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            row = self.observer.execute('SELECT snapshot_id,recipient_count FROM spine.impact_snapshots '
                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()
        self.assertEqual((str(row[0]), row[1]), (staged[1][1]['snapshot_id'], 0))
        self.assertEqual(self._queue(), {'routed': 0, 'drafted': 0, 'unclaimed': 0, 'failures': []})
        self.assertEqual(self._state(card), (state, staged, counts))

    def test_actual_graph_exception_commits_without_drafting(self):
        card = self._card(issue='condition.pest')
        self.assertEqual(self._queue(), {'routed': 1, 'drafted': 0, 'unclaimed': 0, 'failures': []})
        state, staged, counts = self._state(card)
        self.assertEqual(state, ('routing_exception', 'none', 'none'))
        self.assertEqual([x[0] for x in staged], ['route.exception'])
        self.assertEqual(counts, (0, 0, 0))
        self.assertEqual(staged[0][1]['reason'],
            'no duty seat owns this issue class for any named entity in the release in force')
        self.assertEqual(staged[0][1]['reached'], [POPULATED])
        self.assertEqual(staged[0][1]['partial_path'], [])
        self.assertEqual(staged[0][1]['graph_release'], self.release)
        self.assertEqual(self._queue(), {'routed': 0, 'drafted': 0, 'unclaimed': 0, 'failures': []})

    def _blocked(self, job, blocker):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            rows = self.observer.execute('SELECT pid,query,pg_blocking_pids(pid) '
                'FROM pg_stat_activity WHERE application_name=%s', (job.name,)).fetchall()
            if len(rows) == 1 and blocker in rows[0][2]:
                return rows[0]
            if job.done.is_set():
                self.fail('Queue finished before the required real PostgreSQL blocking observation: '
                          + repr(job.output or job.error))
            time.sleep(.02)
        self.fail('Required real PostgreSQL blocker was not observed within five seconds.')

    def test_concurrent_queue_calls_wait_on_source_and_cas_prevents_duplicate(self):
        card = self._card()
        blocker = psycopg.connect(self.admin_dsn, autocommit=True)
        self.addCleanup(blocker.close)
        with blocker.transaction():
            blocker.execute('LOCK TABLE spine.notices IN ACCESS EXCLUSIVE MODE')
            first = QueueJob(self.app_dsn, self.tenant)
            self.jobs.append(first)
            first_pid, first_query, _ = self._blocked(first, blocker.info.backend_pid)
            self.assertIn('notice', first_query.lower())
            second = QueueJob(self.app_dsn, self.tenant)
            self.jobs.append(second)
            _, second_query, _ = self._blocked(second, first_pid)
            self.assertIn('enter_case_security_admission', second_query)
            # No committed route/staging appears before the first unit commits.
            # Do not query the deliberately locked notices relation here.
            with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
                self.assertEqual(self.observer.execute('SELECT base FROM spine.cards '
                    'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone(), ('triaged',))
                self.assertEqual(self.observer.execute('SELECT count(*) FROM spine.event_staging '
                    'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone(), (0,))
            self.assertFalse(first.done.is_set())
            self.assertFalse(second.done.is_set())
        first_out, second_out = first.result(), second.result()
        self._assert_success(card, first_out)
        self.assertEqual((second_out['routed'], second_out['drafted'], second_out['unclaimed']), (0, 0, 0))
        self.assertEqual(len(second_out['failures']), 1)
        self.assertEqual(second_out['failures'][0]['card_id'], card)
        self.assertIn("'routing_success' expected the card in 'triaged' and found 'active'",
                      second_out['failures'][0]['error'])
        self.assertEqual(self._state(card)[2], (1, 1, 1))

    def test_missing_dsn_refuses_before_even_the_queue_read(self):
        # A closed input makes an accidental upstream query observably wrong;
        # the missing-configuration refusal must occur before touching it.
        card = self._card()
        self.legacy.close()
        calls = []
        for value in (None, '', ' \t ', False):
            with self.subTest(value=value):
                with self._observe_real_connect() as (attempts, opened):
                    with self.assertRaisesRegex(ValueError,
                            '^Drafting requires its explicitly configured database connection\\.$'):
                        adapter._route_ratified(self.legacy, tenant_id=self.tenant,
                            draft_dsn=value, now=NOW, window_at=lambda now: calls.append(now))
                self.assertEqual(attempts, [])
                self.assertEqual(opened, [])
        self.assertEqual(calls, [])
        self.assertEqual(self._state(card), (('triaged', 'none', 'none'), [], (0, 0, 0)))
