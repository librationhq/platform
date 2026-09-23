"""Disabled actual-owner publication integration witnesses; not qualified.

Requires Q5 candidate03, this packet's exact source and disposable fault SQL,
the existing whole fixture and an independently reviewed finite instrument.
Original model 6/30 and sweep 5-second clocks stay real. Callback bodies only
schedule/observe or inject explicitly named controls; product calls occur on
ordinary instrumented threads. No callbacks replace a callable or SQL result.

The poison-page case intentionally creates 33 real six-second prefix/final
observations. Its explicit between-case health reset is fixture population
construction, not an extra health sample or product recovery. A prospective
launcher must budget this cost and preserve every observed request/outcome.
"""
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timezone
import json
import sys
import threading
import time
import unittest
from uuid import UUID, uuid4

import psycopg
from psycopg.conninfo import make_conninfo
import appeal_security_fence as fence
import inference_attention_evidence as evidence
import inference_dispatch_composition as composition
import inference_observation_recovery as recovery
from inference_attention_contracts import EvidenceContracts
from inference_attention_publication_wire import PublicationRelay
from packages.spine import worker
from packages.spine.understand import pass_basis, pipeline

METHODS = ()


class PublicationRecoveryContracts(EvidenceContracts):
    def sweep(self, state=None, *, dsn=None):
        return recovery.sweep_fictional_publications(
            self.bundle.fictional_runtime._publication if state is None else state,
            persistence_dsn=self.runner_dsn if dsn is None else dsn,
            tenant_id=UUID(self.tenant), scope_id=self.scope)

    def page(self, *, after=None, limit=32):
        return self.owned(self.store, lambda c: evidence.page_unpublished_fictional_observations(c,
            tenant_id=UUID(self.tenant), scope_id=self.scope, after=after, limit=limit))

    def assert_publication(self, observation):
        value = self.owned(self.store, lambda c: evidence.read_fictional_publication(c,
            tenant_id=UUID(self.tenant), observation_id=observation.observation_id))
        self.assertIsNotNone(value)
        self.assertEqual(value.staging_id, observation.observation_id)
        self.assertEqual(self.owned(self.store, lambda c: c.execute(
            'SELECT count(*) FROM spine.inference_observation_publications WHERE tenant_id=%s AND observation_id=%s',
            (self.tenant, observation.observation_id)).fetchone()), (1,))
        self.assertEqual(self.owned(self.store, lambda c: c.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND staging_id=%s "
            "AND literal='understand.attempt_observed'", (self.tenant, observation.observation_id)).fetchone()), (1,))
        self.assertEqual(self.receipt(observation), {'status': 'pending'})
        return value

    def job(self, operation, release):
        result = {}
        def run():
            try:
                result['value'] = operation()
            except BaseException as exc:
                result['error'] = exc
        thread = threading.Thread(target=run, daemon=False)
        def cleanup():
            release.set()
            if thread.ident is not None:
                thread.join(8)
            self.assertFalse(thread.is_alive(), 'Publication fixture thread did not drain.')
        self.addCleanup(cleanup)
        thread.start()
        result['thread'] = thread
        return result

    def finish_job(self, result):
        result['thread'].join(8)
        self.assertFalse(result['thread'].is_alive())
        if 'error' in result:
            raise result['error']
        return result['value']

    @contextmanager
    def controls(self, trace, profile=None):
        with self.observed_pass(profile):
            previous, previous_thread = sys.gettrace(), threading.gettrace()
            sys.settrace(trace)
            threading.settrace(trace)
            try:
                yield
            finally:
                sys.settrace(previous)
                threading.settrace(previous_thread)

    def conclude_observed(self, handle):
        def write(c):
            basis = evidence.read_fictional_pass_queue_basis(c, pass_handle=handle, scope_id=self.scope)
            conclusion_id = uuid4()
            payload = {'steps_degraded': list(basis.steps_degraded),
                'gated_at_u1': basis.evidenced_gated_at_u1 is True, 'needs_operator': True,
                'build_failed': 'FictionalPublicationBoundary',
                '_actor': {'type': 'system_job', 'ref': 'understand.pipeline'}}
            if basis.causes:
                payload['cause'] = list(basis.causes)
            pass_basis.finish_pass(c, pass_handle=handle, run_refs=dict(basis.runs),
                literal='understand.pipeline_degraded', payload=payload,
                route='triage_review', conclusion_id=conclusion_id)
            return evidence.retain_fictional_pass_queue_basis(c, pass_handle=handle,
                scope_id=self.scope, conclusion_id=conclusion_id)
        return self.owned(self.store, write)

    def test_stored_receipt_and_fresh_worker_publish_historical_human_pass(self):
        card, handle, receipt, observation = self.observation_case()
        holder = composition.DispatchReceiptHolder()
        holder.receipt = receipt
        retained = pipeline._ReceiptRecovery(holder, UUID(card))
        phases = []
        def observe(frame, event, value, record):
            if event == 'call' and frame.f_code.co_name == 'owned' and frame.f_back is not None:
                if frame.f_back.f_code is pipeline._reconcile_receipt.__code__:
                    phases.append(frame.f_locals['write'])
        with self.observed_pass(observe):
            self.assertTrue(pipeline._reconcile_receipt(retained, persistence_dsn=self.runner_dsn))
        self.assertEqual(phases, [False], 'Actual first exact read must finish without a write arm.')
        self.assertEqual(holder.receipt, receipt)
        self.assertEqual(self.bundle.fictional_runtime._owner.receipts, {})
        self.conclude_observed(handle)
        newer = self.successor(card)
        self.owned(self.store, lambda c: self.conclude(c, newer, uuid4()))
        def ratify(c):
            fence.enter_security_admission(c, tenant_id=self.tenant)
            self.assertEqual(c.execute("UPDATE spine.cards SET base='triage_review' "
                "WHERE tenant_id=%s AND card_id=%s AND base='understanding' RETURNING base",
                (self.tenant, card)).fetchall(), [('triage_review',)])
            self.ratify(c, card, actor='fictional-publication-keeper',
                reason='Fictional human responsibility before historical observation publication.')
        self.owned(self.app, ratify)
        before = self.original_attempt_image(card)
        human = self.owned(self.store, lambda c: c.execute(
            "SELECT staging_id,payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='claim.ratified'", (self.tenant, card)).fetchall())
        self.assertEqual(len(human), 1)
        self.assertEqual(before['card'], ('triaged', 'none', 'none'))
        self.withdraw('u1')
        # A new actual bundle has no old receipt/cursor memory.
        fresh = self.owned(self.store, lambda c: worker.assemble_understanding(c,
            host='127.0.0.1', port=9890, fictional_scope_id=self.scope, window_at=self.bundle.window_at))
        self.assertIsNot(fresh.fictional_runtime, self.bundle.fictional_runtime)
        self.assertEqual(fresh.fictional_runtime._owner.receipts, {})
        status = {}
        with self.observed_pass():
            result = worker._understand(self.runner, tenant_id=self.tenant, understanding=fresh,
                now=datetime.now(timezone.utc), draft_dsn=self.runner_dsn, publication_status=status)
        self.assertEqual(result, {'understood': 0, 'recovered': 0, 'drafted': 0, 'to_a_human': 0, 'failures': []})
        self.assertEqual((status['visited'], status['confirmed']), (1, 1))
        self.assertEqual(status['items'], [{'observation_id': str(observation.observation_id), 'status': 'published'}])
        self.assert_publication(observation)
        self.assertEqual(self.original_attempt_image(card), before)
        self.assertEqual(self.owned(self.store, lambda c: c.execute(
            "SELECT staging_id,payload FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
            "AND literal='claim.ratified'", (self.tenant, card)).fetchall()), human)
        self.assertEqual(self.sweep()['status'], 'empty_at_scan')
        self.assertEqual(self.original_attempt_image(card), before)

    def test_lost_real_commit_ack_is_read_back_with_same_id_without_extra_call(self):
        card, _, _, observation = self.observation_case()
        before = self.original_attempt_image(card)
        with self.peer_scope():
            relay = PublicationRelay(UUID(self.tenant), observation.observation_id)
            self.peers.append(relay)
            result = self.sweep(dsn=make_conninfo(self.runner_dsn, port=9891))
            self.assertTrue(relay.hit.wait(1))
            self.assertEqual(len(relay.commits), 1)
            self.assertEqual((relay.selected['tag'], relay.selected['ready'], relay.selected['dropped']),
                             ('COMMIT', 'I', True))
            self.assertEqual(relay.selected['ids'], (self.tenant, str(observation.observation_id)))
        self.assertEqual(result['items'], [{'observation_id': str(observation.observation_id),
                                          'status': 'confirmed_after_uncertainty'}])
        self.assertEqual((result['visited'], result['confirmed'], result['cleanup']), (1, 1, 'confirmed'))
        value = self.assert_publication(observation)
        self.assertEqual(self.sweep()['status'], 'empty_at_scan')
        self.assertEqual(self.assert_publication(observation), value)
        self.assertEqual(self.original_attempt_image(card), before)

    def test_busy_sweep_and_two_separate_publishers_keep_one_association(self):
        card, _, _, observation = self.observation_case()
        before = self.original_attempt_image(card)
        state = recovery.PublicationRecovery()
        held, release = threading.Event(), threading.Event()
        reads = []
        def observe(frame, event, value, record):
            if (event == 'return' and frame.f_code is recovery._owned.__code__
                    and frame.f_locals.get('visiting') is not None
                    and frame.f_locals['state'] is state and not reads):
                self.assertIsNone(value)
                self.assertIsNone(state._connection)
                reads.append(True)
                held.set()
                self.assertTrue(release.wait(3))
        with self.observed_pass(observe):
            job = self.job(lambda: self.sweep(state), release)
            self.assertTrue(held.wait(3))
            busy = self.sweep(state)
            self.assertEqual((busy['status'], busy['visited']), ('busy', 0))
            # A different process-like state can publish the same observed ID
            # while the first state holds only its scheduling mutex.
            concurrent = self.sweep(recovery.PublicationRecovery())
            self.assertEqual(concurrent['confirmed'], 1)
            release.set()
            result = self.finish_job(job)
        self.assertEqual(result['confirmed'], 1)
        self.assertEqual(reads, [True])
        self.assert_publication(observation)
        self.assertEqual(self.original_attempt_image(card), before)
        self.assertIsNone(state._connection)

    def test_worker_publishes_before_an_actual_active_recovery_owner_returns_backpressure(self):
        card, _, _, observation = self.observation_case()
        before = self.original_attempt_image(card)
        runtime = self.bundle.fictional_runtime
        held, release = threading.Event(), threading.Event()
        injected = []
        # Hold the actual reconciliation function after its real lock-protected
        # active assignment. No ready, active, debt or result bit is fabricated.
        def trace(frame, event, value):
            if frame.f_code is pipeline.reconcile_fictional_runtime.__code__:
                if event == 'line' and frame.f_locals.get('owner') is runtime._owner:
                    if runtime._owner.active and not injected:
                        injected.append(True)
                        held.set()
                        self.assertTrue(release.wait(3))
                return trace
            return None
        with self.controls(trace):
            job = self.job(lambda: pipeline.reconcile_fictional_runtime(runtime,
                persistence_dsn=self.runner_dsn, tenant_id=self.tenant), release)
            self.assertTrue(held.wait(3))
            status = {}
            result = worker._understand(self.runner, tenant_id=self.tenant,
                understanding=self.bundle, now=datetime.now(timezone.utc),
                draft_dsn=self.runner_dsn, publication_status=status)
            self.assertTrue(result['captured_backpressure'])
            self.assertEqual(result['pending_evidence'][0]['status'], 'runtime_busy')
            self.assertEqual(status['confirmed'], 1)
            release.set()
            self.assertEqual(self.finish_job(job), ())
        self.assert_publication(observation)
        self.assertEqual(self.original_attempt_image(card), before)

    def test_close_refusal_keeps_exact_connection_and_next_entry_closes_before_new_work(self):
        card, _, _, observation = self.observation_case()
        before = self.original_attempt_image(card)
        state = recovery.PublicationRecovery()
        refused = []
        def trace(frame, event, value):
            if (event == 'call' and frame.f_code is psycopg.Connection.close.__code__
                    and frame.f_locals['self'] is state._connection and not refused):
                refused.append(state._connection)
                raise RuntimeError('Fictional publication close-entry fault')
            return trace if frame.f_code is psycopg.Connection.close.__code__ else None
        with self.controls(trace):
            result = self.sweep(state)
        self.assertEqual(len(refused), 1)
        self.assertIs(state._connection, refused[0])
        self.assertFalse(refused[0].closed)
        self.assertEqual((result['status'], result['visited'], result['cleanup']),
                         ('scan_unavailable', 0, 'unconfirmed'))
        again = self.sweep(state)
        self.assertTrue(refused[0].closed)
        self.assertIsNone(state._connection)
        self.assertEqual((again['confirmed'], again['cleanup']), (1, 'confirmed'))
        self.assert_publication(observation)
        self.assertEqual(self.original_attempt_image(card), before)

    def test_first_process_control_survives_secondary_close_control_and_retains_own_connection(self):
        card, _, _, observation = self.observation_case()
        before = self.original_attempt_image(card)
        state = recovery.PublicationRecovery()
        first = SystemExit('Fictional original publication read interruption')
        second = KeyboardInterrupt('Fictional secondary owned-close interruption')
        first_hits, close_hits = [], []
        def trace(frame, event, value):
            if event == 'call' and frame.f_code is evidence.read_fictional_publication.__code__:
                first_hits.append(first)
                raise first
            return None
        def closing(frame, event, value):
            if (event == 'call' and frame.f_code is psycopg.Connection.close.__code__
                    and frame.f_locals['self'] is state._connection and not close_hits):
                close_hits.append(state._connection)
                raise second
            return closing if frame.f_code is psycopg.Connection.close.__code__ else None
        def observe(frame, event, value, record):
            if (event == 'call' and frame.f_code is recovery._close_owned.__code__
                    and frame.f_locals.get('primary') is first):
                sys.settrace(closing)
        with self.controls(trace, observe):
            with self.assertRaises(SystemExit) as caught:
                self.sweep(state)
        self.assertIs(caught.exception, first)
        self.assertEqual(first_hits, [first])
        self.assertEqual(len(close_hits), 1)
        self.assertIs(state._connection, close_hits[0])
        self.assertFalse(close_hits[0].closed)
        self.assertEqual(state._after.observation_id, observation.observation_id)
        result = self.sweep(state)
        self.assertTrue(close_hits[0].closed)
        self.assertIsNone(state._connection)
        self.assertTrue(result['wrapped'])
        self.assertEqual(result['confirmed'], 1)
        self.assert_publication(observation)
        self.assertEqual(self.original_attempt_image(card), before)

    def test_shared_budget_never_skips_unvisited_page_tail(self):
        snapshots = [self.observation_case(), self.observation_case()]
        expected = self.page()
        state = recovery.PublicationRecovery()
        held = []
        def observe(frame, event, value, record):
            if (event == 'return' and frame.f_code is recovery._visit.__code__ and not held):
                held.append(frame.f_locals['key'])
                # Actual elapsed time exhausts the real shared budget. No clock
                # or deadline mutation, and this is not a product-latency claim.
                remaining = frame.f_locals['deadline'] - time.monotonic()
                if remaining > 0:
                    time.sleep(remaining + .02)
        before = [self.original_attempt_image(v[0]) for v in snapshots]
        with self.observed_pass(observe):
            first = self.sweep(state)
        self.assertEqual((first['status'], first['visited'], first['confirmed']),
                         ('budget_exhausted', 1, 1))
        self.assertEqual(state._after, expected[0])
        self.assertEqual(self.page(), expected[1:])
        again = self.sweep(state)
        self.assertEqual((again['visited'], again['confirmed']), (1, 1))
        for prior, row in zip(before, snapshots):
            self.assert_publication(row[3])
            self.assertEqual(self.original_attempt_image(row[0]), prior)

    def test_poison_page_advances_and_wrap_retries_old_debt_without_erasure(self):
        snapshots = []
        for index in range(33):
            if index:
                # Explicit fixture-population reset between genuine real-wire
                # observations; never assert 33 natural breaker admissions.
                self.admin.execute("UPDATE spine.provider_health SET outcomes='[]'::jsonb,opened_at=NULL,probing=false,"
                    'probe_tenant_id=NULL,probe_attempt_id=NULL,probe_nonce=NULL,probe_acquired_at=NULL,'
                    "updated_at=clock_timestamp() WHERE provider='anthropic'")
            snapshots.append(self.observation_case())
        all_keys = self.page(limit=100)
        self.assertEqual(len(all_keys), 33)
        self.assertEqual(tuple(k.observation_id for k in all_keys),
            self.owned(self.store, lambda c: evidence.list_unpublished_fictional_observations(c,
                tenant_id=UUID(self.tenant), scope_id=self.scope, limit=100)))
        self.assertEqual(self.page(after=all_keys[31]), all_keys[32:])
        for key in all_keys[:32]:
            self.admin.execute('INSERT INTO spine.publication_recovery_faults VALUES(%s,%s)',
                               (self.tenant, key.observation_id))
        state = recovery.PublicationRecovery()
        visited, results = [], []
        before = [self.original_attempt_image(v[0]) for v in snapshots]
        # At most eight invocations. Actual per-owner cost may require several
        # five-second pages; each preserves the exact next unvisited key.
        for _ in range(8):
            result = self.sweep(state)
            results.append(result)
            visited.extend(UUID(item['observation_id']) for item in result['items'])
            if all_keys[-1].observation_id in visited:
                break
        self.assertIn(all_keys[-1].observation_id, visited)
        self.assertEqual(visited[:33], [key.observation_id for key in all_keys])
        self.assertTrue(all(item['status'] == 'refused' for result in results
            for item in result['items'] if UUID(item['observation_id']) != all_keys[-1].observation_id))
        self.assertEqual(self.page(limit=100), all_keys[:32], 'Refused rows remain durable debt.')
        last = next(v[3] for v in snapshots if v[3].observation_id == all_keys[-1].observation_id)
        self.assert_publication(last)
        self.admin.execute('DELETE FROM spine.publication_recovery_faults WHERE tenant_id=%s', (self.tenant,))
        confirmed = set()
        for _ in range(8):
            result = self.sweep(state)
            confirmed.update(UUID(item['observation_id']) for item in result['items']
                             if item['status'] in ('published', 'already_published', 'confirmed_after_uncertainty'))
            if len(confirmed) == 32:
                break
        self.assertEqual(confirmed, {key.observation_id for key in all_keys[:32]})
        self.assertEqual(self.page(), ())
        self.assertEqual(self.sweep(state)['status'], 'empty_at_scan')
        for prior, row in zip(before, snapshots):
            self.assert_publication(row[3])
            self.assertEqual(self.original_attempt_image(row[0]), prior)
        print('PUBLICATION_RECOVERY '+json.dumps(dict(case='poison_page', real_observations=33,
            page_size=32, original_ids_preserved=True, later_valid_reached=True,
            old_refusals_revisited=True, new_post_during_sweep=False, human_delivery=False)), flush=True)


PROPOSED_METHODS = tuple(name for name in PublicationRecoveryContracts.__dict__ if name.startswith('test_'))


def load_tests(loader, tests, pattern):
    raise RuntimeError('Publication recovery remains disabled pending exact independent selection review.')
