"""Actual PostgreSQL capture and pure rendering; fictional input, no provider.

Prepared only. Direct report rows exercise source mechanics, not member intake,
receipt issuance, security assessment, retained pass publication or admission.
"""
from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timezone
import json
import sys
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb
import appeal_security_fence as fence
from packages.spine import tenancy
from packages.spine.understand import prompts, runs, taxonomy

_CONFIG = None
NOW = datetime(2026, 9, 19, tzinfo=timezone.utc)
METHODS = (
    'test_all_eight_renderings_equal_legacy_and_exact_report_refs',
    'test_report_edits_additions_and_moves_do_not_change_frozen_rounds',
    'test_graph_and_taxonomy_additions_do_not_change_frozen_rounds',
    'test_actual_step_and_card_progress_do_not_invalidate_input_versions',
    'test_immutable_typed_capture_requires_real_owner_and_complete_sources',
    'test_missing_legacy_witness_and_shredded_ancestor_refuse',
    'test_finite_inventory_and_taxonomy_bounds_refuse_without_truncation',
    'test_capture_waits_for_actual_source_writer_then_reads_committed_input',
    'test_taxonomy_unavailability_is_typed_for_actual_capture',
    'test_total_source_budget_counts_report_and_dek_witnesses_together',
)


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-pass-capture')):
        value = urlparse(dsn)
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9868 or value.path != '/postgres' or value.fragment
                or value.username != user or value.password != password
                or parse_qsl(value.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the exact fictional loopback 9868 fixture.')
    _CONFIG = admin_dsn, app_dsn


class PassInputContracts(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError('Use the separately reviewed finite database launcher.')
        self.admin_dsn, self.app_dsn = _CONFIG
        self.source_dsn = make_conninfo(self.app_dsn, user='capture_fixture_source',
                                       password='fictional-capture-source')
        self.jobs = []
        for name, dsn in (('admin', self.admin_dsn), ('observer', self.admin_dsn),
                          ('app', self.app_dsn), ('source', self.source_dsn)):
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.addCleanup(self.cleanup_jobs)
        for conn, role in ((self.app, 'spine_app'), (self.source, 'capture_fixture_source')):
            self.assertEqual(conn.execute('SELECT current_user,rolsuper,rolbypassrls,rolcreatedb,'
                'rolcreaterole,rolreplication FROM pg_roles WHERE rolname=current_user').fetchone(),
                (role, False, False, False, False, False))
            self.assertEqual(conn.execute('SELECT count(*) FROM pg_roles WHERE '
                '(rolsuper OR rolbypassrls) AND pg_has_role(current_user,oid,\'MEMBER\')').fetchone(), (0,))
            for table in ('cards', 'reports', 'case_security_source_versions', 'dek_registry'):
                self.assertEqual(conn.execute('SELECT relrowsecurity,relforcerowsecurity,'
                    'pg_has_role(current_user,relowner,\'MEMBER\') FROM pg_class '
                    'WHERE oid=%s::regclass', ('spine.'+table,)).fetchone(), (True, True, False))
        self.tenant, self.card = uuid4(), uuid4()
        with tenancy.tenant_transaction(self.admin, tenant_id=str(self.tenant)):
            self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
                "VALUES(%s,%s,'Fictional captured-input campus',true)",
                (self.tenant, 'capture-'+str(self.tenant)))
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)', (self.tenant,))
        self.owned(self.app, lambda c: c.execute('INSERT INTO spine.cards(card_id,tenant_id) '
            'VALUES(%s,%s)', (self.card, self.tenant)))
        self.taxonomy = 'fictional-capture-taxonomy-'+str(self.tenant)
        self.graph = 'fictional-capture-graph-'+str(self.tenant)
        self.owned(self.source, self.seed_releases)
        self.assertIs(prompts.assert_tenant_transaction, tenancy.assert_tenant_transaction)
        self.assertIs(prompts.enter_security_admission, fence.enter_security_admission)
        self.assertIs(prompts.load_release, taxonomy.load_release)

    @staticmethod
    def connect(dsn):
        return psycopg.connect(make_conninfo(dsn, connect_timeout=3,
            options='-c statement_timeout=14000 -c lock_timeout=11000'), autocommit=True)

    def owned(self, conn, operation, *, tenant=None):
        with tenancy.tenant_transaction(conn, tenant_id=str(tenant or self.tenant)):
            return operation(conn)

    def seed_releases(self, c):
        fence.enter_source_write(c, tenant_id=self.tenant)
        for release, kind in ((self.taxonomy, 'taxonomy'), (self.graph, 'ontology')):
            c.execute('INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at) '
                "VALUES(%s,%s,'fictional-capture-fixture','2026-09-19')", (release, kind))
        c.execute('INSERT INTO spine.taxonomy_leaves(release_id,leaf,family,routing) VALUES '
            "(%s,'access.route','access',true),(%s,'unknown','unknown',false)",
            (self.taxonomy, self.taxonomy))
        c.execute('INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
            "VALUES(%s,%s,'synthetic-campus-ontology/v0',%s)",
            (self.tenant, self.graph, Jsonb({'fixture': 'fictional-capture'})))
        self.node(c, 'fictional-space', 'space', 'Fictional capture hall')
        self.node(c, 'fictional-duty', 'duty_seat', 'Fictional excluded duty')

    def node(self, c, identity, kind, label):
        c.execute('INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,'
            'node_type,label,epistemic_class,provenance,method_model,confidence,expiry) '
            "VALUES(%s,%s,'synthetic-campus-ontology/v0',%s,%s,%s,'asserted_fact',%s,"
            "'fictional-fixture',0.5,'2030-01-01 00:00:00+00')",
            (self.tenant, self.graph, identity, kind, label, Jsonb({'fixture': 'fictional-capture'})))

    def report(self, words, *, card=None, report=None):
        report = report or uuid4()
        self.owned(self.app, lambda c: c.execute('INSERT INTO spine.reports(report_id,tenant_id,'
            'card_id,source_channel,verification_tier,intake_priority,content_text,received_at,provenance) '
            "VALUES(%s,%s,%s,'member_web','unverified','normal',%s,%s,%s)",
            (report, self.tenant, card or self.card, words, NOW, Jsonb({'fixture': 'fictional-capture'}))))
        return report

    def capture(self, *, conn=None, tenant=None, card=None):
        tenant = tenant or self.tenant
        return self.owned(conn or self.app, lambda c: prompts.capture_pass_inputs(c,
            tenant_id=tenant, card_id=card or self.card, taxonomy_release=self.taxonomy), tenant=tenant)

    def render_without_reads(self, captured, claims=None):
        forbidden = {psycopg.Connection.execute.__code__, psycopg.Cursor.execute.__code__,
                     prompts.capture_pass_inputs.__code__, prompts._reports.__code__,
                     prompts.campus_list.__code__, prompts.graph_release_in_force.__code__,
                     taxonomy.load_release.__code__}
        prior, calls = sys.getprofile(), []
        def observe(frame, event, arg):
            if prior is not None:
                prior(frame, event, arg)
            if event == 'call' and frame.f_code in forbidden:
                calls.append(frame.f_code.co_name)
                raise AssertionError('Captured rendering attempted a live input read.')
        sys.setprofile(observe)
        try:
            result = {s: prompts.prompts_from_capture(captured, s, claims or {}) for s in METHODS_STEPS}
            self.assertIs(sys.getprofile(), observe)
        finally:
            sys.setprofile(prior)
        self.assertEqual(calls, [])
        return result

    def test_all_eight_renderings_equal_legacy_and_exact_report_refs(self):
        b, a = UUID('72000000-0000-4000-8000-000000000002'), UUID('72000000-0000-4000-8000-000000000001')
        self.report('Fictional second report sentence.', report=b)
        self.report('Fictional first report sentence.', report=a)
        captured = self.capture()
        self.assertEqual(captured.source_refs, (runs.report_ref(a), runs.report_ref(b)))
        self.assertEqual(tuple(r.report_id for r in captured.reports), (a, b))
        self.assertEqual(captured.graph_nodes, (('fictional-space', 'Fictional capture hall'),))
        claim = runs.parse_response('u1', dict(rationale='Fictional input only', confidence=.5,
            campus_relevant=True, emergency_like=False, category_hint=None, person_implicating=True))
        prior_claims = {'u1': claim}  # Parsing/formatting fixture, never a security conclusion.
        with tenancy.tenant_transaction(self.app, tenant_id=str(self.tenant)):
            legacy = {s: prompts.prompts_for(self.app, str(self.card), s, prior_claims,
                taxonomy_release=self.taxonomy, graph_release=self.graph) for s in METHODS_STEPS}
        with self.connect(self.app_dsn) as capture_conn:
            second = self.capture(conn=capture_conn)
        self.assertTrue(capture_conn.closed)
        actual = self.render_without_reads(second, prior_claims)
        self.assertEqual(actual, legacy)
        for value in actual.values():
            self.assertEqual(value.user.count('REPORT\n  received:'), 2)
            self.assertLess(value.user.index('Fictional first report sentence.'),
                            value.user.index('Fictional second report sentence.'))
        self.assertEqual(captured.receipt_links, ())

    def test_report_edits_additions_and_moves_do_not_change_frozen_rounds(self):
        report = self.report('Fictional original content.')
        original = self.capture()
        before = self.render_without_reads(original)
        other = uuid4()
        def edit(c):
            fence.enter_source_write(c, tenant_id=self.tenant)
            c.execute('INSERT INTO spine.cards(card_id,tenant_id) VALUES(%s,%s)', (other, self.tenant))
            c.execute("UPDATE spine.reports SET content_text='Fictional changed content.',card_id=%s "
                      'WHERE tenant_id=%s AND report_id=%s', (other, self.tenant, report))
        self.owned(self.app, edit)
        added = self.report('Fictional later additional report.')
        self.assertEqual(self.render_without_reads(original), before)
        current = self.capture()
        self.assertEqual(current.source_refs, (runs.report_ref(added),))
        moved = self.capture(card=other)
        self.assertEqual(moved.source_refs, (runs.report_ref(report),))
        self.assertEqual(moved.reports[0].origin_card_id, self.card)
        self.assertEqual(set(moved.report_ancestry), {(report, self.card), (report, other)})
        self.assertGreater(moved.source_versions[0].revision, original.source_versions[0].revision)
        self.assertEqual(original.reports[0].content_text, 'Fictional original content.')

    def test_graph_and_taxonomy_additions_do_not_change_frozen_rounds(self):
        self.report('Fictional release input.')
        captured = self.capture()
        before = self.render_without_reads(captured)
        def add(c):
            fence.enter_source_write(c, tenant_id=self.tenant)
            self.node(c, 'fictional-new-space', 'space', 'Fictional later hall')
            c.execute('INSERT INTO spine.taxonomy_leaves(release_id,leaf,family,routing) '
                      "VALUES(%s,'access.entrance','access',true)", (self.taxonomy,))
        self.owned(self.source, add)
        current = self.capture()
        self.assertEqual(self.render_without_reads(captured), before)
        self.assertNotEqual(current.graph_nodes, captured.graph_nodes)
        self.assertNotEqual(current.taxonomy_leaves, captured.taxonomy_leaves)
        after = self.render_without_reads(current)
        for step in ('u2', 'u3', 'u8'):
            self.assertNotEqual(before[step], after[step])

    def test_actual_step_and_card_progress_do_not_invalidate_input_versions(self):
        self.report('Fictional recorded pass input.')
        captured = self.capture()
        def progress(c):
            fence.enter_source_write(c, tenant_id=self.tenant)
            c.execute("UPDATE spine.cards SET base='understanding' WHERE tenant_id=%s AND card_id=%s",
                      (self.tenant, self.card))
            return runs.record_step(c, tenant_id=str(self.tenant), card_id=str(self.card), step='u1',
                model_id='fictional-model', model_version='fictional-v0',
                prompt=prompts.prompts_from_capture(captured, 'u1', {}),
                input_refs=list(captured.source_refs), source_refs=list(captured.source_refs),
                response={'abstained': True, 'cause': 'low_confidence', 'detail': 'Fictional decline'})
        run_id, output = self.owned(self.app, progress)
        self.assertTrue(output.abstained)
        def read(c):
            row = c.execute('SELECT source_refs FROM spine.ai_runs WHERE tenant_id=%s AND run_id=%s',
                            (self.tenant, run_id)).fetchone()
            versions = c.execute('SELECT source_kind,source_id,revision FROM spine.case_security_source_versions '
                "WHERE tenant_id=%s AND source_kind IN ('card','ai_run') ORDER BY source_kind,source_id",
                (self.tenant,)).fetchall()
            return row, versions
        row, versions = self.owned(self.app, read)
        self.assertEqual(row, (list(captured.source_refs),))
        self.assertIn(('card', self.card, 2), versions)
        self.assertIn(('ai_run', UUID(run_id), 1), versions)
        again = self.capture()
        self.assertEqual(again.source_versions, captured.source_versions)
        self.assertEqual(again.reports, captured.reports)
        self.assertEqual(again.report_ancestry, captured.report_ancestry)
        self.assertTrue(all(v.source_kind not in ('card', 'ai_run') for v in again.source_versions))

    def test_immutable_typed_capture_requires_real_owner_and_complete_sources(self):
        with self.assertRaises(tenancy.TenantContextError):
            prompts.capture_pass_inputs(self.app, tenant_id=self.tenant, card_id=self.card,
                                       taxonomy_release=self.taxonomy)
        with self.assertRaises(prompts.PassInputsUnavailable):
            self.capture()  # A real card with no reports is incomplete, not an empty safe input.
        self.report('Fictional protected captured words.')
        captured = self.capture()
        self.assertNotIn('Fictional protected', repr(captured))
        self.assertNotIn('Fictional protected', repr(captured.reports[0]))
        with self.assertRaises(FrozenInstanceError):
            captured.reports = ()
        with self.assertRaises(FrozenInstanceError):
            captured.reports[0].content_text = 'changed'
        invalid = ({'tenant_id': str(self.tenant)}, {'reports': list(captured.reports)},
            {'source_versions': ()}, {'report_ancestry': ()}, {'taxonomy_leaves': (('unknown', 0),)})
        for changes in invalid:
            with self.subTest(changes=tuple(changes)), self.assertRaises(prompts.PassInputsUnavailable):
                replace(captured, **changes)
        with self.assertRaises(prompts.PassInputsUnavailable):
            replace(captured.reports[0], origin_card_id=None)
        with tenancy.tenant_transaction(self.app, tenant_id=str(self.tenant)):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            with self.assertRaises(fence.SourceFenceModeError):
                prompts.capture_pass_inputs(self.app, tenant_id=self.tenant, card_id=self.card,
                                           taxonomy_release=self.taxonomy)
        self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)

    def test_missing_legacy_witness_and_shredded_ancestor_refuse(self):
        legacy_tenant = UUID('71000000-0000-4000-8000-000000000001')
        legacy_card = UUID('71000000-0000-4000-8000-000000000003')
        legacy_report = UUID('71000000-0000-4000-8000-000000000004')
        with tenancy.tenant_transaction(self.app, tenant_id=str(legacy_tenant)):
            self.assertEqual(self.app.execute('SELECT origin_card_id,intake_receipt_id FROM spine.reports '
                'WHERE tenant_id=%s AND report_id=%s', (legacy_tenant, legacy_report)).fetchone(),
                (legacy_card, None))
            self.assertEqual(self.app.execute('SELECT count(*) FROM spine.case_security_source_versions '
                'WHERE tenant_id=%s', (legacy_tenant,)).fetchone(), (0,))
            with self.assertRaises(prompts.PassInputsUnavailable):
                prompts.capture_pass_inputs(self.app, tenant_id=legacy_tenant, card_id=legacy_card,
                                           taxonomy_release=self.taxonomy)
        self.report('Fictional data with an associated DEK.')
        dek = uuid4()
        self.owned(self.app, lambda c: c.execute('INSERT INTO spine.dek_registry(dek_id,tenant_id,'
            'card_id,person_ref,data_class,wrapped_dek,salt_commitment) '
            "VALUES(%s,%s,%s,'fictional-person-ref','fictional-capture',%s,%s)",
            (dek, self.tenant, self.card, b'fictional-wrapped-key', b'fictional-salt')))
        captured = self.capture()
        self.assertEqual(tuple(d.dek_id for d in captured.ancestor_deks), (dek,))
        self.assertIn(('dek', dek, 1), tuple((v.source_kind,v.source_id,v.revision)
                                         for v in captured.source_versions))
        self.owned(self.app, lambda c: c.execute('UPDATE spine.dek_registry SET shredded_at=%s '
            'WHERE tenant_id=%s AND dek_id=%s', (NOW, self.tenant, dek)))
        with self.assertRaises(prompts.PassInputsUnavailable):
            self.capture()
        self.assertEqual(captured.ancestor_deks[0].shredded_at, None)
        # Earlier bytes are historical input, never permission to keep using them.

    def test_finite_inventory_and_taxonomy_bounds_refuse_without_truncation(self):
        self.report('Fictional finite input.')
        with tenancy.tenant_transaction(self.app, tenant_id=str(self.tenant)):
            self.assertEqual(taxonomy.load_release(self.app, self.taxonomy),
                             taxonomy.load_release(self.app, self.taxonomy, max_leaves=2))
            with self.assertRaises(ValueError):
                taxonomy.load_release(self.app, self.taxonomy, max_leaves=1)
            for invalid in (0, -1, True, '2', 2.0):
                with self.subTest(bound=invalid), self.assertRaises(ValueError):
                    taxonomy.load_release(self.app, self.taxonomy, max_leaves=invalid)
        self.owned(self.app, lambda c: c.execute('INSERT INTO spine.reports(tenant_id,card_id,'
            'source_channel,verification_tier,intake_priority,content_text,provenance) '
            "SELECT %s,%s,'member_web','unverified','normal','Fictional bounded report',"
            "'{\"fixture\":\"capture-bounds\"}'::jsonb FROM generate_series(1,%s)",
            (self.tenant, self.card, prompts.MAX_CAPTURE_SOURCES)))
        with self.assertRaises(prompts.PassInputsUnavailable):
            self.capture()
        self.assertEqual(self.owned(self.app, lambda c: c.execute('SELECT count(*) FROM spine.reports '
            'WHERE tenant_id=%s AND card_id=%s', (self.tenant, self.card)).fetchone()), (513,))

    def cleanup_jobs(self):
        alive = []
        for job in self.jobs:
            job['thread'].join(timeout=1)
            if job['thread'].is_alive() and job.get('conn') is not None:
                try:
                    job['conn'].cancel()
                except psycopg.Error:
                    pass
                job['thread'].join(timeout=3)
            if job['thread'].is_alive():
                alive.append(job.get('pid'))
        self.assertEqual(alive, [], 'Capture thread survived cancellation.')

    def test_capture_waits_for_actual_source_writer_then_reads_committed_input(self):
        report = self.report('Fictional pre-wait input.')
        before = self.capture()
        job = {'ready': threading.Event(), 'done': threading.Event()}
        def run():
            try:
                with self.connect(self.app_dsn) as c:
                    job.update(conn=c, pid=c.info.backend_pid)
                    job['ready'].set()
                    job['result'] = self.capture(conn=c)
            except BaseException as exc:
                job['error'] = exc
            finally:
                job['ready'].set()
                job['done'].set()
        with tenancy.tenant_transaction(self.app, tenant_id=str(self.tenant)):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            self.app.execute("UPDATE spine.reports SET content_text='Fictional committed after wait.' "
                'WHERE tenant_id=%s AND report_id=%s', (self.tenant, report))
            job['thread'] = threading.Thread(target=run, name='fictional-pass-capture', daemon=False)
            self.jobs.append(job)
            job['thread'].start()
            self.assertTrue(job['ready'].wait(timeout=3))
            self.assertIn('pid', job, repr(job.get('error')))
            until, observed = time.monotonic()+4, False
            while time.monotonic() < until:
                row = self.observer.execute('SELECT pg_blocking_pids(pid),wait_event_type,query '
                    'FROM pg_stat_activity WHERE pid=%s', (job['pid'],)).fetchone()
                if row and self.app.info.backend_pid in row[0] and row[1] == 'Lock':
                    self.assertTrue(row[2].startswith('SELECT spine.enter_case_security_admission('))
                    print('CAPTURE_OBSERVATION '+json.dumps(dict(kind='source-writer-wait',
                        waiting_pid=job['pid'], owner_pid=self.app.info.backend_pid, blockers=row[0])), flush=True)
                    observed = True
                    break
                self.assertFalse(job['done'].is_set(), repr(job.get('error')))
                time.sleep(.02)  # Actual PostgreSQL blockers, not elapsed time, establish order.
            self.assertTrue(observed, 'Expected source-fence wait was not observed.')
        self.assertTrue(job['done'].wait(timeout=5))
        job['thread'].join(timeout=1)
        self.assertFalse(job['thread'].is_alive())
        if job.get('error') is not None:
            raise job['error']
        self.assertEqual(job['result'].reports[0].content_text, 'Fictional committed after wait.')
        self.assertGreater(job['result'].source_versions[0].revision, before.source_versions[0].revision)


    def test_taxonomy_unavailability_is_typed_for_actual_capture(self):
        self.report('Fictional taxonomy error typing input.')
        missing = 'fictional-absent-taxonomy-'+str(self.tenant)
        empty = 'fictional-empty-taxonomy-'+str(self.tenant)
        overflow = 'fictional-overflow-taxonomy-'+str(self.tenant)
        def seed(c):
            for release in (empty, overflow):
                c.execute('INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at) '
                    "VALUES(%s,'taxonomy','fictional-capture-fixture','2026-09-19')", (release,))
            c.execute('INSERT INTO spine.taxonomy_leaves(release_id,leaf,family,routing) '
                "SELECT %s,'access.fictional_'||i::text,'access',true "
                'FROM generate_series(1,%s) AS g(i)',
                (overflow, prompts.MAX_CAPTURE_TAXONOMY_LEAVES+1))
        self.owned(self.source, seed)
        for kind, release in (('missing', missing), ('wrong_kind', self.graph),
                              ('empty', empty), ('overflow', overflow)):
            with self.subTest(kind=kind):
                with tenancy.tenant_transaction(self.app, tenant_id=str(self.tenant)):
                    with self.assertRaises(prompts.PassInputsUnavailable) as caught:
                        prompts.capture_pass_inputs(self.app, tenant_id=self.tenant,
                            card_id=self.card, taxonomy_release=release)
                    self.assertEqual(str(caught.exception), 'Understanding pass inputs are unavailable.')
                    self.assertIsNone(caught.exception.__cause__)
                    self.assertTrue(caught.exception.__suppress_context__)
                    self.assertEqual(self.app.execute('SELECT 1').fetchone(), (1,))
                self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(len(self.capture().reports), 1)

    def test_total_source_budget_counts_report_and_dek_witnesses_together(self):
        report = self.report('Fictional cumulative input budget.')
        def deks(c, first, last):
            c.execute('INSERT INTO spine.dek_registry(tenant_id,card_id,person_ref,data_class,'
                'wrapped_dek,salt_commitment) '
                "SELECT %s,%s,'fictional-budget-ref-'||i::text,'fictional-capture',%s,%s "
                'FROM generate_series(%s::integer,%s::integer) AS g(i)',
                (self.tenant, self.card, b'fictional-wrapped-key', b'fictional-salt', first, last))
        self.owned(self.app, lambda c: deks(c, 1, prompts.MAX_CAPTURE_SOURCES-1))
        boundary = self.capture()
        self.assertEqual(boundary.source_refs, (runs.report_ref(report),))
        self.assertEqual(len(boundary.ancestor_deks), 511)
        self.assertEqual(len(boundary.source_versions), 512)
        self.assertEqual(sum(v.source_kind=='report' for v in boundary.source_versions), 1)
        self.assertEqual(sum(v.source_kind=='dek' for v in boundary.source_versions), 511)
        self.owned(self.app, lambda c: deks(c, prompts.MAX_CAPTURE_SOURCES, prompts.MAX_CAPTURE_SOURCES))
        with self.assertRaises(prompts.PassInputsUnavailable):
            self.capture()
        self.assertEqual(self.owned(self.app, lambda c: c.execute('SELECT count(*) '
            'FROM spine.case_security_source_versions WHERE tenant_id=%s '
            "AND source_kind IN ('report','receipt','dek')", (self.tenant,)).fetchone()), (513,))
        self.assertEqual(len(boundary.source_versions), 512)


METHODS_STEPS = ('u1', 'u2', 'u3', 'u4', 'u5', 'u6', 'u7', 'u8')


def load_tests(loader, tests, pattern):
    actual = tuple(name for name in vars(PassInputContracts) if name.startswith('test_'))
    if actual != METHODS:
        raise RuntimeError('The finite capture method inventory differs.')
    return unittest.TestSuite(PassInputContracts(name) for name in METHODS)
