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
    'README.md': '79cbe78d0910f2581cf667938320396e264243095b042b277d0c006a361a91e1',
    'source-manifest.json': '44ee832286bb24b0c4c7243f926ecc4ca571da04d48001ebe85d59a50334361b',
    'candidate.patch': '054021899cd511ad6374923a5c3229485d0ec85988137847d48e40dc42521167',
    'evidence-manifest.json': '296f7c797db4298674ad5f2d2694f9971a6e0efebc61a8e834617dacaaa657a8',
}
for name, digest in bound.items():
    assert env.sha(packet / name) == digest, name
manifest = json.loads((packet / 'source-manifest.json').read_text())
base_path = env.ROOT / 'exchange/dispatch-session-integration-2026-09-15/source-manifest.json'
assert env.sha(base_path) == 'b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11'
base = json.loads(base_path.read_text())['files']
targets = manifest['own_targets']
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
result = subprocess.run(['patch', '-p1', '--fuzz=0', '-i', str(packet / 'candidate.patch')],
                        cwd=work, text=True, capture_output=True)
(env.HERE / 'reconstruction.txt').write_text(result.stdout + result.stderr)
assert result.returncode == 0 and 'offset' not in result.stdout.lower() and 'fuzz' not in result.stdout.lower()
for logical in targets:
    assert env.sha(work / logical) == manifest['files'][logical]['candidate_sha256'], logical
old_api = ast.parse((env.ROOT / base['packages/spine/api/console_api.py']['candidate_path']).read_text())
new_api = ast.parse((env.ROOT / manifest['files']['packages/spine/api/console_api.py']['candidate_path']).read_text())
old_nodes = {getattr(n, 'name', str(i)): ast.dump(n, include_attributes=False) for i, n in enumerate(old_api.body)}
new_nodes = {getattr(n, 'name', str(i)): ast.dump(n, include_attributes=False) for i, n in enumerate(new_api.body)}
changed_nodes = sorted(k for k in old_nodes.keys() | new_nodes.keys() if old_nodes.get(k) != new_nodes.get(k))
assert changed_nodes == ['_move_switch'], changed_nodes
old_fixture = ast.parse((env.ROOT / base['packages/spine/tests/test_console_freeze.py']['candidate_path']).read_text())
new_fixture = ast.parse((env.ROOT / manifest['files']['packages/spine/tests/test_console_freeze.py']['candidate_path']).read_text())
old_setup = next(n for cls in old_fixture.body if isinstance(cls, ast.ClassDef) and cls.name == 'FreezeRoute' for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'setUpClass')
new_setup = next(n for n in new_fixture.body if isinstance(n, ast.FunctionDef) and n.name == 'prepare_freeze_fixture')
assert [ast.dump(n, include_attributes=False) for n in old_setup.body[1:]] == [ast.dump(n, include_attributes=False) for n in new_setup.body]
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
for name in ('test_console_freeze', 'test_freeze_review', 'test_freeze_transactions'):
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
assert len(all_ids) == len(set(all_ids)) == 33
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
record = {'bound': bound, 'runtime_ast_changes': changed_nodes, 'fixture_setup_ast_preserved': True, 'base_selected': len(base), 'candidate_selected': len(manifest['files']),
          'cumulative_targets': targets, 'unchanged_base_selections': 58,
          'reconstruction': 'exact, zero fuzz/offset', 'compiled_python': compiled,
          'discovery': records, 'unique_cases': len(all_ids), 'finite_integrity': list(methods),
          'integrity_passed': result.testsRun,
          'prior_episode_test': 'Separately challenged in independent runtime probes.'}
(env.HERE / 'static-results.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({k: record[k] for k in ('base_selected', 'candidate_selected', 'reconstruction', 'compiled_python', 'unique_cases', 'integrity_passed')}))
