"""Two independent ACT support regressions; source-only freeze, all UNRUN.
Synthetic native replies and phases-empty E2 identity are instrument fixtures.
No original ACT behavior, real resources or full runner qualification is claimed.
"""
import copy
import hashlib
import io
from pathlib import Path
import sys
import types
import unittest

ORACLE = Path(__file__).resolve().parents[1]/'act0-owned-support-r2-2026-10-04/test_act0_owned_support.py'
ORACLE_BYTES = 55237
ORACLE_SHA256 = '1589c1760ea7597c6702035875c07e8e34d9cea748e35c9272274bbb0bccc0c8'
OBSERVATIONS = {}


def pinned_fixture(case):
    # Execute only the complete authenticated dependency, at future authorized run.
    raw = ORACLE.read_bytes()
    if ORACLE.is_symlink() or len(raw) != ORACLE_BYTES or hashlib.sha256(raw).hexdigest() != ORACLE_SHA256:
        raise RuntimeError('ACT_REGRESSION_FIXTURE_BINDING_DEBT')
    name = '_act0_support_regression_fixture'
    if name in sys.modules:
        raise RuntimeError('ACT_REGRESSION_FIXTURE_NAMESPACE_OCCUPIED')
    module = types.ModuleType(name)
    module.__file__ = str(ORACLE)
    sys.modules[name] = module
    try:
        exec(compile(raw, str(ORACLE), 'exec'), module.__dict__)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    case.addCleanup(sys.modules.pop, name, None)
    return module


def filters(argv):
    values = []
    for index, token in enumerate(argv):
        if token == '--filter':
            values.append(argv[index+1])
        elif token.startswith('--filter='):
            values.append(token.split('=', 1)[1])
    return values


