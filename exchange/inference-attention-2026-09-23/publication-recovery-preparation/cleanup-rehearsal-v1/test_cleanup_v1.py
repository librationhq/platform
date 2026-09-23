"""Disabled real-connection cleanup-only witnesses; no worker integration.

Uses candidate02 evidence, this recovery successor and existing UNIT-v4
fixture/SQL. No provider is invoked by these own methods. Real sweep entry
creates each retained connection; trace faults occur at actual close entry or
return and never replace SQL, connection objects or the closed property.
An exact independent finite instrument must select only these methods.
"""
from contextlib import contextmanager
import sys
import threading
import unittest
from uuid import UUID

import psycopg
import inference_attention_evidence as evidence
import inference_dispatch_composition as composition
import inference_observation_recovery as recovery
from inference_attention_contracts import EvidenceContracts

METHODS = ('test_fresh_status_and_exact_type_validation_start_no_work', 'test_busy_actual_sweep_keeps_its_connection_until_its_owner_closes', 'test_failed_close_retains_exact_connection_then_retry_is_fresh', 'test_actual_closed_connection_clears_custody_but_first_result_keeps_error', 'test_original_caller_control_survives_secondary_close_control', 'test_new_cleanup_control_propagates_exactly_and_mutex_is_released')


class PublicationCleanupContracts(EvidenceContracts):
    @contextmanager
    def trace_fault(self, trace):
        prior, prior_thread = sys.gettrace(), threading.gettrace()
        self.assertIsNone(prior)
        self.assertIsNone(prior_thread)
        sys.settrace(trace)
        threading.settrace(trace)
        try:
            yield
        finally:
            sys.settrace(prior)
            threading.settrace(prior_thread)

    @contextmanager
    def no_new_work(self):
        forbidden = tuple(fn.__code__ for fn in (
            recovery.sweep_fictional_publications, recovery._owned, recovery._visit,
            composition._DeadlineConnection.open, psycopg.Connection.execute,
            evidence.upper_unpublished_fictional_observation,
            evidence.page_unpublished_fictional_observations,
            evidence.read_fictional_publication, evidence.publish_fictional_observation))
        hits = []
        prior, prior_thread = sys.getprofile(), threading.getprofile()
        self.assertIsNotNone(prior)
        self.assertIs(prior, prior_thread)
        def observe(frame, event, value):
            prior(frame, event, value)
            if event == 'call' and any(frame.f_code is code for code in forbidden):
                hits.append(frame.f_code.co_name)
                raise AssertionError('Cleanup attempted new work.')
        sys.setprofile(observe)
        threading.setprofile(observe)
        try:
            yield
        finally:
            intact = sys.getprofile() is observe and threading.getprofile() is observe
            sys.setprofile(prior)
            threading.setprofile(prior_thread)
            self.assertTrue(intact)
        self.assertEqual(hits, [])

    def sweep(self, state):
        return recovery.sweep_fictional_publications(state, persistence_dsn=self.runner_dsn,
            tenant_id=UUID(self.tenant), scope_id=self.scope)

    def retained(self):
        state = recovery.PublicationRecovery()
        retained = []
        def trace(frame, event, value):
            if (event == 'call' and frame.f_code is psycopg.Connection.close.__code__
                    and frame.f_locals['self'] is state._connection and not retained):
                retained.append(state._connection)
                raise RuntimeError('Fictional initial close-entry fault')
            return trace if frame.f_code is psycopg.Connection.close.__code__ else None
        with self.trace_fault(trace):
            result = self.sweep(state)
        self.assertEqual(len(retained), 1)
        conn = retained[0]
        self.addCleanup(conn.close)
        self.assertIs(state._connection, conn)
        self.assertFalse(conn.closed)
        self.assertEqual((result['status'], result['visited'], result['cleanup']),
                         ('scan_unavailable', 0, 'unconfirmed'))
        self.assertEqual(state._binding, (UUID(self.tenant), self.scope))
        return state, conn

    def test_fresh_status_and_exact_type_validation_start_no_work(self):
        state = recovery.PublicationRecovery()
        with self.no_new_work():
            self.assertEqual(recovery.cleanup_fictional_publications(state),
                {'status': 'cleanup_confirmed', 'cleanup': 'confirmed', 'connection_retained': False})
            self.assertEqual(recovery.cleanup_fictional_publications(object()),
                {'status': 'configuration_refused', 'cleanup': 'unavailable'})
            self.assertEqual(recovery.cleanup_fictional_publications(state, primary='not an exception'),
                {'status': 'configuration_refused', 'cleanup': 'unavailable'})
        self.assertIsNone(state._binding)
        self.assertIsNone(state._after)
        self.assertIsNone(state._upper)

    def test_busy_actual_sweep_keeps_its_connection_until_its_owner_closes(self):
        state = recovery.PublicationRecovery()
        held, release = threading.Event(), threading.Event()
        seen, outcome = [], {}
        def trace(frame, event, value):
            if (event == 'call' and frame.f_code is evidence.upper_unpublished_fictional_observation.__code__
                    and not seen):
                seen.append(state._connection)
                held.set()
                if not release.wait(4):
                    raise AssertionError('Actual sweep owner was not released.')
            return None
        def run():
            try:
                outcome['value'] = self.sweep(state)
            except BaseException as exc:
                outcome['error'] = exc
        thread = threading.Thread(target=run, daemon=False)
        def cleanup():
            release.set()
            if thread.ident is not None:
                thread.join(8)
            self.assertFalse(thread.is_alive())
        self.addCleanup(cleanup)
        with self.trace_fault(trace):
            thread.start()
            try:
                self.assertTrue(held.wait(3))
                self.assertIs(state._connection, seen[0])
                self.assertFalse(seen[0].closed)
                with self.no_new_work():
                    self.assertEqual(recovery.cleanup_fictional_publications(state),
                        {'status': 'busy', 'cleanup': 'owned_by_active_sweep'})
                self.assertIs(state._connection, seen[0])
                self.assertFalse(seen[0].closed)
            finally:
                release.set()
            thread.join(8)
        self.assertFalse(thread.is_alive())
        if 'error' in outcome:
            raise outcome['error']
        self.assertEqual(outcome['value']['status'], 'empty_at_scan')
        self.assertTrue(seen[0].closed)
        self.assertIsNone(state._connection)
        with self.no_new_work():
            self.assertEqual(recovery.cleanup_fictional_publications(state)['status'], 'cleanup_confirmed')

    def test_failed_close_retains_exact_connection_then_retry_is_fresh(self):
        state, conn = self.retained()
        original_keys = (state._binding, state._after, state._upper)
        hits = []
        def trace(frame, event, value):
            if event == 'call' and frame.f_code is psycopg.Connection.close.__code__ and frame.f_locals['self'] is conn:
                hits.append(conn)
                raise RuntimeError('Fictional explicit cleanup close-entry fault')
            return None
        with self.trace_fault(trace), self.no_new_work():
            failed = recovery.cleanup_fictional_publications(state)
        self.assertEqual(hits, [conn])
        self.assertEqual(failed, {'status': 'cleanup_unconfirmed', 'cleanup': 'unconfirmed',
            'connection_retained': True, 'error_kind': 'RuntimeError'})
        self.assertIs(state._connection, conn)
        self.assertFalse(conn.closed)
        with self.no_new_work():
            fresh = recovery.cleanup_fictional_publications(state)
        self.assertTrue(conn.closed)
        self.assertIsNone(state._connection)
        self.assertEqual(fresh, {'status': 'cleanup_confirmed', 'cleanup': 'confirmed', 'connection_retained': False})
        self.assertEqual((state._binding, state._after, state._upper), original_keys)
        self.assertEqual(failed['status'], 'cleanup_unconfirmed', 'Prior result is not rewritten.')

    def test_actual_closed_connection_clears_custody_but_first_result_keeps_error(self):
        state, conn = self.retained()
        hits = []
        def trace(frame, event, value):
            if frame.f_code is psycopg.Connection.close.__code__ and frame.f_locals['self'] is conn:
                if event == 'return':
                    hits.append(conn.closed)
                    raise RuntimeError('Fictional post-close return fault')
                return trace
            return None
        with self.trace_fault(trace), self.no_new_work():
            failed = recovery.cleanup_fictional_publications(state)
        self.assertEqual(hits, [True])
        self.assertTrue(conn.closed)
        self.assertIsNone(state._connection)
        self.assertEqual(failed, {'status': 'cleanup_unconfirmed', 'cleanup': 'unconfirmed',
            'connection_retained': False, 'error_kind': 'RuntimeError'})
        with self.no_new_work():
            self.assertEqual(recovery.cleanup_fictional_publications(state),
                {'status': 'cleanup_confirmed', 'cleanup': 'confirmed', 'connection_retained': False})

    def test_original_caller_control_survives_secondary_close_control(self):
        state, conn = self.retained()
        first = KeyboardInterrupt('Fictional original caller control')
        second = SystemExit('Fictional secondary close control')
        hits, statuses = [], []
        def trace(frame, event, value):
            if event == 'call' and frame.f_code is psycopg.Connection.close.__code__ and frame.f_locals['self'] is conn:
                hits.append(second)
                raise second
            return None
        with self.assertRaises(KeyboardInterrupt) as caught:
            try:
                raise first
            except BaseException as primary:
                with self.trace_fault(trace), self.no_new_work():
                    statuses.append(recovery.cleanup_fictional_publications(state, primary=primary))
                raise
        self.assertIs(caught.exception, first)
        self.assertEqual(hits, [second])
        self.assertEqual(statuses, [{'status': 'cleanup_unconfirmed', 'cleanup': 'unconfirmed',
            'connection_retained': True, 'error_kind': 'SystemExit'}])
        self.assertIs(state._connection, conn)
        self.assertFalse(conn.closed)
        with self.no_new_work():
            self.assertEqual(recovery.cleanup_fictional_publications(state)['status'], 'cleanup_confirmed')
        self.assertTrue(conn.closed)

    def test_new_cleanup_control_propagates_exactly_and_mutex_is_released(self):
        for primary in (None, RuntimeError('Fictional ordinary caller error')):
            with self.subTest(primary=type(primary).__name__):
                state, conn = self.retained()
                control = SystemExit('Fictional new close control')
                hits = []
                def trace(frame, event, value):
                    if event == 'call' and frame.f_code is psycopg.Connection.close.__code__ and frame.f_locals['self'] is conn:
                        hits.append(control)
                        raise control
                    return None
                with self.trace_fault(trace), self.no_new_work():
                    with self.assertRaises(SystemExit) as caught:
                        recovery.cleanup_fictional_publications(state, primary=primary)
                self.assertIs(caught.exception, control)
                self.assertEqual(hits, [control])
                self.assertIs(state._connection, conn)
                self.assertFalse(conn.closed)
                with self.no_new_work():
                    self.assertEqual(recovery.cleanup_fictional_publications(state)['status'], 'cleanup_confirmed')
                self.assertTrue(conn.closed)


PROPOSED_METHODS = tuple(name for name in PublicationCleanupContracts.__dict__ if name.startswith('test_'))


def load_tests(loader, tests, pattern):
    return loader.suiteClass(PublicationCleanupContracts(name) for name in METHODS)
