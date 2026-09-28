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
        def test_example(self):
            if body:
                body(self)
        cls = type('Example', (unittest.TestCase,),
                   {'test_example': test_example, **fixtures})
        case = cls('test_example')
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


if __name__ == '__main__':
    unittest.main()
