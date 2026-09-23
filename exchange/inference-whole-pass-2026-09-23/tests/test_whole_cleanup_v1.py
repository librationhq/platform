"""Actual-thread/SQL cleanup discriminators; external reviewed selection required.

The root authors this file only. Bound code-entry/return observations schedule
real threads and inject explicitly named process controls. They do not replace
product functions, clocks, receipts, database results or ready publications.
"""
from contextlib import contextmanager
import json
import logging
import sys
import threading
import time
import unittest

import psycopg
from inference_whole_pass_contracts import WholePassContracts
import inference_dispatch_composition as composition
from packages.spine import worker
from packages.spine.understand import pipeline

METHODS = ('test_ready_child_control_survives_delayed_interpreter_exit_once', 'test_missing_exit_witness_retains_work_until_actual_sentinel_is_restored', 'test_concurrent_reconciliation_cannot_take_an_active_pass_owner', 'test_late_cancelled_child_control_is_delivered_once_on_reconciliation', 'test_worker_exit_refreshes_pending_after_its_actual_lease_connection_closes', 'test_worker_preserves_first_control_when_shutdown_logging_raises_second')


class WholeCleanupContracts(WholePassContracts):
    @contextmanager
    def scheduled(self, profile=None, trace=None, *, shutdown=False):
        # The base keeps its forbidden-call observations and restores both
        # profile families. This extra trace is a declared scheduling/control
        # instrument, distinct from its passive SQL-exception observation.
        with self.observed_pass(profile, shutdown=shutdown) as observed:
            prior, prior_thread = sys.gettrace(), threading.gettrace()
            if trace is not None:
                sys.settrace(trace)
                threading.settrace(trace)
            try:
                yield observed
            finally:
                sys.settrace(prior)
                threading.settrace(prior_thread)

    def wait_for(self, predicate, *, seconds=10):
        deadline = time.monotonic() + seconds
        while not predicate():
            if time.monotonic() >= deadline:
                self.fail('Declared cleanup scheduling bound expired.')
            time.sleep(.01)

    def release_and_observe(self, release, slots):
        release.set()
        for slot in slots.values():
            self.wait_for(lambda s=slot: s.ready.is_set())
            sentinel = slot.termination_lock
            if sentinel is not None:
                # Never join or acquire a privately owned product sentinel.
                self.wait_for(lambda lock=sentinel: not lock.locked())

    def reconcile(self):
        return pipeline.reconcile_fictional_runtime(self.bundle.fictional_runtime,
            persistence_dsn=self.runner_dsn, tenant_id=self.tenant)

    def health_rows(self):
        return self.admin.execute('SELECT provider,outcomes,opened_at,probing,'
            'probe_tenant_id,probe_attempt_id,probe_nonce,probe_acquired_at '
            'FROM spine.provider_health ORDER BY provider').fetchall()

    def assert_lease_released(self, card):
        with self.connect(self.runner_dsn) as other:
            key = 'understand:' + self.tenant + ':' + card
            self.assertTrue(other.execute('SELECT pg_try_advisory_lock(hashtextextended(%s,0))',
                                          (key,)).fetchone()[0])
            self.assertTrue(other.execute('SELECT pg_advisory_unlock(hashtextextended(%s,0))',
                                          (key,)).fetchone()[0])

    def test_ready_child_control_survives_delayed_interpreter_exit_once(self):
        card, _ = self.new_card()
        peer = self.peer()
        original = SystemExit('fictional completed-child interruption')
        release, held = threading.Event(), threading.Event()
        slots, injected, durations, holds = {}, [], [], []
        self.addCleanup(release.set)

        def trace(frame, event, value):
            if frame.f_code is composition.dispatch_fictional_attempt.__code__:
                if event == 'return' and not injected:
                    holder = frame.f_locals.get('receipt_holder')
                    if holder is not None and holder.receipt is not None:
                        injected.append(holder.receipt)
                        raise original
                return trace
            return None

        def observe(frame, event, value, record):
            if frame.f_code is pipeline._run_durable_stage.__code__ and event == 'call':
                slot = frame.f_locals['slot']
                slots[threading.get_ident()] = slot
            if frame.f_code is threading.Thread._delete.__code__ and event == 'call':
                slot = slots.get(threading.get_ident())
                if slot is not None:
                    ready_at_exit = slot.ready.is_set()
                    held.set()
                    holds.append((ready_at_exit, release.wait(25)))
            if frame.f_code is pipeline._launch_durable_slot.__code__ and event == 'return':
                # Ensure the parent's initial waiting loop sees a ready child;
                # otherwise that earlier loop could conceal the reviewed bug.
                self.assertTrue(frame.f_locals['slot'].ready.wait(10))
                self.assertTrue(held.wait(10))
            if frame.f_code is pipeline._finish_durable_thread.__code__:
                if event == 'call':
                    durations.append([time.monotonic(), None, frame.f_locals['deadline']])
                elif event == 'return':
                    durations[-1][1] = time.monotonic()

        try:
            with self.scheduled(observe, trace) as observed:
                with self.assertRaises(SystemExit) as caught:
                    self.invoke(card, public=False)
            self.assertIs(caught.exception, original)
            self.assertEqual(len(injected), 1)
            self.assertEqual(len(slots), 1)
            slot = next(iter(slots.values()))
            self.assertIs(slot.error, original)
            self.assertTrue(slot.control_observed)
            self.assertTrue(slot.ready.is_set())
            self.assertTrue(slot.termination_lock.locked())
            self.assertFalse(slot.collected)
            self.assertIs(slot.holder.receipt, injected[0])
            pending = pipeline.fictional_recovery_status(self.bundle.fictional_runtime)
            self.assertTrue(any(p['attempt_id'] == str(slot.attempt_id)
                and p['status'] == 'launch_or_cleanup_unconfirmed' for p in pending))
            self.assertEqual(len(durations), 1)
            cleanup_seconds = durations[0][1] - durations[0][0]
            self.assertGreaterEqual(durations[0][1], durations[0][2] - .03)
            self.assertLess(durations[0][1] - durations[0][2], 1)
            self.assertLess(cleanup_seconds, 6.0)
            self.assert_lease_released(card)
            requests, terminals, health = dict(peer.requests), self.terminal_rows(card), self.health_rows()
            started = time.monotonic()
            # A real next worker entry services recovery first and must neither
            # replay the handled control nor start a new pass while it is held.
            with self.scheduled():
                out = self.worker_once()
            self.assertTrue(out['captured_backpressure'])
            self.assertLess(time.monotonic() - started, 6.0)
            self.assertEqual(peer.requests, requests)
            self.assertEqual(self.terminal_rows(card), terminals)
            self.assertEqual(self.health_rows(), health)
        finally:
            self.release_and_observe(release, slots)
        with self.scheduled():
            self.assertEqual(self.reconcile(), ())
            self.assertEqual(self.reconcile(), ())
        self.assertEqual(peer.requests, requests)
        self.assertEqual(self.terminal_rows(card), terminals)
        self.assertEqual(self.health_rows(), health)
        self.assertEqual(holds, [(True, True)])
        print('WHOLE_CLEANUP ' + json.dumps(dict(case='ready_child_control',
            exact_control=True, shared_cleanup_seconds=cleanup_seconds,
            next_worker_backpressured=True, replayed_control=False)), flush=True)

    def test_missing_exit_witness_retains_work_until_actual_sentinel_is_restored(self):
        card, _ = self.new_card()
        peer = self.peer()
        selected = []

        def observe(frame, event, value, record):
            if frame.f_code is pipeline._finish_durable_thread.__code__ and event == 'call' and not selected:
                slot = frame.f_locals['slot']
                self.assertTrue(slot.ready.is_set())
                self.assertIsNotNone(slot.termination_lock)
                selected.append((slot, slot.termination_lock))
                # Explicit metadata-loss injection. The real sentinel is saved
                # unchanged and restored below. No ready/result/receipt is made
                # up, and this is not a claim about another Python runtime.
                slot.termination_lock = None

        try:
            with self.scheduled(observe):
                result = self.invoke(card, public=False)
            self.assertEqual(len(selected), 1)
            slot, sentinel = selected[0]
            self.assertFalse(slot.collected)
            self.assertEqual(result['route'], 'triage_review')
            self.assertIn(str(slot.attempt_id), result['recovery_attempt_ids'])
            self.assertEqual(set(peer.requests), {'u1'})
            self.assert_lease_released(card)
            before = (dict(peer.requests), self.terminal_rows(card), self.health_rows())
            with self.scheduled():
                self.assertTrue(self.worker_once()['captured_backpressure'])
            self.assertEqual((peer.requests, self.terminal_rows(card), self.health_rows()), before)
        finally:
            for slot, sentinel in selected:
                slot.termination_lock = sentinel
                self.wait_for(lambda lock=sentinel: not lock.locked())
        with self.scheduled():
            self.assertEqual(self.reconcile(), ())
            self.assertEqual(self.reconcile(), ())
        self.assertEqual((peer.requests, self.terminal_rows(card), self.health_rows()), before)
        print('WHOLE_CLEANUP ' + json.dumps(dict(case='missing_exit_witness',
            injected_metadata_loss=True,
            exact_sentinel_restored=True, extra_posts=0)), flush=True)

    def test_concurrent_reconciliation_cannot_take_an_active_pass_owner(self):
        card, _ = self.new_card()
        peer = self.peer()
        release, entered, acknowledged, done = (threading.Event() for _ in range(4))
        held, calls = [], {}
        self.addCleanup(release.set)

        def observe(frame, event, value, record):
            if (frame.f_code is pipeline._run_durable_stage.__code__ and event == 'call'
                    and frame.f_locals['step'] == 'u1'):
                entered.set()
                held.append(release.wait(10))
            if (frame.f_code is pipeline._launch_durable_slot.__code__ and event == 'return'
                    and frame.f_locals['step'] == 'u1'):
                acknowledged.set()

        def work():
            try:
                calls['result'] = self.invoke(card, public=False)
            except BaseException as exc:
                calls['error'] = exc
            finally:
                done.set()

        owner = self.bundle.fictional_runtime._owner
        def snapshot_owner():
            with owner.lock:
                return (owner.active, tuple(owner.receipts), tuple((key, id(round_owner),
                    tuple((step, id(slot), slot.attempt_id) for step, slot in round_owner.slots.items()))
                    for key, round_owner in owner.rounds.items()))

        # This test-owned caller thread is distinct from every private product
        # child. Reconciliation below runs normally on the main test thread,
        # outside instrumentation callbacks, with its forbidden-call guard on.
        with self.scheduled(observe):
            caller = threading.Thread(target=work, name='fictional-whole-pass-caller', daemon=False)
            caller.start()
            try:
                self.assertTrue(entered.wait(5))
                self.assertTrue(acknowledged.wait(5))
                before = snapshot_owner()
                self.assertTrue(before[0])
                self.assertEqual(len(before[2]), 1)
                self.assertEqual(peer.requests, {})
                started = time.monotonic()
                status = self.reconcile()
                self.assertLess(time.monotonic() - started, 1)
                self.assertEqual(len(status), 1)
                self.assertEqual(status[0]['status'], 'runtime_busy')
                self.assertEqual(snapshot_owner(), before)
                self.assertEqual(peer.requests, {})
            finally:
                release.set()
                self.assertTrue(done.wait(45), 'Test-owned pass caller did not finish.')
                caller.join(1)
                self.assertFalse(caller.is_alive())
            if 'error' in calls:
                raise calls['error']
            self.assertEqual(calls['result']['route'], 'continue')
            self.assertEqual(self.reconcile(), ())
        self.assertEqual(held, [True])
        self.assertEqual(set(peer.requests), {'u1', 'u2', 'u3', 'u4', 'u6', 'u7', 'u8'})
        self.assertEqual(snapshot_owner(), (False, (), ()))
        print('WHOLE_CLEANUP ' + json.dumps(dict(case='concurrent_active_owner',
            actual_separate_caller=True, guarded_reconciliation=True,
            active_ownership_unchanged=True)), flush=True)

    def test_late_cancelled_child_control_is_delivered_once_on_reconciliation(self):
        card, _ = self.new_card()
        peer = self.peer()
        parent_control = SystemExit('fictional ambiguous start interruption')
        child_control = KeyboardInterrupt('fictional late child interruption')
        release_entry, entered = threading.Event(), threading.Event()
        release_exit, held_exit = threading.Event(), threading.Event()
        slots, parent_injected, child_injected, holds = {}, [], [], []
        self.addCleanup(release_entry.set)
        self.addCleanup(release_exit.set)
        health = self.health_rows()

        def trace(frame, event, value):
            if frame.f_code is threading.Thread.start.__code__:
                if (event == 'return' and not parent_injected
                        and getattr(frame.f_locals['self'], '_target', None) is pipeline._run_durable_stage):
                    self.assertTrue(entered.wait(10))
                    parent_injected.append(True)
                    raise parent_control
                return trace
            if frame.f_code is pipeline._run_durable_stage.__code__:
                slot = frame.f_locals['slot']
                if event == 'line' and slot.termination_lock is not None and not child_injected:
                    child_injected.append(True)
                    raise child_control
                return trace
            return None

        def observe(frame, event, value, record):
            if frame.f_code is pipeline._run_durable_stage.__code__ and event == 'call':
                slots[threading.get_ident()] = frame.f_locals['slot']
                entered.set()
                holds.append(('entry', release_entry.wait(25)))
            if (frame.f_code is threading.Thread._delete.__code__ and event == 'call'
                    and threading.get_ident() in slots):
                held_exit.set()
                holds.append(('exit', release_exit.wait(25)))

        try:
            with self.scheduled(observe, trace):
                with self.assertRaises(SystemExit) as first:
                    self.invoke(card, public=False)
                self.assertIs(first.exception, parent_control)
                self.assertEqual(parent_injected, [True])
                slot = next(iter(slots.values()))
                self.assertEqual(slot.launch_state, 'start_unconfirmed')
                self.assertFalse(slot.authorized)
                self.assertFalse(slot.ready.is_set())
                self.assertFalse(slot.control_observed)
                self.assertEqual(peer.requests, {})
                self.assert_lease_released(card)
                release_entry.set()
                self.assertTrue(slot.ready.wait(10))
                self.assertTrue(held_exit.wait(10))
                self.assertIs(slot.error, child_control)
                started = time.monotonic()
                with self.assertRaises(KeyboardInterrupt) as second:
                    self.reconcile()
                self.assertIs(second.exception, child_control)
                self.assertLess(time.monotonic() - started, 6.0)
                self.assertTrue(slot.control_observed)
                self.assertFalse(slot.collected)
                self.assertTrue(self.reconcile())  # no repeated child control
                self.assertEqual(peer.requests, {})
                self.assertEqual(self.terminal_rows(card), [])
                self.assertEqual(self.health_rows(), health)
        finally:
            release_entry.set()
            self.release_and_observe(release_exit, slots)
        with self.scheduled():
            self.assertEqual(self.reconcile(), ())
            self.assertEqual(self.reconcile(), ())
        self.assertEqual(peer.requests, {})
        self.assertEqual(self.terminal_rows(card), [])
        self.assertEqual(self.health_rows(), health)
        self.assertEqual(holds, [('entry', True), ('exit', True)])
        self.assertEqual(child_injected, [True])
        print('WHOLE_CLEANUP ' + json.dumps(dict(case='late_child_control',
            parent_identity=True, child_identity=True, child_once=True,
            posts=0, terminal_rows=0, health_unchanged=True)), flush=True)

    def test_worker_exit_refreshes_pending_after_its_actual_lease_connection_closes(self):
        for fail_final in (False, True):
            with self.subTest(final_status_failure=fail_final):
                self.stopped_worker_close_case(fail_final)

    def test_worker_preserves_first_control_when_shutdown_logging_raises_second(self):
        self.stopped_worker_close_case(False, interrupt=True)

    def stopped_worker_close_case(self, fail_final, *, interrupt=False):
        card, _ = self.new_card()
        runtime = self.bundle.fictional_runtime
        connected, release, done = (threading.Event() for _ in range(3))
        calls, holds, failures, final_reads, fixture_closed = {}, [], [], [], []
        marker = ValueError('fictional post-close status fault')
        original = SystemExit('fictional original worker interruption')
        secondary = KeyboardInterrupt('fictional shutdown logging interruption')
        controls, emitted, post_control_status_calls = [], [], []
        previous_stop = worker._STOPPING
        self.addCleanup(release.set)
        health = self.health_rows()
        terminals = self.terminal_rows(card)
        organs = {fn.__code__ for fn in (worker._understand, worker._expire,
            worker._dispatch, worker._sweep, worker._seal, worker._route_ratified,
            worker.sweep_stale, worker.sweep_pages)}

        def trace(frame, event, value):
            if interrupt and event == 'call' and frame.f_code is worker.beat.__code__:
                controls.append(original)
                raise original
            if frame.f_code is pipeline.fictional_recovery_status.__code__:
                if event == 'call' and calls.get('conn') is not None and calls['conn'].closed:
                    final_reads.append(True)
                    if fail_final and not failures:
                        failures.append(marker)
                        raise marker
                return trace
            return None

        def observe(frame, event, value, record):
            if (interrupt and event == 'call' and frame.f_code is pipeline.fictional_recovery_status.__code__
                    and calls.get('conn') is not None and calls['conn'].closed):
                # The original injected control disables this caller's trace.
                # Its independent profile remains active through final cleanup.
                post_control_status_calls.append(True)
            if event == 'call' and frame.f_code in organs:
                record['forbidden'].append(frame.f_code.co_name)
                raise AssertionError('A stopped-worker cleanup test entered a work organ.')
            if frame.f_code is worker._connect.__code__ and event == 'return':
                calls['conn'] = value
                connected.set()
                released = release.wait(15)
                holds.append(released)
                if not released:
                    # The connection has not returned to run_forever yet.
                    # Abort instead of resuming its use concurrently with main.
                    # Main closes this exact fixture-owned orphan after joining.
                    raise RuntimeError('Fictional connect handoff hold expired.')
            if frame.f_code is worker.run_forever.__code__ and event == 'return':
                calls['out_at_exit'] = frame.f_locals.get('out')

        def work():
            try:
                calls['result'] = worker.run_forever(self.runner_dsn, tenant_id=self.tenant,
                    once=True, understanding=self.bundle)
            except BaseException as exc:
                calls['error'] = exc
            finally:
                done.set()

        class ControlledHandler(logging.Handler):
            def emit(self, record):
                if (interrupt and not emitted
                        and str(record.msg).startswith('inference evidence remains unconfirmed at shutdown')):
                    emitted.append(secondary)
                    raise secondary

        handler = ControlledHandler(level=logging.WARNING)

        acl_sql = ("SELECT e.grantor,e.grantee,e.privilege_type,e.is_grantable FROM pg_proc p,"
            "LATERAL aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) e "
            "WHERE p.oid='pg_catalog.pg_advisory_unlock(bigint)'::regprocedure "
            "ORDER BY e.grantor,e.grantee,e.privilege_type,e.is_grantable")
        before_acl = self.admin.execute(acl_sql).fetchall()
        self.assertTrue(any(row[1:3] == (0, 'EXECUTE') for row in before_acl))
        revoked = False
        # Explicit stop-request fixture: the real beat skips all eight organs
        # and writes only its actual last-beat timestamp. This is shutdown
        # qualification, not a claim that an ordinary full beat was exercised.
        worker._STOPPING = True
        worker.log.addHandler(handler)
        try:
            with self.scheduled(observe, trace, shutdown=True):
                caller = threading.Thread(target=work, name='fictional-worker-close-caller', daemon=False)
                caller.start()
                try:
                    self.assertTrue(connected.wait(5))
                    conn = calls['conn']
                    self.assertFalse(conn.closed)
                    # The worker is held after its real connect; this sequential
                    # fixture work therefore never races another connection user.
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege) as caught:
                        with pipeline._card_lease(conn, self.tenant, card, runtime=runtime):
                            self.admin.execute('REVOKE EXECUTE ON FUNCTION '
                                'pg_catalog.pg_advisory_unlock(bigint) FROM PUBLIC')
                            revoked = True
                            self.assertFalse(conn.execute("SELECT has_function_privilege(current_user,"
                                "'pg_catalog.pg_advisory_unlock(bigint)','EXECUTE')").fetchone()[0])
                    self.assertEqual(caught.exception.sqlstate, '42501')
                    self.assertIs(runtime._owner.lease_connection, conn)
                    self.assertFalse(conn.closed)
                    self.admin.execute('GRANT EXECUTE ON FUNCTION '
                        'pg_catalog.pg_advisory_unlock(bigint) TO PUBLIC')
                    revoked = False
                    self.assertEqual(self.admin.execute(acl_sql).fetchall(), before_acl)
                    pending = pipeline.fictional_recovery_status(runtime)
                    self.assertEqual(len(pending), 1)
                    self.assertEqual(pending[0]['status'], 'lease_release_unconfirmed')
                finally:
                    try:
                        if revoked:
                            self.admin.execute('GRANT EXECUTE ON FUNCTION '
                                'pg_catalog.pg_advisory_unlock(bigint) TO PUBLIC')
                    finally:
                        release.set()
                        self.assertTrue(done.wait(20), 'Stopped worker did not complete owned cleanup.')
                        caller.join(1)
                        self.assertFalse(caller.is_alive())
                        orphan = calls.get('conn')
                        if orphan is not None and not orphan.closed:
                            fixture_closed.append(True)
                            orphan.close()
        finally:
            worker._STOPPING = previous_stop
            worker.log.removeHandler(handler)
            handler.close()
        self.assertTrue(calls['conn'].closed)
        self.assertIsNone(runtime._owner.lease_connection)
        self.assertEqual(holds, [True])
        self.assertEqual(fixture_closed, [])
        if interrupt:
            self.assertEqual(post_control_status_calls, [])
        else:
            self.assertEqual(final_reads, [True])
        self.assertEqual(self.admin.execute(acl_sql).fetchall(), before_acl)
        out = calls['out_at_exit']
        if interrupt:
            self.assertIs(calls['error'], original)
            self.assertEqual(controls, [original])
            self.assertEqual(emitted, [secondary])
            self.assertIsNone(out)
            self.assertTrue(any(item['region'] == 'shutdown_log' and item['error'] == 'KeyboardInterrupt'
                for item in pipeline.fictional_cleanup_diagnostics(runtime)))
        else:
            self.assertEqual(out['errors'], {})
            self.assertEqual(len(out['stopped_before']), 8)
        if fail_final:
            self.assertIs(calls['error'], marker)
            self.assertIsNone(out['pending_inference_evidence_at_exit'])
            self.assertTrue(any(item['region'] == 'shutdown_status' and item['error'] == 'ValueError'
                for item in out['inference_cleanup_diagnostics']))
        elif not interrupt:
            if 'error' in calls:
                raise calls['error']
            self.assertIs(calls['result'], out)
            self.assertEqual(out['pending_inference_evidence_at_exit'], ())
        self.assert_lease_released(card)
        self.assertEqual(self.health_rows(), health)
        self.assertEqual(self.terminal_rows(card), terminals)
        print('WHOLE_CLEANUP ' + json.dumps(dict(case='post_close_status',
            final_status_failure=fail_final, original_then_logging_control=interrupt,
            actual_unlock_sqlstate='42501',
            exact_connection_closed=True, original_acl_restored=True)), flush=True)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(WholeCleanupContracts(name) for name in METHODS)
