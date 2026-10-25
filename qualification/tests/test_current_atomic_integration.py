"""6230 focused current coordinator control SOURCE. ALL BEHAVIOR UNRUN.

Lifecycle surrogates below prove only coordinator wiring under fictional seams.
Constructor-only and actual idle/custody primitive controls are named separately.
No native acquisition, DB privilege, current body or whole-phase pass is claimed.
"""
from contextlib import ExitStack, contextmanager
import ast
import asyncio
import hashlib
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest import mock

from qualification import prepared_atomic_integration as integration
from packages.spine.tests import test_prepared_page_ack as ack

# Independent exact literal, not copied from the runtime tuple at execution.
EXPECTED = (
    'test_first_ack_all_four_subjects_preserves_binding_and_source_duty',
    'test_replay_preserves_original_pair_fact_capture_and_ignores_future_id',
    'test_actor_replay_precedence_expired_then_inactive_then_conflict',
    'test_no_flow_is_unconfigured_and_does_not_legacy_ack',
    'test_backup_actor_only_and_post_ack_step_has_no_port_act',
    'test_commit_loss_replay_and_rollback_fault_are_real_transactions',
    'test_direct_flow_only_ack_refuses_atomically',
    'test_samepair_and_noop_root_updates_do_not_emit_again',
    'test_stage_insert_identity_contention_refuses_before_any_ack',
    'test_capture_stage_identity_is_admitted_before_final_ack',
    'test_existing0131_rekey_refuses_and_fold_flip_remains',
    'test_normal_call_masks_inherited_witness',
    'test_eh_mirror_changes_page_status_only_without_episode_capture',
    'test_direct_page_update_missing_eh_enclosure_refuses_nowait',
    'test_source_head_wait_occurs_before_fresh_decision',
    'test_typed_outcome_unknown_task_birth_uses_independent_expected_value',
    'test_manual_contact_is_not_proxy_ack_and_current_backup_can_answer',
    'test_committed_submitting_claim_survives_ack_and_token_fenced_completion',
    'test_release_after_current_clock_expiry_refuses_without_partial_ack',
    'test_actor_retired_during_admission_is_rechecked',
    'test_relation_and_literal_fk_waits_precede_decision_including_card_free',
    'test_committed_stage_conflict_refuses_without_replacement_id',
    'test_identity_uuid_is_v5_and_bigint_namespace_does_not_block_it',
    'test_read_prepare_replay_and_step_redact_after_joined_expiry',
    'test_direct_expected_and_unexpected_deferred_commit_failure_roll_back',
    'test_earlier_capture_unique_stage_guard_order_without_inventing_collision',
    'test_stale_only_transition_never_emits_ack_or_cancels_ready',
    'test_each_real_write_boundary_failure_rolls_back_the_join',
    'test_explicit_fictional_time_preserves_exact_pair_and_refuses_regression',
    'test_invalid_fictional_witness_is_rejected_without_partial_ack',
    'test_current_issued_clock_infinity_rewrite_is_refused_atomically',
    'test_current_issued_clock_finite_policy_rewrite_is_refused_atomically',
)


class FictionalInstaller:
    """Finite idle seam only; never a native psycopg connection qualification."""
    def __init__(self):
        self.closed = False
        self.autocommit = True
        self.info = SimpleNamespace(transaction_status=0)
        self.row_factory = ack.preparation.psycopg.rows.tuple_row
        self.forbidden = []

    def _forbid(self, *args, **kwargs):
        self.forbidden.append((args, kwargs))
        raise AssertionError('coordinator acquired/changed/cleaned borrowed resource')

    execute = transaction = close = reset = rollback = commit = join = __enter__ = __exit__ = _forbid


@contextmanager
def idle_type_seam():
    """Actual preparation.idle body; only its external isinstance type is fictional."""
    with mock.patch.object(ack.preparation.psycopg, 'Connection', FictionalInstaller):
        yield


def lifecycle(events, installer, *, action=None, class_setup=None, class_cleanup=None,
              case_setup=None, case_cleanup=None, module_setup=None, module_cleanup=None,
              constructor=None):
    """Finite standard TestCase; never inherits/discovers Atomic's36 methods."""
    module = ModuleType('fictional_current_atomic_6230')
    module.retained_cleanups = []  # Isolated stack, retained on interruption.
    def set_up_module():
        events.append('module-setup')
        unittest.addModuleCleanup(lambda: events.append('module-cleanup'))
        if module_cleanup is not None:
            unittest.addModuleCleanup(module_cleanup)
        if module_setup is not None:
            module_setup()
    module.setUpModule = set_up_module
    module.tearDownModule = lambda: events.append('module-teardown')
    class Finite(ack.rt._RuntimeFixtureCustody, unittest.TestCase):
        _unresolved_runtime_fixture = None
        def __init__(self, methodName, *, current_installer):
            events.append(('construct', methodName, current_installer))
            unittest.TestCase.__init__(self, methodName)
            if current_installer is not installer:
                raise AssertionError('borrowed installer identity changed')
            self._current_installer = current_installer
            if constructor is not None:
                constructor(self)
        @classmethod
        def setUpClass(cls):
            events.append('class-setup')
            cls.addClassCleanup(lambda: events.append('class-cleanup'))
            if class_cleanup is not None:
                cls.addClassCleanup(class_cleanup)
            if class_setup is not None:
                class_setup()
        @classmethod
        def tearDownClass(cls):
            events.append('class-teardown')
        def setUp(self):
            events.append(('setup', self._testMethodName))
            self.addCleanup(lambda: events.append(('cleanup', self._testMethodName)))
            if case_cleanup is not None:
                self.addCleanup(case_cleanup)
            if case_setup is not None:
                case_setup(self)
        def tearDown(self):
            events.append(('teardown', self._testMethodName))
    Finite.__module__ = module.__name__
    Finite._fictional_module = module  # Retain unknown module cleanup custody.
    def body(self):
        events.append(('body', self._testMethodName))
        if action is not None:
            action(self)
    for method in EXPECTED:
        setattr(Finite, method, body)
    return Finite, module


