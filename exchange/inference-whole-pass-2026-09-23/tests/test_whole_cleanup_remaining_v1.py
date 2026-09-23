"""Disabled remaining-F2 preparation; no import/run/SQL witness obtained.

Maker: /root/spend_outcome_review. Only this new file is authored here. The
source-v6 selection, first28, root's six cleanup methods and their instrument
remain unchanged. Inherit their real setup/profile/SQL helpers, not fake owners.

Coverage: submission/collection controls, two distinct cancellation-gate faults,
first control through actual deferred final/lease SQL failures, persistent real
landing refusal, genuine already-started Thread.start rejection, and failed
connection close. Gate/close failures are explicitly injected at the actual
stdlib/driver entry; they are not evidence of a natural OS/driver failure.
The already-started failure is produced by Thread.start itself, after the
fixture starts the exact real child while its permission gate remains closed.
It is not an induced OS resource-exhaustion failure.

Known source-v6 risks, not accepted behavior: reconciliation appears unable to
retire proven not_invoked slots after an outer gate failure or open a cancelled
started child's unreleased gate. The tests require bounded recovery and will
not call permanent backpressure a pass. Teardown-only releases are disclosed
and happen after those assertions, never as their witness.

Still outside this draft: native OS start resource exhaustion, further actual
COMMIT-uncertainty combinations, whole human-ordering/restart/Q5 delivery,
production, activation, and complete-platform acceptance. METHODS stays empty;
exact source/fixture/selection/instrument reviews must precede any execution.
"""
import json
import unittest
import sys
import threading
import time

import psycopg
from inference_whole_cleanup_contracts import WholeCleanupContracts
from packages.spine import worker
from packages.spine.understand import pipeline

METHODS = ('test_submission_control_drains_actual_started_sibling_without_launching_the_next', 'test_collection_control_keeps_all_real_terminals_and_collects_remaining_siblings', 'test_first_control_survives_gate_error_and_bounded_recovery_retires_or_releases_the_slot', 'test_first_control_survives_real_deferred_final_sql_failure', 'test_first_control_survives_actual_lease_unlock_refusal_until_exact_connection_closes', 'test_persistent_ordinary_landing_failure_is_bounded_and_recovers_without_resend', 'test_actual_thread_start_reuse_failure_preserves_ambiguous_ownership', 'test_failed_actual_connection_close_preserves_original_control_and_live_lease')


