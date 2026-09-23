"""Additional real-PG controls for the narrow v2 parsing/encoding contract.

Imports the unchanged original transport and fixture harness. No SQL simulation.
Only methods declared here run; the original 19 run separately unchanged.
"""
import hashlib
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('original_release_tests', HERE.parent/'test_release.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class SettingsContract(m.ReleaseTests):
    def test_settings_refuse_before_connection(self):
        cases = [
            'RESET ALL;', 'RESET client_encoding;', 'DISCARD ALL;',
            "SET client_encoding='LATIN1';", "SET LOCAL client_encoding='LATIN1';",
            "SET NAMES 'LATIN1';", "SET standard_conforming_strings=off;",
            'SET backslash_quote=off;', "SET SCHEMA 'public';",
            "SELECT pg_catalog.set_config('client_encoding','LATIN1',false);",
            "SELECT set_config('app.tenant_id','',true);",
        ]
        existing_db = self.db
        self.db = 'absent_' + existing_db
        for statement in cases:
            with self.subTest(statement=statement):
                source = m.FIXTURE.replace('BEGIN;','BEGIN;\n'+statement,1)
                (self.directory/'0001_probe.sql').write_bytes(source.encode())
                r = self.attempt()
                self.assertEqual(r['returncode'],1)
                self.assertIn('REFUSED',r['stderr'])
                self.assertNotIn('captured',r['stdout'])
        self.db = existing_db
        self.assertEqual(self.sql(self.db,"SELECT to_regnamespace('spine') IS NULL"),'t')

    def test_database_parser_and_encoding_defaults(self):
        for setting in ["client_encoding='LATIN1'",'standard_conforming_strings=off',
                        'backslash_quote=off']:
            self.sql('postgres','ALTER DATABASE '+self.db+' SET '+setting)
        source = m.FIXTURE.replace('INSERT INTO spine.probe_effects VALUES (1);',
            r"""INSERT INTO spine.probe_effects VALUES (1);
CREATE TABLE spine.bound_environment (label text, escaped text, ordinary text);
INSERT INTO spine.bound_environment VALUES ('café', E'quote\'', 'one\' || 'two');""")
        (self.directory/'0001_probe.sql').write_bytes(source.encode())
        result = self.attempt()
        self.assertEqual(result['returncode'],0)
        stored = self.sql(self.db,"SET client_encoding='UTF8'; SELECT label,escaped,ordinary FROM spine.bound_environment")
        self.observe(source=source,result=result,stored=stored)
        self.assertEqual(stored,"café|quote'|one\\two")
        self.assertEqual(self.sql(self.db,"SELECT file_sha256 FROM spine.schema_migrations"),
                         hashlib.sha256(source.encode()).hexdigest())

    def test_carriage_return_comments_preserve_source(self):
        source = m.FIXTURE.replace('BEGIN;\n', '-- before envelope\rBEGIN;\n',1)
        source = source.replace('COMMIT;\n','-- terminal boundary\r\nCOMMIT;\n')
        (self.directory/'0001_probe.sql').write_bytes(source.encode())
        result = self.attempt()
        self.observe(source=source,result=result)
        self.assertEqual(result['returncode'],0)
        self.assertEqual(self.sql(self.db,"SELECT file_sha256 FROM spine.schema_migrations"),
                         hashlib.sha256(source.encode()).hexdigest())

    def test_non_utf8_server_refuses(self):
        self.db += '_ascii'
        self.sql('postgres',"CREATE DATABASE "+self.db+" TEMPLATE template0 ENCODING 'SQL_ASCII' LC_COLLATE 'C' LC_CTYPE 'C'")
        result = self.attempt()
        self.observe(result=result)
        self.assertNotEqual(result['returncode'],0)
        self.assertIn('UTF8 client/server and known string parsing are required',result['stderr'])
        self.assertEqual(self.sql(self.db,"SELECT to_regnamespace('spine') IS NULL"),'t')

    def test_control_whitespace_transaction_boundary(self):
        for whitespace in ('\v', '\f'):
            with self.subTest(codepoint=ord(whitespace)):
                self.setUp()
                source = m.FIXTURE.replace('INSERT INTO spine.probe_effects VALUES (1);',
                    'INSERT INTO spine.probe_effects VALUES (1);\n'+whitespace+
                    'COMMIT; SELECT missing_control_whitespace_function();')
                (self.directory/'0001_probe.sql').write_bytes(source.encode())
                result = self.attempt()
                self.assertNotEqual(result['returncode'],0)
                remains = self.sql(self.db,"SELECT to_regnamespace('spine') IS NOT NULL")
                self.observe(**{str(ord(whitespace)):{'source':source,'result':result,'schema_survives':remains}})
                self.assertEqual(remains,'f')


if __name__ == '__main__':
    names = [name for name in SettingsContract.__dict__ if name.startswith('test_')]
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.TestSuite(SettingsContract(name) for name in names))
    raise SystemExit(0 if result.wasSuccessful() else 1)
