"""Unselected T2 database witnesses; no runtime authorization or claimed result.

Requires the independently reviewed whole fixture, this candidate's exact SQL,
its narrow fictional grants, exact profile guard and a new finite selection.
Inherited whole journeys are NOT a proposed suite here. The source-v6 worker
cannot meet the new deferred retention constraint until root integration exists.
These four methods exercise actual intake/capture/pass/owned DB helpers only.
Publication/refusal/cleanup concurrency journeys remain required in PLAN.md.
"""
from uuid import UUID, uuid4

import psycopg
import inference_attention_evidence as evidence
from inference_whole_pass_contracts import WholePassContracts
from packages.spine.understand import pass_basis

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


def load_tests(loader, tests, pattern):
    raise RuntimeError('Disabled draft; requires exact independent preparation/instrument review.')
