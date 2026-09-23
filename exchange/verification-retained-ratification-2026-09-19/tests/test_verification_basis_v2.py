"""Fictional real-PostgreSQL source/publication/verification regressions.

Reuses bound fixture helpers, actual publisher and full pipeline. The inherited
nine human tests and six machine tests are not selected. No import-time work.
"""
from contextlib import contextmanager
from datetime import timedelta
from functools import partial
import json
import sys
import threading
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb
import ratification_fixture_v3 as human_fixture
import machine_journey_fixture as machine_fixture
import appeal_security_fence as fence
from packages.spine import tenancy, verification, walk, worker
from packages.spine.route import apply
from packages.spine.route.resolve import Assignment
from packages.spine.store import anchor, fold
from packages.spine.triage import ratify as producer
from packages.spine.understand import client, pipeline, prompts, provider, router, runs
from packages.spine.understand.health_store import DbProviderHealth

NOW = human_fixture.NOW
ENTITY = human_fixture.ENTITY
ACTOR = 'fictional-verification-keeper'
LEAF = 'access.entrance'
FLOOR_LEAF = 'condition.security_hardware'
REASON = 'effect_requires_instrumented_or_regulated_test'
EVIDENCE = 'Fictional instrumented check and institution-side witness record.'
OVERRIDE = 'Fictional people could not safely be contacted; recorded for scrutiny.'
FAULT = 'FICTIONAL_VERIFICATION_COMMIT_FAULT'
_CONFIG = None
METHODS = (
    'test_real_machine_pipeline_routes_its_actual_u2_and_verifies_after_publication',
    'test_published_human_wins_over_machine_and_survives_raw_erasure',
    'test_newest_published_human_wins_despite_reversed_raw_times',
    'test_pending_quarantined_and_erased_sources_block_all_fallback',
    'test_invalid_latest_published_human_never_exposes_older_or_machine_choice',
    'test_metadata_only_refusals_do_not_read_payload_and_positive_control_does',
    'test_coverage_owner_tenant_and_source_mode_boundaries_refuse_without_writes',
    'test_legacy_raw_manual_missing_and_mismatched_machine_bases_refuse',
    'test_actual_route_rejects_foreign_wrong_step_and_mismatched_run_refs_atomically',
    'test_source_writer_first_waits_then_new_pending_history_refuses',
    'test_admission_first_blocks_later_source_writer_until_commit',
    'test_waited_coverage_invalidation_refuses_without_fetching_a_basis',
    'test_late_real_commit_fault_rolls_back_both_words_and_retry_seals_once',
    'test_class_reasons_names_evidence_and_override_rules_remain_binding',
)


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user, password in ((admin_dsn, 'postgres', 'test'),
            (app_dsn, 'spine_app', 'fictional-integrated-ratification')):
        value = urlparse(dsn)
        if (value.scheme != 'postgresql' or value.hostname != '127.0.0.1'
                or value.port != 9860 or value.path != '/postgres' or value.fragment
                or value.username != user or value.password != password
                or parse_qsl(value.query, keep_blank_values=True) != [('connect_timeout', '3')]):
            raise ValueError('Use only the exact fictional loopback 9860 credentials.')
    _CONFIG = admin_dsn, app_dsn
    # Test-only reuse of already reviewed fixture configuration, not product state.
    human_fixture._CONFIG = _CONFIG


class FictionalCall(machine_fixture.ScriptedCall):
    """Reuse the signed-off fictional responses with this fixture's graph IDs."""
    def __call__(self, step, prompt, on_progress):
        result = super().__call__(step, prompt, on_progress)
        output = dict(result.output)
        if step == 'u3':
            output['candidates'] = [{'entity_ref': ENTITY, 'rank': 1, 'score': .99}]
        elif step == 'u8':
            output['affected_entities'] = [ENTITY]
        return result._replace(output=output)


