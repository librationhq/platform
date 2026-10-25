"""6206 private supplied-resource integration SOURCE. ALL BEHAVIOR UNRUN.

Targets the separately admitted CPython3.14.3 unittest source. This is neither
an importer/launcher nor a native, installation or historical-custody qualifier.
Resources already exist, remain caller-owned and are never repaired or closed.
"""
import unittest

from packages.spine.tests import test_prepared_page_ack as _ack
from qualification import prepared_atomic_cutover as _prepared

AtomicPreparedAck = _ack.AtomicPreparedAck
_METHODS = (
    ('nonfinite_clock', 'test_nonfinite_current_clock_after_prepare_is_unconfigured_and_atomic'),
    ('finite_policy_mismatch', 'test_finite_current_clock_policy_mismatch_remains_conflict_and_atomic'),
    ('absent_head', 'test_absent_head_key_serializes_first_ack_and_generic_capture_tries_only'),
)
_RESULT_LISTS = ('failures', 'errors', 'skipped', 'expectedFailures', 'unexpectedSuccesses')


def _result_problem(result):
    if result.shouldStop is not False:
        return True
    for name in _RESULT_LISTS:
        records = getattr(result, name, None)
        if type(records) is not list or records:
            return True
    return False


def _inputs(historical_cases, resources_by_case, limits):
    """All three bundles and selected input validators, before any SQL."""
    require = _prepared._REQUIRE
    require(_ack._prepared is _prepared and _ack._PREPARED_METHOD_CASES ==
        {method: case for case, method in _METHODS}, 'exact prepared method/case map required')
    _prepared._historical_cases(historical_cases)
    _prepared._limits(limits)
    require(type(resources_by_case) is dict and set(resources_by_case) ==
        {case for case, method in _METHODS}, 'closed three-case resource map required')
    assignments = {}
    for case, method in _METHODS:
        bundle = resources_by_case[case]
        require(type(bundle) is dict and set(bundle) ==
            {'installer', 'ordinary', 'observer', 'contention'}, 'closed resource bundle required')
        contention = bundle['contention']
        if case == 'absent_head':
            require(type(contention) is dict and set(contention) ==
                {'holder', 'worker', 'source'}, 'closed absent-head contention resources required')
        else:
            require(contention is None, 'reader cases have no contention resources')
        resources = {name: bundle[name] for name in ('installer', 'ordinary', 'observer')}
        if contention is not None:
            resources.update(contention)
        require(len({id(conn) for conn in resources.values()}) == len(resources),
            'distinct simultaneous supplied resources required')
        for role, conn in resources.items():
            require(conn is not None and callable(getattr(conn, 'execute', None)) and
                callable(getattr(conn, 'transaction', None)), 'supplied connection protocol required')
            previous = assignments.get(id(conn))
            # Unbound observers/installers can be reused serially in the same
            # role. Original-tenant ordinary resources cannot span disjoint seeds.
            require(previous is None or previous == role and role in ('installer', 'observer'),
                'resource cannot cross roles or original tenant cohorts')
            assignments[id(conn)] = role


def _handoff(historical_cases, cutover, bundle):
    return dict(historical_cases=historical_cases, cutover=cutover,
        ordinary=bundle['ordinary'], observer=bundle['observer'], contention=bundle['contention'])


