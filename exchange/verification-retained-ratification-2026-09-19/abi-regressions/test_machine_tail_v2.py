"""Five existing deterministic-tail regressions with actual recorded U2 setup.

Whole selected walk/worker/runs modules. Actual parser/record_step establishes
fixture provenance before the tail; completion remains an explicitly structural
fixture, not evidence of a full model pass. No provider/fold/checkpoint runs.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb

from packages.spine import walk as adapter
from packages.spine import worker as recovery
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.understand import runs as real_runs
from packages.spine.notify.draft import assess_and_draft
from packages.spine.route.apply import route_card
from packages.spine.route.resolve import Assignment, RoutingException
from packages.spine.statespec import model

NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
ONTOLOGY = 'synthetic-campus-ontology/v0'
POPULATED = 'machine-tail-populated'
EMPTY = 'machine-tail-empty'
SEAT = 'machine-tail-seat'
COMPLETED = 'understand.pipeline_completed'
_CONFIG = None


def configure(admin_dsn, app_dsn):
    """Explicit isolated loopback connections are supplied by the future owner."""
    global _CONFIG
    admin, ordinary = urlsplit(admin_dsn), urlsplit(app_dsn)
    for value in (admin, ordinary):
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port is None or value.path != '/postgres' or value.fragment
                or parse_qs(value.query, keep_blank_values=True) != {'connect_timeout': ['3']}):
            raise ValueError('Explicit isolated loopback PostgreSQL DSNs are required.')
    if (admin.port != ordinary.port or admin.username != 'postgres'
            or admin.password != 'test' or ordinary.username != 'spine_app'
            or ordinary.password != 'fictional-machine-tail'):
        raise ValueError('Separate fictional bootstrap and ordinary application credentials required.')
    _CONFIG = admin_dsn, app_dsn


def fictional_claims(*, top=POPULATED, issue='access.entrance'):
    """Only attributes consumed by the helper; NOT validated model claims."""
    other = EMPTY if top == POPULATED else POPULATED
    return {'u2': SimpleNamespace(leaf=issue),
        'u3': SimpleNamespace(candidates=[SimpleNamespace(rank=2, entity_ref=other),
                                        SimpleNamespace(rank=1, entity_ref=top)]),
        'u4': SimpleNamespace(urgency='routine', safety_adjacent=True)}


class TailJob:
    """One real legacy connection and one actual helper-owned connection."""
    def __init__(self, app_dsn, tenant, card, u2_run_id):
        self.name = 'machine-tail-job-' + uuid4().hex
        self.legacy_name = self.name + '-legacy'
        self.output = None
        self.error = None
        self.done = threading.Event()
        def run():
            try:
                work_dsn = make_conninfo(app_dsn, application_name=self.name,
                    options='-c statement_timeout=15000 -c lock_timeout=12000')
                with psycopg.connect(make_conninfo(app_dsn, application_name=self.legacy_name),
                                     autocommit=True) as conn:
                    conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
                    self.output = adapter._finish_machine_tail_owned(conn, tenant_id=tenant,
                        card_id=card, claims=fictional_claims(), u2_run_id=u2_run_id, persistence_dsn=work_dsn,
                        calendar_window='business_hours', now=NOW)
            except BaseException as exc:
                self.error = exc
            finally:
                self.done.set()
        self.thread = threading.Thread(target=run, name=self.name)
        self.thread.start()

    def result(self):
        self.thread.join(18)
        if self.thread.is_alive():
            raise AssertionError('Owned tail thread did not finish within 18 seconds.')
        if self.error is not None:
            raise self.error
        if self.output is None:
            raise AssertionError('Owned tail thread returned no result.')
        return self.output


class MachineTailContracts(unittest.TestCase):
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
        self.run_refs = {}
        self.addCleanup(self._cleanup_jobs)
        self.tenant = str(uuid4())
        self.release = 'machine-tail-fixture/' + self.tenant
        self.admin.execute(
            'INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,%s,true)',
            (self.tenant, 'machine-tail-fixture-' + self.tenant, 'Fictional Cadwell College'))
        # Privileged bootstrap is separate from every ordinary application call.
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)',
                               (self.tenant,))
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            self.admin.execute(
                'INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) '
                "VALUES(%s,'graph','fictional fixture',%s,'atomic machine-tail fixture')",
                (self.release, NOW-timedelta(days=1)))
            self.admin.execute(
                'INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
                'VALUES(%s,%s,%s,%s)', (self.tenant, self.release, ONTOLOGY,
                    Jsonb({'source': 'synthetic fixture', 'ingestion_run': 'machine-tail'})))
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
                    (self.tenant, 'fictional-machine-tail-member-' + str(i), POPULATED,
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
        self.assertIs(adapter.psycopg, psycopg)
        self.assertIs(adapter.Base, model.Base)
        self.assertIs(adapter.CardState, model.CardState)
        self.assertIs(adapter.actions, model.actions)
        self.assertIs(recovery.psycopg, psycopg)
        self.assertIs(recovery.tenant_transaction, tenancy.tenant_transaction)
        self.assertIs(recovery.assert_session_tenant, tenancy.assert_session_tenant)
        self.assertIs(recovery.TenantContextError, tenancy.TenantContextError)
        self.assertIs(recovery.enter_source_write, fence.enter_source_write)
        self.assertIs(recovery._advance_to_triaged, adapter._advance_to_triaged)

    def _cleanup_jobs(self):
        for job in self.jobs:
            if job.thread.is_alive():
                self.observer.execute(
                    'SELECT pg_cancel_backend(pid) FROM pg_stat_activity '
                    'WHERE application_name=ANY(%s) AND pid<>pg_backend_pid()',
                    ([job.name, job.legacy_name],))
                job.thread.join(18)
            self.assertFalse(job.thread.is_alive(), 'Owned tail thread was not reaped.')

    def _card(self, card=None, *, issue='access.entrance'):
        card = card or str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.cards(tenant_id,card_id,base) '
                               "VALUES(%s,%s,'understanding')", (self.tenant, card))
        # Keep the SESSION-scoped legacy connection untouched. The ordinary
        # source owner needs a fresh checkout and closes before tail observation.
        with psycopg.connect(self.app_dsn, autocommit=True) as source_conn:
            with tenancy.tenant_transaction(source_conn, tenant_id=self.tenant):
                run_id, claim = real_runs.record_step(source_conn, tenant_id=self.tenant,
                    card_id=card, step='u2', model_id='fictional-tail-model',
                    model_version='fixture-v1', prompt='Fictional tail classification.',
                    input_refs=['card:' + card], source_refs=['card:' + card],
                    response={'leaf': issue, 'confidence': .99, 'rationale': 'Fictional class.'},
                    leaves={issue: True})
                self.assertIsInstance(claim, real_runs.CLAIM_TYPES['u2'])
                self.assertEqual(claim.leaf, issue)
        self.assertTrue(source_conn.closed)
        self.run_refs[card] = run_id
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            # Completion is still a structural fixture, committed after the
            # actual U2 source. It establishes no complete model/provider pass.
            self.admin.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                "VALUES(%s,%s,'understand.pipeline_completed',%s)",
                (self.tenant, card, Jsonb({'steps_degraded': [], 'gated_at_u1': False,
                    'needs_operator': False,
                    '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}})))
        return card

    def _tail(self, card, claims=None, dsn=None):
        return adapter._finish_machine_tail_owned(self.legacy, tenant_id=self.tenant,
            card_id=card, claims=claims or fictional_claims(), u2_run_id=self.run_refs[card],
            persistence_dsn=dsn or self.app_dsn, calendar_window='business_hours', now=NOW)

    def _state(self, card):
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            state = self.observer.execute('SELECT base,resolve,protect FROM spine.cards '
                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()
            staged = self.observer.execute('SELECT staging_id,literal,payload FROM spine.event_staging '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq', (self.tenant, card)).fetchall()
            counts = tuple(self.observer.execute('SELECT count(*) FROM spine.' + table +
                ' WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()[0]
                for table in ('ai_runs', 'events', 'impact_snapshots', 'audiences', 'notices'))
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

    def _assert_success(self, card, result, original_source):
        self.assertEqual(set(result), {'route', 'landed', 'issue_class', 'entities',
                                      'urgency', 'safety_adjacent', 'outcome', 'draft'})
        self.assertEqual((result['route'], result['landed'], result['issue_class'],
            result['entities'], result['urgency'], result['safety_adjacent']),
            ('continue', False, 'access.entrance', [POPULATED], 'routine', True))
        self.assertIsInstance(result['outcome'], Assignment)
        self.assertEqual(result['outcome'].owner_ref, SEAT)
        state, staged, counts = self._state(card)
        self.assertEqual(state, ('active', 'owner_assigned', 'impact_assessing'))
        self.assertEqual(staged[:2], original_source)
        self.assertEqual([x[1] for x in staged],
                         ['understand.step_completed', COMPLETED, 'route.resolved', 'impact.assessed', 'notice.drafted'])
        self.assertEqual(counts, (1, 0, 1, 1, 1))
        route = staged[2][2]
        self.assertEqual((route['leaf'], route['leaf_source'], route['u2_run_id']),
                         ('access.entrance', 'machine', self.run_refs[card]))
        self.assertEqual(original_source[0][2]['ai_run_id'], self.run_refs[card])
        self.assertEqual(route['owner_ref'], SEAT)
        self.assertEqual(route['graph_release'], self.release)
        self.assertEqual(route['rule_path'], [[POPULATED, 'route_to', SEAT]])
        self.assertEqual(route['reached'], [POPULATED])
        self.assertEqual(route['unknown_entities'], [])
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            row = self.observer.execute(
                'SELECT s.snapshot_id,s.recipient_count,n.notice_id,n.owner_ref,n.state,'
                'n.urgency,n.safety_adjacent FROM spine.impact_snapshots s JOIN spine.notices n '
                'ON n.tenant_id=s.tenant_id AND n.card_id=s.card_id '
                'WHERE s.tenant_id=%s AND s.card_id=%s', (self.tenant, card)).fetchone()
        self.assertEqual((str(row[0]), row[1], str(row[2])),
                         (staged[3][2]['snapshot_id'], 3, staged[4][2]['notice_id']))
        self.assertEqual(row[3:], (SEAT, 'draft', 'routine', True))
        self.assertEqual(result['draft'], {'snapshot_id': str(row[0]), 'notice_id': str(row[2]),
                                         'recipient_count': 3, 'margin_expanded': False})

    def test_populated_assignment_commits_complete_tail_on_fresh_connection(self):
        card = self._card()
        original = self._state(card)[1]
        before = self._legacy_context()
        with self._observe_real_connect() as (attempts, opened):
            result = self._tail(card)
        self.assertEqual(len(attempts), 1)
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0].closed)
        self._assert_legacy(before)
        self._assert_success(card, result, original)

    def test_zero_recipients_commits_assessment_without_notice_or_lower_candidate(self):
        card = self._card()
        original = self._state(card)[1]
        result = self._tail(card, fictional_claims(top=EMPTY))
        self.assertIsInstance(result['outcome'], Assignment)
        self.assertEqual(result['entities'], [EMPTY])
        self.assertEqual(result['draft']['recipient_count'], 0)
        self.assertIsNone(result['draft']['notice_id'])
        self.assertFalse(result['draft']['margin_expanded'])
        state, staged, counts = self._state(card)
        self.assertEqual(state, ('active', 'owner_assigned', 'impact_assessing'))
        self.assertEqual(staged[:2], original)
        self.assertEqual([x[1] for x in staged], ['understand.step_completed', COMPLETED, 'route.resolved', 'impact.assessed'])
        self.assertEqual(counts, (1, 0, 1, 0, 0))
        self.assertEqual(staged[2][2]['reached'], [EMPTY])
        self.assertEqual(staged[2][2]['u2_run_id'], self.run_refs[card])
        self.assertEqual(staged[2][2]['leaf_source'], 'machine')
        self.assertEqual(staged[3][2]['recipient_count'], 0)
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            row = self.observer.execute('SELECT snapshot_id,recipient_count FROM spine.impact_snapshots '
                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()
        self.assertEqual((str(row[0]), row[1]), (result['draft']['snapshot_id'], 0))
        self.assertEqual(str(row[0]), staged[3][2]['snapshot_id'])

    def test_graph_exception_commits_routing_exception_without_assessment(self):
        card = self._card(issue='condition.pest')
        original = self._state(card)[1]
        result = self._tail(card, fictional_claims(issue='condition.pest'))
        self.assertIsInstance(result['outcome'], RoutingException)
        self.assertIsNone(result['draft'])
        state, staged, counts = self._state(card)
        self.assertEqual(state, ('routing_exception', 'none', 'none'))
        self.assertEqual(staged[:2], original)
        self.assertEqual([x[1] for x in staged], ['understand.step_completed', COMPLETED, 'route.exception'])
        self.assertEqual(counts, (1, 0, 0, 0, 0))
        self.assertEqual(staged[2][2]['reason'],
            'no duty seat owns this issue class for any named entity in the release in force')
        self.assertEqual(staged[2][2]['reached'], [POPULATED])
        self.assertEqual(staged[2][2]['graph_release'], self.release)

    def test_late_sql_and_commit_faults_preserve_completion_then_only_recover_to_triaged(self):
        for suffix, mode, message in (
            ('9401', 'machine-tail-fixture-late-refusal', 'Fictional machine-tail late refusal'),
            ('9402', 'machine-tail-fixture-commit-refusal', 'Fictional machine-tail commit refusal')):
            with self.subTest(boundary=mode):
                card = self._card('00000000-0000-4000-8000-00000000' + suffix)
                original = self._state(card)
                self.assertEqual(original[0], ('understanding', 'none', 'none'))
                self.assertEqual(original[2], (1, 0, 0, 0, 0))
                before = self._legacy_context()
                with self._observe_real_connect() as (attempts, opened):
                    with self.assertRaisesRegex(psycopg.errors.RaiseException, message):
                        self._tail(card, dsn=make_conninfo(self.app_dsn, application_name=mode))
                self.assertEqual(len(attempts), 1)
                self.assertEqual(len(opened), 1)
                self.assertTrue(opened[0].closed)
                self._assert_legacy(before)
                self.assertEqual(self._state(card), original)
                # The actual existing recovery intentionally does ONLY the
                # advance: unclaimed triaged waits for human responsibility.
                with self._observe_real_connect() as (attempts, opened):
                    recovered = recovery._recover_sealed_strand_owned(self.legacy,
                        draft_dsn=self.app_dsn, tenant_id=self.tenant, card_id=card)
                self.assertIs(recovered, True)
                self.assertEqual(len(attempts), 1)
                self.assertTrue(opened[0].closed)
                self._assert_legacy(before)
                self.assertEqual(self._state(card),
                    (('triaged', 'none', 'none'), original[1], original[2]))
                # No additional AI row, folded human ratification, route,
                # assessment or draft was created. Waiting-clock execution or actual contact is not tested.

    def _blocked(self, job, blocker):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            rows = self.observer.execute('SELECT pid,query,pg_blocking_pids(pid) '
                'FROM pg_stat_activity WHERE application_name=%s', (job.name,)).fetchall()
            if len(rows) == 1 and blocker in rows[0][2]:
                return rows[0]
            if job.done.is_set():
                self.fail('Tail finished before required real PostgreSQL blocking observation: '
                          + repr(job.output or job.error))
            time.sleep(.02)
        self.fail('Required real PostgreSQL blocker was not observed within five seconds.')

    def test_concurrent_tail_waits_source_x_before_advance_and_duplicate_loses_cas(self):
        card = self._card()
        original = self._state(card)[1]
        blocker = psycopg.connect(self.admin_dsn, autocommit=True)
        self.addCleanup(blocker.close)
        with blocker.transaction():
            blocker.execute('LOCK TABLE spine.notices IN ACCESS EXCLUSIVE MODE')
            first = TailJob(self.app_dsn, self.tenant, card, self.run_refs[card])
            self.jobs.append(first)
            first_pid, query, _ = self._blocked(first, blocker.info.backend_pid)
            self.assertIn('notice', query.lower())
            second = TailJob(self.app_dsn, self.tenant, card, self.run_refs[card])
            self.jobs.append(second)
            _, query, _ = self._blocked(second, first_pid)
            self.assertIn('enter_case_security_admission', query)
            # A distinct connection observes no partial advance or route. Do
            # not read the deliberately locked notices relation while waiting.
            with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
                self.assertEqual(self.observer.execute('SELECT base FROM spine.cards '
                    'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone(),
                    ('understanding',))
                rows = self.observer.execute('SELECT staging_id,literal,payload FROM spine.event_staging '
                    'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq',
                    (self.tenant, card)).fetchall()
                self.assertEqual(rows, original)
            self.assertFalse(first.done.is_set())
            self.assertFalse(second.done.is_set())
        result = first.result()
        with self.assertRaisesRegex(ValueError,
                "pipeline_complete expected the card in 'understanding' and found 'active'"):
            second.result()
        self._assert_success(card, result, original)