class VerificationBasisContracts(human_fixture.RatificationIntegrationContracts):
    def setUp(self):
        if _CONFIG is None or human_fixture._CONFIG != _CONFIG:
            raise RuntimeError('Use the separately reviewed finite launcher.')
        super().setUp()
        self.scripts = []
        self.addCleanup(self.join_scripts)
        self.pipeline_results = []
        self.assertIs(walk.run_pipeline, pipeline.run_pipeline)
        self.assertIs(pipeline.record_step, runs.record_step)
        self.assertIs(verification.enter_security_admission, fence.enter_security_admission)

    def join_scripts(self):
        for script in self.scripts:
            script.cancel.set()
            for thread in script.threads:
                thread.join(3)
                self.assertFalse(thread.is_alive(), 'A fictional provider thread survived cleanup.')

    @contextmanager
    def execution_scope(self):
        forbidden = {fn.__code__ for fn in (worker.beat, worker.main, worker.run_forever,
            worker._dispatch, worker._seal, worker.assemble_understanding,
            anchor.checkpoint_card, anchor.checkpoint_tenant, router.build_call,
            provider.make_anthropic_call, provider.make_openai_compat_call, client.stream_call)}
        previous, threads = sys.getprofile(), threading.getprofile()
        self.assertIsNone(previous); self.assertIsNone(threads)
        refused = []
        def observe(frame, event, result):
            if event == 'call' and frame.f_code in forbidden:
                refused.append(frame.f_code.co_name)
                raise AssertionError('Outside selected verification scope: '+frame.f_code.co_name)
            if event == 'return' and frame.f_code is pipeline.run_pipeline.__code__:
                self.pipeline_results.append(result)
        sys.setprofile(observe); threading.setprofile(observe)
        try:
            yield
        finally:
            sys.setprofile(previous); threading.setprofile(threads)
            self.assertEqual(refused, [])

    def fold_actual(self):
        with self.execution_scope():
            result = fold.fold_staging(self.legacy, tenant_id=self.tenant)
        self.assertEqual(result['quarantined'], 0)
        return result

    def human_claim(self, card, *, leaf=LEAF, actor=ACTOR):
        def write(c):
            producer.ratify(c, tenant_id=self.tenant, card_id=card,
                issue_class=leaf, entity_ref=ENTITY, urgency='routine',
                safety_adjacent=False, actor_ref=actor, reason='Fictional human classification.')
            return c.execute('SELECT staging_id::text FROM spine.event_staging WHERE '
                'tenant_id=%s AND card_id=%s AND literal=ANY(%s) ORDER BY staging_seq DESC LIMIT 1',
                (self.tenant, card, list(producer.RATIFICATION_LITERALS))).fetchone()[0]
        return self.owned(self.app, write)

    def recorded(self, card, *, leaf=LEAF, step='u2', tenant=None):
        tenant = tenant or self.tenant
        response = {'rationale': 'Fictional class.', 'confidence': .99, 'leaf': leaf}
        if step == 'u1':
            response = {'rationale': 'Fictional gate.', 'confidence': .99,
                        'campus_relevant': True, 'emergency_like': False, 'person_implicating': False}
        return self.owned(self.app, lambda c: runs.record_step(c, tenant_id=tenant,
            card_id=card, step=step, model_id='fictional-basis-model', model_version='fixture-v1',
            prompt='Fictional source reference regression.', input_refs=['card:'+card],
            source_refs=['card:'+card], response=response,
            leaves={LEAF: True, FLOOR_LEAF: True}), tenant=tenant)[0]

    def route(self, card, *, run_id=None):
        def write(c):
            result = apply.route_card(c, tenant_id=self.tenant, card_id=card,
                issue_class=LEAF, entities=[ENTITY], urgency='routine',
                calendar_window='business_hours', now=NOW, u2_run_id=run_id)
            self.assertIsInstance(result, Assignment)
        self.owned(self.app, write)

    def complete_fixture_work(self, card):
        # Real statespec resolve edges, intentionally not a CMMS/assignment claim.
        def write(c):
            fence.enter_security_admission(c, tenant_id=self.tenant)
            for action, before in (('resolve_ack', 'owner_assigned'),
                    ('resolve_start', 'acknowledged'), ('resolve_work_done', 'in_progress')):
                apply.commit_action(c, self.tenant, card, action, None,
                                    expect_base='active', expect_resolve=before)
        self.owned(self.app, write)

    def ready_machine(self, *, publish=True):
        card = self.card(base='triaged')
        run_id = self.recorded(card)
        self.route(card, run_id=run_id)
        if publish: self.fold_actual()
        self.complete_fixture_work(card)
        return card, run_id

    def ready_human(self, *, leaf=LEAF):
        card = self.card()
        identity = self.human_claim(card, leaf=leaf)
        self.fold_actual()
        run_id = self.recorded(card)  # Deliberately contradictory machine leaf when leaf differs.
        self.route(card, run_id=run_id)
        self.fold_actual(); self.complete_fixture_work(card)
        return card, identity

    def attest(self, card, *, conn=None, **changes):
        values = {'actor_ref': ACTOR, 'reason_code': REASON,
                  'evidence': EVIDENCE, 'override_reason': OVERRIDE}
        values.update(changes)
        return self.owned(conn or self.app, lambda c: verification.attest_verification(
            c, tenant_id=self.tenant, card_id=card, **values))

    def basis(self, card, *, conn=None):
        return self.owned(conn or self.app, lambda c: verification._verification_basis(
            c, tenant_id=self.tenant, card_id=card))

    def refused(self, card, *, contains=None, **changes):
        before = self.state(card)
        with self.assertRaises(ValueError) as result: self.attest(card, **changes)
        if contains: self.assertIn(contains, str(result.exception))
        self.assertEqual(self.state(card), before, 'A refusal changed state or records.')

    def verification_rows(self, card):
        return [(literal, payload) for _, literal, payload, _ in self.state(card)[1]
                if literal.startswith('verification.')]

    def test_real_machine_pipeline_routes_its_actual_u2_and_verifies_after_publication(self):
        card = self.card(base='received')
        report = self.owned(self.app, lambda c: c.execute('INSERT INTO spine.reports '
            '(tenant_id,card_id,source_channel,verification_tier,content_text,provenance,intake_priority) '
            "VALUES(%s,%s,'operator_console','operator','Fictional entrance obstruction.',%s,'normal') "
            'RETURNING report_id::text', (self.tenant, card, Jsonb({'source': 'fictional verification fixture'}))).fetchone()[0])
        script = FictionalCall(self.release_id); self.scripts.append(script)
        health = DbProviderHealth(lambda: self.connect(self.app_dsn), provider='fictional-verification/'+self.tenant)
        with self.execution_scope():
            result = walk.understand_route_and_draft(self.legacy, tenant_id=self.tenant,
                card_id=card, call=script, prompts=partial(prompts.prompts_for, self.legacy,
                    card, taxonomy_release='issue-taxonomy/v0', graph_release=self.release_id),
                input_refs=['report:'+report], model_for=lambda _: machine_fixture.MODEL,
                taxonomy_release='issue-taxonomy/v0', calendar_window='business_hours', now=NOW,
                health=health, persistence_dsn=self.app_dsn, graph_release=self.release_id)
        self.assertEqual((result['route'], result['landed']), ('continue', False))
        actual = self.pipeline_results[-1]
        self.assertIs(result['claims'], actual['claims'])
        self.assertIs(result['run_refs'], actual['run_refs'])
        selected_id = actual['run_refs']['u2']
        rows = self.owned(self.app, lambda c: c.execute('SELECT run_id::text,step,output FROM spine.ai_runs '
            'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchall())
        self.assertEqual({step: run for run, step, _ in rows}, actual['run_refs'])
        self.assertEqual(next(body['leaf'] for run, _, body in rows if run == selected_id), LEAF)
        stage = next(payload for _, literal, payload, _ in self.state(card)[1] if literal == 'route.resolved')
        self.assertEqual((stage['leaf'], stage['leaf_source'], stage['u2_run_id']), (LEAF, 'machine', selected_id))
        self.assertFalse(any(literal in producer.RATIFICATION_LITERALS for _, literal, _, _ in self.state(card)[1]))
        later = self.recorded(card, leaf=FLOOR_LEAF)
        self.assertNotEqual(later, selected_id)  # Latest U2 is deliberately different, never a backfill source.
        self.fold_actual(); self.complete_fixture_work(card); self.attest(card)
        records = self.verification_rows(card)
        self.assertEqual([word for word, _ in records], ['verification.class_selected', 'verification.confirmed'])
        for _, payload in records:
            self.assertEqual((payload['leaf'], payload['leaf_source'], payload['u2_run_id']),
                             (LEAF, 'machine', selected_id))
            self.assertEqual(payload['_actor'], {'type': 'human', 'ref': ACTOR})
        self.assertEqual(self.state(card)[0][:2], ('active', 'verified_resolved'))
        self.fold_actual()

    def test_published_human_wins_over_machine_and_survives_raw_erasure(self):
        card, identity = self.ready_human(leaf=FLOOR_LEAF)
        before = self.basis(card); self.assertEqual(before['leaf_source'], 'human')
        self.erase(identity)
        self.assertEqual(self.basis(card), before)
        self.attest(card, override_reason=None)
        selected = self.verification_rows(card)[0][1]
        self.assertEqual((selected['leaf'], selected['leaf_source']), (FLOOR_LEAF, 'human'))
        self.assertEqual(selected['source_event_id'], before['source_event_id'])
        self.assertNotIn('u2_run_id', selected); self.assertNotIn('override', selected)

    def test_newest_published_human_wins_despite_reversed_raw_times(self):
        card = self.card()
        first = self.human_claim(card, leaf=FLOOR_LEAF); self.fold_actual()
        second = self.human_claim(card, leaf=LEAF); self.fold_actual()
        with self.held(self.app, self.tenant):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            self.app.execute('UPDATE spine.event_staging SET created_at=%s WHERE staging_id=%s',
                             (NOW+timedelta(days=100), first))
            self.app.execute('UPDATE spine.event_staging SET created_at=%s WHERE staging_id=%s',
                             (NOW-timedelta(days=100), second))
        self.route(card); self.fold_actual(); self.complete_fixture_work(card)
        self.refused(card, override_reason=None, contains='WEAKENING')
        self.attest(card)
        self.assertEqual(self.verification_rows(card)[0][1]['leaf'], LEAF)

    def test_pending_quarantined_and_erased_sources_block_all_fallback(self):
        for disposition in ('pending', 'quarantined', 'erased-pending', 'erased-quarantine'):
            with self.subTest(disposition=disposition):
                card, _ = self.ready_human()
                identity = self.raw(card, actor={'type': 'human', 'ref': ACTOR})
                if 'quarant' in disposition: self.quarantine(identity)
                if disposition.startswith('erased'): self.erase(identity)
                self.refused(card, contains='unresolved')

    def test_invalid_latest_published_human_never_exposes_older_or_machine_choice(self):
        # The adverse structural publisher intentionally does not update the
        # real chain head. Complete both genuine setups before either insertion.
        prepared = [(actor, self.ready_human()[0]) for actor in (
            {'type': 'system_job', 'ref': 'fictional-machine'},
            {'type': 'human', 'ref': '   '})]
        for actor, card in prepared:
            with self.subTest(actor=actor):
                identity = self.raw(card, actor=actor)
                # Explicit adverse structural publication, not the real fold:
                # schema-valid exact origin tests the reader's own metadata rule.
                human_fixture.RatificationIntegrationContracts.publish(self, identity)
                self.refused(card, contains='named-human')

    def test_metadata_only_refusals_do_not_read_payload_and_positive_control_does(self):
        card, _ = self.ready_human()
        self.assertEqual(self.metadata.execute("SELECT has_column_privilege(current_user,"
            "'spine.events','payload','SELECT')").fetchone(), (False,))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege): self.basis(card, conn=self.metadata)
        self.assertEqual(self.basis(card)['leaf_source'], 'human')  # Independently granted full reader control.
        machine, _ = self.ready_machine()
        reader = self.connect(make_conninfo(self.app_dsn, user='verification_basis_reader',
                                           password='fictional-verification-basis'))
        self.addCleanup(reader.close)
        self.assertEqual(reader.execute("SELECT has_column_privilege(current_user,"
            "'spine.ai_runs','output','SELECT')").fetchone(), (False,))
        self.assertEqual(self.basis(machine, conn=reader)['leaf_source'], 'machine')
        self.raw(card, actor={'type': 'human', 'ref': ACTOR})
        with self.assertRaisesRegex(ValueError, 'unresolved'): self.basis(card, conn=self.metadata)
        invalid, _ = self.ready_human()
        identity = self.raw(invalid, actor={'type': 'system_job', 'ref': 'fictional-adverse'})
        human_fixture.RatificationIntegrationContracts.publish(self, identity)
        with self.assertRaisesRegex(ValueError, 'named-human'): self.basis(invalid, conn=self.metadata)

    def test_coverage_owner_tenant_and_source_mode_boundaries_refuse_without_writes(self):
        card, _ = self.ready_machine(); before = self.state(card)
        with self.assertRaises(tenancy.TenantContextError):
            verification.attest_verification(self.legacy, tenant_id=self.tenant, card_id=card,
                actor_ref=ACTOR, reason_code=REASON, evidence=EVIDENCE, override_reason=OVERRIDE)
        foreign = self.new_tenant(covered=True)
        with self.held(self.app, foreign):
            with self.assertRaises(tenancy.TenantContextError):
                verification._verification_basis(self.app, tenant_id=self.tenant, card_id=card)
            with self.assertRaises(LookupError):
                verification.attest_verification(self.app, tenant_id=foreign, card_id=card,
                    actor_ref=ACTOR, reason_code=REASON, evidence=EVIDENCE)
        with self.held(self.app, self.tenant):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            with self.assertRaises(fence.SourceFenceModeError):
                verification._verification_basis(self.app, tenant_id=self.tenant, card_id=card)
        self.assertEqual(self.state(card), before)
        for statement in ("SELECT spine.invalidate_ratification_capture(%s)",
                          'UPDATE spine.case_security_fences SET ratification_capture_complete=true WHERE tenant_id=%s'):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.owned(self.app, lambda c: c.execute(statement, (self.tenant,)))
        self.owned(self.admin, lambda c: c.execute('SELECT spine.invalidate_ratification_capture(%s)', (self.tenant,)))
        self.refused(card, contains='coverage')

    def test_legacy_raw_manual_missing_and_mismatched_machine_bases_refuse(self):
        for mode in ('leafless-legacy', 'raw-only', 'manual', 'missing-run', 'malformed-run', 'unknown'):
            with self.subTest(mode=mode):
                card = self.card(base='triaged'); run_id = self.recorded(card)
                if mode == 'raw-only':
                    self.route(card, run_id=run_id)
                else:
                    self.route(card)
                    def adverse(c):
                        body = {'leaf': LEAF, 'leaf_source': 'machine', 'u2_run_id': run_id}
                        if mode == 'leafless-legacy': body.pop('leaf')
                        if mode == 'missing-run': body.pop('u2_run_id')
                        if mode == 'malformed-run': body['u2_run_id'] = 'not-a-uuid'
                        if mode == 'unknown': body['leaf'] = 'unknown'
                        if mode == 'manual':
                            body.update(overrides='routing_exception')
                            body['_actor'] = {'type': 'human', 'ref': ACTOR}
                        else: body['_actor'] = {'type': 'system_job', 'ref': 'route.resolve'}
                        c.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                            "VALUES(%s,%s,'route.resolved',%s)", (self.tenant, card, Jsonb(body)))
                    self.owned(self.app, adverse); self.fold_actual()
                self.complete_fixture_work(card)
                self.refused(card)

    def test_actual_route_rejects_foreign_wrong_step_and_mismatched_run_refs_atomically(self):
        other = self.card(base='triaged'); foreign_id = self.recorded(other)
        for mode in ('other-card', 'wrong-step', 'wrong-leaf', 'malformed'):
            with self.subTest(mode=mode):
                card = self.card(base='triaged')
                run_id = (foreign_id if mode == 'other-card' else 'not-a-uuid' if mode == 'malformed'
                          else self.recorded(card, step='u1') if mode == 'wrong-step'
                          else self.recorded(card, leaf=FLOOR_LEAF))
                before = self.state(card)
                with self.assertRaises(ValueError): self.route(card, run_id=run_id)
                self.assertEqual(self.state(card), before)

    def test_source_writer_first_waits_then_new_pending_history_refuses(self):
        card, _ = self.ready_machine()
        with self.held(self.app, self.tenant):
            fence.enter_source_write(self.app, tenant_id=self.tenant)
            def attest_job(c, job): return self.attest(card, conn=c)
            job = self.start(attest_job)
            self.blocked(job, self.app.info.backend_pid, schedule='source-S-before-verification-X')
            self.app.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                "VALUES(%s,%s,'claim.ratified',%s)", (self.tenant, card,
                Jsonb({'issue_class': FLOOR_LEAF, '_actor': {'type': 'human', 'ref': ACTOR}})))
        self.finish(job, error=ValueError, message='unresolved')
        self.assertEqual(self.state(card)[0][1], 'work_done'); self.assertEqual(self.verification_rows(card), [])

    def test_admission_first_blocks_later_source_writer_until_commit(self):
        card, _ = self.ready_machine()
        with self.held(self.app, self.tenant):
            result = verification.attest_verification(self.app, tenant_id=self.tenant, card_id=card,
                actor_ref=ACTOR, reason_code=REASON, evidence=EVIDENCE, override_reason=OVERRIDE)
            self.assertEqual(result['resolve'], 'verified_resolved')
            def writer(c, job):
                with tenancy.tenant_transaction(c, tenant_id=self.tenant):
                    fence.enter_source_write(c, tenant_id=self.tenant)
                    return c.execute('INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) '
                        "VALUES(%s,%s,'claim.ratified',%s) RETURNING staging_id::text", (self.tenant, card,
                        Jsonb({'issue_class': FLOOR_LEAF, '_actor': {'type': 'human', 'ref': ACTOR}}))).fetchone()[0]
            job = self.start(writer)
            self.blocked(job, self.app.info.backend_pid, schedule='verification-X-before-source-S')
        self.assertIsInstance(self.finish(job), str)
        self.assertEqual(self.state(card)[0][1], 'verified_resolved')
        self.assertEqual(len(self.verification_rows(card)), 2)

    def test_waited_coverage_invalidation_refuses_without_fetching_a_basis(self):
        card, _ = self.ready_machine()
        with self.held(self.admin, self.tenant):
            self.admin.execute('SELECT spine.invalidate_ratification_capture(%s)', (self.tenant,))
            job = self.start(lambda c, job: self.attest(card, conn=c))
            self.blocked(job, self.admin.info.backend_pid, schedule='coverage-X-before-verification-X')
        self.finish(job, error=ValueError, message='coverage')
        self.assertEqual(self.verification_rows(card), [])

    def test_late_real_commit_fault_rolls_back_both_words_and_retry_seals_once(self):
        card, _ = self.ready_machine(); before = self.state(card)
        conn = self.connect(make_conninfo(self.app_dsn, application_name='verification-commit-refusal'))
        self.addCleanup(conn.close)
        with self.assertRaises(psycopg.errors.RaiseException) as caught: self.attest(card, conn=conn)
        self.assertEqual(caught.exception.diag.message_primary, FAULT)
        self.assertEqual(self.state(card), before)
        self.attest(card)
        self.assertEqual(len(self.verification_rows(card)), 2)
        self.fold_actual()
        self.assertEqual([(word, actor_type, actor) for _, _, word, actor_type, actor, _ in self.state(card)[2]
            if word.startswith('verification.')],
            [('verification.class_selected', 'human', ACTOR), ('verification.confirmed', 'human', ACTOR)])

    def test_class_reasons_names_evidence_and_override_rules_remain_binding(self):
        card, _ = self.ready_human()
        for changes in ({'actor_ref': '   '}, {'evidence': '\u200b'}, {'reason_code': 'convenience'},
                        {'override_reason': None}, {'override_reason': '\u200b'}):
            with self.subTest(changes=changes): self.refused(card, **changes)
        self.attest(card)
        payload = self.verification_rows(card)[0][1]
        self.assertEqual(payload['override'], {'old': 'reporter_ride_back', 'new': 'operator_attestation',
            'actor': ACTOR, 'reason': OVERRIDE, 'evidence': EVIDENCE})
        self.refused(card, contains='work_done')
        floor, _ = self.ready_human(leaf=FLOOR_LEAF)
        self.refused(floor, contains='no class to override')
        self.attest(floor, override_reason=None)
        unknown, _ = self.ready_machine()
        identity = self.raw(unknown, actor={'type': 'human', 'ref': ACTOR})
        def change(c):
            fence.enter_source_write(c, tenant_id=self.tenant)
            c.execute("UPDATE spine.event_staging SET payload=jsonb_set(payload,'{issue_class}',%s) "
                      'WHERE staging_id=%s', (Jsonb('unknown'), identity))
        self.owned(self.app, change)
        self.fold_actual()
        self.refused(unknown, contains='no verification class')


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(VerificationBasisContracts(name) for name in METHODS)