class RemainingCleanupContracts(WholeCleanupContracts):
    def caller(self, work, *release_events):
        """One test-owned caller; private product children are never joined here."""
        call = {'done': threading.Event()}
        def run():
            try:
                call['result'] = work()
            except BaseException as exc:
                call['error'] = exc
            finally:
                call['done'].set()
        call['thread'] = threading.Thread(target=run, name='fictional-remaining-F2-caller', daemon=False)
        self.addCleanup(self.finish_caller, call)
        for event in release_events:
            self.addCleanup(event.set)  # LIFO: release before joining the caller.
        call['thread'].start()
        return call

    def finish_caller(self, call):
        self.assertTrue(call['done'].wait(45), 'Actual test caller survived its declared bound.')
        call['thread'].join(1)
        self.assertFalse(call['thread'].is_alive())
        return call

    def release_cancelled_children_for_teardown(self, slots):
        """Cleanup only after outcome assertions; never supplies a passing witness."""
        for slot in slots.values():
            if slot.thread is None:
                continue
            if not slot.ready.is_set():
                slot.launch_gate.set()
            self.wait_for(lambda s=slot: s.ready.is_set())
            if slot.termination_lock is not None:
                self.wait_for(lambda s=slot: not s.termination_lock.locked())

    def exact_terminal_health(self, card, steps):
        rows = self.terminal_rows(card)
        self.assertEqual({row[0] for row in rows}, set(steps))
        self.assertEqual(len(rows), len(steps))
        for row in rows:
            self.assertEqual(self.owned(self.store, lambda c: c.execute(
                'SELECT count(*),bool_and(health_sample) FROM spine.inference_attempt_settlements '
                'WHERE tenant_id=%s AND attempt_id=%s', (self.tenant, row[1])).fetchone()), (1, True))
        return rows

    def test_submission_control_drains_actual_started_sibling_without_launching_the_next(self):
        card, _ = self.new_card()
        original = SystemExit('fictional interruption between second-round submissions')
        posted, release, injected = threading.Event(), threading.Event(), []
        slots = {}
        def request(step, value):
            if step == 'u2':
                posted.set()
                self.assertTrue(release.wait(10))
        peer = self.peer(on_request=request)
        def trace(frame, event, value):
            if frame.f_code is pipeline._launch_durable_slot.__code__:
                if event == 'call':
                    step, slot = frame.f_locals['step'], frame.f_locals['slot']
                    slots[step] = slot
                    if step == 'u3' and not injected:
                        self.assertTrue(posted.wait(3))
                        injected.append(original)
                        raise original
                return trace
            return None
        with self.scheduled(trace=trace):
            call = self.caller(lambda: self.invoke(card, public=False), release)
            try:
                self.assertTrue(posted.wait(5))
                self.wait_for(lambda: bool(injected), seconds=3)
                self.assertFalse(call['done'].is_set())
                self.assertEqual(set(peer.requests), {'u1', 'u2'})
                self.assertTrue(slots['u2'].authorized)
                self.assertFalse(slots['u2'].ready.is_set())
                self.assertEqual(slots['u3'].launch_state, 'not_invoked')
                self.assertIsNone(slots['u3'].thread)
            finally:
                release.set()
                self.finish_caller(call)
        self.assertIs(call['error'], original)
        self.assertEqual(injected, [original])
        self.assertTrue(slots['u2'].ready.is_set())
        self.assertTrue(slots['u2'].collected)
        self.assertTrue(slots['u3'].collected)
        self.assertFalse(slots['u3'].ready.is_set())
        self.assertEqual(set(peer.requests), {'u1', 'u2'})
        self.exact_terminal_health(card, ('u1', 'u2'))
        state = self.snapshot(card)
        self.assertEqual({row[1] for row in state['runs']}, {'u1', 'u2', 'u5'})
        self.assertEqual(state['card'][0], 'triage_review')
        self.assertEqual(len(state['conclusions']), 1)
        self.assert_no_tail(state)
        self.assert_lease_released(card)
        with self.scheduled():
            self.assertEqual(self.reconcile(), ())
        self.assertEqual(self.snapshot(card), state)
        print('WHOLE_CLEANUP_REMAINING ' + json.dumps(dict(case='between_submissions',
            exact_control=True, actual_started_sibling_drained=True, unstarted_ready_fabricated=False,
            requests=sorted(peer.requests))), flush=True)

    def test_collection_control_keeps_all_real_terminals_and_collects_remaining_siblings(self):
        card, _ = self.new_card()
        peer = self.peer()
        original = KeyboardInterrupt('fictional interruption between second-round collections')
        slots, injected = {}, []
        def trace(frame, event, value):
            if frame.f_code is pipeline._collect_durable_stage.__code__:
                if event == 'call':
                    step, slot = frame.f_locals['step'], frame.f_locals['slot']
                    slots[step] = slot
                    if step == 'u3' and not injected:
                        self.assertTrue(slot.ready.is_set())
                        self.assertIsNotNone(slot.holder.receipt)
                        injected.append(original)
                        raise original
                return trace
            return None
        with self.scheduled(trace=trace):
            with self.assertRaises(KeyboardInterrupt) as caught:
                self.invoke(card, public=False)
        self.assertIs(caught.exception, original)
        self.assertEqual(injected, [original])
        self.assertEqual(set(peer.requests), {'u1', 'u2', 'u3', 'u4'})
        self.exact_terminal_health(card, ('u1', 'u2', 'u3', 'u4'))
        state = self.snapshot(card)
        self.assertEqual({row[1] for row in state['runs']}, {'u1', 'u2', 'u4', 'u5'})
        self.assertEqual(self.owned(self.store, lambda c: c.execute(
            'SELECT count(*) FROM spine.inference_stage_results WHERE tenant_id=%s AND attempt_id=%s',
            (self.tenant, slots['u3'].attempt_id)).fetchone()), (0,))
        self.assertTrue(slots['u2'].collected)
        self.assertTrue(slots['u3'].collected)
        # The original trace is disabled by its exception, so the U4 callback
        # is not a witness. Its actual accepted SQL row/terminal above is.
        self.assertEqual(len(state['conclusions']), 1)
        self.assert_no_tail(state)
        self.assert_lease_released(card)
        with self.scheduled():
            self.assertEqual(self.reconcile(), ())
        self.assertEqual(self.snapshot(card), state)
        print('WHOLE_CLEANUP_REMAINING ' + json.dumps(dict(case='between_collections',
            exact_control=True, interrupted_stage_accepted=False, later_sibling_accepted=True,
            actual_terminal_count=4)), flush=True)

    def test_first_control_survives_gate_error_and_bounded_recovery_retires_or_releases_the_slot(self):
        for mode in ('not_invoked', 'started_ungranted'):
            with self.subTest(mode=mode):
                card, _ = self.new_card()
                original = SystemExit('fictional original before cancellation cleanup')
                secondary = RuntimeError('fictional cancellation gate entry failure')
                posted, response_release = threading.Event(), threading.Event()
                slots, rounds, injected, gate_faults, rearmed = {}, [], [], [], []
                def request(step, value):
                    if step == 'u2':
                        posted.set()
                        self.assertTrue(response_release.wait(10))
                peer = self.peer(on_request=request)
                def primary(frame, event, value):
                    if frame.f_code is pipeline._launch_durable_slot.__code__:
                        if event == 'call':
                            step = frame.f_locals['step']
                            slots[step] = frame.f_locals['slot']
                            if step == 'u3':
                                rounds.append(frame.f_locals['owner'])
                                if mode == 'not_invoked' and not injected:
                                    self.assertTrue(posted.wait(3))
                                    injected.append(original)
                                    raise original
                        return primary
                    if frame.f_code is threading.Thread.start.__code__:
                        if (mode == 'started_ungranted' and event == 'return' and not injected
                                and 'u3' in slots and frame.f_locals['self'] is slots['u3'].thread):
                            self.assertTrue(posted.wait(3))
                            self.assertTrue(slots['u3'].entered.wait(3))
                            self.assertFalse(slots['u3'].authorized)
                            injected.append(original)
                            raise original
                        return primary
                    return None
                def secondary_trace(frame, event, value):
                    target = slots.get('u2' if mode == 'not_invoked' else 'u3')
                    if (event == 'call' and frame.f_code is threading.Event.set.__code__
                            and target is not None and frame.f_locals['self'] is target.launch_gate
                            and rounds and rounds[0].cancelled and not gate_faults):
                        gate_faults.append(secondary)
                        raise secondary
                    return secondary_trace if frame.f_code is threading.Event.set.__code__ else None
                def profile(frame, event, value, record):
                    # Raising the first trace control disables that caller's
                    # trace. Its independent outer profile guard stays active.
                    # Arm only the second real boundary, not a product function.
                    if (event == 'return' and frame.f_code is pipeline._DurableRound.cancel.__code__
                            and frame.f_locals['self'].control is original and not rearmed):
                        rearmed.append(True)
                        sys.settrace(secondary_trace)
                try:
                    with self.scheduled(profile, primary):
                        call = self.caller(lambda: self.invoke(card, public=False), response_release)
                        self.finish_caller(call)
                        self.assertIs(call['error'], original)
                        self.assertEqual(injected, [original])
                        self.assertEqual(gate_faults, [secondary])
                        self.assertEqual(rearmed, [True])
                        self.assertIs(rounds[0].control, original)
                        self.assertTrue(rounds[0].cancelled)
                        target = slots['u3']
                        self.assertFalse(target.authorized)
                        self.assertFalse(target.ready.is_set())
                        self.assertIn(rounds[0], self.bundle.fictional_runtime._owner.rounds.values())
                        if mode == 'not_invoked':
                            self.assertEqual(target.launch_state, 'not_invoked')
                            self.assertIsNone(target.thread)
                        else:
                            self.assertEqual(target.launch_state, 'start_unconfirmed')
                            self.assertTrue(target.entered.is_set())
                            self.assertFalse(target.launch_gate.is_set())
                        response_release.set()
                        self.wait_for(lambda: slots['u2'].ready.is_set())
                        receipt = slots['u2'].holder.receipt
                        self.assertIsNotNone(receipt)
                        self.assertEqual((receipt.settlement_status, receipt.late_status),
                                         ('committed', 'not_needed'))
                        self.assertEqual(self.bundle.fictional_runtime._owner.receipts, {})
                        before = (dict(peer.requests), self.terminal_rows(card), self.health_rows())
                        started = time.monotonic()
                        pending = self.reconcile()
                        # This is only the shared five-second thread cleanup
                        # case above: no retained DB-reconciliation receipt.
                        # It is not a <=6s claim for read/write/final-read work.
                        self.assertLess(time.monotonic() - started, 6.0)
                        # These are intentional acceptance assertions. Source-v6
                        # appears to fail both: do not accept permanent custody
                        # as completed recovery or supply a ready bit in fixture.
                        self.assertEqual(pending, ())
                        self.assertTrue(target.collected)
                        if mode == 'not_invoked':
                            self.assertFalse(target.ready.is_set())
                        else:
                            self.assertTrue(target.ready.is_set())
                            self.assertFalse(target.authorized)
                        self.assertEqual(self.reconcile(), ())
                        self.assertEqual((peer.requests, self.terminal_rows(card), self.health_rows()), before)
                finally:
                    response_release.set()
                    self.release_cancelled_children_for_teardown(slots)
                self.assertEqual(set(peer.requests), {'u1', 'u2'})
                self.assert_lease_released(card)
                print('WHOLE_CLEANUP_REMAINING ' + json.dumps(dict(case='cancelled_gate_failure',
                    mode=mode, original_control_preserved=True, bounded_recovery=True,
                    cancelled_stage_post=False)), flush=True)
                self.finish_peer(peer)

    def test_first_control_survives_real_deferred_final_sql_failure(self):
        card, _ = self.new_card()
        peer = self.peer()
        self.fault(card, 'final')
        original = SystemExit('fictional control before a refusing final commit')
        injected, failures, rearmed = [], [], []
        def trace(frame, event, value):
            if frame.f_code is pipeline._launch_durable_slot.__code__:
                if event == 'call' and frame.f_locals['step'] == 'u3' and not injected:
                    injected.append(original)
                    raise original
                return trace
            if frame.f_code is pipeline._seal_pipeline.__code__:
                if event == 'exception' and getattr(value[1], 'sqlstate', None) == 'PX962':
                    failures.append(value[1])
                return trace
            return None
        def profile(frame, event, value, record):
            if (event == 'call' and frame.f_code is pipeline._land_for_a_human.__code__
                    and injected and not rearmed):
                rearmed.append(True)
                sys.settrace(trace)
        try:
            with self.scheduled(profile, trace):
                with self.assertRaises(SystemExit) as caught:
                    self.invoke(card, public=False)
            self.assertIs(caught.exception, original)
            self.assertEqual(injected, [original])
            self.assertEqual(len(failures), 1)
            self.assertEqual(failures[0].diag.message_primary, 'Fictional whole-pass deferred final refusal')
            state = self.snapshot(card)
            self.assertEqual(state['conclusions'], [])
            self.assert_no_tail(state)
            self.assert_lease_released(card)
            before = (dict(peer.requests), self.terminal_rows(card), self.health_rows())
            with self.scheduled():
                self.assertEqual(self.reconcile(), ())
            self.assertEqual((peer.requests, self.terminal_rows(card), self.health_rows()), before)
        finally:
            self.clear_fault(card, 'final')
        print('WHOLE_CLEANUP_REMAINING ' + json.dumps(dict(case='first_control_final_SQL',
            exact_control=True, actual_sqlstate='PX962', conclusion_committed=False)), flush=True)

    def test_first_control_survives_actual_lease_unlock_refusal_until_exact_connection_closes(self):
        card, _ = self.new_card()
        peer = self.peer()
        original = KeyboardInterrupt('fictional original while actual lease is held')
        injected, unlock_errors, rearmed = [], [], []
        acl = ("SELECT e.grantor,e.grantee,e.privilege_type,e.is_grantable FROM pg_proc p,"
            "LATERAL aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) e "
            "WHERE p.oid='pg_catalog.pg_advisory_unlock(bigint)'::regprocedure "
            "ORDER BY e.grantor,e.grantee,e.privilege_type,e.is_grantable")
        before_acl = self.admin.execute(acl).fetchall()
        self.assertTrue(any(row[1:3] == (0, 'EXECUTE') for row in before_acl))
        def trace(frame, event, value):
            if frame.f_code is pipeline._launch_durable_slot.__code__:
                if event == 'call' and not injected:
                    injected.append(original)
                    raise original
                return trace
            if frame.f_code is pipeline._card_lease.__wrapped__.__code__:
                if event == 'exception' and getattr(value[1], 'sqlstate', None) == '42501':
                    unlock_errors.append(value[1])
                return trace
            return None
        def profile(frame, event, value, record):
            if (event == 'call' and frame.f_code is pipeline._land_for_a_human.__code__
                    and injected and not rearmed):
                rearmed.append(True)
                sys.settrace(trace)
        health = self.health_rows()
        revoked = False
        try:
            self.admin.execute('REVOKE EXECUTE ON FUNCTION pg_catalog.pg_advisory_unlock(bigint) FROM PUBLIC')
            revoked = True
            with self.scheduled(profile, trace):
                with self.assertRaises(KeyboardInterrupt) as caught:
                    self.invoke(card, public=False)
            self.assertIs(caught.exception, original)
            self.assertEqual(injected, [original])
            self.assertEqual(len(unlock_errors), 1)
            self.assertIs(self.bundle.fictional_runtime._owner.lease_connection, self.runner)
            self.assertFalse(self.runner.closed)
            self.assertEqual(self.health_rows(), health)
            self.assertEqual(peer.requests, {})
            self.assertEqual(self.terminal_rows(card), [])
            self.admin.execute('GRANT EXECUTE ON FUNCTION pg_catalog.pg_advisory_unlock(bigint) TO PUBLIC')
            revoked = False
            self.assertEqual(self.admin.execute(acl).fetchall(), before_acl)
            with self.scheduled():
                pending = self.reconcile()
                self.assertEqual(len(pending), 1)
                self.assertEqual(pending[0]['status'], 'lease_release_unconfirmed')
                self.assertIs(self.bundle.fictional_runtime._owner.lease_connection, self.runner)
                self.runner.close()  # Actual caller owns this exact connection.
                self.assertEqual(self.reconcile(), ())
            self.assert_lease_released(card)
        finally:
            if revoked:
                self.admin.execute('GRANT EXECUTE ON FUNCTION pg_catalog.pg_advisory_unlock(bigint) TO PUBLIC')
            if not self.runner.closed:
                self.runner.close()
        self.assertEqual(self.admin.execute(acl).fetchall(), before_acl)
        print('WHOLE_CLEANUP_REMAINING ' + json.dumps(dict(case='first_control_unlock_SQL',
            exact_control=True, actual_sqlstate='42501', exact_connection_close_required=True)), flush=True)

    def test_persistent_ordinary_landing_failure_is_bounded_and_recovers_without_resend(self):
        card, _ = self.new_card()
        self.fault(card, 'landing')
        first_fault = threading.Event()
        failures, landing_calls = [], []
        def request(step, value):
            if step == 'u1':
                self.assertTrue(first_fault.wait(6))
        peer = self.peer(on_request=request)
        def trace(frame, event, value):
            if frame.f_code in (pipeline._land_the_card.__code__, pipeline._seal_pipeline.__code__):
                if event == 'exception' and getattr(value[1], 'sqlstate', None) == 'PX963':
                    failures.append((frame.f_code.co_name, value[1]))
                    first_fault.set()
                return trace
            return None
        def profile(frame, event, value, record):
            if event == 'call' and frame.f_code is pipeline._land_the_card.__code__:
                landing_calls.append(time.monotonic())
        try:
            started = time.monotonic()
            with self.scheduled(profile, trace):
                with self.assertRaises(psycopg.Error) as caught:
                    self.invoke(card, public=False)
            elapsed = time.monotonic() - started
            self.assertLess(elapsed, 10)
            self.assertGreaterEqual(elapsed, 4.5)
            self.assertEqual(len(landing_calls), 1)
            self.assertEqual([name for name, _ in failures], ['_land_the_card', '_seal_pipeline'])
            self.assertIs(caught.exception, failures[0][1])
            self.assertEqual(caught.exception.sqlstate, 'PX963')
            self.assertEqual(self.snapshot(card)['card'][0], 'understanding')
            self.assertEqual(self.snapshot(card)['conclusions'], [])
            self.assertFalse(any(row[1] == 'understand.card_landed' for row in self.snapshot(card)['staged']))
            self.exact_terminal_health(card, ('u1',))
            before = (dict(peer.requests), self.terminal_rows(card), self.health_rows())
            started = time.monotonic()
            with self.scheduled():
                again = self.worker_once()
            self.assertLess(time.monotonic() - started, 6)
            self.assertEqual(again['understood'], 0)
            self.assertEqual(len(again['failures']), 1)
            self.assertEqual(again['failures'][0]['card_id'], card)
            self.assertEqual(self.snapshot(card)['conclusions'], [])
            self.assertEqual((peer.requests, self.terminal_rows(card), self.health_rows()), before)
        finally:
            self.clear_fault(card, 'landing')
        with self.scheduled():
            recovered = self.worker_once()
        self.assertEqual(recovered['understood'], 0)
        self.assertEqual(recovered['to_a_human'], 1)
        state = self.snapshot(card)
        self.assertEqual(state['card'][0], 'triage_review')
        self.assertEqual(len(state['conclusions']), 1)
        self.assert_no_tail(state)
        self.assertEqual((peer.requests, self.terminal_rows(card), self.health_rows()), before)
        self.assert_lease_released(card)
        print('WHOLE_CLEANUP_REMAINING ' + json.dumps(dict(case='persistent_landing_SQL',
            actual_sqlstate='PX963', deadline_owner_calls=1, elapsed_seconds=elapsed,
            later_recovery_without_post=True)), flush=True)

    def test_actual_thread_start_reuse_failure_preserves_ambiguous_ownership(self):
        card, _ = self.new_card()
        peer = self.peer()
        held, release = threading.Event(), threading.Event()
        selected, start_errors, cancellations, holds = [], [], [], []
        def trace(frame, event, value):
            if frame.f_code is pipeline._launch_durable_slot.__code__:
                if (event == 'line' and frame.f_locals['step'] == 'u1' and not selected
                        and frame.f_locals['slot'].thread is not None):
                    slot = frame.f_locals['slot']
                    self.assertEqual(slot.launch_state, 'not_invoked')
                    selected.append(slot)
                    held.set()
                    holds.append(release.wait(10))
                return trace
            if frame.f_code is threading.Thread.start.__code__:
                if (event == 'exception' and selected and frame.f_locals['self'] is selected[0].thread):
                    start_errors.append(value[1])
                return trace
            return None
        def profile(frame, event, value, record):
            if event == 'call' and frame.f_code is pipeline._DurableRound.cancel.__code__ and selected:
                slot = selected[0]
                cancellations.append((slot.launch_state, slot.ready.is_set(), slot.entered.is_set()))
        health = self.health_rows()
        try:
            with self.scheduled(profile, trace):
                call = self.caller(lambda: self.invoke(card, public=False), release)
                try:
                    self.assertTrue(held.wait(5))
                    slot = selected[0]
                    # Actual first start on the exact product-created Thread,
                    # outside the suppressed trace callback. Its real target
                    # can only wait on the ungranted actual launch gate.
                    slot.thread.start()
                    self.assertTrue(slot.entered.wait(3))
                    self.assertFalse(slot.ready.is_set())
                    self.assertFalse(slot.authorized)
                    self.assertEqual(peer.requests, {})
                finally:
                    release.set()
                    self.finish_caller(call)
                self.assertEqual(len(start_errors), 1)
                self.assertIs(call['error'], start_errors[0])
                self.assertIs(type(call['error']), RuntimeError)
                self.assertEqual(str(call['error']), 'threads can only be started once')
                self.assertEqual(cancellations[0], ('start_unconfirmed', False, True))
                self.assertEqual(slot.launch_state, 'start_unconfirmed')
                self.wait_for(lambda: slot.ready.is_set())
                self.assertFalse(slot.authorized)
                self.assertEqual(self.reconcile(), ())
                self.assertEqual(self.reconcile(), ())
                self.assertTrue(slot.collected)
        finally:
            release.set()
            self.release_cancelled_children_for_teardown({str(n): slot for n, slot in enumerate(selected)})
        self.assertEqual(holds, [True])
        self.assertEqual(peer.requests, {})
        self.assertEqual(self.terminal_rows(card), [])
        self.assertEqual(self.health_rows(), health)
        self.assert_lease_released(card)
        print('WHOLE_CLEANUP_REMAINING ' + json.dumps(dict(case='actual_start_reuse_failure',
            actual_RuntimeError=True, no_OS_failure_claim=True, classified_not_started=False,
            ready_only_from_real_child=True)), flush=True)

    def test_failed_actual_connection_close_preserves_original_control_and_live_lease(self):
        for interrupted in (False, True):
            with self.subTest(original_control=interrupted):
                card, _ = self.new_card()
                runtime = self.bundle.fictional_runtime
                original = SystemExit('fictional original before failed close')
                secondary = OSError('fictional close entry failure')
                connected, release = threading.Event(), threading.Event()
                seen, controls, close_faults, rearmed, holds = {}, [], [], [], []
                organs = {fn.__code__ for fn in (worker._understand, worker._expire, worker._dispatch,
                    worker._sweep, worker._seal, worker._route_ratified, worker.sweep_stale, worker.sweep_pages)}
                def trace(frame, event, value):
                    if frame.f_code is worker.beat.__code__:
                        if interrupted and event == 'call' and not controls:
                            controls.append(original)
                            raise original
                        return trace
                    if frame.f_code is psycopg.Connection.close.__code__:
                        if (event == 'call' and frame.f_locals['self'] is seen.get('conn')
                                and frame.f_back.f_code is worker.run_forever.__code__ and not close_faults):
                            close_faults.append(secondary)
                            raise secondary
                        return trace
                    return None
                def profile(frame, event, value, record):
                    if event == 'call' and frame.f_code in organs:
                        record['forbidden'].append(frame.f_code.co_name)
                        raise AssertionError('Stopped close-failure witness entered a work organ.')
                    if frame.f_code is worker._connect.__code__ and event == 'return':
                        seen['conn'] = value
                        connected.set()
                        holds.append(release.wait(15))
                        if not holds[-1]:
                            raise RuntimeError('Actual worker connection handoff hold expired.')
                    if (interrupted and controls and not rearmed and event == 'call'
                            and frame.f_code is pipeline.fictional_recovery_status.__code__):
                        rearmed.append(True)
                        sys.settrace(trace)
                    if frame.f_code is worker.run_forever.__code__ and event == 'return':
                        seen['out'] = frame.f_locals.get('out')
                acl = ("SELECT e.grantor,e.grantee,e.privilege_type,e.is_grantable FROM pg_proc p,"
                    "LATERAL aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) e "
                    "WHERE p.oid='pg_catalog.pg_advisory_unlock(bigint)'::regprocedure "
                    "ORDER BY e.grantor,e.grantee,e.privilege_type,e.is_grantable")
                before_acl = self.admin.execute(acl).fetchall()
                self.assertTrue(any(row[1:3] == (0, 'EXECUTE') for row in before_acl))
                previous_stop, revoked = worker._STOPPING, False
                health, terminals = self.health_rows(), self.terminal_rows(card)
                worker._STOPPING = True
                try:
                    with self.scheduled(profile, trace, shutdown=True):
                        call = self.caller(lambda: worker.run_forever(self.runner_dsn,
                            tenant_id=self.tenant, once=True, understanding=self.bundle), release)
                        try:
                            self.assertTrue(connected.wait(5))
                            conn = seen['conn']
                            with self.assertRaises(psycopg.errors.InsufficientPrivilege) as refused:
                                with pipeline._card_lease(conn, self.tenant, card, runtime=runtime):
                                    self.admin.execute('REVOKE EXECUTE ON FUNCTION '
                                        'pg_catalog.pg_advisory_unlock(bigint) FROM PUBLIC')
                                    revoked = True
                            self.assertEqual(refused.exception.sqlstate, '42501')
                            self.assertIs(runtime._owner.lease_connection, conn)
                            self.admin.execute('GRANT EXECUTE ON FUNCTION '
                                'pg_catalog.pg_advisory_unlock(bigint) TO PUBLIC')
                            revoked = False
                            self.assertEqual(self.admin.execute(acl).fetchall(), before_acl)
                        finally:
                            release.set()
                            self.finish_caller(call)
                        self.assertEqual(close_faults, [secondary])
                        self.assertIs(call['error'], original if interrupted else secondary)
                        self.assertEqual(controls, [original] if interrupted else [])
                        self.assertFalse(conn.closed)
                        self.assertIs(runtime._owner.lease_connection, conn)
                        self.assertTrue(any(v['region'] == 'connection_close' and v['error'] == 'OSError'
                            and v['state'] == 'unconfirmed' for v in pipeline.fictional_cleanup_diagnostics(runtime)))
                        if interrupted:
                            self.assertIsNone(seen['out'])
                            self.assertEqual(rearmed, [True])
                        else:
                            self.assertEqual(seen['out']['errors'], {})
                            self.assertEqual(len(seen['out']['stopped_before']), 8)
                            self.assertEqual(len(seen['out']['pending_inference_evidence_at_exit']), 1)
                            self.assertEqual(seen['out']['pending_inference_evidence_at_exit'][0]['status'],
                                             'lease_release_unconfirmed')
                        # Explicit fixture recovery, after the failure is
                        # measured. It cannot qualify the product's close.
                        conn.close()
                        self.assertTrue(conn.closed)
                        self.assertEqual(self.reconcile(), ())
                finally:
                    worker._STOPPING = previous_stop
                    if revoked:
                        self.admin.execute('GRANT EXECUTE ON FUNCTION '
                            'pg_catalog.pg_advisory_unlock(bigint) TO PUBLIC')
                    release.set()
                    if seen.get('conn') is not None and not seen['conn'].closed:
                        seen['conn'].close()
                self.assertEqual(holds, [True])
                self.assertEqual(self.admin.execute(acl).fetchall(), before_acl)
                self.assertEqual(self.health_rows(), health)
                self.assertEqual(self.terminal_rows(card), terminals)
                self.assert_lease_released(card)
                print('WHOLE_CLEANUP_REMAINING ' + json.dumps(dict(case='failed_connection_close',
                    interrupted=interrupted, exact_control=True, retained_until_actual_close=True,
                    close_failure_injected_at_actual_entry=True, cleanup_close_by_fixture=True)), flush=True)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(RemainingCleanupContracts(name) for name in METHODS)
