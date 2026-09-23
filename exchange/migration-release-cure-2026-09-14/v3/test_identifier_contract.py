"""Real-PG controls for the explicitly ASCII unquoted token contract.

Imports the original transport unchanged. Existing suites run separately.
"""
import hashlib
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('original_release_tests', HERE.parent/'test_release.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class IdentifierContract(m.ReleaseTests):
    def test_unquoted_unicode_refuses_before_connection(self):
        real_db = self.db
        self.db = 'absent_' + real_db
        for identifier in ('éE', 'fooéE', 'e\u0301E', '漢E', '𐐀E', 'foöe'):
            with self.subTest(identifier=identifier):
                source = m.FIXTURE.replace('BEGIN;', 'BEGIN;\nCREATE DOMAIN '+identifier+' AS text;',1)
                (self.directory/'0001_probe.sql').write_bytes(source.encode('utf-8'))
                result = self.attempt()
                self.assertEqual(result['returncode'],1)
                self.assertIn('non-ASCII unquoted SQL tokens are unsupported',result['stderr'])
                self.assertNotIn('captured',result['stdout'])
        self.db = real_db
        self.assertEqual(self.sql(self.db,"SELECT to_regnamespace('spine') IS NULL"),'t')

    def test_ascii_identifier_suffix_is_not_escape_prefix(self):
        for identifier in ('aE', '_E', 'a_e', 'a$E', 'field9E'):
            with self.subTest(identifier=identifier):
                source = m.FIXTURE.replace('INSERT INTO spine.probe_effects VALUES (1);',
                    'INSERT INTO spine.probe_effects VALUES (1);\nCREATE DOMAIN '+identifier+' AS text;\n'+
                    'SELECT '+identifier+"'first\\'; COMMIT; --';\nSELECT missing_ascii_boundary_function();")
                (self.directory/'0001_probe.sql').write_bytes(source.encode())
                result = self.attempt()
                self.assertEqual(result['returncode'],1)
                self.assertIn('internal transaction control',result['stderr'])
                self.assertEqual(self.sql(self.db,"SELECT to_regnamespace('spine') IS NULL"),'t')

    def test_unicode_quoted_regions_preserve_text_and_hash(self):
        source = m.FIXTURE.replace('INSERT INTO spine.probe_effects VALUES (1);',
            r'''INSERT INTO spine.probe_effects VALUES (1);
-- café éE' COMMIT; 世界 🕊
/* outer café /* nested 漢E' COMMIT; */ end */
CREATE DOMAIN "éE" AS text;
CREATE FUNCTION spine."résumé"() RETURNS text LANGUAGE sql AS $body$
 SELECT 'café 世界';
$body$;
CREATE TABLE spine."café" (txt text, typed text, body text);
INSERT INTO spine."café" VALUES ('café — 世界 🕊', "éE"'first\', spine."résumé"());
''')
        (self.directory/'0001_probe.sql').write_bytes(source.encode('utf-8'))
        result = self.attempt()
        self.assertEqual(result['returncode'],0)
        stored = self.sql(self.db,'SELECT txt,typed,body FROM spine."café"')
        self.observe(source=source,result=result,stored=stored)
        self.assertEqual(stored,'café — 世界 🕊|first\\|café 世界')
        self.assertEqual(self.sql(self.db,'SELECT file_sha256 FROM spine.schema_migrations'),
                         hashlib.sha256(source.encode('utf-8')).hexdigest())


if __name__ == '__main__':
    names = [name for name in IdentifierContract.__dict__ if name.startswith('test_')]
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.TestSuite(IdentifierContract(name) for name in names))
    raise SystemExit(0 if result.wasSuccessful() else 1)
