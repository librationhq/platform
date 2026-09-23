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
# Successor: prospective source08 plus unchanged Q5 candidate02. All ten
# earlier methods are preserved; no worker journey or human-delivery claim.
import time
import json
import sys
from dataclasses import replace
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
import appeal_security_fence as fence
import inference_attention_evidence as evidence
import inference_dispatch_composition as composition
import inference_late_observations as late
import inference_stage_acceptance as acceptance
from inference_whole_pass_contracts import WholePassContracts
from inference_attention_publication_wire import PublicationRelay
from packages.spine.store import fold
from packages.spine.store.fold_receipts import resolve_fold_receipt
from packages.spine.understand import pass_basis, prompts, runs
from packages.spine.understand.contracts import Abstained

PROPOSED_METHODS = ('test_absent_u1_stays_unknown_and_cannot_create_a_cause', 'test_new_conclusion_cannot_commit_without_retained_basis', 'test_exact_retention_survives_raw_cleanup_without_identity_reuse', 'test_scope_and_ordinary_writer_cannot_manufacture_basis', 'test_actual_decline_without_projection_is_known_but_positive_remains_unknown', 'test_same_pass_unassociated_u1_cannot_supply_gate', 'test_real_result_remains_historical_after_withdrawal_new_head_and_raw_cleanup', 'test_structural_u5_requires_exact_no_usage_shape_and_original_event', 'test_publish_delete_same_owner_rolls_back_and_leaves_original_discoverable', 'test_pending_observation_cannot_claim_folded_or_be_erased_later', 'test_actual_sealed_receipt_raw_cleanup_retry_and_structural_u5', 'test_actual_quarantine_receipt_cleanup_and_later_loss_never_resends', 'test_publication_fold_and_delete_cannot_commit_without_original_source', 'test_lost_real_publication_commit_ack_reconciles_same_id_and_refuses_conflicts', 'test_historical_human_owned_and_superseded_pass_keeps_accepted_evidence', 'test_tenant_role_scope_generation_and_typed_shapes_refuse_without_leakage', 'test_bounded_unpublished_scan_and_actual_transport_refusal_union')
METHODS = ('test_absent_u1_stays_unknown_and_cannot_create_a_cause', 'test_new_conclusion_cannot_commit_without_retained_basis', 'test_exact_retention_survives_raw_cleanup_without_identity_reuse', 'test_scope_and_ordinary_writer_cannot_manufacture_basis', 'test_actual_decline_without_projection_is_known_but_positive_remains_unknown', 'test_same_pass_unassociated_u1_cannot_supply_gate', 'test_real_result_remains_historical_after_withdrawal_new_head_and_raw_cleanup', 'test_structural_u5_requires_exact_no_usage_shape_and_original_event', 'test_publish_delete_same_owner_rolls_back_and_leaves_original_discoverable', 'test_pending_observation_cannot_claim_folded_or_be_erased_later', 'test_actual_sealed_receipt_raw_cleanup_retry_and_structural_u5', 'test_actual_quarantine_receipt_cleanup_and_later_loss_never_resends', 'test_publication_fold_and_delete_cannot_commit_without_original_source', 'test_lost_real_publication_commit_ack_reconciles_same_id_and_refuses_conflicts', 'test_historical_human_owned_and_superseded_pass_keeps_accepted_evidence', 'test_tenant_role_scope_generation_and_typed_shapes_refuse_without_leakage', 'test_bounded_unpublished_scan_and_actual_transport_refusal_union')


