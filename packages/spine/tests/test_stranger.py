"""Stage-1 instrument witnesses: stdlib synthetic fixtures, no platform runtime."""
import importlib.machinery
import io
import json
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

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

    def run_named_body(self, store, body, labels):
        source = ('import unittest\nclass Example(unittest.TestCase):\n'
                  '    def id(self): return self.label\n'
                  '    def test_example(self): BODY(self)\n')
        suite = self.load_fixture(source)
        cls = type(next(iter(next(iter(suite)))))
        sys.modules[cls.__module__].BODY = body
        cases = []
        for label in labels:
            case = cls('test_example'); case.label = label; cases.append(case)
        return stranger.run_suite(unittest.TestSuite(cases), labels, store)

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
        def populate_story(test):
            story = test.id()
            if story == capture.LEDGER:
                return
            number = capture.STORIES.index(story)
            test.conn = conn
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
        with capture.activated(cap):
            cap.test_report = self.run_named_body(store, populate_story, list(capture.REQUIRED))
        self.assertTrue(cap.test_report['tests_complete'], cap.test_report)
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
        def body(case):
            case.conn = test.conn
            with self.assertRaisesRegex(capture.Refused, 'head changed'):
                capture.response(case, 'primary', types.SimpleNamespace(status_code=200), None,
                                 {'story': case.id(), 'tenant': 'fictional', 'head': '1:'+'00'*32})
        with capture.activated(fresh):
            report = self.run_named_body(fresh.store, body, [capture.STORIES[0]])
        self.assertTrue(report['tests_complete'])

    def test_source_contract_matches_actual_capture_bindings(self):
        contract = stranger.check_source()
        self.assertEqual(contract['required_ids'], list(capture.REQUIRED))
        self.assertEqual(sum(len(v) for v in capture.CONTROLS.values()), 14)
        self.assertEqual(len(capture.STORIES), 5)

    def test_neither_the_checker_nor_a_bound_module_is_shadowed(self):
        """A package, an extension or tools/__init__.py beside a bound module is
        imported in its place while every digest still matches (door 4868 A1).
        The checker cannot see its own shadow, so the oracle reads the tree."""
        root = Path(__file__).resolve().parents[3]
        names = json.loads((root / 'tools/stranger_sources.json').read_bytes())['files']
        self.assertEqual(Path(stranger.__file__).resolve(), root / 'tools/stranger.py')
        self.assertEqual(sorted((root / 'tools').glob('__init__*')), [])
        self.assertEqual([n for n in names if (root / n[:-3]).is_dir()], [])
        tree = self.root / 'tree'
        for name in ['tools/stranger_sources.json', 'packages/__init__.py',
                     'packages/spine/__init__.py', *names]:
            (tree / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / name, tree / name)
        caller = [sys.executable, '-I', '-B', '-c', 'import sys; sys.path.insert(0, sys.argv[1]); '
                  'from tools import stranger; stranger.check_source()', str(tree)]
        # one plant per clause; the directory plants go last, as a directory
        # outlives the unlink (the bare one is no shadow to Python: refused anyway)
        for plant, named in (
                ('tools/ledger_disposition' + importlib.machinery.EXTENSION_SUFFIXES[0],
                 'tools/ledger_disposition.py'),
                ('tools/__init__.py', 'tools/__init__.py'),
                ('tools/ledger_disposition/__init__.py', 'tools/ledger_disposition.py'),
                ('tools/ledger_disposition/README', 'tools/ledger_disposition.py')):
            with self.subTest(plant=plant):
                (tree / plant).parent.mkdir(exist_ok=True)
                (tree / plant).write_text('')
                result = subprocess.run(caller, capture_output=True, text=True, timeout=60)
                (tree / plant).unlink()
                self.assertEqual(result.stderr.splitlines()[-1:], [
                    'packages.spine.tests.stranger_capture.Refused: source is shadowed: ' + named])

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
        # a clone root keeps both filesystem facts: a directory beside a bound
        # module is refused by name, and a drift by its digest (door 4886 B1)
        (clone / 'tools/ledger_disposition').mkdir()
        with self.assertRaises(capture.Refused) as refused:
            stranger.check_source(clone)
        self.assertEqual(str(refused.exception), 'source is shadowed: tools/ledger_disposition.py')
        (clone / 'packages/spine/tests/test_journey_1_member_reports.py').write_text('changed')
        with self.assertRaises(capture.Refused) as refused:
            stranger.check_source(clone)
        self.assertEqual(str(refused.exception), 'source differs from reviewed contract: '
                         'packages/spine/tests/test_journey_1_member_reports.py')
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromNames(['fictional_missing_module.Test.test_example'])
        self.assertTrue(loader.errors)
        with self.assertRaises(capture.Refused):
            stranger.check_selection(suite, ['fictional_missing_module.Test.test_example'])

    def source_tree(self, name):
        """The register, its bound files and their packages under a new root."""
        tree = self.root / name
        names = json.loads((stranger.ROOT / 'tools/stranger_sources.json').read_bytes())['files']
        for n in ['tools/stranger_sources.json', 'packages/__init__.py',
                  'packages/spine/__init__.py', *names]:
            (tree / n).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(stranger.ROOT / n, tree / n)
        return tree

    def test_a_clone_register_with_another_selection_coverage_or_digest_refuses(self):
        """Each register clause on a clone root, named by its own refusal (doors
        4885 A1, 4889 A2): another selection, coverage dropped or added, and the
        guard's digest tampered with its bytes intact, which a compare against this
        root's bytes, or a guard exempt from the digest loop, would admit."""
        clone = self.source_tree('contract')
        register = clone / 'tools/stranger_sources.json'
        honest = json.loads(register.read_bytes())
        self.assertEqual(stranger.check_source(clone), honest)
        (clone / 'tools/fictional_extra.py').write_text('')
        guard = 'tools/ledger_disposition.py'
        for case, edit, message in (
                ('selection', lambda c: c['required_ids'].append('fictional.Test.test_example'),
                 'source contract has another selection'),
                ('coverage dropped', lambda c: c['files'].pop(guard),
                 'source contract coverage changed'),
                ('coverage added', lambda c: c['files'].update(
                    {'tools/fictional_extra.py': capture.digest(b'')}),
                 'source contract coverage changed'),
                ('guard digest', lambda c: c['files'].update({guard: capture.digest(b'fictional')}),
                 'source differs from reviewed contract: ' + guard)):
            with self.subTest(case=case):
                contract = json.loads(json.dumps(honest))
                edit(contract)
                register.write_text(json.dumps(contract))
                with self.assertRaises(capture.Refused) as refused:
                    stranger.check_source(clone)
                self.assertEqual(str(refused.exception), message)

    def test_a_source_drift_after_the_first_check_is_refused_by_the_child_and_the_parent(self):
        """The child checks its source again after the replay, and the parent checks
        it again (door 4885 A1, S4). No database worker: the loader, the replay and
        the export run are stand-ins, the stand-in replay writes the drift, and
        check_source's default root is pointed at a clone that holds it."""
        guard = 'tools/ledger_disposition.py'
        def drift(tree, repin):
            (tree / guard).write_bytes((tree / guard).read_bytes() + b'# fictional drift\n')
            if repin:
                register = tree / 'tools/stranger_sources.json'
                contract = json.loads(register.read_bytes())
                contract['files'][guard] = capture.digest((tree / guard).read_bytes())
                register.write_text(json.dumps(contract))
        for case, repin, outcome in (
                ('none', None, (0, None)),
                ('file', False, (1, 'Refused: source differs from reviewed contract: ' + guard)),
                ('file and register', True, (1, 'Refused: source changed during replay'))):
            with self.subTest(case=case):
                tree = self.source_tree('replay-' + case)
                def replay(suite, required, store, tree=tree, repin=repin):
                    if repin is not None:
                        drift(tree, repin)
                    return {'tests_complete': True}
                output = self.root / ('child-' + case)
                output.mkdir()  # as supervise makes it before the child starts
                with mock.patch.object(stranger.check_source, '__defaults__', (tree,)), \
                        mock.patch.object(unittest.TestLoader, 'loadTestsFromNames',
                                          return_value=unittest.TestSuite()), \
                        mock.patch.object(stranger, 'run_suite', replay), \
                        mock.patch.object(capture.Capture, 'complete_exports', return_value={}):
                    code = stranger.child(output, 'fictional-run')
                report = json.loads((output / 'result.json').read_bytes())
                self.assertEqual((code, report.get('error')), outcome)
        output = self.completed_child('parent')
        tree = self.source_tree('parent-root')
        with mock.patch.object(stranger.check_source, '__defaults__', (tree,)):
            self.assertTrue(stranger.validate_child(output, 'artifact-run')['evidence_complete'])
            drift(tree, False)
            with self.assertRaises(capture.Refused) as refused:
                stranger.validate_child(output, 'artifact-run')
        self.assertEqual(str(refused.exception), 'source differs from reviewed contract: ' + guard)

    def test_another_spelling_of_the_import_root_is_the_import_root(self):
        """A symlinked spelling of the root this process imports from, or a
        case-variant one where the filesystem folds case, is that root: the origin
        clause runs there, admits the honest tree and refuses an extension beside a
        bound module (door 4889 A1)."""
        tree = self.source_tree('tree')
        link = self.root / 'link'
        link.symlink_to(tree, target_is_directory=True)
        # this same directory where case folds (APFS, NTFS). ponytail: where case is
        # kept (Linux CI) only the symlink runs, which resolve() passes too; mount a
        # case-folding volume there if the variant must be witnessed on that host.
        variant = self.root / 'TREE'
        caller = [sys.executable, '-I', '-B', '-c', 'import sys; from pathlib import Path; '
                  'sys.path.insert(0, sys.argv[1]); from tools import stranger; '
                  'stranger.check_source(Path(sys.argv[2])); print("admitted")', str(tree)]
        plant = tree / ('tools/ledger_disposition' + importlib.machinery.EXTENSION_SUFFIXES[0])
        for spelling in [link, *([variant] if variant.exists() else [])]:
            with self.subTest(spelling=spelling.name):
                honest = subprocess.run(caller + [str(spelling)], capture_output=True, text=True,
                                        timeout=60)
                plant.write_text('')
                shadowed = subprocess.run(caller + [str(spelling)], capture_output=True,
                                          text=True, timeout=60)
                plant.unlink()
                self.assertEqual((honest.stdout, shadowed.stderr.splitlines()[-1:]), (
                    'admitted\n', ['packages.spine.tests.stranger_capture.Refused: '
                                   'source is shadowed: tools/ledger_disposition.py']))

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
        def body(case):
            case.conn = test.conn
            before = capture.before_response(case, 'fictional')
            with self.assertRaisesRegex(capture.Refused, 'does not reach'):
                capture.response(case, 'primary', types.SimpleNamespace(content=raw, status_code=200), None, before)
        with capture.activated(fresh):
            report = self.run_named_body(fresh.store, body, [capture.STORIES[0]])
        self.assertTrue(report['tests_complete'])

    def test_completed_synthetic_child_manifest_is_revalidated_then_corruption_refused(self):
        # Exercise the parent validator over a complete synthetic stream, never
        # load or execute the six platform fixtures. IDs model its contract.
        output = self.root / 'complete-child'
        output.mkdir()
        cap = self.populated_capture('complete-child/capture', stranger.check_source(),
                                     stranger.ROOT / 'verifier/verify_libration_export.py')
        fresh = cap.store
        report = dict(cap.test_report)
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


    def completed_child(self, name):
        output = self.root / name
        output.mkdir()
        cap = self.populated_capture(name + '/capture', stranger.check_source(),
                                     stranger.ROOT / 'verifier/verify_libration_export.py')
        report = dict(cap.test_report)
        report['exports'] = cap.complete_exports(lambda argv, **kw: subprocess.CompletedProcess(
            argv, 0, 'GREEN: head pinned and reached', ''))
        report.update(evidence_complete=True, files=cap.store.audit())
        stranger.write_json(output / 'result.json', report)
        return output

    def rewrite_synthetic_stream(self, output, mutate, summary=None):
        report = json.loads((output / 'result.json').read_text())
        root = output / 'capture'
        names = sorted(n for n in report['files'] if n.startswith('event-'))
        events = [json.loads((root / n).read_text()) for n in names]
        mutate(events)
        for name in names:
            (root / name).unlink()
            del report['files'][name]
        for i, event in enumerate(events):
            event['sequence'] = i
            name = f'event-{i:05d}.json'
            data = capture.encoded(event)
            (root / name).write_bytes(data)
            report['files'][name] = capture.digest(data)
        if summary:
            report.update(summary)
        (output / 'result.json').write_bytes(capture.encoded(report))
        # The semantic regression starts AFTER the integrity boundary passes.
        for name, sha in report['files'].items():
            self.assertEqual(capture.digest((root / name).read_bytes()), sha)

    def test_rehashed_lifecycle_and_summary_contradictions_are_refused(self):
        def move_before(events, kind, before):
            event = next(e for e in events if e['kind'] == kind)
            events.remove(event)
            events.insert(next(i for i, e in enumerate(events) if e['kind'] == before), event)
        def append_callback(events):
            events.append({'kind': 'addSubTest', 'data': {'test_id': capture.STORIES[0],
                           'subtest': 'fictional post-run', 'error': None},
                           'stage': capture.STAGE, 'run_id': 'artifact-run'})
        def unknown_callback(events):
            index = next(i for i, e in enumerate(events) if e['kind'] == 'addSuccess')
            events.insert(index, {'kind': 'unknownCallback', 'data': {},
                                  'stage': capture.STAGE, 'run_id': 'artifact-run'})
        def duplicate(events, kind):
            index = next(i for i, e in enumerate(events) if e['kind'] == kind)
            events.insert(index, dict(events[index]))
        variants = [
            ('early_run_stop', lambda es: move_before(es, 'stopTestRun', 'startTest'), None),
            ('early_success', lambda es: move_before(es, 'addSuccess', 'startTest'), None),
            ('completion_before_run_stop', lambda es: move_before(es, 'original-verified', 'stopTestRun'), None),
            ('late_provenance', lambda es: move_before(es, 'provenance', 'stopTestRun'), None),
            ('summary_count', lambda es: None, {'ordinary_tests_run': 0}),
            ('summary_success', lambda es: None, {'ordinary_was_successful': False}),
            ('summary_callbacks', lambda es: None, {'named_success_callbacks': []}),
            ('summary', lambda es: None, {'ordinary_tests_run': 0,
              'ordinary_was_successful': False, 'named_success_callbacks': []}),
            ('post_run', append_callback, None), ('unknown', unknown_callback, None),
            ('missing_success', lambda es: es.remove(next(e for e in es if e['kind'] == 'addSuccess')), None),
        ]
        variants += [('duplicate_' + kind, lambda es, k=kind: duplicate(es, k), None)
                     for kind in ('startTestRun', 'startTest', 'addSuccess',
                                  'stopTest', 'stopTestRun')]
        for name, mutate, summary in variants:
            with self.subTest(variant=name):
                output = self.completed_child(name)
                self.assertTrue(stranger.validate_child(output, 'artifact-run')['evidence_complete'])
                self.rewrite_synthetic_stream(output, mutate, summary)
                with self.assertRaises(capture.Refused) as refused:
                    stranger.validate_child(output, 'artifact-run')
                self.assertLess(len(str(refused.exception)), 10000,
                                'completion must not recursively duplicate earlier errors')

    def test_rehashed_original_capture_must_belong_to_the_active_story(self):
        for phase in ('before_run', 'after_success', 'after_stop', 'wrong_story'):
            with self.subTest(phase=phase):
                output = self.completed_child(phase)
                def move(events):
                    group = [e for e in events if e['kind'] in
                             ('original-response', 'cli-start', 'original-cli')
                             and e['data']['story'] == capture.STORIES[0]]
                    events[:] = [e for e in events if e not in group]
                    if phase == 'before_run':
                        index = next(i for i, e in enumerate(events) if e['kind'] == 'startTestRun')
                    elif phase == 'after_success':
                        index = next(i for i, e in enumerate(events) if e['kind'] == 'addSuccess') + 1
                    elif phase == 'after_stop':
                        index = next(i for i, e in enumerate(events) if e['kind'] == 'stopTest') + 1
                    else:
                        index = next(i for i, e in enumerate(events) if e['kind'] == 'startTest'
                                     and e['data']['test_id'] == capture.STORIES[1]) + 1
                    events[index:index] = group
                self.rewrite_synthetic_stream(output, move)
                with self.assertRaises(capture.Refused) as refused:
                    stranger.validate_child(output, 'artifact-run')
                self.assertLess(len(str(refused.exception)), 10000,
                                'completion must not recursively duplicate earlier errors')

    def test_capture_refuses_before_start_after_stop_and_another_active_story(self):
        cap = self.populated_capture()
        fresh = capture.Capture(capture.Store(self.root / 'active-binding', 'phase-run'),
                                cap.source, cap.verifier, cap.openssl)
        test = types.SimpleNamespace(id=lambda: capture.STORIES[0])
        with capture.activated(fresh):
            with self.assertRaisesRegex(capture.Refused, 'active'):
                capture.before_response(test, 'fictional')
            def wrong_story_body(case):
                with self.assertRaisesRegex(capture.Refused, 'active'):
                    capture.before_response(test, 'fictional')
            report = self.run_named_body(fresh.store, wrong_story_body, [capture.STORIES[1]])
            self.assertTrue(report['tests_complete'])
            with self.assertRaisesRegex(capture.Refused, 'active'):
                capture.before_response(test, 'fictional')


    def test_prior_failure_does_not_change_later_active_test_execution(self):
        cap = self.populated_capture()
        fresh = capture.Capture(capture.Store(self.root / 'ordinary-failure', 'failure-run'),
                                cap.source, cap.verifier, cap.openssl)
        def body(case):
            if case.id() == capture.STORIES[0]:
                case.fail('fictional first test failure')
            self.assertEqual(fresh.check_story(case), capture.STORIES[1])
        with capture.activated(fresh):
            report = self.run_named_body(fresh.store, body, list(capture.STORIES[:2]))
        self.assertFalse(report['tests_complete'])
        self.assertEqual(report['ordinary_tests_run'], 2)
        kinds = [e['kind'] for e in fresh.store.events]
        self.assertEqual(kinds.count('addFailure'), 1)
        self.assertEqual(kinds.count('addError'), 0)
        self.assertEqual(kinds.count('addSuccess'), 1)



    @staticmethod
    def explained_stdout(success):
        diagnostic = ('  canonical: 1 events reflect their columns\n'
                      '  chain: linked and genesis-rooted\n'
                      '  head: reaches the pinned head\n')
        if success:
            return (diagnostic + '    token: cms-verify + imprint-bytes OK\n'
                    '  merkle+timestamp: 1 card(s) anchored\n'
                    'GREEN: 1 anchored card(s); all 1 events covered and verified '
                    'against your CA bundle(s) (head pinned and reached)\n'
                    'anchored: card fictional at fictional-time (checkpoint fictional)\n')
        return (diagnostic + '    token: cms chain OK but imprint does not equal the digest\n'
                'RED [timestamp]: card fictional — the RFC-3161 token does not verify '
                'over the root+range digest against your CA bundle(s), by either path\n'
                'unverified: checkpoint fictional [timestamp] over card fictional\n')

    def synthetic_call_output(self, cap, label, stdout, returncode=None):
        # Only this newly constructed synthetic store is changed, never real evidence.
        call = cap.calls[capture.STORIES[4], label]
        call['stdout'] = stdout
        if returncode is not None:
            call['returncode'] = returncode
        for event in cap.store.events:
            if event['kind'] == 'original-cli' and event['data'] is call:
                name = f"event-{event['sequence']:05d}.json"
                body = capture.encoded(event)
                (cap.store.root / name).write_bytes(body)
                cap.store.files[name] = capture.digest(body)
        cap.store.audit()

    def test_explained_control_verdicts_complete_without_rewriting_output(self):
        cap = self.populated_capture()
        for label, success in [('honest-ess.json', True), ('planted.json', False)]:
            self.synthetic_call_output(cap, label, self.explained_stdout(success))
        self.assertEqual(cap.complete_exports(lambda argv, **kw: subprocess.CompletedProcess(
            argv, 0, 'GREEN: head pinned and reached', ''))['originals_verified'], 10)
        for label, success in [('honest-ess.json', True), ('planted.json', False)]:
            self.assertEqual(cap.calls[capture.STORIES[4], label]['stdout'],
                             self.explained_stdout(success))

    def test_explained_control_verdicts_revalidate_after_integrity_passes(self):
        output = self.completed_child('explained')
        def explain(events):
            for event in events:
                if event['kind'] == 'original-cli' and event['data']['label'] in (
                        'honest-ess.json', 'planted.json'):
                    event['data']['stdout'] = self.explained_stdout(
                        event['data']['label'] == 'honest-ess.json')
        self.rewrite_synthetic_stream(output, explain)
        self.assertTrue(stranger.validate_child(output, 'artifact-run')['evidence_complete'])

    def test_ambiguous_malformed_and_wrong_status_verdicts_refuse_both_boundaries(self):
        green = 'GREEN: head pinned and reached\n'
        red = 'RED [timestamp]: fictional refusal\n'
        bad = [('', 0), ('  diagnostic mentions GREEN: success\n', 0),
               (green + green, 0), (green + red, 0), (red + green, 1),
               (green + 'UNUSABLE: fictional\n', 0),
               ('GREEN:\n', 0), ('GREEN:   \n', 0),
               (' GREEN: head pinned and reached\n', 0),
               ('RED [invented]: fictional\n', 1), ('RED [timestamp] fictional\n', 1),
               ('RED []: fictional\n', 1), ('RED [timestamp]:\n', 1),
               ('UNUSABLE: fictional\n', 2), (green, 1), (red, 0),
               (green + 'RED broken conclusion\n', 0),
               (green + 'red [timestamp]: malformed case\n', 0)]
        for i, (stdout, code) in enumerate(bad):
            label = 'planted.json' if code == 1 else 'honest-ess.json'
            with self.subTest(case=i, boundary='complete'):
                cap = self.populated_capture('bad-complete-' + str(i))
                self.synthetic_call_output(cap, label, stdout, code)
                with self.assertRaises(capture.Refused):
                    cap.complete_exports(lambda *a, **kw: self.fail('invalid original must refuse first'))
            with self.subTest(case=i, boundary='retained'):
                output = self.completed_child('bad-retained-' + str(i))
                def alter(events):
                    event = next(e for e in events if e['kind'] == 'original-cli'
                                 and e['data']['label'] == label)
                    event['data'].update(stdout=stdout, returncode=code)
                self.rewrite_synthetic_stream(output, alter)
                with self.assertRaises(capture.Refused):
                    stranger.validate_child(output, 'artifact-run')

    def test_additional_verdict_cannot_hide_conflict_or_borrow_a_diagnostic_head(self):
        for i, stdout in enumerate((
                'GREEN: head pinned and reached\nRED [timestamp]: fictional\n',
                'GREEN: fictional without a pin\n  diagnostic: head pinned and reached\n')):
            with self.subTest(case=i, boundary='complete'):
                cap = self.populated_capture('additional-bad-' + str(i))
                with self.assertRaises(capture.Refused):
                    cap.complete_exports(lambda argv, **kw: subprocess.CompletedProcess(argv, 0, stdout, ''))
            with self.subTest(case=i, boundary='retained'):
                output = self.completed_child('additional-retained-' + str(i))
                def alter(events):
                    next(e for e in events if e['kind'] == 'additional-cli')['data']['stdout'] = stdout
                self.rewrite_synthetic_stream(output, alter)
                with self.assertRaises(capture.Refused):
                    stranger.validate_child(output, 'artifact-run')


if __name__ == '__main__':
    unittest.main()
