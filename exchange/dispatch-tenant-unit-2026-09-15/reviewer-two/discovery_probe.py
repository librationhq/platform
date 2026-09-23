"""Two named modules only; actual loader inventory, no tests or database."""
import ast
import importlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest

sys.argv.extend(['--candidate', '--child'])
import run_env as env

names = ['test_console_dispatch', 'test_dispatch_transactions']


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item


records = {}
all_ids = []
targets = []
for name in names:
    logical = f'packages/spine/tests/{name}.py'
    path = env.sources[logical]
    targets.append(path)
    module = importlib.import_module(f'packages.spine.tests.{name}')
    tree = ast.parse(path.read_text())
    expected = [f'{module.__name__}.{cls.name}.{method.name}'
                for cls in tree.body if isinstance(cls, ast.ClassDef)
                for method in cls.body
                if isinstance(method, ast.FunctionDef) and method.name.startswith('test')]
    loaded = list(flatten(unittest.defaultTestLoader.loadTestsFromModule(module)))
    ids = [test.id() for test in loaded]
    assert sorted(expected) == sorted(ids), name
    assert all(type(test).__module__ == module.__name__ for test in loaded), name
    assert len(ids) == len(set(ids)), name
    records[name] = {'path': str(path.relative_to(env.ROOT)), 'sha256': env.sha(path),
                     'defined': len(expected), 'discovered': len(ids), 'ids': ids}
    all_ids.extend(ids)
assert len(all_ids) == len(set(all_ids))
checker = env.ROOT/'packages/spine/tests/test_suite_integrity.py'
spec = importlib.util.spec_from_file_location('bounded_integrity', checker)
integrity = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integrity)


class NamedFiles:
    def glob(self, pattern):
        assert pattern == 'test*.py'
        return targets


integrity.TESTS = NamedFiles()
methods = ['test_every_DEFINED_test_is_actually_COLLECTED','test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE']
with (env.HERE/'discovery.txt').open('w') as stream:
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.TestSuite([integrity.SuiteIntegrityTest(method) for method in methods]))
assert result.wasSuccessful()
record = {'modules': records, 'unique_total': len(all_ids),
          'checker': {'methods': methods, 'path': str(checker.relative_to(env.ROOT)),
                      'sha256': env.sha(checker), 'run': result.testsRun,
                      'failures': len(result.failures), 'errors': len(result.errors)},
          'scope': 'Two explicit modules only; no test fixtures, DB, repository scan or oracle.'}
(env.HERE/'discovery.json').write_text(json.dumps(record, indent=2)+'\n')
print(json.dumps({'unique_total': len(all_ids), 'modules':
                 {name: r['discovered'] for name, r in records.items()}, 'checker_pass': True}))
