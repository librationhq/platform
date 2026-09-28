"""Stage-1 instrument witnesses: stdlib synthetic fixtures, no platform runtime."""
import io
import json
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

from tools import stranger
from packages.spine.tests import stranger_capture as capture


class StrangerInstrument(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def run_case(self, body=None, **fixtures):
        module = types.ModuleType('stranger_fixture')
        fixture = self.root / 'fixture.py'
        fixture.write_text("import unittest\nclass Example(unittest.TestCase):\n"
                           "    def test_example(self):\n"
                           "        if BODY: BODY(self)\n")
        module.__file__ = str(fixture)
        module.BODY = body
        sys.modules[module.__name__] = module
        self.addCleanup(sys.modules.pop, module.__name__, None)
        exec(compile(fixture.read_text(), str(fixture), 'exec'), module.__dict__)
        for name, value in fixtures.items():
            setattr(module.Example, name, value)
        suite = unittest.defaultTestLoader.loadTestsFromName('stranger_fixture.Example.test_example')
        case = next(iter(suite))
        store = capture.Store(self.root / 'events', 'synthetic')
        report = stranger.run_suite(unittest.TestSuite([case]), [case.id()], store)
        return report, store

    def test_success_is_named_but_never_a_ceremony_or_cleanup_claim(self):
        report, store = self.run_case()
        self.assertTrue(report['tests_complete'])
        self.assertFalse(report['ceremony_complete'])
        self.assertEqual(report['resource_cleanup'], 'unmeasured')
        self.assertEqual([e['kind'] for e in store.events],
                         ['startTestRun', 'startTest', 'addSuccess', 'stopTest',
                          'stopTestRun'])

    def test_runtime_skip_xfail_and_failed_subtest_never_fill_success(self):
        bodies = [lambda t: t.skipTest('fictional skip'),
                  lambda t: t.fail('fictional failure')]
        for i, body in enumerate(bodies):
            with self.subTest(case=i):
                self.root = Path(self.tmp.name) / str(i)
                self.root.mkdir()
                report, _ = self.run_case(body)
                self.assertFalse(report['tests_complete'])
        self.root = Path(self.tmp.name) / 'subtest'
        self.root.mkdir()
        def body(t):
            with t.subTest(part='fictional'):
                t.assertEqual(1, 2)
        report, store = self.run_case(body)
        self.assertFalse(report['tests_complete'])
        self.assertIn('addSubTest', [e['kind'] for e in store.events])

    def test_late_class_cleanup_cannot_leave_a_successful_stage(self):
        def cleanup():
            raise RuntimeError('fictional cleanup error')
        def setup(cls):
            cls.addClassCleanup(cleanup)
        report, store = self.run_case(setUpClass=classmethod(setup))
        self.assertIn('addSuccess', [e['kind'] for e in store.events])
        self.assertIn('addError', [e['kind'] for e in store.events])
        self.assertFalse(report['tests_complete'])

    def test_selection_refuses_duplicates_missing_and_extra(self):
        case = unittest.FunctionTestCase(lambda: None)
        for ids in ([case.id(), case.id()], ['absent'], []):
            with self.subTest(ids=ids), self.assertRaises(capture.Refused):
                stranger.check_selection(unittest.TestSuite([case]), ids)
        with self.assertRaises(capture.Refused):
            stranger.check_selection(unittest.TestSuite([case, case]), [case.id()])

    def test_disabled_capture_does_not_inspect_any_argument(self):
        class Untouchable:
            def __getattribute__(self, name):
                raise AssertionError(name)
        x = Untouchable()
        self.assertIsNone(capture.before_response(x, x))
        capture.response(x, x, x, x, x)
        capture.before_invocation(x, x, x)
        capture.invocation(x, x, x)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_store_refuses_reuse_corruption_and_missing_events(self):
        store = capture.Store(self.root / 'capture', 'fictional-run')
        record = store.blob(b'{ "events": [] }\n')
        store.emit('original', {'body': record})
        store.audit()
        with self.assertRaises(FileExistsError):
            capture.Store(store.root, 'another-run')
        (store.root / record['$blob']).write_bytes(b'changed')
        with self.assertRaises(capture.Refused):
            store.audit()

    def test_child_exit_zero_without_a_complete_matching_report_is_incomplete(self):
        result = stranger.supervise(
            [sys.executable, '-c', 'pass'], self.root / 'child', 'run-one', 5)
        self.assertFalse(result['evidence_complete'])
        self.assertEqual(result['child_exit'], 0)
        self.assertFalse(result['ceremony_complete'])

    def test_child_timeout_preserves_partial_output_and_refuses(self):
        result = stranger.supervise(
            [sys.executable, '-u', '-c',
             "import time; print('fictional partial'); time.sleep(10)"],
            self.root / 'child', 'run-two', 0.2)
        self.assertFalse(result['evidence_complete'])
        self.assertTrue(result['timed_out'])
        self.assertIn('fictional partial',
                      (self.root / 'child' / 'stdout.txt').read_text())
        self.assertEqual(result['resource_cleanup'], 'unmeasured')

    def load_fixture(self, source):
        name = 'stranger_fixture_' + str(len(list(self.root.iterdir())))
        path = self.root / (name + '.py')
        path.write_text(source)
        module = types.ModuleType(name)
        module.__file__ = str(path)
        sys.modules[name] = module
        self.addCleanup(sys.modules.pop, name, None)
        exec(compile(source, str(path), 'exec'), module.__dict__)
        return unittest.defaultTestLoader.loadTestsFromModule(module)

    def test_all_fixture_failure_and_skip_shapes_remain_incomplete(self):
        cases = {
            'setup_class': '    @classmethod\n    def setUpClass(cls): raise RuntimeError("setup")\n',
            'skip_class': '    @classmethod\n    def setUpClass(cls): raise unittest.SkipTest("skip")\n',
            'teardown_class': '    @classmethod\n    def tearDownClass(cls): raise RuntimeError("teardown")\n',
            'setup': '    def setUp(self): raise RuntimeError("setup")\n',
            'teardown': '    def tearDown(self): raise RuntimeError("teardown")\n',
            'cleanup': '    def setUp(self): self.addCleanup(lambda: self.fail("cleanup"))\n',
            'module_setup': '\ndef setUpModule(): raise RuntimeError("module setup")\n',
            'module_teardown': '\ndef tearDownModule(): raise RuntimeError("module teardown")\n',
            'module_cleanup': '\ndef setUpModule(): unittest.addModuleCleanup(lambda: 1/0)\n',
        }
        for key, fixture in cases.items():
            with self.subTest(shape=key):
                source = 'import unittest\nclass Example(unittest.TestCase):\n    def test_example(self): pass\n' + fixture
                suite = self.load_fixture(source)
                required = [next(iter(next(iter(suite)))).id()]
                report = stranger.run_suite(suite, required,
                                            capture.Store(self.root / key, 'fixture-run'))
                self.assertFalse(report['tests_complete'])

    def test_expected_failure_unexpected_success_and_skipped_subtest_are_not_success(self):
        bodies = [
            '    @unittest.expectedFailure\n    def test_example(self): self.fail("expected")\n',
            '    @unittest.expectedFailure\n    def test_example(self): pass\n',
            '    def test_example(self):\n        with self.subTest(part="fictional"): self.skipTest("skip")\n',
            '    @unittest.skip("decorator")\n    def test_example(self): pass\n',
        ]
        for i, body in enumerate(bodies):
            with self.subTest(shape=i):
                suite = self.load_fixture('import unittest\nclass Example(unittest.TestCase):\n' + body)
                required = [next(iter(next(iter(suite)))).id()]
                store = capture.Store(self.root / ('result-' + str(i)), 'fixture-run')
                report = stranger.run_suite(suite, required, store)
                self.assertFalse(report['tests_complete'])
                self.assertEqual(report['ordinary_tests_run'], 1)

    def test_observation_preserves_standard_counts_and_successful_subtests(self):
        source = ('import unittest\nclass Example(unittest.TestCase):\n'
                  '    def test_example(self):\n'
                  '        with self.subTest(part="fictional"): self.assertEqual(1,1)\n')
        suite = self.load_fixture(source)
        required = [next(iter(next(iter(suite)))).id()]
        store = capture.Store(self.root / 'observed', 'fixture-run')
        report = stranger.run_suite(suite, required, store)
        plain = unittest.TextTestRunner(stream=io.StringIO()).run(self.load_fixture(source))
        self.assertTrue(report['tests_complete'])
        self.assertEqual(report['ordinary_tests_run'], plain.testsRun)
        self.assertEqual(report['ordinary_was_successful'], plain.wasSuccessful())
        self.assertEqual(sum(e['kind'] == 'addSuccess' for e in store.events), 1)
        self.assertEqual(sum(e['kind'] == 'addSubTest' for e in store.events), 1)

    def populated_capture(self, suffix='artifacts', source=None, verifier=None):
        import base64
        fake = verifier or self.root / 'verifier.py'
        if verifier is None:
            fake.write_text("print('GREEN: head pinned and reached')\n")
        ca = self.root / 'public-ca.txt'
        ca.write_bytes(b'fictional public CA, not a private key')
        shim = self.root / 'ess-shim'
        shim.write_text('fictional ESS emulation')
        store = capture.Store(self.root / suffix, 'artifact-run')
        cap = capture.Capture(store, source or {'fictional_source': 'one'}, fake, sys.executable)
        class Cursor:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def execute(self, sql, args): pass
            def fetchone(self): return (1, b'\x00' * 32)
        conn = types.SimpleNamespace(cursor=Cursor)
        for number, story in enumerate(capture.STORIES):
            test = types.SimpleNamespace(id=lambda s=story: s, conn=conn)
            with capture.activated(cap):
                for label in ('primary', 'secondary'):
                    raw = json.dumps({'events': [{'seq': 1, 'row_hash': base64.b64encode(b'\x00'*32).decode()}],
                                      'fictional_story': number, 'response': label}, indent=2).encode() + b'\n'
                    before = capture.before_response(test, 'fictional-tenant')
                    capture.response(test, label, types.SimpleNamespace(content=raw, status_code=200), ca, before)
                for label, (original, code, pinned, mode) in capture.CONTROLS[story].items():
                    body = store.read_blob(cap.responses[story, original]['body'])
                    # Primary preserves route bytes; controls deliberately serialize a copy.
                    if label != 'primary':
                        body = json.dumps(json.loads(body)).encode()
                    path = self.root / ('input-' + str(number) + '-' + label)
                    path.write_bytes(body)
                    argv = [sys.executable, str(fake), str(path), '--ca', str(ca)]
                    if mode == 'ESS-emulation':
                        argv += ['--openssl', str(shim), '--explain']
                    if pinned:
                        argv += ['--head', '1:' + '00'*32]
                    result = subprocess.CompletedProcess(argv, code,
                              'GREEN: head pinned and reached' if code == 0 else 'RED [canonical]: fictional', '')
                    capture.before_invocation(test, label, argv)
                    capture.invocation(test, label, result)
        return cap

    def test_original_bytes_are_distinct_from_reserialized_controls_and_all_are_verified(self):
        cap = self.populated_capture()
        original = cap.responses[capture.STORIES[0], 'secondary']
        control = cap.calls[capture.STORIES[0], 'rewrite']
        self.assertNotEqual(original['body'], control['body'])
        calls = []
        def run(argv, **kwargs):
            calls.append(argv)
            return subprocess.CompletedProcess(argv, 0, 'GREEN: head pinned and reached', '')
        self.assertEqual(cap.complete_exports(run),
                         {'original_responses': 10, 'original_cli': 14,
                          'additional_cli': 5, 'originals_verified': 10})
        self.assertEqual(len(calls), 5)
        self.assertEqual(sum(c['head'] is None for c in cap.calls.values()), 2)
        self.assertEqual(sum(c['returncode'] == 0 for c in cap.calls.values()), 6)

    def test_reuse_requires_bytes_trust_head_source_verifier_and_mode_identity(self):
        cap = self.populated_capture()
        original = cap.responses[capture.STORIES[0], 'primary']
        call = cap.calls[capture.STORIES[0], 'primary']
        self.assertTrue(cap.same_verification(original, call))
        for key in ('body', 'ca', 'head', 'source_id', 'verifier_sha256', 'mode'):
            with self.subTest(changed=key):
                changed = dict(call, **{key: 'different'})
                self.assertFalse(cap.same_verification(original, changed))

    def test_missing_control_and_failed_additional_verifier_refuse_completion(self):
        cap = self.populated_capture()
        removed = cap.calls.pop((capture.STORIES[0], 'rewrite'))
        with self.assertRaises(capture.Refused):
            cap.complete_exports(lambda *a, **kw: self.fail('must not run'))
        cap.calls[capture.STORIES[0], 'rewrite'] = removed
        def failed(argv, **kwargs):
            return subprocess.CompletedProcess(argv, 2, 'UNUSABLE: fictional failure', '')
        with self.assertRaises(capture.Refused):
            cap.complete_exports(failed)
        self.assertFalse(cap.closed)
        self.assertEqual(sum(e['kind'] == 'additional-cli' for e in cap.store.events), 1)

    def test_duplicate_original_and_wrong_story_are_refused(self):
        cap = self.populated_capture()
        with capture.activated(cap):
            wrong = types.SimpleNamespace(id=lambda: capture.LEDGER)
            with self.assertRaises(capture.Refused):
                capture.before_response(wrong, 'fictional')
            test = types.SimpleNamespace(id=lambda: capture.STORIES[0])
            with self.assertRaises(capture.Refused):
                capture.response(test, 'primary', None, None, None)

    def test_missing_wrong_run_and_changed_event_are_detected(self):
        for mode in ('missing', 'wrong-run', 'changed'):
            with self.subTest(mode=mode):
                store = capture.Store(self.root / mode, 'original-run')
                store.emit('example', {'fictional': True})
                event = store.root / 'event-00000.json'
                if mode == 'missing':
                    event.unlink()
                else:
                    data = json.loads(event.read_text())
                    data['run_id' if mode == 'wrong-run' else 'kind'] = 'altered'
                    event.write_text(json.dumps(data))
                with self.assertRaises(capture.Refused):
                    store.audit()

    def test_extra_file_and_duplicate_record_path_are_refused(self):
        store = capture.Store(self.root / 'store', 'run')
        store.emit('example', {})
        with self.assertRaises(FileExistsError):
            store.write('event-00000.json', b'{}')
        (store.root / 'unexpected').write_text('fictional')
        with self.assertRaises(capture.Refused):
            store.audit()

    def test_capture_rejects_head_that_changed_around_original_response(self):
        cap = self.populated_capture()
        # Use a fresh session to exercise acquisition, not an already-filled label.
        fresh = capture.Capture(capture.Store(self.root / 'fresh', 'fresh-run'),
                                cap.source, cap.verifier, cap.openssl)
        class Cursor:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def execute(self, *args): pass
            def fetchone(self): return (2, b'\x01'*32)
        test = types.SimpleNamespace(id=lambda: capture.STORIES[0],
                                     conn=types.SimpleNamespace(cursor=Cursor))
        with capture.activated(fresh), self.assertRaises(capture.Refused):
            capture.response(test, 'primary', types.SimpleNamespace(status_code=200), None,
                             {'story': test.id(), 'tenant': 'fictional', 'head': '1:'+'00'*32})

    def test_source_contract_matches_actual_capture_bindings(self):
        contract = stranger.check_source()
        self.assertEqual(contract['required_ids'], list(capture.REQUIRED))
        self.assertEqual(sum(len(v) for v in capture.CONTROLS.values()), 14)
        self.assertEqual(len(capture.STORIES), 5)

    def test_retained_export_audit_refuses_identity_and_coverage_substitutions(self):
        import copy
        cap = self.populated_capture()
        cap.complete_exports(lambda argv, **kw: subprocess.CompletedProcess(
            argv, 0, 'GREEN: head pinned and reached', ''))
        capture.audit_exports(cap.store.events, cap.store.read_blob, cap.source)
        variants = []
        def changed(kind, key, value):
            events = copy.deepcopy(cap.store.events)
            next(e['data'] for e in events if e['kind'] == kind)[key] = value
            return events
        variants += [changed('original-response', 'source_id', 'different'),
                     changed('original-cli', 'mode', 'ESS-emulation'),
                     changed('original-cli', 'returncode', 2),
                     changed('additional-cli', 'ca_path', '/fictional/wrong-ca'),
                     changed('original-verified', 'existing_cli', [capture.STORIES[0], 'rewrite'])]
        variants.append([e for e in cap.store.events if e['kind'] != 'additional-cli'])
        variants.append(cap.store.events + [next(e for e in cap.store.events if e['kind'] == 'original-response')])
        for i, events in enumerate(variants):
            with self.subTest(substitution=i), self.assertRaises(capture.Refused):
                capture.audit_exports(events, cap.store.read_blob, cap.source)

    def test_no_partial_or_wrong_run_child_report_can_clear_the_supervisor(self):
        for i, report in enumerate(({}, {'run_id': 'another', 'evidence_complete': True},
                                   {'run_id': 'child-run', 'stage': capture.STAGE,
                                    'evidence_complete': True, 'tests_complete': True,
                                    'ceremony_complete': False, 'resource_cleanup': 'unmeasured',
                                    'required_ids': list(capture.REQUIRED), 'files': {}})):
            with self.subTest(report=i):
                output = self.root / ('child-report-' + str(i))
                code = ('from pathlib import Path; '
                        f'Path({str(output / "result.json")!r}).write_text({json.dumps(report)!r})')
                result = stranger.supervise([sys.executable, '-c', code], output, 'child-run', 5)
                self.assertEqual(result['child_exit'], 0)
                self.assertFalse(result['evidence_complete'])

    def test_source_drift_and_loader_error_refuse_before_execution(self):
        import shutil
        contract = stranger.check_source()
        clone = self.root / 'source'
        for name in ['tools/stranger_sources.json', *contract['files']]:
            target = clone / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(stranger.ROOT / name, target)
        (clone / 'packages/spine/tests/test_journey_1_member_reports.py').write_text('changed')
        with self.assertRaises(capture.Refused):
            stranger.check_source(clone)
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromNames(['fictional_missing_module.Test.test_example'])
        self.assertTrue(loader.errors)
        with self.assertRaises(capture.Refused):
            stranger.check_selection(suite, ['fictional_missing_module.Test.test_example'])

    def test_enabled_response_checks_do_not_trust_a_bundle_head(self):
        cap = self.populated_capture()
        fresh = capture.Capture(capture.Store(self.root / 'forged-head', 'head-run'),
                                cap.source, cap.verifier, cap.openssl)
        class Cursor:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def execute(self, *args): pass
            def fetchone(self): return (1, b'\x00'*32)
        test = types.SimpleNamespace(id=lambda: capture.STORIES[0],
                                     conn=types.SimpleNamespace(cursor=Cursor))
        raw = b'{"events":[{"seq":2,"row_hash":"AA=="}]}'
        with capture.activated(fresh):
            before = capture.before_response(test, 'fictional')
            with self.assertRaises(capture.Refused):
                capture.response(test, 'primary', types.SimpleNamespace(content=raw, status_code=200), None, before)

    def test_completed_synthetic_child_manifest_is_revalidated_then_corruption_refused(self):
        # Exercise the parent validator over a complete synthetic stream, never
        # load or execute the six platform fixtures. IDs model its contract.
        output = self.root / 'complete-child'
        output.mkdir()
        cap = self.populated_capture('complete-child/capture', stranger.check_source(),
                                     stranger.ROOT / 'verifier/verify_libration_export.py')
        fresh = cap.store
        source = ('import unittest\nclass Example(unittest.TestCase):\n'
                  '    def id(self): return self.label\n'
                  '    def test_example(self): pass\n')
        fixture_suite = self.load_fixture(source)
        cls = type(next(iter(next(iter(fixture_suite)))))
        cases = []
        for label in capture.REQUIRED:
            case = cls('test_example'); case.label = label; cases.append(case)
        report = stranger.run_suite(unittest.TestSuite(cases), list(capture.REQUIRED), fresh)
        report['exports'] = cap.complete_exports(lambda argv, **kw: subprocess.CompletedProcess(
            argv, 0, 'GREEN: head pinned and reached', ''))
        report.update(evidence_complete=True, files=fresh.audit())
        stranger.write_json(output / 'result.json', report)
        self.assertTrue(stranger.validate_child(output, 'artifact-run')['evidence_complete'])
        first = output / 'capture/event-00000.json'
        first.write_bytes(first.read_bytes() + b' ')
        with self.assertRaises(capture.Refused):
            stranger.validate_child(output, 'artifact-run')


    def test_child_worker_matches_db_util_contract_and_drops_ambient_provider_keys(self):
        import ast
        command, env = stranger.child_command(self.root / 'out', 'fictional-run', 4651,
                        {'PATH': '/fictional/bin', 'SPINE_TEST_WORKER': '0',
                         'FICTIONAL_PROVIDER_SECRET': 'must not pass'})
        self.assertEqual(env, {'PATH': '/fictional/bin', 'SPINE_TEST_WORKER': '4651',
                               'PYTHONDONTWRITEBYTECODE': '1'})
        self.assertEqual(command[-2:], ['--reserved-worker', '4651'])
        tree = ast.parse((stranger.ROOT / 'packages/spine/tests/db_util.py').read_text())
        assignment = next(n for n in tree.body if isinstance(n, ast.Assign)
                          and any(isinstance(t, ast.Name) and t.id == 'WORKER' for t in n.targets))
        keys = [n.value for n in ast.walk(assignment) if isinstance(n, ast.Constant)
                and isinstance(n.value, str)]
        self.assertIn('SPINE_TEST_WORKER', keys)
        self.assertNotIn('SPINE_WORKER', env)



    def test_timeout_leaves_started_cli_bytes_but_cannot_complete_coverage(self):
        cap = self.populated_capture()
        cap.calls.pop((capture.STORIES[0], 'rewrite'))
        start = cap.started_calls[capture.STORIES[0], 'rewrite']
        self.assertTrue(cap.store.read_blob(start['body']))
        with self.assertRaises(capture.Refused):
            cap.complete_exports(lambda *a, **kw: self.fail('must not run'))
        self.assertFalse(cap.closed)



if __name__ == '__main__':
    unittest.main()
