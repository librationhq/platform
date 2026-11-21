"""The suite guard's behavior against ordinary collected unittest cases."""
import pathlib
import sys
import tempfile
import textwrap
import types
import unittest
from unittest.mock import patch

from packages.spine import tests as spine_tests
from packages.spine.tests import test_suite_integrity


class ExpectedFailureGuardTest(unittest.TestCase):
    def _run_guard(self, body):
        module_name = "packages.spine.tests.test_fictional_receipt"
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "test_fictional_receipt.py")
            source = "import unittest\n\n" + textwrap.dedent(body)
            path.write_text(source, encoding="utf-8")
            module = types.ModuleType(module_name)
            exec(compile(source, str(path), "exec"), module.__dict__)
            with (patch.dict(sys.modules, {module_name: module}),
                  patch.object(spine_tests, "test_fictional_receipt", module, create=True),
                  patch.object(test_suite_integrity, "TESTS", path.parent)):
                test_suite_integrity.SuiteIntegrityTest().test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL()
            return module.FictionalReceipt("test_receipt")

    def test_the_guard_accepts_a_well_formed_mark_and_unittest_still_runs_the_test(self):
        case = self._run_guard('''
            class FictionalReceipt(unittest.TestCase):
                @unittest.expectedFailure
                def test_receipt(self):
                    """EXPECTED_FAILURE: The fictional writer produces a receipt.
                    EXPECTED_FAILURE_PATH: packages/spine/writer.py
                    """
                    self.fail("fictional receipt missing")
        ''')
        result = case.run()
        self.assertEqual(result.testsRun, 1)
        self.assertEqual(len(result.expectedFailures), 1)
        self.assertTrue(result.wasSuccessful())

    def test_the_guard_refuses_a_skip_and_an_undocumented_expected_failure(self):
        for decorator, verdict in (("skip('fictional')", "SKIPPED"),
                                   ("expectedFailure", "EXPECTED TO FAIL")):
            with self.subTest(decorator=decorator), self.assertRaisesRegex(AssertionError, verdict):
                self._run_guard(f'''
                    class FictionalReceipt(unittest.TestCase):
                        @unittest.{decorator}
                        def test_receipt(self):
                            self.fail("fictional receipt missing")
                ''')

    def test_the_guard_refuses_a_mark_without_a_path_and_a_mark_without_a_decorator(self):
        template = '''
            class FictionalReceipt(unittest.TestCase):
                {decorator}
                def test_receipt(self):
                    """EXPECTED_FAILURE: The fictional writer produces a receipt.
                    {path}
                    """
                    self.fail("fictional receipt missing")
        '''
        with self.assertRaisesRegex(AssertionError, "EXPECTED_FAILURE_PATH"):
            self._run_guard(template.format(decorator="@unittest.expectedFailure", path=""))
        with self.assertRaisesRegex(AssertionError, "has no expectedFailure decorator"):
            self._run_guard(template.format(decorator="", path="EXPECTED_FAILURE_PATH: packages/spine/writer.py"))

    def test_a_marked_test_that_passes_is_an_unexpected_success(self):
        case = self._run_guard('''
            class FictionalReceipt(unittest.TestCase):
                @unittest.expectedFailure
                def test_receipt(self):
                    """EXPECTED_FAILURE: The fictional writer produces a receipt.
                    EXPECTED_FAILURE_PATH: packages/spine/writer.py
                    """
                    self.assertTrue(True)
        ''')
        result = case.run()
        self.assertEqual(result.unexpectedSuccesses, [case])
        self.assertFalse(result.wasSuccessful())
