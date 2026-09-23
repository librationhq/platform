"""Independent exact reconstruction and bounded ordinary discovery."""
import ast
import importlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.argv.append('--child')
import run_env as env

packet = env.HERE.parent
bound = {
    'README.md': '39cb6d22c6ae1cec61d971b3816c85c2ae39cdbd0670266930a136ceeadf2b5c',
    'source-manifest.json': '0a9708b80be1fcf9f667dc9e24d3c17dbe4dcb99d9cc2fa3279a56a0e50dc054',
    'candidate.patch': 'd45619f16a949d05236bb62a0cd029d9514920ed2ffac02798612c5a7c66b577',
    'cumulative.patch': '520c43cbdde1494f6bc9c42b8923fc6d560a387071af1e1bf54ffcce5f071e5c',
    'evidence-manifest.json': 'f7b9a4ae5b6c32e57a270473e3de50def66e63a9823ed16bde5a1873ab6690a2',
}
for name, digest in bound.items():
    assert env.sha(packet / name) == digest, name
manifest = json.loads((packet / 'source-manifest.json').read_text())
base_path = env.ROOT / 'exchange/dispatch-session-integration-2026-09-15/source-manifest.json'
assert env.sha(base_path) == 'b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
base = json.loads(base_path.read_text())['files']
targets = manifest['cumulative_targets']
assert len(base) == 61 and len(manifest['files']) == 62 and len(targets) == 4
for logical, entry in manifest['files'].items():
    assert env.sha(env.ROOT / entry['candidate_path']) == entry['candidate_sha256'], logical
    if logical not in targets:
        assert entry['candidate_sha256'] == base[logical]['candidate_sha256'], logical
work = env.HERE / 'reconstruction'
work.mkdir()
for logical in targets:
    if logical in base:
        entry = base[logical]
        original = env.ROOT / entry['candidate_path']
        assert env.sha(original) == entry['candidate_sha256']
        dest = work / logical
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(original.read_bytes())
result = subprocess.run(['patch', '-p1', '--fuzz=0', '-i', str(packet / 'cumulative.patch')],
                        cwd=work, text=True, capture_output=True)
(env.HERE / 'reconstruction.txt').write_text(result.stdout + result.stderr)
assert result.returncode == 0 and 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
for logical in targets:
    assert env.sha(work / logical) == manifest['files'][logical]['candidate_sha256'], logical
compiled = 0
for logical, entry in manifest['files'].items():
    if logical.endswith('.py'):
        compile((env.ROOT / entry['candidate_path']).read_text(), logical, 'exec')
        compiled += 1

def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item

records, paths, all_ids = {}, [], []
for name in ('test_console_holds', 'test_holds_review', 'test_holds_transactions'):
    module = importlib.import_module('packages.spine.tests.' + name)
    path = env.sources['packages/spine/tests/' + name + '.py']
    paths.append(path)
    tree = ast.parse(path.read_text())
    defined = [module.__name__ + '.' + cls.name + '.' + method.name
               for cls in tree.body if isinstance(cls, ast.ClassDef)
               for method in cls.body if isinstance(method, ast.FunctionDef) and method.name.startswith('test')]
    ids = [t.id() for t in flatten(unittest.defaultTestLoader.loadTestsFromModule(module))]
    assert sorted(defined) == sorted(ids) and len(ids) == len(set(ids))
    records[name] = {'defined': len(defined), 'collected': len(ids), 'ids': ids}
    all_ids += ids
assert len(all_ids) == len(set(all_ids)) == 53
checker = env.ROOT / 'packages/spine/tests/test_suite_integrity.py'
assert env.sha(checker) == '126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01'
spec = importlib.util.spec_from_file_location('bounded_integrity_two', checker)
integrity = importlib.util.module_from_spec(spec)
spec.loader.exec_module(integrity)
class NamedPaths:
    def glob(self, pattern):
        assert pattern == 'test*.py'
        return paths
integrity.TESTS = NamedPaths()
methods = ('test_every_DEFINED_test_is_actually_COLLECTED',
           'test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE')
with (env.HERE / 'integrity.txt').open('w') as stream:
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(
        unittest.TestSuite(integrity.SuiteIntegrityTest(name) for name in methods))
assert result.wasSuccessful()
record = {'bound': bound, 'base_selected': len(base), 'candidate_selected': len(manifest['files']),
          'cumulative_targets': targets, 'unchanged_base_selections': 58,
          'reconstruction': 'exact, zero fuzz/offset', 'compiled_python': compiled,
          'discovery': records, 'unique_cases': len(all_ids), 'finite_integrity': list(methods),
          'integrity_passed': result.testsRun,
          'filename_clarification': 'Root confirmed intended cumulative.patch; candidate.patch is only the successor.'}
(env.HERE / 'static-results.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({k: record[k] for k in ('base_selected', 'candidate_selected', 'reconstruction', 'compiled_python', 'unique_cases', 'integrity_passed')}))
