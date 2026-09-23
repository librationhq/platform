"""One direct parsing-control boundary check using the existing real-PG harness."""
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('release_probe', HERE.parent / 'test_release.py')
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


class EncodedControl(probe.ReleaseTests):
    def test_encoded_direct_parsing_control_cannot_escape_transaction(self):
        source = probe.FIXTURE.replace(
            'INSERT INTO spine.probe_effects VALUES (1);',
            r'''INSERT INTO spine.probe_effects VALUES (1);
SELECT U&"set\005fconfig"('standard_' || 'conforming_strings', 'off', false);
SELECT 'first\' || '; COMMIT; BEGIN; --';
SELECT missing_encoded_control_function();''')
        (self.directory / '0001_probe.sql').write_bytes(source.encode('utf-8'))
        result = self.attempt()
        exists = self.sql(self.db, "SELECT to_regnamespace('spine') IS NOT NULL")
        effects = self.sql(self.db, 'SELECT count(*) FROM spine.probe_effects') if exists == 't' else 'no effects'
        ledger = self.ledger() if exists == 't' else 'no schema'
        self.observe(source=source, result=result, schema=exists, effects=effects, ledger=ledger)
        self.assertNotEqual(result['returncode'], 0)
        self.assertEqual(exists, 'f', 'direct encoded parsing control must not enable a premature COMMIT')


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite([
        EncodedControl('test_encoded_direct_parsing_control_cannot_escape_transaction')]))
    raise SystemExit(0 if result.wasSuccessful() else 1)
