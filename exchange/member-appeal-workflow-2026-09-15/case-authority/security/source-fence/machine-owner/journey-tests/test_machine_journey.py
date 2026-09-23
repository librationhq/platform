"""Six real-PostgreSQL journeys through full selected worker/walk/pipeline.

Only the model-call seam is scripted fiction. A future reviewed runner binds
actual complete modules and this configuration; this file starts no service.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import sys
import threading
import time
import unittest
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb

import appeal_security_fence as fence
from packages.spine import tenancy, walk, worker
from packages.spine.store import anchor, fold
from packages.spine.understand import client, contracts, pipeline, prompts, provider, router
from packages.spine.understand.health_store import DbProviderHealth

NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
ONTOLOGY = 'synthetic-campus-ontology/v0'
POPULATED, EMPTY, SEAT = 'machine-journey-populated', 'machine-journey-empty', 'machine-journey-seat'
MODEL = ('fictional-scripted-model', 'fixture-v1')
COMPLETED = 'understand.pipeline_completed'
DISPATCHED = ('u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8')
_CONFIG = None


def configure(admin_dsn, app_dsn):
    global _CONFIG
    admin, ordinary = urlsplit(admin_dsn), urlsplit(app_dsn)
    for value in (admin, ordinary):
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port is None or value.path != '/postgres' or value.fragment
                or parse_qs(value.query, keep_blank_values=True) != {'connect_timeout': ['3']}):
            raise ValueError('Explicit isolated loopback PostgreSQL DSNs are required.')
    if (admin.port != ordinary.port or admin.username != 'postgres' or admin.password != 'test'
            or ordinary.username != 'spine_app' or ordinary.password != 'fictional-machine-journey'):
        raise ValueError('Separate fictional bootstrap and ordinary credentials required.')
    _CONFIG = admin_dsn, app_dsn


def bounded(dsn, name):
    return make_conninfo(dsn, application_name=name,
                        options='-c statement_timeout=12000 -c lock_timeout=10000')


class ScriptedCall:
    """The explicit fictional provider seam; real parsing/persistence follows."""
    def __init__(self, release, *, not_campus=False, await_landing=None):
        self.release, self.not_campus, self.await_landing = release, not_campus, await_landing
        self.calls, self.threads, self.seen_prompts = [], [], []
        self.lock = threading.Lock()
        self.cancel = threading.Event()
        self.landing_seen = False

    def __call__(self, step, prompt, on_progress):
        with self.lock:
            self.calls.append(step)
            self.threads.append(threading.current_thread())
            self.seen_prompts.append(prompt)
        if step not in DISPATCHED:
            raise AssertionError('A structurally skipped or unknown step reached the scripted seam.')
        on_progress()
        if step == 'u1' and self.await_landing is not None:
            deadline = time.monotonic() + 12
            while not self.cancel.is_set():
                on_progress()
                if self.await_landing():
                    self.landing_seen = True
                    break
                if time.monotonic() >= deadline:
                    raise AssertionError('Real card landing was not observed within the fixture deadline.')
                self.cancel.wait(.05)
            if self.cancel.is_set():
                raise AssertionError('Scripted continuation was cancelled during fixture cleanup.')
        base = {'rationale': 'Fictional entrance report.', 'confidence': .99}
        response = {
            'u1': {**base, 'campus_relevant': not self.not_campus,
                   'emergency_like': False, 'person_implicating': False},
            'u2': {**base, 'leaf': 'access.entrance'},
            'u3': {**base, 'graph_release_ref': self.release, 'candidates': [
                {'entity_ref': POPULATED, 'rank': 1, 'score': .99},
                {'entity_ref': EMPTY, 'rank': 2, 'score': .1}]},
            'u4': {**base, 'urgency': 'routine', 'safety_adjacent': True,
                   'person_implicating': False},
            'u6': {**base}, 'u7': {**base, 'issue_description': 'The fictional entrance is obstructed.'},
            'u8': {**base, 'affected_entities': [POPULATED]},
        }[step]
        # These counts/identity are scripted, never vendor measurements.
        return client.CallResult(response, 42, 17, MODEL[0])


class MachineJourneyContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError('configure(admin_dsn,app_dsn) is required.')
        cls.admin_dsn, cls.app_dsn = _CONFIG

    def setUp(self):
        self.admin = psycopg.connect(bounded(self.admin_dsn, 'machine-journey-bootstrap'), autocommit=True)
        self.observer = psycopg.connect(bounded(self.admin_dsn, 'machine-journey-observer'), autocommit=True)
        self.legacy = psycopg.connect(bounded(self.app_dsn, 'machine-journey-legacy'), autocommit=True)
        for conn in (self.admin, self.observer, self.legacy):
            self.addCleanup(conn.close)
        self.scripts = []
        self.addCleanup(self._join_scripts)
        self.tenant = str(uuid4())
        self.release = 'machine-journey-fixture/' + self.tenant
        self.health_key = 'fictional-machine-journey/' + self.tenant
        self.admin.execute('INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) '
            'VALUES(%s,%s,%s,true)', (self.tenant, 'machine-journey-fixture-' + self.tenant,
                                     'Fictional Cadwell College'))
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute('INSERT INTO spine.case_security_fences(tenant_id) VALUES(%s)', (self.tenant,))
            fence.enter_security_admission(self.admin, tenant_id=self.tenant)
            self.admin.execute('INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) '
                "VALUES(%s,'graph','fictional fixture',%s,'machine journey fixture')",
                (self.release, NOW-timedelta(days=1)))
            self.admin.execute('INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
                'VALUES(%s,%s,%s,%s)', (self.tenant, self.release, ONTOLOGY,
                    Jsonb({'source': 'synthetic fixture', 'ingestion_run': 'machine-journey'})))
            for node, kind in ((POPULATED, 'space'), (EMPTY, 'space'), (SEAT, 'duty_seat')):
                self.admin.execute('INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,'
                    'node_type,label,epistemic_class,provenance) '
                    "VALUES(%s,%s,%s,%s,%s,'Fictional Cadwell fixture','asserted_fact',%s)",
                    (self.tenant, self.release, ONTOLOGY, node, kind,
                     Jsonb({'source_document': 'fictional-plan.pdf', 'page': 1})))
            for source in (POPULATED, EMPTY):
                self.admin.execute('INSERT INTO spine.graph_edges(tenant_id,release_id,ontology_release,edge_type,'
                    'src_node,dst_node,epistemic_class,provenance,attrs) '
                    "VALUES(%s,%s,%s,'route_to',%s,%s,'asserted_fact',%s,%s)",
                    (self.tenant, self.release, ONTOLOGY, source, SEAT,
                     Jsonb({'source_document': 'fictional-plan.pdf', 'page': 1}),
                     Jsonb({'issue_class': 'access.entrance'})))
            for i in range(3):
                self.admin.execute('INSERT INTO spine.memberships(tenant_id,member_ref,entity_ref,relation,'
                    'valid_from,source,as_of,mirrored_at) '
                    "VALUES(%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                    (self.tenant, 'fictional-machine-journey-member-' + str(i), POPULATED,
                     NOW-timedelta(days=30), NOW-timedelta(hours=1), NOW))
        self.legacy.execute("SELECT set_config('app.tenant_id',%s,false)", (self.tenant,))
        self.assertEqual(self.legacy.execute('SELECT current_user,rolsuper,rolbypassrls '
            'FROM pg_roles WHERE rolname=current_user').fetchone(), ('spine_app', False, False))
        self.assertIs(worker.understand_route_and_draft, walk.understand_route_and_draft)
        self.assertIs(walk.run_pipeline, pipeline.run_pipeline)
        self.assertIs(worker._advance_to_triaged, walk._advance_to_triaged)
        self.assertIs(worker.DbProviderHealth, DbProviderHealth)
        self.assertIs(pipeline.record_step.__globals__['CLAIM_TYPES'], contracts.CLAIM_TYPES)
        self.budgets = dict(pipeline.BUDGETS)
        self.breaker = dict(pipeline.BREAKER)

    def _join_scripts(self):
        for script in self.scripts:
            script.cancel.set()
            for thread in script.threads:
                thread.join(3)
                self.assertFalse(thread.is_alive(), 'Owned scripted provider thread remained alive.')

    def _card(self, card=None, created_at=NOW):
        card = card or str(uuid4())
        with tenancy.tenant_transaction(self.admin, tenant_id=self.tenant):
            fence.enter_source_write(self.admin, tenant_id=self.tenant)
            self.admin.execute("INSERT INTO spine.cards(tenant_id,card_id,base,created_at) VALUES(%s,%s,'received',%s)",
                               (self.tenant, card, created_at))
            report = self.admin.execute('INSERT INTO spine.reports(tenant_id,card_id,source_channel,'
                'verification_tier,content_text,provenance,intake_priority) '
                "VALUES(%s,%s,'operator_console','operator',%s,%s,'normal') RETURNING report_id",
                (self.tenant, card, 'The fictional entrance is obstructed.',
                 Jsonb({'source': 'fictional machine journey fixture'}))).fetchone()[0]
        return card, 'report:' + str(report)

    def _state(self, card):
        with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
            state = self.observer.execute('SELECT base,resolve,protect FROM spine.cards '
                'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()
            staged = self.observer.execute('SELECT staging_id,literal,payload FROM spine.event_staging '
                'WHERE tenant_id=%s AND card_id=%s ORDER BY staging_seq', (self.tenant, card)).fetchall()
            runs = self.observer.execute('SELECT run_id,step,output,input_refs,source_refs,tokens_in,tokens_out,'
                'tokens_estimated,model_id,model_served FROM spine.ai_runs WHERE tenant_id=%s AND card_id=%s '
                'ORDER BY step', (self.tenant, card)).fetchall()
            counts = tuple(self.observer.execute('SELECT count(*) FROM spine.' + table +
                ' WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone()[0]
                for table in ('events', 'impact_snapshots', 'audiences', 'notices', 'approvals'))
        return state, staged, runs, counts

    @contextmanager
    def _observe_returns(self):
        """Observe actual returns/identity; no callable or result is replaced."""
        records = {'pipeline': [], 'walk': [], 'forbidden': [],
                   'tail_exceptions': [], 'recovery_exceptions': []}
        watched = {pipeline.run_pipeline.__code__: 'pipeline', walk.understand_route_and_draft.__code__: 'walk'}
        forbidden = {fn.__code__: fn.__qualname__ for fn in (worker.beat, worker.main, worker.run_forever, worker._seal,
            worker.assemble_understanding, fold.fold_staging, anchor.checkpoint_card, anchor.checkpoint_tenant,
            router.build_call, provider.make_anthropic_call, provider.make_openai_compat_call, client.stream_call)}
        previous, thread_previous = sys.getprofile(), threading.getprofile()
        previous_trace = sys.gettrace()
        self.assertIsNone(previous)
        self.assertIsNone(thread_previous)
        self.assertIsNone(previous_trace)
        def observe(frame, event, value):
            if event == 'call' and frame.f_code in forbidden:
                records['forbidden'].append(forbidden[frame.f_code])
                raise AssertionError('Unselected workflow entered: ' + forbidden[frame.f_code])
            if event == 'return' and frame.f_code in watched and isinstance(value, dict):
                claims = value.get('claims')
                records[watched[frame.f_code]].append((value, claims,
                    {k: c.model_dump(mode='json') for k, c in claims.items()} if claims is not None else None,
                    dict(claims) if claims is not None else None))
        def observe_exception(frame, event, value):
            # Observe this actual owner frame only; never replace its call,
            # exception or result. Fictional fault text stays in this test.
            owners = {walk._finish_machine_tail_owned.__code__: 'tail_exceptions',
                      worker._recover_sealed_strand_owned.__code__: 'recovery_exceptions'}
            if frame.f_code not in owners:
                return None
            if event == 'exception' and isinstance(value[1], psycopg.Error):
                records[owners[frame.f_code]].append(value[1])
            return observe_exception
        sys.setprofile(observe)
        threading.setprofile(observe)
        sys.settrace(observe_exception)
        try:
            yield records
        finally:
            sys.setprofile(previous)
            threading.setprofile(thread_previous)
            sys.settrace(previous_trace)

    def _invoke(self, script, *, dsn=None, prompt_builder=None):
        if script not in self.scripts:
            self.scripts.append(script)
        health = DbProviderHealth(lambda: psycopg.connect(
            bounded(self.app_dsn, 'machine-journey-health'), autocommit=True), provider=self.health_key)
        understanding = worker.Understanding(call=script, prompts_for=prompt_builder or prompts.prompts_for,
            model_for=lambda step: MODEL, taxonomy_release='issue-taxonomy/v0',
            window_at=lambda now: 'business_hours', health=health, provider=None)
        with self._observe_returns() as observed:
            result = worker._understand(self.legacy, tenant_id=self.tenant,
                understanding=understanding, now=NOW,
                draft_dsn=dsn or bounded(self.app_dsn, 'machine-journey-owner'))
        self.assertFalse(observed['forbidden'])
        self.assertEqual(pipeline.BUDGETS, self.budgets)
        self.assertEqual(pipeline.BREAKER, self.breaker)
        self.assertFalse(self.legacy.closed)
        self.assertTrue(self.legacy.autocommit)
        self.assertEqual(self.legacy.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(self.legacy.execute("SELECT current_setting('app.tenant_id')").fetchone(), (self.tenant,))
        return result, observed

    def _claims_preserved(self, observed):
        self.assertEqual(len(observed['pipeline']), 1)
        self.assertEqual(len(observed['walk']), 1)
        passed, claims, before, identities = observed['pipeline'][0]
        walked, returned, after, _ = observed['walk'][0]
        self.assertIs(claims, passed['claims'])
        self.assertIs(returned, claims, 'The public walk did not retain the actual current pipeline claims.')
        self.assertIs(walked['claims'], claims)
        self.assertEqual(before, after)
        for step, claim in identities.items():
            self.assertIs(returned[step], claim)
            self.assertEqual(claim.model_dump(mode='json'), before[step])
        return walked

    def _assert_steps(self, state, script, report_ref, expected=DISPATCHED):
        self.assertCountEqual(script.calls, expected)
        self.assertTrue(all(isinstance(p, prompts.Prompt) for p in script.seen_prompts))
        self.assertTrue(all('The fictional entrance is obstructed.' in p.user for p in script.seen_prompts))
        self.assertEqual([r[1] for r in state[2]], sorted([*expected, *(['u5'] if len(expected) == 7 else [])]))
        for _, step, output, inputs, sources, tin, tout, estimated, model_id, served in state[2]:
            self.assertIn(report_ref, inputs)
            self.assertEqual(sources, [report_ref])
            self.assertEqual(model_id, MODEL[0])
            if step == 'u5':
                self.assertEqual(output['cause'], 'not_dispatched')
                self.assertEqual(output['failure_kind'], 'no_recall_producer')
                self.assertEqual((tin, tout, served), (None, None, None))
            else:
                self.assertFalse(output.get('abstained', False))
                self.assertEqual((tin, tout, estimated, served), (42, 17, False, MODEL[0]))
        health = self.admin.execute('SELECT outcomes,opened_at,probing FROM spine.provider_health WHERE provider=%s',
                                    (self.health_key,)).fetchone()
        self.assertIsNotNone(health)
        self.assertTrue(health[0])
        self.assertTrue(all(row[0] is True for row in health[0]))
        self.assertEqual(health[1:], (None, False))

    def test_confident_journey_preserves_claims_drafts_once_and_counts_after_commit(self):
        card, report = self._card()
        script = ScriptedCall(self.release)
        result, observed = self._invoke(script)
        self.assertEqual(result, dict(understood=1, recovered=0, drafted=1, to_a_human=0, failures=[]))
        walked = self._claims_preserved(observed)
        state = self._state(card)
        self._assert_steps(state, script, report)
        self.assertEqual(state[0], ('active', 'owner_assigned', 'impact_assessing'))
        self.assertEqual(state[3], (0, 1, 1, 1, 0))
        literals = [s[1] for s in state[1]]
        self.assertEqual(literals.count(COMPLETED), 1)
        self.assertEqual(literals[-3:], ['route.resolved', 'impact.assessed', 'notice.drafted'])
        self.assertFalse(walked['landed'])
        self.assertEqual(walked['entities'], [POPULATED])
        self.assertEqual(walked['outcome'].owner_ref, SEAT)
        self.assertEqual(walked['draft']['recipient_count'], 3)
        notice = self.admin.execute('SELECT state,approval_id,owner_ref,urgency,safety_adjacent FROM spine.notices '
            'WHERE tenant_id=%s AND notice_id=%s', (self.tenant, walked['draft']['notice_id'])).fetchone()
        self.assertEqual(notice, ('draft', None, SEAT, 'routine', True))
        again, observed = self._invoke(script)
        self.assertEqual(again, dict(understood=0, recovered=0, drafted=0, to_a_human=0, failures=[]))
        self.assertEqual(observed['pipeline'], [])
        self.assertEqual(observed['walk'], [])
        self.assertEqual(self._state(card), state)
        self.assertCountEqual(script.calls, DISPATCHED)

    def test_not_campus_journey_keeps_the_card_for_a_human(self):
        card, report = self._card()
        script = ScriptedCall(self.release, not_campus=True)
        result, observed = self._invoke(script)
        self.assertEqual(result, dict(understood=1, recovered=0, drafted=0, to_a_human=1, failures=[]))
        walked = self._claims_preserved(observed)
        self.assertEqual(walked['route'], 'triage_review')
        self.assertIsNone(walked['draft'])
        self.assertIsNone(walked['outcome'])
        state = self._state(card)
        self._assert_steps(state, script, report, expected=('u1',))
        self.assertEqual(state[0], ('triage_review', 'none', 'none'))
        self.assertEqual(state[3], (0, 0, 0, 0, 0))
        terminal = [s for s in state[1] if s[1] == COMPLETED]
        self.assertEqual(len(terminal), 1)
        self.assertTrue(terminal[0][2]['needs_operator'])
        self.assertTrue(terminal[0][2]['gated_at_u1'])

    def test_slow_confident_journey_keeps_the_actual_sticky_human_landing(self):
        card, report = self._card()
        def landed():
            with tenancy.tenant_transaction(self.observer, tenant_id=self.tenant):
                return self.observer.execute("SELECT c.base='triage_review' AND EXISTS(SELECT 1 "
                    'FROM spine.event_staging s WHERE s.tenant_id=c.tenant_id AND s.card_id=c.card_id '
                    "AND s.literal='understand.card_landed') FROM spine.cards c WHERE tenant_id=%s AND card_id=%s",
                    (self.tenant, card)).fetchone()[0]
        script = ScriptedCall(self.release, await_landing=landed)
        result, observed = self._invoke(script)
        self.assertTrue(script.landing_seen)
        self.assertEqual(result, dict(understood=1, recovered=0, drafted=0, to_a_human=0, failures=[]))
        walked = self._claims_preserved(observed)
        self.assertEqual(walked['route'], 'continue')
        self.assertTrue(walked['landed'])
        self.assertIsNone(walked['draft'])
        self.assertIsNone(walked['outcome'])
        state = self._state(card)
        self._assert_steps(state, script, report)
        self.assertEqual(state[0], ('triage_review', 'none', 'none'))
        self.assertEqual(state[3], (0, 0, 0, 0, 0))
        literals = [s[1] for s in state[1]]
        self.assertEqual(literals.count('understand.card_landed'), 1)
        self.assertEqual(literals.count(COMPLETED), 1)
        self.assertLess(literals.index('understand.card_landed'), literals.index(COMPLETED))
        self.assertFalse(next(s[2] for s in state[1] if s[1] == COMPLETED)['needs_operator'])

    def test_tail_faults_keep_real_completion_and_recovery_never_replays_or_drafts(self):
        for suffix, mode, message in (
            ('9401', 'machine-journey-fixture-late-refusal', 'Fictional machine-journey late refusal'),
            ('9402', 'machine-journey-fixture-commit-refusal', 'Fictional machine-journey commit refusal')):
            with self.subTest(boundary=mode):
                card, report = self._card('00000000-0000-4000-8000-00000000' + suffix)
                script = ScriptedCall(self.release)
                result, observed = self._invoke(script, dsn=bounded(self.app_dsn, mode))
                self.assertEqual({k:v for k,v in result.items() if k != 'failures'},
                                 dict(understood=0, recovered=0, drafted=0, to_a_human=0))
                self.assertEqual(len(result['failures']), 1)
                self.assertEqual(result['failures'][0]['card_id'], card)
                self.assertEqual(result['failures'][0]['error'], 'understand: RaiseException')
                self.assertNotIn(message, repr(result))
                self.assertTrue(any(isinstance(exc, psycopg.errors.RaiseException)
                    and message in str(exc) for exc in observed['tail_exceptions']),
                    'The exact actual fictional tail fault was not observed.')
                self.assertEqual(len(observed['pipeline']), 1)
                self.assertEqual(observed['walk'], [])
                before = self._state(card)
                self._assert_steps(before, script, report)
                self.assertEqual(before[0], ('understanding', 'none', 'none'))
                self.assertEqual(before[3], (0, 0, 0, 0, 0))
                self.assertEqual(sum(s[1] == COMPLETED for s in before[1]), 1)
                self.assertFalse(any(s[1] in ('route.resolved','impact.assessed','notice.drafted') for s in before[1]))
                recovered, observed = self._invoke(script)
                self.assertEqual(recovered, dict(understood=0, recovered=1, drafted=0, to_a_human=0, failures=[]))
                self.assertEqual(observed['pipeline'], [])
                self.assertEqual(observed['walk'], [])
                self.assertEqual(self._state(card), (('triaged','none','none'), *before[1:]))
                self.assertCountEqual(script.calls, DISPATCHED)

    def test_prompt_failure_diagnostics_omit_content_and_next_card_still_completes(self):
        failed_card, _ = self._card(created_at=NOW)
        healthy_card, report = self._card(created_at=NOW+timedelta(seconds=1))
        sentinel = 'FICTIONAL-SENSITIVE-PROMPT-CONTENT'
        built_for = []
        def fail_one_prompt(conn, card_id, step, claims, **kwargs):
            built_for.append(card_id)
            if card_id == failed_card:
                raise ValueError(sentinel)
            return prompts.prompts_for(conn, card_id, step, claims, **kwargs)
        script = ScriptedCall(self.release)
        result, observed = self._invoke(script, prompt_builder=fail_one_prompt)
        self.assertEqual(result, dict(understood=1, recovered=0, drafted=1, to_a_human=0,
            failures=[{'card_id': failed_card, 'error': 'understand: ValueError'}]))
        self.assertNotIn(sentinel, repr(result))
        self.assertEqual(built_for[0], failed_card)
        self.assertTrue(all(card == healthy_card for card in built_for[1:]))
        walked = self._claims_preserved(observed)
        self.assertIsNotNone(walked['draft']['notice_id'])
        failed = self._state(failed_card)
        self.assertEqual(failed[0], ('triage_review', 'none', 'none'))
        self.assertEqual(failed[2], [])
        self.assertEqual(failed[3], (0, 0, 0, 0, 0))
        terminal = [row for row in failed[1] if row[1] == 'understand.pipeline_degraded']
        self.assertEqual(len(terminal), 1)
        self.assertEqual(terminal[0][2]['build_failed'], 'ValueError')
        self.assertNotIn(sentinel, repr(failed))
        healthy = self._state(healthy_card)
        self._assert_steps(healthy, script, report)
        self.assertEqual(healthy[0], ('active', 'owner_assigned', 'impact_assessing'))
        self.assertEqual(healthy[3], (0, 1, 1, 1, 0))

    def test_recovery_commit_refusal_omits_content_without_claiming_recovery(self):
        card, report = self._card('00000000-0000-4000-8000-000000009403')
        script = ScriptedCall(self.release)
        failed, observed = self._invoke(script,
            dsn=bounded(self.app_dsn, 'machine-journey-fixture-recovery-setup'))
        self.assertEqual(failed['failures'], [{'card_id': card, 'error': 'understand: RaiseException'}])
        self.assertTrue(any(isinstance(exc, psycopg.errors.RaiseException)
            and 'Fictional machine-journey late refusal' in str(exc) for exc in observed['tail_exceptions']))
        before = self._state(card)
        self._assert_steps(before, script, report)
        self.assertEqual(before[0], ('understanding','none','none'))
        self.assertEqual(before[3], (0,0,0,0,0))
        self.assertEqual(sum(s[1] == COMPLETED for s in before[1]), 1)
        failed, observed = self._invoke(script,
            dsn=bounded(self.app_dsn, 'machine-journey-fixture-recovery-refusal'))
        self.assertEqual(failed, dict(understood=0, recovered=0, drafted=0, to_a_human=0,
            failures=[{'card_id': card, 'error': 'recover: RaiseException'}]))
        message = 'Fictional machine-journey recovery commit refusal'
        self.assertTrue(any(isinstance(exc, psycopg.errors.RaiseException)
            and message in str(exc) for exc in observed['recovery_exceptions']))
        self.assertNotIn(message, repr(failed))
        self.assertEqual(observed['pipeline'], [])
        self.assertEqual(observed['walk'], [])
        self.assertEqual(self._state(card), before)
        recovered, observed = self._invoke(script)
        self.assertEqual(recovered, dict(understood=0, recovered=1, drafted=0, to_a_human=0, failures=[]))
        self.assertEqual(observed['pipeline'], [])
        self.assertEqual(observed['walk'], [])
        self.assertEqual(self._state(card), (('triaged','none','none'), *before[1:]))
        self.assertCountEqual(script.calls, DISPATCHED)
