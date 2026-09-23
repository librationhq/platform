def test_default_module_discovery_does_not_duplicate_imported_fixture_cases(self):
        loaded=unittest.defaultTestLoader.loadTestsFromModule(visit_fixture)
        own=unittest.defaultTestLoader.loadTestsFromTestCase(visit_fixture.ReportVisits)
        observations['discovery']={'default_module':loaded.countTestCases(),'own_class':own.countTestCases()}
        self.assertEqual(loaded.countTestCases(),own.countTestCases(),
                         'Import the fixture module, not its TestCase class into the discoverable module')