class CurrentIntegrationControls(unittest.TestCase):
    """All methods are authored source controls, not executed results."""
    def setUp(self):
        self.installer = FictionalInstaller()
        self.events = []

    @contextmanager
    def wired(self, **kwargs):
        finite, module = lifecycle(self.events, self.installer, **kwargs)
        with idle_type_seam(), mock.patch.object(integration, 'AtomicPreparedAck', finite), \
             mock.patch.dict(sys.modules, {module.__name__: module}), \
             mock.patch.object(unittest.case, '_module_cleanups', module.retained_cleanups):
            yield finite
        self.assertEqual(self.installer.forbidden, [])

    def invoke(self, result=None):
        result = unittest.TestResult() if result is None else result
        return integration.run_current_atomic_cases(result, current_installer=self.installer)

    def constructions(self):
        return [e for e in self.events if isinstance(e, tuple) and e[0] == 'construct']

    def test_CI01_fixed_literal_inventory_excludes_historical_and_legacy(self):
        self.assertEqual(integration._CURRENT_METHODS, EXPECTED)
        self.assertEqual(len(EXPECTED), 32)
        self.assertEqual(len(set(EXPECTED)), 32)
        self.assertTrue(set(EXPECTED).isdisjoint(ack._PREPARED_METHOD_CASES))
        self.assertNotIn('test_legacy_root_ack_cannot_be_promoted_into_prepared_history', EXPECTED)
        with self.wired():
            journal = self.invoke()
        self.assertEqual([e[1] for e in self.constructions()], list(EXPECTED))
        self.assertEqual([r['method'] for r in journal['steps']], list(EXPECTED))

    def test_CI02_actual_constructor_only_exact_borrowed_argument(self):
        # Actual constructor, no setUp/run/class hook or resource acquisition.
        for method in EXPECTED:
            instance = ack.AtomicPreparedAck(method, current_installer=self.installer)
            self.assertIs(instance._current_installer, self.installer)
            self.assertIsNone(instance._prepared_handoff)
            self.assertIsNone(instance._current_settings_binding)
            self.assertIsNone(instance._current_installer_observation)
            self.assertEqual(instance._testMethodName, method)
            self.assertFalse(hasattr(instance, 'conn'))
        self.assertEqual(self.installer.forbidden, [])
        with self.assertRaises(AssertionError):
            ack.AtomicPreparedAck(EXPECTED[0], prepared_handoff={}, current_installer=self.installer)

    def test_CI03_lifecycle_exact_order_and_retained_removed_slots(self):
        with self.wired():
            journal = self.invoke()
        expected = [('construct', EXPECTED[0], self.installer), 'module-setup', 'class-setup']
        for index, name in enumerate(EXPECTED):
            if index:
                expected.append(('construct', name, self.installer))
            expected.extend((('setup', name), ('body', name), ('teardown', name), ('cleanup', name)))
        expected.extend(('class-teardown', 'class-cleanup', 'module-teardown', 'module-cleanup'))
        self.assertEqual(self.events, expected)
        self.assertEqual(journal['status'], 'completed')
        self.assertTrue(journal['suite_returned'])
        self.assertEqual(journal['result'].testsRun, 32)
        self.assertEqual(len(journal['cases']), 32)
        for index, row in enumerate(journal['steps']):
            self.assertIs(row['instance'], journal['cases'][index])
            self.assertEqual((row['status'], row['start_testsRun'], row['end_testsRun']),
                             ('suite-visit-returned', index, index + 1))

    def test_CI04_invalid_result_refuses_before_constructor_and_preserves_records(self):
        changes = [(name, [('fictional-record', 'retained')]) for name in integration._RESULT_LISTS]
        changes += [(name, ()) for name in integration._RESULT_LISTS]
        changes += [('shouldStop', True), ('shouldStop', 0), ('testsRun', True),
                    ('testsRun', 0.0), ('testsRun', 1), ('_testRunEntered', True),
                    ('_previousTestClass', object()), ('_moduleSetUpFailed', True),
                    ('_prepared_atomic_run', {'retained': True})]
        with self.wired():
            for field, value in changes:
                with self.subTest(field=field, value=value):
                    result = unittest.TestResult()
                    setattr(result, field, value)
                    with self.assertRaises(AssertionError):
                        self.invoke(result)
                    if field != 'shouldStop':
                        self.assertIs(getattr(result, field), value)
                    self.assertTrue(result.shouldStop)
                    self.assertEqual(self.constructions(), [])
                    original = result._current_atomic_run
                    with self.assertRaises(AssertionError):
                        self.invoke(result)
                    self.assertIs(result._current_atomic_run, original)
        with self.assertRaises(AssertionError):
            self.invoke(SimpleNamespace())

    def test_CI05_each_ordinary_non_success_stops_next_constructor(self):
        def failure(case): case.fail('fictional failure')
        def error(case): raise ValueError('fictional error')
        def subtest(case):
            with case.subTest(fictional=True): case.fail('fictional subtest')
        def skip(case): case.skipTest('fictional skip')
        def stop(case): case._outcome.result.stop()
        for action in (failure, error, subtest, skip, stop):
            self.events = []
            with self.subTest(action=action.__name__), self.wired(action=action):
                journal = self.invoke()
            self.assertEqual(journal['status'], 'stopped')
            self.assertEqual(len(self.constructions()), 1)
            self.assertIn(('cleanup', EXPECTED[0]), self.events)
            self.assertIn('class-cleanup', self.events)
            self.assertIn('module-cleanup', self.events)
        for fail in (True, False):
            self.events = []
            action = failure if fail else None
            with self.wired(action=action) as finite:
                # Expected-failure semantics belongs to ordinary unittest.
                setattr(finite, EXPECTED[0], unittest.expectedFailure(getattr(finite, EXPECTED[0])))
                journal = self.invoke()
            self.assertEqual(journal['status'], 'stopped')
            self.assertEqual(len(self.constructions()), 1)
            records = journal['result'].expectedFailures if fail else journal['result'].unexpectedSuccesses
            self.assertEqual(len(records), 1)

    def test_CI06_class_module_setup_failure_and_skip_are_zero_count_visits(self):
        for boundary in ('class_setup', 'module_setup'):
            for exception in (ValueError('fictional setup'), unittest.SkipTest('fictional setup skip')):
                self.events = []
                def refuse(): raise exception
                with self.subTest(boundary=boundary, exception=exception), self.wired(**{boundary: refuse}):
                    journal = self.invoke()
                self.assertEqual(journal['status'], 'stopped')
                self.assertEqual(journal['result'].testsRun, 0)
                self.assertEqual(len(self.constructions()), 1)
                row = journal['steps'][0]
                self.assertEqual((row['status'], row['start_testsRun'], row['end_testsRun']),
                                 ('suite-visit-returned', 0, 0))
                self.assertNotIn(('body', EXPECTED[0]), self.events)
                self.assertIn('module-cleanup' if boundary == 'module_setup' else 'class-cleanup', self.events)

    def test_CI06_instance_setup_and_final_cleanup_errors_remain_framework_owned(self):
        def setup(case): raise ValueError('fictional setup')
        with self.wired(case_setup=setup): journal = self.invoke()
        self.assertEqual(journal['result'].testsRun, 1)
        self.assertNotIn(('body', EXPECTED[0]), self.events)
        self.assertNotIn(('teardown', EXPECTED[0]), self.events)
        self.assertEqual(self.events.count(('cleanup', EXPECTED[0])), 1)
        for boundary in ('class_cleanup', 'module_cleanup'):
            self.events = []
            def refuse(): raise ValueError('fictional final cleanup')
            with self.wired(**{boundary: refuse}): journal = self.invoke()
            self.assertEqual(journal['status'], 'stopped')
            self.assertEqual(journal['result'].testsRun, 32)
            self.assertEqual(len(journal['result'].errors), 1)

    def test_CI07_final_stopTest_mutation_each_strict_field_prevents_completion(self):
        # These outcome/count/stop mutations leave ordinary fixture routing intact.
        changes = [(name, value) for name in integration._RESULT_LISTS for value in ((), ['retained'])]
        changes += [('testsRun', 32.0), ('testsRun', 31), ('shouldStop', True), ('shouldStop', 0)]
        for field, value in changes:
            with self.subTest(field=field, value=value):
                self.events = []
                class Corrupt(unittest.TestResult):
                    def stopTest(inner, test):
                        super().stopTest(test)
                        if test._testMethodName == EXPECTED[-1]: setattr(inner, field, value)
                result = Corrupt()
                with self.wired() as finite: journal = self.invoke(result)
                self.assertEqual(journal['status'], 'stopped')
                self.assertNotEqual(journal['status'], 'completed')
                self.assertEqual([event[1] for event in self.constructions()], list(EXPECTED))
                self.assertEqual([case._testMethodName for case in journal['cases']], list(EXPECTED))
                self.assertTrue(all(row['status'] == 'suite-visit-returned' for row in journal['steps']))
                self.assertEqual([(row['start_testsRun'], row['end_testsRun'])
                    for row in journal['steps'][:-1]], [(index, index + 1) for index in range(31)])
                self.assertEqual(journal['steps'][-1]['start_testsRun'], 31)
                self.assertIs(journal['steps'][-1]['end_testsRun'], value if field == 'testsRun' else result.testsRun)
                if field in integration._RESULT_LISTS: self.assertIs(getattr(result, field), value)
                self.assertEqual(self.events.count('class-cleanup'), 1)
                self.assertEqual(self.events.count('module-cleanup'), 1)
                self.assertEqual(finite._class_cleanups, [])
                self.assertEqual(finite._fictional_module.retained_cleanups, [])

    def test_CI07_final_routing_mutations_retain_skipped_cleanup_without_repair(self):
        for field, value in [('_moduleSetUpFailed', True), ('_previousTestClass', None)]:
            with self.subTest(field=field):
                self.events = []
                class CorruptRouting(unittest.TestResult):
                    def stopTest(inner, test):
                        super().stopTest(test)
                        if test._testMethodName == EXPECTED[-1]: setattr(inner, field, value)
                result = CorruptRouting()
                with self.wired() as finite:
                    module = finite._fictional_module
                    journal = self.invoke(result)
                    retained_class = tuple(finite._class_cleanups)
                    retained_module = tuple(module.retained_cleanups)
                    self.assertEqual(journal['status'], 'stopped')
                    self.assertNotEqual(journal['status'], 'completed')
                    self.assertTrue(journal['suite_returned'])
                    self.assertIsNone(journal['exception'])
                    self.assertEqual([event[1] for event in self.constructions()], list(EXPECTED))
                    self.assertEqual([case._testMethodName for case in journal['cases']], list(EXPECTED))
                    self.assertEqual([(row['status'], row['start_testsRun'], row['end_testsRun'])
                        for row in journal['steps']],
                        [('suite-visit-returned', index, index + 1) for index in range(32)])
                    self.assertEqual(result.testsRun, 32)
                    self.assertTrue(result.shouldStop)
                    self.assertIs(getattr(result, field), value)
                    self.assertIs(result._testRunEntered, False)  # Ordinary suite final store.
                    self.assertIs(result._previousTestClass, finite if field == '_moduleSetUpFailed' else None)
                    self.assertIs(result._moduleSetUpFailed, field == '_moduleSetUpFailed')
                    self.assertEqual(len(retained_class), 1)
                    self.assertEqual(len(retained_module), 1)
                    for event in ('class-teardown', 'class-cleanup', 'module-teardown', 'module-cleanup'):
                        self.assertNotIn(event, self.events)
                    # Count/list/repr cannot drain retained fixture callbacks.
                    suite = journal['suite']
                    self.assertEqual(suite.countTestCases(), 32)
                    list(suite); repr(suite); self.assertEqual(suite, suite)
                    self.assertEqual(tuple(finite._class_cleanups), retained_class)
                    self.assertEqual(tuple(module.retained_cleanups), retained_module)
                self.assertEqual(tuple(finite._class_cleanups), retained_class)
                self.assertEqual(tuple(module.retained_cleanups), retained_module)
                self.assertEqual(len(self.constructions()), 32)
                for event in ('class-teardown', 'class-cleanup', 'module-teardown', 'module-cleanup'):
                    self.assertNotIn(event, self.events)

    def test_CI07_final_class_and_module_callbacks_cannot_corrupt_completion(self):
        for boundary in ('class_cleanup', 'module_cleanup'):
            for field, value in [('failures', ()), ('testsRun', 32.0), ('skipped', ['retained'])]:
                self.events = []
                result = unittest.TestResult()
                def corrupt(): setattr(result, field, value)
                with self.wired(**{boundary: corrupt}): journal = self.invoke(result)
                self.assertEqual(journal['status'], 'stopped')
                self.assertIs(getattr(result, field), value)
                self.assertTrue(journal['suite_returned'])

    def test_CI08_inert_inspection_and_one_use_suite_and_result(self):
        inspections = []
        class Inspect(unittest.TestResult):
            def startTest(inner, case):
                suite = inner._current_atomic_run['suite']
                before = len(self.constructions())
                inspections.extend((suite.countTestCases(), list(suite), repr(suite), suite == suite))
                self.assertEqual(len(self.constructions()), before)
                super().startTest(case)
        with self.wired():
            result = Inspect()
            journal = self.invoke(result)
            suite = journal['suite']
            before = len(self.constructions())
            self.assertEqual(suite.countTestCases(), 32)
            list(suite); repr(suite); self.assertEqual(suite, suite)
            self.assertEqual(len(self.constructions()), before)
            with self.assertRaises(AssertionError): suite.run(result)
            with self.assertRaises(AssertionError): self.invoke(result)
            self.assertIs(result._current_atomic_run, journal)
        self.assertEqual(len(inspections), 128)

    def test_CI09_actual_sticky_primitive_retains_original_unknown_and_no_constructor(self):
        stop = ack.rt._shutdown._UnknownReap(object(), ())
        original = {'original': True}
        stop.current_atomic_run = original
        with self.wired() as finite:
            finite._unresolved_runtime_fixture = stop
            for result in (unittest.TestResult(), unittest.TestResult()):
                with self.assertRaises(ack.rt._shutdown._UnknownReap) as caught: self.invoke(result)
                self.assertIs(caught.exception, stop)
                self.assertIs(stop.current_atomic_run, original)
                self.assertIs(result._current_atomic_run['exception'], stop)
                self.assertIs(result._current_atomic_run['current_installer'], self.installer)
            self.assertIs(finite._unresolved_runtime_fixture, stop)
        self.assertEqual(self.constructions(), [])

    def test_CI09_actual_sticky_next_guard_after_body_prevents_next_constructor(self):
        stop = ack.rt._shutdown._UnknownReap(object(), ())
        def retain(case): type(case)._unresolved_runtime_fixture = stop
        with self.wired(action=retain) as finite:
            result = unittest.TestResult()
            with self.assertRaises(ack.rt._shutdown._UnknownReap) as caught: self.invoke(result)
            self.assertIs(caught.exception, stop)
            self.assertIs(finite._unresolved_runtime_fixture, stop)
            self.assertEqual(len(result._current_atomic_run['cases']), 1)
            self.assertFalse(result._current_atomic_run['suite_returned'])
        self.assertEqual(len(self.constructions()), 1)
        self.assertNotIn('class-cleanup', self.events)
        self.assertNotIn('module-cleanup', self.events)

    def test_CI10_propagated_interrupt_keeps_journal_and_no_second_cleanup(self):
        for kind in ('keyboard', 'unknown'):
            for boundary in ('class_setup', 'case_setup', 'action', 'case_cleanup'):
                self.events = []
                stop = KeyboardInterrupt('fictional interrupt') if kind == 'keyboard' else ack.rt._shutdown._UnknownReap(object(), ())
                def interrupt(*args): raise stop
                with self.wired(**{boundary: interrupt}):
                    result = unittest.TestResult()
                    with self.assertRaises(type(stop)) as caught: self.invoke(result)
                    journal = result._current_atomic_run
                    self.assertIs(caught.exception, stop)
                    self.assertIs(journal['exception'], stop)
                    self.assertIs(stop.current_atomic_run, journal)
                    self.assertIs(journal['current_installer'], self.installer)
                    self.assertFalse(journal['suite_returned'])
                    self.assertEqual(len(journal['cases']), 1)
                self.assertEqual(len(self.constructions()), 1)
                self.assertNotIn('class-cleanup', self.events)
                self.assertNotIn('module-cleanup', self.events)
                # If interrupted in body, ordinary tearDown/cleanup was not reached.
                if boundary == 'action':
                    self.assertNotIn(('teardown', EXPECTED[0]), self.events)
                    self.assertNotIn(('cleanup', EXPECTED[0]), self.events)

    def test_CI10_callback_interrupt_and_stop_error_keep_original_identity(self):
        stop = KeyboardInterrupt('fictional callback')
        secondary = ValueError('fictional stop callback')
        class Interrupted(unittest.TestResult):
            def stopTest(inner, case): raise stop
            def stop(inner): raise secondary
        result = Interrupted()
        with self.wired():
            with self.assertRaises(KeyboardInterrupt) as caught: self.invoke(result)
        self.assertIs(caught.exception, stop)
        self.assertIs(result._current_atomic_run['stop_error'], secondary)
        self.assertIs(result._current_atomic_run['exception'], stop)
        self.assertEqual(len(self.constructions()), 1)
        self.assertNotIn('class-cleanup', self.events)

    def test_CI11_SystemExit_is_recorded_and_framework_cleanup_returns(self):
        def exit_body(case): raise SystemExit('fictional recorded base exception')
        with self.wired(action=exit_body): journal = self.invoke()
        self.assertEqual(journal['status'], 'stopped')
        self.assertIsNone(journal['exception'])
        self.assertEqual(len(journal['result'].errors), 1)
        self.assertEqual(len(self.constructions()), 1)
        self.assertIn(('teardown', EXPECTED[0]), self.events)
        self.assertIn(('cleanup', EXPECTED[0]), self.events)
        self.assertIn('class-cleanup', self.events)

    def test_CI12_actual_idle_body_rejects_each_structural_bad_seam(self):
        changes = [('closed', True), ('autocommit', False),
                   ('info', SimpleNamespace(transaction_status=2)), ('row_factory', object())]
        for field, value in changes:
            self.events = []
            installer = FictionalInstaller()
            setattr(installer, field, value)
            with self.wired(), self.assertRaises(AssertionError):
                integration.run_current_atomic_cases(unittest.TestResult(), current_installer=installer)
            self.assertEqual(self.constructions(), [])
            self.assertEqual(installer.forbidden, [])
        with self.wired(), self.assertRaises(AssertionError):
            integration.run_current_atomic_cases(unittest.TestResult(), current_installer=None)
        self.assertEqual(self.constructions(), [])

    def test_CI12_between_case_actual_idle_refusal_returns_normal_framework_cleanup(self):
        def busy(case): self.installer.info.transaction_status = 2
        with self.wired(action=busy):
            result = unittest.TestResult()
            with self.assertRaises(AssertionError) as caught: self.invoke(result)
        journal = result._current_atomic_run
        self.assertIs(journal['exception'], caught.exception)
        self.assertTrue(journal['suite_returned'])
        self.assertEqual(journal['steps'][1]['status'], 'preflight-or-constructor-refused')
        self.assertEqual(len(self.constructions()), 1)
        self.assertEqual(self.events.count('class-cleanup'), 1)
        self.assertEqual(self.events.count('module-cleanup'), 1)

    def test_CI14_CI15_additive_source_has_no_prepared_route_or_resource_authority(self):
        source = Path(integration.__file__).read_text()
        tree = ast.parse(source)
        additions = [node for node in tree.body if getattr(node, 'name', '') in
                     ('_CurrentAtomicSuite', 'run_current_atomic_cases')]
        self.assertEqual(len(additions), 2)
        calls = [node for root in additions for node in ast.walk(root) if isinstance(node, ast.Call)]
        attributes = {node.func.attr for node in calls if isinstance(node.func, ast.Attribute)}
        self.assertTrue(attributes.isdisjoint({'classify_prepared_atomic_case', '_inputs', '_handoff',
            'connect', 'execute', 'transaction', 'close', 'reset', 'rollback', 'commit', 'join',
            'setUp', 'tearDown', 'setUpClass', 'tearDownClass', 'doCleanups', 'doClassCleanups'}))
        entry = next(node for node in additions if isinstance(node, ast.FunctionDef))
        self.assertEqual([arg.arg for arg in entry.args.args], ['result'])
        self.assertEqual([arg.arg for arg in entry.args.kwonlyargs], ['current_installer'])
        self.assertIsNone(entry.args.vararg)
        self.assertIsNone(entry.args.kwarg)
        self.assertEqual(entry.args.kw_defaults, [None])

    def test_CI02_coordinator_calls_actual_constructor_with_fictional_fixture_hooks(self):
        # Actual constructor is reached through the actual coordinator. Only
        # class/setup/body hooks are fictional lifecycle seams; no DB proof.
        actual = ack.AtomicPreparedAck
        constructor_calls = []
        def construct(method, **kwargs):
            constructor_calls.append((method, kwargs))
            return actual(method, **kwargs)
        construct._check_runtime_custody = actual._check_runtime_custody
        def setup(instance):
            self.assertIs(instance._current_installer, self.installer)
            self.assertIsNone(instance._prepared_handoff)
            self.assertIsNone(instance._current_settings_binding)
            self.assertIsNone(instance._current_installer_observation)
            self.assertFalse(hasattr(instance, 'conn'))
        with ExitStack() as seams:
            seams.enter_context(idle_type_seam())
            seams.enter_context(mock.patch.object(integration, 'AtomicPreparedAck', construct))
            seams.enter_context(mock.patch.object(actual, 'setUpClass', classmethod(lambda cls: None)))
            seams.enter_context(mock.patch.object(actual, 'setUp', setup))
            for method in EXPECTED:
                seams.enter_context(mock.patch.object(actual, method, lambda instance: None))
            journal = self.invoke()
        self.assertEqual(constructor_calls,
                         [(method, {'current_installer': self.installer}) for method in EXPECTED])
        self.assertTrue(all(type(instance) is actual for instance in journal['cases']))
        self.assertEqual(journal['status'], 'completed')
        self.assertEqual(self.installer.forbidden, [])

    def test_CI06_static_class_or_method_skip_is_counted_but_never_completed(self):
        for class_skip in (True, False):
            self.events = []
            with self.wired() as finite:
                if class_skip:
                    finite.__unittest_skip__ = True
                    finite.__unittest_skip_why__ = 'fictional class skip'
                else:
                    setattr(finite, EXPECTED[0], unittest.skip('fictional method skip')(getattr(finite, EXPECTED[0])))
                journal = self.invoke()
            self.assertEqual(journal['status'], 'stopped')
            self.assertEqual(journal['result'].testsRun, 1)
            self.assertEqual(len(journal['result'].skipped), 1)
            self.assertEqual(len(self.constructions()), 1)
            self.assertNotIn(('body', EXPECTED[0]), self.events)

    def test_CI08_before_run_inspection_and_wrong_entry_are_inert(self):
        result = unittest.TestResult()
        with self.wired() as finite:
            journal = dict(result=result, atomic_class=finite, current_installer=self.installer,
                           cases=[], steps=[dict(method=name) for name in EXPECTED])
            suite = integration._CurrentAtomicSuite(journal)
            self.assertEqual(suite.countTestCases(), 32)
            self.assertEqual(list(suite), [])
            repr(suite); self.assertEqual(suite, suite)
            self.assertEqual(self.events, [])
            with self.assertRaises(AssertionError): suite.run(unittest.TestResult())
            with self.assertRaises(AssertionError): suite.run(result, debug=True)
            self.assertEqual(self.events, [])
            self.assertFalse(suite._entered)

    def test_CI10_final_cleanup_interrupt_retains_partial_framework_history(self):
        for boundary in ('class_cleanup', 'module_cleanup'):
            self.events = []
            stop = KeyboardInterrupt('fictional final cleanup interrupt')
            def interrupt(): raise stop
            with self.wired(**{boundary: interrupt}):
                result = unittest.TestResult()
                with self.assertRaises(KeyboardInterrupt) as caught: self.invoke(result)
            journal = result._current_atomic_run
            self.assertIs(caught.exception, stop)
            self.assertIs(journal['exception'], stop)
            self.assertFalse(journal['suite_returned'])
            self.assertEqual(len(self.constructions()), 32)
            self.assertNotIn('module-cleanup', self.events)
            if boundary == 'class_cleanup': self.assertNotIn('class-cleanup', self.events)

    def test_CI11_sync_cancelled_error_is_recorded_not_uniformly_propagated(self):
        def cancel(case): raise asyncio.CancelledError('fictional synchronous cancellation')
        with self.wired(action=cancel): journal = self.invoke()
        self.assertEqual(journal['status'], 'stopped')
        self.assertIsNone(journal['exception'])
        self.assertEqual(len(journal['result'].errors), 1)
        self.assertEqual(len(self.constructions()), 1)
        self.assertIn(('cleanup', EXPECTED[0]), self.events)
        self.assertIn('class-cleanup', self.events)

    def test_CI12_preflight_mutation_cannot_authorize_next_constructor(self):
        # Actual idle remains called; the seam changes result only after it
        # returns at the third call (entry, first constructor, next constructor).
        actual_idle = ack.preparation.idle
        result = unittest.TestResult()
        calls = []
        def mutate(installer):
            actual_idle(installer)
            calls.append(installer)
            if len(calls) == 3:
                result.skipped.append(('fictional', 'preflight callback'))
        with self.wired(), mock.patch.object(ack.preparation, 'idle', side_effect=mutate):
            journal = self.invoke(result)
        self.assertEqual(len(self.constructions()), 1)
        self.assertEqual(journal['status'], 'stopped')
        self.assertEqual(journal['steps'][1]['status'], 'stopped-after-preflight')
        self.assertIn('class-cleanup', self.events)
        self.assertEqual(result.skipped, [('fictional', 'preflight callback')])

    def test_CI12_constructor_known_refusal_leaves_normal_cleanup_to_suite(self):
        original = ValueError('fictional second no-effect constructor refusal')
        def construct(case):
            if case._testMethodName == EXPECTED[1]: raise original
        result = unittest.TestResult()
        with self.wired(constructor=construct):
            with self.assertRaises(ValueError) as caught: self.invoke(result)
        journal = result._current_atomic_run
        self.assertIs(caught.exception, original)
        self.assertIs(journal['exception'], original)
        self.assertTrue(journal['suite_returned'])
        self.assertEqual(len(journal['cases']), 1)
        self.assertEqual(len(self.constructions()), 2)
        self.assertEqual(self.events.count('class-cleanup'), 1)
        self.assertEqual(self.events.count('module-cleanup'), 1)

    def test_CI14_complete_prepared_prefix_remains_exact(self):
        source = Path(integration.__file__).read_bytes()
        self.assertEqual(hashlib.sha256(source[:10190]).hexdigest(),
                         'f9c18eee3def8085e9171560f2938b1ce099b818355f9ba3ca0c1b62c8090da4')

    def test_CI05_strict_outcome_gate_omission_is_causally_detected(self):
        def skip(case): case.skipTest('fictional gate discriminator')
        with self.wired(action=skip): baseline = self.invoke()
        self.assertEqual(len(self.constructions()), 1)
        self.assertEqual(baseline['status'], 'stopped')
        self.events = []
        # This single isolated predicate omission must fail the same independent
        # constructor-count assertion, even with failfast=False and normal visits.
        with self.wired(action=skip), mock.patch.object(integration, '_result_problem', return_value=False):
            mutant = self.invoke()
        with self.assertRaises(AssertionError): self.assertEqual(len(self.constructions()), 1)
        self.assertEqual(len(self.constructions()), 32)
        self.assertEqual(len(mutant['result'].skipped), 32)

    def test_CI07_final_predicate_omission_is_causally_detected(self):
        result = unittest.TestResult()
        def corrupt(): result.failures = ()
        with self.wired(module_cleanup=corrupt): baseline = self.invoke(result)
        self.assertEqual(baseline['status'], 'stopped')
        self.events = []
        result = unittest.TestResult()
        with self.wired(module_cleanup=corrupt), mock.patch.object(integration, '_result_problem', return_value=False):
            mutant = self.invoke(result)
        with self.assertRaises(AssertionError): self.assertEqual(mutant['status'], 'stopped')
        self.assertEqual(mutant['status'], 'completed')
        self.assertIs(result.failures, ())

    def test_CI09_sticky_guard_omission_has_independent_constructor_effect(self):
        stop = ack.rt._shutdown._UnknownReap(object(), ())
        with self.wired() as finite:
            finite._unresolved_runtime_fixture = stop
            with self.assertRaises(ack.rt._shutdown._UnknownReap): self.invoke()
        self.assertEqual(self.constructions(), [])
        # Separate fictional class/attempt; never clear or resume the baseline
        # retained class or any actual Atomic/native custody.
        self.events = []
        with self.wired() as mutant_class:
            mutant_class._unresolved_runtime_fixture = stop
            with mock.patch.object(mutant_class, '_check_runtime_custody', return_value=None):
                mutant = self.invoke()
            self.assertIs(mutant_class._unresolved_runtime_fixture, stop)
        with self.assertRaises(AssertionError): self.assertEqual(self.constructions(), [])
        self.assertEqual(len(mutant['cases']), 32)

    def test_CI12_idle_omission_has_independent_constructor_effect(self):
        self.installer.closed = True
        with self.wired(), self.assertRaises(AssertionError): self.invoke()
        self.assertEqual(self.constructions(), [])
        # Only this guard is omitted; no native connection or inherited DB test
        # runs. The forbidden-construction assertion now fails independently.
        with self.wired(), mock.patch.object(ack.preparation, 'idle', return_value=None):
            mutant = self.invoke()
        with self.assertRaises(AssertionError): self.assertEqual(self.constructions(), [])
        self.assertEqual(len(mutant['cases']), 32)
        self.assertEqual(self.installer.forbidden, [])

    def test_CI10_known_preflight_preserves_each_secondary_stop_exception(self):
        original = ValueError('fictional known constructor refusal')
        first = ValueError('fictional first stop error')
        second = ValueError('fictional second stop error')
        class FailingStop(unittest.TestResult):
            calls = 0
            def stop(inner):
                inner.calls += 1
                raise first if inner.calls == 1 else second
        def construct(case):
            if case._testMethodName == EXPECTED[1]: raise original
        result = FailingStop()
        with self.wired(constructor=construct):
            with self.assertRaises(ValueError) as caught: self.invoke(result)
        journal = result._current_atomic_run
        self.assertIs(caught.exception, original)
        self.assertIs(journal['exception'], original)
        self.assertIs(journal['stop_error'], first)
        self.assertEqual(journal['additional_stop_errors'], [second])
        self.assertTrue(journal['suite_returned'])
        self.assertEqual(self.events.count('class-cleanup'), 1)
        self.assertEqual(self.events.count('module-cleanup'), 1)

    def test_CI07_between_case_framework_context_corruption_stops_before_constructor(self):
        for field, value in [('_testRunEntered', False), ('_previousTestClass', None),
                             ('_moduleSetUpFailed', True)]:
            self.events = []
            class CorruptContext(unittest.TestResult):
                def stopTest(inner, case):
                    super().stopTest(case)
                    setattr(inner, field, value)
            result = CorruptContext()
            with self.wired(): journal = self.invoke(result)
            self.assertEqual(journal['status'], 'stopped')
            self.assertEqual(len(self.constructions()), 1)
            self.assertEqual(journal['steps'][1]['status'], 'stopped-before-preflight')
            # The coordinator does not repair callback-corrupted framework fields
            # or manually perform skipped cleanup. Qualification stays refused.
            self.assertEqual(result.testsRun, 1)

    def test_CI08_benign_assignment_hook_refusal_and_omission_have_independent_effects(self):
        idle_calls, observations = [], []
        actual_idle = ack.preparation.idle
        def observed_idle(installer):
            idle_calls.append(installer)
            return actual_idle(installer)
        owner = self
        class AssignmentInspector(unittest.TestResult):
            def __setattr__(inner, name, value):
                # Exact legitimate assignment first; no fabricated context/outcome.
                super().__setattr__(name, value)
                if name == '_testRunEntered' and value is True:
                    journal = inner.__dict__.get('_current_atomic_run')
                    if journal is not None and journal['suite'] is not None:
                        before = (len(owner.constructions()), len(idle_calls))
                        inspected = list(journal['suite'])
                        after = (len(owner.constructions()), len(idle_calls))
                        observations.append((before, after, [case._testMethodName for case in inspected]))
        with self.wired(), mock.patch.object(ack.preparation, 'idle', side_effect=observed_idle):
            result = AssignmentInspector()
            with self.assertRaises(AssertionError): self.invoke(result)
            self.assertEqual(self.constructions(), [])
            self.assertEqual(idle_calls, [])
            self.assertEqual(observations, [])
            self.assertNotIn('_current_atomic_run', result.__dict__)
            self.assertFalse(result.shouldStop)
        # The private suite also refuses this shape before arming generation.
        with self.wired() as finite:
            direct_result = AssignmentInspector()
            direct_journal = dict(result=direct_result, atomic_class=finite,
                current_installer=self.installer, cases=[], steps=[dict(method=name) for name in EXPECTED])
            suite = integration._CurrentAtomicSuite(direct_journal)
            direct_journal['suite'] = suite
            direct_result._current_atomic_run = direct_journal
            with self.assertRaises(AssertionError): suite.run(direct_result)
            self.assertFalse(suite._entered)
            self.assertFalse(suite._generating)
            self.assertEqual(self.constructions(), [])
            self.assertEqual(observations, [])
            self.assertEqual(idle_calls, [])
        # A separate fictional result/fixture; omit only the new shape restriction.
        self.events = []
        with self.wired(), mock.patch.object(ack.preparation, 'idle', side_effect=observed_idle), \
             mock.patch.object(integration, '_current_result_shape', return_value=None):
            mutant = self.invoke(AssignmentInspector())
        self.assertEqual(observations, [((0, 1), (1, 2), [EXPECTED[0]])])
        before, after, inspected = observations[0]
        # Independent oracles fail on inspection's own constructor and idle effects.
        with self.assertRaises(AssertionError): self.assertEqual(after[0], before[0])
        with self.assertRaises(AssertionError): self.assertEqual(after[1], before[1])
        self.assertEqual([event[1] for event in self.constructions()], [EXPECTED[0]])
        self.assertEqual(idle_calls, [self.installer, self.installer])
        self.assertEqual(mutant['status'], 'stopped')  # Late refusal did not prevent either effect.
        self.assertEqual(mutant['result'].testsRun, 1)
        self.assertEqual((mutant['steps'][0]['start_testsRun'], mutant['steps'][0]['end_testsRun']), (0, 0))
        self.assertEqual(len(mutant['cases']), 1)

    def test_CI08_inherited_attribute_hooks_and_state_descriptors_refuse_without_access(self):
        effects = []
        def read(inner, name):
            effects.append(('read', name))
            return object.__getattribute__(inner, name)
        def missing(inner, name):
            effects.append(('missing', name))
            raise AttributeError(name)
        def write(inner, name, value):
            effects.append(('write', name))
            object.__setattr__(inner, name, value)
        def delete(inner, name):
            effects.append(('delete', name))
            object.__delattr__(inner, name)
        class ReadDescriptor:
            def __get__(inner, instance, owner):
                effects.append('descriptor-read')
                return False
        class WriteDescriptor:
            def __set__(inner, instance, value): effects.append('descriptor-write')
        class DeleteDescriptor:
            def __delete__(inner, instance): effects.append('descriptor-delete')
        class InheritedReadDescriptor(ReadDescriptor): pass
        class InheritedWriteDescriptor(WriteDescriptor): pass
        class InheritedDeleteDescriptor(DeleteDescriptor): pass
        # Independent field literal includes both journal markers and all guarded state.
        fields = ('failures', 'errors', 'skipped', 'expectedFailures', 'unexpectedSuccesses',
                  'shouldStop', 'testsRun', '_testRunEntered', '_previousTestClass',
                  '_moduleSetUpFailed', '_current_atomic_run', '_prepared_atomic_run')
        shapes = [(name, hook) for name, hook in
                  [('__getattribute__', read), ('__getattr__', missing),
                   ('__setattr__', write), ('__delattr__', delete)]]
        shapes += [(field, descriptor()) for field in fields for descriptor in
                   (ReadDescriptor, WriteDescriptor, DeleteDescriptor,
                    InheritedReadDescriptor, InheritedWriteDescriptor, InheritedDeleteDescriptor)]
        for inherited in (False, True):
            for name, hook in shapes:
                with self.subTest(inherited=inherited, attribute=name, kind=type(hook).__name__):
                    self.events = []
                    parent = type('FictionalResultParent', (unittest.TestResult,), {})
                    cls = type('FictionalResultChild', (parent,), {}) if inherited else parent
                    result = cls()  # Install interception after ordinary initialization.
                    setattr(parent, name, hook)
                    effects.clear()
                    with self.wired(), mock.patch.object(ack.preparation, 'idle') as idle:
                        with self.assertRaises(AssertionError): self.invoke(result)
                        self.assertEqual(effects, [])
                        self.assertEqual(self.constructions(), [])
                        idle.assert_not_called()
        class FictionalMeta(type): pass
        class CustomMetaResult(unittest.TestResult, metaclass=FictionalMeta): pass
        self.events = []
        with self.wired(), mock.patch.object(ack.preparation, 'idle') as idle:
            with self.assertRaises(AssertionError): self.invoke(CustomMetaResult())
            self.assertEqual(self.constructions(), [])
            idle.assert_not_called()

    def test_CI08_ordinary_inherited_result_callbacks_remain_supported_and_inspection_inert(self):
        calls, idle_calls = [], []
        actual_idle = ack.preparation.idle
        def observed_idle(installer):
            idle_calls.append(installer)
            return actual_idle(installer)
        owner = self
        class CallbackParent(unittest.TestResult):
            def addSuccess(inner, case):
                before = (len(owner.constructions()), len(idle_calls))
                list(inner._current_atomic_run['suite'])
                owner.assertEqual((len(owner.constructions()), len(idle_calls)), before)
                calls.append(('success', case._testMethodName))
                super().addSuccess(case)
            def stopTest(inner, case):
                calls.append(('stop', case._testMethodName))
                super().stopTest(case)
        class CallbackChild(CallbackParent):
            def startTest(inner, case):
                calls.append(('start', case._testMethodName))
                super().startTest(case)
        with self.wired(), mock.patch.object(ack.preparation, 'idle', side_effect=observed_idle):
            journal = self.invoke(CallbackChild())
        self.assertEqual(journal['status'], 'completed')
        self.assertEqual(calls, [(kind, method) for method in EXPECTED for kind in ('start', 'success', 'stop')])
        self.assertEqual(len(idle_calls), 33)
        self.assertEqual([event[1] for event in self.constructions()], list(EXPECTED))

    def test_CI08_state_value_metadata_properties_refuse_without_public_or_private_observation(self):
        for metadata in ('__mro__', '__dict__'):
            for inherited in (False, True):
                for entry in ('public', 'private'):
                    with self.subTest(metadata=metadata, inherited=inherited, entry=entry):
                        self.events = []
                        metadata_effects, state_effects = [], []
                        def observe_metadata(cls):
                            metadata_effects.append(metadata)
                            # Return authentic builtin metadata, never forged context.
                            return type.__dict__[metadata].__get__(cls, type(cls))
                        MetadataMeta = type('FictionalMetadataMeta', (type,),
                                            {metadata: property(observe_metadata)})
                        class StateDescriptor(metaclass=MetadataMeta):
                            def __get__(inner, instance, owner):
                                state_effects.append('state-read')
                                return False
                        class PlainResult(unittest.TestResult):
                            _testRunEntered = StateDescriptor()
                        class ChildResult(PlainResult): pass
                        result = (ChildResult if inherited else PlainResult)()
                        self.assertIs(type(type(result)), type)
                        self.assertEqual(metadata_effects, [])
                        self.assertEqual(state_effects, [])
                        before = dict(result.__dict__)
                        with self.wired() as finite, mock.patch.object(ack.preparation, 'idle') as idle:
                            if entry == 'private':
                                journal = dict(result=result, atomic_class=finite,
                                    current_installer=self.installer, cases=[],
                                    steps=[dict(method=name) for name in EXPECTED])
                                suite = integration._CurrentAtomicSuite(journal)
                                journal['suite'] = suite
                            with self.assertRaisesRegex(AssertionError,
                                    'ordinary result state metaclass required'):
                                if entry == 'public': self.invoke(result)
                                else: suite.run(result)
                            self.assertEqual(metadata_effects, [])
                            self.assertEqual(state_effects, [])
                            self.assertEqual(result.__dict__, before)
                            self.assertNotIn('_current_atomic_run', result.__dict__)
                            self.assertEqual(result.testsRun, 0)
                            self.assertIs(result.shouldStop, False)
                            self.assertEqual(self.events, [])
                            self.assertEqual(self.constructions(), [])
                            idle.assert_not_called()
                            if entry == 'private':
                                self.assertFalse(suite._entered)
                                self.assertFalse(suite._generating)
                                self.assertFalse(suite._iterator_claimed)
                                self.assertEqual(journal['cases'], [])
                                self.assertEqual(journal['steps'], [dict(method=name) for name in EXPECTED])
                                self.assertIs(suite.journal, journal)

    def test_CI08_only_state_metaclass_boundary_omission_exposes_authentic_metadata_observation(self):
        actual_require = ack.preparation.require
        for metadata in ('__mro__', '__dict__'):
            for entry in ('public', 'private'):
                with self.subTest(metadata=metadata, entry=entry):
                    self.events = []
                    metadata_effects, state_effects, omitted_checks = [], [], []
                    def observe_metadata(cls):
                        metadata_effects.append(metadata)
                        return type.__dict__[metadata].__get__(cls, type(cls))
                    MetadataMeta = type('FictionalMetadataMeta', (type,),
                                        {metadata: property(observe_metadata)})
                    class StateDescriptor(metaclass=MetadataMeta):
                        def __get__(inner, instance, owner):
                            state_effects.append('state-read')
                            return False
                    class PlainResult(unittest.TestResult):
                        _testRunEntered = StateDescriptor()
                    result = PlainResult()
                    self.assertIs(type(PlainResult), type)
                    self.assertEqual(metadata_effects, [])
                    self.assertEqual(state_effects, [])
                    before = dict(result.__dict__)
                    def omit_only_new_boundary(ok, message):
                        if message == 'ordinary result state metaclass required':
                            omitted_checks.append(ok)
                            return
                        return actual_require(ok, message)
                    with self.wired() as finite, mock.patch.object(ack.preparation, 'idle') as idle, \
                         mock.patch.object(ack.preparation, 'require', side_effect=omit_only_new_boundary):
                        if entry == 'private':
                            journal = dict(result=result, atomic_class=finite,
                                current_installer=self.installer, cases=[],
                                steps=[dict(method=name) for name in EXPECTED])
                            suite = integration._CurrentAtomicSuite(journal)
                            journal['suite'] = suite
                        # Every existing predicate stays active. Descriptor refusal
                        # is later than the independently observed metadata read.
                        with self.assertRaisesRegex(AssertionError,
                                'current result state descriptors unsupported'):
                            if entry == 'public': self.invoke(result)
                            else: suite.run(result)
                        self.assertEqual(omitted_checks, [False])
                        with self.assertRaises(AssertionError): self.assertEqual(metadata_effects, [])
                        self.assertEqual(metadata_effects, [metadata])
                        self.assertEqual(state_effects, [])
                        self.assertEqual(result.__dict__, before)
                        self.assertNotIn('_current_atomic_run', result.__dict__)
                        self.assertEqual(result.testsRun, 0)
                        self.assertIs(result.shouldStop, False)
                        self.assertEqual(self.events, [])
                        self.assertEqual(self.constructions(), [])
                        idle.assert_not_called()
                        if entry == 'private':
                            self.assertFalse(suite._entered)
                            self.assertFalse(suite._generating)
                            self.assertFalse(suite._iterator_claimed)
                            self.assertEqual(journal['cases'], [])
                            self.assertEqual(journal['steps'], [dict(method=name) for name in EXPECTED])
