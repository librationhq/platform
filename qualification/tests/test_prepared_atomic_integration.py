"""6206 focused integration/control SOURCE. ALL BEHAVIOR UNRUN.

Full-path controls keep actual classifier, constructor/setup and original tests;
only existing external source/SQL/product/participant seams are fictional.
Lifecycle-only controls are explicitly separate. No native/installation proof,
DB acquisition, historical producer invocation or new acceptance floor follows.
"""
from contextlib import ExitStack, contextmanager
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest import mock

from qualification import prepared_atomic_integration as integration
from qualification import prepared_atomic_cutover as cut
from qualification.tests import test_prepared_atomic_cutover as literals
from qualification.tests import test_prepared_atomic_consumer as consumer
from packages.spine.tests import test_prepared_page_ack as ack
from packages.spine.tests import configured_page_preparation_fixture as configured

METHODS = (
    ('nonfinite_clock', 'test_nonfinite_current_clock_after_prepare_is_unconfigured_and_atomic'),
    ('finite_policy_mismatch', 'test_finite_current_clock_policy_mismatch_remains_conflict_and_atomic'),
    ('absent_head', 'test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only'),
)
LIMITS = dict(statement_timeout_ms=5000, lock_timeout_ms=4000)


class Owner(literals.ModelConnection):
    def close(self):
        self.log.append(('FORBIDDEN_CLOSE', 'installer'))
        raise AssertionError('borrowed installer close')
    def rollback(self):
        self.log.append(('FORBIDDEN_ROLLBACK', 'installer'))
        raise AssertionError('compensating installer rollback')
    def reset(self):
        self.log.append(('FORBIDDEN_RESET', 'installer'))
        raise AssertionError('borrowed installer reset')


class Current(consumer.Borrowed):
    """Share the classifier's committed row with the existing consumer seam.

    This transports a fictional INSERT/COMMIT store response, not a second
    classifier. Once visible, deliberate consumer corruption stays untouched.
    """
    def execute(self, sql, args=None):
        if self.store.get('inserted') is not None and not self.store.get('visible'):
            self.store['snapshot'] = literals.model_current(self.evidence, self.store['inserted'], ordinary=True)
            self.store['visible'] = True
        return super().execute(sql, args)


def resources():
    cases = literals.model_cases()
    bundles, stores, logs = {}, {}, {}
    for case, method in METHODS:
        evidence = json.loads(cases[case]['historical_bytes'])
        log = []
        store = dict(snapshot=literals.model_current(evidence, ordinary=True),
            heads=[], holder_released=False)
        owner = Owner(evidence, log, owner=True, store=store)
        roles = ['observer', 'ordinary'] + (['holder', 'worker', 'source'] if case == 'absent_head' else [])
        current = {role: Current(evidence, log, store, role, 201+n) for n, role in enumerate(roles)}
        bundles[case] = dict(installer=owner, ordinary=current['ordinary'], observer=current['observer'],
            contention={role: current[role] for role in ('holder', 'worker', 'source')}
            if case == 'absent_head' else None)
        stores[case], logs[case] = store, log
    return cases, bundles, stores, logs


def isolated_atomic_class():
    """Borrow actual callable bodies in a local sticky class; inherit no34 tests.

    Only uncertain-lifecycle controls use this class, so no actual Atomic class
    state is reset after an unknown outcome. The retained local class stays held.
    """
    actual = ack.AtomicPreparedAck
    class Retained(ack.rt._RuntimeFixtureCustody, unittest.TestCase):
        def __init__(self, methodName, *, prepared_handoff):
            # An explicit local constructor avoids the actual constructor's
            # zero-argument super cell requiring inheritance of all34 tests.
            unittest.TestCase.__init__(self, methodName)
            self._prepared_handoff = prepared_handoff
        setUpClass = classmethod(actual.setUpClass.__func__)
        setUp = actual.setUp
        _set_up_prepared_case = actual._set_up_prepared_case
        _prepared_resources = actual._prepared_resources
        _prepared_observation = actual._prepared_observation
        _prepared_preread = actual._prepared_preread
        _prepared_clock_companion = actual._prepared_clock_companion
        _prepared_unchanged = actual._prepared_unchanged
        ack = actual.ack
        snapshot = actual.snapshot
        test_nonfinite_current_clock_after_prepare_is_unconfigured_and_atomic = actual.test_nonfinite_current_clock_after_prepare_is_unconfigured_and_atomic
        test_finite_current_clock_policy_mismatch_remains_conflict_and_atomic = actual.test_finite_current_clock_policy_mismatch_remains_conflict_and_atomic
        test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only = actual.test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only
    return Retained