class _PreparedAtomicSuite(unittest.TestSuite):
    """Three fixed, one-shot generations; ordinary unittest owns all fixtures.

    Only the first iterator inside run can generate work. Inspection, counting,
    repr/equality and any later iteration see the ordinary inert stored cases.
    addTest precedes yield, matching the admitted suite's removal index. The
    journal, rather than unittest's removable slot, retains every actual case.
    """
    def __init__(self, journal):
        super().__init__()
        self.journal = journal
        self._entered = False
        self._generating = False
        self._iterator_claimed = False

    def __iter__(self):
        if self._generating and not self._iterator_claimed:
            self._iterator_claimed = True
            return self._steps()
        return super().__iter__()

    def countTestCases(self):
        return len(_METHODS)  # Planned named cases; never a passed-case count.

    def run(self, result, debug=False):
        _prepared._REQUIRE(not self._entered and result is self.journal['result'] and
            debug is False, 'one ordinary fixed-suite entry only')
        self._entered = True
        self._generating = True
        try:
            return super().run(result)
        finally:
            self._generating = False  # Inert flag only; no cleanup or second join.

    def _steps(self):
        journal = self.journal
        result = journal['result']
        for index, record in enumerate(journal['steps']):
            if _result_problem(result) or type(result.testsRun) is not int or result.testsRun != index:
                return
            journal['atomic_class']._check_runtime_custody()
            record['status'] = 'classifying'
            bundle = record['resources']
            try:
                cutover = _prepared.classify_prepared_atomic_case(bundle['installer'], bundle['observer'],
                    case=record['case'], historical_cases=journal['historical_cases'], limits=journal['limits'])
            except Exception as failure:
                # Return control to ordinary suite class/module cleanup on a
                # classification refusal. Borrowed resources are never cleanup
                # callbacks. KeyboardInterrupt/UnknownReap instead propagates
                # immediately and leaves all fixture custody retained.
                journal['exception'] = failure
                record['exception'] = failure
                record['status'] = 'classification-refused'
                result.stop()
                return
            record['cutover'] = cutover
            # A result changed by a caller's observation during classification
            # cannot authorize construction or another database action.
            if _result_problem(result) or type(result.testsRun) is not int or result.testsRun != index:
                record['status'] = 'stopped-after-classification'
                return
            journal['atomic_class']._check_runtime_custody()
            handoff = _handoff(journal['historical_cases'], cutover, bundle)
            record['handoff'] = handoff
            instance = journal['atomic_class'](record['method'], prepared_handoff=handoff)
            record['instance'] = instance
            journal['cases'].append(instance)
            self.addTest(instance)
            record['status'] = 'yielded-to-unittest'
            yield instance
            record['status'] = 'returned-from-unittest'


def run_prepared_atomic_cases(result, *, historical_cases, resources_by_case, limits):
    """Classify once per case, construct explicitly, run ordinary class fixtures.

    Return the retained journal even when unittest records a failure/skip/error.
    Propagating exceptions retain that same journal on the supplied result and
    as ``prepared_atomic_run`` on the original exception. No recovery is armed.
    A result/attempt is one-use, including refusal before classification.
    """
    require = _prepared._REQUIRE
    require(isinstance(result, unittest.TestResult), 'ordinary unittest TestResult required')
    require(not hasattr(result, '_prepared_atomic_run'), 'prepared result already consumed')
    journal = dict(result=result, historical_cases=historical_cases,
        resources_by_case=resources_by_case, limits=limits, atomic_class=AtomicPreparedAck,
        cases=[], suite=None, steps=[], status='validating', exception=None, stop_error=None)
    result._prepared_atomic_run = journal  # Retain original inputs before any effects.
    try:
        require(not _result_problem(result), 'stopped or preexisting non-success result')
        require(getattr(result, '_testRunEntered', False) is False and
            getattr(result, '_previousTestClass', None) is None and
            getattr(result, '_moduleSetUpFailed', False) is False,
            'clean top-level unittest fixture context required')
        require(type(result.testsRun) is int and result.testsRun == 0, 'unused ordinary result required')
        _inputs(historical_cases, resources_by_case, limits)
        AtomicPreparedAck._check_runtime_custody()
        journal['steps'] = [dict(case=case, method=method, resources=resources_by_case[case],
            cutover=None, handoff=None, instance=None, status='pending') for case, method in _METHODS]
        baseline = result.testsRun
        suite = _PreparedAtomicSuite(journal)
        journal['suite'] = suite
        journal['status'] = 'running'
        suite.run(result)
        if journal['exception'] is not None:
            raise journal['exception'].with_traceback(journal['exception'].__traceback__)
        journal['status'] = ('completed' if not _result_problem(result) and
            type(result.testsRun) is int and result.testsRun - baseline == len(_METHODS) and
            all(row['status'] == 'returned-from-unittest' for row in journal['steps']) else 'stopped')
        if journal['status'] == 'stopped':
            result.stop()
        return journal
    except BaseException as failure:
        journal['status'] = 'uncertain-or-refused'
        if journal['exception'] is not None and journal['exception'] is not failure:
            journal['earlier_exception'] = journal['exception']
        journal['exception'] = failure
        try:
            if not hasattr(failure, 'prepared_atomic_run'):
                failure.prepared_atomic_run = journal
        except BaseException as attachment_error:
            journal['attachment_error'] = attachment_error
        try:
            result.stop()
        except BaseException as stop_error:
            journal['stop_error'] = stop_error
        raise