class SupportCorrections(unittest.TestCase):
    def setUp(self):
        self.fixture = pinned_fixture(self)

    def owner_fixture(self, subject):
        cfg, files, env = self.fixture.configuration()
        native = self.fixture.ScriptedNative(cfg)
        live = [False]
        owner = subject.ACTOwner(env, native=native, read_file=lambda p: files[str(p)],
                                 participant_alive=lambda: live[0])
        owner.start()
        self.assertEqual(owner.snapshot()['state'], 'READY')
        self.assertEqual([(r['kind'], r['id'], r['status']) for r in owner.snapshot()['resources']],
                         [('network', 'network-native-1', 'OWNED'), ('container', 'container-native-1', 'OWNED')])
        return owner, native, live

    def stop_observation(self, subject, owner):
        # Catch only the actual domain refusal; programming/setup errors propagate.
        try:
            value = owner.stop()
        except subject.ACTSupportRefused as exc:
            return {'exception_type': type(exc).__name__, 'message': str(exc)}
        self.assertIsNone(value)
        return None

    def positive_retirement(self, subject):
        owner, native, _ = self.owner_fixture(subject)
        owner.stop()
        snap = owner.snapshot()
        self.assertEqual(snap['state'], 'RETIRED')
        self.assertTrue(all(r['status'] == 'RETIRED' for r in snap['resources']))
        operations = [c['operation'] for c in native.calls if c['operation'].endswith('_remove') or c['operation'].endswith('_id_absence')]
        self.assertEqual(operations, ['container_remove', 'container_id_absence', 'network_remove', 'network_id_absence'])
        for kind in ('container', 'network'):
            native_id = kind+'-native-1'
            remove = [c for c in native.calls if c['operation'] == kind+'_remove']
            absence = [c for c in native.calls if c['operation'] == kind+'_id_absence']
            self.assertEqual(len(remove), 1)
            self.assertEqual(remove[0]['argv'][-1], native_id)
            self.assertEqual(len(absence), 1)
            self.assertEqual(filters(absence[0]['argv']), ['id='+native_id])
        before = copy.deepcopy(native.calls)
        owner.stop()
        self.assertEqual(native.calls, before)
        self.assertEqual(owner.snapshot(), snap)

    def retained_owner(self, owner, native, before, identities):
        snap = owner.snapshot()
        self.assertEqual(snap['state'], 'QUARANTINED')
        self.assertEqual([(r['kind'], r['id'], r['generation']) for r in snap['resources']], identities)
        self.assertEqual(snap['commands'][:len(before['commands'])], before['commands'])
        self.assertEqual(snap['failures'][:len(before['failures'])], before['failures'])
        self.assertTrue(snap['failures'])
        self.assertEqual([c['request'] for c in snap['commands']], native.calls)
        for kind in ('container', 'network'):
            rows = [c for c in native.calls if c['operation'] == kind+'_remove']
            self.assertLessEqual(len(rows), 1, 'removal re-entry must not replay any owned ID')
            for row in rows:
                self.assertEqual(row['argv'][-1], kind+'-native-1')
            for row in native.calls:
                if row['operation'] == kind+'_id_absence':
                    self.assertEqual(filters(row['argv']), ['id='+kind+'-native-1'])
        return snap

    def quarantined_no_rearm(self, subject, owner, native):
        snap = owner.snapshot()
        before = copy.deepcopy(native.calls)
        with self.assertRaises(subject.ACTSupportRefused):
            owner.start()
        self.assertEqual(native.calls, before)
        self.assertEqual(owner.snapshot()['next_generation'], snap['next_generation'])
        self.assertEqual(owner.snapshot()['state'], 'QUARANTINED')

    def test_R1_uncertain_removal_reentry_never_replays(self):
        subject = self.fixture.future(self, 'packages/spine/tests/db_util.py')
        evidence = []
        self.positive_retirement(subject)
        for kind in ('container', 'network'):
            for mode in ('failed', 'timed-out', 'malformed', 'nonempty'):
                with self.subTest(boundary='absence', resource=kind, mode=mode):
                    owner, native, _ = self.owner_fixture(subject)
                    identities = [(r['kind'], r['id'], r['generation']) for r in owner.snapshot()['resources']]
                    if mode in ('failed', 'timed-out'):
                        bad = self.fixture.failed(timeout=mode == 'timed-out')
                    else:
                        body = b'{not-json' if mode == 'malformed' else self.fixture.encoded([{'Id': kind+'-native-1'}])
                        bad = {'stdout': body, 'stderr': b'', 'returncode': 0, 'timed_out': False, 'elapsed_seconds': 0.001}
                    native.override[kind+'_id_absence'] = bad
                    first = self.stop_observation(subject, owner)
                    self.assertIsNotNone(first, 'uncertain final absence must actually refuse')
                    before = owner.snapshot()
                    removed = [c for c in before['commands'] if c['request']['operation'] == kind+'_remove']
                    self.assertEqual(len(removed), 1)
                    self.assertEqual(removed[0]['result']['returncode'], 0)
                    self.assertEqual(removed[0]['result']['stdout'], (kind+'-native-1\n').encode())
                    observed = [c for c in before['commands'] if c['request']['operation'] == kind+'_id_absence']
                    self.assertEqual(len(observed), 1)
                    self.assertEqual(observed[0]['result'], bad)
                    self.assertEqual(next(r for r in before['resources'] if r['kind'] == kind)['status'], 'OWNED')
                    second = self.stop_observation(subject, owner)
                    self.retained_owner(owner, native, before, identities)
                    del native.override[kind+'_id_absence']
                    count_before = len(native.calls)
                    later = self.stop_observation(subject, owner)
                    after = self.retained_owner(owner, native, before, identities)
                    target = next(r for r in after['resources'] if r['kind'] == kind)
                    if target['status'] == 'RETIRED':
                        new_observations = [c for c in after['commands'][len(before['commands']):]
                                            if c['request']['operation'] == kind+'_id_absence']
                        self.assertTrue(new_observations, 'retirement needs a retained later actual absence')
                        self.assertEqual(new_observations[-1]['result'],
                            {'stdout': b'[]\n', 'stderr': b'', 'returncode': 0, 'timed_out': False, 'elapsed_seconds': 0.001})
                        self.assertTrue(any(c['operation'] == kind+'_id_absence' for c in native.calls[count_before:]))
                    else:
                        self.assertEqual(target['status'], 'OWNED')
                    self.quarantined_no_rearm(subject, owner, native)
                    evidence.append({'boundary': 'absence', 'kind': kind, 'mode': mode,
                                     'refusals': [first, second, later], 'snapshot': after})
            for mode in ('failed', 'timed-out', 'malformed'):
                with self.subTest(boundary='acknowledgement', resource=kind, mode=mode):
                    owner, native, _ = self.owner_fixture(subject)
                    identities = [(r['kind'], r['id'], r['generation']) for r in owner.snapshot()['resources']]
                    bad = self.fixture.failed(timeout=mode == 'timed-out') if mode != 'malformed' else {
                        'stdout': b'foreign-id\n', 'stderr': b'', 'returncode': 0, 'timed_out': False, 'elapsed_seconds': 0.001}
                    native.override[kind+'_remove'] = bad
                    first = self.stop_observation(subject, owner)
                    self.assertIsNotNone(first)
                    before = owner.snapshot()
                    attempts = [c for c in before['commands'] if c['request']['operation'] == kind+'_remove']
                    self.assertEqual(len(attempts), 1)
                    self.assertEqual(attempts[0]['result'], bad)
                    self.assertNotIn(kind+'_id_absence', native.ops())
                    # Apparent absence is now available, and the remove bridge would succeed
                    # if improperly called. Neither may fabricate the lost acknowledgement.
                    del native.override[kind+'_remove']
                    second = self.stop_observation(subject, owner)
                    third = self.stop_observation(subject, owner)
                    after = self.retained_owner(owner, native, before, identities)
                    self.assertEqual(next(r for r in after['resources'] if r['kind'] == kind)['status'], 'OWNED')
                    self.quarantined_no_rearm(subject, owner, native)
                    evidence.append({'boundary': 'acknowledgement', 'kind': kind, 'mode': mode,
                                     'refusals': [first, second, third], 'snapshot': after})
        with self.subTest(boundary='live-owner-before-removal'):
            owner, native, live = self.owner_fixture(subject)
            live[0] = True
            first = self.stop_observation(subject, owner)
            self.assertIsNotNone(first)
            self.assertEqual(owner.snapshot()['failures'][-1]['code'], 'LIVE_OWNER')
            self.assertFalse(any(c['operation'].endswith('_remove') for c in native.calls))
            live[0] = False
            owner.stop()
            self.assertEqual(owner.snapshot()['state'], 'QUARANTINED')
            self.assertTrue(all(r['status'] == 'RETIRED' for r in owner.snapshot()['resources']))
            self.assertEqual([c['operation'] for c in native.calls if c['operation'].endswith('_remove')],
                             ['container_remove', 'network_remove'])
            before = copy.deepcopy(native.calls)
            owner.stop()
            self.assertEqual(native.calls, before)
            self.quarantined_no_rearm(subject, owner, native)
            evidence.append({'boundary': 'live-owner', 'refusals': [first], 'snapshot': owner.snapshot()})
        self.positive_retirement(subject)
        OBSERVATIONS[self.id()] = evidence

    def test_R2_real_unittest_subtest_assertion_and_error(self):
        # Reuse the whole pinned fixture's actual collector/provenance setup, without
        # executing any of its test methods. Its unused E1/E2 collector stays inert.
        carrier = types.SimpleNamespace(addCleanup=self.addCleanup)
        self.fixture.FutureCapture.setUp(carrier)
        subject = carrier.subject
        evidence = []
        cases = [('success', 'body', None, 0, 0, 'COMPLETE_SUCCESS'),
                 ('assertion', 'body', AssertionError, 1, 0, 'SEMANTIC_FAILURE_PARTIAL'),
                 ('runtime-error', 'body', RuntimeError, 0, 1, 'SETUP_FAILURE'),
                 ('setup-assertion', 'setup', AssertionError, 1, 0, 'SETUP_FAILURE'),
                 ('cleanup-assertion', 'cleanup', AssertionError, 1, 0, 'SETUP_FAILURE'),
                 ('teardown-assertion', 'cleanup', AssertionError, 1, 0, 'SETUP_FAILURE')]
        class CustomFailure(Exception):
            pass
        cases.append(('custom-failure', 'body', CustomFailure, 1, 0, 'SETUP_FAILURE'))
        for label, phase, exception, failures, errors, decision in cases:
            with self.subTest(case=label):
                root = Path(carrier.temp.name)/label
                cap = subject.ACTCapture(root, registry=[copy.deepcopy(carrier.registry[1])],
                    provenance=copy.deepcopy(carrier.provenance), read_file=lambda p: carrier.files[str(p)],
                    read_head=lambda conn, tenant: carrier.head)
                reached = []
                def subtest_body(case):
                    reached.append('subtest-enter')
                    with case.subTest(vector=label):
                        if exception is not None:
                            raise exception('fictional '+label+' diagnostic')
                        case.assertTrue(True)
                    reached.append('subtest-return')
                def setUp(case):
                    reached.append('setup')
                    if phase == 'setup':
                        subtest_body(case)
                    if label == 'cleanup-assertion':
                        case.addCleanup(subtest_body, case)
                def runTest(case):
                    reached.append('body')
                    if phase == 'body':
                        subtest_body(case)
                def tearDown(case):
                    reached.append('teardown')
                    if label == 'teardown-assertion':
                        subtest_body(case)
                fixture_type = type('SyntheticResultFixture', (unittest.TestCase,), {
                    'id': lambda case: self.fixture.E2, 'setUp': setUp, 'runTest': runTest, 'tearDown': tearDown,
                    'failureException': CustomFailure if label == 'custom-failure' else AssertionError})
                stream = io.StringIO()
                runner = unittest.TextTestRunner(stream=stream, verbosity=2,
                    resultclass=lambda s, d, v: subject.ACTResult(s, d, v, capture=cap))
                result = runner.run(unittest.TestSuite([fixture_type()]))
                # These are real native callbacks/counters, not fabricated addError calls.
                self.assertEqual(result.testsRun, 1)
                self.assertEqual(len(result.failures), failures)
                self.assertEqual(len(result.errors), errors)
                self.assertEqual(result.skipped, [])
                self.assertEqual(result.expectedFailures, [])
                self.assertEqual(result.unexpectedSuccesses, [])
                self.assertEqual(result.wasSuccessful(), exception is None)
                self.assertIn('subtest-enter', reached, 'missing subtest reach is setup debt')
                if phase == 'setup':
                    self.assertNotIn('body', reached)
                else:
                    self.assertIn('body', reached)
                snap = cap.snapshot()
                self.assertEqual(snap['errors'], [])
                callbacks = [e['kind'] for e in snap['events']]
                expected = ['startTestRun', 'startTest', 'addSubTest']
                if exception is None:
                    expected.append('addSuccess')
                expected.extend(['stopTest', 'stopTestRun'])
                self.assertEqual(callbacks, expected)
                self.assertTrue(all(e['test_id'] == self.fixture.E2 for e in snap['events']
                                    if e['kind'] not in ('startTestRun', 'stopTestRun')))
                callback = next(e for e in snap['events'] if e['kind'] == 'addSubTest')
                self.assertEqual(callback['data']['params'], {'vector': label})
                if exception is None:
                    self.assertIsNone(callback['data']['error'])
                    self.assertEqual(result.observations, [])
                else:
                    self.assertEqual(callback['data']['error'], {'exception_type': exception.__name__})
                    self.assertEqual(len(result.observations), 1)
                    diagnostic = result.observations[0]
                    self.assertEqual((diagnostic['kind'], diagnostic['test_id'], diagnostic['exception_type'], diagnostic['phase']),
                                     ('addSubTest', self.fixture.E2, exception.__name__, phase))
                    ref = diagnostic['trace']
                    self.assertIsInstance(ref, dict)
                    raw = (root/ref['path']).read_bytes()
                    self.assertEqual(len(raw), ref['bytes'])
                    self.assertEqual(hashlib.sha256(raw).hexdigest(), ref['sha256'])
                    self.assertIn(b'Traceback (most recent call last)', raw)
                    self.assertIn((exception.__name__+': fictional '+label+' diagnostic').encode(), raw)
                    self.assertIn(b'subtest_body', raw)
                    native_trace = (result.failures+result.errors)[0][1]
                    self.assertIn(exception.__name__+': fictional '+label+' diagnostic', native_trace)
                out = cap.finish()
                self.assertEqual(out, {'decision': decision, 'tests_run': 1, 'calls': 0,
                                     'complete_phases': True, 'missing_phases': []})
                evidence.append({'case': label, 'phase': phase, 'reached': reached,
                    'testsRun': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors),
                    'callbacks': callbacks, 'observations': copy.deepcopy(result.observations),
                    'finish': out, 'stream': stream.getvalue()})
        OBSERVATIONS[self.id()] = evidence