class IntegrationControls(unittest.TestCase):
    def setUp(self):
        self.cases, self.bundles, self.stores, self.logs = resources()
        self.result = unittest.TestResult()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(consumer.source_seams())
        self.journey = self.stack.enter_context(mock.patch.object(ack.journeys.SourceCaptureJourneys,
            'setUp', side_effect=AssertionError('unrelated genesis reached')))
        self.returned, self.classified, self.participants, self.retained = {}, [], [], []
        actual = cut.classify_prepared_atomic_case
        def classify(installer, observer, **arguments):
            case = arguments['case']
            self.classified.append(case)
            self.assertIs(arguments['historical_cases'], self.cases)
            value = actual(installer, observer, **arguments)
            self.returned[case] = value
            return value
        self.classifier = self.stack.enter_context(mock.patch.object(cut,
            'classify_prepared_atomic_case', side_effect=classify))

    def invoke(self):
        return integration.run_prepared_atomic_cases(self.result, historical_cases=self.cases,
            resources_by_case=self.bundles, limits=LIMITS)

    def no_sql(self):
        self.assertTrue(all(log == [] for log in self.logs.values()))
        self.assertEqual(self.classified, [])

    def no_compensation(self):
        self.assertFalse(any(row[0].startswith('FORBIDDEN')
            for log in self.logs.values() for row in log))
        self.assertEqual(len(self.classified), len(set(self.classified)))

    @contextmanager
    def full_path(self, *, atomic_class=None, manifest_change=None, participant_change=None):
        """Real class fixture with fictional input resources, never its stub.

        The manifest contains actual selected Python leaf bytes. This exercises
        its existing basis/version/hash checks; it is not a complete installed
        source/SQL composition or an authenticated external qualification.
        """
        atomic_class = atomic_class or ack.AtomicPreparedAck
        original_path = ack.Path
        self.assertIs(consumer.ConfiguredPreparationFixture, configured.ConfiguredPreparationFixture)
        self.assertIs(configured.AtomicPreparedAck, ack.AtomicPreparedAck)
        self.assertIs(configured.preparation, ack.preparation)
        manifest = dict(basis='7d9185acef112b0da5b3123350f9de6e9428066c',
            numeric_versions=[f'{n:04d}' for n in range(1,139)], leaves=[
                dict(path=str(Path(ack.__file__)), SHA256='60c02986eb6daa8f7637adf92b3d19e421687c02d68b20b50869a92912c3ddab'),
                dict(path=str(Path(ack.preparation.__file__)), SHA256='eeb0730eaeb70c399e8fc982cf4ee7d3de39e3699581c506fa106985c44f3a3f'),
                dict(path=str(Path(configured.__file__)), SHA256='203cfdfd9fd03dab90b8be16d144ab1d3b2ddf2d7e68f8b5e592560378985d4f'),
                dict(path=str(Path(cut.__file__)), SHA256='3cabeaeb10b381181a322dbc9b791f17fcd2c44e0dc8a20428651d1819e8dbf7')])
        if manifest_change is not None:
            manifest_change(manifest)
        fake = SimpleNamespace(DSN='fictional-original')
        def path(value):
            if value == 'fictional6206-manifest':
                return SimpleNamespace(read_text=lambda: json.dumps(manifest))
            return original_path(value)
        def participant(**kwargs):
            item = consumer.ControlledParticipant(**kwargs)
            self.participants.append(item)
            joined = item.join
            def join(timeout):
                self.assertTrue(self.stores['absent_head']['holder_released'])
                self.logs['absent_head'].append(('JOIN', True))
                return joined(timeout)
            item.join = join
            if participant_change is not None:
                participant_change(item)
            return item
        def product(conn, **arguments):
            case = next(name for name, bundle in self.bundles.items() if
                conn is bundle['ordinary'] or bundle['contention'] is not None and
                conn is bundle['contention']['worker'])
            bundle, store = self.bundles[case], self.stores[case]
            if case != 'absent_head':
                self.assertIs(conn, bundle['ordinary'])
                self.assertIsNotNone(arguments['at'].utcoffset())
                kind, constraint = ((ack.delivery.Unconfigured, 'paging_ack_unconfigured')
                    if case == 'nonfinite_clock' else (ack.delivery.Conflict, 'paging_ack_binding'))
                with conn.transaction():
                    raise kind('fictional original product refusal') from consumer.RefusalCause(constraint)
            self.assertIsNone(arguments['at'])
            self.assertTrue(store['holder_released'])
            with conn.transaction():
                seed = conn.evidence['seed']
                store['heads'] = [(1,'legacy_unqualified')]
                store['pair'] = (consumer.NOW, seed['primary'])
                store['flow_pair'] = store['pair']
                return dict(phase='acknowledged')
        environment = dict(PREPARED_ACK_6047_AUTHORIZED='isolated-qualification',
            PREPARED_ACK_6047_DSN='fictional-borrowed', PREPARED_ACK_6047_COMPOSITION='fictional6206-manifest')
        with mock.patch.object(integration, 'AtomicPreparedAck', atomic_class), \
             mock.patch.object(ack, 'db_util', fake), mock.patch.object(ack, 'Path', side_effect=path), \
             mock.patch.dict(ack.os.environ, environment), \
             mock.patch.object(ack.rt._shutdown.threading, 'Thread', side_effect=participant), \
             mock.patch.object(ack.delivery, 'acknowledge_delivery', side_effect=product):
            yield fake
        # External response seams alone restore here. An unknown class's own
        # DSN patcher/ExitStack/guard are NOT stopped, reset, reaped or closed.

    def test_I01_actual_classifier_constructor_setup_original_three_fixed_order(self):
        original_cleanup = ack.AtomicPreparedAck._close_runtime_class_resource.__func__
        cleaned = []
        def cleanup(cls, close):
            cleaned.append(cls)
            return original_cleanup(cls, close)
        with self.full_path() as fake, mock.patch.object(ack.AtomicPreparedAck,
                '_close_runtime_class_resource', classmethod(cleanup)):
            journal = self.invoke()
            self.assertEqual(fake.DSN, 'fictional-original')
        self.assertEqual(journal['status'], 'completed')
        self.assertEqual(self.classified, [name for name, method in METHODS])
        self.assertEqual(self.result.testsRun, 3)
        self.assertFalse(self.result.errors or self.result.failures or self.result.skipped)
        self.assertEqual(cleaned, [ack.AtomicPreparedAck])
        for index, record in enumerate(journal['steps']):
            name, method = METHODS[index]
            instance = record['instance']
            self.assertIs(type(instance), ack.AtomicPreparedAck)
            self.assertEqual(instance._testMethodName, method)
            self.assertIs(record['cutover'], self.returned[name])
            self.assertIs(instance._prepared_handoff['cutover'], self.returned[name])
            self.assertIs(instance._prepared_handoff['historical_cases'], self.cases)
            self.assertIs(instance.conn, self.bundles[name]['ordinary'])
            self.assertIs(record['resources'], self.bundles[name])
            self.assertTrue(instance._prepared_bound)
            self.assertNotIn('installer', instance._prepared_handoff)
            self.assertIs(journal['cases'][index], instance)
            commit = self.logs[name].index(('COMMIT_RESPONSE', True))
            update = next(i for i, row in enumerate(self.logs[name]) if 'UPDATE spine.' in str(row))
            self.assertLess(commit, update)
        self.assertEqual(len(journal['cases']), 3)  # Suite removed slots, not journal ownership.
        self.assertEqual(journal['suite']._tests, [None,None,None])
        self.assertEqual(self.participants[0].log, ['start','join'])
        self.journey.assert_not_called()
        self.no_compensation()

    def test_I02_complete_historical_inputs_refuse_before_sql(self):
        for change in (lambda: self.cases.pop('absent_head'),
                lambda: self.cases.update(extra=self.cases['nonfinite_clock']),
                lambda: self.cases['absent_head']['retained_historical_commitment'].update(SHA256='0'*64)):
            with self.subTest(change=change):
                self.cases, self.bundles, self.stores, self.logs = resources()
                self.result = unittest.TestResult()
                change()
                with self.assertRaises(cut._data.WitnessRefused): self.invoke()
                self.no_sql()

    def test_I03_all_resource_structures_are_checked_before_first_sql(self):
        changes = (
            lambda: self.bundles.pop('absent_head'),
            lambda: self.bundles.update(extra=self.bundles['absent_head']),
            lambda: self.bundles['absent_head'].pop('installer'),
            lambda: self.bundles['absent_head'].update(extra=True),
            lambda: self.bundles['nonfinite_clock'].update(contention={}),
            lambda: self.bundles['absent_head']['contention'].pop('source'),
            lambda: self.bundles['absent_head']['contention'].update(extra=True),
            lambda: self.bundles['absent_head'].update(observer=None),
            lambda: self.bundles['absent_head'].update(ordinary=self.bundles['absent_head']['observer']),
            lambda: self.bundles['finite_policy_mismatch'].update(ordinary=self.bundles['nonfinite_clock']['ordinary']),
        )
        for change in changes:
            with self.subTest(change=change):
                self.cases, self.bundles, self.stores, self.logs = resources()
                self.result = unittest.TestResult()
                change()
                with self.assertRaises(cut._data.WitnessRefused): self.invoke()
                self.no_sql()

    def test_I04_selected_limit_validation_before_sql(self):
        for value in ({}, dict(LIMITS, statement_timeout_ms=True), dict(LIMITS, lock_timeout_ms=0),
                dict(LIMITS, statement_timeout_ms=5001), dict(LIMITS, lock_timeout_ms=4001)):
            with self.subTest(value=value):
                self.result = unittest.TestResult()
                with self.assertRaises(cut._data.WitnessRefused):
                    integration.run_prepared_atomic_cases(self.result, historical_cases=self.cases,
                        resources_by_case=self.bundles, limits=value)
                self.no_sql()

    def test_I05_real_classifier_commit_uncertainty_retains_no_consumer_or_replay(self):
        failure = literals.ModeledCommitFailure('fictional commit response unknown')
        failure.may_be_durable = True
        self.bundles['nonfinite_clock']['installer'].commit_error = failure
        with self.assertRaises(literals.ModeledCommitFailure) as caught: self.invoke()
        self.assertIs(caught.exception, failure)
        journal = self.result._prepared_atomic_run
        self.assertIs(journal['exception'], failure)
        self.assertIs(failure.prepared_atomic_run, journal)
        self.assertIs(journal['resources_by_case'], self.bundles)
        self.assertEqual(journal['cases'], [])
        self.assertEqual(self.classified, ['nonfinite_clock'])
        self.assertIsNotNone(self.stores['nonfinite_clock']['inserted'])
        self.assertEqual(self.logs['nonfinite_clock'].count(('COMMIT_ERROR', True)), 1)
        self.assertTrue(self.result.shouldStop)
        with self.assertRaises(cut._data.WitnessRefused): self.invoke()
        self.assertEqual(self.classified, ['nonfinite_clock'])
        self.no_compensation()

    def test_I06_real_observer_uncertain_exit_stops_before_constructor(self):
        failure = RuntimeError('fictional observer exit unknown')
        observer = self.bundles['nonfinite_clock']['observer']
        observer.exit_error = failure
        with self.assertRaises(RuntimeError) as caught: self.invoke()
        self.assertIs(caught.exception, failure)
        self.assertEqual(self.result._prepared_atomic_run['cases'], [])
        self.assertEqual(self.classified, ['nonfinite_clock'])
        self.assertIn(('COMMIT_RESPONSE', True), self.logs['nonfinite_clock'])
        self.assertEqual(observer.exit_count, 1)
        self.assertIs(self.result._prepared_atomic_run['resources_by_case']['nonfinite_clock']['observer'], observer)
        self.no_compensation()

    def test_I07_actual_source_guard_refuses_before_sql(self):
        with mock.patch.object(cut._current, '_sources', return_value=dict(literals.SOURCES, extra=True)):
            with self.assertRaises(cut._data.WitnessRefused): self.invoke()
        self.assertTrue(all(log == [] for log in self.logs.values()))
        self.assertEqual(self.classified, ['nonfinite_clock'])
        self.assertEqual(self.result._prepared_atomic_run['cases'], [])

    def test_I08_omitted_connection_handoff_reaches_real_consumer_guard(self):
        actual = integration._handoff
        def omitted(*args):
            value = actual(*args)
            del value['ordinary']
            return value
        with self.full_path(), mock.patch.object(integration, '_handoff', side_effect=omitted):
            journal = self.invoke()
        self.assertEqual(journal['status'], 'stopped')
        self.assertEqual(self.classified, ['nonfinite_clock'])
        self.assertEqual(self.result.testsRun, 1)
        self.assertEqual(len(self.result.errors), 1)
        self.assertIn('closed prepared handoff required', self.result.errors[0][1])
        self.assertIs(journal['steps'][0]['cutover'], self.returned['nonfinite_clock'])
        self.assertFalse(hasattr(journal['cases'][0], 'conn'))
        self.assertFalse(any('UPDATE spine.' in str(row) for row in self.logs['nonfinite_clock']))
        self.no_compensation()

    def test_I09_selected_mapping_refuses_before_classification(self):
        changed = dict(ack._PREPARED_METHOD_CASES)
        changed[METHODS[0][1]] = 'absent_head'
        with mock.patch.object(ack, '_PREPARED_METHOD_CASES', changed):
            with self.assertRaises(cut._data.WitnessRefused): self.invoke()
        self.no_sql()

    def test_I10_stopped_failed_skipped_or_used_result_refuses_before_sql(self):
        for field in ('shouldStop','failures','errors','skipped','expectedFailures','unexpectedSuccesses',
                '_testRunEntered','_previousTestClass','_moduleSetUpFailed','testsRun'):
            with self.subTest(field=field):
                self.result = unittest.TestResult()
                value = True if field in ('shouldStop','_testRunEntered','_moduleSetUpFailed') else \
                    ack.AtomicPreparedAck if field == '_previousTestClass' else 1 if field == 'testsRun' else [('fictional','prior')]
                setattr(self.result, field, value)
                with self.assertRaises(cut._data.WitnessRefused): self.invoke()
                self.no_sql()

        for uncertain in (None, 0, []):
            with self.subTest(uncertain_stop=uncertain):
                self.result = unittest.TestResult()
                self.result.shouldStop = uncertain
                with self.assertRaises(cut._data.WitnessRefused): self.invoke()
                self.no_sql()

        for field in integration._RESULT_LISTS:
            for malformed in (None, False, 0, '', (), {}):
                with self.subTest(field=field, malformed=repr(malformed)):
                    self.result = unittest.TestResult()
                    setattr(self.result, field, malformed)
                    with self.assertRaises(cut._data.WitnessRefused): self.invoke()
                    self.no_sql()

    def test_I11_isolated_ordinary_result_outcomes_abort_later_classification(self):
        # These deliberately isolated lifecycle cases are NOT consumer positives.
        for kind in ('failure','error','skip','expected','unexpected','stop',
                *('malformed-' + field for field in integration._RESULT_LISTS)):
            with self.subTest(kind=kind):
                self.cases, self.bundles, self.stores, self.logs = resources()
                self.result = unittest.TestResult(); self.classified.clear()
                events = []
                class Lifecycle(unittest.TestCase):
                    @classmethod
                    def _check_runtime_custody(cls): pass
                    def __init__(self, methodName, *, prepared_handoff):
                        super().__init__(methodName)
                        self.handoff = prepared_handoff
                    @classmethod
                    def setUpClass(cls):
                        events.append('class-setup')
                        cls.addClassCleanup(events.append, 'class-cleanup')
                    def operation(self):
                        events.append('method')
                        if kind in ('failure','expected'): self.fail('fictional body failure')
                        if kind == 'error': raise RuntimeError('fictional body error')
                        if kind == 'skip': self.skipTest('fictional body skip')
                        if kind == 'stop': self._outcome.result.stop()
                        if kind.startswith('malformed-'):
                            setattr(self._outcome.result, kind[len('malformed-'):], None)
                for name, method in METHODS:
                    setattr(Lifecycle, method, Lifecycle.operation)
                if kind in ('expected','unexpected'):
                    Lifecycle.__unittest_expecting_failure__ = True
                with mock.patch.object(integration, 'AtomicPreparedAck', Lifecycle):
                    journal = self.invoke()
                self.assertEqual(journal['status'], 'stopped')
                self.assertEqual(self.classified, ['nonfinite_clock'])
                self.assertEqual(events, ['class-setup','method','class-cleanup'])
                self.assertEqual(self.result.testsRun, 1)
                self.assertEqual(len(journal['cases']), 1)
                self.no_compensation()

    def test_I12_real_class_setup_manifest_refusal_prevents_consumer(self):
        with self.full_path(manifest_change=lambda value: value.update(basis='fictional-wrong')) as fake:
            journal = self.invoke()
            self.assertEqual(fake.DSN, 'fictional-original')
        self.assertEqual(journal['status'], 'stopped')
        self.assertEqual(self.classified, ['nonfinite_clock'])
        self.assertEqual(self.result.testsRun, 0)
        self.assertEqual(len(self.result.errors), 1)
        self.assertIn('exact public132 basis required', self.result.errors[0][1])
        self.assertFalse(hasattr(journal['cases'][0], 'conn'))

    def retained_unknown(self, *, exit_failure=None, participant_change=None):
        local = isolated_atomic_class()
        holder = self.bundles['absent_head']['contention']['holder']
        holder.exit_error = exit_failure
        with self.full_path(atomic_class=local, participant_change=participant_change) as fake:
            with self.assertRaises(ack.rt._shutdown._UnknownReap) as caught: self.invoke()
            stop = caught.exception
            journal = self.result._prepared_atomic_run
            self.assertIs(journal['exception'], stop)
            self.assertIs(stop.prepared_atomic_run, journal)
            self.assertIs(stop.case, journal['cases'][-1])
            self.assertIs(local._unresolved_runtime_fixture, stop)
            self.assertIs(journal['atomic_class'], local)
            self.assertIs(journal['result'], self.result)
            self.assertTrue(self.result.shouldStop)
            self.assertEqual(fake.DSN, 'fictional-borrowed')
            self.assertIs(journal['resources_by_case'], self.bundles)
            self.retained.append(dict(stop=stop, journal=journal, atomic_class=local, class_resource=fake))
            self.assertEqual(self.classified, [name for name, method in METHODS])
            self.assertEqual(len(self.participants), 1)
            before = list(self.participants[0].log)
            for cleanup in (stop.case.doCleanups, local.doClassCleanups, local.setUpClass):
                with self.assertRaises(ack.rt._shutdown._UnknownReap) as later: cleanup()
                self.assertIs(later.exception, stop)
            self.assertEqual(self.participants[0].log, before)
            self.assertEqual(fake.DSN, 'fictional-borrowed')
            self.no_compensation()
            return stop, holder

    def test_I13_actual_holder_exit_unknown_retains_without_second_exit_join_or_close(self):
        failure = RuntimeError('fictional holder exit response unknown')
        stop, holder = self.retained_unknown(exit_failure=failure)
        self.assertEqual(holder.exit_count, 1)
        self.assertEqual(self.participants[0].log, ['start'])
        self.assertIs(stop.failures[0][1], failure)
        self.assertFalse(stop.case._prepared_state['runtime_custody']['holder_exit_returned'])

    def test_I14_actual_guard_unknown_join_or_live_participant_retains(self):
        for kind in ('join-failure','still-alive'):
            with self.subTest(kind=kind):
                self.cases, self.bundles, self.stores, self.logs = resources()
                self.result = unittest.TestResult(); self.classified.clear(); self.participants.clear()
                def changed(item):
                    if kind == 'join-failure': item.join_failure = RuntimeError('fictional join failure')
                    else: item.keep_alive = True
                stop, holder = self.retained_unknown(participant_change=changed)
                self.assertEqual(holder.exit_count, 1)
                self.assertTrue(stop.case._prepared_state['runtime_custody']['holder_exit_returned'])
                self.assertEqual(self.participants[0].log, ['start','join'])
                self.assertTrue(stop.fixture.threads[0].is_alive())

    def test_I15_suite_inspection_and_second_entry_never_classify(self):
        journal = dict(result=self.result, historical_cases=self.cases,
            resources_by_case=self.bundles, limits=LIMITS, atomic_class=ack.AtomicPreparedAck,
            cases=[], steps=[])
        suite = integration._PreparedAtomicSuite(journal)
        other = integration._PreparedAtomicSuite(journal)
        self.assertEqual(suite.countTestCases(), 3)
        self.assertEqual(list(suite), [])
        self.assertEqual(suite, other)
        self.assertIn('tests=[]', repr(suite))
        self.no_sql()
        control = self
        class InspectingResult(unittest.TestResult):
            def __init__(self):
                super().__init__()
                self.inspections = []
            def startTest(self, test):
                super().startTest(test)
                running = self._prepared_atomic_run['suite']
                before = list(control.classified)
                self.inspections.append((running.countTestCases(), list(running), repr(running), running == running))
                control.assertEqual(control.classified, before)
        self.result = InspectingResult()
        with self.full_path():
            complete = self.invoke()
        finished = complete['suite']
        before = list(self.classified)
        self.assertEqual(finished.countTestCases(), 3)
        self.assertEqual(list(finished), [None,None,None])
        repr(finished)
        self.assertEqual(finished, finished)
        with self.assertRaises(cut._data.WitnessRefused): finished.run(self.result)
        self.assertEqual(self.classified, before)
        self.assertEqual(len(complete['cases']), 3)
        self.assertEqual(len(self.result.inspections), 3)
        self.assertTrue(all(row[0] == 3 and row[3] is True for row in self.result.inspections))

    def test_I16_preexisting_sticky_class_refuses_before_sql_without_rebinding_stop(self):
        local = isolated_atomic_class()
        stop = ack.rt._shutdown._UnknownReap(ack.rt._shutdown._FixtureGuard(),
            (('fictional-retained-prior-stop', RuntimeError('fictional original unknown')),))
        original = dict(retained='fictional original run reference')
        stop.prepared_atomic_run = original
        local._unresolved_runtime_fixture = stop
        self.retained.append(dict(atomic_class=local, stop=stop, prior=original))
        with mock.patch.object(integration, 'AtomicPreparedAck', local):
            with self.assertRaises(ack.rt._shutdown._UnknownReap) as caught: self.invoke()
        self.assertIs(caught.exception, stop)
        self.assertIs(stop.prepared_atomic_run, original)
        self.assertIs(local._unresolved_runtime_fixture, stop)
        self.assertIs(self.result._prepared_atomic_run['atomic_class'], local)
        self.assertEqual(self.result._prepared_atomic_run['cases'], [])
        self.no_sql()

    def test_I17_wrong_actual_return_case_reaches_consumer_guard_not_later_case(self):
        actual = integration._handoff
        def wrong_case(*args):
            value = actual(*args)
            value['cutover']['case'] = 'absent_head'
            return value
        with self.full_path(), mock.patch.object(integration, '_handoff', side_effect=wrong_case):
            journal = self.invoke()
        self.assertEqual(journal['status'], 'stopped')
        self.assertEqual(self.classified, ['nonfinite_clock'])
        self.assertEqual(len(self.result.errors), 1)
        self.assertIn('original method and selected prepared case must match', self.result.errors[0][1])
        self.assertFalse(hasattr(journal['cases'][0], 'conn'))
        self.assertFalse(any('UPDATE spine.' in str(row) for row in self.logs['nonfinite_clock']))
        self.no_compensation()

    def test_I18_manufactured_copy_fails_independent_return_identity_control(self):
        # A semantic copy can remain valid DATA. The independent identity control
        # must reject the coordinator mutant, not invent a native data refusal.
        actual = integration._handoff
        def copied(*args):
            value = actual(*args)
            value['cutover'] = deepcopy(value['cutover'])
            return value
        with self.full_path(), mock.patch.object(integration, '_handoff', side_effect=copied):
            journal = self.invoke()
        self.assertEqual(journal['status'], 'completed')
        for record in journal['steps']:
            self.assertEqual(record['handoff']['cutover'], self.returned[record['case']])
            with self.assertRaises(AssertionError):
                self.assertIs(record['instance']._prepared_handoff['cutover'], self.returned[record['case']])
        self.no_compensation()

    def test_I19_result_stopped_during_real_classification_never_constructs(self):
        for changed in ('stopped', 'unexpected-count',
                *('malformed-' + field for field in integration._RESULT_LISTS)):
            with self.subTest(result=changed):
                self.cases, self.bundles, self.stores, self.logs = resources()
                self.result = unittest.TestResult(); self.classified.clear()
                if changed == 'stopped':
                    change_result = self.result.stop
                elif changed == 'unexpected-count':
                    change_result = lambda: setattr(self.result, 'testsRun', 1)
                else:
                    change_result = lambda: setattr(self.result, changed[len('malformed-'):], None)
                self.bundles['nonfinite_clock']['observer'].after_read_exit = change_result
                journal = self.invoke()
                self.assertEqual(journal['status'], 'stopped')
                self.assertEqual(self.classified, ['nonfinite_clock'])
                self.assertEqual(journal['cases'], [])
                self.assertIs(journal['steps'][0]['cutover'], self.returned['nonfinite_clock'])
                self.assertIsNone(journal['steps'][0]['handoff'])
                self.assertEqual(journal['steps'][0]['status'], 'stopped-after-classification')
                self.no_compensation()

    def test_I20_later_classifier_refusal_stops_third_and_returns_class_cleanup(self):
        failure = literals.ModeledCommitFailure('fictional second response unknown')
        failure.may_be_durable = True
        self.bundles['finite_policy_mismatch']['installer'].commit_error = failure
        with self.full_path() as fake:
            with self.assertRaises(literals.ModeledCommitFailure) as caught: self.invoke()
            self.assertEqual(fake.DSN, 'fictional-original')
        journal = self.result._prepared_atomic_run
        self.assertIs(caught.exception, failure)
        self.assertEqual(self.classified, ['nonfinite_clock','finite_policy_mismatch'])
        self.assertEqual(self.result.testsRun, 1)
        self.assertEqual(len(journal['cases']), 1)
        self.assertEqual(journal['steps'][1]['status'], 'classification-refused')
        self.assertEqual(journal['steps'][2]['status'], 'pending')
        self.assertIsNotNone(self.stores['finite_policy_mismatch']['inserted'])
        self.assertEqual(self.logs['finite_policy_mismatch'].count(('COMMIT_ERROR', True)), 1)
        self.no_compensation()


    def test_I21_final_result_callback_corruption_cannot_claim_completed(self):
        for field, value in [*( (name, None) for name in integration._RESULT_LISTS),
                ('testsRun', 3.0)]:
            with self.subTest(field=field):
                self.cases, self.bundles, self.stores, self.logs = resources()
                self.classified.clear(); self.returned.clear(); self.participants.clear()
                class FinalResult(unittest.TestResult):
                    def stopTest(result, test):
                        super().stopTest(test)
                        if result.testsRun == 3:
                            self.assertIs(type(result.testsRun), int)
                            self.assertIs(result.shouldStop, False)
                            for name, records in original_records.items():
                                self.assertIs(getattr(result, name), records)
                                self.assertIs(type(records), list)
                                self.assertEqual(records, [])
                            setattr(result, field, value)
                self.result = FinalResult()
                original_records = {name: getattr(self.result, name)
                    for name in integration._RESULT_LISTS}
                with self.full_path() as fake:
                    journal = self.invoke()
                    self.assertEqual(fake.DSN, 'fictional-original')
                self.assertEqual(journal['status'], 'stopped')
                self.assertTrue(self.result.shouldStop)
                self.assertIs(getattr(self.result, field), value)
                for name, records in original_records.items():
                    self.assertIs(type(records), list)
                    self.assertEqual(records, [])
                    if name != field:
                        self.assertIs(getattr(self.result, name), records)
                self.assertEqual(self.classified, [name for name, method in METHODS])
                self.assertEqual(len(journal['cases']), 3)
                self.assertIs(journal['result'], self.result)
                self.assertIs(journal['resources_by_case'], self.bundles)
                for row in journal['steps']:
                    self.assertIs(row['cutover'], self.returned[row['case']])
                    self.assertIs(row['resources'], self.bundles[row['case']])
                    self.assertEqual(row['status'], 'returned-from-unittest')
                self.no_compensation()