# 6230 additive current integration SOURCE. ALL BEHAVIOR UNRUN.
# Exact caller-owned installer custody is an external prerequisite. Idle alone
# and a fresh result cannot resolve an earlier uncertain invocation/resource.
_CURRENT_METHODS = (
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


class _CurrentAtomicSuite(unittest.TestSuite):
    """One fixed serial current cohort; ordinary unittest owns all fixtures."""
    def __init__(self, journal):
        super().__init__()
        self.journal = journal
        self._entered = False
        self._generating = False
        self._iterator_claimed = False

    def __iter__(self):
        if self._generating and not self._iterator_claimed:
            self._iterator_claimed = True
            return self._steps()
        return super().__iter__()

    def countTestCases(self):
        return len(_CURRENT_METHODS)  # Planned names, never acceptance passes.

    def run(self, result, debug=False):
        _ack.preparation.require(not self._entered and result is self.journal['result'] and
            debug is False, 'one ordinary fixed current-suite entry only')
        _current_result_shape(result)  # Also bind direct private-suite entry to the supported shape.
        self._entered = True
        self._generating = True
        try:
            return super().run(result)
        finally:
            self._generating = False  # No resource/fixture cleanup or second join.

    def _steps(self):
        journal = self.journal
        result = journal['result']
        for index, record in enumerate(journal['steps']):
            if (_result_problem(result) or type(result.testsRun) is not int or result.testsRun != index or
                getattr(result, '_testRunEntered', False) is not True or
                getattr(result, '_moduleSetUpFailed', False) is not False or
                getattr(result, '_previousTestClass', None) is not
                    (None if index == 0 else type(journal['cases'][-1]))):
                record['status'] = 'stopped-before-preflight'
                return
            try:
                journal['atomic_class']._check_runtime_custody()
                _ack.preparation.idle(journal['current_installer'])
                # A preflight callback/property cannot authorize construction
                # using an outcome or sticky stop changed during that preflight.
                if (_result_problem(result) or type(result.testsRun) is not int or result.testsRun != index or
                    getattr(result, '_testRunEntered', False) is not True or
                    getattr(result, '_moduleSetUpFailed', False) is not False or
                    getattr(result, '_previousTestClass', None) is not
                        (None if index == 0 else type(journal['cases'][-1]))):
                    record['status'] = 'stopped-after-preflight'
                    return
                journal['atomic_class']._check_runtime_custody()
                instance = journal['atomic_class'](record['method'],
                    current_installer=journal['current_installer'])
            except Exception as failure:
                # Actual constructor and structural preflight acquire nothing.
                # Return normally so unittest alone performs existing cleanup.
                # KeyboardInterrupt/UnknownReap bypass this known-refusal path.
                record['status'] = 'preflight-or-constructor-refused'
                record['exception'] = journal['exception'] = failure
                try:
                    result.stop()
                except Exception as stop_error:
                    journal['stop_error'] = stop_error
                return
            record['instance'] = instance
            journal['cases'].append(instance)  # Retain before the removable slot.
            self.addTest(instance)
            record['start_testsRun'] = result.testsRun
            record['status'] = 'yielded-to-unittest'
            yield instance
            # A returned visit may be a class/module setup error with count0.
            record['end_testsRun'] = result.testsRun
            record['status'] = 'suite-visit-returned'


def _current_result_shape(result):
    """Current-only result contract; callbacks remain ordinary unittest hooks.

    Fixture-state access must be plain storage, including inherited definitions.
    Refuse attribute interception before touching result state or arming work.
    This is a supported-shape restriction, not hostile-object isolation.
    """
    require = _ack.preparation.require
    cls = type(result)
    require(type(cls) is type, 'ordinary result metaclass required')
    fields = _RESULT_LISTS + ('shouldStop', 'testsRun', '_testRunEntered',
        '_previousTestClass', '_moduleSetUpFailed', '_current_atomic_run', '_prepared_atomic_run')
    for base in cls.__mro__:
        namespace = base.__dict__
        require(base is object or not any(name in namespace for name in
            ('__getattribute__', '__getattr__', '__setattr__', '__delattr__')),
            'current result attribute interception unsupported')
        for name in fields:
            if name in namespace:
                value_type = type(namespace[name])
                # Refuse custom metaclass metadata properties before dispatch.
                require(type(value_type) is type, 'ordinary result state metaclass required')
                require(not any(any(protocol in type.__getattribute__(kind, '__dict__')
                    for protocol in ('__get__', '__set__', '__delete__'))
                    for kind in type.__getattribute__(value_type, '__mro__')),
                    'current result state descriptors unsupported')


def run_current_atomic_cases(result, *, current_installer):
    """Run only the fixed current cohort with the exact borrowed installer.

    This is no launcher or native/privilege/custody qualification. Do not use a
    new result or idle connection to resume a previously uncertain invocation.
    Normal unittest owns fixture cleanup. A propagated exception retains the
    original journal and resource references, and is rethrown without recovery.
    Result callbacks may be overridden; state attribute interception, state
    descriptors and custom result metaclasses are outside the supported shape.
    Unsupported shapes are refused before journal access or idle observation.
    """
    require = _ack.preparation.require
    require(isinstance(result, unittest.TestResult), 'ordinary unittest TestResult required')
    _current_result_shape(result)  # Before journal attributes, idle or generation.
    require(not hasattr(result, '_current_atomic_run'), 'current result already consumed')
    journal = dict(result=result, current_installer=current_installer,
        atomic_class=AtomicPreparedAck, cases=[], suite=None, steps=[],
        status='validating', exception=None, stop_error=None, suite_returned=False)
    result._current_atomic_run = journal  # Never replace a prior invocation.
    try:
        require(not hasattr(result, '_prepared_atomic_run'), 'prepared result already consumed')
        require(not _result_problem(result), 'stopped or preexisting non-success result')
        require(type(result.testsRun) is int and result.testsRun == 0, 'unused ordinary result required')
        require(getattr(result, '_testRunEntered', False) is False and
            getattr(result, '_previousTestClass', None) is None and
            getattr(result, '_moduleSetUpFailed', False) is False,
            'clean top-level unittest fixture context required')
        AtomicPreparedAck._check_runtime_custody()
        _ack.preparation.idle(current_installer)
        journal['steps'] = [dict(method=method, instance=None, status='pending',
            start_testsRun=None, end_testsRun=None) for method in _CURRENT_METHODS]
        suite = _CurrentAtomicSuite(journal)
        journal['suite'] = suite
        journal['status'] = 'running'
        suite.run(result)
        journal['suite_returned'] = True  # Call returned; final context still gates completion.
        if journal['exception'] is not None:
            raise journal['exception'].with_traceback(journal['exception'].__traceback__)
        AtomicPreparedAck._check_runtime_custody()
        journal['status'] = ('completed' if not _result_problem(result) and
            type(result.testsRun) is int and result.testsRun == len(_CURRENT_METHODS) and
            getattr(result, '_testRunEntered', False) is False and
            getattr(result, '_moduleSetUpFailed', False) is False and
            len(journal['cases']) == len(_CURRENT_METHODS) and
            getattr(result, '_previousTestClass', None) is type(journal['cases'][-1]) and
            all(row['status'] == 'suite-visit-returned' and
                type(row['start_testsRun']) is int and type(row['end_testsRun']) is int and
                row['start_testsRun'] == index and row['end_testsRun'] == index + 1
                for index, row in enumerate(journal['steps'])) else 'stopped')
        if journal['status'] == 'stopped':
            result.stop()
        return journal
    except BaseException as failure:
        journal['status'] = 'uncertain-or-refused'
        if journal['exception'] is not None and journal['exception'] is not failure:
            journal['earlier_exception'] = journal['exception']
        journal['exception'] = failure
        try:
            if not hasattr(failure, 'current_atomic_run'):
                failure.current_atomic_run = journal
        except BaseException as attachment_error:
            journal['attachment_error'] = attachment_error
        try:
            result.stop()
        except BaseException as stop_error:
            if journal['stop_error'] is None:
                journal['stop_error'] = stop_error
            elif journal['stop_error'] is not stop_error:
                journal.setdefault('additional_stop_errors', []).append(stop_error)
        raise
