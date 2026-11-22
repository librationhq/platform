"""The suite guard's behavior against ordinary collected unittest cases."""
import contextlib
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
        module = self._guard_fixture(test_fictional_receipt=body)["test_fictional_receipt"]
        return module.FictionalReceipt("test_receipt")

    def _guard_fixture(self, **sources):
        modules = {}
        with contextlib.ExitStack() as resources:
            folder = pathlib.Path(resources.enter_context(tempfile.TemporaryDirectory()))
            resources.enter_context(patch.object(test_suite_integrity, "TESTS", folder))
            for stem, body in sources.items():
                path = folder / f"{stem}.py"
                source = "import unittest\n\n" + textwrap.dedent(body)
                path.write_text(source, encoding="utf-8")
                name = f"packages.spine.tests.{stem}"
                module = types.ModuleType(name)
                resources.enter_context(patch.dict(sys.modules, {name: module}))
                resources.enter_context(patch.object(spine_tests, stem, module, create=True))
                exec(compile(source, str(path), "exec"), module.__dict__)
                modules[stem] = module
            test_suite_integrity.SuiteIntegrityTest().test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL()
        return modules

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

    def test_a_mark_follows_the_defining_method_across_inheritance_and_imports(self):
        modules = self._guard_fixture(
            test_receipt_origin='''
                class Receipt(unittest.TestCase):
                    @unittest.expectedFailure
                    def test_receipt(self):
                        """EXPECTED_FAILURE: The fictional writer produces a receipt.
                        EXPECTED_FAILURE_PATH: packages/spine/writer.py
                        """
                        self.fail("fictional receipt missing")

                class SecondReceipt(Receipt):
                    pass
            ''',
            test_archive='''
                from packages.spine.tests.test_receipt_origin import Receipt as ImportedReceipt

                class ArchivedReceipt(ImportedReceipt):
                    pass
            ''',
        )
        cases = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(module)
                                   for module in modules.values())
        result = unittest.TestResult()
        cases.run(result)
        self.assertEqual(result.testsRun, 4)
        self.assertEqual(len(result.expectedFailures), 4)
        self.assertTrue(result.wasSuccessful())

    def test_a_mark_on_a_method_with_unittests_default_test_prefix(self):
        module = self._guard_fixture(test_native='''
            class Receipt(unittest.TestCase):
                @staticmethod
                @unittest.expectedFailure
                def testReceipt():
                    """EXPECTED_FAILURE: The fictional writer produces a receipt.
                    EXPECTED_FAILURE_PATH: packages/spine/writer.py
                    """
                    raise AssertionError("fictional receipt missing")
        ''')["test_native"]
        result = module.Receipt("testReceipt").run()
        self.assertEqual(len(result.expectedFailures), 1)

    def test_a_mark_on_an_isolated_asyncio_test_method(self):
        module = self._guard_fixture(test_async_receipt='''
            class Receipt(unittest.IsolatedAsyncioTestCase):
                @unittest.expectedFailure
                async def test_receipt(self):
                    """EXPECTED_FAILURE: The fictional writer produces a receipt.
                    EXPECTED_FAILURE_PATH: packages/spine/writer.py
                    """
                    self.fail("fictional receipt missing")
        ''')["test_async_receipt"]
        result = module.Receipt("test_receipt").run()
        self.assertEqual(len(result.expectedFailures), 1)
