"""Normal discovery and two existing integrity methods on three exact files."""
import ast, importlib, importlib.util, json, sys, unittest
sys.argv.extend(['--child', '--candidate'])
import run_env as env

def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test

records = {}; targets = []; ids = []
for name in ('test_console_holds', 'test_holds_review', 'test_holds_transactions'):
    module = importlib.import_module('packages.spine.tests.' + name)
    path = env.sources['packages/spine/tests/' + name + '.py']; targets.append(path)
    tree = ast.parse(path.read_text())
    declared = [module.__name__ + '.' + cls.name + '.' + method.name
        for cls in tree.body if isinstance(cls, ast.ClassDef)
        for method in cls.body if isinstance(method, ast.FunctionDef) and method.name.startswith('test')]
    found = [test.id() for test in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))]
    assert sorted(found) == sorted(declared)
    assert len(found) == len(set(found))
    records[name] = {'defined': len(declared), 'discovered': len(found), 'ids': found,
        'path': str(path.relative_to(env.ROOT)), 'sha256': env.sha(path)}
    ids += found
assert len(ids) == len(set(ids)) == 53
checker = env.ROOT / 'packages/spine/tests/test_suite_integrity.py'
assert env.sha(checker) == '126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
spec = importlib.util.spec_from_file_location('bounded_integrity', checker)
integrity = importlib.util.module_from_spec(spec); spec.loader.exec_module(integrity)
class Exact:
    def glob(self, pattern):
        assert pattern == 'test*.py'
        return targets
integrity.TESTS = Exact()
methods = ['test_every_DEFINED_test_is_actually_COLLECTED',
           'test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE']
with (env.HERE / 'discovery-tests.txt').open('w') as stream:
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(
        integrity.SuiteIntegrityTest(name) for name in methods))
assert result.wasSuccessful()
record = {'modules': records, 'total': len(ids), 'integrity_source': {
    'path': str(checker.relative_to(env.ROOT)), 'sha256': env.sha(checker)},
    'checks': methods, 'scope': [str(path.relative_to(env.ROOT)) for path in targets]}
(env.HERE / 'discovery.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'normal_unique_cases': len(ids), 'module_counts': {
    name: record['discovered'] for name, record in records.items()}, 'named_checks': result.testsRun}))
