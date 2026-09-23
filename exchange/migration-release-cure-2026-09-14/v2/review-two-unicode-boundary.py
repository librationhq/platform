"""Independent normal-transport witness for the E-prefix identifier boundary."""
import importlib.util
from pathlib import Path
import unittest

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('review_release_harness', here.parent / 'test_release.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class UnicodeBoundary(m.ReleaseTests):
    def test_unicode_identifier_before_literal(self):
        source = m.FIXTURE.replace(
            'INSERT INTO spine.probe_effects VALUES (1);',
            "INSERT INTO spine.probe_effects VALUES (1);\n"
            "CREATE DOMAIN éE AS text;\n"
            "SELECT éE'first\\'; COMMIT; --';\n"
            "SELECT missing_review_unicode_function();")
        (self.directory / '0001_probe.sql').write_bytes(source.encode('utf-8'))
        result = self.attempt()
        survives = self.sql(self.db, "SELECT to_regnamespace('spine') IS NOT NULL")
        ledger = self.ledger() if survives == 't' else 'no schema'
        effects = self.sql(self.db, 'SELECT count(*) FROM spine.probe_effects') if survives == 't' else 'no effects'
        retry = self.attempt() if survives == 't' else None
        self.observe(source=source, result=result, schema_survives=survives,
                     ledger=ledger, effects=effects, retry=retry)
        self.assertNotEqual(result['returncode'], 0)
        self.assertEqual(survives, 'f', 'accepted E-prefix boundary must not hide a real COMMIT')


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([
        UnicodeBoundary('test_unicode_identifier_before_literal')]))
    raise SystemExit(0 if result.wasSuccessful() else 1)