def _fold_owned(conn, tenant_id):
    """The prospective unit guard permits fold only from this exact caller."""
    fence.enter_security_admission(conn, tenant_id=tenant_id)
    return fold.fold_staging(conn, tenant_id=tenant_id)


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

    def direct_case(self, *, decline=False, mode=None, observation_race=False):
        card, report = self.new_card()
        def capture(c):
            # Explicit fictional eligibility setup, not an executed worker.
            fence.enter_security_admission(c, tenant_id=self.tenant)
            self.assertEqual(c.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                (self.tenant, card)).fetchone(), ('received',))
            self.assertEqual(c.execute("UPDATE spine.cards SET base='understanding' "
                "WHERE tenant_id=%s AND card_id=%s AND base='received' RETURNING base",
                (self.tenant, card)).fetchall(), [('understanding',)])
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
        seen = {}
        settings = self.configs['u1']['manifest'].scope.settings
        self.assertEqual((settings.first_progress_seconds, settings.hard_timeout_seconds), (6, 30))
        if observation_race:
            self.assertIn(mode, (None, 'error_refusal'))
        health_before = (self.admin.execute("SELECT outcomes FROM spine.provider_health "
            "WHERE provider='anthropic'").fetchone()[0] if observation_race else None)
        def boundary(frame, event, value, observed):
            if event != 'call':
                return
            if frame.f_code is composition._Flight.observe_prefix.__code__:
                flight = frame.f_locals['self']
                publication = frame.f_locals['observation']
                if publication.cursor.frame_count == 3 and 'decision' not in seen:
                    # Actual third whole-frame publication is paused outside
                    # the Flight lock. The real watchdog observes only prefix2.
                    # This schedules buffered real SSE; it is not slow network.
                    self.assertEqual(flight.manifest.scope.stage, 'u1')
                    self.assertTrue(flight._terminal_lock.acquire(blocking=False))
                    flight._terminal_lock.release()
                    entered = time.monotonic()
                    seen.update(flight=flight, held_publication=publication, held_at=entered)
                    limit = entered + settings.first_progress_seconds + 3
                    while True:
                        with flight._terminal_lock:
                            decision = flight._decision
                        if decision is not None:
                            break
                        if time.monotonic() >= limit:
                            raise AssertionError('Real six-second watchdog did not select before fixture bound.')
                        time.sleep(.005)
                    self.assertEqual(decision.cause, 'first_progress')
                    seen.update(decision=decision, released_at=time.monotonic())
            elif frame.f_code is composition._Flight.persist_observation.__code__:
                self.assertNotIn('persisted', seen)
                seen['persisted'] = frame.f_locals['observation']
        with self.peer_scope():
            peer = self.peer(answers=answers, modes={} if mode is None else {'u1': mode})
            def dispatch():
                return composition.dispatch_fictional_attempt(db_dsn=self.runner_dsn,
                    tenant_id=UUID(self.tenant), scope_id=self.scope, pass_handle=handle,
                    captured=captured, manifest=self.configs['u1']['manifest'],
                    attempt_id=uuid4(), physical_port=9890, physical_tls=False,
                    on_progress=lambda: None)
            if observation_race:
                with self.observed_pass(boundary):
                    receipt = dispatch()
            else:
                receipt = dispatch()
            self.assertEqual(receipt.settlement_status, 'committed')
            expected = 'first_progress' if observation_race else ('transport_error' if mode == 'error_refusal' else (
                'model_declined_valid' if decline else 'completed_valid'))
            self.assertEqual(receipt.facts.outcome, expected)
            self.assertEqual(set(peer.requests), {'u1'})
            self.assertEqual(peer.accepts, 1)
            if observation_race:
                self.assertIn('decision', seen)
                self.assertIs(receipt.observation, seen['decision'].observation)
                self.assertEqual(receipt.observation.cursor.frame_count, 2)
                self.assertEqual((receipt.observation.facts.tokens_in, receipt.observation.facts.tokens_out), (17, None))
                self.assertEqual(receipt.observation.facts.refusal_signals, ())
                self.assertIsNone(receipt.output)
                self.assertIsNone(receipt.completion)
                self.assertEqual(receipt.terminal_selected_at, seen['decision'].selected_at)
                self.assertGreaterEqual(receipt.terminal_selected_at - seen['flight'].started, 6)
                self.assertGreaterEqual(receipt.final_observed_at, receipt.terminal_selected_at)
                final = seen['flight']._final_observation
                later = receipt.late_observation
                self.assertIsNotNone(later)
                self.assertIs(later, seen['persisted'])
                self.assertIs(later.facts, final.facts)
                self.assertIs(later.cursor, final.cursor)
                self.assertEqual(later.observed_at_ms, seen['flight']._final_observed_at_ms)
                self.assertEqual(later.cursor.request_id, receipt.request_id)
                self.assertGreater(later.cursor.frame_count, receipt.observation.cursor.frame_count)
                self.assertNotEqual(later.facts, receipt.observation.facts)
                self.assertEqual(receipt.late_status, 'committed')
                if mode == 'error_refusal':
                    self.assertEqual(later.facts.refusal_signals, ('anthropic_stop_reason_refusal',))
                    # The already selected deadline stops after this progress frame;
                    # the subsequent provider-error frame is never read.
                    self.assertEqual(later.cursor.frame_count, 3)
                    self.assertEqual((later.facts.exit_code, later.facts.error_code), ('first_progress', None))
                else:
                    self.assertEqual(later.facts.tokens_out, 5)
                    self.assertEqual(later.cursor.tokens_out_frame, 3)
                for table in ('inference_attempt_settlements', 'inference_terminal_meters',
                              'inference_attempt_observations'):
                    self.assertEqual(self.owned(self.store, lambda c, table=table: c.execute(
                        'SELECT count(*) FROM spine.'+table+' WHERE tenant_id=%s AND attempt_id=%s',
                        (self.tenant, receipt.attempt_id)).fetchone()), (1,))
                health_after = self.admin.execute("SELECT outcomes FROM spine.provider_health "
                    "WHERE provider='anthropic'").fetchone()[0]
                self.assertEqual(len(health_after), len(health_before)+1)
                self.assertIs(health_after[-1][0], False)
                print('Q5_ORDERED_FIXTURE '+json.dumps(dict(attempt=str(receipt.attempt_id),
                    observation=str(later.observation_id), original_outcome=receipt.facts.outcome,
                    prefix_frames=receipt.observation.cursor.frame_count, final_frames=later.cursor.frame_count,
                    late_status=receipt.late_status, first_progress_seconds=6, hard_timeout_seconds=30,
                    held_seconds=seen['released_at']-seen['held_at'], posts=peer.accepts,
                    extra_health_samples=0, instrument='actual prefix publication scheduling')), flush=True)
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
        return self.observation_case()[3]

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

    def observation_case(self, *, mode=None):
        card, report, handle, receipt = self.direct_case(mode=mode, observation_race=True)
        # The real coordinator has already captured and committed the later
        # snapshot. Reuse that exact object/UUID; no second identity or clock.
        observation = receipt.late_observation
        before = self.original_attempt_image(card)
        stored = self.owned(self.store, lambda c: late.record_fictional_observation(c, observation=observation))
        self.assertEqual(stored.observation, observation)
        self.assertEqual(self.original_attempt_image(card), before)
        return card, handle, receipt, observation

    def publication(self, observation):
        return self.owned(self.store, lambda c: evidence.publish_fictional_observation(
            c, tenant_id=UUID(self.tenant), observation_id=observation.observation_id))

    def receipt(self, observation):
        return self.owned(self.store, lambda c: evidence.observation_receipt(c,
            tenant_id=UUID(self.tenant), observation_id=observation.observation_id))

    def raw_publication(self, observation):
        return self.owned(self.store, lambda c: c.execute(
            'SELECT staging_id,card_id,literal,payload,staging_seq,created_at,folded '
            'FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s',
            (self.tenant, observation.observation_id)).fetchone())

    def erase_publication_raw(self, observation):
        def erase(c):
            evidence.read_fictional_publication(c, tenant_id=UUID(self.tenant),
                observation_id=observation.observation_id)
            return c.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s '
                'RETURNING staging_id', (self.tenant, observation.observation_id)).fetchall()
        self.assertEqual(self.owned(self.store, erase), [(observation.observation_id,)])

    def fold_unit(self, *, expected_fault=False, conn=None, owned=True):
        errors = []
        previous = sys.gettrace()
        self.assertIsNone(previous, 'Unit fold trace must not replace an ambient trace.')
        def trace(frame, event, value):
            if frame.f_code is not fold.fold_staging.__code__:
                return None
            if event == 'exception' and isinstance(value[1], psycopg.Error):
                errors.append((value[1].sqlstate, value[1].diag.message_primary))
            return trace
        sys.settrace(trace)
        try:
            connection = conn or self.store
            result = (self.owned(connection, lambda c: _fold_owned(c, self.tenant))
                      if owned else _fold_owned(connection, self.tenant))
        finally:
            sys.settrace(previous)
        self.assertEqual(errors, [('PX981', 'Fictional Q5 selected event insert refusal')]
                         if expected_fault else [])
        return result

    def original_attempt_image(self, card):
        def read(c):
            return {
                'settlements': c.execute('SELECT to_jsonb(s)::text FROM spine.inference_attempt_settlements s '
                    'JOIN spine.inference_attempts a USING(tenant_id,attempt_id) '
                    'WHERE a.tenant_id=%s AND a.card_id=%s ORDER BY a.attempt_id', (self.tenant, card)).fetchall(),
                'meters': c.execute('SELECT to_jsonb(m)::text FROM spine.inference_terminal_meters m '
                    'JOIN spine.inference_attempts a USING(tenant_id,attempt_id) '
                    'WHERE a.tenant_id=%s AND a.card_id=%s ORDER BY a.attempt_id', (self.tenant, card)).fetchall(),
                'health': c.execute('SELECT provider,to_jsonb(h)::text FROM spine.provider_health h ORDER BY provider').fetchall(),
                'card': c.execute('SELECT base,resolve,protect FROM spine.cards '
                    'WHERE tenant_id=%s AND card_id=%s', (self.tenant, card)).fetchone(),
                'runs': c.execute('SELECT to_jsonb(r)::text FROM spine.ai_runs r '
                    'WHERE tenant_id=%s AND card_id=%s ORDER BY run_id', (self.tenant, card)).fetchall()}
        return self.owned(self.store, read)

    def test_actual_sealed_receipt_raw_cleanup_retry_and_structural_u5(self):
        card, _, _, observation = self.observation_case()
        publication = self.publication(observation)
        raw = self.raw_publication(observation)
        self.assertEqual(self.receipt(observation), {'status': 'pending'})
        self.assertEqual(raw[0], observation.observation_id)
        self.assertEqual(raw[2], 'understand.attempt_observed')
        self.assertEqual(raw[3]['_actor'], {'type': 'system_job', 'ref': 'understand.attempt_observer'})
        before = self.original_attempt_image(card)
        _, structural, run_id = self.unassociated_run(step='u5')
        original_basis = self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(
            c, pass_handle=structural, scope_id=self.scope))
        result = self.fold_unit()
        self.assertGreaterEqual(result['sealed'], 2)
        self.assertEqual(result['quarantined'], 0)
        receipt = self.receipt(observation)
        self.assertEqual(set(receipt), {'status', 'event_id'})
        self.assertEqual(receipt['status'], 'sealed')
        self.assertNotEqual(UUID(receipt['event_id']), observation.observation_id)
        sealed = self.owned(self.store, lambda c: c.execute(
            'SELECT fold_staging_id,card_id,literal,actor_type,actor_ref,payload '
            'FROM spine.events WHERE tenant_id=%s AND event_id=%s',
            (self.tenant, receipt['event_id'])).fetchone())
        self.assertEqual(sealed, (observation.observation_id, UUID(card), raw[2],
            'system_job', 'understand.attempt_observer', {k:v for k,v in raw[3].items() if k != '_actor'}))
        self.erase_publication_raw(observation)
        self.assertIsNone(self.raw_publication(observation))
        self.assertEqual(self.publication(observation), publication)
        self.assertEqual(self.receipt(observation), receipt)
        self.assertIsNone(self.raw_publication(observation), 'Retry must not reconstruct deleted staging.')
        def erase_u5(c):
            fence.enter_security_admission(c, tenant_id=self.tenant)
            return c.execute("DELETE FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
                "AND payload->>'ai_run_id'=%s RETURNING staging_id",
                (self.tenant, structural.card_id, str(run_id))).fetchall()
        self.assertEqual(len(self.owned(self.store, erase_u5)), 1)
        self.assertEqual(self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(
            c, pass_handle=structural, scope_id=self.scope)), original_basis)
        self.assertEqual(self.original_attempt_image(card), before)
        wrong = replace(publication.fold_binding, card_id=str(uuid4()))
        self.assertEqual(self.owned(self.store, lambda c: resolve_fold_receipt(c,
            tenant_id=self.tenant, binding=wrong)), {'status': 'unavailable'})
        print('Q5_UNIT ' + json.dumps(dict(case='sealed_cleanup', receipt='sealed',
            original_observation=str(observation.observation_id), exact_retry=True,
            structural_u5_after_fold=True, new_health_samples=0)), flush=True)

    def test_actual_quarantine_receipt_cleanup_and_later_loss_never_resends(self):
        card, _, _, observation = self.observation_case()
        publication = self.publication(observation)
        raw = self.raw_publication(observation)
        before = self.original_attempt_image(card)
        self.admin.execute('INSERT INTO spine.attention_unit_event_faults VALUES(%s,%s)',
                           (self.tenant, observation.observation_id))
        try:
            result = self.fold_unit(expected_fault=True)
        finally:
            self.admin.execute('DELETE FROM spine.attention_unit_event_faults WHERE tenant_id=%s AND staging_id=%s',
                               (self.tenant, observation.observation_id))
        self.assertEqual(result['quarantined'], 1)
        receipt = self.receipt(observation)
        self.assertEqual(set(receipt), {'status', 'quarantine_id'})
        self.assertEqual(receipt['status'], 'quarantined')
        q = self.owned(self.store, lambda c: c.execute('SELECT fold_staging_id,fold_binding_available,staging_row '
            'FROM spine.staging_quarantine WHERE tenant_id=%s AND quarantine_id=%s',
            (self.tenant, receipt['quarantine_id'])).fetchone())
        self.assertEqual(q, (observation.observation_id, True,
            dict(staging_id=str(observation.observation_id), card_id=card, literal=raw[2], payload=raw[3])))
        self.erase_publication_raw(observation)
        self.assertEqual(self.publication(observation), publication)
        self.assertEqual(self.receipt(observation), receipt)
        # Existing quarantine UPDATE rights let the actual trigger invalidate
        # the receipt binding. No outcome association is fabricated or restored.
        def redact(c):
            evidence.read_fictional_publication(c, tenant_id=UUID(self.tenant),
                observation_id=observation.observation_id)
            return c.execute("UPDATE spine.staging_quarantine SET staging_row='{}'::jsonb "
                'WHERE tenant_id=%s AND quarantine_id=%s RETURNING fold_binding_available',
                (self.tenant, receipt['quarantine_id'])).fetchall()
        self.assertEqual(self.owned(self.store, redact), [(False,)])
        self.assertEqual(self.receipt(observation), {'status': 'unavailable'})
        self.assertEqual(self.publication(observation), publication)
        self.assertIsNone(self.raw_publication(observation))
        pending = self.owned(self.store, lambda c: evidence.list_unpublished_fictional_observations(
            c, tenant_id=UUID(self.tenant), scope_id=self.scope))
        self.assertNotIn(observation.observation_id, pending)
        self.assertEqual(self.original_attempt_image(card), before)
        print('Q5_UNIT ' + json.dumps(dict(case='quarantine_cleanup', actual_insert_fault='PX981',
            receipt_after_loss='unavailable', retained_publication=True, resend=False)), flush=True)

    def test_publication_fold_and_delete_cannot_commit_without_original_source(self):
        _, _, _, observation = self.observation_case()
        def lose(c):
            value = evidence.publish_fictional_observation(c, tenant_id=UUID(self.tenant),
                observation_id=observation.observation_id)
            self.fold_unit(conn=c, owned=False)
            removed = c.execute('DELETE FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s '
                'RETURNING staging_id', (self.tenant, value.staging_id)).fetchall()
            self.assertEqual(removed, [(observation.observation_id,)])
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, lose)
        self.assertEqual(caught.exception.sqlstate, 'PIQ01')
        self.assertEqual(caught.exception.diag.message_primary,
                         'Observation source must survive publication assembly')
        self.assertIsNone(self.owned(self.store, lambda c: evidence.read_fictional_publication(c,
            tenant_id=UUID(self.tenant), observation_id=observation.observation_id)))
        self.assertIsNone(self.raw_publication(observation))
        self.assertEqual(self.owned(self.store, lambda c: c.execute('SELECT count(*) FROM spine.event_staging_outcomes '
            'WHERE tenant_id=%s AND staging_id=%s', (self.tenant, observation.observation_id)).fetchone()), (0,))
        self.assertIn(observation.observation_id, self.owned(self.store, lambda c:
            evidence.list_unpublished_fictional_observations(c, tenant_id=UUID(self.tenant), scope_id=self.scope)))
        original = self.publication(observation)
        self.assertEqual(original.staging_id, observation.observation_id)
        self.assertEqual(self.receipt(observation), {'status': 'pending'})

    def test_lost_real_publication_commit_ack_reconciles_same_id_and_refuses_conflicts(self):
        card, _, _, observation = self.observation_case()
        before = self.original_attempt_image(card)
        with self.peer_scope():
            relay = PublicationRelay(UUID(self.tenant), observation.observation_id)
            self.peers.append(relay)
            returned = []
            with self.connect(make_conninfo(self.runner_dsn, port=9891)) as conn:
                def publish(c):
                    value = evidence.publish_fictional_observation(c, tenant_id=UUID(self.tenant),
                        observation_id=observation.observation_id)
                    returned.append(value)
                    return value
                with self.assertRaises(psycopg.OperationalError):
                    self.owned(conn, publish)
            self.assertTrue(relay.hit.wait(1))
            self.assertEqual(len(returned), 1)
            self.assertEqual(len(relay.commits), 1)
            self.assertEqual(relay.selected['phase'], 'publication')
            self.assertEqual(relay.selected['ids'], (self.tenant, str(observation.observation_id)))
            self.assertEqual((relay.selected['tag'], relay.selected['ready'], relay.selected['dropped']),
                             ('COMMIT', 'I', True))
            self.assertTrue(relay.startups and all(row['pg3'] for row in relay.startups))
            self.assertTrue(all(item['server_response_hex']=='4e' for row in relay.startups
                                for item in row['negotiations']))
        recovered = self.owned(self.store, lambda c: evidence.read_fictional_publication(c,
            tenant_id=UUID(self.tenant), observation_id=observation.observation_id))
        self.assertEqual(recovered, returned[0])
        raw = self.raw_publication(observation)
        self.assertEqual(self.publication(observation), recovered)
        self.assertEqual(self.raw_publication(observation), raw)
        changed = replace(observation, observed_at_ms=observation.observed_at_ms+1)
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, lambda c: late.record_fictional_observation(c, observation=changed))
        self.assertEqual(caught.exception.sqlstate, 'P0001')
        self.assertEqual(caught.exception.diag.message_primary, 'Linked observation retry differs')
        def rewrite(c):
            evidence.read_fictional_publication(c, tenant_id=UUID(self.tenant), observation_id=observation.observation_id)
            c.execute('UPDATE spine.event_staging SET payload=payload||%s::jsonb '
                'WHERE tenant_id=%s AND staging_id=%s', ('{"version":2}', self.tenant, observation.observation_id))
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, rewrite)
        self.assertEqual(caught.exception.sqlstate, 'PIQ01')
        self.assertEqual(caught.exception.diag.message_primary, 'Observation source cannot change')
        self.assertEqual(self.raw_publication(observation), raw)
        self.assertEqual(self.original_attempt_image(card), before)
        print('Q5_UNIT ' + json.dumps(dict(case='actual_publication_ack_loss',
            commit_and_idle_observed=True, original_id=str(observation.observation_id),
            exact_recovery=True, changed_same_id_refused=True, additional_posts=0)), flush=True)

    def test_historical_human_owned_and_superseded_pass_keeps_accepted_evidence(self):
        card, _, handle, receipt = self.direct_case()
        self.owned(self.store, lambda c: acceptance.record_fictional_stage_result(c,
            completion=receipt.completion, acceptance_id=receipt.projection_ids[0],
            run_id=receipt.projection_ids[1], staging_id=receipt.projection_ids[2]))
        original = self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(c,
            pass_handle=handle, scope_id=self.scope))
        newer = self.successor(card)
        self.withdraw('u1')
        def human(c):
            fence.enter_security_admission(c, tenant_id=self.tenant)
            # Explicit fictional eligibility setup, not a timed model landing.
            self.assertEqual(c.execute('SELECT base FROM spine.cards WHERE tenant_id=%s AND card_id=%s',
                (self.tenant, card)).fetchone(), ('understanding',))
            self.assertEqual(c.execute("UPDATE spine.cards SET base='triage_review' "
                "WHERE tenant_id=%s AND card_id=%s AND base='understanding' RETURNING base",
                (self.tenant, card)).fetchall(), [('triage_review',)])
            self.ratify(c, card, actor='fictional-evidence-keeper',
                reason='Fictional historical-access qualification after actual human assessment.')
        self.owned(self.app, human)
        human_state = self.snapshot(card)
        self.assertEqual(human_state['card'], ('triaged', 'none', 'none'))
        self.assertEqual(human_state['head'], (newer.generation, newer.pass_id))
        human_event = self.owned(self.store, lambda c: c.execute(
            "SELECT staging_id,payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='claim.ratified'", (self.tenant, card)).fetchall())
        self.assertEqual(len(human_event), 1)
        self.assertEqual(human_event[0][1]['_actor'],
                         {'type': 'human', 'ref': 'fictional-evidence-keeper'})
        self.assertEqual(self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(c,
            pass_handle=handle, scope_id=self.scope)), original)
        self.assertEqual(self.snapshot(card), human_state)
        self.assertEqual(self.owned(self.store, lambda c: c.execute(
            "SELECT staging_id,payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='claim.ratified'", (self.tenant, card)).fetchall()), human_event)
        self.assertFalse(original.evidenced_gated_at_u1)
        self.assertEqual(original.unresolved_attempt_ids, ())
        print('Q5_UNIT ' + json.dumps(dict(case='historical_human_access', actual_ratification=True,
            current_head_is_newer=True, qualification_withdrawn=True, historical_basis_unchanged=True,
            human_delivery_claim=False)), flush=True)

    def test_tenant_role_scope_generation_and_typed_shapes_refuse_without_leakage(self):
        card, handle, _, observation = self.observation_case()
        publication = self.publication(observation)
        wrong_tenant = self.new_tenant(covered=True)
        with self.assertRaises(evidence.EvidenceUnavailable):
            self.owned(self.store, lambda c: evidence.read_fictional_publication(c,
                tenant_id=UUID(wrong_tenant), observation_id=observation.observation_id), tenant=wrong_tenant)
        with self.assertRaises(psycopg.Error) as caught:
            self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(c,
                pass_handle=handle, scope_id=uuid4()))
        self.assertEqual(caught.exception.sqlstate, '42501')
        self.assertEqual(caught.exception.diag.message_primary, 'Fictional attempt scope unavailable')
        other_dsn = make_conninfo(self.runner_dsn, user='attempt_fixture_other', password='fictional-attempt-other')
        with self.connect(other_dsn) as other:
            with self.assertRaises(psycopg.Error) as caught:
                self.owned(other, lambda c: evidence.read_fictional_publication(c,
                    tenant_id=UUID(self.tenant), observation_id=observation.observation_id))
            self.assertEqual(caught.exception.sqlstate, '42501')
            self.assertEqual(caught.exception.diag.message_primary, 'Fictional attempt scope unavailable')
        with self.assertRaises(evidence.EvidenceUnavailable):
            self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(c,
                pass_handle=replace(handle, generation=handle.generation+1), scope_id=self.scope))
        value = self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(c,
            pass_handle=handle, scope_id=self.scope))
        for altered in ({'causes': ('refusal','refusal')}, {'evidenced_gated_at_u1': 1},
                        {'runs': (('u1', uuid4()), ('u1', uuid4()))}):
            with self.subTest(shape=tuple(altered)):
                with self.assertRaises(evidence.EvidenceUnavailable):
                    replace(value, **altered)
        with self.assertRaises(evidence.EvidenceUnavailable):
            replace(publication, staging_id=uuid4())
        for limit in (0, 101, True):
            with self.subTest(limit=limit):
                with self.assertRaises(evidence.EvidenceUnavailable):
                    self.owned(self.store, lambda c: evidence.list_unpublished_fictional_observations(c,
                        tenant_id=UUID(self.tenant), scope_id=self.scope, limit=limit))
        self.assertEqual(self.publication(observation), publication)
        self.assertEqual(self.receipt(observation), {'status': 'pending'})

    def test_bounded_unpublished_scan_and_actual_transport_refusal_union(self):
        snapshots = [self.observation_case(), self.observation_case(mode='error_refusal')]
        ordered = self.owned(self.store, lambda c: c.execute(
            'SELECT observation_id FROM spine.inference_attempt_observations '
            'WHERE tenant_id=%s ORDER BY recorded_at,observation_id', (self.tenant,)).fetchall())
        expected = tuple(row[0] for row in ordered)
        self.assertEqual(set(expected), {row[3].observation_id for row in snapshots})
        first = self.owned(self.store, lambda c: evidence.list_unpublished_fictional_observations(c,
            tenant_id=UUID(self.tenant), scope_id=self.scope, limit=1))
        self.assertEqual(first, expected[:1])
        selected = next(row[3] for row in snapshots if row[3].observation_id==first[0])
        self.publication(selected)
        self.assertEqual(self.owned(self.store, lambda c: evidence.list_unpublished_fictional_observations(c,
            tenant_id=UUID(self.tenant), scope_id=self.scope, limit=1)), expected[1:])
        # Preserve the independent actual transport-error/refusal cause-union
        # witness. Such a final terminal is not eligible for ordered late data.
        card, _, handle, receipt = self.direct_case(mode='error_refusal')
        self.assertEqual(receipt.facts.outcome, 'transport_error')
        self.assertIsNone(receipt.late_observation)
        self.assertEqual(receipt.late_status, 'not_needed')
        self.assertTrue(receipt.facts.refusal_signals)
        basis = self.owned(self.store, lambda c: evidence.read_fictional_pass_queue_basis(c,
            pass_handle=handle, scope_id=self.scope))
        self.assertEqual(basis.causes, ('refusal', 'transport_error'))
        self.assertEqual(basis.steps_degraded, ('u1',))
        self.assertEqual(basis.unresolved_attempt_ids, (receipt.attempt_id,))
        self.assertTrue(basis.evidenced_gated_at_u1)
        self.assertNotIn('qualification_unavailable', basis.causes)
        self.assertEqual(basis.runs, ())
        # The second same-request prefix/final pair supplies the real later
        # refusal publication; its original verdict stays first_progress.
        _, late_handle, prefix_receipt, observation = snapshots[1]
        self.assertEqual(prefix_receipt.facts.refusal_signals, ())
        self.assertEqual(observation.facts.refusal_signals, ('anthropic_stop_reason_refusal',))
        publication = self.publication(observation)
        body = self.raw_publication(observation)[3]
        self.assertEqual(set(body), {'version','observation_id','attempt_id','settlement_id','run_id',
            'pass_id','step','original_outcome','observation_version','observed_at_ms','changed_facts',
            'usage_cursor','_actor'})
        self.assertEqual(body['original_outcome'], 'first_progress')
        self.assertEqual(publication.observation_id, observation.observation_id)
        self.assertEqual(set(body['changed_facts']),
            {'frame_count', 'stream_bytes', 'refusal_signals'})
        self.assertEqual(body['changed_facts']['frame_count'], observation.cursor.frame_count)
        self.assertEqual(body['changed_facts']['stream_bytes'], observation.facts.stream_bytes)
        self.assertNotIn('exit_code', body['changed_facts'])
        self.assertNotIn('error_code', body['changed_facts'])
        self.assertEqual(body['changed_facts']['refusal_signals'], ['anthropic_stop_reason_refusal'])
        self.assertEqual(body['usage_cursor'], observation.cursor.wire())
        self.assertEqual(body['observed_at_ms'], observation.observed_at_ms)
        self.assertEqual(body['attempt_id'], str(prefix_receipt.attempt_id))
        self.assertEqual(body['pass_id'], str(late_handle.pass_id))
        # Added facts are actual later wire observations, never delivery proof.
        print('Q5_UNIT ' + json.dumps(dict(case='bounded_scan_and_real_union', limit=1,
            causes=list(basis.causes), steps=list(basis.steps_degraded), additional_facts_invented=False,
            separate_transport_error_witness=True, genuine_later_original='first_progress')), flush=True)


def load_tests(loader, tests, pattern):
    return loader.suiteClass(EvidenceContracts(name) for name in METHODS)
