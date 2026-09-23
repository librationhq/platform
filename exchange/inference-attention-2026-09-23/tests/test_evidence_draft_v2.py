"""Unselected T2 database witnesses; no runtime authorization or claimed result.

Requires the independently reviewed whole fixture, this candidate's exact SQL,
its narrow fictional grants, exact profile guard and a new finite selection.
Inherited whole journeys are NOT a proposed suite here. The source-v6 worker
cannot meet the new deferred retention constraint until root integration exists.
The four preserved methods and six added methods are unselected drafts.
Added witnesses use real one-stage loopback dispatch and real SQL owners, without
the unintegrated whole worker. No callback performs product work. Real fold,
quarantine, unknown-COMMIT and concurrency witnesses remain required in PLAN-v2.
"""
import time
from uuid import UUID, uuid4

import psycopg
import appeal_security_fence as fence
import inference_attention_evidence as evidence
import inference_dispatch_composition as composition
import inference_late_observations as late
import inference_stage_acceptance as acceptance
from inference_whole_pass_contracts import WholePassContracts
from packages.spine.understand import pass_basis, prompts, runs
from packages.spine.understand.contracts import Abstained

METHODS = ()


class EvidenceContracts(WholePassContracts):
    def empty_pass(self):
        card, _ = self.new_card()
        return card, self.successor(card)

    def conclude(self, conn, handle, conclusion_id, *, retained=True, cause=None):
        # Deliberately unperformed machine work: this is explicit fixture error
        # finalization, not model evidence or a positive completion.
        payload = {'steps_degraded': [], 'gated_at_u1': False, 'needs_operator': True,
                   'build_failed': 'FictionalEvidenceBoundary',
                   '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}}
        if cause is not None:
            payload['cause'] = cause
        pass_basis.finish_pass(conn, pass_handle=handle, run_refs={},
            literal='understand.pipeline_degraded', payload=payload,
            route='triage_review', conclusion_id=conclusion_id)
        if retained:
            return evidence.retain_fictional_pass_queue_basis(conn, pass_handle=handle,
                scope_id=self.scope, conclusion_id=conclusion_id)

    def test_absent_u1_stays_unknown_and_cannot_create_a_cause(self):
        _, handle = self.empty_pass()
        basis = self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(
            c, pass_handle=handle, scope_id=self.scope))
        self.assertIsNone(basis.evidenced_gated_at_u1)
        self.assertEqual((basis.causes, basis.steps_degraded, basis.runs, basis.attempts), ((), (), (), ()))
        # A invented unavailable cause must fail the actual retained-basis check.
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, lambda c: self.conclude(c, handle, uuid4(), cause=['qualification_unavailable']))
        self.assertEqual(caught.exception.sqlstate, 'PIQ01')
        self.assertEqual(self.owned(self.store, lambda c: c.execute(
            'SELECT count(*) FROM spine.understanding_pass_conclusions WHERE tenant_id=%s AND pass_id=%s',
            (self.tenant, handle.pass_id)).fetchone()[0]), 0)

    def test_new_conclusion_cannot_commit_without_retained_basis(self):
        _, handle = self.empty_pass()
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, lambda c: self.conclude(c, handle, uuid4(), retained=False))
        self.assertEqual(caught.exception.sqlstate, 'PIQ01')
        self.assertEqual(self.owned(self.store, lambda c: c.execute(
            'SELECT count(*) FROM spine.understanding_pass_conclusions WHERE tenant_id=%s AND pass_id=%s',
            (self.tenant, handle.pass_id)).fetchone()[0]), 0)

    def test_exact_retention_survives_raw_cleanup_without_identity_reuse(self):
        card, handle = self.empty_pass()
        conclusion = uuid4()
        original = self.owned(self.store, lambda c: self.conclude(c, handle, conclusion))
        self.assertIsNone(original.basis.evidenced_gated_at_u1)
        self.assertFalse(original.recorded_gated_at_u1)
        # Actual ordinary fixture deletion, not a fabricated folded receipt.
        def erase(c):
            evidence.read_retained_queue_basis(c, pass_handle=handle, scope_id=self.scope, conclusion_id=conclusion)
            return c.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s RETURNING staging_id',
                             (self.tenant, conclusion)).fetchall()
        self.assertEqual(self.owned(self.store, erase), [(conclusion,)])
        again = self.owned(self.store, lambda c: evidence.retain_fictional_pass_queue_basis(
            c, pass_handle=handle, scope_id=self.scope, conclusion_id=conclusion))
        self.assertEqual(again, original)
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, lambda c: evidence.retain_fictional_pass_queue_basis(
                c, pass_handle=handle, scope_id=self.scope, conclusion_id=uuid4()))
        self.assertEqual(caught.exception.sqlstate, 'PIQ01')
        def reuse(c):
            evidence.read_retained_queue_basis(c, pass_handle=handle, scope_id=self.scope, conclusion_id=conclusion)
            c.execute(
                "INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) "
                "VALUES(%s,%s,%s,'understand.pipeline_degraded','{}')",
                (conclusion, self.tenant, card))
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, reuse)
        self.assertEqual(caught.exception.diag.message_primary, 'A retained understanding source identity cannot be reused')
        self.assertEqual(self.owned(self.store, lambda c: evidence.read_retained_queue_basis(
            c, pass_handle=handle, scope_id=self.scope, conclusion_id=conclusion)), original)

    def test_scope_and_ordinary_writer_cannot_manufacture_basis(self):
        card, handle = self.empty_pass()
        with self.assertRaises(psycopg.Error):
            self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(
                c, pass_handle=handle, scope_id=uuid4()))
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, lambda c: c.execute(
                "INSERT INTO spine.inference_pass_queue_basis VALUES(%s,%s,%s,%s,'{}',false,now())",
                (self.tenant, card, handle.pass_id, uuid4())))
        self.assertEqual(caught.exception.sqlstate, '42501')
        with self.assertRaises(evidence.registry.ProductionQualificationUnavailable):
            evidence.retain_pass_queue_basis(None, tenant_id=UUID(self.tenant))
        with self.assertRaises(evidence.registry.ProductionQualificationUnavailable):
            evidence.publish_observation(None, tenant_id=UUID(self.tenant))

    def direct_case(self, *, decline=False):
        card, report = self.new_card()
        def capture(c):
            captured = prompts.capture_pass_inputs(c, tenant_id=UUID(self.tenant),
                card_id=UUID(card), taxonomy_release=self.taxonomy)
            handle = pass_basis.begin_pass(c, tenant_id=UUID(self.tenant),
                card_id=UUID(card), captured=captured)
            return captured, handle
        captured, handle = self.owned(self.store, capture)
        answers = self.answers()
        if decline:
            answers['u1'] = {'abstained': True, 'cause': 'low_confidence',
                             'detail': 'Fictional uncertainty.'}
        peer = self.peer(answers=answers)
        receipt = composition.dispatch_fictional_attempt(db_dsn=self.runner_dsn,
            tenant_id=UUID(self.tenant), scope_id=self.scope, pass_handle=handle,
            captured=captured, manifest=self.configs['u1']['manifest'],
            attempt_id=uuid4(), physical_port=9890, physical_tls=False,
            on_progress=lambda: None)
        self.assertEqual(receipt.settlement_status, 'committed')
        self.assertEqual(receipt.facts.outcome, 'model_declined_valid' if decline else 'completed_valid')
        self.assertEqual(set(peer.requests), {'u1'})
        self.finish_peer(peer)
        return card, report, handle, receipt

    def test_actual_decline_without_projection_is_known_but_positive_remains_unknown(self):
        for decline in (False, True):
            with self.subTest(decline=decline):
                self.qualify('u1')
                card, _, handle, receipt = self.direct_case(decline=decline)
                # Real qualification withdrawal makes an actual acceptance call
                # fail. No fabricated stage row, exception or terminal rewrite.
                self.withdraw('u1')
                with self.assertRaises(acceptance.StageAcceptanceUnavailable) as caught:
                    self.owned(self.store, lambda c: acceptance.record_fictional_stage_result(c,
                        completion=receipt.completion, acceptance_id=receipt.projection_ids[0],
                        run_id=receipt.projection_ids[1], staging_id=receipt.projection_ids[2]))
                self.assertEqual(caught.exception.reason, 'binding_unavailable')
                actual = self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(
                    c, pass_handle=handle, scope_id=self.scope))
                self.assertEqual(actual.runs, ())
                self.assertEqual(actual.attempts, (('u1', receipt.attempt_id, receipt.settlement_id),))
                self.assertEqual(actual.unresolved_attempt_ids, (receipt.attempt_id,))
                self.assertEqual(actual.causes, ('low_confidence',) if decline else ())
                self.assertEqual(actual.steps_degraded, ('u1',) if decline else ())
                self.assertEqual(actual.evidenced_gated_at_u1, True if decline else None)
                # The separately owned immutable use-refusal producer is still
                # absent. This reader must not invent that missing record.
                self.assertNotIn('qualification_unavailable', actual.causes)
                conclusion = uuid4()
                def retain(c):
                    pass_basis.finish_pass(c, pass_handle=handle, run_refs={},
                        literal='understand.pipeline_degraded', route='triage_review',
                        conclusion_id=conclusion, payload={'steps_degraded': list(actual.steps_degraded),
                            'cause': list(actual.causes), 'gated_at_u1': bool(actual.evidenced_gated_at_u1),
                            'needs_operator': True, 'build_failed': 'FictionalUnprojectedTerminal',
                            '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}})
                    return evidence.retain_fictional_pass_queue_basis(c, pass_handle=handle,
                        scope_id=self.scope, conclusion_id=conclusion)
                retained = self.owned(self.store, retain)
                self.assertEqual(retained.basis, actual)
                self.assertEqual(self.snapshot(card)['runs'], [])

    def unassociated_run(self, *, step='u1', usage=False):
        card, report = self.new_card()
        handle = self.successor(card)
        model = self.configs['u1']['manifest']
        response = (Abstained(cause='not_dispatched', failure_kind='no_recall_producer')
                    if step == 'u5' else self.answers()['u1'])
        def write(c):
            fence.enter_security_admission(c, tenant_id=self.tenant)
            return runs.record_step(c, tenant_id=self.tenant, card_id=card, step=step,
                model_id=model.requested_model_id, model_version=model.requested_model_version,
                prompt='Fictional unassociated membership witness.', input_refs=[report],
                source_refs=[report], response=response, pass_handle=handle,
                tokens_in=1 if usage else None)
        run_id, _ = self.owned(self.store, write)
        return card, handle, UUID(run_id)

    def test_same_pass_unassociated_u1_cannot_supply_gate(self):
        _, handle, _ = self.unassociated_run()
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(
                c, pass_handle=handle, scope_id=self.scope))
        self.assertEqual(caught.exception.sqlstate, 'PIQ01')
        self.assertEqual(caught.exception.diag.message_primary,
                         'Queue run lacks accepted stage membership')

    def test_real_result_remains_historical_after_withdrawal_new_head_and_raw_cleanup(self):
        card, _, handle, receipt = self.direct_case()
        accepted = self.owned(self.store, lambda c: acceptance.record_fictional_stage_result(c,
            completion=receipt.completion, acceptance_id=receipt.projection_ids[0],
            run_id=receipt.projection_ids[1], staging_id=receipt.projection_ids[2]))
        before = self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(
            c, pass_handle=handle, scope_id=self.scope))
        self.assertEqual(before.runs, (('u1', accepted.run_id),))
        self.assertFalse(before.evidenced_gated_at_u1)
        self.assertEqual((before.causes, before.steps_degraded, before.unresolved_attempt_ids), ((), (), ()))
        self.withdraw('u1')
        newer = self.successor(card)
        self.assertNotEqual(newer.pass_id, handle.pass_id)
        def erase(c):
            fence.enter_security_admission(c, tenant_id=self.tenant)
            return c.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s '
                'RETURNING staging_id', (self.tenant, accepted.staging_id)).fetchall()
        self.assertEqual(self.owned(self.store, erase), [(accepted.staging_id,)])
        self.assertEqual(self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(
            c, pass_handle=handle, scope_id=self.scope)), before)

    def test_structural_u5_requires_exact_no_usage_shape_and_original_event(self):
        for mode in ('genuine', 'usage', 'missing_event'):
            with self.subTest(mode=mode):
                card, handle, run_id = self.unassociated_run(step='u5', usage=mode == 'usage')
                if mode == 'missing_event':
                    def erase(c):
                        fence.enter_security_admission(c, tenant_id=self.tenant)
                        return c.execute("DELETE FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
                            "AND literal='understand.abstained' AND payload->>'ai_run_id'=%s RETURNING staging_id",
                            (self.tenant, card, str(run_id))).fetchall()
                    self.assertEqual(len(self.owned(self.store, erase)), 1)
                def read(c):
                    return evidence.read_fictional_pass_queue_basis(c, pass_handle=handle, scope_id=self.scope)
                if mode == 'genuine':
                    value = self.owned(self.store, read)
                    self.assertEqual(value.runs, (('u5', run_id),))
                    self.assertEqual((value.causes, value.steps_degraded, value.attempts), ((), (), ()))
                    self.assertIsNone(value.evidenced_gated_at_u1)
                else:
                    with self.assertRaises(psycopg.Error) as caught:
                        self.owned(self.store, read)
                    self.assertEqual(caught.exception.sqlstate, 'PIQ01')
                    self.assertEqual(caught.exception.diag.message_primary,
                        'Queue structural U5 identity differs' if mode == 'usage'
                        else 'Queue structural U5 event unavailable')

    def observed_wire(self):
        _, _, _, receipt = self.direct_case()
        # Actual completed wire snapshot, newly recorded by this fixture owner.
        # It adds no invented refusal and does not claim late safety delivery.
        observation = late.capture_late_observation(tenant_id=UUID(self.tenant),
            attempt_id=receipt.attempt_id, settlement_id=receipt.settlement_id,
            run_id=receipt.terminal.run_id, observation_id=uuid4(),
            observed_at_ms=int(time.time()*1000), observation=receipt.observation)
        self.owned(self.store, lambda c: late.record_fictional_observation(c, observation=observation))
        return observation

    def test_publish_delete_same_owner_rolls_back_and_leaves_original_discoverable(self):
        observation = self.observed_wire()
        def discard(c):
            publication = evidence.publish_fictional_observation(c,
                tenant_id=UUID(self.tenant), observation_id=observation.observation_id)
            c.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s',
                      (self.tenant, publication.staging_id))
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, discard)
        self.assertEqual(caught.exception.sqlstate, 'PIQ01')
        self.assertEqual(caught.exception.diag.message_primary,
                         'Observation cleanup requires its exact fold receipt')
        ids = self.owned(self.store, lambda c: evidence.list_unpublished_fictional_observations(c,
            tenant_id=UUID(self.tenant), scope_id=self.scope))
        self.assertIn(observation.observation_id, ids)
        self.assertIsNone(self.owned(self.store, lambda c: evidence.read_fictional_publication(c,
            tenant_id=UUID(self.tenant), observation_id=observation.observation_id)))
        original = self.owned(self.store, lambda c: evidence.publish_fictional_observation(c,
            tenant_id=UUID(self.tenant), observation_id=observation.observation_id))
        again = self.owned(self.store, lambda c: evidence.publish_fictional_observation(c,
            tenant_id=UUID(self.tenant), observation_id=observation.observation_id))
        self.assertEqual(original, again)
        self.assertEqual(original.staging_id, observation.observation_id)

    def test_pending_observation_cannot_claim_folded_or_be_erased_later(self):
        observation = self.observed_wire()
        publication = self.owned(self.store, lambda c: evidence.publish_fictional_observation(c,
            tenant_id=UUID(self.tenant), observation_id=observation.observation_id))
        for operation in ('UPDATE spine.event_staging SET folded=true', 'DELETE FROM spine.event_staging'):
            with self.subTest(operation=operation):
                def lose(c):
                    evidence.read_fictional_publication(c, tenant_id=UUID(self.tenant),
                        observation_id=observation.observation_id)
                    c.execute(operation+' WHERE tenant_id=%s AND staging_id=%s',
                              (self.tenant, publication.staging_id))
                with self.assertRaises(psycopg.Error) as caught:
                    self.owned(self.store, lose)
                self.assertEqual(caught.exception.sqlstate, 'PIQ01')
        self.assertEqual(self.owned(self.store, lambda c: evidence.read_fictional_publication(c,
            tenant_id=UUID(self.tenant), observation_id=observation.observation_id)), publication)


def load_tests(loader, tests, pattern):
    raise RuntimeError('Disabled draft; requires exact independent preparation/instrument review.')
